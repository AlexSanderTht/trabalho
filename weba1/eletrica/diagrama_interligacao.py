import pandas as pd

from .models import *
from calc_cabos.models import TbSistemaLigacao
from django.db.models import Max

# ****** IMPORTS PROCESSAMENTO DWG
from .tipicos import CadControl
import win32com.client
import pythoncom

# ****** IMPORTS GERAIS
import json
import os
from weba1.utils import upload
from json import loads
from time import sleep
from difflib import get_close_matches
from shutil import move, copy2
from .tipicos import convert_dwg_for_img
import base64

from .defines_di import *
from .defines import *

folha_cabecalho = 3

def atualiza_folha_cabecalho(valor_recebido):
    global folha_cabecalho
    folha_cabecalho = valor_recebido
    pass

# **********************************************************************************************************************
#                      DIAGRAMA DE INTERLIGAÇÃO (BUSCAS NO DATABASE - db_a1_pro_2) - PRINCIPAIS
# **********************************************************************************************************************
# Função que gera dicionário com as informações para o preenchimento DWG dos STAND-ALONES.
log_error_paineis = {'PAINEIS': []}
log_error_motores = {'MOTORES': []}
log_error_aux = {'PAINEL_AUX': []}
def funcao_gera_diagram_interligacao(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
    """
    Função geral que coleta todas as informações do data base necessárias para o preenchimento do DWG do diagrama de
    interligação.
    Args:
        os_p_num → String do código da ordem de serviço. (String)
        sub_area_nome → String do código da área. (String)
        rev_lc_origem → String do código do painel de alimentação/origem ou CCM. (String)
        dict_calbecalho → ?

    Returns:
        dict_diagrama → Dicionário geral para o processamento no AUTOCAD.
        ...
    """
    global log_error_motores, log_error_paineis
    atualiza_folha_cabecalho(3)
    dict_diagrama = {}
    log_error_paineis_motores = []
    atualiza_folha_cabecalho(3)
    try:
        dict_info_paineis = funcao_gera_dicionario_paineis(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho)
        dict_diagrama.update(dict_info_paineis)

        dict_info_motores = funcao_gera_dicionario_motores(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho)
        dict_diagrama.update(dict_info_motores)

        dict_info_paineis_tensao_diferente = funcao_paineis_tensao_diferente(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho)
        if dict_info_paineis_tensao_diferente:
            dict_diagrama.update(dict_info_paineis_tensao_diferente)

        if log_error_motores['MOTORES']:
            log_error_paineis_motores.append(log_error_motores)
        if log_error_paineis['PAINEIS']:
            log_error_paineis_motores.append(log_error_paineis)
        dict_diagrama = dict(sorted(dict_diagrama.items(), key=get_gaveta))
        dict_diagrama = renomear_folhas(dict_diagrama)
    except Exception as e:
        print(e)

    return dict_diagrama, log_error_paineis_motores
# **********************************************************************************************************************
#                    DIAGRAMA DE INTERLIGAÇÃO (BUSCAS NO DATABASE - db_a1_pro_2) - AUXILIARES
# **********************************************************************************************************************
# Função que gera dicionário com as informações para o preenchimento DWG para MOTORES.
def funcao_gera_dicionario_motores(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
    """
    Função que constroi dicionário com informações dos motores associados aos paineis CCM de maior revisão.
    Args:
        os_p_num ⇾ Código da ordem de serviço. (Inteiro)
        sub_area_nome ⇾ Código de qual área. (String)
        rev_lc_origem ⇾ Tag do motor associado a um painel de alimentação. (String)
        dict_cabecalho ⇾ Dicionário com as informações de cabeçalho. (Dicionário)
    Returns:
        dict_info ⇾ Dicionário com as informações de geração para motores (destinos).

    Observações:
    ⇾ tb_rev_lc_origem se trata do painel CCM que alimenta o motor. Tal motor é referenciada em tb_rev_lc_destino.
    ⇾ A referência do que é destino e origem depende do cabo.
    """
    # **********************************************************
    # MOTORES
    # **********************************************************
    global folha_cabecalho, log_error_motores
    try:
        os_id = funcao_puxa_id_os(os_p_num)
        area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk
        lista_motores = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, True)

        dict_info = {}
        num_folha = folha_cabecalho
        maior_rev = encontra_revisao(rev_lc_origem, os_id, area_id)

        # BUSCA INFO MOTORES:
        for tag_motor in lista_motores:
            erro = False

            dict_info[tag_motor] = {}

            # ****************************** DICIONÁRIO TIPO PARTIDA:
            try:
                resposta = aux_gera_dicionario_tipo_partida(os_id, tag_motor, maior_rev)
                if resposta is not None:
                    dict_info[tag_motor].update(aux_gera_dicionario_tipo_partida(os_id, tag_motor, maior_rev))
                else:
                    continue
            except:
                continue
            # ****************************** DICIONÁRIO ACESSÓRIOS:

            try:
                dict_acessorios = aux_gera_dicionario_acessorios(os_id, tag_motor, area_id, maior_rev)
                if dict_acessorios:
                    dict_info[tag_motor].update(dict_acessorios)
            except:
                erro = True
                pass

            # ****************************** DICIONÁRIO BORNES:
            try:
                dict_info[tag_motor].update(aux_gera_dicionario_bornes(os_id, rev_lc_origem, tag_motor))
            except:
                erro = True
                pass
            # ****************************** DICIONÁRIO LEGENDA DIAGRAMA:
            try:
                dict_info[tag_motor].update(aux_gera_dicionario_legenda_diagrama(os_id, tag_motor, rev_lc_origem, maior_rev, dict_cabecalho))
            except:
                erro = True
                pass
            # ****************************** DICIONÁRIO CABEÇALHO:
            try:
                dict_cabecalho_resul, num_folha = aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha)
                dict_info[tag_motor].update(dict_cabecalho_resul)
            except:
                erro = True
                pass

            # ****************************** DICIONÁRIO PAINEL ALIMENTADOR:
            try:
                dict_info[tag_motor].update(aux_gera_dicionario_painel_alimentador(os_id, area_id, rev_lc_origem, tag_motor, ['ALIMENTAÇÃO MOTORES']))
            except:
                erro = True
                pass

            if erro:
                log_error_motores['MOTORES'].append(f'Erro ao gerar informações de {tag_motor}')

        atualiza_folha_cabecalho(num_folha)
        return dict_info

    except Exception as e:
        print(e)

# Função que gera dicionário com as informações para o preenchimento DWG para STAND-ALONES.
def funcao_gera_dicionario_paineis(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
    """
    Função que constroi dicionário com as informações para o preenchimento DWG de paineis.
    Args:
        os_p_num -> Código da ordem de serviço. (Inteiro)
        sub_area_nome -> Código de qual área. (String)
        rev_lc_origem -> Tag do motor associado a um painel de alimentação. (String)
        dict_cabecalho -> Dicionário com as informações de cabelaçho. (Dicionário)
    Returns:
        ...
    """
    # **********************************************************
    # PAINEIS
    # **********************************************************
    global folha_cabecalho

    log_error_paineis = {'PAINEIS': []}
    os_id = funcao_puxa_id_os(os_p_num)
    area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk
    lista_paineis = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, False)

    maior_rev = encontra_revisao(rev_lc_origem, os_id, area_id)
    dict_info = {}
    num_folha = folha_cabecalho
    for tag_painel in lista_paineis:
        # tag_painel = '4011-0-68-0009'

        erro = False
        try:
            dict_info[tag_painel] = {}
            # ****************************** DICIONÁRIO PAINEL INVERSOR DE DESTINO COM FORMAÇÃO:
            tipo_pn = encontra_tipo_pn(tag_painel, maior_rev, os_id)
            if tipo_pn == 'stand-alone':
                lista_funcoes = funcao_busca_todas_funcoes_equipamento(rev_lc_origem, tag_painel, os_id)
                for funcao in lista_funcoes:
                    dict_info[tag_painel].update(aux_gera_dicionario_pinel_inversor(os_id, maior_rev, rev_lc_origem, tag_painel, funcao))
            if tipo_pn == 'painel-padrao':
                lista_funcoes = funcao_busca_todas_funcoes_equipamento(rev_lc_origem, tag_painel, os_id)
                for funcao in lista_funcoes:
                    dict_info[tag_painel].update(aux_gera_dicionario_painel(os_id, maior_rev, rev_lc_origem, tag_painel, funcao))
            if tipo_pn == 'painel-aux':
                lista_funcoes = funcao_busca_todas_funcoes_equipamento(rev_lc_origem, tag_painel, os_id)
                for funcao in lista_funcoes:
                    dict_info[tag_painel].update(aux_gera_dicionario_painel_aux(os_id, maior_rev, rev_lc_origem, tag_painel, funcao))
        except:
            erro = True
            pass

        # ****************************** DICIONÁRIO BORNES:
        try:
            bornes = aux_gera_dicionario_bornes(os_id, rev_lc_origem, tag_painel)
            dict_info[tag_painel].update(bornes)
        except:
            erro = True
            pass

        # ****************************** DICIONÁRIO DE CORRENTE, TENSÃO E CARGA DO PAINEL DE CARGA E ALIMENTADOR:
        try:
            dict_info[tag_painel].update(aux_gera_dicionario_painel_carga_e_alimentador(os_id, maior_rev, rev_lc_origem, tag_painel, 'ALIMENTAÇÃO DE PAINÉIS'))
        except:
            erro = True
            pass

        # ****************************** TÍTULO DO TÍPICO
        try:
            dict_cabecalho_resul, num_folha = aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha)
            dict_info[tag_painel].update(dict_cabecalho_resul)
        except:
            erro = True
            pass

        # ****************************** LEGENDA DIAGRAMA A3:
        try:
            dict_info[tag_painel].update(aux_gera_dicionario_legenda_diagrama(os_id, tag_painel, rev_lc_origem, maior_rev, dict_cabecalho))
        except:
            erro = True
            pass

        if erro:
            log_error_paineis['PAINEIS'].append(f'Erro ao gerar informações de {tag_painel}')
    atualiza_folha_cabecalho(num_folha)

    return dict_info

# Função que gera dicionário com as informações para o preenchimento DWG para TRANSFORMADOR.
"""def funcao_gera_dicionario_feeder_orig(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
    try:
        lista_aux = []
        existencia_barramento = False
        os_id = funcao_puxa_id_os(os_p_num)
        area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk
        ############ BUSCAS DE INFORMAÇÕES ############
        dict_info = {}
        origem = encontra_origem(rev_lc_origem, os_id)
        tipo_eqp_origem=encontra_tipo_origem(origem, os_id)

        if tipo_eqp_origem == 'TR':
            lista_aux=encontra_aux_trafo(rev_lc_origem, origem, os_id)
            existencia_barramento=verifica_existencia_barramento(origem, rev_lc_origem, os_id)

        ######## CONDIÇÕES ENTRE AS INFORMAÇÕES BUSCADAS ##############
        #CONDIÇÃO 1
        tipo_setup_orig = ''
        if tipo_eqp_origem == 'TR':
            tipo_setup_orig = 'TRAFO'
        if tipo_eqp_origem == 'PN':
            tipo_setup_orig = 'PAINEL'
        # CONDIÇÃO 2
        if len(lista_aux) != 0:
            tipo_setup_orig = tipo_setup_orig + '_NUPS'
        # CONDIÇÃO 3
        if existencia_barramento == True:
            tipo_setup_orig = tipo_setup_orig + '_BR'
        dict_info = {tipo_setup_orig: {}}
        tipo_destino = aux_tipo_destino_verificacao(os_id, rev_lc_origem, 'c')
        #maior_rev, lista_paineis = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, False)
        maior_rev=encontra_revisao(rev_lc_origem, os_id, area_id)
        if tipo_eqp_origem == 'TR':
            dict_info[tipo_setup_orig].update(aux_gera_dicionario_orig_feeder(tipo_setup_orig, origem, rev_lc_origem, maior_rev, os_id))
            atualizacao_dicionario, lista_pns = aux_gera_dicionario_orig_pns_feeder(lista_aux, rev_lc_origem, maior_rev, os_id)
            dict_info[tipo_setup_orig].update(atualizacao_dicionario)
            try:
                bornes={}
                for tag_pn in lista_pns:
                    if tag_pn == lista_pns[0]:
                        bornes = aux_gera_dicionario_bornes(os_id, tag_pn, rev_lc_origem)
                    else:
                        bornes_add = aux_gera_dicionario_bornes(os_id, tag_pn, rev_lc_origem)
                        for cabo in bornes_add['BORNES']:
                            key = list(cabo.keys())[0]
                            chaves_atuais = []
                            for cabos_atuais in bornes['BORNES']:
                                chaves_atuais.append(list(cabos_atuais.keys())[0])
                            if key not in chaves_atuais:
                                # Se a chave já existe, adicionar 'BORNES_DESTINO' no mesmo nível que 'BORNES_ORIGEM'
                                bornes['BORNES'].append(bornes_add['BORNES'])
                dict_info[tipo_setup_orig].update(bornes)
            except Exception as e:
                pass
        #dict_info[tipo_setup_orig].update(aux_gera_dicionario_painel_carga_e_alimentador(os_id, maior_rev, rev_lc_origem, 'ALIMENTAÇÃO DE PAINÉIS'))

        if tipo_eqp_origem == 'TR':
            tipo_cabo = ['ALIMENTAÇÃO DE PAINÉIS']
            dict_info[tipo_setup_orig][tipo_setup_orig].update(encontra_infos_trafo(origem, os_id))
            dict_info[tipo_setup_orig].update(aux_gera_dicionario_painel_alimentador(os_id, area_id, rev_lc_origem, tipo_cabo))
        if tipo_eqp_origem == 'PN':
            #dict_info = {'PAINEL': {'PAINEL': {}}}
            dict_info[tipo_setup_orig].update(encontra_infos_painel(rev_lc_origem, os_id, maior_rev))
            dict_info[tipo_setup_orig].update(encontra_cabo_painel_painel(origem, rev_lc_origem, os_id, maior_rev))
            tipo_cabo = ['ALIMENTAÇÃO MOTORES', 'ALIMENTAÇÃO DE PAINÉIS']
            dict_info[tipo_setup_orig].update(aux_gera_dicionario_painel_alimentador(os_id, area_id, origem, tipo_cabo))
        atualiza_folha_cabecalho(3)
        global folha_cabecalho
        num_folha = folha_cabecalho

            # ****************************** TÍTULO DO TÍPICO:
        dict_cabecalho_resul, num_folha = aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha)
        dict_info[tipo_setup_orig].update(dict_cabecalho_resul)

        dict_info[tipo_setup_orig].update(aux_gera_dicionario_legenda_diagrama(os_id, rev_lc_origem, rev_lc_origem, maior_rev, dict_cabecalho))
        atualiza_folha_cabecalho(num_folha)

        return dict_info
    except Exception as e:
        #####"alertar de erro ao gerar origem"
        pass"""
# **********************************************************************************************************************
#  Função auxiliar para geração de lista do equipamento destino.
def aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, motores):
    """
    Função auxiliar para geração de lista do equipamento destino.
    Equipamentos destino pode ser: motor, painel (stand-alone), transformador ...
    Args:
        os_id -> Inteiro e primary-key do código da ordem de serviço. (Int)
        area_id -> Inteiro que representa tipo de área (sala elétrica, de maquinas, etc). (Inteiro)
        rev_lc_origem -> String que é o código do painel que alimenta o equipamento de destino. (String)
        tipo_destino -> String que é o código que representa o equipamento no destino. (String)
    Returns:
        lista_destino -> lista de equipamento de um único tipo. (Lista)
        [ ..., equip n, equip n + 1, ..., equip n-ésimo]
    """
    try:
        #Busca todos os motores
        try:
            id_origem = TbEquipEletric.objects.get(tb_eq_ele_tag=rev_lc_origem, tb_eq_ele_id_os_p=os_id).pk
            lista_motores = [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo='MO')]
        except Exception as e:
            print()
        QsetFiltroCargas = []
        if motores:
            id_eqp_destino=[celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_motores, tb_eq_ele_id_os_p=os_id)]
            QsetFiltroCargas = TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_origem, tb_lig_id_orig_eq_ele__in=id_eqp_destino)
            lista_destino = [celula.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for celula in QsetFiltroCargas]
        else:
            id_eqp_destino = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_motores, tb_eq_ele_id_os_p=os_id)]
            lista_paineis = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo='PN')]
            QsetFiltroCargas = TbLigacao.objects.exclude(tb_lig_id_orig_eq_ele__in=id_eqp_destino)
            QsetFiltroCargas = QsetFiltroCargas.filter(tb_lig_id_dest_eq_ele=id_origem, tb_lig_id_orig_eq_ele__in=lista_paineis)
            lista_destino = [celula.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for celula in QsetFiltroCargas]

        lista_destino = list(set(lista_destino))

        return lista_destino
    except Exception as e:
        print(e)

