from .models import *
from .defines import *
from math import *
from datetime import datetime
from openpyxl import load_workbook
import os
from a1hub.models import TbPerson
from eletrica.models import TbOsProjeto, TbArea
from weba1.settings import BASE_DIR

app_name = 'calc_cabos'


def calc_cabos_bt(id_person, *args, **kwargs):
    datas_entrada = kwargs
    id_maneira_instalacao = kwargs['id_maneira_instalacao']
    id_sistema = kwargs['id_sistema']
    id_cabo = kwargs['id_cabo']
    id_conformacao = kwargs['id_conformacao']
    comprimento = float(kwargs['comprimento'] or 0)
    id_uni_multi = kwargs['id_uni_multi']
    id_temperatura = kwargs['id_temperatura']
    tensao = float(kwargs['tensao'])
    corrente = float(kwargs['corrente'])
    corrente_partida = float(kwargs['corrente_partida'] or 0)
    fator_agrupamento = float(kwargs['fator_agrupamento'])
    corrente_cc = float(kwargs['corrente_cc'] or 0)
    corrente_cc_limitada = float(kwargs['corrente_cc_limitada'] or 0)
    tempo_acionamento_dipositivo_protecao = float(kwargs['tempo_disp_protecao'] or 0)
    queda_tensao_origem = float(kwargs['queda_tensao_origem'])
    queda_tensao_partida = float(kwargs['queda_tensao_partida'] or 0)
    id_unipolar_espacameno = kwargs['id_unipolar_espacameno']
    motor = kwargs['e_motor']
    secao_minima = float(kwargs['secao_minima'] or 0)
    secao_maxima = float(kwargs['secao_maxima'] or 0)
    numero_condutor = float(kwargs['numero_condutor'] or 0)
    harmonicos = float(kwargs['harmonico'] or 0) / 100
    fator_potencia = float(kwargs['fator_potencia'] or 1)
    fator_potencia_partida = float(kwargs['fator_potencia_partida'] or 1)
    material_condutor = kwargs['material_condutor']
    disjuntor = kwargs['disjuntor']
    desequilibrado = kwargs['e_desequilibrado']
    corrente_disjutor = kwargs['corrente_disjutor']
    fator_temperatura = 1
    condutores = [i for i in range(1, max_quantidade_cabos_calculo + 1)]
    criterio = 'Condução de Corrente'
    if not secao_minima:
        secao_minima = minima_secao_cabos
    if not secao_maxima:
        secao_maxima = maxima_secao_cabos
    if numero_condutor:
        condutores = [numero_condutor]
    corrente_input = 0
    if not corrente:
        corrente = 0
    corrente_input = corrente
    if not id_maneira_instalacao or not id_sistema or not id_cabo or not id_conformacao or not id_temperatura:
        return {'data': 'vai', 'status': False}
    else:
        modo_instalacao = TbModoInstalacaoBt.objects.get(pk=id_maneira_instalacao)
        sistema = TbSistemaLigacao.objects.get(pk=id_sistema)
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
                        radianos_fp)) * corrente * comprimento / 1000) / num_condutor
                    delta_tensao_com_partida = 0
                    if motor:
                        delta_tensao_com_partida = (2 * (
                                i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(
                            radianos_fp_partida)) * corrente_partida * comprimento / 1000) / num_condutor
                if sistema.tb_sis_lig_modo == corrente_trifasico:
                    delta_tensao_sem_partida = (sqrt(3) * (
                            i.tb_reca_resistencia * cos(radianos_fp) + i.tb_reca_reatancia * sin(
                        radianos_fp)) * corrente * comprimento / 1000) / num_condutor
                    delta_tensao_com_partida = 0
                    if motor:
                        delta_tensao_com_partida = (sqrt(3) * (
                                i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(
                            radianos_fp_partida)) * corrente_partida * comprimento / 1000) / num_condutor

                percent_delta_tensao_sem_partida = (delta_tensao_sem_partida * 100.0) / tensao
                percent_delta_tensao_com_partida = (delta_tensao_com_partida * 100.0) / tensao

                if percent_delta_tensao_sem_partida > queda_tensao_origem:
                    criterio = 'Queda de Tensão'
                    continue
                elif motor and percent_delta_tensao_com_partida > queda_tensao_partida:
                    criterio = 'Queda de Tensão na partida'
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
                                if disjuntor == 'Disjuntor Limitador':
                                    corrente_cc_calculo = corrente_cc_limitada
                                else:
                                    corrente_cc_calculo = corrente_cc
                                secao_curto_circuito = corrente_cc_calculo * 1000 * sqrt(
                                    tempo_acionamento_dipositivo_protecao) / fator_k
                                if secao_cabo_fase < secao_curto_circuito:
                                    criterio = 'Curto Circuito'
                                    continue
                                ikmin = round(ikmin, 2)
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
            if uni_multi == 'UNIPOLAR':
                secao_cabo_neutro = 'Não se aplica'
                secao_cabo_terra = 'Não se aplica'

            if motor:
                tem_motor = True
                contem_motor = 'SIM'
            else:
                tem_motor = False
                contem_motor = 'NÃO'
            corrente = round(corrente, 2)
            if secao_cabo_neutro == 0:
                secao_cabo_neutro = 'Não se aplica'
            else:
                secao_cabo_neutro = f'{secao_cabo_neutro} mm²'

            if secao_cabo_terra == 0:
                secao_cabo_terra = 'Não se aplica'
            else:
                secao_cabo_terra = f'{secao_cabo_terra} mm²'

            if secao_minima == 0:
                secao_nominal = 'Automático'
                secao_minima = f'{2.5} mm²'
            else:
                secao_minima = f'{secao_minima} mm²'
                secao_nominal = secao_minima
            if not numero_condutor:
                numero_condutor = 'Automatico'
            os_num = '-'
            area_num = '-'
            if int(datas_entrada['id_os']) != 0:
                os_num = TbOsProjeto.objects.get(pk=datas_entrada['id_os']).tb_os_p_num
            if int(datas_entrada['id_area']) != 0:
                area_num = TbArea.objects.get(pk=datas_entrada['id_area']).tb_area_nome
            dados_saida = {

            }
            kwargs = {
                'id_person': id_person,
                'os': os_num,
                'area': area_num,
                'maneira_instalar': modo_instalacao.tb_modo_inst_bt_nome,
                'sistema': sistema.tb_sis_lig_tipo,
                'cabo': cabo.tb_tpc_bt_nome_cabo,
                'num_condutores': f'{numero_condutor}',
                'secao_nominal': secao_nominal,
                'secao_minima': secao_minima,
                'temperatura_ambiente': f'{temperatura.tb_fat_cort_temperatura} °C',
                'verif_sobrecarga': '-',
                'comp_circuito': f'{comprimento} m',
                'queda_tensao_max': f'{queda_tensao_origem} %',
                'tensao_fase': f'{tensao}V ',
                'fator_correcao_agrupamento': fator_agrupamento,
                'corrente_presumida_cc': f'{corrente_cc} kA',
                'corrente_circuito_regime': f'{corrente_input} A',
                'fator_potencia_regime': f'{fator_potencia}',
                'fator_demanda': '1',
                'contem_motor': contem_motor,
                'fator_potencia_circuito_regime': fator_potencia_partida,
                'corrente_circuito_partida': f'{corrente_partida} A',
                'fator_potencia_partida': f'{fator_potencia_partida}',
                'fator_potencia_circuito_partida': fator_potencia_partida,
                'secao_nomi_condutores': f'{secao_cabo_fase} mm²',
                'criterio_dimensionamento': criterio,
                'capacidade_conducao_corrente': f'{numero_de_condutores_calculado} x {corrente} A',
                'fator_correcao_temperatura': fator_temperatura,
                'resistencia_ca': f'{resistencia_cabo_fase_calc.tb_reca_resistencia} Ω',
                'reatancia_indutiva': f'{resistencia_cabo_fase_calc.tb_reca_reatancia} Ω',
                'queda_tensao_efetiva': f'{round(percent_delta_tensao_sem_partida, 2)}%',
                'queda_tensao_partida': f'{round(percent_delta_tensao_com_partida, 2)}%',
                'ikmin': f'{ikmin} A',
                'secao_curto_circuito': f'{round(secao_curto_circuito, 2)}mm²',
                'secao_neutro': secao_cabo_neutro,
                'secao_protecao': secao_cabo_terra,
            }
            registra_dados_entrada_calc_cabos_bt(id_person, datas_entrada)
            path_arq = fill_excel_calc_br(tem_motor, **kwargs)
            return {'data': path_arq, 'status': True}

    return {'data': 'Calculo não foi feito', 'status': False}


