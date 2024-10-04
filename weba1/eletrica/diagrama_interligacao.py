from .models import *

# ****** IMPORTS PROCESSAMENTO DWG
from .tipicos import CadControl
import win32com.client
import pythoncom

# ****** IMPORTS GERAIS
from time import sleep
from difflib import get_close_matches
# **********************************************************************************************************************
#                                               PROCESSAMENTO DWG
# **********************************************************************************************************************
# INACABADA


folha_cabecalho = 3

def atualiza_folha_cabecalho(valor_recebido):
    global folha_cabecalho
    folha_cabecalho = valor_recebido
    pass

def funcao_aux_cad_insere_bloco(dict, cord_x, cord_y):
    """
    """
    try:
        acad_obj = CadControl().win32
        #caminho = 'C:/Afer/htdocs/testes_dwg/M_-L2S00F0050.dwg}'
        #acad_obj.Documents.Open(caminho)
        doc = acad_obj.Documents.add()

        modelspace = acad_obj.ActiveDocument.ModelSpace
        block_path = 'C:\\Afer\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\TAG_ACESSORIOS.dwg'

        x = cord_x
        y = cord_y
        delta_y = 4.5003

        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)

        print(dict)
        for attrib in block_ref.GetAttributes():
            if attrib.TagString in dict:
                valor = dict[attrib.TagString]
                attrib.TextString = valor
                sleep(0.5)

            attrib.TextString = dict
            sleep(0.5)
        y -= delta_y
    except Exception as e:
        print(e)

def funcao_verifica_tipo_partida(dict_infos, tag_motor):

    if ('MOTOR_DOL' or 'MOTOR_VFD') in dict_infos[tag_motor]:
        if dict_infos[tag_motor]['MOTOR_DOL']:
            print(dict_infos[tag_motor]['MOTOR_DOL'])
        else:
            print(dict_infos[tag_motor]['MOTOR_VFD'])

def funcao_dwg_diagram_inter(dict_diagrama):
    pass