# Função que gera dicionário de acessórios do tag_motor.
def aux_gera_dicionario_acessorios(os_id, tag_motor, area_id, maior_rev):
    """
    Função que gera dicionário de acessórios do tag_motor.
    Args:
          os_id -> Inteiro/primary_key da ordem de serviço. (Int)
          tag_motor -> String do código do motor. (String)
          Inteiro que representa tipo de área (sala elétrica, de maquinas, etc). (Inteiro)
    Returns:
        dict_acessorios -> Dicionário com todos os acessórios e suas especificações. (Dicionário)
        ...
        {ACESSORIO_X: {...},
         ACESSORIO_Y: {...},
         ...}
    """

    lista_info_acessorios_db = aux_acessorios_verificacao(tag_motor, os_id)
    motor_id = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_motor, tb_eq_ele_id_os_p=os_id).pk ##revisado
    ids_tipo_funcao = [celula.pk for celula in TbTipoCaboFuncao.objects.filter(tb_tc_f_nome__in=lista_info_acessorios_db)] ##revisado
    ids_fucao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc__in=ids_tipo_funcao)] ##revisado
    ids_funcao_os = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_fucao_geral)] ##revisado
    qs_revisao_lc_acessorios = TbLigacao.objects.filter(tb_lig_id_fos__in=ids_funcao_os, tb_lig_id_orig_eq_ele=motor_id) ##revisado

    dict_info_acessorios = {
        'RESISTÊNCIAS AQUEC. MOTORES': 'RAQ',
        'TERMISTORES': 'PTC',
        'TERMORESISTÊNCIA': 'PT100',
        'ALIMENTAÇÃO FREIO DE MOTORES': 'Freio',
        'ENCODER': 'Encoder',
        'CONTROLE': 'sinal'
    }
    # SE TIVER ACESSÓRIO:
    dict_acessorios = {}
    if qs_revisao_lc_acessorios:
        ##antigo##lista_acessorios_motor = [celula.tb_rev_lc_nome_aba for celula in qs_revisao_lc_acessorios]
        lista_acessorios_motor = [celula.tb_lig_id_fos.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_nome for celula in qs_revisao_lc_acessorios]
        for acessorios in lista_acessorios_motor:

            dict_acessorios[f'ACESSORIO_{dict_info_acessorios[acessorios]}'] = {}
            id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_motor, tb_eq_ele_id_os_p=os_id).pk
            id_tipo_funcao_cabo=TbTipoCaboFuncao.objects.get(tb_tc_f_nome=acessorios).pk
            ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_funcao_cabo)]
            ids_funcao_os = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_funcao_geral, tb_fos_id_os=os_id)]
            lista_funcao_os = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=ids_funcao_os)]
            lista_cabo_cor = [celula.tb_dim_borne_cor for celula in TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os, tb_dim_borne_tipo='ORIGEM')]
            for i, cabo_cor in enumerate(lista_cabo_cor):
                dict_acessorios[f'ACESSORIO_{dict_info_acessorios[acessorios]}'].update({f'ALIM_VEIA{i + 1}': cabo_cor})
                dict_acessorios[f'ACESSORIO_{dict_info_acessorios[acessorios]}'].update({f'CARGA_VEIA{i + 1}': cabo_cor})

            dict_acessorios[f'ACESSORIO_{dict_info_acessorios[acessorios]}'].update(
                aux_formacao_motor_acessorio(os_id, tag_motor, maior_rev, acessorios))

        return dict_acessorios
    else:
        return None

def aux_gera_dicionario_bornes(os_id, tag_origem, tag_destino):


    id_equip_eletric_origem = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_origem, tb_eq_ele_id_os_p=os_id)
    qs_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag=tag_destino, tb_eq_ele_id_os_p=os_id)
    ele_id = [celula.tb_eq_ele_id for celula in qs_equip_eletric]
    qs_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=ele_id, tb_lig_id_dest_eq_ele=id_equip_eletric_origem)
    lig_id_fos = [celula.tb_lig_id_fos.pk for celula in qs_ligacao]
    qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id__in=lig_id_fos, tb_fos_id_os=os_id)
    fos_id = [celula.tb_fos_id for celula in qs_funcao_os]
    lista_tipo_cabo = [celula.tb_fos_id_fg.tb_fg_id_tc.tb_tc_f_nome for celula in qs_funcao_os]
    lista_tipo_cabo = list(set(lista_tipo_cabo))
    bornes = []
    for tipo_cabo in lista_tipo_cabo:## antigo

        circuito= TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=tag_origem, tb_rev_lc_destino=tag_destino, tb_rev_lc_nome_aba=tipo_cabo, tb_rev_lc_id_os=os_id).first().tb_rev_lc_circuito
        formacao = TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=tag_origem, tb_rev_lc_destino=tag_destino, tb_rev_lc_nome_aba=tipo_cabo, tb_rev_lc_id_os=os_id).first().tb_rev_lc_formacao

        qs_diagrama_borne = TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=fos_id, tb_dim_borne_formacao=formacao)
        dim_borne_id = [celula.pk for celula in qs_diagrama_borne]

        bornes_origem = {circuito: {'ORIGEM': []}}
        bornes_destino = {circuito: {'DESTINO': []}}
        for pk in dim_borne_id:
            qs_diagrama_borne = TbDiagramaInterligacaoBorne.objects.get(tb_dim_borne_id=pk)
            if qs_diagrama_borne.tb_dim_borne_tipo == 'ORIGEM':
                if any('REGUA' in _ for _ in bornes_origem[circuito]['ORIGEM']):
                    continue

                bornes_origem[circuito]['ORIGEM'].append({'REGUA': {'REGUA': qs_diagrama_borne.tb_dim_borne_regua}})
                qs_diagrama_borne_num = TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_tipo='ORIGEM',
                                                                                   tb_dim_borne_funcao__in=fos_id,
                                                                                   tb_dim_borne_formacao=formacao)  # !!!!
                lista_num_borne = [celula.tb_dim_borne_nome for celula in qs_diagrama_borne_num]
                for num_borne in lista_num_borne:
                    bornes_origem[circuito]['ORIGEM'].append({'NUM_BORNE': {'NUM_BORNE': num_borne}})

            elif qs_diagrama_borne.tb_dim_borne_tipo == 'DESTINO':
                if any('REGUA' in _ for _ in bornes_destino[circuito]['DESTINO']):
                    continue

                bornes_destino[circuito]['DESTINO'].append({'REGUA': {'REGUA': qs_diagrama_borne.tb_dim_borne_regua}})
                qs_diagrama_borne_num = TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_tipo='DESTINO',
                                                                                   tb_dim_borne_funcao__in=fos_id,
                                                                                   tb_dim_borne_formacao=formacao)
                lista_num_borne = [celula.tb_dim_borne_nome for celula in qs_diagrama_borne_num]
                for num_borne in lista_num_borne:
                    bornes_destino[circuito]['DESTINO'].append({'NUM_BORNE': {'NUM_BORNE': num_borne}})

        resultado = bornes_origem.copy()

            # Iterar sobre bornes_destino e combinar com bornes_origem
        for key, value in bornes_destino.items():
            if key in resultado:
                # Se a chave já existe, adicionar 'BORNES_DESTINO' no mesmo nível que 'BORNES_ORIGEM'
                resultado[key]['DESTINO'] = value['DESTINO']
            else:
                # Se a chave não existe, apenas adicionar bornes_destino
                resultado[key] = value
        bornes.append(resultado)
    return {'BORNES': bornes}


def aux_gera_dicionario_tipo_partida(os_id, tag_motor, maior_rev):
    """
    """
    try:
        eq_ele_id = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_motor, tb_eq_ele_id_os_p=os_id)
        qs_equip_eletric_id = eq_ele_id.tb_eq_ele_id
        info_motor_id_eq_ele = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=qs_equip_eletric_id)
        lista_info_motor_id_tp = [celula.tb_info_motor_id_tp.pk for celula in info_motor_id_eq_ele]
        tipo_partida = TbTipoPartida.objects.get(tb_tp_id__in=lista_info_motor_id_tp).tb_tp_nome

        if tipo_partida == 'VFD':
            equip_partida = 'MOTOR_VFD'
        else:
            equip_partida = 'MOTOR_DOL'

        # POTÊNCIA, TENSÃO:
        qs_revisao_lista_cabos_pot_tens = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
                                                                             tb_rev_lc_id_os=os_id,
                                                                             tb_rev_lc_rev=maior_rev
                                                                             ).first()
        # ROTACÃO:
        qs_info_motor_rotacao = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=eq_ele_id.tb_eq_ele_id).first()
        potencia = eq_ele_id.tb_eq_ele_potencia_kw
        tensao = eq_ele_id.tb_eq_ele_tensao
        corrente = eq_ele_id.tb_eq_ele_corrente
        rotacao = qs_info_motor_rotacao.tb_info_motor_rotacao
        rotacao = '' if rotacao is None else rotacao
        tensao = '' if tensao is None else tensao
        corrente = '' if corrente is None else corrente
        dict_var_eletr = {'TAG_MOTOR': tag_motor,
                          'POTENCIA_MOTOR': potencia,
                          'TENSAO_MOTOR': tensao,
                          'CORRENTE_MOTOR': corrente,
                          'ROTACAO_MOTOR': rotacao}
        dict_tipo_partida = {equip_partida: dict_var_eletr}

        # TAG DO CABO E VEIA DA CARGA:
        #tipos_destino = aux_tipo_destino_verificacao(os_id, tag_motor, '')
        #for tipo_dest in tipos_destino:
        dict_tipo_partida[equip_partida].update(aux_formacao_motor(os_id, tag_motor, maior_rev, 'ALIMENTAÇÃO MOTORES'))
        ligacao_os = function_search_funcao_dest_os(tag_motor, os_id)
        dict_tipo_partida[equip_partida].update({'LIGACAO_OS': ligacao_os})
        return dict_tipo_partida
    except Exception as e:
        pass

# Função que gera o dicionário com legendas do diagrama.
def aux_gera_dicionario_legenda_diagrama(os_id, tag_destino, rev_lc_origem, maior_rev, cabecalho):
    """
    Função que gera o dicionário com legendas do diagrama.
    Args:
        os_id -> Inteiro/primary-key do código da ordem de serviço. (Inteiro)
        tag_destino -> String do código do equipamento alimentado. (String)
        rev_lc_origem ->  String do código do painel que alimenta. (String)
        maior_rev -> Inteiro/primary-key do tipo de área (sala elétrica, de maquinas, etc). (Inteiro)
    Returns:
        dict_legenda_diagrama -> Dicionário com as as informações para legenda do diagrama.
        {'DESCRICAO_MOTOR': valor descrição,
         'DESCRICAO_PAINEL': valor descrição,
         'COLUNA&GAVETA': valor
         }
    """
    qs_equip_eletric_dest = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_destino,
                                                       tb_eq_ele_id_os_p=os_id).tb_eq_ele_desc_pt
    qs_equip_eletric_orig = TbEquipEletric.objects.get(tb_eq_ele_tag=rev_lc_origem,
                                                       tb_eq_ele_id_os_p=os_id).tb_eq_ele_desc_pt
    qs_rev_lc = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_destino,
                                                   tb_rev_lc_rev=maior_rev,
                                                   tb_rev_lc_id_os=os_id).first()

    dict_legenda_diagrama = {'LEGENDA_DIAGRAMA_A3': {'TAG_MOTOR': tag_destino,
                                                     'DESCRICAO_MOTOR': qs_equip_eletric_dest,
                                                     'TAG_PAINEL': rev_lc_origem,
                                                     'DESCRICAO_PAINEL': qs_equip_eletric_orig,
                                                     'COLUNA&GAVETA': qs_rev_lc.tb_rev_lc_cub_gav_orig,
                                                     'DOC_REF': cabecalho['DIAGRAMA FUNCIONAL']}}
    return dict_legenda_diagrama

def aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha):

    dict_cabecalho_resul = {'Titulo_tipico': {'NUMDOC': dict_cabecalho['NUMERO A1'],
                                              'NÚMERO_CLIENTE': dict_cabecalho['NUMERO CLIENTE'],
                                              'REVISAO':  dict_cabecalho['REVISAO A1'],
                                              'REVISAO_CLIENTE': dict_cabecalho['REVISAO CLIENTE'],
                                              'DESCRICAO': dict_cabecalho['DESCRICAO DOCUMENTO'],
                                              'TIPICO': dict_cabecalho['DESCRICAO DOCUMENTO'],
                                              'FOLHA': num_folha}}

    return dict_cabecalho_resul, num_folha + 1

def aux_gera_dicionario_painel_alimentador(os_id, area_id, rev_lc_origem, tag_destino, tipo_destino):
    """
    Função auxiliar que gera o dicionário para preenchimento da legenda do diagrama de interligação.
    Args:
        os_id -> Inteiro/primary-key do código da ordem de serviço. (Inteiro)
        area_id -> Inteiro que representa tipo de área (sala elétrica, de maquinas, etc). (Inteiro)
        rev_lc_origem -> String do código do painel alimentador. (String)
        tipo_destino -> String do código da carga. (String)
    Returns:
        dict_painel_alimentador -> Dicionário com o preenchimento da legenda.
        {'PAINEL_ALIMENTADOR': {'TAG_PAINEL': tag do painel,
                                'COL&GAV': gaveta na origem}}
    """


    #id_origem=TbEquipEletric.objects.get(tb_eq_ele_tag=)
    qs_rev_lc = TbRevisaoListaCabos.objects.filter(tb_rev_lc_nome_aba__in=tipo_destino,
                                                   tb_rev_lc_origem=rev_lc_origem,
                                                   tb_rev_lc_destino=tag_destino,
                                                   tb_rev_lc_id_os=os_id,
                                                   tb_rev_lc_id_area=area_id).first()
    dict_painel_alimentador = {'PAINEL_ALIMENTADOR': {'TAG_PAINEL': rev_lc_origem,
                                                      'COL&GAV': qs_rev_lc.tb_rev_lc_cub_gav_orig}}
    return dict_painel_alimentador

def aux_gera_dicionario_pinel_inversor(os_id, maior_rev, tag_painel_origem, tag_painel, tipo_destino):
    try:
        if tipo_destino == 'ALIMENTAÇÃO SIST. AUXILIARES':
            tipo_cabo = 'SINAL_PAINEL_INVERSOR'
        if tipo_destino == 'ALIMENTAÇÃO DE PAINÉIS':
            tipo_cabo = 'PAINEL_INVERSOR'
        dict_painel_inversor = {tipo_cabo: {}}
        qs_revisao_painel = TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=tag_painel_origem,
                                                               tb_rev_lc_destino=tag_painel,
                                                               tb_rev_lc_nome_aba=tipo_destino,
                                                               tb_rev_lc_rev=maior_rev,
                                                               tb_rev_lc_id_os=os_id)
        # ****************************** DICIONÁRIO BORNES:
        if len(qs_revisao_painel) == 0:
            return
        lista_fases = [celula.tb_rev_lc_circuito[celula.tb_rev_lc_circuito.find('/') + 1:] for celula in qs_revisao_painel]

        for i, fase in enumerate(lista_fases):
            dict_painel_inversor[tipo_cabo].update({f'FASE_{i + 1}': fase})

        dict_painel_inversor[tipo_cabo].update(aux_formacao_painel(os_id, tag_painel_origem, tag_painel, maior_rev, tipo_destino))

        return dict_painel_inversor
    except Exception as e:
        print(e)

def aux_gera_dicionario_painel_aux(os_id, maior_rev, tag_painel_origem, tag_painel, tipo_destino):
    """
    QUESTÃO EM ABERTO!!!!!!!!!!!!!!!!!!
    Como as fases vão ficar guardadas?
    """
    try:
        dict_painel_inversor = {'PAINEL_AUX': {}}
        qs_revisao_painel = TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=tag_painel_origem,
                                                               tb_rev_lc_destino=tag_painel,
                                                               tb_rev_lc_nome_aba=tipo_destino,
                                                               tb_rev_lc_rev=maior_rev,
                                                               tb_rev_lc_id_os=os_id)
        lista_fases = [celula.tb_rev_lc_circuito[celula.tb_rev_lc_circuito.find('/') + 1:] for celula in qs_revisao_painel]

        for i, fase in enumerate(lista_fases):
            dict_painel_inversor['PAINEL_AUX'].update({f'FASE_{i + 1}': fase})

        dict_painel_inversor['PAINEL_AUX'].update(aux_formacao_painel(os_id, tag_painel_origem, tag_painel, maior_rev, tipo_destino))

        return dict_painel_inversor
    except Exception as e:
        print(e)

def aux_gera_dicionario_orig_feeder(chave_dict, eqp_org, eqp_alimentado, maior_rev, os_id):
    try:
        dict_feeder_orig = {chave_dict: {}}
        if 'BR' in chave_dict:
            id_eqp_dest=TbEquipEletric.objects.get(tb_eq_ele_tag=eqp_alimentado, tb_eq_ele_id_os_p=os_id).pk
            id_eqp_orig = TbEquipEletric.objects.get(tb_eq_ele_tag=eqp_org, tb_eq_ele_id_os_p=os_id).pk
            lista_tag1 = [celula.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_eqp_orig)]
            lista_tag2 = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp_dest)]
            tag_barramento = [item for item in lista_tag1 if item in lista_tag2]
            #corrente_barramento=TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_origem=tag_barramento, tb_rev_lc_destino=eqp_alimentado)
            corrente_barramento=TbEquipEletric.objects.get(tb_eq_ele_tag__in=tag_barramento, tb_eq_ele_id_os_p=os_id).tb_eq_ele_corrente
            dict_feeder_orig[chave_dict]['TAG_DUTO-DE-BARRAS'] = tag_barramento[0]
            dict_feeder_orig[chave_dict]['CORRENTE_DUTO-DE-BARRAS'] = corrente_barramento
            tag_origem = str(tag_barramento[0])
            dict_feeder_orig[chave_dict].update(aux_busca_infos_bornes(os_id, eqp_alimentado, 'ALIMENTAÇÃO DE PAINÉIS'))

        else:
            qs_revisao_painel = TbRevisaoListaCabos.objects.filter(tb_rev_lc_nome_aba='ALIMENTAÇÃO DE PAINÉIS',
                                                                   tb_rev_lc_destino=eqp_alimentado,
                                                                   tb_rev_lc_rev=maior_rev,
                                                                   tb_rev_lc_id_os=os_id)
            lista_fases = [celula.tb_rev_lc_circuito[celula.tb_rev_lc_circuito.find('/') + 1:] for celula in qs_revisao_painel]

            for i, fase in enumerate(lista_fases):
                dict_feeder_orig[chave_dict].update({f'FASE_{i + 1}': fase})
            tag_origem = eqp_org

            dict_feeder_orig[chave_dict].update(aux_formacao_painel(os_id, tag_origem, eqp_alimentado, maior_rev, 'ALIMENTAÇÃO DE PAINÉIS'))


        return dict_feeder_orig
    except Exception as e:
        print(e)

