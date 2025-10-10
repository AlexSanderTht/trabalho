import copy
import time

import openpyxl.styles

from .models import *
from .defines import *
from math import *
from datetime import datetime
from dateutil.relativedelta import relativedelta
from openpyxl import load_workbook
from openpyxl.styles.borders import Border, Side
from openpyxl.styles.alignment import Alignment
import os
import pandas
from a1hub.models import TbPerson
from eletrica.models import TbOsProjeto, TbArea, TbAreaRevControl, TbSecao
from a1hist.defines import dir_path_htdocs
from eletrica.defines import name_path_memoriais_config_cc, first_element_queryset
from weba1.settings import BASE_DIR
from win32com import client
import pythoncom
from engenharia.convertdocs import path_format, settings_pdf
from PyPDF2 import PdfFileWriter, PdfFileReader
from a1hub.utils import create_path, zip_path
from celery_progress.backend import ProgressRecorder
from celery import shared_task
import numpy as np
import xlwings as xw
from contextlib import closing
from time import sleep
app_name = 'calc_cabos'


def calc_cabos_mt(rev_control=False, **kwargs):
    id_maneira_instalar = int(kwargs['ManeiraInstalar'])
    id_classe_tensao = int(kwargs['ClassVoltage'])
    id_temperatura = int(kwargs['TemperaturaAmbiente'])
    sol = kwargs['CheckBoxSol']
    corrente = float(kwargs['CorrenteProjeto'] or 0)
    corrente_partida = float(kwargs['CorrentePartida'] or 0)
    tempo_cc = float(kwargs['TempoCorrenteCC'] or 0)
    corrente_cc = float(kwargs['CorrenteCC'] or 0) * 1000
    material_condutor = kwargs['Material']
    tensao_servico = float(kwargs['TensaoServico'] or 0) * 1000
    tipo_cabo_uni_multi = kwargs['TipoCabo']
    comprimento_cabo = float(kwargs['Comprimento'] or 0)
    queda_tensao_nominal = float(kwargs['QuedaTensao'] or 0)
    queda_tensao_partida = float(kwargs['QuedaTensaoPartida'] or 0)
    fp_nominal = float(kwargs['FPNominal'] or 1)
    fp_partida = float(kwargs['FPPartida'] or 1)
    fator_agrupamento = float(kwargs['FatorAgrupamento'] or 1)
    fator_resist_termica = float(kwargs['fator_resist_term'] or 1)
    fator_dist_terra = float(kwargs['fator_dist_terra'] or 1)
    tipo_carga = kwargs['TipoCarga']
    id_cabo_mt = int(kwargs['Cabo'])
    id_blindagem = int(kwargs['Blindagem'])
    id_secao_minima = int(kwargs['SecaoMin'] or 0)
    id_secao_maxima = int(kwargs['SecaoMax'] or 0)
    numero_condutor = int(kwargs['numero_condutores']) if kwargs['numero_condutores'] else None
    conformacao = ''
    S_blind = 0
    check_blidagem = kwargs['check_blind']
    icc_fase_terra = float(kwargs['icc_fase']) * 1000 if kwargs['icc_fase'] else None
    tempo_icc_fase_terra = float(kwargs['tempo_icc']) if kwargs['tempo_icc'] else None
    motor = False

    blindagem = TbBlindagem.objects.get(pk=id_blindagem)

    if tipo_carga == 'MOTOR':
        motor = True

    id_espacamento = None
    if tipo_cabo_uni_multi == '2D':
        conformacao = 'ESPACADO'
        id_espacamento = TbEspacamentoCabos.objects.get(tb_espa_ca_distancia='2D')
    elif tipo_cabo_uni_multi == '13cm':
        conformacao = 'ESPACADO'
        id_espacamento = TbEspacamentoCabos.objects.get(tb_espa_ca_distancia='13cm')
    elif tipo_cabo_uni_multi == '20cm':
        conformacao = 'ESPACADO'
        id_espacamento = TbEspacamentoCabos.objects.get(tb_espa_ca_distancia='2D')
    elif tipo_cabo_uni_multi == 'Just':
        conformacao = 'TRIPOLAR-JUSTAPOSTO'
    elif tipo_cabo_uni_multi == 'Trif':
        conformacao = 'TRIFOLIO'
    elif tipo_cabo_uni_multi == 'Trip':
        conformacao = 'TRIPOLAR-JUSTAPOSTO'

    if id_secao_minima:
        secao_minima = TbSecaoNominalCabos.objects.get(pk=id_secao_minima).tb_sec_nc_mm2
    else:
        secao_minima = minima_secao_cabos_mt

    if id_secao_maxima:
        secao_maxima = TbSecaoNominalCabos.objects.get(pk=id_secao_maxima).tb_sec_nc_mm2
    else:
        secao_maxima = maxima_secao_cabos
    criterio = criterio_conducao_corrente
    cabo_mt = TbTipoCabosMt.objects.get(pk=id_cabo_mt)
    temperatura = TbFatorCorrecaoTemperaturaMt.objects.get(pk=id_temperatura)
    clase_tensao = TbTensaoIsolMt.objects.get(pk=id_classe_tensao)
    maneira_instalar = TbModoInstalacaoMt.objects.get(pk=id_maneira_instalar)
    if numero_condutor:
        condutores = [numero_condutor]
    else:
        condutores = [i for i in range(1, max_quantidade_cabos_calculo + 1)]

    fator_temperatura = temperatura.tb_fat_cort_mt_fator
    fatores_de_correcao = fator_agrupamento * fator_temperatura

    temp_inicial = cabo_mt.tb_tpc_mt_temp_max_continuo
    temp_final = cabo_mt.tb_tpc_mt_temp_max_curto
    temp_ini_blin = temp_inicial - 5.0  # item 6.2.6.2.4
    temp_fim_blin = blindagem.tb_blin_temperatura_maxima  # item 6.2.6.2.5
    if material_condutor == material_cobre:
        beta = beta_cobre
        k = k_cobre
    else:
        beta = beta_aluminio
        k = k_aluminio

    if not sol:
        ref = maneira_instalar.tb_mod_inst_mt_ref
    else:
        ref = maneira_instalar.tb_mod_inst_mt_ref_sol

    if ref in list_mt_enterrados:
        fatores_de_correcao = fatores_de_correcao * fator_resist_termica * fator_dist_terra

    cabo_fase = 0
    secao_calculada = 0
    corrente_calculada = 0
    resistencia_calculada = 0
    reatancia_calculada = 0
    string_calc = ''
    ref_calc = ''
    dados_saida = {'num_cond': '', 'corrente_calculada': '', 'secao_calculada': '', 'referencia': '',
                    'secao_crit_curto': '', 'secao_crit_curto_blind': '', 'tensao_nominal': '',
                    'tensao_partida': '', 'criterio': '', 'resistencia': '', 'reatancia': '',
                    'check_blind': ''}

    dados_saida_corrente = copy.deepcopy(dados_saida)
    dados_saida_tensao = copy.deepcopy(dados_saida)
    dados_saida_cc = copy.deepcopy(dados_saida)

    calculo_corrente_feito = False
    calculo_tensao_feito = False
    calculo_cc_feito = False
    secao_minima_criterio_corrente = 0
    condutores_queda_tensao = copy.deepcopy(condutores)
    for num_condutores in condutores:
        corrente_corrigida = corrente / (fatores_de_correcao * num_condutores)

        conducao_corrente = TbCapacidadeConduCorrenteMt.objects.filter(tb_cap_con_c_mt_ref=ref,
                                                                       tb_cap_con_c_mt_tipo_condu=material_condutor,
                                                                       tb_cap_con_c_mt_id_tpc_mt=cabo_mt,
                                                                       tb_cap_con_c_mt_corrente__gte=corrente_corrigida,
                                                                       tb_cap_con_c_mt_id_sec_nc__tb_sec_nc_mm2__gte=secao_minima,
                                                                       tb_cap_con_c_mt_id_sec_nc__tb_sec_nc_mm2__lte=secao_maxima)

        list_secao_condu_corrente = [i.tb_cap_con_c_mt_id_sec_nc for i in conducao_corrente]

        if list_secao_condu_corrente:
            resistencia = TbResistenciasCabosMt.objects.filter(tb_reca_mt_id_sec_nc__in=list_secao_condu_corrente,
                                                               tb_reca_mt_id_tpc_mt=cabo_mt,
                                                               tb_reca_mt_id_espa_ca=id_espacamento,
                                                               tb_reca_mt_conformacao_cabos=conformacao,
                                                               tb_reca_mt_tipo_condu=material_condutor,
                                                               tb_reca_mt_id_ten_imt=clase_tensao)
            for i in resistencia:
                corrente_calculada = conducao_corrente.filter(
                    tb_cap_con_c_mt_id_sec_nc__tb_sec_nc_mm2=i.tb_reca_mt_id_sec_nc.tb_sec_nc_mm2)
                if corrente_calculada.exists():
                    corrente_calculada = corrente_calculada[0]
                    secao_minima_criterio_corrente = i.tb_reca_mt_id_sec_nc.tb_sec_nc_mm2

                secao_calculada = corrente_calculada.tb_cap_con_c_mt_id_sec_nc
                corrente_calculada = corrente_calculada.tb_cap_con_c_mt_corrente * fatores_de_correcao
                ref_calc = ref
                calculo_corrente_feito = True
                kwargs['ref'] = ref
                dados_saida_corrente['num_cond'] = num_condutores
                dados_saida_corrente['corrente_calculada'] = corrente_calculada
                dados_saida_corrente['secao_calculada'] = secao_calculada
                dados_saida_corrente['referencia'] = ref_calc
                break
            break
        else:
            condutores_queda_tensao.remove(num_condutores)
            continue

    for num_condutores in condutores_queda_tensao:
        corrente_corrigida = corrente / (fatores_de_correcao * num_condutores)

        conducao_corrente = TbCapacidadeConduCorrenteMt.objects.filter(tb_cap_con_c_mt_ref=ref,
                                                                       tb_cap_con_c_mt_tipo_condu=material_condutor,
                                                                       tb_cap_con_c_mt_id_tpc_mt=cabo_mt,
                                                                       tb_cap_con_c_mt_corrente__gte=corrente_corrigida,
                                                                       tb_cap_con_c_mt_id_sec_nc__tb_sec_nc_mm2__gte=secao_minima_criterio_corrente,
                                                                       tb_cap_con_c_mt_id_sec_nc__tb_sec_nc_mm2__lte=secao_maxima)

        list_secao_condu_corrente = [i.tb_cap_con_c_mt_id_sec_nc for i in conducao_corrente]
        if list_secao_condu_corrente:
            resistencia = TbResistenciasCabosMt.objects.filter(tb_reca_mt_id_sec_nc__in=list_secao_condu_corrente,
                                                               tb_reca_mt_id_tpc_mt=cabo_mt,
                                                               tb_reca_mt_id_espa_ca=id_espacamento,
                                                               tb_reca_mt_conformacao_cabos=conformacao,
                                                               tb_reca_mt_tipo_condu=material_condutor,
                                                               tb_reca_mt_id_ten_imt=clase_tensao)
            radianos_fp = acos(fp_nominal)
            radianos_fp_partida = acos(fp_partida)

            for i in resistencia:
                delta_tensao_sem_partida = (sqrt(3) * (
                        i.tb_reca_mt_resistencia * cos(radianos_fp) + i.tb_reca_mt_reatancia * sin(
                    radianos_fp)) * corrente * comprimento_cabo / 1000) / num_condutores
                if motor:
                    delta_tensao_com_partida = (sqrt(3) * (
                            i.tb_reca_mt_resistencia * cos(radianos_fp_partida) + i.tb_reca_mt_reatancia * sin(
                        radianos_fp_partida)) * corrente_partida * comprimento_cabo / 1000) / num_condutores
                else:
                    delta_tensao_com_partida = 0

                percent_delta_tensao_sem_partida = (delta_tensao_sem_partida * 100.0) / tensao_servico
                percent_delta_tensao_com_partida = (delta_tensao_com_partida * 100.0) / tensao_servico

                if percent_delta_tensao_sem_partida > queda_tensao_nominal:
                    criterio = criterio_queda_tensao
                    continue
                elif motor and percent_delta_tensao_com_partida > queda_tensao_partida:
                    criterio = criterio_queda_tensao_partida
                    continue
                else:
                    corrente_calculada = conducao_corrente.filter(
                        tb_cap_con_c_mt_id_sec_nc__tb_sec_nc_mm2=i.tb_reca_mt_id_sec_nc.tb_sec_nc_mm2)
                    if corrente_calculada.exists():
                        corrente_calculada = corrente_calculada[0]
                    secao_calculada = corrente_calculada.tb_cap_con_c_mt_id_sec_nc
                    corrente_calculada = corrente_calculada.tb_cap_con_c_mt_corrente * fatores_de_correcao
                    ref_calc = ref
                    calculo_tensao_feito = True
                    kwargs['ref'] = ref
                    dados_saida_tensao['criterio'] = criterio
                    dados_saida_tensao['num_cond'] = num_condutores
                    dados_saida_tensao['corrente_calculada'] = corrente_calculada
                    dados_saida_tensao['secao_calculada'] = secao_calculada
                    break
            if calculo_tensao_feito:
                break
        else:
            continue

    for num_condutores_para_curto in range(1, 2):

        S = corrente_cc / (k * sqrt((1 / tempo_cc) * log((temp_final + beta) / (temp_inicial + beta))))
        if check_blidagem:
            S_blind = icc_fase_terra / (
                    k * sqrt(
                (1 / tempo_icc_fase_terra) * log((temp_fim_blin + beta) / (temp_ini_blin + beta))))
        cabos_secao_atende_cc = TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=S, tb_sec_nc_mm2__lte=secao_maxima)
        if not cabos_secao_atende_cc.exists():
            break
        else:
            cabos_secao_atende_cc = cabos_secao_atende_cc[first_element_queryset]
            ref_calc = ref
            calculo_cc_feito = True
            kwargs['ref'] = ref
            dados_saida_cc['num_cond'] = num_condutores_para_curto
            dados_saida_cc['corrente_calculada'] = corrente_calculada
            dados_saida_cc['secao_calculada'] = cabos_secao_atende_cc
            dados_saida_cc['referencia'] = ref_calc
            dados_saida_cc['secao_crit_curto'] = S
            dados_saida_cc['secao_crit_curto_blind'] = S_blind
            dados_saida_cc['check_blind'] = check_blidagem
            break

    if calculo_cc_feito and calculo_tensao_feito and calculo_corrente_feito:
        dados_de_saida = return_dados_saida_calculo_mt(dados_saida_corrente, dados_saida_tensao, dados_saida_cc)

        ############################ recalculo dos valores de saida ##################################################
        corrente_corrigida = corrente / (fatores_de_correcao * dados_de_saida['num_cond'])

        conducao_corrente = TbCapacidadeConduCorrenteMt.objects.filter(tb_cap_con_c_mt_ref=ref,
                                                                       tb_cap_con_c_mt_tipo_condu=material_condutor,
                                                                       tb_cap_con_c_mt_id_tpc_mt=cabo_mt,
                                                                       tb_cap_con_c_mt_id_sec_nc=dados_de_saida['secao_calculada'])
        if conducao_corrente.exists():
            conducao_corrente = conducao_corrente[first_element_queryset]
            resistencia = TbResistenciasCabosMt.objects.filter(tb_reca_mt_id_sec_nc=dados_de_saida['secao_calculada'],
                                                               tb_reca_mt_id_tpc_mt=cabo_mt,
                                                               tb_reca_mt_id_espa_ca=id_espacamento,
                                                               tb_reca_mt_conformacao_cabos=conformacao,
                                                               tb_reca_mt_tipo_condu=material_condutor,
                                                               tb_reca_mt_id_ten_imt=clase_tensao)
            if resistencia.exists():
                resistencia = resistencia[first_element_queryset]
                corrente_calculada = conducao_corrente.tb_cap_con_c_mt_corrente * fatores_de_correcao
                radianos_fp = acos(fp_nominal)
                radianos_fp_partida = acos(fp_partida)

                delta_tensao_sem_partida = (sqrt(3) * (
                        resistencia.tb_reca_mt_resistencia * cos(radianos_fp) + resistencia.tb_reca_mt_reatancia * sin(
                    radianos_fp)) * corrente * comprimento_cabo / 1000) / dados_de_saida['num_cond']
                if motor:
                    delta_tensao_com_partida = (sqrt(3) * (
                            resistencia.tb_reca_mt_resistencia * cos(radianos_fp_partida) + resistencia.tb_reca_mt_reatancia * sin(
                        radianos_fp_partida)) * corrente_partida * comprimento_cabo / 1000) / dados_de_saida['num_cond']
                else:
                    delta_tensao_com_partida = 0

                percent_delta_tensao_sem_partida = (delta_tensao_sem_partida * 100.0) / tensao_servico
                percent_delta_tensao_com_partida = (delta_tensao_com_partida * 100.0) / tensao_servico


                dados_de_saida['corrente_calculada'] = corrente_calculada
                dados_de_saida['resistencia'] = resistencia.tb_reca_mt_resistencia
                dados_de_saida['reatancia'] = resistencia.tb_reca_mt_reatancia
                dados_de_saida['tensao_nominal'] = round(percent_delta_tensao_sem_partida, 2)
                dados_de_saida['tensao_partida'] = round(percent_delta_tensao_com_partida, 2)

            else:
                return {'data': f'ERRO INTERNO', 'status': False}
        else:
            return {'data': f'ERRO INTERNO', 'status': False}

        ##############################################################################################################

        ObjDadosEntradaMt = registra_dados_entrada_mt(kwargs)
        ObjDadadosSaidaMt = registra_dados_saida_mt(ObjDadosEntradaMt, dados_de_saida)
        ObjCalc = None
        if not rev_control:
            ObjProj = TbProjeto.objects.get(pk=kwargs['projeto'])
            ObjCalc = register_calc_mt_in_proj(ObjProj, ObjDadadosSaidaMt, kwargs['calc_selected'], kwargs['method'])
        dir_file_memorial = fill_excel_calc_MT(ObjDadadosSaidaMt, motor,
                                               ObjCalc) if not rev_control else fill_excel_calc_MT(ObjDadadosSaidaMt,
                                                                                                   motor, ObjCalc,
                                                                                                   rev_control,
                                                                                                   id_lig=kwargs[
                                                                                                       'id_lig'])
        ObjMemorial = TbMemorialCalculo(tb_mem_calc_path_file=dir_file_memorial)
        ObjMemorial.save()
        ObjDadadosSaidaMt.tb_calc_rs_mt_id_memorial = ObjMemorial
        ObjDadadosSaidaMt.save()
        id_return = ObjDadadosSaidaMt.pk if rev_control else ObjCalc.pk
        return {'data': id_return, 'status': True}
    else:
        mensagem_adicional = ''
        criterio = list()
        if not calculo_corrente_feito:
            criterio.append(criterio_conducao_corrente)
            mensagem_adicional += 'Aumente a seção máxima e/ou aumente o número de condutores por fase.\n'
        if not calculo_tensao_feito:
            criterio.append(criterio_queda_tensao)
            mensagem_adicional += 'Verifique se a queda de tensão setada é a correta ou se a seção máxima está configurada corretamente.\n'
        if not calculo_cc_feito:
            criterio.append(criterio_curto_circuito)
            mensagem_adicional += 'Verifique o valor setado para a Corrente de curto e/ou o tempo de curto.\n'

        return {'data': f'Calculo não foi feito, critério (s): ´{" e ".join(criterio)}´\n{mensagem_adicional}', 'status': False}