def verifica_tipo_cabo_unipolar_multipolar(ObjTipoCabo: TbTipoCabosBt, tipo_condutor):
    if tipo_condutor == tipo_unipolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_unipolar or
                                           ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_isolado):
        return True
    if tipo_condutor == tipo_bipolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_bipolar):
        return True
    if tipo_condutor == tipo_tripolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_tripolar):
        return True
    if tipo_condutor == tipo_tetrapolar and (ObjTipoCabo.tb_tpc_bt_numero_condutores & bit_tetrapolar):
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
        if (secao_fase + delta_float) < 25:  # tirado da tabela 48 da nbr 5410:2004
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
                return secao.tb_sec_nc_mm2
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
                   monofasico_neutro_terra]:
        if secao <= 16.0:
            return secao
        elif 16 < secao < 35:
            return 16.0
        else:
            return TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__gt=(secao / 2))[
                first_elemet_queryset].tb_sec_nc_mm2
    else:
        return 0


def fill_excel_calc_br(tem_motor=False, **kwargs):
    """
    Função para preencher o template de memorial de calculos
    @param tem_motor:bool() -> True para com_motor, False para sem_motor
    @param kwargs: dict()
    @return: str() caminho com o excel criado.
    """
    if tem_motor:
        ws_com_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "com_motor.xlsx"
        com_motor = load_workbook(ws_com_motor)
        ws = com_motor.active
    else:
        ws_sem_motor = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "sem_motor.xlsx"
        sem_motor = load_workbook(ws_sem_motor)
        ws = sem_motor.active
    index_os = 'B4'
    ws[index_os] = kwargs['os']
    index_area = 'B5'
    ws[index_area] = kwargs['area']
    index_maneira_instalar = 'G8'
    ws[index_maneira_instalar] = kwargs['maneira_instalar']
    index_sistema = 'G9'
    ws[index_sistema] = kwargs['sistema']
    index_cabo = 'G10'
    ws[index_cabo] = kwargs['cabo']
    index_num_condutores = 'G11'
    ws[index_num_condutores] = kwargs['num_condutores']
    index_secao_nominal = 'G12'
    ws[index_secao_nominal] = kwargs['secao_nominal']
    index_secao_minima = 'G13'
    ws[index_secao_minima] = kwargs['secao_minima']
    index_temperatura_ambiente = 'G14'
    ws[index_temperatura_ambiente] = kwargs['temperatura_ambiente']
    index_verif_sobrecarga = 'G15'
    ws[index_verif_sobrecarga] = kwargs['verif_sobrecarga']
    index_comp_circuito = 'G16'
    ws[index_comp_circuito] = kwargs['comp_circuito']
    index_queda_tensao_max = 'G17'
    ws[index_queda_tensao_max] = kwargs['queda_tensao_max']
    index_tensao_fase = 'G18'
    ws[index_tensao_fase] = kwargs['tensao_fase']
    index_fator_correcao = 'G19'
    ws[index_fator_correcao] = kwargs['fator_correcao_agrupamento']
    index_corrente_presumida_cc = 'G20'
    ws[index_corrente_presumida_cc] = kwargs['corrente_presumida_cc']
    index_corrente_circuito_regime = 'G21'
    ws[index_corrente_circuito_regime] = kwargs['corrente_circuito_regime']
    index_potencia_circuito_regime = 'G22'
    ws[index_potencia_circuito_regime] = kwargs['fator_potencia_regime']
    index_contem_motor = 'G24'
    ws[index_contem_motor] = kwargs['contem_motor']

    if tem_motor:
        index_queda_partida = 'G18'
        ws[index_queda_partida] = kwargs['queda_tensao_partida']
        index_tensao_fase = 'G19'
        ws[index_tensao_fase] = kwargs['tensao_fase']
        index_fator_correcao = 'G20'
        ws[index_fator_correcao] = kwargs['fator_correcao_agrupamento']
        index_corrente_presumida_cc = 'G21'
        ws[index_corrente_presumida_cc] = kwargs['corrente_presumida_cc']
        index_corrente_circuito_regime = 'G22'
        ws[index_corrente_circuito_regime] = kwargs['corrente_circuito_regime']
        index_potencia_circuito_regime = 'G23'
        ws[index_potencia_circuito_regime] = kwargs['fator_potencia_regime']
        index_contem_motor = 'G24'
        ws[index_contem_motor] = kwargs['contem_motor']
        index_corrente_circuito_partida = 'G25'
        ws[index_corrente_circuito_partida] = kwargs['corrente_circuito_partida']
        index_fator_potencia_circuito_partida = 'G26'
        ws[index_fator_potencia_circuito_partida] = kwargs['fator_potencia_circuito_partida']
        index_secao_nomi_condutores = 'G29'
        ws[index_secao_nomi_condutores] = kwargs['secao_nomi_condutores']
        index_criterio_dimensionamento = 'G30'
        ws[index_criterio_dimensionamento] = kwargs['criterio_dimensionamento']
        index_capacidade_conducao_corrente = 'G31'
        ws[index_capacidade_conducao_corrente] = kwargs['capacidade_conducao_corrente']
        index_fator_correcao_agrupamento = 'G32'
        ws[index_fator_correcao_agrupamento] = kwargs['fator_correcao_agrupamento']
        index_fator_correcao_temperatura = 'G33'
        ws[index_fator_correcao_temperatura] = kwargs['fator_correcao_temperatura']
        index_resistencia_ca = 'G34'
        ws[index_resistencia_ca] = kwargs['resistencia_ca']
        index_reatancia_indutiva = 'G35'
        ws[index_reatancia_indutiva] = kwargs['reatancia_indutiva']
        index_queda_tensao_efetiva = 'G36'
        ws[index_queda_tensao_efetiva] = kwargs['queda_tensao_efetiva']
        index_queda_tensao_partida = 'G37'
        ws[index_queda_tensao_partida] = kwargs['queda_tensao_partida']
        index_ikmin = 'G38'
        ws[index_ikmin] = kwargs['ikmin']
        index_secao_curto = 'G39'
        ws[index_secao_curto] = kwargs['secao_curto_circuito']
        index_secao_neutro = 'G40'
        ws[index_secao_neutro] = kwargs['secao_neutro']
        index_secao_protecao = 'G41'
        ws[index_secao_protecao] = kwargs['secao_protecao']
    else:
        index_queda_partida = 'G18'
        ws[index_queda_partida] = kwargs['queda_tensao_partida']
        index_secao_nomi_condutores = 'G27'
        ws[index_secao_nomi_condutores] = kwargs['secao_nomi_condutores']
        index_criterio_dimensionamento = 'G28'
        ws[index_criterio_dimensionamento] = kwargs['criterio_dimensionamento']
        index_capacidade_conducao_corrente = 'G29'
        ws[index_capacidade_conducao_corrente] = kwargs['capacidade_conducao_corrente']
        index_fator_correcao_agrupamento = 'G30'
        ws[index_fator_correcao_agrupamento] = kwargs['fator_correcao_agrupamento']
        index_fator_correcao_temperatura = 'G31'
        ws[index_fator_correcao_temperatura] = kwargs['fator_correcao_temperatura']
        index_resistencia_ca = 'G32'
        ws[index_resistencia_ca] = kwargs['resistencia_ca']
        index_reatancia_indutiva = 'G33'
        ws[index_reatancia_indutiva] = kwargs['reatancia_indutiva']
        index_queda_tensao_efetiva = 'G34'
        ws[index_queda_tensao_efetiva] = kwargs['queda_tensao_efetiva']
        index_ikmin = 'G35'
        ws[index_ikmin] = kwargs['ikmin']
        index_secao_curto_circuito = 'G36'
        ws[index_secao_curto_circuito] = kwargs['secao_curto_circuito']
        index_secao_neutro = 'G37'
        ws[index_secao_neutro] = kwargs['secao_neutro']
        index_secao_protecao = 'G38'
        ws[index_secao_protecao] = kwargs['secao_protecao']
    if tem_motor:
        hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
        arquivo = os.path.splitext(ws_com_motor)
        file_name = 'A1Calc_' + hora + arquivo[1]
        dir_file = os.path.join(retorna_diretorio_memorial_calculo(kwargs['id_person']), file_name)
        com_motor.save(str(dir_file))
    else:
        hora = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
        arquivo = os.path.splitext(ws_sem_motor)
        file_name = 'A1Calc_' + hora + arquivo[1]
        dir_file = os.path.join(retorna_diretorio_memorial_calculo(kwargs['id_person']), file_name)
        sem_motor.save(str(dir_file))
    return dir_file