def aux_gera_dicionario_orig_pns_feeder(lista_aux, ccm, maior_rev, os_id):
    dict_feeder_orig = {'QD_UPS':{}, 'QS_AUX':{}}
    for aux in lista_aux:
        lista_ids_ups = []
        lista_ids_aux = []
        QsetCabos=TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=aux, tb_rev_lc_destino=ccm, tb_rev_lc_rev=maior_rev, tb_rev_lc_id_os=os_id)
        id_aux = TbEquipEletric.objects.get(tb_eq_ele_tag=aux, tb_eq_ele_id_os_p=os_id).pk
        id_ccm=TbEquipEletric.objects.get(tb_eq_ele_tag=ccm, tb_eq_ele_id_os_p=os_id).pk
        QsetLigacao=TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_aux, tb_lig_id_orig_eq_ele=id_ccm)
        for cabo in QsetCabos:

            teste=cabo.tb_rev_lc_origem
            try:
                #descricao = TbEquipEletric.objects.get(tb_eq_ele_tag=aux, tb_eq_ele_id_os_p=os_id).tb_eq_ele_desc_pt
                descricao=TbEquipEletric.objects.get(tb_eq_ele_tag=teste, tb_eq_ele_id_os_p=os_id).tb_eq_ele_desc_pt
            except Exception as e:
                print()
            if 'UPS' in descricao:
                #lista_ids_ups.append(cabo.pk)
                lista_ids_ups.append(cabo.pk)
                tag_ups = aux
            if 'AUX' in descricao:
                lista_ids_aux.append(cabo.pk)
                tag_aux = aux
        QsetCabosUps=QsetCabos.filter(pk__in=lista_ids_ups)
        QsetCabosAux = QsetCabos.filter(pk__in=lista_ids_aux)
        #lista_fases_ups = [celula.tb_rev_lc_circuito[celula.tb_rev_lc_circuito.find('/') + 1:] for celula in
        #               QsetCabosUps]
        #lista_fases_aux = [celula.tb_rev_lc_circuito[celula.tb_rev_lc_circuito.find('/') + 1:] for celula in
        #                   QsetCabosAux]

        #for i in fase in enumerate(lista_fases_ups):
        #    dict_feeder_orig['PN_UPS'].update({f'FASE_{i + 1}': fase})
            #TbRevisaoListaCabos.get()
        #for i, fase in enumerate(lista_fases_aux):
        #    dict_feeder_orig['PN_AUX'].update({f'FASE_{i + 1}': fase})
        dict_formacao_painel = {}
        dict_cor_cabos = {}
        QsetCabos = QsetCabosUps | QsetCabosAux
        lista_tag_cabo = [celula.tb_rev_lc_circuito for celula in QsetCabos]
        for i, tag_cabo in enumerate(lista_tag_cabo):
            # FORMAÇÃO, TAG CABO E SEÇÃO:
            formacao = TbRevisaoListaCabos.objects.get(tb_rev_lc_circuito=tag_cabo, tb_rev_lc_rev=maior_rev).tb_rev_lc_formacao
            secao = TbRevisaoListaCabos.objects.get(tb_rev_lc_circuito=tag_cabo, tb_rev_lc_rev=maior_rev).tb_rev_lc_secao
            if secao[-2:] == ',0':
                secao = secao[:-2]
            if formacao[-2:] == 'sh':
                info = f'{tag_cabo} - {formacao[:3]} ({formacao[4]} x {secao}) {formacao[-4:]} mm²'
            else:
                info = f'{tag_cabo} - {formacao[:3]} ({formacao[-1:]} x {secao}) mm²'

            tag_destino=TbRevisaoListaCabos.objects.get(tb_rev_lc_circuito=tag_cabo).tb_rev_lc_origem
            descricao=TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag=tag_destino).tb_eq_ele_desc_pt
            tensao=TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag=tag_destino).tb_eq_ele_tensao
            dict_formacao_painel.update({f'TAG_CABO_FORMACAO_{i + 1}': info, 'TENSÃO_CARGA': tensao, 'DESCRIÇÃO_CARGA': descricao, 'TAG_CARGA': tag_destino})

        id_org_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=ccm, tb_eq_ele_id_os_p=os_id).pk
        id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=aux, tb_eq_ele_id_os_p=os_id).pk
        id_tipo_funcao_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_nome='ALIMENTAÇÃO SIST. AUXILIARES').pk
        ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_funcao_cabo)]
        ids_funcao_os = [celula.pk for celula in
                         TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_funcao_geral, tb_fos_id_os=os_id)]
        lista_funcao_os = [celula.tb_lig_id_fos.pk for celula in
                           TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_eqp, tb_lig_id_fos__in=ids_funcao_os, tb_lig_id_orig_eq_ele=id_org_eqp)]
        lista_cabo_cor = [[celula.tb_dim_borne_cor, celula.tb_dim_borne_nome] for celula in
                          TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os, tb_dim_borne_tipo='ORIGEM')]
        for i, cabo_cor in enumerate(lista_cabo_cor):
            dict_cor_cabos.update({f'ALIM_VEIA{i + 1}': cabo_cor[0]})
            dict_cor_cabos.update({f'CARGA_VEIA{i + 1}': cabo_cor[0]})
            dict_cor_cabos.update({f'FASE{i + 1}': cabo_cor[1]})
            dict_cor_cabos.update({f'FASE{i + 1}{i + 1}': cabo_cor[1]})



            if len(lista_ids_aux) == 0:
                dict_feeder_orig['QD_UPS'].update(dict_formacao_painel)
                dict_feeder_orig['QD_UPS'].update(dict_cor_cabos)
            else:
                dict_feeder_orig['QS_AUX'].update(dict_formacao_painel)
                dict_feeder_orig['QS_AUX'].update(dict_cor_cabos)



    return dict_feeder_orig, lista_aux

def aux_gera_dicionario_painel(os_id, maior_rev, tag_painel_origem, tag_painel, tipo_destino):
    """
    QUESTÃO EM ABERTO!!!!!!!!!!!!!!!!!!
    Como as fases vão ficar guardadas?
    """
    try:
        if tipo_destino == 'ALIMENTAÇÃO SIST. AUXILIARES':
            tipo_cabo = 'SINAL_PAINEL'
        if tipo_destino == 'ALIMENTAÇÃO DE PAINÉIS':
            tipo_cabo = 'PAINEL'
        dict_painel_inversor = {tipo_cabo: {}}
        qs_revisao_painel = TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=tag_painel_origem,
                                                               tb_rev_lc_destino=tag_painel,
                                                               tb_rev_lc_nome_aba=tipo_destino,
                                                               tb_rev_lc_rev=maior_rev,
                                                               tb_rev_lc_id_os=os_id)
        if len(qs_revisao_painel) == 0:
            return
        lista_fases = [celula.tb_rev_lc_circuito[celula.tb_rev_lc_circuito.find('/') + 1:] for celula in qs_revisao_painel]

        for i, fase in enumerate(lista_fases):
            dict_painel_inversor[tipo_cabo].update({f'FASE_{i + 1}': fase})

        dict_painel_inversor[tipo_cabo].update(aux_formacao_painel(os_id, tag_painel_origem, tag_painel, maior_rev, tipo_destino))

        return dict_painel_inversor
    except Exception as e:
        print(e)

def aux_gera_dicionario_painel_carga_e_alimentador(os_id, maior_rev, tag_painel_origem, tag_painel_destino, tipo_destino):
    qs_rev_lc = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_painel_destino,
                                                   tb_rev_lc_origem=tag_painel_origem,
                                                   tb_rev_lc_nome_aba=tipo_destino,
                                                   tb_rev_lc_id_os=os_id,
                                                   tb_rev_lc_rev=maior_rev
                                                   ).first()

    qs_equip_eletric_origem = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel_origem, tb_eq_ele_id_os_p=os_id)
    qs_equip_eletric_destino = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel_destino, tb_eq_ele_id_os_p=os_id)
    id_tipo_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).pk
    ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_cabo)]
    ids_funcao_os = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_os=os_id, tb_fos_id_fg__in=ids_funcao_geral)]
    #..tb_gav_id_cub.tb_cub_nome
    #gaveta = [celula.tb_lig_id_dest_gav for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=qs_equip_eletric_origem.pk, tb_lig_id_orig_eq_ele=qs_equip_eletric_destino.pk, tb_lig_id_acess_os__in=ids_funcao_os)]
    corrente = qs_equip_eletric_destino.tb_eq_ele_corrente
    tensao = qs_equip_eletric_destino.tb_eq_ele_tensao
    if tensao is None:
        tensao = ''
    if corrente is None:
        corrente = ''
    dict_carga = {'PAINEL_CARGA': {'CORRENTE_PAINEL_CARGA': corrente,
                                   'TENSÃO_PAINEL_CARGA': tensao,
                                   'TAG_PAINEL_CARGA': tag_painel_destino}
                 }

    dict_alim = {'PAINEL_ALIMENTADOR': {'TAG_PAINEL': tag_painel_origem,
                                        'COL&GAV': qs_rev_lc.tb_rev_lc_cub_gav_orig}}
    dict_resul = {}
    dict_resul.update(dict_carga)
    dict_resul.update(dict_alim)

    return dict_resul
# **********************************************************************************************************************
def aux_formacao_motor(os_id, tag_motor, maior_rev, tipo_destino):

    qs_revisao_lista_cabos_info = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
                                                                     tb_rev_lc_nome_aba=tipo_destino,
                                                                     tb_rev_lc_id_os=os_id,
                                                                     tb_rev_lc_rev=maior_rev
                                                                     )
    dict_formacao = {}
    lista_tag_cabo = [celula.tb_rev_lc_circuito for celula in qs_revisao_lista_cabos_info]
    flag = False
    for i, tag_cabo in enumerate(lista_tag_cabo):
        # FORMAÇÃO, TAG CABO E SEÇÃO:
        formacao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_motor,
                                                   tb_rev_lc_circuito=tag_cabo,
                                                   tb_rev_lc_rev=maior_rev).tb_rev_lc_formacao

        secao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_motor,
                                                tb_rev_lc_circuito=tag_cabo,
                                                tb_rev_lc_rev=maior_rev).tb_rev_lc_secao

        if secao[-2:] == ',0':
            secao = secao[:-2]

        if formacao[-2:] == 'sh':
            info = f'{tag_cabo} - {formacao[:3]} ({formacao[4]} x {secao}) {formacao[-4:]} mm²'
        else:
            info = f'{tag_cabo} - {formacao[:3]} ({formacao[-1:]} x {secao}) mm²'

        if info[info.find('/') + 1] not in ['T', 'N']:
            dict_formacao.update({f'TAG_CABO_FORMACAO_{i + 1}': info})
            flag = True
        else:
            dict_formacao.update({f'TAG_CABO_TERRA_FORMACAO_{i + 1}': info})

    id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_motor, tb_eq_ele_id_os_p=os_id).pk
    if tipo_destino != 'ATERRAMENTO':

        qs_tipo_cabo_funcao = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).tb_tc_f_id
        qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_id_tc=qs_tipo_cabo_funcao)
        lista_funcao_geral = [celula.tb_fg_id for celula in qs_funcao_geral]
        qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_fg__in=lista_funcao_geral, tb_fos_id_os=os_id)
        lista_funcao_os = [celula.tb_fos_id for celula in qs_funcao_os]
        qs_diagrama_interligacao_borne = TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os,
                                                                                    tb_dim_borne_tipo='ORIGEM')
        lista_cabo_cor = [celula.tb_dim_borne_cor for celula in qs_diagrama_interligacao_borne]

        id_tipo_funcao_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).pk

        ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_funcao_cabo)]

        ids_funcao_os = [celula.pk for celula in
                         TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_funcao_geral, tb_fos_id_os=os_id)]

        lista_funcao_os = [celula.tb_lig_id_fos.pk for celula in
                           TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=ids_funcao_os)]

        lista_cabo_cor = [[celula.tb_dim_borne_cor, celula.tb_dim_borne_nome] for celula in
                          TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os,
                                                                     tb_dim_borne_tipo='ORIGEM')]

        for i, cor_cabo in enumerate(lista_cabo_cor):
            # COR DOS CABOS:
            dict_formacao.update({f'CARGA_VEIA{i + 1}': cor_cabo[0]})
            dict_formacao.update({f'ALIM_VEIA{i + 1}': cor_cabo[0]})
            dict_formacao.update({f'FASE{i + 1}': cor_cabo[1]})
            dict_formacao.update({f'FASE{i + 1}{i + 1}': cor_cabo[1]})
    else:
        qs_tipo_cabo_funcao = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).tb_tc_f_id
        qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_id_tc=qs_tipo_cabo_funcao, tb_fg_tipo='SINAL')
        qs_funcao_geral = [celula.tb_fg_id for celula in qs_funcao_geral]
        qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_fg__in=qs_funcao_geral)
        qs_funcao_os = [celula.tb_fos_id for celula in qs_funcao_os]
        qs_diagrama_interligacao_borne = TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=qs_funcao_os)
        qs_diagrama_interligacao_borne = [celula.tb_dim_borne_cor for celula in qs_diagrama_interligacao_borne]
        for i, cor_cabo in enumerate(qs_diagrama_interligacao_borne):
            dict_formacao.update({f'ALIM_TERRA_VEIA{i + 1}': cor_cabo})


    return dict_formacao

def aux_formacao_motor_acessorio(os_id, tag_motor, maior_rev, tipo_destino):
    """
    Função auxiliar para preenchimento das informações dos TAGS dos cabos com suas respectivas formações e cor.
    Args:
        os_id -> Inteiro e primary-key do código da ordem de serviço. (Int)
        tipo_destino -> String que é o código que representa o equipamento no destino. (String)
        tag_motor -> String a tag do motor. (String)
        maior_rev -> Inteiro e primary-key da maior resvisão. (Inteiro)

    Returns:
        dict_formacao ->
        ...
    """
    try:
        qs_revisao_lista_cabos_info = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
                                                                         tb_rev_lc_nome_aba=tipo_destino,
                                                                         tb_rev_lc_id_os=os_id,
                                                                         tb_rev_lc_rev=maior_rev
                                                                         )
        dict_formacao = {}
        lista_tag_cabo = [celula.tb_rev_lc_circuito for celula in qs_revisao_lista_cabos_info]
        for i, tag_cabo in enumerate(lista_tag_cabo):

            # FORMAÇÃO, TAG CABO E SEÇÃO:
            formacao = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
                                                          tb_rev_lc_circuito=tag_cabo).first().tb_rev_lc_formacao

            secao = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
                                                       tb_rev_lc_circuito=tag_cabo).first().tb_rev_lc_secao

            if secao[-2:] == ',0' and secao != '1,0':
                secao = secao[:-2]

            if formacao[-2:] == 'sh':
                if formacao.find('P') != -1 or formacao.find('T') != -1:
                    info = f'{tag_cabo} - 1 x ({formacao[0]} x (1{formacao[1]} x {secao})) + {formacao[-2:]} mm²'
                else:
                    info = f'{tag_cabo} - {formacao[:3]} ({formacao[4]} x {secao}) {formacao[-4:]} mm²'
            else:
                info = f'{tag_cabo} - {formacao[:3]} ({formacao[-1:]} x {secao}) mm²'

            dict_formacao.update({f'TAG_CABO_FORMACAO_{i + 1}': info})

        # lista_cor_cabo = [celula.tb_rev_lc_veia for celula in qs_revisao_lista_cabos_info]

        id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_motor, tb_eq_ele_id_os_p=os_id).pk

        id_tipo_funcao_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).pk

        ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_funcao_cabo)]

        ids_funcao_os = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_funcao_geral,
                                                                           tb_fos_id_os=os_id)]

        lista_funcao_os = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp,
                                                                                          tb_lig_id_fos__in=ids_funcao_os)]

        lista_cabo_cor = [[celula.tb_dim_borne_cor, celula.tb_dim_borne_nome] for celula in
                          TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os,
                                                                     tb_dim_borne_tipo='ORIGEM', tb_dim_borne_formacao=formacao)]
        for i, cor_cabo in enumerate(lista_cabo_cor):
            # COR DOS CABOS:
            dict_formacao.update({f'CARGA_VEIA{i + 1}': cor_cabo[0]})
            dict_formacao.update({f'ALIM_VEIA{i + 1}': cor_cabo[0]})
            dict_formacao.update({f'FASE{i + 1}': cor_cabo[1]})
            dict_formacao.update({f'FASE{i + 1}{i + 1}': cor_cabo[1]})

        return dict_formacao
    except Exception as e:
        print(e)

def aux_formacao_painel(os_id, tag_painel_origem, tag_painel, maior_rev, tipo_destino):
    """
    """
    try:
        qs_revisao_lc_info_painel = TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=tag_painel_origem,
                                                                       tb_rev_lc_destino=tag_painel,
                                                                       tb_rev_lc_nome_aba=tipo_destino,
                                                                       tb_rev_lc_id_os=os_id,
                                                                       tb_rev_lc_rev=maior_rev
                                                                       )
        dict_formacao_painel = {}
        lista_tag_cabo = [celula.tb_rev_lc_circuito for celula in qs_revisao_lc_info_painel]
        for i, tag_cabo in enumerate(lista_tag_cabo):
            # FORMAÇÃO, TAG CABO E SEÇÃO:

            formacao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_painel,
                                                       tb_rev_lc_circuito=tag_cabo,
                                                       tb_rev_lc_id_os=os_id,
                                                       tb_rev_lc_rev=maior_rev).tb_rev_lc_formacao

            secao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_painel,
                                                    tb_rev_lc_circuito=tag_cabo,
                                                    tb_rev_lc_id_os=os_id,
                                                    tb_rev_lc_rev=maior_rev
                                                    ).tb_rev_lc_secao

            if secao[-2:] == ',0':
                secao = secao[:-2]
            if formacao[-2:] == 'sh':
                info = f'{tag_cabo} - {formacao[:3]} ({formacao[4]} x {secao}) {formacao[-4:]} mm²'
            else:
                info = f'{tag_cabo} - {formacao[:3]} ({formacao[-1:]} x {secao}) mm²'

            dict_formacao_painel.update({f'TAG_CABO_FORMACAO_{i + 1}': info})

        id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel, tb_eq_ele_id_os_p=os_id).pk
        id_tipo_funcao_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).pk
        ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_funcao_cabo)]
        ids_funcao_os = [celula.pk for celula in
                         TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_funcao_geral, tb_fos_id_os=os_id)]
        lista_funcao_os = [celula.tb_lig_id_fos.pk for celula in
                           TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=ids_funcao_os)]
        lista_cabo_cor = [[celula.tb_dim_borne_cor, celula.tb_dim_borne_nome] for celula in
                          TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os, tb_dim_borne_tipo='ORIGEM')]

        for i, cabo_cor in enumerate(lista_cabo_cor):
            dict_formacao_painel.update({f'ALIM_VEIA{i + 1}': cabo_cor[0]})
            dict_formacao_painel.update({f'CARGA_VEIA{i + 1}': cabo_cor[0]})
            dict_formacao_painel.update({f'FASE{i + 1}': cabo_cor[1]})
            dict_formacao_painel.update({f'FASE{i + 1}{i + 1}': cabo_cor[1]})

        return dict_formacao_painel
    except Exception as e:
        print(e)