def return_dados_saida_calculo_mt(dados_saida_corrente: dict, dados_saida_tensao: dict, dados_saida_cc: dict):
    """
    Função para definir critério de saída da calculadora de MT
    :param dados_saida_corrente: dict() dados calculados para atender o critério de ampacidade
    :param dados_saida_tensao: dict() dados calculados para atender o critério de tensão
    :param dados_saida_cc: dict() dados calculados para atender o critério de curto
    :return: dict() dados com critérios já corrigidos.
    """
    dados_final = copy.deepcopy(dados_saida_cc)
    if (dados_saida_tensao['secao_calculada'].tb_sec_nc_mm2 > dados_saida_corrente['secao_calculada'].tb_sec_nc_mm2 and dados_saida_tensao['secao_calculada'].tb_sec_nc_mm2 > dados_saida_cc['secao_calculada'].tb_sec_nc_mm2): # I
        #caso para o número de condutores = 1 e seção da tensão maior que todas as outras seções
        dados_final['criterio'] = dados_saida_tensao['criterio']
        dados_final['secao_calculada'] = dados_saida_tensao['secao_calculada']
        dados_final['num_cond'] = dados_saida_tensao['num_cond']
    elif (dados_saida_cc['secao_calculada'].tb_sec_nc_mm2 >= dados_saida_tensao['secao_calculada'].tb_sec_nc_mm2) and (dados_saida_cc['secao_calculada'].tb_sec_nc_mm2 > dados_saida_corrente['secao_calculada'].tb_sec_nc_mm2): # caso onde a seção do curto é maior que todos
        # caso onde a seção de CC é maior que todas as outras seções
        if (dados_saida_corrente['num_cond'] == dados_saida_tensao['num_cond'] == dados_saida_cc['num_cond']): # dados_saida_cc['num_cond'] sempre será igual a 1
            dados_final['criterio'] = criterio_curto_circuito
            dados_final['secao_calculada'] = dados_saida_cc['secao_calculada']
        else: # caso onde a seção do curto é maior mas o número de condutores é diferente de 1, nesse ponto pega o número de condutores maior.
            dados_final['criterio'] = criterio_curto_circuito
            dados_final['secao_calculada'] = dados_saida_cc['secao_calculada']
            dados_final['num_cond'] = dados_saida_tensao['num_cond'] if dados_saida_tensao['num_cond'] > dados_saida_corrente['num_cond'] else dados_saida_corrente['num_cond']
    elif (dados_saida_corrente['secao_calculada'].tb_sec_nc_mm2 == dados_saida_tensao['secao_calculada'].tb_sec_nc_mm2) and (dados_saida_corrente['secao_calculada'].tb_sec_nc_mm2 > dados_saida_cc['secao_calculada'].tb_sec_nc_mm2) : # III
        # caso onde a seção de corrente é igual a da tensão mas a seção de corrente é maior que a de CC
        if (dados_saida_tensao['num_cond'] == dados_saida_corrente['num_cond']):
            dados_final['criterio'] = criterio_conducao_corrente
            dados_final['secao_calculada'] = dados_saida_corrente['secao_calculada']
            dados_final['num_cond'] = dados_saida_corrente['num_cond']
        else:
            dados_final['criterio'] = criterio_queda_tensao
            dados_final['secao_calculada'] = dados_saida_corrente['secao_calculada']
            dados_final['num_cond'] = dados_saida_tensao['num_cond']
    else: # VIII
        dados_final['secao_calculada'] = dados_saida_corrente['secao_calculada']
        dados_final['criterio'] = criterio_conducao_corrente
        dados_final['num_cond'] = dados_saida_tensao['num_cond']

    return dados_final


def calc_cabos_bt(rev_control=False, *args, **kwargs):
    try:
        datas_entrada = kwargs
        id_maneira_instalacao = kwargs['id_maneira_instalacao']
        id_sistema = kwargs['id_sistema']
        id_cabo = kwargs['id_cabo']
        id_conformacao = kwargs['id_conformacao']

        if kwargs['comprimento']:
            comprimento = float(str(kwargs['comprimento']).replace(',', '.'))
        else:
            comprimento = 0
        kwargs['comprimento'] = comprimento
        id_uni_multi = kwargs['id_uni_multi']
        id_temperatura = kwargs['id_temperatura']
        tensao = float(kwargs['tensao'])
        corrente_equipamento = float(kwargs['corrente'])
        corrente = corrente_equipamento
        corrente_partida = float(kwargs['corrente_partida'] or 0)
        fator_agrupamento = float(kwargs['fator_agrupamento'])
        corrente_cc = float(kwargs['corrente_cc'] or 0)
        corrente_cc_limitada = float(kwargs['corrente_cc_limitada'] or 0)
        tempo_acionamento_dipositivo_protecao = float(kwargs['tempo_disp_protecao'] or 0.000001)
        queda_tensao_origem = float(kwargs['queda_tensao_origem'])
        queda_tensao_partida = float(kwargs['queda_tensao_partida'] or 0)
        id_unipolar_espacameno = kwargs['id_unipolar_espacameno']
        motor = kwargs['e_motor']
        secao_minima = int(kwargs['secao_minima'] or 0)
        secao_maxima = int(kwargs['secao_maxima'] or 0)
        check_nao_considera_sobrecarga = kwargs['checkbox_sobrecarga']
        check_nao_considera_curto = kwargs['checkbox_cc']
        if secao_minima:
            secao_minima = TbSecaoNominalCabos.objects.get(pk=secao_minima).tb_sec_nc_mm2
        else:
            secao_minima = minima_secao_cabos
        if secao_maxima:
            secao_maxima = TbSecaoNominalCabos.objects.get(pk=secao_maxima).tb_sec_nc_mm2
        else:
            secao_maxima = maxima_secao_cabos
        numero_condutor = float(kwargs['numero_condutor'] or 0)
        harmonicos = float(kwargs['harmonico'] or 0) / 100
        fator_potencia = abs(float(kwargs['fator_potencia'] or 1)) if abs(float(kwargs['fator_potencia'] or 1)) <= 1 else 1
        fator_potencia_partida = abs(float(kwargs['fator_potencia_partida'] or 1)) if abs(float(kwargs['fator_potencia_partida'] or 1)) <= 1 else 1
        material_condutor = kwargs['material_condutor']
        disjuntor = kwargs['disjuntor']
        if not disjuntor:
            disjuntor = 'Não se Aplica'
        desequilibrado = kwargs['e_desequilibrado']
        corrente_disjutor = float(kwargs['corrente_disjutor'] or 0)
        tipo_partida = kwargs['tipo_partida']
        corrente_regulada = float(kwargs['corrente_regulada'] or 0)
        fator_temperatura = 1
        condutores = [i for i in range(1, max_quantidade_cabos_calculo + 1)]
        criterio = criterio_conducao_corrente
        if numero_condutor:
            condutores = [numero_condutor]
        corrente_input = 0
        if not corrente:
            corrente = 0
        corrente_input = corrente
        if not id_maneira_instalacao or not id_sistema or not id_cabo or not id_temperatura:
            return {'data': 'vai', 'status': False}
        else:
            modo_instalacao = TbModoInstalacaoBt.objects.get(pk=id_maneira_instalacao)
            sistema = TbSistemaLigacao.objects.get(pk=id_sistema)
            sistema_sh = TbSistemaLigacao.objects.get(tb_sis_lig_tipo='3F + SH')
            if sistema == sistema_sh:
                if secao_maxima > maxima_secao_cabos_sh:
                    secao_maxima = maxima_secao_cabos_sh
            cabo = TbTipoCabosBt.objects.get(pk=id_cabo)
            temperatura = TbFatorCorrecaoTemperatura.objects.get(pk=id_temperatura)
            fator_temperatura = temperatura.tb_fat_cort_fator
            uni_multi = TbTipoCaboLigacao.objects.get(pk=id_uni_multi)

            if not verifica_tipo_cabo_unipolar_multipolar(cabo, uni_multi.tb_tcl_tipo):
                return {'data': 'Cabo escolhido não é compativel com o Tipo do cabo escolhido', 'status': False}

            conformacao_unipolar = None
            espacamento_unipolar = None
            if uni_multi.tb_tcl_tipo == tipo_unipolar:
                conformacao_unipolar = TbConformacaoCabosUnipolar.objects.get(pk=id_conformacao)
                if conformacao_unipolar.tb_con_ca_uni_nome == espacamento_justaposto_horizontal or \
                        conformacao_unipolar.tb_con_ca_uni_nome == espacamento_justaposto_vertical:
                    espacamento_unipolar = TbEspacamentoCabos.objects.get(pk=id_unipolar_espacameno)
            conjunto_cabo_corrente = TbTipoCabosBtConjunto.objects.get(tb_tpc_conj_id_tpc=cabo).tb_tpc_conj_numero_conjunto
            if cabo.tb_tpc_bt_numero_condutores & bit_isolado:
                tipo_cabo_resistencia = tipo_unipolar
                referencia = modo_instalacao.tb_modo_inst_bt_ref_isol
            elif cabo.tb_tpc_bt_numero_condutores & bit_unipolar and uni_multi.tb_tcl_tipo == tipo_unipolar:
                tipo_cabo_resistencia = tipo_unipolar
                referencia = modo_instalacao.tb_modo_inst_bt_ref_unipol
            else:
                tipo_cabo_resistencia = tipo_multipolar
                referencia = modo_instalacao.tb_modo_inst_bt_ref_multipol

            if not referencia:
                return {'data': 'Cabo escolhido não é compativel com o Tipo do cabo e a maneira de instalação',
                        'status': False}

            if referencia in lista_referencias_uni_polar:
                conform_unipolar = conformacao_unipolar
            else:
                conform_unipolar = None
            # essa pesquisa é feita somente para verificar que existe um cabo para essa combinação vinda no dicionário
            condutor_carregados = 0
            if sistema.tb_sis_lig_num_comdu_carreg > 3:
                condutor_carregados = 3
            else:
                condutor_carregados = sistema.tb_sis_lig_num_comdu_carreg
            conducao_corrente = TbCapacidadeConduCorrente.objects.filter(tb_cap_con_c_tipo_condu=material_condutor,
                                                                         tb_cap_con_c_id_con_ca_uni=conform_unipolar,
                                                                         tb_cap_con_c_ref=referencia,
                                                                         tb_cap_con_c_numero_condutores_carr=condutor_carregados,
                                                                         tb_cap_con_c_numero_conjunto=conjunto_cabo_corrente,
                                                                         tb_cap_con_c_corrente__gte=0)
            if not conducao_corrente:
                return {'data': 'Maneira de instalar não é compátivel com a conformação escolhida', 'status': False}
            calculo_feito = False
            numero_de_condutores_calculado = None
            calculo_neutro = False  # variavel para veririficar se o calculo de neutro interferil na escolha do cabo
            secao_cabo_neutro = 0
            percent_delta_tensao_sem_partida = 0
            percent_delta_tensao_com_partida = 0
            resistencia_cabo_fase = None
            secao_cabo_fase = 0
            secao_cabo_terra = 0
            ikmin = 0
            resistencia_cabo_fase_calc = None
            secao_curto_circuito = 0
            num_condutor = 1
            for num_condutor in condutores:
                numero_de_condutores_calculado = num_condutor
                if sistema.tb_sis_lig_num_comdu_carreg > 3 and desequilibrado:
                    capacidade_de_corrente = corrente / (
                            fator_temperatura * fator_agrupamento * num_condutor * fator_4_condutores_carregados)
                else:
                    capacidade_de_corrente = corrente / (fator_temperatura * fator_agrupamento * num_condutor)
                conducao_corrente = TbCapacidadeConduCorrente.objects.filter(tb_cap_con_c_tipo_condu=material_condutor,
                                                                             tb_cap_con_c_id_con_ca_uni=conform_unipolar,
                                                                             tb_cap_con_c_ref=referencia,
                                                                             tb_cap_con_c_numero_condutores_carr=condutor_carregados,
                                                                             tb_cap_con_c_numero_conjunto=conjunto_cabo_corrente,
                                                                             tb_cap_con_c_corrente__gte=capacidade_de_corrente,
                                                                             tb_cap_con_c_id_sec_nc__tb_sec_nc_mm2__gte=secao_minima,
                                                                             tb_cap_con_c_id_sec_nc__tb_sec_nc_mm2__lte=secao_maxima
                                                                             )

                list_secao_condu_corrente = [i.tb_cap_con_c_id_sec_nc for i in conducao_corrente]
                resistencia_cabo = TbResistenciasCabos.objects.filter(tb_reca_id_tpc_bt=cabo,
                                                                      tb_reca_tipo=tipo_cabo_resistencia,
                                                                      tb_reca_num_condu_carregados=condutor_carregados,
                                                                      tb_reca_id_con_ca_uni=conformacao_unipolar,
                                                                      tb_reca_id_espa_ca=espacamento_unipolar,
                                                                      tb_reca_tipo_condu=material_condutor,
                                                                      tb_reca_id_sec_nc__in=list_secao_condu_corrente
                                                                      )
                radianos_fp = acos(fator_potencia)
                radianos_fp_partida = acos(fator_potencia_partida)
                calculo_feito = False
                secao_cabo_fase = 0
                percent_delta_tensao_sem_partida = 0
                percent_delta_tensao_com_partida = 0

                for i in resistencia_cabo:
                    delta_tensao_sem_partida = 0
                    delta_tensao_com_partida = 0
                    if sistema.tb_sis_lig_modo == corrente_bifasico or sistema.tb_sis_lig_modo == corrente_monofasico:
                        delta_tensao_sem_partida = (2 * (
                                i.tb_reca_resistencia * cos(radianos_fp) + i.tb_reca_reatancia * sin(
                            radianos_fp)) * corrente_equipamento * comprimento / 1000) / num_condutor
                        delta_tensao_com_partida = 0
                        if motor:
                            delta_tensao_com_partida = (2 * (
                                    i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(
                                radianos_fp_partida)) * corrente_partida * comprimento / 1000) / num_condutor
                    if sistema.tb_sis_lig_modo == corrente_trifasico:
                        delta_tensao_sem_partida = (sqrt(3) * (
                                i.tb_reca_resistencia * cos(radianos_fp) + i.tb_reca_reatancia * sin(
                            radianos_fp)) * corrente_equipamento * comprimento / 1000) / num_condutor
                        delta_tensao_com_partida = 0
                        if motor:
                            delta_tensao_com_partida = (sqrt(3) * (
                                    i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(
                                radianos_fp_partida)) * corrente_partida * comprimento / 1000) / num_condutor

                    percent_delta_tensao_sem_partida = (delta_tensao_sem_partida * 100.0) / tensao
                    percent_delta_tensao_com_partida = (delta_tensao_com_partida * 100.0) / tensao

                    if percent_delta_tensao_sem_partida > queda_tensao_origem:
                        criterio = criterio_queda_tensao
                        continue
                    elif motor and percent_delta_tensao_com_partida > queda_tensao_partida:
                        criterio = criterio_queda_tensao_partida
                        continue
                    else:

                        secao_cabo_fase = i.tb_reca_id_sec_nc.tb_sec_nc_mm2
                        corrente = 0
                        for j in conducao_corrente:
                            if (j.tb_cap_con_c_id_sec_nc.tb_sec_nc_mm2 - delta_float) < secao_cabo_fase < (
                                    j.tb_cap_con_c_id_sec_nc.tb_sec_nc_mm2 + delta_float):
                                corrente = j.tb_cap_con_c_corrente * fator_agrupamento * fator_temperatura
                                secao_cabo_neutro = calcula_cabo_neutro(sistema.tb_sis_lig_tipo, secao_cabo_fase,
                                                                        harmonicos,
                                                                        conducao_corrente, corrente)
                                secao_cabo_terra = calcula_cabo_terra(sistema.tb_sis_lig_tipo, secao_cabo_fase)
                                if secao_cabo_neutro or secao_cabo_neutro == 0:
                                    resistencia_cabo_fase_calc = i
                                    if secao_cabo_neutro == 0:
                                        if material_condutor == material_cobre:
                                            ikmin = (0.8 * tensao) / (
                                                    1.5 * fator_ro_cobre * 2 * comprimento / secao_cabo_fase)
                                        else:
                                            ikmin = (0.8 * tensao) / (
                                                    1.5 * fator_ro_aluminio * 2 * comprimento / secao_cabo_fase)
                                    else:

                                        resistencia_cabo_fase = TbResistenciasCabos.objects.filter(tb_reca_id_tpc_bt=cabo,
                                                                                                   tb_reca_tipo=tipo_cabo_resistencia,
                                                                                                   tb_reca_num_condu_carregados=condutor_carregados,
                                                                                                   tb_reca_id_con_ca_uni=conformacao_unipolar,
                                                                                                   tb_reca_id_espa_ca=espacamento_unipolar,
                                                                                                   tb_reca_tipo_condu=material_condutor,
                                                                                                   tb_reca_id_sec_nc__tb_sec_nc_mm2__gt=(
                                                                                                           secao_cabo_fase - delta_float),
                                                                                                   tb_reca_id_sec_nc__tb_sec_nc_mm2__lt=(
                                                                                                           secao_cabo_fase + delta_float)
                                                                                                   )[first_elemet_queryset]
                                        resistencia_cabo_neutro = TbResistenciasCabos.objects.filter(tb_reca_id_tpc_bt=cabo,
                                                                                                     tb_reca_tipo=tipo_cabo_resistencia,
                                                                                                     tb_reca_num_condu_carregados=condutor_carregados,
                                                                                                     tb_reca_id_con_ca_uni=conformacao_unipolar,
                                                                                                     tb_reca_id_espa_ca=espacamento_unipolar,
                                                                                                     tb_reca_id_sec_nc__tb_sec_nc_mm2__gt=(
                                                                                                             secao_cabo_fase - delta_float),
                                                                                                     tb_reca_id_sec_nc__tb_sec_nc_mm2__lt=(
                                                                                                             secao_cabo_fase + delta_float)
                                                                                                     )[
                                            first_elemet_queryset]
                                        relacao_m = (
                                                resistencia_cabo_neutro.tb_reca_resistencia / resistencia_cabo_fase.tb_reca_resistencia)
                                        if material_condutor == material_cobre:  # calculo sugerido pela target no comentário 6.3.4.3.C
                                            ikmin = (0.8 * tensao) / (1.5 * fator_ro_cobre * (
                                                    1 + relacao_m) * comprimento / secao_cabo_fase)
                                        else:
                                            ikmin = (0.8 * tensao) / (1.5 * fator_ro_aluminio * (
                                                    1 + relacao_m) * comprimento / secao_cabo_fase)
                                    fator_k = TbFatorK.objects.filter(tb_fatk_tipo_condutor=material_condutor,
                                                                      tb_fatk_isolacao=cabo.tb_tpc_bt_material_isol)

                                    if fator_k.exists() and secao_cabo_fase <= 300:
                                        fator_k = fator_k[first_elemet_queryset].tb_fatk_fator_menor_300_mm
                                    elif fator_k.exists and secao_cabo_fase > 300:
                                        fator_k = fator_k[first_elemet_queryset].tb_fatk_fator_maior_300_mm
                                    else:
                                        fator_k = 1

                                    if not check_nao_considera_curto:
                                        if (disjuntor == 'Disjuntor Limitador') or (disjuntor == 'Limitador'):
                                            corrente_cc_calculo = corrente_cc_limitada
                                        else:
                                            corrente_cc_calculo = corrente_cc
                                        secao_curto_circuito = corrente_cc_calculo * 1000 * sqrt(
                                            tempo_acionamento_dipositivo_protecao) / fator_k

                                        if secao_cabo_fase < secao_curto_circuito:
                                            criterio = criterio_curto_circuito
                                            continue

                                    if not check_nao_considera_sobrecarga:
                                        if corrente_regulada:
                                            if not ((corrente_equipamento <= corrente_regulada) and (
                                                    corrente_regulada <= corrente * num_condutor)):
                                                criterio = criterio_sobre_carga
                                                continue
                                        else:
                                            if not ((corrente_equipamento <= corrente_disjutor) and (
                                                    corrente_disjutor <= corrente * num_condutor)):
                                                criterio = criterio_sobre_carga
                                                continue
                                    ikmin = round(ikmin, 2)
                                    if (secao_cabo_neutro > secao_cabo_fase) and uni_multi != tipo_unipolar:
                                        return {
                                            'data': f'Seção do neutro calculada ({secao_cabo_neutro} mm2) é maior que a seção de fase. Utilize cabo multipolar com seção no mínimo de {secao_cabo_neutro} mm2',
                                            'status': False}
                                    if not secao_cabo_neutro and type(secao_cabo_neutro) == bool:
                                        return {
                                            'data': f'Não foi possivel calcular seção do condutor de Neutro, verifique os parametros do calculo!',
                                            'status': False}
                                    calculo_feito = True
                                    break
                                else:
                                    calculo_neutro = True
                                    continue
                        if calculo_feito:
                            break
                if calculo_feito:
                    break

            if calculo_feito:
                if uni_multi == tipo_unipolar:
                    secao_cabo_neutro = nao_se_aplica
                    secao_cabo_terra = nao_se_aplica

                if motor:
                    tem_motor = True
                    contem_motor = 'SIM'
                else:
                    tem_motor = False
                    contem_motor = 'NÃO'
                corrente = round(corrente, 2)
                if secao_cabo_neutro == 0:
                    secao_cabo_neutro = nao_se_aplica
                else:
                    secao_cabo_neutro = f'{secao_cabo_neutro} '

                if secao_cabo_terra == 0:
                    secao_cabo_terra = nao_se_aplica
                else:
                    secao_cabo_terra = secao_cabo_terra

                if secao_minima == 0:
                    secao_nominal = valor_automatico
                    secao_minima = 2.5
                else:
                    secao_minima = secao_minima
                    secao_nominal = secao_minima
                if not numero_condutor:
                    numero_condutor = valor_automatico
                dados_saida = {
                    'sec_nom_cond': secao_nominal,
                    'sec_min_cond': secao_minima,
                    'sobrecarga': None,
                    'queda_ten_partida': round(percent_delta_tensao_com_partida, 2),
                    'fator_pot_reg': fator_potencia,
                    'fator_pot_circ_partida': fator_potencia_partida,
                    'sec_nom_cond_fase': secao_cabo_fase,
                    'crit_dimen': criterio,
                    'num_cond_calc': numero_de_condutores_calculado,
                    'capacidade_corrente': corrente,
                    'fator_correcao_agrup': fator_agrupamento,
                    'fator_correcao_temp': fator_temperatura,
                    'resistencia_ca': resistencia_cabo_fase_calc.tb_reca_resistencia,
                    'reatancia': resistencia_cabo_fase_calc.tb_reca_reatancia,
                    'queda_tensao_efetiva': round(percent_delta_tensao_sem_partida, 2),
                    'ikmin': ikmin,
                    'diam_min': round(secao_curto_circuito, 2),
                    'sec_neutro': secao_cabo_neutro,
                    'sec_terra': secao_cabo_terra
                }
                ObjDadosEntrada = registra_dados_entrada_calc_cabos_bt(datas_entrada, **kwargs)
                ObjDadosSaida = registra_dados_saida(ObjDadosEntrada, dados_saida)
                ObjCalc = None
                if not rev_control:
                    ObjProj = TbProjeto.objects.get(pk=datas_entrada['project'])
                    ObjCalc = register_calc_in_proj(ObjProj, ObjDadosSaida)
                path_arq = fill_excel_calc_br(ObjDadosSaida, tem_motor, ObjCalc, projeto=datas_entrada['project']) if not rev_control else fill_excel_calc_br(
                    ObjDadosSaida, tem_motor, ObjCalc, rev_control, id_lig=datas_entrada['id_lig'], projeto=datas_entrada['project'])
                ObjMemorialCalc = TbMemorialCalculo(tb_mem_calc_path_file=path_arq)
                ObjMemorialCalc.save()
                ObjDadosSaida.tb_calc_rs_id_memorial_calc = ObjMemorialCalc
                ObjDadosSaida.save()
                data_return = ObjDadosSaida.pk if rev_control else ObjCalc.pk
                return {'data': data_return, 'status': True}

        return {'data': f'Calculo não foi feito critério: {criterio}', 'status': False}
    except Exception as e:
        print(e)

