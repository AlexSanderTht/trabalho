from .models import *
from .defines import *
from math import *


def calc_cabos_bt(*args, **kwargs):

    id_maneira_instalacao = kwargs['id_maneira_instalacao']
    id_sistema = kwargs['id_sistema']
    id_cabo = kwargs['id_cabo']
    id_conformacao = kwargs['id_conformacao']
    comprimento = float(kwargs['comprimento'])
    id_uni_multi = kwargs['id_uni_multi']
    id_temperatura = kwargs['id_temperatura']
    tensao = float(kwargs['tensao'])
    corrente = float(kwargs['corrente'])
    corrente_partida = float(kwargs['corrente_partida'] or 0)
    fator_demanda = float(kwargs['fator_demanda'] or 0)
    fator_agrupamento = float(kwargs['fator_agrupamento'])
    corrente_cc = float(kwargs['corrente_cc'])
    tempo_acionamento_dipositivo_protecao = float(kwargs['tempo_disp_protecao'] or 0)
    queda_tensao_origem = float(kwargs['queda_tensao_origem'])
    queda_tensao_partida = float(kwargs['queda_tensao_partida'] or 0)
    id_unipolar_espacameno = kwargs['id_unipolar_espacameno']
    sobrecarga = kwargs['sobrecarga']
    motor = kwargs['e_motor']
    secao_minima = kwargs['secao_minima']
    secao_maxima = kwargs['secao_maxima']
    numero_condutor = float(kwargs['numero_condutor'] or 0)
    harmonicos = float(kwargs['harmonico'] or 0)
    fator_potencia = float(kwargs['fator_potencia'])
    fator_potencia_partida = float(kwargs['fator_potencia_partida'] or 0)
    material_condutor = kwargs['material_condutor']
    fator_temperatura = 1
    if not corrente:
        corrente = 0
    if not id_maneira_instalacao or not id_sistema or not id_cabo or not id_conformacao or not id_temperatura:
        return {'data': 'vai'}
    else:
        modo_instalacao = TbModoInstalacaoBt.objects.get(pk=id_maneira_instalacao)
        sistema = TbSistemaLigacao.objects.get(pk=id_sistema)
        cabo = TbTipoCabosBt.objects.get(pk=id_cabo)
        temperatura = TbFatorCorrecaoTemperatura.objects.get(pk=id_temperatura)
        fator_temperatura = temperatura.tb_fat_cort_fator
        uni_multi = TbTipoCaboLigacao.objects.get(pk=id_uni_multi)

        if not verifica_tipo_cabo_unipolar_multipolar(cabo, uni_multi.tb_tcl_tipo):
            return {'data': 'Cabo escolhido não é compativel com o Tipo do cabo escolhido'}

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
            return  {'data': 'Cabo escolhido não é compativel com o Tipo do cabo e a maneira de instalação'}

        if referencia in lista_referencias_uni_polar:
            conform_unipolar = conformacao_unipolar
        else:
            conform_unipolar = None
        capacidade_de_corrente = corrente / (fator_temperatura * fator_agrupamento)
        conducao_corrente = TbCapacidadeConduCorrente.objects.filter(tb_cap_con_c_tipo_condu=material_condutor,
                                                                     tb_cap_con_c_id_con_ca_uni=conform_unipolar,
                                                                     tb_cap_con_c_ref=referencia,
                                                                     tb_cap_con_c_numero_condutores_carr=sistema.tb_sis_lig_num_comdu_carreg,
                                                                     tb_cap_con_c_numero_conjunto=conjunto_cabo_corrente,
                                                                     tb_cap_con_c_corrente__gte=capacidade_de_corrente)

        if not conducao_corrente:
            return {'data': 'Maneira de instalar não é compátivel com a conformação escolhida'}
        list_secao_condu_corrente = [i.tb_cap_con_c_id_sec_nc for i in conducao_corrente]
        resistencia_cabo = TbResistenciasCabos.objects.filter(tb_reca_id_tpc_bt=cabo,
                                                              tb_reca_tipo=tipo_cabo_resistencia,
                                                              tb_reca_num_condu_carregados=sistema.tb_sis_lig_num_comdu_carreg,
                                                              tb_reca_id_con_ca_uni=conformacao_unipolar,
                                                              tb_reca_id_espa_ca=espacamento_unipolar,
                                                              tb_reca_tipo_condu=material_condutor,
                                                              tb_reca_id_sec_nc__in=list_secao_condu_corrente
                                                              )
        radianos_fp = acos(fator_potencia)
        radianos_fp_partida = acos(fator_potencia_partida)
        calculo_feito = False
        diametro_cabo = 0
        percent_delta_tensao_sem_partida = 0
        percent_delta_tensao_com_partida = 0
        for i in resistencia_cabo:
            delta_tensao_sem_partida = 0
            delta_tensao_com_partida = 0
            if sistema.tb_sis_lig_modo == corrente_bifasico or sistema.tb_sis_lig_modo == corrente_monofasico:
                delta_tensao_sem_partida = 2 * (i.tb_reca_resistencia * cos(radianos_fp) + i.tb_reca_reatancia * sin(
                    radianos_fp)) * corrente * comprimento / 1000
                delta_tensao_com_partida = 0
                if motor:
                    delta_tensao_com_partida = 2 * (
                                i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(
                            radianos_fp_partida)) * corrente_partida * comprimento / 1000
            if sistema.tb_sis_lig_modo == corrente_trifasico:
                delta_tensao_sem_partida = sqrt(3) * (
                            i.tb_reca_resistencia * cos(radianos_fp) + i.tb_reca_reatancia * sin(
                        radianos_fp)) * corrente * comprimento / 1000
                delta_tensao_com_partida = 0
                if motor:
                    delta_tensao_com_partida = sqrt(3) * (
                                i.tb_reca_resistencia * cos(radianos_fp_partida) + i.tb_reca_reatancia * sin(
                            radianos_fp_partida)) * corrente_partida * comprimento / 1000

            percent_delta_tensao_sem_partida = (delta_tensao_sem_partida * 100) / tensao
            percent_delta_tensao_com_partida = (delta_tensao_com_partida * 100) / tensao
            if percent_delta_tensao_sem_partida > queda_tensao_origem or percent_delta_tensao_com_partida > queda_tensao_partida:
                continue
            else:
                diametro_cabo = i.tb_reca_id_sec_nc.tb_sec_nc_mm2
                corrente = 0
                for j in conducao_corrente:
                    if j.tb_cap_con_c_id_sec_nc.tb_sec_nc_mm2 == diametro_cabo:
                        corrente = j.tb_cap_con_c_corrente * fator_agrupamento * fator_temperatura
                        break
                calculo_feito = True
                break

        if calculo_feito:
            return {'data': f'Calculo feito !!! '
                                         f'\n-> Diametro:{round(diametro_cabo, 2)}'
                                         f'\n-> Conducao Corrente:{round(corrente, 2)} '
                                         f'\n-> Percentual Tensao:{round(percent_delta_tensao_sem_partida, 2)}'
                                         f'\n-> Percentual Tensao partida:{round(percent_delta_tensao_com_partida, 2)}'}

    return {'data': 'Calculo não foi feito'}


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