def aux_busca_infos_bornes(os_id, tag_painel, tipo_destino):
    """
    """
    try:

        dict_formacao_painel = {}



        id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel, tb_eq_ele_id_os_p=os_id).pk

        id_tipo_funcao_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).pk

        ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_funcao_cabo)]

        ids_funcao_os = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_funcao_geral, tb_fos_id_os=os_id)]

        lista_funcao_os = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=ids_funcao_os)]

        lista_cabo_cor = [[celula.tb_dim_borne_cor, celula.tb_dim_borne_nome] for celula in TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os, tb_dim_borne_tipo='ORIGEM')]

        for i, cabo_cor in enumerate(lista_cabo_cor):
            dict_formacao_painel.update({f'ALIM_VEIA{i + 1}': cabo_cor[0]})
            dict_formacao_painel.update({f'CARGA_VEIA{i + 1}': cabo_cor[0]})
            dict_formacao_painel.update({f'FASE{i + 1}': cabo_cor[1]})
            dict_formacao_painel.update({f'FASE{i + 1}{i + 1}': cabo_cor[1]})

        return dict_formacao_painel
    except Exception as e:
        print(e)

# Função que verifica se o motor tem acessorios por um caminho robusto no database.
def aux_acessorios_verificacao(tag_motor, os_id):
    """
    Função que verifica se o motor tem acessorios por um caminho robusto no database.
    Args:
        tag_motor -> String a tag do motor. (String)
        id_os -> Inteiro/primary-key da ordem de serviço. (Int)
    Returns:
        lista_acessorios -> Lista com os acessórios do tag_motor. (Lista)
    """
    try:
        qs_equip_eletric = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag=tag_motor).tb_eq_ele_id
        qs_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=qs_equip_eletric)  # TROCADO!!!!!
        qs_ligacao = [celula.tb_lig_id_fos.pk for celula in qs_ligacao]
        qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id__in=qs_ligacao)
        qs_funcao_os = [celula.tb_fos_id_fg.pk for celula in qs_funcao_os]
        qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_id__in=qs_funcao_os, tb_fg_tipo='ACESSORIO')  # !!!!
        if qs_funcao_geral:
            qs_funcao_geral = [celula.tb_fg_id_tc.pk for celula in qs_funcao_geral]
            qs_tipo_cabo_funcao = TbTipoCaboFuncao.objects.filter(tb_tc_f_id__in=qs_funcao_geral)
            lista_acessorios = [celula.tb_tc_f_nome for celula in qs_tipo_cabo_funcao]
            return lista_acessorios
        else:
            return None
    except:
        return None

def aux_tipo_destino_verificacao(os_id, rev_lc_origem, mais_um_parametro):
    """
    """
    try:
        qs_equip_eletric = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag=rev_lc_origem).tb_eq_ele_id
        qs_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=qs_equip_eletric)
        qs_ligacao = [celula.tb_lig_id_fos.pk for celula in qs_ligacao]
        qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id__in=qs_ligacao)
        qs_funcao_os = [celula.tb_fos_id_fg.pk for celula in qs_funcao_os]
        qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_id__in=qs_funcao_os)
        qs_funcao_geral = [celula.tb_fg_id_tc.pk for celula in qs_funcao_geral]
        qs_tipo_cabo_funcao = TbTipoCaboFuncao.objects.filter(tb_tc_f_id__in=qs_funcao_geral)
        tipo_destino = [celula.tb_tc_f_nome for celula in qs_tipo_cabo_funcao]
        return tipo_destino
    except Exception as e:
        print(e)

# **********************************************************************************************************************
#                                                FUNÇÕES AUXILIARES GERAIS
# **********************************************************************************************************************
def funcao_busca_id_funcao_os(fg_desc, os_p_id):
    """
     Função que busca o id na tabela tb_funcao_os.
     Args:
         fg_desc -> Descrição da tabela tb_funcao_geral. (String)
     Returns:
         id_funcao_os -> Inteiro e primary key da tabela. (Int)
     """
    qs_funcao_geral = TbFuncaoGeral.objects.get(tb_fg_desc=fg_desc).tb_fg_id
    id_funcao_os = TbFuncaoOs.objects.get(tb_fos_id_fg=qs_funcao_geral, tb_fos_id_os=os_p_id).tb_fos_id
    return id_funcao_os

def encontra_infos_trafo(origem, os_id):
    QsetInfos=TbEquipEletric.objects.get(tb_eq_ele_tag=origem, tb_eq_ele_id_os_p=os_id)
    try:
        tensao = str(int(QsetInfos.tb_eq_ele_tensao / 1000)) + ' kV'
    except:
        tensao = 'Não Encontrada'
    try:
        potencia = str(int(QsetInfos.tb_eq_ele_potencia_kva / 1000)) + ' kVA'
    except:
        potencia = 'Não Encontrada'
    try:
        corrente = str(int(QsetInfos.tb_eq_ele_corrente)) + 'A'
    except:
        corrente = 'Não Encontrada'
    dict_infos_trafo = {'TAG_CARGA': origem, 'POTENCIA_TRANFORMADOR': potencia, 'TENSAO_TRANSFORMADOR': tensao, 'CORRENTE_TRANSFORMADOR': corrente}
    return dict_infos_trafo

def encontra_infos_painel(ccm, os_id, maior_rev):
    tag_destino=TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_origem=ccm, tb_rev_lc_rev=maior_rev).first().tb_rev_lc_origem
    QsDestino = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_destino, tb_eq_ele_id_os_p=os_id)
    tensao = str(int(QsDestino.tb_eq_ele_tensao)) + ' V'
    corrente = str(int(QsDestino.tb_eq_ele_corrente)) + 'A'
    dict_infos_trafo = {'PAINEL_CARGA': {'TAG_PAINEL_CARGA': ccm, 'TENSAO_PAINEL_CARGA': tensao, 'CORRENTE_PAINEL_CARGA': corrente}}
    return dict_infos_trafo

def encontra_cabo_painel_painel(tag_origem, tag_destino, os_id, maior_rev):

    dicionario_cabo = aux_formacao_painel(os_id, tag_origem, tag_destino, maior_rev, 'ALIMENTAÇÃO DE PAINÉIS')
    return {'PAINEL': dicionario_cabo}

def funcao_busca_desc_e_formacao(id_os, fg_nome):
    """
    Função que busca a descrição da função do cabo e a formação do mesmo.
    Args:
         id_os -> Inteiro/primary-key da ordem de serviço. (Int)
         fg_desc -> String do nome da função. (String)
     Returns:
         fg_nome -> Dicionário com a descrição da função e com a formação do cabo

        {
        'DESCRICAO': descricao_funcao,
        'FORMACAO': form_cabo_set[0]
        }
    """
    qs_funcao_geral = TbFuncaoGeral.objects.get(tb_fg_nome=fg_nome)
    descricao_funcao = qs_funcao_geral.tb_fg_desc
    fg_id = qs_funcao_geral.tb_fg_id
    qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_os=id_os, tb_fos_id_fg=fg_id)
    fos_id = [celula.tb_fos_id for celula in qs_funcao_os]
    qs_ligacao = TbLigacao.objects.filter(tb_lig_id_fos__in=fos_id)
    lig_id = [celula.tb_lig_id for celula in qs_ligacao]
    qs_lista_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=lig_id)
    cabos_id = [celula.tb_lista_cabos_id for celula in qs_lista_cabos]
    qs_lista_cabos_tags = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=cabos_id)
    form_cabo = [celula.tb_lc_tags_form_cabo for celula in qs_lista_cabos_tags]
    form_cabo_set = list(set(form_cabo))
    if len(form_cabo_set) < len(form_cabo):
        print('ALGO TEM QUE SER FEITO')

    dict_desc_formacao = {'DESCRICAO': descricao_funcao, 'FORMACAO': form_cabo_set[0]}
    return dict_desc_formacao

def funcao_busca_equip_da_funcao(fg_nome):
    """
    Função que busca o equipamento em tb_equip_eletric em termos do nome do tipo de função na tabela tb_funcao_geral.
    Args:
        fg_nome -> String que representa o nome da função. (String)
    Returns:
        lista_equips -> Lista dos equipamentos que tem a função em questão. (Lista)
    """

    qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_nome=fg_nome)
    fg_id = [celula.tb_fg_id for celula in qs_funcao_geral]
    qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_fg__in=fg_id)
    lig_id_fos = [celula.tb_fos_id for celula in qs_funcao_os]
    qs_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lig_id_fos)
    qs_equip_eletic = TbEquipEletric.objects.filter(tb_eq_ele_id__in=qs_ligacao)
    lista_equips = [celula.tb_eq_ele_tag for celula in qs_equip_eletic]

    return lista_equips

def funcao_puxa_id_os(os_p_num):
    os_pk = TbOsProjeto.objects.get(tb_os_p_num=os_p_num).pk
    return os_pk

def funcao_busca_func_geral(os_p_num):

    """
    """

    os_id = funcao_puxa_id_os(os_p_num)
    qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_os=os_id)
    lista_funcao_geral = [celula.tb_fos_id_fg.tb_fg_nome for celula in qs_funcao_os]

    return lista_funcao_geral

def funcao_busca_funcoes_equipamento(tag_painel, tipo_funcao, maior_rev, id_os):

    id_eqp=TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel, tb_eq_ele_id_os_p=id_os)
    QsetLigacoes=TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp)
    ids_funcao_os = [celula.tb_lig_id_fos.tb_fos_id_fg.pk for celula in QsetLigacoes]
    QsetTipoFuncao=TbFuncaoGeral.objects.filter(pk__in=ids_funcao_os, tb_fg_tipo=tipo_funcao)
    lista_funcoes_alim = [celula.tb_fg_id_tc.tb_tc_f_nome for celula in QsetTipoFuncao]
    lista_funcoes_alim = list(set(lista_funcoes_alim))

    return lista_funcoes_alim

def funcao_busca_todas_funcoes_equipamento(tag_origem, tag_painel, id_os):

    id_eqp=TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel, tb_eq_ele_id_os_p=id_os)
    id_eqp_orig = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_origem, tb_eq_ele_id_os_p=id_os)
    QsetLigacoes=TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_dest_eq_ele=id_eqp_orig)
    ids_funcao_os = [celula.tb_lig_id_fos.tb_fos_id_fg.pk for celula in QsetLigacoes]
    QsetTipoFuncao=TbFuncaoGeral.objects.filter(pk__in=ids_funcao_os)
    lista_funcoes_alim = [celula.tb_fg_id_tc.tb_tc_f_nome for celula in QsetTipoFuncao]
    lista_funcoes_alim = list(set(lista_funcoes_alim))

    return lista_funcoes_alim

def encontra_tipo_pn(tag_painel, maior_rev, os_id):
    try:
        #antigo##lista_destinos = [celula.tb_rev_lc_destino for celula in TbRevisaoListaCabos.objects.filter(tb_rev_lc_origem=tag_painel, tb_rev_lc_rev=maior_rev)]
        id_painel = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel, tb_eq_ele_id_os_p=os_id).pk ##revisado
        lista_destinos = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_painel)] ## revisado


        destinos = list(set(lista_destinos))
        lista_ids_destino = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_destinos, tb_eq_ele_id_os_p=os_id)]

        lista_ids_tp = [celula.tb_info_motor_id_tp.pk for celula in TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele__in=lista_ids_destino)]
        lista_ids_tp_vfd = [celula.tb_tp_tipo for celula in TbTipoPartida.objects.filter(tb_tp_tipo='INVERSOR', tb_tp_id__in=lista_ids_tp)]
        if len(lista_ids_tp_vfd) == 0:
            return 'painel-aux'
    except Exception as e:
        return 'painel-padrao'
    if len(lista_destinos) == 1:
        return 'stand-alone'
    else:
        return 'painel-padrao'

def busca_eqp_alim(tag_ccm, id_os):
    id_eqp=TbEquipEletric.objects.get(tb_eq_ele_tag=tag_ccm, tb_eq_ele_id_os_p=id_os).pk
    lista_alimentadores = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_tipo='ALIMENTACAO')]
    lista_alimentadores = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg__in=lista_alimentadores, tb_fos_id_os=id_os)]
    lista_origem = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=lista_alimentadores)]
    lista_origem = list(set(lista_origem))
    for origem in lista_origem:
        tipo_eqp = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem).tb_eq_ele_tipo
        if tipo_eqp == 'TR':
            resultado = origem
            break
        origem2 = origem
        for _ in range(3):
            id_eqp = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem2).pk

            lista_origem2 = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp)]
            lista_origem2 = list(set(lista_origem2))

            for origem2 in lista_origem2:
                tipo_eqp = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem2).tb_eq_ele_tipo
                if tipo_eqp == 'TR':
                    resultado = origem
                    break





        ###################################################################################################
        ###################################################################################################
        ###################################################################################################
        #id_eqp = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem2).pk

        #lista_origem2 = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp)]
        #lista_origem2 = list(set(lista_origem2))

        #for origem2 in lista_origem2:
        #    tipo_eqp = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem2).tb_eq_ele_tipo
        #    if tipo_eqp == 'TR':
        #        resultado = origem
        #        break
        ###################################################################################################
        ###################################################################################################
        ###################################################################################################
        #id_eqp = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem).pk

        #lista_origem2 = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp)]
        #lista_origem2 = list(set(lista_origem2))

        #for origem2 in lista_origem2:
        #    tipo_eqp = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem2).tb_eq_ele_tipo
       #     if tipo_eqp == 'TR':
       #         resultado = origem
       #         break
    return resultado

def encontra_aux_trafo(ccm, origem, id_os):
    id_eqp_ccm = TbEquipEletric.objects.get(tb_eq_ele_tag=ccm, tb_eq_ele_id_os_p=id_os).pk
    id_eqp_origem = TbEquipEletric.objects.get(tb_eq_ele_tag=origem, tb_eq_ele_id_os_p=id_os).pk
    id_pn_aux = [celula.pk for celula in TbTipoCaboFuncao.objects.filter(tb_tc_f_sigla__in=['CA', 'PNN'])]
    id_pn_aux = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc__in=id_pn_aux)]
    id_pn_aux = TbFuncaoOs.objects.filter(tb_fos_id_os=id_os, tb_fos_id_fg__in=id_pn_aux)
    destinos_ccm_f1 = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp_ccm, tb_lig_id_fos__in=id_pn_aux)]
    QsetAuxTrafo = TbFuncaoGeral.objects.none()
    for valor in ['SERVIÇOS AUXILIARES', 'UPS']:
         QsetAuxTrafo= QsetAuxTrafo | TbEquipEletric.objects.filter(tb_eq_ele_tag__in=destinos_ccm_f1, tb_eq_ele_id_os_p=id_os, tb_eq_ele_desc_pt__icontains=valor)
    destinos_ccm = [celula.tb_eq_ele_tag for celula in QsetAuxTrafo]
    return destinos_ccm

def encontra_aux_trafo_lista_cabos(ccm, origem, id_os):
    ##revisao##QsetListaCabo=TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=id_os, tb_rev_lc_destino=ccm, tb_rev_lc_nome_aba__in=['ALIMENTAÇÃO SIST. AUXILIARES', 'ALIMENTAÇÃO DE PAINÉIS'])
    ##revisao##destinos_ccm_f1 = list(set([celula.tb_rev_lc_origem for celula in QsetListaCabo]))
    #################revisado##################
    id_eqp_origem = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=origem).pk
    id_eqp_destino = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag=ccm).pk

    ids_tipo_funcao = [celula.pk for celula in TbTipoCaboFuncao.objects.filter(tb_tc_f_nome__in=['ALIMENTAÇÃO SIST. AUXILIARES', 'ALIMENTAÇÃO DE PAINÉIS'])]
    ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc__in=ids_tipo_funcao)]
    ids_funcao_os = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_fg=ids_funcao_geral, tb_fos_id_os=id_os)]

    ids_destino = [celula.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp_destino, tb_lig_id_fos__in=ids_funcao_os)]
    destinos_ccm_f1 = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=id_os, pk=ids_destino).tb_eq_ele_tag
    destinos_ccm_f1 = list(set(destinos_ccm_f1))
    ############################################
    QsetAuxTrafo = TbFuncaoGeral.objects.none()
    for valor in ['SERVIÇOS AUXILIARES', 'UPS']:
         QsetAuxTrafo= QsetAuxTrafo | TbEquipEletric.objects.filter(tb_eq_ele_tag__in=destinos_ccm_f1, tb_eq_ele_id_os_p=id_os, tb_eq_ele_desc_pt__icontains=valor)
    destinos_ccm = [celula.tb_eq_ele_tag for celula in QsetAuxTrafo]
    return destinos_ccm

def encontra_origem(tag_ccm, id_os):
    id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_ccm, tb_eq_ele_id_os_p=id_os).pk
    id_tipo_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_sigla='PNN').pk
    lista_alimentadores = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_tipo='ALIMENTACAO', tb_fg_id_tc=id_tipo_cabo)]

    lista_alimentadores = [celula.pk for celula in
                           TbFuncaoOs.objects.filter(tb_fos_id_fg__in=lista_alimentadores, tb_fos_id_os=id_os)]
    lista_origem = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in
                    TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=lista_alimentadores)]
    lista_origem = list(set(lista_origem))
    if len(lista_origem) == 1:
        origem = lista_origem[0]
    else:
        return
    tipo=TbEquipEletric.objects.get(tb_eq_ele_tag=origem, tb_eq_ele_id_os_p=id_os).tb_eq_ele_tipo
    if tipo == 'PN' or tipo == 'TR':
        return origem
    else:
        id_eqp=TbEquipEletric.objects.get(tb_eq_ele_tag=origem).pk
        lista_origem = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in
                        TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=lista_alimentadores)]
        if len(lista_origem) == 1:
            origem = lista_origem[0]
            return origem
        else:
            return

def encontra_destino(tag_eqp, id_os):
    id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_eqp, tb_eq_ele_id_os_p=id_os).pk
    lista_destino = [celula.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for celula in
                    TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_eqp)]
    lista_destino = list(set(lista_destino))
    if len(lista_destino) == 1:
        destino = lista_destino[0]
    else:
        return
    tipo = TbEquipEletric.objects.get(tb_eq_ele_tag=destino).tb_eq_ele_tipo
    if tipo == 'PN':
        return destino
    else:
        id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=destino).pk
        lista_destino = [celula.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for celula in
                        TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=lista_alimentadores)]
        if len(lista_destino) == 1:
            origem = lista_destino[0]
            return origem
        else:
            return

def verifica_existencia_barramento(origem, rev_lc_origem, os_id):
    id_origem=TbEquipEletric.objects.get(tb_eq_ele_tag=origem, tb_eq_ele_id_os_p=os_id).pk
    lista_destino = [celula.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_origem)]
    for tag in lista_destino:
        if tag == rev_lc_origem:
            return False
        try:
            tipo_device=TbEquipEletric.objects.get(tb_eq_ele_tag=tag).tb_eq_ele_tipo
        except:
            pass
        if tipo_device == 'BR':
            return True
    return False