def verifica_tipo_cabo_unipolar_multipolar(ObjTipoCabo: TbTipoCabosBt, tipo_condutor):
    if tipo_condutor == tipo_unipolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_unipolar or
                                           ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_isolado):
        return True
    if tipo_condutor == tipo_bipolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_bipolar):
        return True
    if tipo_condutor == tipo_tripolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_tripolar):
        return True
    if (tipo_condutor == tipo_tetrapolar or tipo_condutor == tipo_pentapolar or tipo_condutor == tipo_tripolar_bl) and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_tetrapolar):
        return True
    return False


def calcula_cabo_neutro(sistema, secao_fase, harmonico, lista_condutor, corrente_com_fatores):
    """
    Função baseada no item 6.2.6.2 da NBR 5410:2004
    :param corrente_com_fatores:float() -> valor da corrente calculada já com fatores
    :param lista_condutor: queryset() -> lista com objetos de TbCapacidadeConduCorrente
    :param sistema: str() -> informação do sistema usado no calculo
    :param secao_fase: float() -> valor da seção do cabo de fase calculado
    :param harmonico: float() -> porcentagem de harmonicos de calculo
    :return: float() -> valor da seção do cabo de neutro
    """
    if sistema in [monofasico_neutro, monofasico_neutro_terra]:  # monofasico tem a mesma seção
        return secao_fase
    elif sistema in [bifasico_neutro, bifasico_neutro_terra] and harmonico < harmonico_33_porcento:
        return secao_fase
    elif sistema in [bifasico_neutro,
                     bifasico_neutro_terra] and harmonico > harmonico_33_porcento:  # bifasico com harmonico > 33% é o caso especial
        lista_condutor = calc_neutro_harmonico_especial(lista_condutor, harmonico, 'BIFASICO', corrente_com_fatores)
        if lista_condutor:
            secao = lista_condutor[first_element].tb_cap_con_c_id_sec_nc
            return secao.tb_sec_nc_mm2
        else:
            return False
    elif sistema in [trifasico_neutro,
                     trifasico_neutro_terra] and harmonico_33_porcento > harmonico > harmonico_15_porcento:
        return secao_fase
    elif sistema in [trifasico_neutro, trifasico_neutro_terra] and harmonico <= harmonico_15_porcento:
        if (secao_fase - delta_float) <= 25:  # tirado da tabela 48 da nbr 5410:2004
            return secao_fase
        elif (35 < (secao_fase + delta_float)) and (35 > (secao_fase - delta_float)):
            return 25.0
        elif (50 < (secao_fase + delta_float)) and (50 > (secao_fase - delta_float)):
            return 25.0
        elif (70 < (secao_fase + delta_float)) and (70 > (secao_fase - delta_float)):
            return 35.0
        elif (95 < (secao_fase + delta_float)) and (95 > (secao_fase - delta_float)):
            return 50.0
        elif (120 < (secao_fase + delta_float)) and (120 > (secao_fase - delta_float)):
            return 70.0
        elif (150 < (secao_fase + delta_float)) and (150 > (secao_fase - delta_float)):
            return 70.0
        elif (185 < (secao_fase + delta_float)) and (185 > (secao_fase - delta_float)):
            return 95.0
        elif (240 < (secao_fase + delta_float)) and (240 > (secao_fase - delta_float)):
            return 120.0
        elif (300 < (secao_fase + delta_float)) and (300 > (secao_fase - delta_float)):
            return 150.0
        elif (400 < (secao_fase + delta_float)) and (400 > (secao_fase - delta_float)):
            return 185.0
        else:  # não tem na norma porém para casos onde o cabo é maior do que 400 mm será usado a regra do condutor de proteção na tabela 58 da nbr 5410:2004
            secao = TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gt=secao_fase / 2)
            if secao:
                return secao[first_elemet_queryset].tb_sec_nc_mm2
            else:
                return secao_fase
    elif sistema in [trifasico_neutro,
                     trifasico_neutro_terra] and harmonico_15_porcento < harmonico < harmonico_33_porcento:
        return secao_fase
    elif sistema in [trifasico_neutro,
                     trifasico_neutro_terra] and harmonico > harmonico_33_porcento:  # bifasico com harmonico > 33% é o caso especial
        lista_condutor = calc_neutro_harmonico_especial(lista_condutor, harmonico, 'TRIFASICO', corrente_com_fatores)
        if lista_condutor:
            secao = lista_condutor[first_element].tb_cap_con_c_id_sec_nc
            return secao.tb_sec_nc_mm2
        else:
            return False
    else:  # opção quando não tem condutor de neutro
        return 0


def calc_neutro_harmonico_especial(lista_cabos, harmonico, tipo_circuito, corrente_com_fatores):
    """
    Função baseada no Anexo F da norma NBR 5410:2004
    :param corrente_com_fatores: float() -> valor da corrente calculada já com fatores
    :param tipo_circuito: str() ('BIFASICO', 'TRIFASICO')
    :param lista_cabos: queryset() -> lista com objetos de TbCapacidadeConduCorrente
    :param harmonico: float() -> porcentagem de harmonicos de calculo
    :return: queryset() -> lista com objetos dos cabos filtrados pelo Anexo F
    """
    fator_multiplicacao_corrente_harmonico = 1
    if harmonico_33_porcento <= harmonico <= harmonico_35_porcento:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.15
        else:
            fator_multiplicacao_corrente_harmonico = 1.15
    elif harmonico_36_porcento <= harmonico <= harmonico_40_porcento:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.19
        else:
            fator_multiplicacao_corrente_harmonico = 1.19
    elif harmonico_41_porcento <= harmonico <= harmonico_45_porcento:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.23
        else:
            fator_multiplicacao_corrente_harmonico = 1.24
    elif harmonico_46_porcento <= harmonico <= harmonico_50_porcento:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.27
        else:
            fator_multiplicacao_corrente_harmonico = 1.35
    elif harmonico_51_porcento <= harmonico <= harmonico_55_porcento:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.30
        else:
            fator_multiplicacao_corrente_harmonico = 1.45
    elif harmonico_56_porcento <= harmonico <= harmonico_60_porcento:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.34
        else:
            fator_multiplicacao_corrente_harmonico = 1.55
    elif harmonico_61_porcento <= harmonico <= harmonico_65_porcento:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.38
        else:
            fator_multiplicacao_corrente_harmonico = 1.64
    elif harmonico_66_porcento < harmonico:
        if tipo_circuito == 'BIFASICO':
            fator_multiplicacao_corrente_harmonico = 1.41
        else:
            fator_multiplicacao_corrente_harmonico = 1.73
    return [i for i in lista_cabos if
            i.tb_cap_con_c_corrente >= corrente_com_fatores * fator_multiplicacao_corrente_harmonico]


def calcula_cabo_terra(sistema, secao):
    """
    Função baseada na tabela 58 da NBR 5410:2004
    :param secao: float() -> valor da secao do cabo de fase
    :return: float() -> valor da secao do cabo de terra
    """
    if sistema in [trifasico_terra, trifasico_neutro_terra, bifasico_neutro_terra, bifasico_terra,
                   monofasico_neutro_terra, trifasico_sh]:
        if secao <= 16.0:
            return secao
        elif 16.0 < secao <= 35.0:
            return 16.0
        else:
            return TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gte=(secao / 2))[
                first_elemet_queryset].tb_sec_nc_mm2
    else:
        return 0