# **********************************************************************************************************************
#                      DIAGRAMA DE INTERLIGAÇÃO (BUSCAS NO DATABASE - db_a1_pro_2) - PRINCIPAIS
# **********************************************************************************************************************
# Função que gera dicionário com as informações para o preenchimento DWG dos STAND-ALONES.
def funcao_gera_diagram_interligacao(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
    """

    Função geral com todas as informações necessárias para o preenchimento do DWG do diagrama de interligação.
    Args:
        os_p_num -> String do código da ordem de serviço. (String)
        sub_area_nome -> String do código da área. (String)
        rev_lc_origem -> String do código do painel de alimentação/origem ou CCM. (String)
        dict_cabecalho -> ?

    Returns:
        dict_diagrama -> Dicionário geral para o processamento no AUTOCAD.
        ...
    """

    atualiza_folha_cabecalho(3)
    dict_diagrama = {}


    #try:
        #FEEDER QUE ALIMENTA A ORIGEM
        #dict_diagrama.update(funcao_gera_dicionario_feeder_orig(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho))
    #except:
        ##### ADICIONAR LOG DE ERRO ###
    #    pass

    try:
        #INTERLIGAÇÕES PARA PAINEIS DE DESTINO
        atualiza_folha_cabecalho(3)
        dict_diagrama.update(funcao_gera_dicionario_paineis(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho))
    except:
        ##### ADICIONAR LOG DE ERRO ###
        pass

    try:
        #INTERLIGAÇÕES PARA MOTORES
        dict_diagrama.update(funcao_gera_dicionario_motores(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho))
    except:
        ##### ADICIONAR LOG DE ERRO ###
        pass

    try:
        dict_diagrama.update(funcao_paineis_tensao_diferente(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho))
        print()
    except:
        pass
    dict_diagrama = dict(sorted(dict_diagrama.items(), key=get_gaveta))
    dict_diagrama=renomear_folhas(dict_diagrama)
    return dict_diagrama



# **********************************************************************************************************************
#                    DIAGRAMA DE INTERLIGAÇÃO (BUSCAS NO DATABASE - db_a1_pro_2) - AUXILIARES
# **********************************************************************************************************************
# Função que gera dicionário com as informações para o preenchimento DWG para MOTORES.
def funcao_gera_dicionario_motores(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
    """
    Função que constroi dicionário com informações dos motores associados aos paineis CCM de maior revisão.
    Args:
        os_p_num -> Código da ordem de serviço. (Inteiro)
        sub_area_nome -> Código de qual área. (String)
        rev_lc_origem -> Tag do motor associado a um painel de alimentação. (String)
        dict_cabecalho -> Dicionário com as informação de cabeçalho. (Dicionário)
    Returns:
        ?

    Observações:
    -> tb_rev_lc_origem se trata do painel CCM que alimenta o motor. Tal motor é referenciada em tb_rev_lc_destino.
    -> A referência do que é destino e origem depende do cabo.
    """
    # **********************************************************
    # MOTORES
    # **********************************************************
    try:
        os_id = funcao_puxa_id_os(os_p_num)
        area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk
        ############ TERMINAR ############
        mais_um_aparametro = ''
        tipo_destino = aux_tipo_destino_verificacao(os_id, rev_lc_origem, mais_um_aparametro)
        ############ TERMINAR ############
        #maior_rev, lista_motores = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, True)
        lista_motores = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, True)
        # BUSCA INFO MOTORES:
        dict_info = {}
        global folha_cabecalho
        num_folha = folha_cabecalho
        maior_rev = encontra_revisao(rev_lc_origem, os_id, area_id)  ##revisado
        for tag_motor in lista_motores:

            dict_info[tag_motor] = {}

            # ****************************** DICIONÁRIO TIPO PARTIDA:
            resposta = aux_gera_dicionario_tipo_partida(os_id, tag_motor, maior_rev)
            if resposta is not None:
                dict_info[tag_motor].update(aux_gera_dicionario_tipo_partida(os_id, tag_motor, maior_rev))
            else:
                continue


            # ****************************** DICIONÁRIO ACESSÓRIOS:
            dict_acessorios = aux_gera_dicionario_acessorios(os_id, tag_motor, area_id, maior_rev)
            if dict_acessorios:
                dict_info[tag_motor].update(dict_acessorios)

            # ****************************** DICIONÁRIO BORNES:
            dict_info[tag_motor].update(aux_gera_dicionario_bornes(os_id, rev_lc_origem, tag_motor))

            # ****************************** DICIONÁRIO LEGENDA DIAGRAMA:
            dict_info[tag_motor].update(aux_gera_dicionario_legenda_diagrama(os_id, tag_motor, rev_lc_origem, maior_rev, dict_cabecalho))

            # ****************************** DICIONÁRIO CABEÇALHO:
            dict_cabecalho_resul, num_folha = aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha)
            dict_info[tag_motor].update(dict_cabecalho_resul)

            # ****************************** DICIONÁRIO PAINEL ALIMENTADOR:
            dict_info[tag_motor].update(aux_gera_dicionario_painel_alimentador(os_id, area_id, rev_lc_origem, tag_motor, ['ALIMENTAÇÃO MOTORES']))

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
        dict_cabecalho -> Dicionário com as informação de cabelaçho. (Dicionário)
    Returns:
        ...
    """
    # **********************************************************
    # PAINEIS STAND ALONES
    # **********************************************************
    try:
        os_id = funcao_puxa_id_os(os_p_num)
        area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk
        ############ TERMINAR ############
        mais_um_aparametro = ''
        tipo_destino = aux_tipo_destino_verificacao(os_id, rev_lc_origem, mais_um_aparametro)
        ############ TERMINAR ############
        #antigo##maior_rev, lista_paineis = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, False)
        lista_paineis = aux_gera_lista_equip_destino(os_id, area_id, rev_lc_origem, False) ##revisado
        maior_rev = encontra_revisao(rev_lc_origem, os_id, area_id) ##revisado
        dict_info = {}
        global folha_cabecalho
        num_folha = folha_cabecalho
        for tag_painel in lista_paineis:

            dict_info[tag_painel] = {}

            # ****************************** DICIONÁRIO PAINEL INVERSOR DE DESTINO COM FORMAÇÃO:
            tipo_pn = encontra_tipo_pn(tag_painel, maior_rev, os_id)
            if tipo_pn == 'stand-alone':
                ##########Trabalha com cabos da alimentação do painel#####################
                #lista_funcoes_alim_paineis=funcao_busca_funcoes_equipamento(tag_painel, 'ALIMENTACAO', maior_rev, os_id)
                lista_funcoes=funcao_busca_todas_funcoes_equipamento(rev_lc_origem, tag_painel, os_id)
                for funcao in lista_funcoes:
                    dict_info[tag_painel].update(aux_gera_dicionario_pinel_inversor(os_id, maior_rev, rev_lc_origem, tag_painel, funcao))
                ##########Trabalha com cabos de sinal do painel#####################
                #lista_funcoes_sinal_paineis = funcao_busca_funcoes_equipamento(tag_painel, 'SINAL', maior_rev, os_id)
                #try:
                #    dict_info[tag_painel].update(aux_gera_dicionario_pinel_inversor(os_id, maior_rev, rev_lc_origem, tag_painel, 'ALIMENTAÇÃO SIST. AUXILIARES'))
                #except:
                #    pass

            if tipo_pn == 'painel-padrao':
                ##########Trabalha com cabos da alimentação do painel#####################
                #lista_funcoes_alim_paineis=funcao_busca_funcoes_equipamento(tag_painel, 'ALIMENTACAO', maior_rev, os_id)
                lista_funcoes = funcao_busca_todas_funcoes_equipamento(rev_lc_origem, tag_painel, os_id)
                for funcao in lista_funcoes:
                    dict_info[tag_painel].update(aux_gera_dicionario_painel(os_id, maior_rev, rev_lc_origem, tag_painel, funcao))
                #dict_info[tag_painel].update(aux_gera_dicionario_painel(os_id, maior_rev, rev_lc_origem, tag_painel, 'ALIMENTAÇÃO DE PAINÉIS'))
                ##########Trabalha com cabos de sinal do painel#####################
                #lista_funcoes_sinal_paineis = funcao_busca_funcoes_equipamento(tag_painel, 'SINAL', maior_rev, os_id)
                #try:
                #    dict_info[tag_painel].update(aux_gera_dicionario_painel(os_id, maior_rev, rev_lc_origem, tag_painel, 'ALIMENTAÇÃO SIST. AUXILIARES'))
                #except:
                #    pass

            if tipo_pn == 'painel-aux':
                lista_funcoes = funcao_busca_todas_funcoes_equipamento(rev_lc_origem, tag_painel, os_id)
                for funcao in lista_funcoes:
                    dict_info[tag_painel].update(aux_gera_dicionario_painel_aux(os_id, maior_rev, rev_lc_origem, tag_painel, funcao))

                #lista_funcoes_alim_paineis = funcao_busca_funcoes_equipamento(tag_painel, 'ALIMENTACAO', maior_rev, os_id)
                #dict_info[tag_painel].update(aux_gera_dicionario_painel_aux(os_id, maior_rev, rev_lc_origem, tag_painel, 'ALIMENTAÇÃO DE PAINÉIS'))
                #lista_funcoes_sinal_paineis = funcao_busca_funcoes_equipamento(tag_painel, 'SINAL', maior_rev, os_id)
                #try:
                #    dict_info[tag_painel].update(aux_gera_dicionario_painel_aux(os_id, maior_rev, rev_lc_origem, tag_painel, lista_funcoes_sinal_paineis[0]))
                #except:
                #    pass

            # ****************************** DICIONÁRIO BORNES:
            try:
                bornes = aux_gera_dicionario_bornes(os_id, rev_lc_origem, tag_painel)
                dict_info[tag_painel].update(bornes)
            except Exception as e:
                print(e)

            # ****************************** DICIONÁRIO DE CORRENTE, TENSÃO E CARGA DO PAINEL DE CARGA E ALIMENTADOR:
            dict_info[tag_painel].update(aux_gera_dicionario_painel_carga_e_alimentador(os_id, maior_rev, rev_lc_origem, tag_painel, 'ALIMENTAÇÃO DE PAINÉIS'))
            """
            qs_revisao_lc_info_painel = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_painel,
                                                                           tb_rev_lc_nome_aba='ALIMENTAÇÃO DE PAINÉIS',
                                                                           tb_rev_lc_id_os=os_id,
                                                                           tb_rev_lc_rev=maior_rev
                                                                           )     
            dict_info[tag_painel]['PAINEL_CARGA'] = {}
            qs_equip_eletric_painel = TbEquipEletric.objects.filter(tb_eq_ele_tag=tag_painel).first()
            corrente_painel = qs_equip_eletric_painel.tb_eq_ele_corrente
            tensao_painel = qs_equip_eletric_painel.tb_eq_ele_tensao
            dict_info[tag_painel]['PAINEL_CARGA'].update({'CORRENTE_PAINEL_CARGA': corrente_painel,
                                                          'TENSÃO_PAINEL_CARGA': tensao_painel,
                                                          'TAG_PAINEL_CARGA': tag_painel})

            # ****************************** TAG DO PAINEL E TAG DA GAVETA (ORIGEM):
            dict_info[tag_painel]['PAINEL_ALIMENTADOR'] = {}
            gaveta_painel = qs_revisao_lc_info_painel.first().tb_rev_lc_cub_gav_orig
            dict_info[tag_painel]['PAINEL_ALIMENTADOR'].update({'TAG_PAINEL': tag_painel,
                                                                'COL&GAV': gaveta_painel})"""

            # ****************************** TÍTULO DO TÍPICO:
            dict_cabecalho_resul, num_folha = aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha)
            dict_info[tag_painel].update(dict_cabecalho_resul)
            """  dict_info[tag_painel]['Titulo_tipico'] = {}
            numdoc = dict_cabecalho['NUMERO A1']
            numero_cliente = dict_cabecalho['NUMERO CLIENTE']
            revisao_A1 = dict_cabecalho['REVISAO A1']
            revisao_cliente = dict_cabecalho['REVISAO CLIENTE']
            descricao_doc = dict_cabecalho['DESCRICAO DOCUMENTO']
            dict_info[tag_painel]['Titulo_tipico'].update({'NUMDOC': numdoc,
                                                           'NÚMERO_CLIENTE': numero_cliente,
                                                           'REVISAO': revisao_A1,
                                                           'REVISAO_CLIENTE': revisao_cliente,
                                                           'DESCRICAO': descricao_doc,
                                                           'FOLHA': num_folha})
            num_folha += 1"""
            # ****************************** LEGENDA DIAGRAMA A3:
            dict_info[tag_painel].update(aux_gera_dicionario_legenda_diagrama(os_id, tag_painel, rev_lc_origem, maior_rev, dict_cabecalho))

            """dict_info[tag_painel]['LEGENDA_DIAGRAMA_A3'] = {}
            qs_equip_eletric = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_painel,
                                                          tb_eq_ele_id_os_p=os_id).tb_eq_ele_desc_pt
            qs_revisao_lista_cabos_gav_or = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_painel
                                                                               ).first().tb_rev_lc_cub_gav_orig
            descricao_painel = f'{rev_lc_origem} - {qs_equip_eletric}'
            dict_info[tag_painel]['LEGENDA_DIAGRAMA_A3'].update({'DESCRICAO_MOTOR': tag_painel,
                                                                 'DESCRICAO_PAINEL': descricao_painel,
                                                                 'COLUNA&GAVETA': qs_revisao_lista_cabos_gav_or
                                                                 })"""
        atualiza_folha_cabecalho(num_folha)
        return dict_info
    except Exception as e:
        print(e)

# Função que gera dicionário com as informações para o preenchimento DWG para TRANSFORMADOR.
def funcao_gera_dicionario_feeder_orig(os_p_num, sub_area_nome, rev_lc_origem, dict_cabecalho):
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
        pass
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
        if motores == True:

            ##antigo####QsetFiltroCargas = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino__in=lista_motores)

            id_eqp_destino=[celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_motores, tb_eq_ele_id_os_p=os_id)] ##revisado
            QsetFiltroCargas = TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=id_origem, tb_lig_id_orig_eq_ele__in=id_eqp_destino) ##revisado
            lista_destino = [celula.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for celula in QsetFiltroCargas]  ##revisado

            ##antigo## lista_destino = [celula.tb_rev_lc_destino for celula in QsetFiltroCargas]
            #ids_motores = [celula.pk for celula in TbEquipEletric.objects.get(tb_eq_ele_tag__in=lista_motores, tb_eq_ele_id_os_p=os_id)]
            #ids_destinos = [celula.tb_lig_id_orig_eq_ele for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele__in=ids_motores)]
            #lista_destino = TbEquipEletric.objects.filter()
        else:

            id_eqp_destino = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_motores, tb_eq_ele_id_os_p=os_id)]  ##revisado
            lista_paineis = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo='PN')]  ##revisado
            QsetFiltroCargas = TbLigacao.objects.exclude(tb_lig_id_orig_eq_ele__in=id_eqp_destino)  ##revisado
            QsetFiltroCargas = QsetFiltroCargas.filter(tb_lig_id_dest_eq_ele=id_origem, tb_lig_id_orig_eq_ele__in=lista_paineis)
            lista_destino = [celula.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for celula in QsetFiltroCargas] ##revisado
            ##antigo##QsetFiltroCargas = TbRevisaoListaCabos.objects.exclude(tb_rev_lc_destino=lista_motores)
            ##antigo##lista_destino = [celula.tb_rev_lc_destino for celula in QsetFiltroCargas]
            ##antigo##lista_paineis=[celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_destino, tb_eq_ele_tipo='PN')]

            ##antigo##QsetFiltroCargas = QsetFiltroCargas.filter(tb_rev_lc_destino__in=lista_paineis)
             ##revisado
        # Filtro de quais equipamentos são alimentado pelo painel na ordem de serviço requerida em qualquer revisão:
        ##antigo##qs_revisao_lc_destino = QsetFiltroCargas.filter(tb_rev_lc_id_os=os_id,
        #                                                tb_rev_lc_id_area=area_id,
        #                                                tb_rev_lc_origem=rev_lc_origem
        #                                                )
        #lista_destino = [celula.tb_rev_lc_destino for celula in qs_revisao_lc_destino]
        #lista_destino = list(set(lista_destino))

        #antigo##maior_rev = QsetFiltroCargas.filter(tb_rev_lc_id_os=os_id,
        #                                    tb_rev_lc_id_area=area_id,
        #                                    tb_rev_lc_destino__in=lista_destino,  # !!!!
        #                                    ).order_by('-tb_rev_lc_rev').values_list('tb_rev_lc_rev', flat=True).first()

        # Filtro de quais equipamentos tem o painel na ordem de serviço requerida na revisão de MAIOR valor:
        ##antigo##qs_revisao_lista_cabos_motor = QsetFiltroCargas.filter(tb_rev_lc_id_os=os_id,
        #                                                        tb_rev_lc_id_area=area_id,
        #                                                        tb_rev_lc_origem=rev_lc_origem,
        #                                                        tb_rev_lc_rev=maior_rev
        #                                                        )
        ##antigo##lista_destino = [celula.tb_rev_lc_destino for celula in qs_revisao_lista_cabos_motor]
        lista_destino = list(set(lista_destino))

        ##antigo##return maior_rev, lista_destino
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
    try:
        lista_info_acessorios_db = aux_acessorios_verificacao(tag_motor, os_id)
        # TALVEZ ALGUMA IMPLEMENTAÇÃO ADICIONAL NESSA LINHA SEJA NECESSÁRIA PARA QUE A QUERY SEJA EFETIVA CASO EM
        # TbRevisaoListaCabos NÃO TENHA SIDO FEITO O CADASTRO CORRETO.
        #antigo##qs_revisao_lc_acessorios = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
        #                                                              tb_rev_lc_id_os=os_id,
        #                                                              tb_rev_lc_id_area=area_id,
        #                                                              tb_rev_lc_rev=maior_rev,
        #                                                              tb_rev_lc_nome_aba__in=lista_info_acessorios_db)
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
                #antigo##qs_acessorio = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
                #                                                  tb_rev_lc_id_os=os_id,
                #                                                  tb_rev_lc_id_area=area_id,
                #                                                  tb_rev_lc_nome_aba=acessorios
                #                                                  )

                dict_acessorios[f'ACESSORIO_{dict_info_acessorios[acessorios]}'] = {}
                #lista_cabo_cor = [celula.tb_rev_lc_veia for celula in qs_acessorio]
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


                #lista_formacao = [celula.tb_rev_lc_formacao for celula in qs_acessorio]
                #for i, formacao in enumerate(lista_formacao):
                #    dict_acessorios[f'ACESSORIO_{dict_info_acessorios[acessorios]}'].update(
                #        {f'TAG_CABO_FORMACAO_{i + 1}': formacao})

            return dict_acessorios
        else:
            return None
    except Exception as e:
        return None

def aux_gera_dicionario_bornes(os_id, tag_origem, tag_destino):

    try:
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
        #for tipo_cabo in list(set(fos_id)):
            #id_eqp_origem = id_equip_eletric_origem.pk ##revisado
            #id_ligacao = [celula.pk for celula in TbLigacao.objects.filter(tb_lig_id_fos=tipo_cabo, tb_lig_id_dest_eq_ele=id_eqp_origem, tb_lig_id_orig_eq_ele__in=ele_id)]
            #id_lista_cabos = [celula.pk for celula in TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=id_ligacao)]
            #circuito = [celula.tb_lc_tags_tag_cabo for celula in TbListaCabosTags.objects.filter(pk__in=id_lista_cabos)]
            #formacao = [celula.tb_lc_tags_form_cabo for celula in TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=id_lista_cabos)]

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
    except Exception as e:
        print(e)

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
    try:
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
    except Exception as e:
        print(e)

def aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha):
    """
    """
    try:
        dict_cabecalho_resul = {'Titulo_tipico': {'NUMDOC': dict_cabecalho['NUMERO A1'],
                                                  'NÚMERO_CLIENTE': dict_cabecalho['NUMERO CLIENTE'],
                                                  'REVISAO':  dict_cabecalho['REVISAO A1'],
                                                  'REVISAO_CLIENTE': dict_cabecalho['REVISAO CLIENTE'],
                                                  'DESCRICAO': dict_cabecalho['DESCRICAO DOCUMENTO'],
                                                  'TIPICO': dict_cabecalho['DESCRICAO DOCUMENTO'],
                                                  'FOLHA': num_folha}}

        return dict_cabecalho_resul, num_folha + 1
    except Exception as e:
        print(e)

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

    try:
        #id_origem=TbEquipEletric.objects.get(tb_eq_ele_tag=)
        qs_rev_lc = TbRevisaoListaCabos.objects.filter(tb_rev_lc_nome_aba__in=tipo_destino,
                                                       tb_rev_lc_origem=rev_lc_origem,
                                                       tb_rev_lc_destino=tag_destino,
                                                       tb_rev_lc_id_os=os_id,
                                                       tb_rev_lc_id_area=area_id).first()
        dict_painel_alimentador = {'PAINEL_ALIMENTADOR': {'TAG_PAINEL': rev_lc_origem,
                                                          'COL&GAV': qs_rev_lc.tb_rev_lc_cub_gav_orig}}
        return dict_painel_alimentador
    except Exception as e:
        print(e)

def aux_gera_dicionario_pinel_inversor(os_id, maior_rev, tag_painel_origem, tag_painel, tipo_destino):
    """
    QUESTÃO EM ABERTO!!!!!!!!!!!!!!!!!!
    Como as fases vão ficar guardadas?
    """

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
    """
    """
    qs_revisao_lista_cabos_info = TbRevisaoListaCabos.objects.filter(tb_rev_lc_destino=tag_motor,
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

    lista_cor_cabo = [celula.tb_rev_lc_veia for celula in qs_revisao_lista_cabos_info]
    id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag_motor, tb_eq_ele_id_os_p=os_id).pk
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
            formacao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_motor,
                                                       tb_rev_lc_circuito=tag_cabo).tb_rev_lc_formacao

            secao = TbRevisaoListaCabos.objects.get(tb_rev_lc_destino=tag_motor,
                                                    tb_rev_lc_circuito=tag_cabo).tb_rev_lc_secao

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
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    area_id = TbArea.objects.get(tb_area_id_os_p=os_id, tb_area_nome=sub_area_nome).pk
    eqp_origem_id = TbEquipEletric.objects.get(tb_eq_ele_tag=rev_lc_origem, tb_eq_ele_id_os_p=os_id)
    ids_destino = [celula.tb_lig_id_orig_eq_ele.pk for celula in TbLigacao.objects.filter(tb_lig_id_dest_eq_ele=eqp_origem_id)]
    trafos_aux = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tipo='TR', pk__in=ids_destino)]
    maior_rev = encontra_revisao(rev_lc_origem, os_id, area_id)
    dict_aux = {}
    global folha_cabecalho
    num_folha = folha_cabecalho
    for id_trafo_aux in trafos_aux:
        ids_ligacoes_painel_trafo = [celula.pk for celula in TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=id_trafo_aux, tb_lig_id_dest_eq_ele=eqp_origem_id)]
        ids_lista_cabos = [celula.pk for celula in TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=ids_ligacoes_painel_trafo)]
        tag_cabo = [celula.tb_lc_tags_tag_cabo for celula in TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=ids_lista_cabos)]
        tag_trafo = TbEquipEletric.objects.get(pk=id_trafo_aux).tb_eq_ele_tag
        tag_painel_destino = TbLigacao.objects.get(tb_lig_id_dest_eq_ele=id_trafo_aux).tb_lig_id_orig_eq_ele.tb_eq_ele_tag
        dict_aux[tag_painel_destino] = {}
        dict_aux[tag_painel_destino]['PAINEL_TRAFO_COMPARTILHADO'] = {}
        dict_aux[tag_painel_destino]['TRAFO_PAINEL'] = {}
        dict_aux[tag_painel_destino]['TRAFO_PAINEL'].update(aux_formacao_motor(os_id, tag_painel_destino, maior_rev, 'ALIMENTAÇÃO DE PAINÉIS'))
        dict_aux[tag_painel_destino]['PAINEL_TRAFO_COMPARTILHADO'].update(aux_formacao_motor(os_id, tag_trafo, maior_rev, 'ALIMENTAÇÃO DE TRANSFORMADORES'))

        #dict_tipo_partida[equip_partida].update(aux_formacao_motor(os_id, tag_motor, maior_rev, 'ALIMENTAÇÃO MOTORES'))

        #dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_carga_e_alimentador(os_id, maior_rev, rev_lc_origem, tag_painel_destino,'ALIMENTAÇÃO DE PAINÉIS'))
        #dict_aux[tag_painel_destino].update(aux_gera_dicionario_legenda_diagrama(os_id, tag_painel_destino, rev_lc_origem, maior_rev, dict_cabecalho))
        #dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_alimentador(os_id, area_id, rev_lc_origem, tag_motor, ['ALIMENTAÇÃO MOTORES']))
        dict_aux[tag_painel_destino]['TRAFO_PAINEL'].update(aux_formacao_motor(os_id, tag_painel_destino, maior_rev, 'ATERRAMENTO'))
        dict_aux[tag_painel_destino]['PAINEL_TRAFO_COMPARTILHADO'].update(aux_gera_dicionario_painel_trafo_aux(os_id, tag_trafo))
        dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_origem_tensao_rebaixada(os_id, rev_lc_origem, tag_trafo, 'ALIMENTAÇÃO DE TRANSFORMADORES', maior_rev))
        dict_aux[tag_painel_destino].update(aux_gera_dicionario_painel_destino_tensao_rebaixada(os_id, tag_painel_destino))
        dict_cabecalho_resul, num_folha = aux_gera_dicionario_cabecalho(dict_cabecalho, num_folha)
        dict_aux[tag_painel_destino].update(dict_cabecalho_resul)
        dict_aux[tag_painel_destino].update(aux_gera_dicionario_bornes(os_id, rev_lc_origem, tag_trafo))
        dict_aux[tag_painel_destino].update(aux_gera_dicionario_bornes(os_id, tag_trafo, tag_painel_destino))
    atualiza_folha_cabecalho(num_folha)
    return dict_aux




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
def aux_gera_dicionario_painel_trafo_aux(os_id, tag_trafo):
    tensao_carga = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id,
                                                        tb_eq_ele_tag=tag_trafo).tb_eq_ele_tensao
    corrente_carga = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id,
                                                          tb_eq_ele_tag=tag_trafo).tb_eq_ele_corrente
    potencia_trafo = TbEquipEletric.objects.get(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag=tag_trafo).tb_eq_ele_potencia_kw
    dict_trafo = {'TAG_CARGA': tag_trafo, 'POTENCIA_CARGA': potencia_trafo, 'TENSAO_CARGA': tensao_carga, 'CORRENTE_CARGA': corrente_carga}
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