def encontra_tipo_origem(origem, os_id):
    tipo_origem = TbEquipEletric.objects.get(tb_eq_ele_tag=origem, tb_eq_ele_id_os_p=os_id).tb_eq_ele_tipo
    return tipo_origem

def encontra_revisao(rev_lc_origem, os_id, area_id):
    maior_rev = TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_id_area=area_id, tb_rev_lc_destino=rev_lc_origem
                                                   ).order_by('-tb_rev_lc_rev').values_list('tb_rev_lc_rev', flat=True).first()
    return maior_rev

def get_gaveta(item):
    key, value = item
    return value['PAINEL_ALIMENTADOR']['COL&GAV']

def renomear_folhas(dicionario):
    folha = 5
    for equipamento in dicionario:
        dicionario[equipamento]['Titulo_tipico']['FOLHA'] = folha
        folha = folha + 1
    return dicionario

def converter_lista_de_textos(lista_textos):
    nova_lista = []
    for texto in lista_textos:
        # Substitui ' e ' por ', ' para uniformizar a separação
        texto = texto.replace(' e ', ', ')
        # Divide o texto por ', ' e remove possíveis espaços extras
        nova_lista.extend([item.strip() for item in texto.split(',')])
    return nova_lista

def ordenar_lista_e_mover_vd(lista_textos):
    # Converte a lista de strings em uma lista de elementos individuais
    nova_lista = []
    for texto in lista_textos:
        texto = texto.replace(' e ', ', ')
        nova_lista.extend([item.strip() for item in texto.split(',')])

    # Ordena a lista
    nova_lista.sort()

    # Verifica se 'Vd' está na lista e remove
    if 'Vd' in nova_lista:
        nova_lista.remove('Vd')
        nova_lista.append('Vd')  # Adiciona 'Vd' ao final

    return nova_lista

def funcao_paineis_tensao_diferente(os, sub_area_nome, rev_lc_origem, dict_cabecalho):
    try:
        os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
        area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk
        eqp_origem_id = TbEquipEletric.objects.get(tb_eq_ele_tag=rev_lc_origem, tb_eq_ele_id_os_p=os_id)
        ids_destino = [celula.tb_lig_id_orig_eq_ele.pk for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=eqp_origem_id)]
        trafos_aux = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tipo='TR', pk__in=ids_destino)]
        maior_rev = encontra_revisao(rev_lc_origem, os_id, area_id)
        dict_aux = {}
        global folha_cabecalho
        num_folha = folha_cabecalho
    except Exception as e:
        print(e)

    for id_trafo_aux in trafos_aux:

        try:
            ids_ligacoes_painel_trafo = [celula.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_trafo_aux, tb_lig_id_dest_eq_ele=eqp_origem_id)]
            ids_lista_cabos = [celula.pk for celula in TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=ids_ligacoes_painel_trafo)]
            tag_cabo = [celula.tb_lc_tags_tag_cabo for celula in TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=ids_lista_cabos)]
            tag_trafo = TbEquipEletric.objects.get(pk=id_trafo_aux).tb_eq_ele_tag
            tag_painel_destino = TbLigacao.objects.get(tb_lig_id_dest_eq_ele=id_trafo_aux).tb_lig_id_orig_eq_ele.tb_eq_ele_tag
            dict_aux[tag_painel_destino] = {}
            dict_aux[tag_painel_destino]['PAINEL_TRAFO_COMPARTILHADO'] = {}
            dict_aux[tag_painel_destino]['TRAFO_PAINEL'] = {}
            dict_aux[tag_painel_destino]['TRAFO_PAINEL'].update(aux_formacao_motor(os_id, tag_painel_destino, maior_rev, 'ALIMENTAÇÃO DE PAINÉIS'))
            dict_aux[tag_painel_destino]['TRAFO_PAINEL'].update(aux_formacao_motor(os_id, tag_trafo, maior_rev, 'ATERRAMENTO'))
            dict_aux[tag_painel_destino]['PAINEL_TRAFO_COMPARTILHADO'].update(aux_formacao_motor(os_id, tag_trafo, maior_rev, 'ALIMENTAÇÃO DE TRANSFORMADORES'))
            dict_aux[tag_painel_destino]['PAINEL_TRAFO_COMPARTILHADO'].update({'LIGACAO_OS': function_search_funcao_dest_os(tag_painel_destino, os_id, area_id)})
            #dict_tipo_partida[equip_partida].update(aux_formacao_motor(os_id, tag_motor, maior_rev, 'ALIMENTAÇÃO MOTORES'))


            ##########
            #dict_aux[tag_painel_destino]['TESTE'] = {}
            #dict_aux[tag_painel_destino]['TESTE'].update(aux_formacao_motor(os_id, tag_painel_destino, maior_rev, 'ALIMENTAÇÃO DE PAINÉIS'))
            #dict_aux[tag_painel_destino]['TESTE'].update(aux_formacao_motor(os_id, tag_trafo, maior_rev, 'ATERRAMENTO'))
            #dict_aux[tag_painel_destino]['TESTE'].update(aux_formacao_motor(os_id, tag_trafo, maior_rev, 'ALIMENTAÇÃO DE TRANSFORMADORES'))
            ##########


            #dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_carga_e_alimentador(os_id, maior_rev, rev_lc_origem, tag_painel_destino,'ALIMENTAÇÃO DE PAINÉIS'))
            #dict_aux[tag_painel_destino].update(aux_gera_dicionario_legenda_diagrama(os_id, tag_painel_destino, rev_lc_origem, maior_rev, dict_cabecalho))
            #dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_alimentador(os_id, area_id, rev_lc_origem, tag_motor, ['ALIMENTAÇÃO MOTORES']))
            dict_aux[tag_painel_destino]['TRAFO_PAINEL'].update(aux_formacao_motor(os_id, tag_painel_destino, maior_rev, 'ATERRAMENTO'))
            dict_aux[tag_painel_destino]['PAINEL_TRAFO_COMPARTILHADO'].update(aux_gera_dicionario_painel_trafo_aux(os_id, tag_trafo, tag_painel_destino))
            dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_origem_tensao_rebaixada(os_id, rev_lc_origem, tag_trafo, 'ALIMENTAÇÃO DE TRANSFORMADORES', maior_rev))
            dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_destino_tensao_rebaixada(os_id, tag_painel_destino))
            dict_cabecalho_resul, num_folha = aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha)
            dict_aux[tag_painel_destino].update(dict_cabecalho_resul)
            dict_aux[tag_painel_destino].update(aux_gera_dicionario_bornes(os_id, rev_lc_origem, tag_trafo))
            dict_aux[tag_painel_destino].update(aux_gera_dicionario_bornes(os_id, tag_trafo, tag_painel_destino))

            tag_do_id_trafo_aux = TbRevisaoListaCabos.objects.get(tb_rev_lc_id=id_trafo_aux).tb_rev_lc_destino
            dict_aux[tag_painel_destino].update(aux_gera_dicionario_legenda_diagrama(os_id, tag_do_id_trafo_aux, rev_lc_origem, maior_rev, dict_cabecalho))
        except:
            log_error_aux['PAINEL_AUX'].append(f'Erro ao gerar dicionário de "PAINEL TENSÃO DIFERENTE". -> {id_trafo_aux}')

    atualiza_folha_cabecalho(num_folha)
    return dict_aux

def funcao_tag_aterramento():

    pass


def tag_interligacao_equipamentos(os_id, tag_origem, tag_destino, maior_rev, tipo_destino):
    """
    """

    id_eqp_origem = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_origem, tb_eq_ele_id_os_p=os_id).pk
    id_eqp_destino = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_destino, tb_eq_ele_id_os_p=os_id).pk
    ids_ligacoes = [celula.pk for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele = id_eqp_origem, tb_lig_id_orig_eq_ele = id_eqp_destino)]
    ids_lista_cabo = [celula.pk for celula in TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=ids_ligacoes)]
    QsetInfosCabo = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=ids_lista_cabo)
    dict_formacao = {}
    for i, RegistroCabo in enumerate(QsetInfosCabo):
        tag_cabo = RegistroCabo.tb_lc_tags_tag_cabo
        formacao = RegistroCabo.tb_lc_tags_form_cabo
        secao = str(RegistroCabo.tb_lc_tags_sec_calc)



        if secao[-2:] == ',0':
            secao = secao[:-2]

        if formacao[-2:] == 'sh':
            info = f'{tag_cabo} - {formacao[:3]} ({formacao[4]} x {secao}) {formacao[-4:]} mm²'
        else:
            info = f'{tag_cabo} - {formacao[:3]} ({formacao[-1:]} x {secao}) mm²'

        dict_formacao.update({f'TAG_CABO_FORMACAO_{i + 1}': info})
    id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_destino, tb_eq_ele_id_os_p=os_id).pk
    id_tipo_funcao_cabo = TbTipoCaboFuncao.objects.get(tb_tc_f_nome=tipo_destino).pk
    ids_funcao_geral = [celula.pk for celula in TbFuncaoGeral.objects.filter(tb_fg_id_tc=id_tipo_funcao_cabo)]
    ids_funcao_os = [celula.pk for celula in
                     TbFuncaoOs.objects.filter(tb_fos_id_fg__in=ids_funcao_geral, tb_fos_id_os=os_id)]
    lista_funcao_os = [celula.tb_lig_id_fos.pk for celula in
                       TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_eqp, tb_lig_id_fos__in=ids_funcao_os)]
    lista_cabo_cor = [[celula.tb_dim_borne_cor, celula.tb_dim_borne_nome] for celula in
                      TbDiagramaInterligacaoBorne.objects.filter(tb_dim_borne_funcao__in=lista_funcao_os, tb_dim_borne_tipo='ORIGEM')]
    for i, cor_cabo in enumerate(lista_cabo_cor):
        # COR DOS CABOS:
        dict_formacao.update({f'CARGA_VEIA{i + 1}': cor_cabo[0]})
        dict_formacao.update({f'ALIM_VEIA{i + 1}': cor_cabo[0]})
        dict_formacao.update({f'FASE{i + 1}': cor_cabo[1]})
        dict_formacao.update({f'FASE{i + 1}{i + 1}': cor_cabo[1]})
    return dict_formacao

def aux_gera_dicionario_painel_origem_tensao_rebaixada(os_id, tag_ccm, tag_trafo, tipo_destino, maior_rev):
    qs_rev_lc = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_trafo,
                                                   tb_rev_lc_origem=tag_ccm,
                                                   tb_rev_lc_nome_aba=tipo_destino,
                                                   tb_rev_lc_id_os=os_id,
                                                   tb_rev_lc_rev=maior_rev
                                                   ).first()
    dict_alim = {'PAINEL_ALIMENTADOR': {'TAG_PAINEL': tag_ccm,
                                        'COL&GAV': qs_rev_lc.tb_rev_lc_cub_gav_orig}}
    return dict_alim

def aux_gera_dicionario_painel_destino_tensao_rebaixada(os_id, tag_painel_aux):

    tensao_painel_auxiliar = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id,
                                                        tb_eq_ele_tag=tag_painel_aux).tb_eq_ele_tensao
    corrente_painel_auxiliar = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id,
                                                          tb_eq_ele_tag=tag_painel_aux).tb_eq_ele_corrente
    dict_carga = {'PAINEL_CARGA_AUXILIAR': {'TAG_PAINEL_AUXILIAR': tag_painel_aux, 'TENSÃO_CARGA': tensao_painel_auxiliar, 'CORRENTE_CARGA': corrente_painel_auxiliar}}
    return dict_carga

def aux_gera_dicionario_painel_trafo_aux(os_id, tag_trafo, tag_painel_destino):

    tensao_carga = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id,
                                              tb_eq_ele_tag=tag_painel_destino).tb_eq_ele_tensao

    corrente_carga = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id,
                                                tb_eq_ele_tag=tag_trafo).tb_eq_ele_corrente

    tensao_primario = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id,
                                                tb_eq_ele_tag=tag_trafo).tb_eq_ele_tensao


    dict_trafo = {'TAG_CARGA': tag_trafo, 'POTENCIA_CARGA': tensao_primario, 'TENSAO_CARGA': tensao_carga, 'CORRENTE_CARGA': corrente_carga}
    return dict_trafo

def aux_gera_cabo_aterramento_trafo(os_id, tag_trafo, tipo_destino, maior_rev):
    qs_revisao_lista_cabos_info = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_trafo,
                                                                     tb_rev_lc_nome_aba=tipo_destino,
                                                                     tb_rev_lc_id_os=os_id,
                                                                     tb_rev_lc_rev=maior_rev
                                                                     )
    dict_formacao = {}
    lista_tag_cabo = [celula.tb_rev_lc_circuito for celula in qs_revisao_lista_cabos_info]
    for i, tag_cabo in enumerate(lista_tag_cabo):

        # FORMAÇÃO, TAG CABO E SEÇÃO:
        formacao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_motor,
                                                   tb_rev_lc_circuito=tag_cabo,
                                                   tb_rev_lc_rev=maior_rev).tb_rev_lc_formacao

        secao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_motor,
                                                tb_rev_lc_circuito=tag_cabo,
                                                tb_rev_lc_rev=maior_rev).tb_rev_lc_secao

        if secao[-2:] == ',0':
            secao = secao[:-2]

        if formacao[-2:] == 'sh':
            info = f'{tag_cabo} - {formacao[:3]} ({formacao[4]} x {secao}) {formacao[-4:]} mm²'
        else:
            info = f'{tag_cabo} - {formacao[:3]} ({formacao[-1:]} x {secao}) mm²'

        dict_formacao.update({f'TAG_CABO_FORMACAO_{i + 1}': info})

def funcao_confere_aplicacoes(os_id, area_id):
    ##### REVISAO LISTA CABOS
    maior_rev = encontra_revisao_os_lc(os_id, area_id)
    QsetRevListaCabos = TbRevisaoListaCabos.objects.filter(tb_rev_lc_rev=maior_rev, tb_rev_lc_id_os=os_id, tb_rev_lc_id_area=area_id)
    lista_rev_cabos = []
    lista_infos_detalhadas_rev = []
    for rev_cabo in QsetRevListaCabos:

        infos_cabo = (str(rev_cabo.tb_rev_lc_origem) + ' - ' +
                      str(rev_cabo.tb_rev_lc_destino) + ' - ' +
                      str(rev_cabo.tb_rev_lc_circuito) + ' - ' +
                      str(rev_cabo.tb_rev_lc_formacao) + ' - ' +
                      str(rev_cabo.tb_rev_lc_secao))
        lista_rev_cabos.append(infos_cabo)
        lista_infos_detalhadas_rev.append({'ORIGEM': str(rev_cabo.tb_rev_lc_origem), 'DESTINO': str(rev_cabo.tb_rev_lc_destino),
                                  'TAG CABO': str(rev_cabo.tb_rev_lc_circuito), 'FORMACAO': str(rev_cabo.tb_rev_lc_formacao),
                                    'SECAO': str(rev_cabo.tb_rev_lc_secao), 'BASE PROCURA': infos_cabo})
    ###### LIGAÇÃO ATUAL

    ids_funcao = [celula.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id_os=os_id)]
    ids_ligacao = [celula.pk for celula in TbLigacao.objects.filter(tb_lig_id_fos__in=ids_funcao)]
    ids_lista_cabos = [celula.pk for celula in TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=ids_ligacao)]

    QsetListaCabos = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=ids_lista_cabos)

    ligacoes_atuais = []
    lista_infos_detalhadas = []
    for cabo_atual in QsetListaCabos:
        circuito = str(cabo_atual.tb_lc_tags_tag_cabo)
        formacao = str(cabo_atual.tb_lc_tags_form_cabo)
        secao = str(cabo_atual.tb_lc_tags_sec_calc).replace('.', ',')
        id_lig = cabo_atual.tb_lc_tags_id_lc.pk
        try:
            cabo_lc = TbListaCabos.objects.filter(pk=id_lig).first().tb_lista_cabos_id_lig.pk
        except Exception as e:
            print()
        tag_origem = TbLigacao.objects.get(pk=cabo_lc).tb_lig_id_dest_eq_ele.tb_eq_ele_tag
        tag_destino = TbLigacao.objects.get(pk=cabo_lc).tb_lig_id_orig_eq_ele.tb_eq_ele_tag
        cabo_atual = tag_origem + ' - ' + tag_destino + ' - ' + circuito + ' - ' + formacao + ' - ' + secao
        ligacoes_atuais.append(cabo_atual)
        lista_infos_detalhadas.append({'ORIGEM': tag_origem,
                                      'DESTINO': tag_destino,
                                      'TAG CABO': circuito,
                                      'FORMACAO': formacao,
                                      'SECAO': secao, 'BASE PROCURA': cabo_atual})

    mesmos_elementos = set(lista_rev_cabos) == set(ligacoes_atuais)

    diferenca_b_para_a = list(set(ligacoes_atuais) - set(lista_rev_cabos))

    lista_erros = []
    try:
        for ligacoes in lista_infos_detalhadas:
            # Verificar se o valor em 'BASE PROCURA' está na lista de diferenças
            if ligacoes['BASE PROCURA'] in diferenca_b_para_a:
                circuito_atual = ligacoes['TAG CABO']
                erro = ''
                for info in lista_infos_detalhadas_rev:
                    if info['TAG CABO'] == circuito_atual:
                        if info['FORMACAO'] != ligacoes['FORMACAO']:
                            erro = 'Formação está diferente'
                        elif info['SECAO'] != ligacoes['SECAO']:
                            erro = 'Seção diferente'
                        elif info['ORIGEM'] != ligacoes['ORIGEM']:
                            erro = 'Origem diferente'
                        elif info['DESTINO'] != ligacoes['DESTINO']:
                            erro = 'Destino diferente'
                        else:
                            erro = 'Verificar Cabo'
                        break
                    else:
                        erro = 'Cabo não existe na consolidada'

                lista_erros.append(f'{circuito_atual}  -  {erro}')




    except Exception as e:
        print()
    return lista_erros

def encontra_revisao_os_lc(os_id, area_id):
    maior_rev = TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_id_area=area_id
                                                   ).order_by('-tb_rev_lc_rev').values_list('tb_rev_lc_rev', flat=True).first()
    return maior_rev