def fill_excel_calc_br(ObjRegistroSaida: TbCalcCabosRegistroSaida, tem_motor=False, ObjCalculo=None, rev_control=False,
                       **kwargs):
    """
    Função para preencher o template de memorial de calculos
    @param tem_motor:bool() -> True para com_motor, False para sem_motor
    @return: str() caminho com o excel criado.
    """
    list_warnings_baseboard = []
    os_num = '-'
    area_num = '-'
    projeto = '-'
    if ObjCalculo:
        projeto = ObjCalculo.tb_calculos_id_proj.tb_proj_nome
    else:
        if 'projeto' in kwargs.keys():
            projeto = kwargs['projeto']
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_os:
        os_num = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_os
        os_num = str(os_num).split(',')[0].split('.')[0]
        os_num = try_convert_to_num(os_num)
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_area:
        area_num = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_area
        area_num = str(area_num).split(',')[0].split('.')[0]
        area_num = try_convert_to_num(area_num)
    formacao_cabo = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_tipo_cabo.tb_tcl_tipo
    metodo_ref = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_modo_inst.tb_modo_inst_bt_ref_multipol
    if formacao_cabo == tipo_unipolar:
        metodo_ref = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_modo_inst.tb_modo_inst_bt_ref_unipol
    tipo_partida = nao_se_aplica
    secao_minima = valor_automatico
    secao_maxima = valor_automatico
    harmonica = nao_se_aplica
    corrente_regulada = nao_se_aplica
    corrente_limitada = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_cc_limitada if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_cc_limitada else nao_se_aplica
    queda_tensao_partida = nao_se_aplica
    tipo_da_carga = 'ALIMENTADOR'
    if tem_motor:
        tipo_da_carga = 'MOTOR'
    num_condutores = nao_se_aplica
    corrente_cc = nao_se_aplica
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_queda_tensao_partida:
        queda_tensao_partida = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_queda_tensao_partida
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_cc:
        corrente_cc = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_cc
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_tipo_partida:
        tipo_partida = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_tipo_partida
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_regulada_disp_prot:
        corrente_regulada = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_regulada_disp_prot
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_secao_minima:
        secao_minima = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_secao_minima.tb_sec_nc_mm2
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_numero_condutor:
        num_condutores = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_numero_condutor
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_secao_maxima:
        secao_maxima = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_secao_maxima.tb_sec_nc_mm2
    secao_nominal_calc = f"{int(ObjRegistroSaida.tb_calc_rs_numero_cond_calc)} x {str(ObjRegistroSaida.tb_calc_rs_sec_nom_cond_fase).replace('.', ',')}"
    if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_tipo_cabo.tb_tcl_tipo != tipo_unipolar:
        if 'N' in ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_sistema.tb_sis_lig_tipo:
            sec_neutro = ObjRegistroSaida.tb_calc_rs_sec_nom_cond_fase
            if float(ObjRegistroSaida.tb_calc_rs_secao_neutro) > float(ObjRegistroSaida.tb_calc_rs_sec_nom_cond_fase):
                list_warnings_baseboard.append(
                    f'Observação: Verificar harmônicos, seção do neutro calculada ({ObjRegistroSaida.tb_calc_rs_secao_neutro} mm²) é maior que seção de fase')
        else:
            sec_neutro = nao_se_aplica
        tipo_ligacao = ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_sistema.tb_sis_lig_tipo
        if ('T' in tipo_ligacao) or ('SH' in tipo_ligacao):
            sec_terra = ObjRegistroSaida.tb_calc_rs_secao_terra
        else:
            sec_terra = nao_se_aplica
    else:
        sec_terra = ObjRegistroSaida.tb_calc_rs_secao_terra if ObjRegistroSaida.tb_calc_rs_secao_terra else nao_se_aplica
        sec_neutro = ObjRegistroSaida.tb_calc_rs_secao_neutro if ObjRegistroSaida.tb_calc_rs_secao_neutro else nao_se_aplica
    if tem_motor:
        ws_com_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "com_motor.xlsx"
        com_motor = load_workbook(ws_com_motor)
        ws = com_motor.active
    else:
        ws_sem_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "sem_motor.xlsx"
        sem_motor = load_workbook(ws_sem_motor)
        ws = sem_motor.active
    insert_values_in_cell_and_unit(ws, 'B', 4, os_num)
    insert_values_in_cell_and_unit(ws, 'B', 5, area_num)
    insert_values_in_cell_and_unit(ws, 'F', 4, projeto)
    insert_values_in_cell_and_unit(ws, 'G', 8, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_circuito)
    insert_values_in_cell_and_unit(ws, 'G', 9, tipo_da_carga)
    insert_values_in_cell_and_unit(ws, 'G', 10,
                                   ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_modo_inst.tb_modo_inst_bt_nome)
    insert_values_in_cell_and_unit(ws, 'G', 11, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_sistema.tb_sis_lig_tipo)
    insert_values_in_cell_and_unit(ws, 'G', 12,
                                   ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_material_condutor if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_material_condutor != 'ALUMINIO' else 'ALUMÍNIO')
    insert_values_in_cell_and_unit(ws, 'G', 13,
                                   ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_cabo.tb_tpc_bt_nome_cabo)
    insert_values_in_cell_and_unit(ws, 'G', 14, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_tipo_cabo.tb_tcl_tipo)
    insert_values_in_cell_and_unit(ws, 'G', 15,
                                   secao_minima) if secao_minima == valor_automatico else insert_values_in_cell_and_unit(
        ws, 'G', 15, secao_minima, 'mm²')
    insert_values_in_cell_and_unit(ws, 'G', 16,
                                   secao_maxima) if secao_maxima == valor_automatico else insert_values_in_cell_and_unit(
        ws, 'G', 16, secao_maxima, 'mm²')
    insert_values_in_cell_and_unit(ws, 'G', 17, num_condutores)
    insert_values_in_cell_and_unit(ws, 'G', 18,
                                   ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_id_temperatura.tb_fat_cort_temperatura,
                                   '°C')
    insert_values_in_cell_and_unit(ws, 'G', 19, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_comprimento, 'm')
    insert_values_in_cell_and_unit(ws, 'G', 20, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_queda_tensao_origem, '%')
    insert_values_in_cell_and_unit(ws, 'G', 21, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_tensao, 'V')
    insert_values_in_cell_and_unit(ws, 'G', 22, float(ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_fator_agrup))
    insert_values_in_cell_and_unit(ws, 'G', 23, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente, 'A')
    insert_values_in_cell_and_unit(ws, 'G', 25, float(ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_fp or 1))
    insert_values_in_cell_and_unit(ws, 'G', 27, corrente_cc,
                                   'kA') if corrente_cc != nao_se_aplica else insert_values_in_cell_and_unit(ws, 'G',
                                                                                                             27,
                                                                                                             corrente_cc)
    insert_values_in_cell_and_unit(ws, 'G', 28,
                                   corrente_limitada) if corrente_limitada == nao_se_aplica else insert_values_in_cell_and_unit(
        ws, 'G', 28, corrente_limitada, 'kA')
    insert_values_in_cell_and_unit(ws, 'G', 29,
                                   ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_disj if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_disj else nao_se_aplica,
                                   'A')
    insert_values_in_cell_and_unit(ws, 'G', 31, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_tempo_disp_protecao,
                                   's') if not bool(
        ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_check_cc) else insert_values_in_cell_and_unit(ws, 'G', 31,
                                                                                                   nao_se_aplica)
    if tem_motor:
        insert_values_in_cell_and_unit(ws, 'G', 21, queda_tensao_partida, '%')
        insert_values_in_cell_and_unit(ws, 'G', 22, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_tensao, 'V')
        insert_values_in_cell_and_unit(ws, 'G', 23, float(ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_fator_agrup), ' ')
        insert_values_in_cell_and_unit(ws, 'G', 24, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente, 'A')
        insert_values_in_cell_and_unit(ws, 'G', 26, float(ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_fp))
        insert_values_in_cell_and_unit(ws, 'G', 28, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_partida, 'A')
        insert_values_in_cell_and_unit(ws, 'G', 29, ObjRegistroSaida.tb_calc_rs_fator_pot_circ_partida, ' ')
        insert_values_in_cell_and_unit(ws, 'G', 30, corrente_cc,
                                       'kA') if corrente_cc != nao_se_aplica else insert_values_in_cell_and_unit(ws,
                                                                                                                 'G',
                                                                                                                 30,
                                                                                                                 corrente_cc)
        insert_values_in_cell_and_unit(ws, 'G', 31, corrente_limitada,
                                       'kA') if corrente_limitada != nao_se_aplica else insert_values_in_cell_and_unit(
            ws, 'G', 31, corrente_limitada)
        insert_values_in_cell_and_unit(ws, 'G', 32,
                                       ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_disj if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_disj else nao_se_aplica,
                                       'A' if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_corrente_disj else ' ')
        insert_values_in_cell_and_unit(ws, 'G', 34, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_tempo_disp_protecao,
                                       's') if not bool(
            ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_check_cc) else insert_values_in_cell_and_unit(ws, 'G', 34,
                                                                                                       nao_se_aplica)
        insert_values_in_cell_and_unit(ws, 'G', 35, tipo_partida)
        insert_values_in_cell_and_unit(ws, 'G', 33, corrente_regulada) if corrente_regulada == nao_se_aplica else \
            insert_values_in_cell_and_unit(ws, 'G', 33, corrente_regulada, 'A')
        insert_values_in_cell_and_unit(ws, 'G', 38, secao_nominal_calc, 'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 39, ObjRegistroSaida.tb_calc_rs_crit_dimen)
        insert_values_in_cell_and_unit(ws, 'G', 40, metodo_ref)
        insert_values_in_cell_and_unit(ws, 'G', 41,
                                       f"{int(ObjRegistroSaida.tb_calc_rs_numero_cond_calc)} x {str(ObjRegistroSaida.tb_calc_rs_capacidade_corrente).replace('.', ',')}",
                                       'A')
        insert_values_in_cell_and_unit(ws, 'G', 42, float(ObjRegistroSaida.tb_calc_rs_fator_correcao_agrup))
        insert_values_in_cell_and_unit(ws, 'G', 43, ObjRegistroSaida.tb_calc_rs_fator_correcao_temp)
        insert_values_in_cell_and_unit(ws, 'G', 44, ObjRegistroSaida.tb_calc_rs_resistencia_ca_cond, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 45, ObjRegistroSaida.tb_calc_rs_reatancia, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 46, ObjRegistroSaida.tb_calc_rs_queda_tensao_efetiva, '%')
        insert_values_in_cell_and_unit(ws, 'G', 47, ObjRegistroSaida.tb_calc_rs_queda_ten_partida, '%')
        insert_values_in_cell_and_unit(ws, 'G', 49, ObjRegistroSaida.tb_calc_rs_diam_min, 'mm²') if not bool(
            ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_check_cc) else insert_values_in_cell_and_unit(ws, 'G', 49,
                                                                                                       nao_se_aplica)
        insert_values_in_cell_and_unit(ws, 'G', 50,
                                       sec_neutro) if sec_neutro == nao_se_aplica else insert_values_in_cell_and_unit(
            ws, 'G', 50, sec_neutro, 'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 51,
                                       sec_terra) if sec_terra == nao_se_aplica else insert_values_in_cell_and_unit(ws,
                                                                                                                    'G',
                                                                                                                    51,
                                                                                                                    sec_terra,
                                                                                                                    'mm²')
    else:
        insert_values_in_cell_and_unit(ws, 'G', 24, ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_harmonico,
                                       '%') if ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_harmonico else insert_values_in_cell_and_unit(
            ws, 'G', 24, nao_se_aplica)
        insert_values_in_cell_and_unit(ws, 'G', 32, tipo_partida)
        insert_values_in_cell_and_unit(ws, 'G', 30, corrente_regulada) if corrente_regulada == nao_se_aplica else \
            insert_values_in_cell_and_unit(ws, 'G', 30, corrente_regulada, 'A')
        insert_values_in_cell_and_unit(ws, 'G', 35, secao_nominal_calc, 'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 36, ObjRegistroSaida.tb_calc_rs_crit_dimen)
        insert_values_in_cell_and_unit(ws, 'G', 37, metodo_ref)
        insert_values_in_cell_and_unit(ws, 'G', 38,
                                       f"{int(ObjRegistroSaida.tb_calc_rs_numero_cond_calc)} x {str(ObjRegistroSaida.tb_calc_rs_capacidade_corrente).replace('.', ',')}",
                                       'A')
        insert_values_in_cell_and_unit(ws, 'G', 39, ObjRegistroSaida.tb_calc_rs_fator_correcao_agrup)
        insert_values_in_cell_and_unit(ws, 'G', 40, ObjRegistroSaida.tb_calc_rs_fator_correcao_temp)
        insert_values_in_cell_and_unit(ws, 'G', 41, ObjRegistroSaida.tb_calc_rs_resistencia_ca_cond, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 42, ObjRegistroSaida.tb_calc_rs_reatancia, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 43, ObjRegistroSaida.tb_calc_rs_queda_tensao_efetiva, '%')
        insert_values_in_cell_and_unit(ws, 'G', 44, ObjRegistroSaida.tb_calc_rs_diam_min, 'mm²') if not bool(
            ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_check_cc) else insert_values_in_cell_and_unit(ws, 'G', 44,
                                                                                                       nao_se_aplica)
        insert_values_in_cell_and_unit(ws, 'G', 45,
                                       sec_neutro) if sec_neutro == nao_se_aplica else insert_values_in_cell_and_unit(
            ws, 'G', 45, sec_neutro, 'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 46,
                                       sec_terra) if sec_terra == nao_se_aplica else insert_values_in_cell_and_unit(ws,
                                                                                                                    'G',
                                                                                                                    46,
                                                                                                                    sec_terra,
                                                                                                                    'mm²')
    if bool(ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_sobrecarga):
        list_warnings_baseboard.append('Não considerado criterio de sobrecarga')
    if bool(ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_check_cc):
        list_warnings_baseboard.append('Não considerado criterio de curto circuito')
    if len(list_warnings_baseboard) > 0:
        warnings_in_baseboard(ws, tem_motor, list_warnings_baseboard)
    if tem_motor:
        if rev_control:
            file_name = f"lig_{kwargs.get('id_lig')}.xlsx"
            dir_file = os.path.join(return_dir_save_memorial_calc_rev_control(os_num, area_num), file_name)
        else:
            hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
            arquivo = os.path.splitext(ws_com_motor)
            file_name = 'A1Calc_' + hora + f'_{ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_circuito}' + arquivo[1]
            dir_file = os.path.join(retorna_diretorio_memorial_calculo_bt(ObjCalculo), file_name)
        com_motor.save(str(dir_file))
    else:
        if rev_control:
            file_name = f"lig_{kwargs.get('id_lig')}.xlsx"
            dir_file = os.path.join(return_dir_save_memorial_calc_rev_control(os_num, area_num), file_name)
        else:
            hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
            arquivo = os.path.splitext(ws_sem_motor)
            file_name = 'A1Calc_' + hora + f'_{ObjRegistroSaida.tb_calc_rs_id_re.tb_calc_re_circuito}' + arquivo[1]
            dir_file = os.path.join(retorna_diretorio_memorial_calculo_bt(ObjCalculo), file_name)
        sem_motor.save(str(dir_file))
    return dir_file


def fill_excel_calc_MT(ObjRegistroSaida: TbCalcCabosMtRegistroSaida, tem_motor=False, ObjCalculo=None,
                       rev_control=False, **kwargs):
    """
    Função para preencher o template de memorial de calculos
    @param tem_motor:bool() -> True para com_motor, False para sem_motor
    @return: str() caminho com o excel criado.
    """
    os_num = '-'
    area_num = '-'
    if ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_os:
        os_num = ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_os
        os_num = str(os_num).split(',')[0].split('.')[0]
        os_num = try_convert_to_num(os_num)
    if ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_area:
        area_num = ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_area

    secao_blindagem = ObjRegistroSaida.tb_calc_rs_mt_criterio_curto_blind

    formacao_cabo = discover_formacao_cabo_mt(
        ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tipo_cabo_uni_multi)
    if tem_motor:
        ws_com_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "com_motor_MT.xlsx"
        com_motor = load_workbook(ws_com_motor)
        ws = com_motor.active
    else:
        ws_sem_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "sem_motor_MT.xlsx"
        sem_motor = load_workbook(ws_sem_motor)
        ws = sem_motor.active
    index_projeto = 'F4'
    dist_cabos = ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tipo_cabo_uni_multi if \
        ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tipo_cabo_uni_multi == '2D' or \
        ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tipo_cabo_uni_multi == '13cm' or \
        ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tipo_cabo_uni_multi == '20cm' else nao_se_aplica
    try:
        ws[index_projeto] = '-' if not ObjCalculo else ObjCalculo.tb_calculos_mt_id_proj.tb_proj_nome
    except IndexError:
        pass
    insert_values_in_cell_and_unit(ws, 'B', 4, os_num)
    insert_values_in_cell_and_unit(ws, 'B', 5, area_num)
    insert_values_in_cell_and_unit(ws, 'G', 8, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_circuito)
    insert_values_in_cell_and_unit(ws, 'G', 9,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_mod_inst_mt.tb_mod_inst_mt_nome)
    insert_values_in_cell_and_unit(ws, 'G', 10,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tensao_nominal, 'kV')
    insert_values_in_cell_and_unit(ws, 'G', 11,
                                   f'{int(ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_ten_imt.tb_ten_imt_tensao_min) / 1000}/{int(ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_ten_imt.tb_ten_imt_tensao_max) / 1000}',
                                   'kV')
    insert_values_in_cell_and_unit(ws, 'G', 12,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_tpc_mt.tb_tpc_mt_nome_cabo)
    insert_values_in_cell_and_unit(ws, 'G', 13, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_material)
    insert_values_in_cell_and_unit(ws, 'G', 14,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_tpc_mt.tb_tpc_mt_temp_max_continuo,
                                   '°C')
    insert_values_in_cell_and_unit(ws, 'G', 15,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_fat_cort_mt.tb_fat_cort_mt_temperatura,
                                   '°C')
    insert_values_in_cell_and_unit(ws, 'G', 16,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_queda_tensao_nominal, '%')
    insert_values_in_cell_and_unit(ws, 'G', 17,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_corrente_nominal, 'A')
    insert_values_in_cell_and_unit(ws, 'G', 18, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_fp_nominal)
    insert_values_in_cell_and_unit(ws, 'G', 19, "2,5", 'K.m/W')
    insert_values_in_cell_and_unit(ws, 'G', 20, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_comprimento,
                                   'm')
    insert_values_in_cell_and_unit(ws, 'G', 21,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_corrente_curto_circuito,
                                   'kA')
    insert_values_in_cell_and_unit(ws, 'G', 22, 'PRENSADA')
    insert_values_in_cell_and_unit(ws, 'G', 23,
                                    ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_num_cond_fase) if ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_num_cond_fase else insert_values_in_cell_and_unit(
                                    ws, 'G', 23, valor_automatico)
    insert_values_in_cell_and_unit(ws, 'G', 24,
                                   ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_sec_nc_min.tb_sec_nc_mm2 if ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_sec_nc_min else valor_automatico)
    insert_values_in_cell_and_unit(ws, 'G', 25, formacao_cabo)
    insert_values_in_cell_and_unit(ws, 'G', 26, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_fator_terra_resis, ' ')
    if tem_motor:

        insert_values_in_cell_and_unit(ws, 'G', 27,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_corrente_partida, 'A')
        insert_values_in_cell_and_unit(ws, 'G', 28,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_fp_partida)
        insert_values_in_cell_and_unit(ws, 'G', 29,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_queda_tensao_partida,
                                       '%')
        insert_values_in_cell_and_unit(ws, 'G', 30,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tipo_partida)

        # insert_values_in_cell_and_unit(ws, 'G', 31, nao_se_aplica) if not bool(
        #     ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_check_blind) else insert_values_in_cell_and_unit(
        #     ws, 'G', 31, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_icc_terra, 'A')
        # insert_values_in_cell_and_unit(ws, 'G', 32, nao_se_aplica) if not bool(
        #     ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_check_blind) else insert_values_in_cell_and_unit(
        #     ws, 'G', 32, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tempo_icc_terra, 's')
        insert_values_in_cell_and_unit(ws, 'G', 33,
                                       f'{ObjRegistroSaida.tb_calc_rs_mt_num_condutores} x {ObjRegistroSaida.tb_calc_rs_mt_sec_nom.tb_sec_nc_mm2}',
                                       'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 34, ObjRegistroSaida.tb_calc_rs_mt_criterio)
        insert_values_in_cell_and_unit(ws, 'G', 35, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_ref)
        insert_values_in_cell_and_unit(ws, 'G', 36,
                                       f"{ObjRegistroSaida.tb_calc_rs_mt_num_condutores} x {str(round(ObjRegistroSaida.tb_calc_rs_mt_corrente_calculada, 2)).replace('.', ',')}",
                                       'A')
        # insert_values_in_cell_and_unit(ws, 'G', 38,
        #                                ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_num_cond_fase) if ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_num_cond_fase else insert_values_in_cell_and_unit(
        #     ws, 'G', 38, valor_automatico)

        insert_values_in_cell_and_unit(ws, 'G', 37,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_fator_agrupamento)
        insert_values_in_cell_and_unit(ws, 'G', 38,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_fat_cort_mt.tb_fat_cort_mt_fator)
        insert_values_in_cell_and_unit(ws, 'G', 39, ObjRegistroSaida.tb_calc_rs_mt_resistencia, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 40, ObjRegistroSaida.tb_calc_rs_mt_reatancia, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 41, round(ObjRegistroSaida.tb_calc_rs_mt_queda_ten_nominal, 2), '%')
        insert_values_in_cell_and_unit(ws, 'G', 42, round(ObjRegistroSaida.tb_calc_rs_mt_queda_ten_partida, 2), '%')
        insert_values_in_cell_and_unit(ws, 'G', 43, '6,0', 'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 44, nao_se_aplica) if not bool(
            ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_check_blind) else insert_values_in_cell_and_unit(
            ws, 'G', 44, secao_blindagem, 'mm²')
    else:

        # insert_values_in_cell_and_unit(ws, 'G', 29, nao_se_aplica) if not bool(
        #     ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_check_blind) else insert_values_in_cell_and_unit(
        #     ws, 'G', 29, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_icc_terra, 'A')
        # insert_values_in_cell_and_unit(ws, 'G', 30, nao_se_aplica) if not bool(
        #     ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_check_blind) else insert_values_in_cell_and_unit(
        #     ws, 'G', 30, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_tempo_icc_terra, 's')
        insert_values_in_cell_and_unit(ws, 'G', 29,
                                       f'{ObjRegistroSaida.tb_calc_rs_mt_num_condutores} x {ObjRegistroSaida.tb_calc_rs_mt_sec_nom.tb_sec_nc_mm2}',
                                       'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 30, ObjRegistroSaida.tb_calc_rs_mt_criterio)
        insert_values_in_cell_and_unit(ws, 'G', 31, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_ref)
        insert_values_in_cell_and_unit(ws, 'G', 32,
                                       f"{ObjRegistroSaida.tb_calc_rs_mt_num_condutores} x {str(round(ObjRegistroSaida.tb_calc_rs_mt_corrente_calculada, 2)).replace('.', ',')}",
                                       'A')
        insert_values_in_cell_and_unit(ws, 'G', 33,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_fator_agrupamento)
        insert_values_in_cell_and_unit(ws, 'G', 34,
                                       ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_id_fat_cort_mt.tb_fat_cort_mt_fator)
        insert_values_in_cell_and_unit(ws, 'G', 35, ObjRegistroSaida.tb_calc_rs_mt_resistencia, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 36, ObjRegistroSaida.tb_calc_rs_mt_reatancia, 'Ω/km')
        insert_values_in_cell_and_unit(ws, 'G', 37, round(ObjRegistroSaida.tb_calc_rs_mt_queda_ten_nominal, 2), '%')
        insert_values_in_cell_and_unit(ws, 'G', 38, '6,0', 'mm²')
        insert_values_in_cell_and_unit(ws, 'G', 39, nao_se_aplica) if not bool(
            ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_check_blind) else insert_values_in_cell_and_unit(
            ws, 'G', 39, secao_blindagem, 'mm²')
    warning_in_baseboard_mt(ws, tem_motor, ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_check_blind)
    if tem_motor:
        if rev_control:
            file_name = f"lig_{kwargs.get('id_lig')}.xlsx"
            dir_file = os.path.join(return_dir_save_memorial_calc_rev_control(os_num, area_num), file_name)
        else:
            hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
            arquivo = os.path.splitext(ws_com_motor)
            file_name = 'A1Calc_' + hora + f'_{replace_special_caracs_for_(str(ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_circuito))}' + arquivo[1]
            dir_file = os.path.join(retorna_diretorio_memorial_calculo_mt(ObjCalculo), file_name)
        com_motor.save(str(dir_file))
    else:
        if rev_control:
            file_name = f"lig_{kwargs.get('id_lig')}.xlsx"
            dir_file = os.path.join(return_dir_save_memorial_calc_rev_control(os_num, area_num), file_name)
        else:
            hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
            arquivo = os.path.splitext(ws_sem_motor)
            file_name = 'A1Calc_' + hora + f'_{replace_special_caracs_for_(str(ObjRegistroSaida.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_circuito))}' + arquivo[1]
            dir_file = os.path.join(retorna_diretorio_memorial_calculo_mt(ObjCalculo), file_name)
        sem_motor.save(str(dir_file))
    return dir_file


def replace_special_caracs_for_(str_replace):
    specials_caracs = r" !\"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"
    str_return = ''
    for carac in str_replace:
        if carac in specials_caracs:
            carac = '_'
        str_return += carac
    return str_return


def retorna_diretorio_memorial_calculo_bt(ObjCalculo):
    """
    Retorna o diretorio que vai ser guardado o memorial de calculo livre pela pessoa
    param id_person: Id da pessoa em TbPerson no a1hub
    return: String do diretorio
    """
    path_proj = os.path.join(dir_path_livre, ObjCalculo.tb_calculos_id_proj.tb_proj_nome)
    if not os.path.isdir(path_proj):
        os.mkdir(path_proj)
    path_bt_proj = os.path.join(path_proj, 'BT')
    if not os.path.isdir(path_bt_proj):
        os.mkdir(path_bt_proj)
    return path_bt_proj


def retorna_diretorio_memorial_calculo_mt(ObjCalculo):
    """
    Retorna o diretorio que vai ser guardado o memorial de calculo livre pela pessoa
    param id_person: Id da pessoa em TbPerson no a1hub
    return: String do diretorio
    """
    path_proj = os.path.join(dir_path_livre, ObjCalculo.tb_calculos_mt_id_proj.tb_proj_nome)
    if not os.path.isdir(path_proj):
        os.mkdir(path_proj)
    path_bt_proj = os.path.join(path_proj, 'MT')
    if not os.path.isdir(path_bt_proj):
        os.mkdir(path_bt_proj)
    return path_bt_proj


def discover_formacao_cabo_mt(formacao_in_db):
    formacao_return = 'UNIPOLAR'
    if formacao_in_db == 'Trip':
        formacao_return = 'MULTIPOLAR'
    return formacao_return


def create_table_f_agrup_nbr(ObjMI: TbModoInstalacaoBt):
    """
    Funçãozinha para montar a tabela de fator de agrupamento de acordo com o modo de instalação
    param ObjMI: Objeto de TbModoInstalacaoBt
    return table_f_agrup: Tabela de fator de agrupamento com seus respectivos dados
    """
    ObjRef = TbFatorAgrupMi.objects.get(tb_f_agrup_mi_id_mi_bt=ObjMI).tb_f_agrup_mi_id_ref
    search_value_9_a_20 = TbFatorAgrup.objects.filter(tb_f_agrup_id_ref=ObjRef,
                                                      tb_f_agrup_id_num_cir__tb_num_circuitos_start=9,
                                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=None)
    value_9_a_20 = None
    if search_value_9_a_20:
        value_9_a_20 = str(search_value_9_a_20[first_elemet_queryset].tb_f_agrup_value).replace('.', ',')
    table_f_agrup = {
        '1': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=1,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=1).tb_f_agrup_value).replace('.', ','),
        '2': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=2,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=2).tb_f_agrup_value).replace('.', ','),
        '3': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=3,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=3).tb_f_agrup_value).replace('.', ','),
        '4': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=4,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=4).tb_f_agrup_value).replace('.', ','),
        '5': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=5,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=5).tb_f_agrup_value).replace('.', ','),
        '6': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=6,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=6).tb_f_agrup_value).replace('.', ','),
        '7': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=7,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=7).tb_f_agrup_value).replace('.', ','),
        '8': str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=8,
                                      tb_f_agrup_id_num_cir__tb_num_circuitos_fim=8).tb_f_agrup_value).replace('.', ','),
        '9/11': value_9_a_20 if value_9_a_20 else str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef,
                                                                           tb_f_agrup_id_num_cir__tb_num_circuitos_start=9,
                                                                           tb_f_agrup_id_num_cir__tb_num_circuitos_fim=11).tb_f_agrup_value).replace('.', ','),
        '12/15': value_9_a_20 if value_9_a_20 else str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef,
                                                                            tb_f_agrup_id_num_cir__tb_num_circuitos_start=12,
                                                                            tb_f_agrup_id_num_cir__tb_num_circuitos_fim=15).tb_f_agrup_value).replace('.', ','),
        '16/19': value_9_a_20 if value_9_a_20 else str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef,
                                                                            tb_f_agrup_id_num_cir__tb_num_circuitos_start=16,
                                                                            tb_f_agrup_id_num_cir__tb_num_circuitos_fim=19).tb_f_agrup_value).replace('.', ','),
        '20': value_9_a_20 if value_9_a_20 else str(TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef,
                                                                         tb_f_agrup_id_num_cir__tb_num_circuitos_start=20,
                                                                         tb_f_agrup_id_num_cir__tb_num_circuitos_fim=None).tb_f_agrup_value).replace('.', ','),
        'ref_num': ObjRef.tb_f_agrup_ref_num,
        'desc': ObjRef.tb_f_agrup_ref_desc
    }
    return table_f_agrup