def retorna_diretorio_memorial_calculo(id_person):
    ObjPerson = TbPerson.objects.get(pk=id_person)
    nome_person = ObjPerson.tb_per_name
    if not os.path.isdir(os.path.join(dir_path_livre, nome_person)):
        os.mkdir(os.path.join(dir_path_livre, nome_person))
    return os.path.join(dir_path_livre, nome_person)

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
        value_9_a_20 = search_value_9_a_20[first_elemet_queryset].tb_f_agrup_value
    table_f_agrup = {
        '1': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=1, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=1).tb_f_agrup_value,
        '2': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=2, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=2).tb_f_agrup_value,
        '3': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=3, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=3).tb_f_agrup_value,
        '4': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=4, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=4).tb_f_agrup_value,
        '5': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=5, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=5).tb_f_agrup_value,
        '6': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=6, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=6).tb_f_agrup_value,
        '7': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=7, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=7).tb_f_agrup_value,
        '8': TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=8, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=8).tb_f_agrup_value,
        '9/11': value_9_a_20 if value_9_a_20 else TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=9, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=11).tb_f_agrup_value,
        '12/15': value_9_a_20 if value_9_a_20 else TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=12, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=15).tb_f_agrup_value,
        '16/19': value_9_a_20 if value_9_a_20 else TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=16, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=19).tb_f_agrup_value,
        '20': value_9_a_20 if value_9_a_20 else TbFatorAgrup.objects.get(tb_f_agrup_id_ref=ObjRef, tb_f_agrup_id_num_cir__tb_num_circuitos_start=20, tb_f_agrup_id_num_cir__tb_num_circuitos_fim=None).tb_f_agrup_value,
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
    if value == '':
        value = None
    return value