def function_take_cabecalho(ordem_servico, id_painel_origem):

    os_id = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).pk
    qs_rev_lista_cabos = TbRevisaoListaCabos.objects.get(tb_rev_lc_id=id_painel_origem).tb_rev_lc_id
    qs_cabecalho = TbCabecalhoDin.objects.get(tb_cabe_din_id_os_p=os_id, tb_cabe_din_id_eq_ele=qs_rev_lista_cabos)
    dict_cabecalho = {'NUMERO A1': qs_cabecalho.tb_cabe_din_num_a1,
                      'REVISAO A1': qs_cabecalho.tb_cabe_din_rev_a1,
                      'NUMERO CLIENTE': qs_cabecalho.tb_cabe_din_num_cliente,
                      'REVISAO CLIENTE':qs_cabecalho.tb_cabe_din_rev_cliente,
                      'DESCRICAO DOCUMENTO': qs_cabecalho.tb_cabe_din_desc_doc,
                      'TIPICO': qs_cabecalho.tb_cabe_din_desc_area,
                      'DIAGRAMA FUNCIONAL':qs_cabecalho.tb_cabe_din_diag_func}
    return dict_cabecalho

# **********************************************************************************************************************
#                                TELA DADOS DIAGRAMA DE INTERLIGAÇÃO
# **********************************************************************************************************************
def function_context_tela_inicial_din(request_render_tela_inicial):
    """
    Função que dá o contexto da renderização do caminho → /app/eletrica/a1pro/GeraDiagInter/
    Tela inicial da geração do diagrama de interligação.
    """
    ordem_servico = request_render_tela_inicial.COOKIES['OS']
    area = request_render_tela_inicial.COOKIES['Area']
    dict_tipo_origem = function_dropdown_aba_cabecalho(ordem_servico, area)

    return dict_tipo_origem

def function_context_tela_dados_din(request_render_dados):
    """
    Função que dá o contexto da renderização do caminho → /app/eletrica/a1pro/GeraDiagInter/PainelDiagInter/
    Tela de configuração para geração do diagrama de interligação.
    """
    ordem_servico = request_render_dados.COOKIES['OS']
    area = request_render_dados.COOKIES['Area']
    # ----------------------------- INICIO ABA CABEÇALHO --------------------------------------
    dict_context_painel_origem = function_dropdown_aba_cabecalho(ordem_servico, area)
    # ----------------------------- FIM ABA CABEÇALHO -----------------------------------------

    # ----------------------------- INICIO ABA ACESSÓRIO --------------------------------------
    lista_context_acess_std = function_search_name_acess_standard()
    lista_context_acess_os = function_search_name_acess_os(ordem_servico)
    lista_context_match_acess = function_check_list_acess(ordem_servico)
    # ----------------------------- FIM ABA ACESSÓRIO -----------------------------------------

    # ----------------------------- INICIO ABA SINAL ------------------------------------------
    lista_context_sinal_names = function_search_funcao_os_sinal(ordem_servico)
    lista_context_sinal = function_check_list_sinais(ordem_servico)
    # ----------------------------- FIM ABA SINAL ---------------------------------------------

    # ----------------------------- INICIO ABA EQUIPAMENTO ------------------------------------
    lista_context_nome_funcao_os = function_search_funcao_os_painel_motor(ordem_servico, area)
    lista_context_equip = function_check_list_equip(ordem_servico)
    # ----------------------------- FIM ABA EQUIPAMENTO ---------------------------------------

    # ----------------------------- INICIO ABA TEMPLATES --------------------------------------
    lista_context_templates = function_check_list_templates(ordem_servico)
    lista_context_templates_nomes = function_search_name_templates_standard()
    # ----------------------------- FIM ABA TEMPLATES -----------------------------------------

    # ----------------------------- INICIO ABA CAPA/ÍNDICE/LOGO A1/LOGO CLIENTE --------------
    lista_context_templates_geral = function_check_list_templates_geral(ordem_servico)
    # ----------------------------- FIM ABA CAPA/ÍNDICE/LOGO A1/LOGO CLIENTE -----------------

    return (lista_context_acess_std,
            lista_context_acess_os,
            lista_context_match_acess,
            lista_context_nome_funcao_os[0],
            lista_context_nome_funcao_os[1],
            lista_context_equip,
            lista_context_sinal_names,
            lista_context_sinal,
            lista_context_templates,
            lista_context_templates_nomes,
            lista_context_templates_geral,
            dict_context_painel_origem['MO PN'],
            dict_context_painel_origem['PNA'])

# ----------------------------- INICIO ABA CABEÇALHO -------------------------------------------------------------------
def function_dropdown_aba_cabecalho(ordem_servico, area):
    """
    Função que gera a lista de origens adicionados a uma ordem de serviço, filtrada por área e maior revisão.
    Carrega as opções de origens para o dropdown da aba do cabeçalho.
    """
    dict_tipo_origem = {}
    os_id = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).tb_os_p_id
    area_id = TbArea.objects.get(tb_area_nome=area, tb_area_id_os_p=os_id)
    maior_rev = TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_id_area=area_id).order_by('-tb_rev_lc_rev').values_list('tb_rev_lc_rev', flat=True).first()
    for tipo_destinos in [[type_equip_motor, type_equip_painel], [type_equip_painel_aux]]:
        lista_tag_destinos = [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo__in=tipo_destinos)]
        lista_tag_origem = [(celula.pk, celula.tb_rev_lc_origem) for celula in TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_destino__in=lista_tag_destinos, tb_rev_lc_rev=maior_rev)]
        count = 1
        for origem in lista_tag_origem:
            for prox_origem in lista_tag_origem[count:]:
                if origem[1] == prox_origem[1]:
                    lista_tag_origem.remove(prox_origem)
            count += 1
        chave_tipo_origem = ''
        for tag_tipo_destinos in tipo_destinos:
            chave_tipo_origem += f'{tag_tipo_destinos} '
        dict_tipo_origem.update({chave_tipo_origem.strip(): lista_tag_origem})
    return dict_tipo_origem


def function_update_cabecalho(request_cabecalho):
    """
    Função que salva as informações da ABA CABEÇALHO na tabela tb_cabecalho_din.
    """
    request_cabecalho_loads = json.loads(request_cabecalho.body)
    id_origem = request_cabecalho_loads['ID_EQUIP_ELETRIC']
    ordem_servico = request_cabecalho.COOKIES['OS']
    id_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    id_equip = TbEquipEletric.objects.get(tb_eq_ele_id=id_origem)

    qs_verify = TbCabecalhoDin.objects.filter(tb_cabe_din_id_os_p=id_os, tb_cabe_din_id_eq_ele=id_equip).first()

    if not qs_verify:

        TbCabecalhoDin(tb_cabe_din_id_os_p=id_os,
                       tb_cabe_din_id_eq_ele=id_equip,
                       tb_cabe_din_num_a1=request_cabecalho_loads['NUMERO A1'],
                       tb_cabe_din_rev_a1=request_cabecalho_loads['REVISAO A1'],
                       tb_cabe_din_num_cliente=request_cabecalho_loads['NUMERO CLIENTE'],
                       tb_cabe_din_rev_cliente=request_cabecalho_loads['REVISAO CLIENTE'],
                       tb_cabe_din_desc_doc=request_cabecalho_loads['DESCRICAO DO DOC'],
                       tb_cabe_din_desc_area=request_cabecalho_loads['DESCRICAO AREA'],
                       tb_cabe_din_diag_func=request_cabecalho_loads['DIAGRAMA FUNCIONAL']).save()
    else:

        qs_verify.tb_cabe_din_num_a1 = request_cabecalho_loads['NUMERO A1']
        qs_verify.tb_cabe_din_rev_a1 = request_cabecalho_loads['REVISAO A1']
        qs_verify.tb_cabe_din_num_cliente =request_cabecalho_loads['NUMERO CLIENTE']
        qs_verify.tb_cabe_din_rev_cliente = request_cabecalho_loads['REVISAO CLIENTE']
        qs_verify.tb_cabe_din_desc_doc = request_cabecalho_loads['DESCRICAO DO DOC']
        qs_verify.tb_cabe_din_desc_area = request_cabecalho_loads['DESCRICAO AREA']
        qs_verify.tb_cabe_din_diag_func = request_cabecalho_loads['DIAGRAMA FUNCIONAL']
        qs_verify.save()


def function_show_cabecalho(request_cabecalho):
    """
    Função que mostra os campos salvos ao clicar na TAG pelo dropdown.
    """
    id_origem = request_cabecalho.GET.get('ID_ORIGEM')
    ordem_servico = request_cabecalho.COOKIES['OS']
    id_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).pk
    try:
        qs_cabecalho_din = TbCabecalhoDin.objects.get(tb_cabe_din_id_os_p=id_os, tb_cabe_din_id_eq_ele=id_origem)
    except:
        qs_cabecalho_din = None

    if qs_cabecalho_din is not None:
        valores_campos = {'numero_a1': qs_cabecalho_din.tb_cabe_din_num_a1,
                          'revisao_a1': qs_cabecalho_din.tb_cabe_din_rev_a1,
                          'numero_cliente': qs_cabecalho_din.tb_cabe_din_num_cliente,
                          'revisao_cliente': qs_cabecalho_din.tb_cabe_din_rev_cliente,
                          'descricao_documento': qs_cabecalho_din.tb_cabe_din_desc_doc,
                          'descricao_area': qs_cabecalho_din.tb_cabe_din_desc_area,
                          'diagrama_funcional': qs_cabecalho_din.tb_cabe_din_diag_func}

    else:

        valores_campos = {'numero_a1': '',
                          'revisao_a1': '',
                          'numero_cliente': '',
                          'revisao_cliente': '',
                          'descricao_documento': '',
                          'descricao_area': '',
                          'diagrama_funcional': ''}

    return {id_origem: valores_campos}
# ----------------------------- FIM ABA CABEÇALHO ----------------------------------------------------------------------





# ----------------------------- INICIO ABA ACESSÓRIO -------------------------------------------------------------------
def function_search_name_acess_standard():
    """
    Função que retorna os nomes padrão para inserção de acessórios funcionar.
    Returns:
        lista_acessorio_padrao → Lista com os nomes padrão adicionados diretamente do banco de dados. (LISTA)
    """
    lista_acessorio_padrao = [(celula.pk, celula.tb_ac_name_std) for celula in TbAcessoriosNamesStandard.objects.all()]
    return lista_acessorio_padrao

def function_search_name_acess_os(ordem_servico):
    """
    Função que retorna os acessórios adicionados a uma ordem de serviço. Usado para dar contexto ao dropdown dos
    acessórios.
    Args:
        ordem_servico → String da ordem de serviço. (‘STRING’)
    Returns:
        lista_acessorios_os → Lista com os acessórios da ordem de serviço. (LISTA)
        lista_acessorios_os = [ACESSÓRIO n, ACESSÓRIO n+1, ACESSÓRIO n-ésimo]
    """
    os_id = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).tb_os_p_id
    lista_acessorio_id = [celula.tb_acess_id for celula in TbAcessorios.objects.all()]
    qs_acessorio_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=os_id, tb_acess_os_id_acess__in=lista_acessorio_id)
    lista_acessorio_id_os = [celula.tb_acess_os_id_acess.pk for celula in qs_acessorio_os]
    qs_acessorios = TbAcessorios.objects.filter(tb_acess_id__in=lista_acessorio_id_os)
    lista_acessorios_os = [(celula.pk, celula.tb_acess_nome)  for celula in qs_acessorios]
    return lista_acessorios_os

def function_check_list_acess(ordem_servico):
    """
    Função que lista a relação do nome do acessório cadastrado para ordem de serviço com o nome padrão. Relação
    fundamental para a geração do caderno.
    Args:
        ordem_servico → String com o código ordem de serviço. (String)
    Returns:
        list_check_acess → Lista com as tuplas relacionais de acessórios.
            [(pk, nome cadastrado, nome padrão), (...), ...]
    """
    obj_os = TbOsProjeto.objects.filter(tb_os_p_num=ordem_servico).first()
    qs_acess_name_os = TbAcessoriosNamesOs.objects.filter(tb_ac_name_os_id_os_p=obj_os)
    list_check_acess = [(celula.pk, celula.tb_ac_name_os_id_acess.tb_acess_id, celula.tb_ac_name_os_id_acess.tb_acess_nome, celula.tb_ac_name_os_id_ac_name.tb_ac_name_id, celula.tb_ac_name_os_id_ac_name.tb_ac_name_std) for celula in qs_acess_name_os]
    return list_check_acess

def function_update_acess_dwg(request_acessorio):
    """
    Função que cadastra o DWG.
    Args:
        request_acessorio → Request do front. Informações pertinentes:
            * Nome adicionado na os.
            * Valor da os.
            * Coordenadas para inserção.
    Returns:
        Retorno para o front mensagem apropriada.
    """
    file_dwg = upload(request_acessorio.FILES.get('FileAcessorio'))

    os = json.loads(request_acessorio.POST.get('OS'))
    obj_os = TbOsProjeto.objects.filter(tb_os_p_num=os).first()
    name_std = json.loads(request_acessorio.POST.get('acessorios_nome_padrao'))
    obj_name_std = TbAcessoriosNamesStandard.objects.filter(tb_ac_name_std=name_std).first()

    name_os = json.loads(request_acessorio.POST.get('acessorios_nome_os'))
    obj_name_os = TbAcessorios.objects.filter(tb_acess_nome=name_os).first()

    y_delta = json.loads(request_acessorio.POST.get('Y'))
    x_delta = json.loads(request_acessorio.POST.get('X'))

    list_fill_fields = function_warning_msg([file_dwg, obj_name_std, obj_name_os, y_delta, x_delta], 'acessorio')
    if len(list_fill_fields) == 0:
        try:
            qs_verify = TbAcessoriosNamesOs.objects.get(tb_ac_name_os_id_ac_name=obj_name_std.tb_ac_name_id,
                                                        tb_ac_name_os_id_os_p=obj_os.tb_os_p_id)
        except:
            qs_verify = 0

        way_block_acess = f'{way_dwg_block_acess_equip_sinal}{os}\\{name_std}'
        if qs_verify:
            qs_verify.tb_ac_name_os_id_ac_name = obj_name_std
            qs_verify.tb_ac_name_os_id_acess = obj_name_os
            qs_verify.tb_ac_name_os_id_os_p = obj_os
            qs_verify.tb_ac_name_os_altura = y_delta
            qs_verify.tb_ac_name_os_largura = x_delta
            qs_verify.tb_ac_name_os_img = way_block_acess.replace('.dwg', '.jpg')
            qs_verify.tb_ac_name_os_path = way_block_acess
            qs_verify.save()

        else:
            TbAcessoriosNamesOs(tb_ac_name_os_id_ac_name=obj_name_std,
                                tb_ac_name_os_id_acess=obj_name_os,
                                tb_ac_name_os_id_os_p=obj_os,
                                tb_ac_name_os_altura=y_delta,
                                tb_ac_name_os_largura=x_delta,
                                tb_ac_name_os_img= way_block_acess.replace('.dwg', '.jpg'),
                                tb_ac_name_os_path=way_block_acess,
                                ).save()
            qs_verify = TbAcessoriosNamesOs.objects.get(tb_ac_name_os_id_ac_name=obj_name_std.tb_ac_name_id,
                                                        tb_ac_name_os_id_os_p=obj_os.tb_os_p_id)

        function_save_dir_os_dwg(file_dwg, os, name_std)
        convert_dwg_for_img([qs_verify.tb_ac_name_os_path + '.dwg'])

    return list_fill_fields

def function_delete_acessorio_dwg(request_acessorio_os):
    """
    Função que deleta do db as informações do acessório e deleta o DWG da pasta.
    """
    qs_os_projeto = TbOsProjeto.objects.get(tb_os_p_num=request_acessorio_os.COOKIES['OS']).tb_os_p_id
    name_os = request_acessorio_os.POST.get('name_os')
    name_std = request_acessorio_os.POST.get('name_std')
    qs_acess_names_os = TbAcessoriosNamesOs.objects.get(tb_ac_name_os_id_acess=name_os,
                                                        tb_ac_name_os_id_ac_name=name_std,
                                                        tb_ac_name_os_id_os_p=qs_os_projeto)
    way_block_acess_dwg = f'{qs_acess_names_os.tb_ac_name_os_path}.dwg'
    way_block_acess_pdf = f'{qs_acess_names_os.tb_ac_name_os_path}.pdf'
    way_block_acess_jpg = f'{qs_acess_names_os.tb_ac_name_os_path}.jpg'
    if os.path.exists(way_block_acess_dwg):
        os.remove(way_block_acess_dwg)
        os.remove(way_block_acess_pdf)
        os.remove(way_block_acess_jpg)

    qs_acess_names_os.delete()
# ----------------------------- FIM ABA ACESSÓRIO ----------------------------------------------------------------------




# ----------------------------- INICIO ABA SINAL -----------------------------------------------------------------------
def function_search_funcao_os_sinal(ordem_servico):
    """
    Função que gera a lista de função carregadas no dropdown da aba sinal.
    Args:
        ordem_servico → String da ordem de serviço. (String)
    Returns:
        [lista_nomes_fos_pn_sig, lista_nomes_fos_mo_sig]
    """
    id_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).tb_os_p_id
    lista_equip_eletric_mo = [celula.tb_eq_ele_id for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO')]
    lista_equip_eletric_pn = [celula.tb_eq_ele_id for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='PN')]
    lista_ligacao_id_mo = [celula.tb_lig_id_orig_eq_ele for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_equip_eletric_mo)]
    lista_ligacao_id_pn = [celula.tb_lig_id_orig_eq_ele for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_equip_eletric_pn)]
    lista_ligacao_id_fos_mo = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_ligacao_id_mo)]
    lista_ligacao_id_fos_pn = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_ligacao_id_pn)]
    lista_fos_mo = [celula.tb_fos_id_fg.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id__in=lista_ligacao_id_fos_mo, tb_fos_id_os=id_os)]
    lista_fos_pn = [celula.tb_fos_id_fg.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id__in=lista_ligacao_id_fos_pn)]
    lista_nomes_fos_pn_sig = [(celula.tb_fg_nome, celula.tb_fg_id) for celula in TbFuncaoGeral.objects.filter(tb_fg_id__in=lista_fos_pn, tb_fg_tipo='SINAL')]
    lista_nomes_fos_mo_sig = [(celula.tb_fg_nome, celula.tb_fg_id) for celula in TbFuncaoGeral.objects.filter(tb_fg_id__in=lista_fos_mo, tb_fg_tipo='SINAL')]
    return  [lista_nomes_fos_pn_sig, lista_nomes_fos_mo_sig]