def convert_str_empty_for_none(value):
    """
    Converte strings vazias em None
    param value: Valor para ser verificado e convertido
    return value: se era uma string vazia vai retornar o valor convertido
    """
    if value == '' or value == '0':
        value = None
    return value


def registra_dados_entrada_calc_cabos_bt(datas_calc, **kwargs):
    """
    Registra todos os dados de entrada de calculos bt
    param id_person: Id da pessoa que fez o calculo
    param datas_calc: Dicionario com dados que veio do front
    return: None
    """
    ObjManeiraInstalar = TbModoInstalacaoBt.objects.get(pk=datas_calc['id_maneira_instalacao'])
    ObjSistema = TbSistemaLigacao.objects.get(pk=datas_calc['id_sistema'])
    ObjCabo = TbTipoCabosBt.objects.get(pk=datas_calc['id_cabo'])
    ObjConformacao = None
    if not (datas_calc['id_conformacao'] == '0' or datas_calc['id_conformacao'] == None or datas_calc[
        'id_conformacao'] == 0):
        ObjConformacao = TbConformacaoCabosUnipolar.objects.get(pk=datas_calc['id_conformacao'])
    ObjTipoCabo = TbTipoCaboLigacao.objects.get(pk=datas_calc['id_uni_multi'])
    ObjTemperatura = TbFatorCorrecaoTemperatura.objects.get(pk=datas_calc['id_temperatura'])
    ObjDistanciaUnipolar = None
    if not (datas_calc['id_unipolar_espacameno'] == '0' or datas_calc['id_unipolar_espacameno'] == None or datas_calc[
        'id_unipolar_espacameno'] == 0):
        ObjDistanciaUnipolar = TbEspacamentoCabos.objects.get(pk=datas_calc['id_unipolar_espacameno'])
    ObjSecaoMin = None
    ObjSecaoMax = None
    if not (datas_calc['secao_minima'] == '0' or datas_calc['secao_minima'] == None or datas_calc['secao_minima'] == 0):
        ObjSecaoMin = TbSecaoNominalCabos.objects.get(pk=datas_calc['secao_minima'])
    if not (datas_calc['secao_maxima'] == '0' or datas_calc['secao_maxima'] == None or datas_calc['secao_maxima'] == 0):
        ObjSecaoMax = TbSecaoNominalCabos.objects.get(pk=datas_calc['secao_maxima'])

    try:
        if datas_calc['corrente_partida'] in ['', '0', None]:
            corrente_partida = convert_str_empty_for_none(datas_calc['corrente_partida'])
        else:
            corrente_partida = str(int(np.round(float(datas_calc['corrente_partida']), decimals=0)))

        if datas_calc['corrente_cc'] in ['', '0', None]:
            corrente_cc = convert_str_empty_for_none(datas_calc['corrente_cc'])
        else:
            corrente_cc = str(int(np.round(float(datas_calc['corrente_cc']), decimals=0)))


        registro_dados_entrada = TbCalcCabosRegistroEntrada(tb_calc_re_os=datas_calc['os'],
                                                            tb_calc_re_area=datas_calc['area'],
                                                            tb_calc_re_id_modo_inst=ObjManeiraInstalar,
                                                            tb_calc_re_id_sistema=ObjSistema, tb_calc_re_id_cabo=ObjCabo,
                                                            tb_calc_re_id_conformacao=ObjConformacao,
                                                            tb_calc_re_comprimento=convert_str_empty_for_none(datas_calc['comprimento']),
                                                            tb_calc_re_id_tipo_cabo=ObjTipoCabo,
                                                            tb_calc_re_id_temperatura=ObjTemperatura,
                                                            tb_calc_re_tensao=datas_calc['tensao'],
                                                            tb_calc_re_corrente=str(int(np.round(float(datas_calc['corrente']), decimals=0))), # !
                                                            tb_calc_re_corrente_partida=corrente_partida, # !
                                                            tb_calc_re_fator_agrup=datas_calc['fator_agrupamento'],
                                                            tb_calc_re_corrente_cc=corrente_cc, # !
                                                            tb_calc_re_corrente_cc_limitada=convert_str_empty_for_none(datas_calc['corrente_cc_limitada']), # !
                                                            #tb_calc_re_corrente_cc_limitada=convert_str_empty_for_none(str(int(np.round(float(datas_calc['corrente_cc_limitada']), decimals=0)))), # !
                                                            tb_calc_re_tempo_disp_protecao=datas_calc['tempo_disp_protecao'] if datas_calc['tempo_disp_protecao'] else 0.000001,
                                                            tb_calc_re_queda_tensao_origem=datas_calc['queda_tensao_origem'],
                                                            tb_calc_re_queda_tensao_partida=convert_str_empty_for_none(datas_calc['queda_tensao_partida']),
                                                            tb_calc_re_id_unipolar_espacamento=ObjDistanciaUnipolar,
                                                            tb_calc_re_e_motor=int(datas_calc['e_motor']),
                                                            tb_calc_re_id_secao_minima=ObjSecaoMin,
                                                            tb_calc_re_id_secao_maxima=ObjSecaoMax,
                                                            tb_calc_re_numero_condutor=convert_str_empty_for_none(datas_calc['numero_condutor']),
                                                            tb_calc_re_harmonico=convert_str_empty_for_none(datas_calc['harmonico']),
                                                            tb_calc_re_fp=convert_str_empty_for_none(datas_calc['fator_potencia']),
                                                            tb_calc_re_fp_partida=convert_str_empty_for_none(datas_calc['fator_potencia_partida']),
                                                            tb_calc_re_material_condutor=datas_calc['material_condutor'],
                                                            tb_calc_re_disj=datas_calc['disjuntor'],
                                                            tb_calc_re_e_equilibrado=int(datas_calc['e_desequilibrado']),
                                                            # tb_calc_re_corrente_disj=datas_calc['corrente_disjutor'],
                                                            tb_calc_re_corrente_disj=str(int(np.round(float(datas_calc['corrente_disjutor']), decimals=0))) if datas_calc['corrente_disjutor'] is not None else datas_calc['corrente_disjutor'], # !
                                                            tb_calc_re_tipo_partida=datas_calc['tipo_partida'],
                                                            #tb_calc_re_corrente_regulada_disp_prot=datas_calc['corrente_regulada'],
                                                            tb_calc_re_corrente_regulada_disp_prot=str(int(np.round(float(datas_calc['corrente_regulada']), decimals=0))) if datas_calc['corrente_disjutor'] is not None else datas_calc['corrente_regulada'], # !
                                                            tb_calc_re_circuito=datas_calc['circuito'],
                                                            tb_calc_re_tempo_livre=int(datas_calc['checkbox_tempo_livre']) if datas_calc['checkbox_tempo_livre'] else None,
                                                            tb_calc_re_sobrecarga=datas_calc['checkbox_sobrecarga'],
                                                            tb_calc_re_check_cc=datas_calc['checkbox_cc'])
        if 'calc_selected' in kwargs and 'method' in kwargs:
            if kwargs['method'] == 'update':
                ObjCalc = TbCalculos.objects.get(pk=kwargs['calc_selected'])
                registro_dados_entrada.pk = ObjCalc.tb_calculos_id_rs.tb_calc_rs_id_re.tb_calc_re_id
        registro_dados_entrada.save()
        return registro_dados_entrada
    except Exception as e:
        print(e)