def registra_dados_entrada_calc_cabos_bt(id_person, datas_calc):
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
    id_os = None
    id_area = None
    if int(datas_calc['id_os']) != 0:
        id_os = datas_calc['id_os']
    if int(datas_calc['id_area']) != 0:
        id_area = datas_calc['id_area']
    if int(datas_calc['id_conformacao']) != 0:
        ObjConformacao = TbConformacaoCabosUnipolar.objects.get(pk=datas_calc['id_conformacao'])
    ObjTipoCabo = TbTipoCaboLigacao.objects.get(pk=datas_calc['id_uni_multi'])
    ObjTemperatura = TbFatorCorrecaoTemperatura.objects.get(pk=datas_calc['id_temperatura'])
    ObjDistanciaUnipolar = None
    if int(datas_calc['id_unipolar_espacameno']) != 0:
        ObjDistanciaUnipolar = TbEspacamentoCabos.objects.get(pk=datas_calc['id_unipolar_espacameno'])
    ObjSecaoMin = None
    ObjSecaoMax = None
    if int(datas_calc['secao_minima']) != 0:
        ObjSecaoMin = TbSecaoNominalCabos.objects.get(pk=datas_calc['secao_minima'])
    if int(datas_calc['secao_maxima']) != 0:
        ObjSecaoMax = TbSecaoNominalCabos.objects.get(pk=datas_calc['secao_maxima'])
    registro_dados_entrada = TbCalcCabosRegistroEntrada(tb_calc_re_id_os=id_os, tb_calc_re_id_area=id_area,
                                                        tb_calc_re_id_modo_inst=ObjManeiraInstalar,
                                                        tb_calc_re_id_sistema=ObjSistema, tb_calc_re_id_cabo=ObjCabo,
                                                        tb_calc_re_id_conformacao=ObjConformacao,
                                                        tb_calc_re_comprimento=convert_str_empty_for_none(datas_calc['comprimento']),
                                                        tb_calc_re_id_tipo_cabo=ObjTipoCabo, tb_calc_re_id_temperatura=ObjTemperatura,
                                                        tb_calc_re_tensao=datas_calc['tensao'], tb_calc_re_corrente=datas_calc['corrente'],
                                                        tb_calc_re_corrente_partida=convert_str_empty_for_none(datas_calc['corrente_partida']),
                                                        tb_calc_re_fator_agrup=datas_calc['fator_agrupamento'],
                                                        tb_calc_re_corrente_cc=convert_str_empty_for_none(datas_calc['corrente_cc']),
                                                        tb_calc_re_corrente_cc_limitada=convert_str_empty_for_none(datas_calc['corrente_cc_limitada']),
                                                        tb_calc_re_tempo_disp_protecao=datas_calc['tempo_disp_protecao'],
                                                        tb_calc_re_queda_tensao_origem=datas_calc['queda_tensao_origem'],
                                                        tb_calc_re_queda_tensao_partida=convert_str_empty_for_none(datas_calc['queda_tensao_partida']),
                                                        tb_calc_re_id_unipolar_espacamento=ObjDistanciaUnipolar, tb_calc_re_e_motor=int(datas_calc['e_motor']),
                                                        tb_calc_re_id_secao_minima=ObjSecaoMin, tb_calc_re_id_secao_maxima=ObjSecaoMax,
                                                        tb_calc_re_numero_condutor=convert_str_empty_for_none(datas_calc['numero_condutor']),
                                                        tb_calc_re_harmonico=convert_str_empty_for_none(datas_calc['harmonico']),
                                                        tb_calc_re_fp=convert_str_empty_for_none(datas_calc['fator_potencia']),
                                                        tb_calc_re_fp_partida=convert_str_empty_for_none(datas_calc['fator_potencia_partida']),
                                                        tb_calc_re_material_condutor=datas_calc['material_condutor'],
                                                        tb_calc_re_disj=datas_calc['disjuntor'], tb_calc_re_e_equilibrado=int(datas_calc['e_desequilibrado']),
                                                        tb_calc_re_corrente_disj=datas_calc['corrente_disjutor'], tb_calc_re_id_person=id_person)
    registro_dados_entrada.save()