def function_check_list_sinais(ordem_servico):
    """
    Função que lista a relação do nome do ACESSÓRIO cadastrado para ordem de serviço com o nome padrão. Relação
    fundamental para a geração do caderno.
    Args:
        ordem_servico → String com o código ordem de serviço. (String)
    Returns:
        list_check_acess → Lista com as tuples relacionais de acessórios.
            [(pk, nome cadastrado, nome padrão), (...), ...]
    """
    qs_sig_name_os = TbSinaisNamesOs.objects.filter(tb_sig_name_os_id_os_p=TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).pk)
    list_nome_fos = [(celula.pk, celula.tb_sig_name_os_id_fg.tb_fg_nome, celula.tb_sig_name_os_id_fg.tb_fg_id) for celula in qs_sig_name_os]
    return list_nome_fos

def function_update_sinal_dwg(request_sinal):
    """
    Função que cadastra o DWG.
    Args:
        request_acessório → Request do front. Informações pertinentes:
            * Nome adicionado na os.
            * Valor da os.
    Returns:
        Retorno para o front mensagem apropriada.
    """
    os = json.loads(request_sinal.POST.get('OS'))
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os)
    id_name_std = json.loads(request_sinal.POST.get('sinais_nome_os_id'))
    name_std = json.loads(request_sinal.POST.get('sinais_nome_os'))
    file_dwg = upload(request_sinal.FILES.get('FileSinal'))

    obj_name_std = TbFuncaoGeral.objects.filter(tb_fg_id=id_name_std).first()

    list_fill_fields = function_warning_msg([file_dwg, obj_name_std], 'sinal')
    if len(list_fill_fields) == 0:
        try:
            qs_verify = TbSinaisNamesOs.objects.get(tb_sig_name_os_id_os_p=id_os,
                                                    tb_sig_name_os_id_fg=obj_name_std)
        except:
            qs_verify = 0

        way_block_acess = f'{way_dwg_block_acess_equip_sinal}{os}\\{name_std}'
        if qs_verify:
            qs_verify.tb_sig_name_os_id_os_p = id_os
            qs_verify.tb_sig_name_os_id_fg = obj_name_std
            qs_verify.tb_sig_name_img = way_block_acess
            qs_verify.tb_sig_name_os_path = way_block_acess
            qs_verify.save()

        else:
            TbSinaisNamesOs(tb_sig_name_os_id_os_p=id_os,
                            tb_sig_name_os_id_fg=obj_name_std,
                            tb_sig_name_img=way_block_acess,
                            tb_sig_name_os_path=way_block_acess
                            ).save()
            qs_verify = TbSinaisNamesOs.objects.get(tb_sig_name_os_id_os_p=id_os,
                                                    tb_sig_name_os_id_fg=obj_name_std)

        function_save_dir_os_dwg(file_dwg, os, name_std)
        convert_dwg_for_img([qs_verify.tb_sig_name_os_path + '.dwg'])
    return list_fill_fields

def function_delete_sig_dwg(request_equip):
    """
    Função que deleta do db as informações do SINAL e deleta o DWG da pasta.
    """
    qs_os_projeto = TbOsProjeto.objects.get(tb_os_p_num=request_equip.COOKIES['OS'])
    id_fos = request_equip.POST.get('id_fos_sig')
    qs_sinais_names_os = TbSinaisNamesOs.objects.get(tb_sig_name_os_id_os_p=qs_os_projeto,
                                                     tb_sig_name_os_id_fg=id_fos
                                                     )
    way_block_acess_dwg = f'{qs_sinais_names_os.tb_sig_name_os_path}.dwg'
    way_block_acess_pdf = f'{qs_sinais_names_os.tb_sig_name_os_path}.pdf'
    way_block_acess_jpg = f'{qs_sinais_names_os.tb_sig_name_os_path}.jpg'
    if os.path.exists(way_block_acess_dwg):
        os.remove(way_block_acess_dwg)
        os.remove(way_block_acess_pdf)
        os.remove(way_block_acess_jpg)

    qs_sinais_names_os.delete()
# ----------------------------- FIM ABA SINAL --------------------------------------------------------------------------




# ----------------------------- INICIO ABA EQUIPAMENTO -----------------------------------------------------------------
def function_search_funcao_os_painel_motor(ordem_servico, sub_area_nome):
    """
    Função que gera a lista de função carregadas no dropdown da aba equipamento.
    Args:
        ordem_servico → String da ordem de serviço. (String)
    Returns:
        [lista_nomes_fos_mo, lista_nomes_fos_pn]
    """
    id_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).tb_os_p_id
    lista_equip_eletric_mo = [celula.tb_eq_ele_id for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo='MO')]
    lista_ligacao_id_mo = [celula.tb_lig_id_orig_eq_ele for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_equip_eletric_mo)]
    lista_ligacao_id_fos_mo = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_ligacao_id_mo)]
    lista_fos_mo = [celula.tb_fos_id_fg.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id__in=lista_ligacao_id_fos_mo, tb_fos_id_os=id_os)]
    lista_nomes_fos_mo = [(celula.tb_fg_nome, celula.tb_fg_id) for celula in TbFuncaoGeral.objects.filter(tb_fg_id__in=lista_fos_mo, tb_fg_tipo='ALIMENTACAO')]

    # --------------------------- LISTA QUE NÃO LEVA EM CONTA OS TRANSFORMADORES
    lista_equip_eletric_pn = [celula.tb_eq_ele_id for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo__in=['PN', 'PNA'])]
    lista_ligacao_id_pn = [celula.tb_lig_id_orig_eq_ele for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_equip_eletric_pn)]
    lista_ligacao_id_fos_pn = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=lista_ligacao_id_pn)]
    lista_fos_pn = [celula.tb_fos_id_fg.pk for celula in TbFuncaoOs.objects.filter(tb_fos_id__in=lista_ligacao_id_fos_pn)]
    lista_nomes_fos_pn = [(celula.tb_fg_nome, celula.tb_fg_id) for celula in TbFuncaoGeral.objects.filter(tb_fg_id__in=lista_fos_pn, tb_fg_tipo='ALIMENTACAO')]
    # ---------------------------
    try:
        lista_nomes_fos_pn_tr_resul = []
        lista_nomes_fos_pn_tr = []
        # LEVANDO EM CONTA O TRAFO:
        area_id = TbArea.objects.get(tb_area_nome=sub_area_nome, tb_area_id_os_p=id_os)
        maior_rev = TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=id_os, tb_rev_lc_id_area=area_id).order_by('-tb_rev_lc_rev').values_list('tb_rev_lc_rev', flat=True).first()
        lista_equip = [(celula.pk, celula.tb_eq_ele_tag) for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo__in=['PN', 'PNA'])]
        for id_equip, tag_equip in lista_equip:
            try:
                qs_equip_eletric = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_equip, tb_eq_ele_id_os_p=id_os, tb_eq_ele_tipo__in=['PN', 'PNA']).pk
                qs_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=qs_equip_eletric)
                lista_id_fos = [celula.tb_lig_id_fos.pk for celula in qs_ligacao]
                qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id__in=lista_id_fos)
                lista_id_fg = [celula.tb_fos_id_fg.pk for celula in qs_funcao_os]
                qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_id__in=lista_id_fg, tb_fg_tipo='ALIMENTACAO')
                # POSSIVELMENTE TEM UM ERRO AQUI.
                lista_nome_fg = [(celula.tb_fg_nome, celula.tb_fg_id) for celula in qs_funcao_geral]
                for nome_fg in lista_nome_fg:
                    lista_nomes_fos_pn_tr.append(nome_fg)
                tag_origem = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_equip, tb_rev_lc_id_os=id_os, tb_rev_lc_rev=maior_rev).first().tb_rev_lc_origem
                qs_equip_eletric_tr = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_origem, tb_eq_ele_id_os_p=id_os)
            except:
                continue
            if qs_equip_eletric_tr.tb_eq_ele_tipo == 'TR':
                lista_ligacao = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=qs_equip_eletric_tr.pk)]
                qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id__in=lista_ligacao, tb_fos_id_os=id_os)
                lista_nome_fg_tr = [celula.tb_fos_id_fg.pk for celula in qs_funcao_os]
                qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_id__in=lista_nome_fg_tr, tb_fg_tipo__in=['ALIMENTACAO'])
                lista_fg = [(celula.tb_fg_nome, celula.pk) for celula in qs_funcao_geral]
                for i in range(len(lista_nome_fg)):
                    lista_nomes_fos_pn_tr_resul.append((f'{lista_nome_fg[i][0]} + {lista_fg[0][0]}', lista_fg[0][1]))

        for func_tr in lista_nomes_fos_pn_tr_resul:
            lista_nomes_fos_pn_tr.append(func_tr)

        lista_nomes_fos_pn_tr = set(lista_nomes_fos_pn_tr)
        return [lista_nomes_fos_mo, lista_nomes_fos_pn_tr]
    except Exception as e:
        print(e)


def function_equipamento_dia_inter(request_equipamento_os):
    """
    Função que busca tipo (3F, 3F + N, ...) relacionado a função.
    Args:
        request_equipamento_os → Request do front. (ID_FUNCAO_GERAL)
    """
    qs_os_projeto = TbOsProjeto.objects.get(tb_os_p_num=request_equipamento_os.COOKIES['OS']).tb_os_p_id
    id_funcao_geral = request_equipamento_os.GET.get('ID_FUNCAO_GERAL')
    qs_funcao_os = TbFuncaoOs.objects.get(tb_fos_id_fg=id_funcao_geral, tb_fos_id_os=qs_os_projeto).pk
    try:
        qs_config_calc_cabos_bt = TbConfigCalcCabosBt.objects.get(tb_c_cc_bt_id_func_os=qs_funcao_os).tb_c_cc_bt_id_sistema
        sistema_tipo = TbSistemaLigacao.objects.get(tb_sis_lig_id=qs_config_calc_cabos_bt).tb_sis_lig_tipo
    except:
        sistema_tipo = '3F'
    return sistema_tipo

def function_check_list_equip(ordem_servico):
    """
    Função que lista a relação do nome do EQUIPAMENTO cadastrado para ordem de serviço com o nome padrão. Relação
    fundamental para a geração do caderno.
    Args:
        ordem_servico → String com o código ordem de serviço. (String)
    Returns:
        list_check_acess → Lista com as tuples relacionais de acessórios.
            [(pk, nome cadastrado, nome padrão), (...), ...]
    """
    qs_equip_name_os = TbEquipamentosNamesOs.objects.filter(tb_equip_name_os_id_os_p=TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).pk)
    list_nome_fos = [(celula.pk, celula.tb_equip_name_fg_name_resul, celula.tb_equip_name_os_id_fg.tb_fg_id) for celula in qs_equip_name_os]
    return list_nome_fos

def function_update_equip_dwg(request_equip):
    """
    Função que cadastra o DWG.
    Args:
        request_acessório → Request do front. Informações pertinentes:
            * Nome adicionado na os.
            * Valor da os.
    Returns:
        Retorno para o front mensagem apropriada.
    """
    os = json.loads(request_equip.POST.get('OS'))
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os)
    name_std = json.loads(request_equip.POST.get('funcao_nome_os')).strip()
    id_name_std = json.loads(request_equip.POST.get('funcao_nome_os_id'))
    obj_name_std = TbFuncaoGeral.objects.filter(tb_fg_id=id_name_std).first()
    file_dwg = upload(request_equip.FILES.get('FileEquip'))

    list_fill_fields = function_warning_msg([file_dwg, obj_name_std], 'equipamento')
    if len(list_fill_fields) == 0:
        try:
            qs_verify = TbEquipamentosNamesOs.objects.get(tb_equip_name_os_id_os_p=id_os,
                                                          tb_equip_name_os_id_fg=obj_name_std,
                                                          tb_equip_name_fg_name_resul=name_std,
                                                          )
        except:
            qs_verify = 0

        way_block_acess = f'{way_dwg_block_acess_equip_sinal}{os}\\{name_std}'
        if qs_verify:
            qs_verify.tb_equip_name_os_id_os_p = id_os
            qs_verify.tb_equip_name_os_id_fg = obj_name_std
            qs_verify.tb_equip_name_fg_name_resul = name_std
            qs_verify.tb_equip_name_img = way_block_acess.replace('.dwg', '.jpg')
            qs_verify.tb_equip_name_os_path = way_block_acess
            qs_verify.save()

        else:
            TbEquipamentosNamesOs(tb_equip_name_os_id_os_p=id_os,
                                  tb_equip_name_os_id_fg=obj_name_std,
                                  tb_equip_name_fg_name_resul=name_std,
                                  tb_equip_name_img=way_block_acess.replace('.dwg', '.jpg'),
                                  tb_equip_name_os_path=way_block_acess
                                  ).save()

            qs_verify = TbEquipamentosNamesOs.objects.get(tb_equip_name_os_id_os_p=id_os,
                                                          tb_equip_name_os_id_fg=obj_name_std,
                                                          tb_equip_name_fg_name_resul=name_std)

        # name_tipo_partida = function_find_tip_partida_nome(name_std, os)
        function_save_dir_os_dwg(file_dwg, os, name_std)
        convert_dwg_for_img([qs_verify.tb_equip_name_os_path + '.dwg'])
    return list_fill_fields

def function_delete_equip_dwg(request_equip):
    """
    Função que deleta do db as informações do EQUIPAMENTO e deleta o DWG da pasta.
    """
    try:
        qs_os_projeto = TbOsProjeto.objects.get(tb_os_p_num=request_equip.COOKIES['OS'])
        id_fos = request_equip.POST.get('id_fos')
        name_std = request_equip.POST.get('nome_fg')
        qs_equip_names_os = TbEquipamentosNamesOs.objects.get(tb_equip_name_os_id_os_p=qs_os_projeto,
                                                              tb_equip_name_os_id_fg=id_fos,
                                                              tb_equip_name_fg_name_resul=name_std,
                                                              )
        way_block_acess_dwg = f'{qs_equip_names_os.tb_equip_name_os_path}.dwg'
        way_block_acess_pdf = f'{qs_equip_names_os.tb_equip_name_os_path}.pdf'
        way_block_acess_jpg = f'{qs_equip_names_os.tb_equip_name_os_path}.jpg'
        if os.path.exists(way_block_acess_dwg):
            os.remove(way_block_acess_dwg)
            os.remove(way_block_acess_pdf)
            os.remove(way_block_acess_jpg)

        qs_equip_names_os.delete()
    except Exception as e:
        print(e)
# ----------------------------- FIM ABA EQUIPAMENTO --------------------------------------------------------------------





# ----------------------------- INICIO ABA TEMPLATES -------------------------------------------------------------------
def function_check_list_templates(ordem_servico):
    """
    Função que lista os equipamentos importados para ser usado na geração.

    """
    obj_id_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    qs_templetes_names_os = TbTempletesDiNamesOs.objects.filter(tb_templete_name_id_os_p=obj_id_os)
    lista_nomes_templetes_os = [(celula.pk, celula.tb_template_name_id_templates_di_names_os.tb_template_name_std) for celula in qs_templetes_names_os]
    return lista_nomes_templetes_os


def function_search_name_templates_standard():
    """
    Função que retorna os nomes padrão para os temapletes serem selecionados corretamente.
    Returns:
        lista_template_padrao → Lista com os nomes padrão adicionados diretamente do banco de dados. (LISTA)
    """
    lista_template_padrao = [(celula.pk, celula.tb_template_name_std) for celula in TbTemplatesNamesDiStandard.objects.all()]
    return lista_template_padrao

def function_update_template_dwg(request_template):
    """
   Função que cadastra o DWG.
   Args:
       request_template → Request do front. Informações pertinentes:
           * Nome adicionado na os.
           * Valor da os.
   Returns:
       Retorno para o front mensagem apropriada.
   """
    os = json.loads(request_template.POST.get('OS'))
    obj_id_os = TbOsProjeto.objects.get(tb_os_p_num=os)
    id_name_std = json.loads(request_template.POST.get('template_nome_os_id'))
    name_std = json.loads(request_template.POST.get('template_nome_os'))
    file_dwg = upload(request_template.FILES.get('FileTemplate'))

    obj_name_std = TbTemplatesNamesDiStandard.objects.filter(tb_template_name_id=id_name_std).first()

    list_fill_fields = function_warning_msg([file_dwg, obj_name_std], 'template')
    if not len(list_fill_fields):
        try:
            qs_verify = TbTempletesDiNamesOs.objects.get(tb_templete_name_id_os_p=obj_id_os,
                                                         tb_template_name_id_templates_di_names_os=obj_name_std)
        except:
            qs_verify = 0

        way_block_template = f'{way_dwg_template}{os}\\{name_std}'
        if qs_verify:
            qs_verify.tb_templete_name_id_os_p = obj_id_os
            qs_verify.tb_template_name_id_templates_di_names_os = obj_name_std
            qs_verify.tb_templete_name_os_path = way_block_template
            qs_verify.save()

        else:
            TbTempletesDiNamesOs(tb_templete_name_id_os_p=obj_id_os,
                                 tb_template_name_id_templates_di_names_os=obj_name_std,
                                 tb_templete_name_os_path=way_block_template,
                                 ).save()

            qs_verify = TbTempletesDiNamesOs.objects.get(tb_templete_name_id_os_p=obj_id_os,
                                                         tb_template_name_id_templates_di_names_os=obj_name_std)
        way_dwg = way_dwg_template + os
        function_save_dir_os_dwg(file_dwg, os, name_std, way_dwg)
        convert_dwg_for_img([qs_verify.tb_templete_name_os_path + '.dwg'])
    return list_fill_fields

def function_delete_template_dwg(request_template):
    """
    Função que deleta do db as informações do TEMPLATE e deleta o DWG da pasta.
    """
    qs_template = TbTempletesDiNamesOs.objects.get(tb_templete_name_os_id=request_template.POST.get('id_template'))

    way_template_dwg = f'{qs_template.tb_templete_name_os_path}.dwg'
    way_template_pdf = f'{qs_template.tb_templete_name_os_path}.pdf'
    way_template_jpg = f'{qs_template.tb_templete_name_os_path}.jpg'
    if os.path.exists(way_template_dwg):
        os.remove(way_template_dwg)
        os.remove(way_template_pdf)
        os.remove(way_template_jpg)

    qs_template.delete()
# ----------------------------- FIM ABA TEMPLATES ----------------------------------------------------------------------





 # ----------------------------- INICIO ABA CAPA/ÍNDICE/LOGO A1/LOGO CLIENTE -------------------------------------------
def function_check_list_templates_geral(ordem_servico):
    id_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).tb_os_p_id
    qs_temp_geral = TbTempletesGeralDiOs.objects.filter(tb_temp_geral_di_os_id_os_p=id_os)
    lista_nomes_templetes_geral_os = [(celula.pk, celula.tb_temp_geral_di_tipo) for celula in qs_temp_geral]
    return lista_nomes_templetes_geral_os