def registra_dados_saida(ObjDadosEntrada: TbCalcCabosRegistroEntrada, datas_saida):
    """
    Registra os dados de saida dos calculos para gerar os memoriais a partir do registro
    param ObjDadosEntrada: Objeto de TbCalcCabosRegistroEntrada
    param datas_saida: Dicionario com os dados de saida para registrar na tabela
    return ObjDadosSaida: Objeto de TbCalcCabosRegistroSaida
    """
    if datas_saida['sec_nom_cond'] == valor_automatico:
        datas_saida['sec_nom_cond'] = None
    if datas_saida['sec_min_cond'] == valor_automatico:
        datas_saida['sec_min_cond'] = None
    if datas_saida['sec_terra'] == nao_se_aplica:
        datas_saida['sec_terra'] = None
    if datas_saida['sec_neutro'] == nao_se_aplica:
        datas_saida['sec_neutro'] = None
    id_saida = TbCalcCabosRegistroSaida.objects.filter(tb_calc_rs_id_re=ObjDadosEntrada)
    if id_saida.exists():
        id_saida = id_saida[first_element_queryset]
        id_saida = id_saida.pk
    else:
        id_saida = None
    ObjDadosSaida = TbCalcCabosRegistroSaida(pk=id_saida,
                                             tb_calc_rs_id_re=ObjDadosEntrada,
                                             tb_calc_rs_sec_nom_cond=datas_saida['sec_nom_cond'],
                                             tb_calc_rs_sec_min_cond=datas_saida['sec_min_cond'],
                                             tb_calc_rs_sobrecarga=datas_saida['sobrecarga'],
                                             tb_calc_rs_queda_ten_partida=np.round(datas_saida['queda_ten_partida'], decimals=1),
                                             tb_calc_rs_fator_pot_reg=datas_saida['fator_pot_reg'],
                                             tb_calc_rs_fator_pot_circ_partida=datas_saida['fator_pot_circ_partida'],
                                             tb_calc_rs_sec_nom_cond_fase=datas_saida['sec_nom_cond_fase'],
                                             tb_calc_rs_crit_dimen=datas_saida['crit_dimen'],
                                             tb_calc_rs_numero_cond_calc=datas_saida['num_cond_calc'],
                                             # tb_calc_rs_capacidade_corrente=datas_saida['capacidade_corrente'],
                                             tb_calc_rs_capacidade_corrente=str(int(np.round(float(datas_saida['capacidade_corrente']), decimals=0))), # !
                                             tb_calc_rs_fator_correcao_agrup=datas_saida['fator_correcao_agrup'],
                                             tb_calc_rs_fator_correcao_temp=datas_saida['fator_correcao_temp'],
                                             tb_calc_rs_resistencia_ca_cond=datas_saida['resistencia_ca'],
                                             tb_calc_rs_reatancia=datas_saida['reatancia'],
                                             tb_calc_rs_queda_tensao_efetiva=np.round(datas_saida['queda_tensao_efetiva'], decimals=1),
                                             tb_calc_rs_ikmin=datas_saida['ikmin'],
                                             tb_calc_rs_diam_min=datas_saida['diam_min'],
                                             tb_calc_rs_secao_neutro=datas_saida['sec_neutro'],
                                             tb_calc_rs_secao_terra=datas_saida['sec_terra'])
    ObjDadosSaida.save()
    return ObjDadosSaida


def boleano_pra_sim_ou_nao(value_boolean):
    """
    Transforma valores boleanos em sim ou não
    param value_boolean: Valor que vai se basear para dar a resposta
    return sim_nao: sim ou não
    """
    sim_nao = 'NÃO'
    if value_boolean:
        sim_nao = 'SIM'
    return sim_nao


def new_proj_project_control(name_proj, checkbox_config, cols_use_bt, cols_use_mt):
    """
    Pequena função para criação de um novo projeto em ProjectControlCalcCabos
    param name_proj: nome do projeto que está querendo criar
    return msg_return: String com o status da criação
    """
    search_name_exists = TbProjeto.objects.filter(tb_proj_nome=name_proj)
    if search_name_exists:
        msg_return = 'Esse nome de projeto ja está em uso!'
        ObjNewProj = None
    else:
        ObjNewProj = TbProjeto(tb_proj_nome=name_proj, tb_proj_status='ATIVO', tb_proj_ocultar='NÃO',
                               tb_proj_data_criacao=datetime.utcnow() - relativedelta(hours=3))
        ObjNewProj.save()
        configure_export_resumo_proj('BT', cols_use_bt, ObjNewProj.pk, checkbox_config)
        configure_export_resumo_proj('MT', cols_use_mt, ObjNewProj.pk, checkbox_config)
        msg_return = f'Projeto {name_proj} criado!!'
    return {'Obj': ObjNewProj, 'msg': msg_return}

def configure_export_resumo_proj(nivel_tensao, cols_selected, id_proj, last_checkbox):
    """
    Registra as colunas que irão ser utilizadas na exportação dos calculos
    @param nivel_tensao: Nivel da tensao Bt ou Mt
    @type nivel_tensao: str
    @param cols_selected: Lista com as colunas que vão ser utilizadas na exportação
    @type cols_selected: list
    @param id_proj: id do projeto selecionado
    @type id_proj: int
    @return: None
    @rtype: None
    """
    ObjProj = TbProjeto.objects.get(pk=id_proj)
    ObjConfigExport = return_tb_config_export_resumo_bt(ObjProj) if nivel_tensao == 'BT' else return_tb_config_export_resumo_mt(ObjProj)
    dict_map = map_fields_with_desc_export_bt if nivel_tensao == 'BT' else map_fields_with_desc_export_mt
    for desc in dict_map:
        field_value = 1 if desc in cols_selected else 0
        ObjConfigExport.__dict__[dict_map[desc]] = field_value
    if nivel_tensao == 'BT':
        ObjConfigExport.tb_ce_resumo_checkbox = last_checkbox if last_checkbox != '' else None
    else:
        ObjConfigExport.tb_ce_resumo_mt_checkbox = last_checkbox if last_checkbox != '' else None
    ObjConfigExport.save()


def return_tb_config_export_resumo_bt(ObjProj: TbProjeto):
    """
    Entrega o objeto de TbConfigExportResumoBt
    @param ObjProj: objeto do projeto que vai ser feita a configuração
    @type ObjProj: object
    @return: objeto de TbConfigExportResumoBt
    @rtype: object
    """
    search_obj = TbConfigExportResumoBt.objects.filter(tb_ce_resumo_id_proj=ObjProj)
    if search_obj:
        ObjConfigExportResumoBt = search_obj[first_elemet_queryset]
    else:
        ObjConfigExportResumoBt = TbConfigExportResumoBt(tb_ce_resumo_id_proj=ObjProj)
    ObjConfigExportResumoBt.save()
    return ObjConfigExportResumoBt


def return_tb_config_export_resumo_mt(ObjProj: TbProjeto):
    """
    Entrega o objeto de TbConfigExportResumoMt
    @param ObjProj: objeto do projeto que vai ser feita a configuração
    @type ObjProj: object
    @return: objeto de TbConfigExportResumoMt
    @rtype: object
    """
    search_obj = TbConfigExportResumoMt.objects.filter(tb_ce_resumo_mt_id_proj=ObjProj)
    if search_obj:
        ObjConfigExportResumoMt = search_obj[first_elemet_queryset]
    else:
        ObjConfigExportResumoMt = TbConfigExportResumoMt(tb_ce_resumo_mt_id_proj=ObjProj)
    ObjConfigExportResumoMt.save()
    return ObjConfigExportResumoMt


def copy_content_proj_project_control(ObjProjCopy: TbProjeto, ObjProjPaste: TbProjeto):
    """
    Copia o conteudo de um Projeto para outro
    param ObjProjCopy: Objeto de TbProjeto (Projeto que o usuario copiou)
    param ObjProjPaste: Objeto de TbProjeto (Projeto onde o usuario vai colar o copiado)
    return msg_return: Mensagem de status da função
    """
    search_calc_bt_exists_in_proj_paste = TbCalculos.objects.filter(tb_calculos_id_proj=ObjProjPaste)
    search_calc_mt_exists_in_proj_paste = TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProjPaste)
    if search_calc_bt_exists_in_proj_paste:
        for ObjCalc in search_calc_bt_exists_in_proj_paste:
            ObjCalc.delete()
    if search_calc_mt_exists_in_proj_paste:
        for ObjCalcMt in search_calc_mt_exists_in_proj_paste:
            ObjCalcMt.delete()
    search_calc_bt_exists_in_proj_copy = TbCalculos.objects.filter(tb_calculos_id_proj=ObjProjCopy)
    search_calc_mt_exists_in_proj_copy = TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProjCopy)
    if search_calc_bt_exists_in_proj_copy:
        for ObjCalc in search_calc_bt_exists_in_proj_copy:
            ObjRegistrosSaida = ObjCalc.tb_calculos_id_rs
            register_copy = TbCalculos(tb_calculos_id_rs=ObjRegistrosSaida, tb_calculos_id_proj=ObjProjPaste)
            register_copy.save()
    if search_calc_mt_exists_in_proj_copy:
        for ObjCalcMt in search_calc_mt_exists_in_proj_copy:
            ObjRegistrosSaida = ObjCalcMt.tb_calculos_mt_id_rs_mt
            register_copy_mt = TbCalculosMt(tb_calculos_mt_id_rs_mt=ObjRegistrosSaida,
                                            tb_calculos_mt_id_proj=ObjProjPaste)
            register_copy_mt.save()
    return f'Calculos copiados do Projeto {ObjProjCopy.tb_proj_nome} para {ObjProjPaste.tb_proj_nome}!'


def register_logs_project_control(ObjProj: TbProjeto, acao, id_person):
    """
    Registra os logs de ações dentro de Project Control
    param ObjProj: Objeto de TbProjeto que foi feita a ação
    param acao: Ação que foi feita no projeto
    param id_person: id da pessoa que fez a ação no projeto
    return: None
    """
    register_log = TbProjetoLogs(tb_proj_logs_id_proj=ObjProj, tb_proj_logs_data=datetime.now(), tb_proj_logs_acao=acao,
                                 tb_proj_logs_id_person=id_person)
    register_log.save()


def register_calc_in_proj(ObjProj: TbProjeto, ObjRs: TbCalcCabosRegistroSaida):
    """
    Registra calculo no projeto, se o circuito ja for existente dentro do projeto pega esse calculo e atualiza,
    se o circuito for novo ai cria
    param ObjProj: Objeto de TbProjeto (projeto selecionado pelo usuario no front)
    param ObjRs: Objeto de TbCalcCabosRegistroSaida (registros de saida do calculo feito)
    return ObjCalc: Objeto de TbCalculos
    """

    ObjCalc = TbCalculos.objects.update_or_create(tb_calculos_id_rs=ObjRs, tb_calculos_id_proj=ObjProj)
    ObjCalc = ObjCalc[first_element]
    return ObjCalc


def create_dict_front_calc_exists(ObjRe: TbCalcCabosRegistroEntrada):
    """
    Cria um dicionario dos dados de entrada de uma forma que o front consiga interpretar e preencher todos os formularios conforme enviados
    @param ObjRe: Objeto de TbCalcCabosRegistroEntrada
    @type ObjRe: object
    @return: dicionario montadin
    @rtype: dict
    """
    tipo_carga = 'ALIMENTADOR'
    if bool(ObjRe.tb_calc_re_e_motor) == True:
        tipo_carga = 'MOTOR'
    conformacao = None
    dist_uni = None
    secao_minima = None
    secao_maxima = None
    if ObjRe.tb_calc_re_id_conformacao:
        conformacao = ObjRe.tb_calc_re_id_conformacao.pk
    if ObjRe.tb_calc_re_id_unipolar_espacamento:
        dist_uni = ObjRe.tb_calc_re_id_unipolar_espacamento.pk
    if ObjRe.tb_calc_re_id_secao_minima:
        secao_minima = ObjRe.tb_calc_re_id_secao_minima.pk
    if ObjRe.tb_calc_re_id_secao_maxima:
        secao_maxima = ObjRe.tb_calc_re_id_secao_maxima.pk
    return {
        'os': ObjRe.tb_calc_re_os,
        'area': ObjRe.tb_calc_re_area,
        'circuito': ObjRe.tb_calc_re_circuito,
        'modo_inst': ObjRe.tb_calc_re_id_modo_inst.pk,
        'sistema': ObjRe.tb_calc_re_id_sistema.pk,
        'cabo': ObjRe.tb_calc_re_id_cabo.pk,
        'conform': conformacao,
        'comprimento': ObjRe.tb_calc_re_comprimento,
        'tipo_cabo': ObjRe.tb_calc_re_id_tipo_cabo.pk,
        'temperatura': ObjRe.tb_calc_re_id_temperatura.pk,
        'tensao': ObjRe.tb_calc_re_tensao,
        'corrente': ObjRe.tb_calc_re_corrente,
        'corrente_partida': ObjRe.tb_calc_re_corrente_partida,
        'f_agrup': ObjRe.tb_calc_re_fator_agrup,
        'corrente_cc': ObjRe.tb_calc_re_corrente_cc,
        'corrente_cc_limitada': ObjRe.tb_calc_re_corrente_cc_limitada,
        'temp_disp_prot': ObjRe.tb_calc_re_tempo_disp_protecao,
        'queda_tensao_origem': ObjRe.tb_calc_re_queda_tensao_origem,
        'queda_tensao_partida': ObjRe.tb_calc_re_queda_tensao_partida,
        'espacamento_uni': dist_uni,
        'tipo_carga': tipo_carga,
        'secao_minima': secao_minima,
        'secao_maxima': secao_maxima,
        'num_cond': ObjRe.tb_calc_re_numero_condutor,
        'harmonicos': ObjRe.tb_calc_re_harmonico,
        'fp': ObjRe.tb_calc_re_fp,
        'fp_partida': ObjRe.tb_calc_re_fp_partida,
        'material_cond': ObjRe.tb_calc_re_material_condutor,
        'dp': ObjRe.tb_calc_re_disj,
        'desequilibrado': bool(ObjRe.tb_calc_re_e_equilibrado),
        'corrente_dp': ObjRe.tb_calc_re_corrente_disj,
        'tipo_partida': ObjRe.tb_calc_re_tipo_partida,
        'corrente_regulada': ObjRe.tb_calc_re_corrente_regulada_disp_prot,
        'checkbox_tempo_livre': bool(ObjRe.tb_calc_re_tempo_livre) if ObjRe.tb_calc_re_tempo_livre else None,
        'checkbox_sobrecarga': ObjRe.tb_calc_re_sobrecarga,
        'checkbox_cc': ObjRe.tb_calc_re_check_cc,
    }


def registra_dados_entrada_mt(datas_calc):
    """
    Registra os dados de entrada no banco
    @param datas_calc: Dados de entrada que vieram do front
    @type datas_calc: dict
    @return: Objeto dos dados registrados
    @rtype: object
    """
    try:
        ObjModoInst = TbModoInstalacaoMt.objects.get(pk=datas_calc['ManeiraInstalar'])
        ObjClasseTensao = TbTensaoIsolMt.objects.get(pk=datas_calc['ClassVoltage'])
        ObjTipoCaboMt = TbTipoCabosMt.objects.get(pk=datas_calc['Cabo'])
        ObjTemperatura = TbFatorCorrecaoTemperaturaMt.objects.get(pk=datas_calc['TemperaturaAmbiente'])
        ObjSecMin = None
        ObjSecMax = None
        if convert_str_empty_for_none(datas_calc['SecaoMin']):
            ObjSecMin = TbSecaoNominalCabos.objects.get(pk=datas_calc['SecaoMin'])
        if convert_str_empty_for_none(datas_calc['SecaoMax']):
            ObjSecMax = TbSecaoNominalCabos.objects.get(pk=datas_calc['SecaoMax'])
        ObjBlindagem = TbBlindagem.objects.get(pk=datas_calc['Blindagem'])
        ObjDadosEntradaMt = TbCalcCabosMtRegistroEntrada(tb_calc_re_mt_circuito=datas_calc['Circuito'],
                                                         tb_calc_re_mt_os=datas_calc['OS'],
                                                         tb_calc_re_mt_area=datas_calc['Area'],
                                                         tb_calc_re_mt_tipo_carga=datas_calc['TipoCarga'],
                                                         tb_calc_re_mt_id_mod_inst_mt=ObjModoInst,
                                                         tb_calc_re_mt_tensao_nominal=datas_calc['TensaoServico'],
                                                         tb_calc_re_mt_id_ten_imt=ObjClasseTensao,
                                                         tb_calc_re_mt_id_tpc_mt=ObjTipoCaboMt,
                                                         tb_calc_re_mt_id_fat_cort_mt=ObjTemperatura,
                                                         tb_calc_re_mt_material=datas_calc['Material'],
                                                         tb_calc_re_mt_comprimento=datas_calc['Comprimento'],
                                                         tb_calc_re_mt_queda_tensao_nominal=datas_calc['QuedaTensao'],
                                                         # tb_calc_re_mt_corrente_nominal=datas_calc['CorrenteProjeto'],
                                                         tb_calc_re_mt_corrente_nominal=str(int(np.round(float(datas_calc['CorrenteProjeto']), decimals=0))), # !
                                                         tb_calc_re_mt_fp_nominal=datas_calc['FPNominal'],
                                                         tb_calc_re_mt_queda_tensao_partida=convert_str_empty_for_none(
                                                             datas_calc['QuedaTensaoPartida']),
                                                         tb_calc_re_mt_corrente_partida=convert_str_empty_for_none(datas_calc['CorrentePartida']),
                                                         # tb_calc_re_mt_corrente_partida=convert_str_empty_for_none(str(int(np.round(float(datas_calc['CorrentePartida']), decimals=0)))), # !
                                                         tb_calc_re_mt_fp_partida=convert_str_empty_for_none(
                                                             datas_calc['FPPartida']),
                                                         # tb_calc_re_mt_corrente_curto_circuito=datas_calc['CorrenteCC'],
                                                         tb_calc_re_mt_corrente_curto_circuito=str(int(np.round(float(datas_calc['CorrenteCC']), decimals=0))), # !
                                                         tb_calc_re_mt_tempo_atuacao_cc=datas_calc['TempoCorrenteCC'],
                                                         tb_calc_re_mt_id_sec_nc_min=ObjSecMin,
                                                         tb_calc_re_mt_id_sec_nc_max=ObjSecMax,
                                                         tb_calc_re_mt_fator_agrupamento=datas_calc['FatorAgrupamento'],
                                                         tb_calc_re_mt_fator_terra_resis=datas_calc['fator_resist_term'],
                                                         tb_calc_re_mt_fator_terra_dist=datas_calc['fator_dist_terra'],
                                                         tb_calc_re_mt_id_blin=ObjBlindagem,
                                                         tb_calc_re_mt_ref=datas_calc['ref'],
                                                         tb_calc_re_mt_tipo_cabo_uni_multi=datas_calc['TipoCabo'],
                                                         tb_calc_re_mt_tipo_partida=datas_calc['tipo_partida'],
                                                         tb_calc_re_mt_icc_terra=convert_str_empty_for_none(
                                                             datas_calc['icc_fase']),
                                                         tb_calc_re_mt_tempo_icc_terra=convert_str_empty_for_none(
                                                             datas_calc['tempo_icc']),
                                                         tb_calc_re_mt_check_blind=bool(datas_calc['check_blind']),
                                                         tb_calc_re_mt_check_exposto=bool(datas_calc['CheckBoxSol']),
                                                         tb_calc_re_mt_num_cond_fase=datas_calc['numero_condutores'])
        ObjDadosEntradaMt.save()
        return ObjDadosEntradaMt
    except Exception as e:
        print(e)
# str(int(np.round(float(datas_saida['capacidade_corrente']), decimals=0)))
def registra_dados_saida_mt(ObjDadosEntrada: TbCalcCabosMtRegistroEntrada, datas_calc):
    """
    Registra os dados de saida do calculo
    @param ObjDadosEntrada: Dados da entrada que ele está vinculado
    @type ObjDadosEntrada: object
    @param datas_calc: Dicionario com os dados de saida
    @type datas_calc: dict
    @return: Objeto dos dados de saida pronto e registrado
    @rtype: object
    """
    ObjDadosSaida = TbCalcCabosMtRegistroSaida(tb_calc_rs_mt_id_calc_re_mt=ObjDadosEntrada,
                                               tb_calc_rs_mt_sec_nom=datas_calc['secao_calculada'],
                                               tb_calc_rs_mt_num_condutores=datas_calc['num_cond'],
                                               tb_calc_rs_mt_queda_ten_nominal=datas_calc['tensao_nominal'],
                                               tb_calc_rs_mt_queda_ten_partida=convert_str_empty_for_none(
                                                   datas_calc['tensao_partida']),
                                               # tb_calc_rs_mt_corrente_calculada=datas_calc['corrente_calculada'],
                                               tb_calc_rs_mt_corrente_calculada=str(int(np.round(float(datas_calc['corrente_calculada']), decimals=0))), # !
                                               tb_calc_rs_mt_criterio=datas_calc['criterio'],
                                               tb_calc_rs_mt_resistencia=datas_calc['resistencia'],
                                               tb_calc_rs_mt_reatancia=datas_calc['reatancia'],
                                               tb_calc_rs_mt_bool_secao_blind=datas_calc['check_blind'],
                                               tb_calc_rs_mt_criterio_curto=datas_calc['secao_crit_curto'],
                                               tb_calc_rs_mt_criterio_curto_blind=round(
                                                   float(datas_calc['secao_crit_curto_blind']), 2))
    ObjDadosSaida.save()
    return ObjDadosSaida


def register_calc_mt_in_proj(ObjProj: TbProjeto, ObjRs: TbCalcCabosMtRegistroSaida, id_calc, method):
    """
    Registra um calculo dentro do projeto
    @param ObjProj: Projeto selecionado pelo usuario
    @type ObjProj: object
    @param ObjRs: Dados de saida registrados pelo calculo
    @type ObjRs: object
    @return: Objeto de calculo
    @rtype: object
    """
    if method == 'update':
        ObjCalcMt = TbCalculosMt.objects.get(pk=id_calc)
        ObjCalcMt.tb_calculos_mt_id_rs_mt = ObjRs
    else:
        search_circuit_exists_in_proj = TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProj,
                                                                    tb_calculos_mt_id_rs_mt__tb_calc_rs_mt_id_calc_re_mt__tb_calc_re_mt_circuito=
                                                                    ObjRs.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_circuito)
        if search_circuit_exists_in_proj:
            ObjCalcMt = search_circuit_exists_in_proj[first_elemet_queryset]
            ObjCalcMt.tb_calculos_mt_id_rs_mt = ObjRs
        else:
            ObjCalcMt = TbCalculosMt(tb_calculos_mt_id_rs_mt=ObjRs, tb_calculos_mt_id_proj=ObjProj)
    ObjCalcMt.save()
    return ObjCalcMt



def create_dict_front_calc_exists_in_mt(ObjDadosEntrada: TbCalcCabosMtRegistroEntrada):
    """
    Pega o dado de entrada e entrega de forma que o front consiga interpretar
    @param ObjDadosEntrada: Objeto de TbCalcCabosMtRegistroEntrada
    @type ObjDadosEntrada: object
    @return: Dicionario montadinho
    @rtype: dict
    """
    if ObjDadosEntrada.tb_calc_re_mt_ref in list_mt_abrigado:
        exp = cabo_abrigado
    elif ObjDadosEntrada.tb_calc_re_mt_ref in list_mt_enterrados:
        exp = cabo_enterrado
    else:
        exp = cabo_exposto
    return {
        'circuito': ObjDadosEntrada.tb_calc_re_mt_circuito,
        'os': ObjDadosEntrada.tb_calc_re_mt_os,
        'area': ObjDadosEntrada.tb_calc_re_mt_area,
        'tipo_carga': ObjDadosEntrada.tb_calc_re_mt_tipo_carga,
        'modo_inst': ObjDadosEntrada.tb_calc_re_mt_id_mod_inst_mt.pk,
        'tensao_proj': ObjDadosEntrada.tb_calc_re_mt_tensao_nominal,
        'classe_tensao': ObjDadosEntrada.tb_calc_re_mt_id_ten_imt.pk,
        'cabo': ObjDadosEntrada.tb_calc_re_mt_id_tpc_mt.pk,
        'blindagem': ObjDadosEntrada.tb_calc_re_mt_id_blin.pk,
        'tipo_cabo': ObjDadosEntrada.tb_calc_re_mt_tipo_cabo_uni_multi,
        'temperatura': ObjDadosEntrada.tb_calc_re_mt_id_fat_cort_mt.pk,
        'material': ObjDadosEntrada.tb_calc_re_mt_material,
        'comprimento': ObjDadosEntrada.tb_calc_re_mt_comprimento,
        'queda_tensao_max': ObjDadosEntrada.tb_calc_re_mt_queda_tensao_nominal,
        'corrente_proj': ObjDadosEntrada.tb_calc_re_mt_corrente_nominal,
        'fp': ObjDadosEntrada.tb_calc_re_mt_fp_nominal,
        'f_agrup': ObjDadosEntrada.tb_calc_re_mt_fator_agrupamento,
        'corrente_cc': ObjDadosEntrada.tb_calc_re_mt_corrente_curto_circuito,
        'tempo_atuacao_cc': ObjDadosEntrada.tb_calc_re_mt_tempo_atuacao_cc,
        'fator_dist_terra': ObjDadosEntrada.tb_calc_re_mt_fator_terra_dist,
        'fator_resist_termica': ObjDadosEntrada.tb_calc_re_mt_fator_terra_resis,
        'secao_min': ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_min.pk if ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_min else '0',
        'secao_max': ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_max.pk if ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_max else '0',
        'queda_tensao_partida': ObjDadosEntrada.tb_calc_re_mt_queda_tensao_partida if ObjDadosEntrada.tb_calc_re_mt_queda_tensao_partida else '',
        'corrente_partida': ObjDadosEntrada.tb_calc_re_mt_corrente_partida if ObjDadosEntrada.tb_calc_re_mt_corrente_partida else '',
        'fp_partida': ObjDadosEntrada.tb_calc_re_mt_fp_partida if ObjDadosEntrada.tb_calc_re_mt_fp_partida else '',
        'exp': exp,
        'tipo_partida': ObjDadosEntrada.tb_calc_re_mt_tipo_partida,
        'check_blind': bool(ObjDadosEntrada.tb_calc_re_mt_check_blind),
        'icc_fase': ObjDadosEntrada.tb_calc_re_mt_icc_terra if ObjDadosEntrada.tb_calc_re_mt_icc_terra else '',
        'tempo_icc': ObjDadosEntrada.tb_calc_re_mt_tempo_icc_terra if ObjDadosEntrada.tb_calc_re_mt_tempo_icc_terra else '',
        'check_sol': ObjDadosEntrada.tb_calc_re_mt_check_exposto,
        'numero_condutores': ObjDadosEntrada.tb_calc_re_mt_num_cond_fase
    }


def insert_values_in_cell_and_unit(sheet_excel, letter_col, line_number, value, unit=None):
    """
    Insere seus valores e respectivas unidades de medidaa do mesmo
    @param sheet_excel: Folha do excel aberta
    @type sheet_excel: Worksheet
    @param letter_col: Letra que indica a coluna
    @type letter_col: str
    @param line_number: Número da linha
    @type line_number: int
    @param value: Valor que vai pra dentro da celula
    @param unit: unidade de medida
    @type unit: str
    @return: None
    @rtype: None
    """
    try:
        if isinstance(value, float):
            # Trata valor float
            value_in_cell = str(value).replace('.', ',')
        elif isinstance(value, int):
            # Trata valor int
            value_in_cell = int(value)
        elif isinstance(value, str):
            # Trata valor string
            value_in_cell = value
        else:
            value_in_cell = 0
    except ValueError:
        value_in_cell = value
    sheet_excel[f'{letter_col}{str(line_number)}'] = value_in_cell
    if unit:
        sheet_excel[f'H{line_number}'] = unit


def warning_in_baseboard_mt(sheet_excel, motor, blind_checked):
    line_start = 42
    if motor:
        line_start = 47
    sheet_excel[f'B{line_start}'].font = openpyxl.styles.Font(bold=True)
    # sheet_excel[f'B{line_start}'].alignment = openpyxl.styles.Alignment(wrapText=True)
    if blind_checked:
        msg_cell = 'Considerada blindagem aterrada nas duas extremidades (valor comercial padronizado da blindagem é 6 mm2)'
    else:
        msg_cell = 'OBSERVAÇÃO: Considerada blindagem aterrada em uma das extremidades (valor comercial padronizado da blindagem é 6 mm2)'
    sheet_excel[f'B{line_start}'] = msg_cell


def warnings_in_baseboard(sheet_excel, motor, list_phrases):
    """
    Insere as frases no rodape do arquivo excel
    @param sheet_excel: Folha do excel que está aberta
    @type sheet_excel: Worksheet
    @param motor: Informa se é motor ou não
    @type motor: bool
    @param list_phrases: Lista com as frases que vão para o ropade
    @type list_phrases: list
    @return: None
    @rtype: None
    """
    line_start = 49
    if motor:
        line_start = 53
    for count, phrase in enumerate(list_phrases):
        line = line_start + count
        sheet_excel[f'B{line}'] = phrase
        sheet_excel[f'B{line}'].font = openpyxl.styles.Font(bold=True)


def return_dir_save_memorial_calc_rev_control(os_num, area):
    dir_path_memoriais_config_cc = os.path.join(dir_path_htdocs, name_path_memoriais_config_cc)
    if not os.path.exists(dir_path_memoriais_config_cc):
        os.mkdir(dir_path_memoriais_config_cc)
    dir_path_os = os.path.join(dir_path_memoriais_config_cc, str(os_num))
    if not os.path.exists(dir_path_os):
        os.mkdir(dir_path_os)
    dir_path_area_in_os = os.path.join(dir_path_os, str(area))
    if not os.path.exists(dir_path_area_in_os):
        os.mkdir(dir_path_area_in_os)
    ObjArea = TbArea.objects.get(tb_area_id_os_p=TbOsProjeto.objects.get(tb_os_p_num=os_num),tb_area_nome=area)
    search_area_rev_control = TbAreaRevControl.objects.filter(tb_area_rc_id_area=ObjArea)
    if search_area_rev_control:
        rev_use = search_area_rev_control[first_element_queryset].tb_area_rc_rev + 1
    else:
        ObjAreaRevControl = TbAreaRevControl(tb_area_rc_id_area=ObjArea, tb_area_rc_rev=1)
        ObjAreaRevControl.save()
        rev_use = ObjAreaRevControl.tb_area_rc_rev
    dir_path_rev_in_area = os.path.join(dir_path_area_in_os, f'rev_{rev_use}')
    if not os.path.exists(dir_path_rev_in_area):
        os.mkdir(dir_path_rev_in_area)
    return dir_path_rev_in_area


@shared_task(bind=True, name='calc_cabos.utils.convert_excel_file_to_pdf')
def convert_excel_file_to_pdf(self, list_files, projeto, capa, nivel_tensao, debug=False):
    """
    Função dedicada a exportar arquivos Microsoft excel para o formato PDF e mergealos
    """

    tmp = create_path()  # cria pasta temporaria
    if '.pdf' in capa:  # Adiciona capa a pasta temporária e renomeia
        if not os.path.exists(('\\').join(capa.split('\\')[:-1]) + '\\' + r'1a.pdf'):
            new_name = ('\\').join(capa.split('\\')[:-1]) + '\\' + r'1a.pdf'
            os.rename(capa, new_name)

    if not debug:
        progress = ProgressRecorder(convert_excel_file_to_pdf)
        progress.set_progress(1, 5, 'Abrindo aplicação Excel')

    # Abre a aplicação Microsoft Excel
    excel = client.Dispatch("Excel.Application", pythoncom.CoInitialize())
    excel.Visible = True
    for index, file in enumerate(list_files):
        if os.path.isfile(file):
            if not debug:
                progress.set_progress(2, 5, 'Convertendo para PDF - ' + str(index) + ' de ' + str(len(list_files)))

            # Abre o arquivo Excel
            name_file = file.split('\\')[-1].split('.xlsx')[0]  # pega somente o nome do arquivo, sem a extensão
            sheets = excel.Workbooks.Open(file)
            work_sheets = sheets.Worksheets[1]
            work_sheets.PageSetup.PaperSize = DMPAPER_A4  # seta tamanho A3 para folha, com base em: https://learn.microsoft.com/pt-br/windows/win32/intl/paper-sizes?redirectedfrom=MSDN

            # Exporta arquivo para PDF e salva na pasta temporária
            work_sheets.ExportAsFixedFormat(0, ('\\').join(capa.split('\\')[:-1]) + '\\' + name_file + r'.pdf')
            sheets.Close(True)

    # Função brabíssima que mescla os PDFs, gerando o book
    if not debug:
        progress.set_progress(3, 5, 'Agrupando arquivos')
    book = PdfFileWriter()  # Cria variável do book
    list_dir, path = path_format(('\\').join(capa.split('\\')[:-1]))
    list_dir.sort()
    pasta_pdfs = [f.lower() for f in list_dir]
    for pdf in pasta_pdfs:  # Varre pdf por pdf e insere no book
        if '.pdf' in pdf:
            try:
                pdf_reader = PdfFileReader(os.path.join(path, pdf), strict=False)
                if pdf_reader.isEncrypted:
                    pdf_reader.decrypt('')
                for page in range(pdf_reader.getNumPages()):  # Varre as páginas do pdf em questão
                    book.addPage(pdf_reader.getPage(page))
            except Exception as ex:  # Não mescla caso tenha ocorrido erro, contudo não trava o usuário por conta de um único arquivo
                print(ex)
    if not debug:
        progress.set_progress(4, 5, 'Salvando arquivo')
    file_out = os.path.join(tmp, 'Book_projeto_' + projeto + '_' + nivel_tensao + '.pdf')
    with open(file_out, 'wb') as fh:  # Cria o book na pasta
        book.write(fh)
    settings_pdf(file_out)
    return file_out