def function_update_template_geral_dwg(request_temp_geral):
    """
    Função que cadastra o DWG.
    Args:
       request_template → Request do front. Informações pertinentes:
           * Nome adicionado na os.
           * Valor da os.
    Returns:
       Retorno para o front mensagem apropriada.
    """

    os = json.loads(request_temp_geral.POST.get('OS'))
    tipo_temp = json.loads(request_temp_geral.POST.get('TIPO_CAPA'))
    tipo_file_geral = function_tipo_file_geral(tipo_temp)
    obj_id_os = TbOsProjeto.objects.get(tb_os_p_num=os)
    file_dwg = upload(request_temp_geral.FILES.get(tipo_file_geral))
    x_capa = request_temp_geral.POST.get('X')
    y_capa = request_temp_geral.POST.get('Y')
    list_fill_fields = function_warning_msg([file_dwg, x_capa, y_capa], 'capa_geral')
    if not len(list_fill_fields):
        try:
            qs_verify = TbTempletesGeralDiOs.objects.get(tb_temp_geral_di_os_id_os_p=obj_id_os,
                                                         tb_temp_geral_di_tipo=tipo_temp)
        except:
            qs_verify = 0

        way_block_template = f'{way_dwg_block_acess_equip_sinal}{os}\\{tipo_temp}'

        if qs_verify:
            qs_verify.tb_temp_geral_di_os_id_os_p = obj_id_os
            qs_verify.tb_temp_geral_di_tipo = tipo_temp
            qs_verify.tb_temp_geral_di_os_path = way_block_template
            qs_verify.save()

        else:
            TbTempletesGeralDiOs(tb_temp_geral_di_os_id_os_p=obj_id_os,
                                 tb_temp_geral_di_tipo=tipo_temp,
                                 tb_temp_geral_di_os_path=way_block_template,
                                 ).save()

            qs_verify = TbTempletesGeralDiOs.objects.get(tb_temp_geral_di_os_id_os_p=obj_id_os,
                                                         tb_temp_geral_di_tipo=tipo_temp)


        function_save_coord_din_geral(qs_verify, x_capa, y_capa)
        way_dwg = way_dwg_block_acess_equip_sinal + os
        function_save_dir_os_dwg(file_dwg, os, tipo_temp, way_dwg)
        convert_dwg_for_img([qs_verify.tb_temp_geral_di_os_path + '.dwg'])
    return list_fill_fields

def function_tipo_file_geral(tipo_file_geral):

    if tipo_file_geral == 'CAPA':
        nome_file = 'FileCapa'
    elif tipo_file_geral == 'INDICE':
        nome_file = 'FileIndice'
    elif tipo_file_geral == 'LOGO A1':
        nome_file = 'FileLogoa1'
    elif tipo_file_geral == 'LOGO CLIENTE':
        nome_file = 'FileCliente'
    return nome_file

def function_delete_template_geral_dwg(request_delete_geral):
    qs_templates_geral = TbTempletesGeralDiOs.objects.get(tb_temp_geral_di_os_id=request_delete_geral.POST.get('id_template'))
    way_template_dwg = f'{qs_templates_geral.tb_temp_geral_di_os_path}.dwg'
    way_template_pdf = f'{qs_templates_geral.tb_temp_geral_di_os_path}.pdf'
    way_template_jpg = f'{qs_templates_geral.tb_temp_geral_di_os_path}.jpg'
    if os.path.exists(way_template_dwg):
        os.remove(way_template_dwg)
        os.remove(way_template_pdf)
        os.remove(way_template_jpg)
    qs_templates_geral.delete()
# ----------------------------- FIM ABA CAPA/ÍNDICE/LOGO A1/LOGO CLIENTE -----------------------------------------------

def function_warning_msg(list_info_fields, tipo):
    """
    Função que retorna uma lista com as strings de quais campos faltou preencher.
    Args:
         list_info_fields → Lista com os dados dos campos recebidos do front.
            [file_dwg, obj_name_std, obj_name_os, y_delta, x_delta]
    Returns:
        list_warnings → Mensagens de erro ou de sucesso.
    """
    list_warnings = []
    if tipo in ['acessorio']:
        list_warnings_std_acess = ['Faltou inserir o arquivo do acessório;\n',
                                   'Faltou preencher o campo "Nome padrão";\n',
                                   'Faltou preencher o campo "Nome cadastrado";\n',
                                   'Faltou preencher o campo "Largura Y";\n',
                                   'Faltou preencher o campo "Largura X";\n']
        for i, obj in enumerate(list_info_fields):
            if not obj:
                list_warnings.append(list_warnings_std_acess[i])

    elif tipo in ['equipamento']:
        list_warnings_std_equip = ['Faltou inserir o arquivo da ligação;\n',
                                   'Faltou escolher a função;\n']
        for i, obj in enumerate(list_info_fields):
            if not obj:
                list_warnings.append(list_warnings_std_equip[i])

    elif tipo in ['sinal']:
        list_warnings_std_sinal = ['Faltou inserir o arquivo do sinal;\n',
                                   'Faltou escolher a função";\n']
        for i, obj in enumerate(list_info_fields):
            if not obj:
                list_warnings.append(list_warnings_std_sinal[i])

    elif tipo in ['template']:
        list_warnings_std_template = ['Faltou inserir o arquivo do template;\n',
                                      'Faltou escolher o nome do template;\n']
        for i, obj in enumerate(list_info_fields):
            if not obj:
                list_warnings.append(list_warnings_std_template[i])

    elif tipo in ['capa_geral']:
        list_warnings_std_template = ['Faltou inserir o arquivo capa;\n',
                                      'Faltou preencher o campo "Largura X";\n',
                                      'Faltou preencher o campo "Largura Y";\n']

        for i, obj in enumerate(list_info_fields):
            if not obj:
                list_warnings.append(list_warnings_std_template[i])

    return list_warnings

def function_save_dir_os_dwg(file_dwg, code_os, name_std, way_dwg=0):
    """
    Função que salva o dwg do acessório em uma pasta específica da ordem de serviço.
    Args:
        file_dwg → Arquivo do front importado.
        code_os → String da ordem de serviço. (STRING)
        name_std → Nome padrão do acessório. (STRING)
    """
    if not way_dwg:
        way_dwg = way_dwg_block_acess_equip_sinal + code_os

    if not os.path.exists(way_dwg):
        os.makedirs(way_dwg)

    copy2(file_dwg, way_dwg + f'\\{name_std.strip()}.dwg')

def function_search_funcao_dest_os(motor_tag, os, area_id=0):
    """
    Função que adiciona ao dicionário um elemento que tem numa lista as funções relacionadas a essa tag de motor ao
    dicionário que contem as informações para geração automática.
    Args:
        motor_tag → String da TAG do motor. (STRING)
        os → Inteiro que é id da ordem de serviço. (INTEIRO)
    Returns:
        lista_funcao_geral → Lista com as funções. (LISTA)
    """
    try:
        qs_equip_eletric = TbEquipEletric.objects.get(tb_eq_ele_tag=motor_tag, tb_eq_ele_id_os_p=os).pk
        qs_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=qs_equip_eletric)
        lista_ligacao = [celula.tb_lig_id_fos.pk for celula in qs_ligacao]
        qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id__in=lista_ligacao)
        lista_funcao_os = [celula.tb_fos_id_fg.pk for celula in qs_funcao_os]
        qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_id__in=lista_funcao_os)
        lista_funcao_geral = [celula.tb_fg_nome for celula in qs_funcao_geral]

        # ~~~~~~~~ Verifica se há um trafo entre origem e destino.
        rev = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=motor_tag, tb_rev_lc_id_os=os,tb_rev_lc_id_area=area_id).order_by('-tb_rev_lc_rev').values_list('tb_rev_lc_rev', flat=True).first()
        qs_rev_lista_cabos = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=motor_tag, tb_rev_lc_id_os=os)
        lista_rev_lc_origem = [celula.tb_rev_lc_origem for celula in qs_rev_lista_cabos]
        qs_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_rev_lc_origem, tb_eq_ele_id_os_p=os)
        lista_tipo = [celula.tb_eq_ele_tipo for celula in qs_equip_eletric]
        lista_tipo = list(set(lista_tipo))

        if lista_tipo[0] in ['TR']:
            lista_id_fos = [celula.tb_lig_id_fos.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__in=qs_equip_eletric)]
            lista_funcao_geral = [celula.tb_fos_id_fg.tb_fg_nome for celula in TbFuncaoOs.objects.filter(tb_fos_id__in=lista_id_fos)] + lista_funcao_geral

        return lista_funcao_geral
    except Exception as e:
        print(e)

def function_call_img_dwg(request_img):
    """
    Função que envia para o front a imagem do dwg selecionado no checklist.
    """
    pk_img = request_img.GET.get('pk')
    tipo = request_img.GET.get('tipo')

    if tipo == 'acess':
        dir_img = TbAcessoriosNamesOs.objects.get(tb_ac_name_os_id=pk_img).tb_ac_name_os_img + '.jpg'
        file = open(dir_img, 'rb')

    elif tipo == 'sinal':
        dir_img = TbSinaisNamesOs.objects.get(tb_sig_name_os_id=pk_img).tb_sig_name_img + '.jpg'
        file = open(dir_img, 'rb')
    elif tipo == 'equip':
        dir_img = TbEquipamentosNamesOs.objects.get(tb_equip_name_os_id=pk_img).tb_equip_name_img + '.jpg'
        file = open(dir_img, 'rb')

    elif tipo == 'template':
        dir_img = TbTempletesDiNamesOs.objects.get(tb_templete_name_os_id=pk_img).tb_templete_name_os_path + '.jpg'
        file = open(dir_img, 'rb')
    else:
        dir_img = TbTempletesGeralDiOs.objects.get(tb_temp_geral_di_os_id=pk_img).tb_temp_geral_di_os_path + '.jpg'
        file = open(dir_img, 'rb')

    dwg_acess_base64 = base64.b64encode(file.read()).decode()
    return  dwg_acess_base64


def function_save_coord_din_geral(qs_verify, x_capa, y_capa):

    TbTempletesGeralDiOsCoordenadas(tb_temp_geral_di_os_coord_di_temp_geral_di_os=qs_verify,
                                    tb_temp_geral_di_os_coord_id_x=x_capa,
                                    tb_temp_geral_di_os_coord_id_y=y_capa).save()





# **********************************************************************************************************************
#                                                    PROTÓTIPOS
# **********************************************************************************************************************
# Função que gera dicionário com as informações para o preenchimento DWG para MOTORES.
def funcao_gera_dicionario_motores_v2(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
    """
    Função que constroi dicionário com informações dos motores associados aos paineis CCM de maior revisão.
    Args:
        os_p_num -> Código da ordem de serviço. (Inteiro)
        sub_area_nome -> Código de qual área. (String)
        rev_lc_origem -> Tag do motor associado a um painel de alimentação. (String)
        dict_cabecalho -> Dicionário com as informações de cabeçalho. (Dicionário)
    Returns:
        ?

    Observações:
    -> tb_rev_lc_origem se trata do painel CCM que alimenta o motor. Tal motor é referenciada em tb_rev_lc_destino.
    -> A referência do que é destino e origem depende do cabo.
    """
    # **********************************************************
    # MOTORES
    # **********************************************************
    global folha_cabecalho, log_error_motores
    try:

        os_id = funcao_puxa_id_os(os_p_num)
        area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk

        num_folha = folha_cabecalho
        maior_rev = encontra_revisao(rev_lc_origem, os_id, area_id)

        lista_func = [
            lambda : aux_gera_dicionario_tipo_partida(os_id, tag_motor, maior_rev), # DICIONÁRIO TIPO PARTIDA.
            lambda : aux_gera_dicionario_acessorios(os_id, tag_motor, area_id, maior_rev), # DICIONÁRIO ACESSÓRIOS.
            lambda : aux_gera_dicionario_bornes(os_id, rev_lc_origem, tag_motor), # DICIONÁRIO BORNES.
            lambda : aux_gera_dicionario_legenda_diagrama(os_id, tag_motor, rev_lc_origem, maior_rev, dict_cabecalho), # DICIONÁRIO LEGENDA DIAGRAMA.
            lambda : aux_gera_dicionario_painel_alimentador(os_id, area_id, rev_lc_origem, tag_motor, ['ALIMENTAÇÃO MOTORES']) # DICIONÁRIO PAINEL ALIMENTADOR.
        ]

        # BUSCA INFO MOTORES E VERIFICA SE EXISTE ERRO:
        dict_info = {}
        lista_motores = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, True)
        for tag_motor in lista_motores:
            erro = False
            dict_info[tag_motor] = {}

            for func in lista_func:
                try:
                    response = func()
                    if isinstance(response, tuple):
                        # Se for a função do cabeçalho que retorna dois valores
                        dict_cabecalho_resul, num_folha = response
                        dict_info[tag_motor].update(dict_cabecalho_resul)
                    elif response:
                        dict_info[tag_motor].update(response)
                except:
                    erro = True
                    continue

            if erro:
                log_error_motores['MOTORES'].append(f'Erro no dicionário do motor {tag_motor}')

            atualiza_folha_cabecalho(num_folha)

        return dict_info

    except Exception as e:
        print(e)


# Função que atualiza a tabela tb_diagrama_interligacao_acessorios com as informações do SETUP de acessórios.
def funcao_update_info_acessorio(request_update_acessorio):
    """
    Função que atualiza a tabela tb_diagrama_interligacao_acessorios com as informações do SETUP de acessórios.
    Este SETUP de acessórios podem ser adicionados posteriormente em ordem de serviço especificas para geração
    do cardeno do diagrama de interligação.
    """
    X, Y, nome = (json.loads(request_update_acessorio.POST.get('X')),
                  json.loads(request_update_acessorio.POST.get('Y')),
                  json.loads(request_update_acessorio.POST.get('nome')))
    file = upload(request_update_acessorio.FILES.get('FileAcessorio'))
    nome = nome.replace(" ", "_")
    way_template_acessorio = way_template_setup_acessorio + f'{nome}.dwg'

    verificacao_cadastro = TbDiagramaInterligacaoAcessorio.objects.filter(tb_di_int_ac_nome=nome).first()

    if verificacao_cadastro:
        verificacao_cadastro.tb_di_int_ac_nome = nome
        verificacao_cadastro.tb_di_int_ac_altura = Y
        verificacao_cadastro.tb_di_int_ac_largura = X
        verificacao_cadastro.tb_di_int_ac_path_dwg = way_template_acessorio
        verificacao_cadastro.tb_di_int_ac_path_img = '?'
        verificacao_cadastro.save()

    else:
        TbDiagramaInterligacaoAcessorio(tb_di_int_ac_nome=nome,
                                        tb_di_int_ac_altura=Y,
                                        tb_di_int_ac_largura=X,
                                        tb_di_int_ac_path_dwg=way_template_acessorio,
                                        tb_di_int_ac_path_img='?',
                                        ).save()

    funcao_salva_dwg_acessorio(file, way_template_acessorio)



# Adiciona o acessório para uma OS em específico.
def funcao_salva_dwg_acessorio_os(request_acessorio):
    """
    Adiciona o acessório para uma OS em específico.
    Args:
        request_acessorio → Parâmetro de requisição do front que contem as informações para cadastro de acessório para
                            uma ordem de serviço em específico.
    Returns:
          Retorna os valores dos parâmetros para função swartAlert do javascript para o modal de confirmação se foi ou
          não adicionado o acessório a ordem de serviço.
    """
    id_acessorio = json.loads(request_acessorio.POST.get('acessorio'))
    id_os = json.loads(request_acessorio.POST.get('OS'))
    os_instance = TbOsProjeto.objects.get(tb_os_p_num=id_os)
    acessorio_instance = TbDiagramaInterligacaoAcessorio.objects.get(tb_di_int_ac_id=id_acessorio)
    verificacao_acessorio = TbDiagramaInterligacaoAcessorioOs.objects.filter(tb_di_int_ac_os_id_di_int_ac=id_acessorio,
                                                                             tb_di_int_ac_os_id_os_p=os_instance).first()
    if not verificacao_acessorio:
        TbDiagramaInterligacaoAcessorioOs(tb_di_int_ac_os_id_di_int_ac=acessorio_instance,
                                          tb_di_int_ac_os_id_os_p=os_instance).save()
        return 'success', 'Acessório foi adicionado com sucesso.'
    else:
        return 'error', 'Acessório já foi adicionado.'

def function_find_tip_partida_nome(name_std, os):
    """
    Função que encontra o tipo de partida associada a um código de função.
    Args:
        name_std → String dó código da função. (STRING)
        os → String do código da ordem de serviço. (STRING)
    Returns:
        tipo_partida → String que diz qual tipo de partida (DIRETA, SOFT STARTER ou INVERSOR)
    """
    try:
        os_id = TbOsProjeto.objects.get(tb_os_p_num=os)
        qs_funcao_geral = TbFuncaoGeral.objects.filter(tb_fg_nome=name_std, tb_fg_tipo='ALIMENTAÇÃO')
        lista_funcao_geral_id = [celula.tb_fg_id for celula in qs_funcao_geral]
        qs_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_fg__in=lista_funcao_geral_id, tb_fos_id_os=os_id)
        lista_funcao_os_id = [celula.tb_fos_id for celula in qs_funcao_os]
        qs_ligacao = TbLigacao.objects.filter(tb_lig_id_fos__in=lista_funcao_os_id)
        lista_ligacao_eq_ele = [celula.tb_lig_id_orig_eq_ele for celula in qs_ligacao]
        qs_info_motor = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele__in=lista_ligacao_eq_ele)
        lista_info_motor_id_tp = [celula.tb_info_motor_id_tp.pk for celula in qs_info_motor]
        qs_tipo_partida = TbTipoPartida.objects.filter(tb_tp_id__in=lista_info_motor_id_tp)
        tipo_partida = [celula.tb_tp_tipo for celula in qs_tipo_partida]

        if tipo_partida == 'INVERSOR':
            chave_partida = 'MOTOR_VFD'
        else:
            chave_partida = 'MOTOR_DOL'

        return chave_partida
    except Exception as e:
        print(e)

def funcao_salva_dwg_acessorio(dwg_acessorio, way_template_acessorio):
    """
    Salva o DWG do acessório na pasta SETUP dentro de C:\A1Fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\setup.
    Posteriormente pode ser adicionado em qualquer OS para geração do diagrama de interligação.
    """
    move(dwg_acessorio, way_template_acessorio)