def register_cables_pricing(dict_price, person):
    """
    Função cadastra, exclui e atualiza precificação de cabos
    """
    obj_custo = TbCalcCabosPrice.objects.filter(tb_calc_cabos_price_id_per=person,
                                                tb_calc_cabos_price_secao=int(dict_price['secao_cabo']),
                                                tb_calc_cabos_price_tipo_cabo=dict_price['tipo_cabo'],
                                                tb_calc_cabos_price_cl_isol=int(dict_price['classe_isolamento']),
                                                tb_calc_cabos_price_mat_cond=dict_price['material_condutor'],
                                                tb_calc_cabos_price_tipo_isol_cond=dict_price['tipo_isol_temperatura'])

    if obj_custo.exists():
        rev = obj_custo.last()
        obj_custo = TbCalcCabosPrice(tb_calc_cabos_price_rev=rev.tb_calc_cabos_price_rev + 1,
                                     tb_calc_cabos_price_data=datetime.now(),
                                     tb_calc_cabos_price_id_per=person,
                                     tb_calc_cabos_price_secao=int(dict_price['secao_cabo']),
                                     tb_calc_cabos_price_tipo_cabo=dict_price['tipo_cabo'],
                                     tb_calc_cabos_price_cl_isol=int(dict_price['classe_isolamento']),
                                     tb_calc_cabos_price_mat_cond=dict_price['material_condutor'],
                                     tb_calc_cabos_price_tipo_isol_cond=dict_price['tipo_isol_temperatura'],
                                     tb_calc_cabos_price_custo_metro=float(dict_price['inputPrice']))
        obj_custo.save()

        return 'Precificação Atualizada'

    else:
        obj_custo = TbCalcCabosPrice(tb_calc_cabos_price_rev=0,
                                     tb_calc_cabos_price_data=datetime.now(),
                                     tb_calc_cabos_price_id_per=person,
                                     tb_calc_cabos_price_secao=int(dict_price['secao_cabo']),
                                     tb_calc_cabos_price_tipo_cabo=dict_price['tipo_cabo'],
                                     tb_calc_cabos_price_cl_isol=int(dict_price['classe_isolamento']),
                                     tb_calc_cabos_price_mat_cond=dict_price['material_condutor'],
                                     tb_calc_cabos_price_tipo_isol_cond=dict_price['tipo_isol_temperatura'],
                                     tb_calc_cabos_price_custo_metro=float(dict_price['inputPrice']))
        obj_custo.save()

        return 'Precificação cadastrada'


@shared_task(bind=True, name='calc_cabos.utils.plan_register_cables_pricing')
def plan_register_cables_pricing(self, file, person, debug=False):
    """
    Esta função percorre o modelo Excel de precificações
    e cadastra os valores conforme a validação do preenchimento
    """
    txt_tmp_path = os.path.join(create_path(), 'errors_precificacao_cabos.txt')
    txt_of_errors = open(txt_tmp_path, 'w+')
    try:
        document = pandas.read_excel(file, header=4).dropna(axis=1, how='all')
    except:
        return {'status': 'erro', 'message': 'Não foi possível abrir o arquivo, pois esta diferente do padrão!'}
    default_columns = ['Seção nominal - mm²', 'Tipo do Cabo',
                       'Classe de isolamento', 'Material do Condutor',
                       'Tipo de isolação temperatura', 'Custo por metro (R$)']

    if list(document.columns)[:len(default_columns)] != default_columns:
        return {'status': 'erro', 'message': 'O Cabeçalho do arquivo que você enviou não está conforme o padrão!'}

    list_tipo_isol_temp = sorted(set([i.tb_tpc_mt_nome_cabo for i in TbTipoCabosMt.objects.all()] +
                                     [i.tb_tpc_bt_nome_cabo for i in TbTipoCabosBt.objects.all()]))

    if not debug:
        progress = ProgressRecorder(plan_register_cables_pricing)
        progress.set_progress(1, 3, 'Tratando dados arquivo Excel')

    tipo_cabo = ['UNIPOLAR', 'BIPOLAR', 'TRIPOLAR', 'TRIPOLAR+BL', 'TETRAPOLAR', 'PENTAPOLAR']
    mat_condutor = ['COBRE', 'ALUMÍNIO']
    document['secao_cabo_replace'] = [float(i.replace(',', '.')) if ',' in str(i) else i for i in
                              document['Seção nominal - mm²']]
    document['secao_cabo'] = [TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2=i)[0].pk
                              if TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2=i).exists() else np.nan
                              for i in document['secao_cabo_replace']]
    document['tipo_cabo'] = [str(i).upper() if str(i).upper() in tipo_cabo else np.nan for i in document['Tipo do Cabo']]
    try:
        document['min_classe_isolamento_mt'] = [int(float(i.split('/')[0].replace(',', '.')) * 1000)
                                                if ',' in i else
                                                int(float(i.split('/')[0]) * 1000)
                                                for i in document['Classe de isolamento']]
        document['max_classe_isolamento_mt'] = [int(float(i.split('/')[1].replace(' kV', '').replace(',', '.')) * 1000)
                                                if ',' in i else
                                                int(float(i.split('/')[1].replace(' kV', '')) * 1000)
                                                for i in document['Classe de isolamento']]
        document['classe_isolamento_mt'] = [str(TbTensaoIsolMt.objects.get(tb_ten_imt_tensao_min=i).tb_ten_imt_id)
                                            if TbTensaoIsolMt.objects.filter(tb_ten_imt_tensao_min=i) else
                                            np.nan for i in document['min_classe_isolamento_mt']]
        document['classe_isolamento_bt'] = [f'{id_virtual_cabo_bt}' if TbTipoCabosBt.objects.filter(tb_tpc_bt_isol_mim=i)
                                            else np.nan for i in document['min_classe_isolamento_mt']]
        document['classe_isolamento'] = document['classe_isolamento_bt'].fillna(document['classe_isolamento_mt'])
    except:
        txt_of_errors.write('A classe de isolação contém erros verifique o preenchimento ortográfico da planilha e tente novamente!')
        txt_of_errors.write("\n\n ******************************************************* \n\n")
        txt_of_errors.close()
        return txt_tmp_path
    document['material_condutor'] = [str(i).upper() if str(i).upper() in mat_condutor else np.nan for i in
                                     document['Material do Condutor']]
    document['tipo_isol_temperatura'] = [i if i in list_tipo_isol_temp else np.nan
                                         for i in document['Tipo de isolação temperatura']]
    document.rename(columns={'Custo por metro (R$)': 'inputPrice'}, inplace=True)

    document_selected = document[['secao_cabo', 'tipo_cabo', 'classe_isolamento',
                                  'material_condutor', 'tipo_isol_temperatura', 'inputPrice']]

    str_list = ''
    if document['secao_cabo'].isnull().any():
        nan_rows = document[document['secao_cabo'].isnull()]
        name_unique = [i.replace(',', '.') for i in nan_rows['secao_cabo_string'].unique()]
        str_list = 'Seção do cabo ' + ', '.join(name_unique)
        str_list += ' não encontrado, verifique a ortografia!'
        txt_of_errors.write(str_list)
        txt_of_errors.write("\n\n ******************************************************* \n\n")

    if document_selected['tipo_cabo'].isnull().any():
        nan_rows = document_selected[document_selected['tipo_cabo'].isnull()]
        name_unique = [i.replace(',', '.') for i in nan_rows['secao_cabo'].unique()]
        str_list = 'Tipo do cabo para seção ' + ', '.join(name_unique)
        str_list += ' não encontrado, verifique a ortografia!'
        txt_of_errors.write(str_list)
        txt_of_errors.write("\n\n ******************************************************* \n\n")

    if document_selected['material_condutor'].isnull().any():
        nan_rows = document_selected[document_selected['material_condutor'].isnull()]
        name_unique = [i.replace(',', '.') for i in nan_rows['secao_cabo'].unique()]
        str_list = 'Material do condutor para seção ' + ', '.join(name_unique)
        str_list += ' não encontrado, verifique a ortografia!'
        txt_of_errors.write(str_list)
        txt_of_errors.write("\n\n ******************************************************* \n\n")

    if document_selected['tipo_isol_temperatura'].isnull().any():
        nan_rows = document_selected[document_selected['tipo_isol_temperatura'].isnull()]
        name_unique = [i.replace(',', '.') for i in nan_rows['secao_cabo'].unique()]
        str_list = 'Tipo de isolação/temperatura para seção ' + ', '.join(name_unique)
        str_list += ' não encontrado, verifique a ortografia!'
        txt_of_errors.write(str_list)
        txt_of_errors.write("\n\n ******************************************************* \n\n")

    for index, row in document_selected.iterrows():
        register_cables_pricing(row.to_dict(), person)

        if not debug:
            progress.set_progress(2, 3, 'Salvando cadastros - ' + str(index) + ' de ' + str(len(document_selected.index)))
    txt_of_errors.close()
    if not str_list:
        return {'status': 'success', 'message': 'Planilha cadastrada com sucesso!'}
    else:
        return txt_tmp_path


@shared_task(bind=True, name='calc_cabos.utils.download_planilha_excel')
def download_planilha_excel(self, debug=False):
    """
    Função cria Fataframe com base nos dados da ultima revisão no banco
    e preenche o modelo excel em ordem crescente.
    """
    if not debug:
        progress = ProgressRecorder(download_planilha_excel)
        progress.set_progress(1, 3, 'Buscando dados no banco...')

    tensao = {**{id_virtual_cabo_bt: str(i.tb_tpc_bt_isol_mim / 1000) + '/' + str(i.tb_tpc_bt_isol_max / 1000) + ' kV'
                 for i in TbTipoCabosBt.objects.all()},
              **{i.pk: str(i.tb_ten_imt_tensao_min / 1000) + '/' + str(i.tb_ten_imt_tensao_max / 1000) + ' kV'
                 for i in TbTensaoIsolMt.objects.all()}}
    df_prices_mt = pandas.DataFrame([(float(str(k.tb_sec_nc_mm2).replace(',', '.')),
                                      i.tb_calc_cabos_price_tipo_cabo,
                                      tensao_isol,
                                      i.tb_calc_cabos_price_mat_cond,
                                      i.tb_calc_cabos_price_tipo_isol_cond,
                                      i.tb_calc_cabos_price_custo_metro)
                                     for i in TbCalcCabosPrice.objects.all().order_by('tb_calc_cabos_price_secao',
                                                                                      '-tb_calc_cabos_price_rev')
                                     for k in TbSecaoNominalCabos.objects.filter(tb_sec_nc_id=int(i.tb_calc_cabos_price_secao))
                                     for key, tensao_isol in tensao.items() if key == i.tb_calc_cabos_price_cl_isol])
    all_prices = df_prices_mt.drop_duplicates(subset=[0, 1, 2, 3, 4], keep='first')
    df_sorted = all_prices.sort_values(by=[0], ascending=True).reset_index(drop=True)
    path_template = 'C:\\A1Fer\\htdocs\\a1ferramentas\\templates\\eletrica\\Template Precificação.xlsx'
    tmp = create_path()  # cria pasta temporaria

    if not debug:
        progress.set_progress(2, 3, 'Preenchendo template')

    workbook = load_workbook(path_template)
    sheet = workbook.active
    thin_border = Border(left=Side(style='thin'),
                         right=Side(style='thin'),
                         top=Side(style='thin'),
                         bottom=Side(style='thin'))
    align_cell = Alignment(horizontal="center", vertical="center")
    for index, row in df_sorted.iterrows():
        row_excel = index + 6
        sheet.cell(row=row_excel, column=2, value=row[0]).border = thin_border
        sheet.cell(row=row_excel, column=3, value=row[1]).border = thin_border
        sheet.cell(row=row_excel, column=4, value=row[2]).border = thin_border
        sheet.cell(row=row_excel, column=5, value=row[3]).border = thin_border
        sheet.cell(row=row_excel, column=6, value=row[4]).border = thin_border
        sheet.cell(row=row_excel, column=7, value=row[5]).border = thin_border
        sheet.cell(row=row_excel, column=2, value=row[0]).alignment = align_cell
        sheet.cell(row=row_excel, column=3, value=row[1]).alignment = align_cell
        sheet.cell(row=row_excel, column=4, value=row[2]).alignment = align_cell
        sheet.cell(row=row_excel, column=5, value=row[3]).alignment = align_cell
        sheet.cell(row=row_excel, column=6, value=row[4]).alignment = align_cell
        sheet.cell(row=row_excel, column=7, value=row[5]).alignment = align_cell
    workbook.save(tmp + r'\lista de precos.xlsx')
    workbook.close()

    return tmp + r'\lista de precos.xlsx'


@shared_task(bind=True, name='calc_cabos.utils.gera_zip_excel')
def gera_book_excel(self, id_proj, bt, debug=False):
    """
    Função gera um book Excel com todos os cálculos do projeto selecionado.

    id_proj: id do projeto recebido do front
    bt: True para BT e False para MT

    """
    tmp = create_path()
    ObjProj = TbProjeto.objects.get(pk=id_proj)
    if bt == 'false':
        lista_id_calculos = TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProj)
    else:
        lista_id_calculos = TbCalculos.objects.filter(tb_calculos_id_proj=ObjProj)
    lista_erro = []
    horario = str(datetime.now())
    data, hora = horario.split('.')
    data_arrumada = data[:11]
    client.Dispatch("Excel.Application", pythoncom.CoInitialize())
    app = xw.App(visible=False)
    book_excel = app.books[0]
    # print("Passou book excel")
    nome_arquivo = ''
    if not debug:
        progress = ProgressRecorder(gera_book_excel)
        progress.set_progress(1, 3, 'Iniciando Criação de Books Excel')

    for index, calculo in enumerate(lista_id_calculos):
        if not debug:
            progress.set_progress(2 + (index/len(lista_id_calculos)), 3, f'Percorrendo: {index} de {len(lista_id_calculos)}\nAguarde...')

        if bt == 'true':
            #  Banco de BT
            nome_proj = calculo.tb_calculos_id_proj.tb_proj_nome  # Pega o nome do projeto para renomear o arquivo .txt com os erros
            nome_circuito = calculo.tb_calculos_id_rs.tb_calc_rs_id_re.tb_calc_re_circuito  # Pega o nome do circuito para renomear a aba da planilha no Excel
            nome_arquivo = tmp + '\\' + nome_proj + ' ' + data_arrumada + "-ERRO.txt"
            registro_saida = TbCalcCabosRegistroSaida.objects.get(tb_calc_rs_id_memorial_calc=calculo.tb_calculos_id_rs.tb_calc_rs_id_memorial_calc.tb_mem_calc_id)
            memorial_path = TbMemorialCalculo.objects.get(tb_mem_calc_id=registro_saida.tb_calc_rs_id_memorial_calc_id).tb_mem_calc_path_file
        # Banco de MT
        else:
            nome_proj = calculo.tb_calculos_mt_id_proj.tb_proj_nome  # Pega o nome do projeto para renomear o arquivo .txt com os erros
            nome_circuito = calculo.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_calc_re_mt.tb_calc_re_mt_circuito  # Pega o nome do circuito para renomear a aba da planilha no Excel
            nome_arquivo = tmp + '\\' + nome_proj + ' ' + data_arrumada + "-ERRO.txt"
            registro_saida = TbCalcCabosMtRegistroSaida.objects.get(tb_calc_rs_mt_id_memorial=calculo.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_memorial.tb_mem_calc_id)
            memorial_path = TbMemorialCalculo.objects.get(tb_mem_calc_id=registro_saida.tb_calc_rs_mt_id_memorial.tb_mem_calc_id).tb_mem_calc_path_file
        try:
            # Abre o arquivo de origem
            with xw.books.open(memorial_path) as memorial:
                memorial.sheets.active.name = nome_circuito

                # Adiciona uma nova planilha e define o nome
                planilha_destino = book_excel.sheets[0]

                # Copia a planilha de origem para a planilha de destino
                memorial.sheets[str(nome_circuito)].api.Copy(Before=planilha_destino.api)

                # Salva o arquivo de destino
                memorial.save()

        except Exception as e:
            texto = f"\nO seguinte erro ocorreu no arquivo {memorial_path}: {str(e)} "
            lista_erro.append(texto)
            pass
    for erro in lista_erro:
        with open(nome_arquivo, "a") as arquivo:
            arquivo.write(erro)
    if not debug:
        progress = ProgressRecorder(gera_book_excel)
        progress.set_progress(3, 3, 'Salvando arquivo...')

    try:
        # Deleta a planilha em branco
        sheet = book_excel.sheets["Planilha1"]
        sheet.delete()

        # Salva o arquivo na pasta temporária e após fecha a aplicação
        book_excel.save(tmp + r'\bookExcel.xlsx')
        book_excel.close()
        app.kill()
    except Exception as e:
        print(e)
        app.kill()
    zip_file = zip_path(tmp)
    return zip_file


def try_convert_to_num(number):
    """
    Função para tentar converter para número
    :param number: str()
    :return: int() or str()
    """
    try:
        number = int(number)
    except ValueError:
        number = number
    return number
