from ezdxf.addons.iterdxf import modelspace

from .models import *

# ****** IMPORTS PROCESSAMENTO DWG
from .tipicos import CadControl
import win32com.client
import pythoncom

# ****** DEFINES
from .defines_tipicos import *
from .defines_di import *

# ****** IMPORTS GERAIS
from time import sleep
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from difflib import get_close_matches
from eletrica.utils import create_path
from a1hub.utils import zip_path
from .tipicos import copy_block
from .add_a1_pro2 import funcao_aux_deletar_arquivos_bak
import os


# **********************************************************************************************************************
#                                   PROCESSAMENTO DWG DIAGRAMA INTERLIGAÇÃO
# **********************************************************************************************************************
@shared_task(bind=True, name='eletrica.funcao_dwg_diagram_inter')
def funcao_dwg_diagram_inter(self, os_str, dict_diagrama, path_to_save, file_capa, file_indice, file_logo_a1, file_logo_cliente, debug=True):
    """
    Função que gera o caderno do diagrama de interligação dado uma origem.
    Args:
        os_str →
        dict_diagrama → Dicionário com dados das origens. (Dicionário)
        path_to_save → Caminho qual é salvo os DWGs do caderno para uma origem. (String)
        log_error_dict → ...
        file_capa → ...
        file_indice → ...
        file_logo_a1 → ...
        file_logo_cliente → ...
    Obs:
        → A geração ocorre a partir de todos os destinos dos QDF, ou seja:
        Concessionária ⇨ TRAFO ⇨ QDF ⇨ CCMS (A PARTIR DAQUI) ⇨ ...
    """

    quantidade_paginas = len(dict_diagrama) + numero_paginas_inciais_diag_interligacao

    if not debug:
        progress = ProgressRecorder(funcao_dwg_diagram_inter)
        progress.set_progress(1, 3, 'Iniciando geração')

    pagina_atual = 2
    sleep(1)
    # ***** ABERTURA DO CAD
    acad_obj = CadControl().win32
    sleep(3)

    erros_dwg = {}
    for destino in dict_diagrama:
        for _ in range(3):
            try:
                erros_dwg.update({destino: []})
                pagina_atual = pagina_atual + 1
                sleep(1)
                if not debug:
                    progress.set_progress(pagina_atual, quantidade_paginas, f'Gerando folha {pagina_atual} de {quantidade_paginas}')

                destino = '4011-0-30-0009-VVF'
                for info_dict_dest in dict_diagrama[destino]:
                    template_nome = function_adjustment_name_template(info_dict_dest, destino, os_str)
                    try:
                        if info_dict_dest:
                            way_template_dwg = way_template_diagrama_interligacao + os_str + '\\' + template_nome
                            acad_obj.Documents.Open(way_template_dwg)
                            sleep(2)
                            tipo = info_dict_dest
                            break
                    except:
                        continue

                modelspace = acad_obj.ActiveDocument.ModelSpace
                # ***** INSERIR DADOS DO CAD


                # ---------------
                try:
                    function_insert_block_ligacao(acad_obj, dict_diagrama[destino][tipo]['LIGACAO_OS'], os_str, tipo)
                except Exception as e:
                    print(e)
                # ---------------

                try:
                    funcao_aux_inserir_dados_autocad(modelspace, dict_diagrama[destino])
                except:
                    erros_dwg[destino].append('Erro ao inserir dados no templete.')
                    pass
                try:
                    aux_cad_insere_blocos_acessorios_motores(os_str, modelspace, dict_diagrama[destino])
                except:
                    erros_dwg[destino].append('Erro ao inserir dados nos blocos acessórios de motores.')
                    pass
                try:
                    aux_cad_verifica_bornes(modelspace, dict_diagrama[destino], tipo)
                except:
                    erros_dwg[destino].append('Erro ao inserir dados nos blocos bornes.')
                    pass

                sleep(0.5)
                nome_final = dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE']
                num_folha = dict_diagrama[destino]['Titulo_tipico']['FOLHA']
                if num_folha < 10:
                    caminho_final = fr'{path_to_save}\{nome_final}_F00{num_folha}'
                if num_folha >= 10:
                    caminho_final = fr'{path_to_save}\{nome_final}_F0{num_folha}'
                if num_folha >= 100:
                    caminho_final = fr'{path_to_save}\{nome_final}_F{num_folha}'
                # ***** INSERIR LOGO A1
                try:
                    aux_cad_insere_bloco_logo(-184.9999, 10.0000, file_logo_a1, modelspace, 'A1')
                except:
                    erros_dwg[destino].append('Erro ao inserir logo A1.')
                    pass
                # ***** INSERIR LOGO CLIENTE
                try:
                    aux_cad_insere_bloco_logo(-162.7500, 10.0000, file_logo_cliente, modelspace, 'CLIENTE')
                except:
                    erros_dwg[destino].append('Erro ao inserir logo CLIENTE.')
                    pass
                # ***** SALVAR ARQUIVO
                acad_obj.ActiveDocument.SaveAs(caminho_final)
                sleep(2)

                # ***** FECHAR ARQUIVO
                acad_obj.ActiveDocument.Close()
                sleep(2)
                break
            except:
                acad_obj = CadControl().win32
                sleep(3)
                continue
    try:
        pass
    except Exception as e:
        print(e)

    # ***** INCLUSÃO DE CAPA E INDICE
    inserir_nova_pagina(file_indice, path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 2)
    inserir_nova_pagina(file_capa, path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 1)
    funcao_aux_deletar_arquivos_bak(path_to_save)

    exportar_erros_para_txt(path_to_save, erros_dwg, log_error_dict)



    sleep(1)
    os.system(f"C:\\a1fer\\kill_cad.bat")
    sleep(1)
    zip_tmp_path = zip_path(path_to_save)
    return zip_tmp_path

# Função para inserir dados em atributos de blocos gerais no AutoCAD do diagrama de interligação.
def funcao_aux_inserir_dados_autocad(modelspace, dados_blocos):
    """
    Função para inserir dados em atributos de blocos gerais no AutoCAD do diagrama de interligação.
    Args:
        modelspace -> Objeto do AutoCAD para manipulação. (Objeto)
        dados_blocos -> Dicionário contendo informações sobre os blocos e seus atributos.
    """
    for obj in modelspace:
        if obj.EntityName == "AcDbBlockReference" and obj.Name in dados_blocos.keys() and obj.Name != 'BORNES':

            for attrib in obj.GetAttributes():
                if attrib.TagString in dados_blocos[obj.Name].keys():
                    attrib.TextString = dados_blocos[obj.Name][attrib.TagString]
                    sleep(0.5)

# Função que insere blocos de acessórios no diagrama de interligação.
def aux_cad_insere_blocos_acessorios_motores(os_str, modelspace, dict_equip):
    """
    Função que insere blocos de acessórios no diagrama de interligação.
    Args:
        acad_obj → Instância do autocad. (Objeto)
        dict_acessorio → Dicionário com informações do acessório inserido. (Dicionário)
        cord_y → Inteiro que especifíca coordenada em Y. (INTEIRO)

    Returns:
        cord_y → Inteiro com o valor da nova coordenada para nova inserção. (Inteiro)

    Observações:
        ponto referência → (18.000, 222.0000)

    Lista dea acessórios:
    ENCODER
    ACESSORIO_PTC
    ACESSORIO_RAQ
    ...
    """
    y_coord = 0
    for acess in dict_equip:
        y_borne = 0
        if acess.startswith("ACESSORIO_"):
            y_delta = function_coordenada_acess(os_str, acess)
            if not y_coord:
                y_coord = 222.0000
                try:
                    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                    modelspace.InsertBlock(insertion_point, way_bloco_quadrado_ref, 1.0, 1.0, 1.0, 0.0)
                    sleep(0.5)
                except Exception as e:
                    #dicionario_erros[destino_atual].append(f'Problema ao inserir o quadrado em torno do motor.\n Código erro: {e}')
                    print()
                sleep(0.5)
                if 'ENCODER' in dict_equip:
                    try:
                        path_os_bloco = way_dwg_block_acess_equip_sinal + os_str + 'ENCODER'
                        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                        block_encoder = modelspace.InsertBlock(insertion_point, path_os_bloco, 1.0, 1.0, 1.0, 0.0)
                        sleep(0.5)
                    except Exception as e:
                        #dicionario_erros[destino_atual].append(f'Problema ao inserir bloco do ENCODER.\n Código erro: {e}')
                        print()
                    aux_cad_preenche_campos_bloco(dict_equip[acess], block_encoder)
                    y_borne = y_coord
                    y_coord -= y_delta

            if acess != 'ENCODER':
                try:
                    block_path = way_dwg_block_acess_equip_sinal + os_str + '\\' + f'{acess}.dwg'
                    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                    sleep(0.5)
                except Exception as e:
                    #dicionario_erros[destino_atual].append(f'Problema ao inserir bloco do {acess}.\n Código erro: {e}')
                    print()
                aux_cad_preenche_campos_bloco(dict_equip[acess], block_ref)
                y_borne = y_coord
                y_coord -= y_delta
            aux_cad_verifica_bornes(modelspace, dict_equip, acess, y_borne)

def aux_cad_verifica_bornes(modelspace, dict_equip, tipo, y_borne=0):
    """
    Função que verifica se existe bornes comparando os TAGS dos cabos dos acessórios/paineis dentro do dicionário dos
     bornes. Caso existe valor na chave regua, conta os dicionários NUM_BORNE e insere a quantidade de bornes
     correspondente a NUM_BORNE.
    Args:
        modelspace ->
        dict_equip ->
        tipo ->
        y_borne ->
    Returns:
        Funcão sem retorno.
    """
    try:
        lista_tag_cabo = []
        paineis = False
        if tipo not in ['MOTOR_VFD', 'MOTOR_DOL', 'ACESSORIO_PTC', 'ACESSORIO_RAQ']:
            paineis = True

        if y_borne or paineis:
            if dict_equip['BORNES']:
                for info in dict_equip[tipo]:
                    if info.startswith('TAG_CABO_FORMACAO'):
                        lista_tag_cabo.append(dict_equip[tipo][info][:dict_equip[tipo][info].find(' ')])

        if lista_tag_cabo:
            # lista_tag_cabo = ['4011-0-30-0022-MOT-901/S', '4011-0-30-0022-MOT-201/F']
            for tag_cabo in lista_tag_cabo:
                for i_tag, dict_tag_cabo_borne in enumerate(dict_equip['BORNES']):
                    for tag_cabo_borne in dict_tag_cabo_borne:
                        existe_regua = False
                        for infos in dict_tag_cabo_borne[tag_cabo_borne]['DESTINO']:
                            try:
                                if infos['REGUA']['REGUA']:
                                    existe_regua = True
                                    break
                            except:
                                continue
                        if tag_cabo == tag_cabo_borne and existe_regua:
                            aux_cad_insere_bornes(modelspace, y_borne, tipo, dict_equip['BORNES'][i_tag])

    except Exception as e:
        print(e)

# Função que preenche os campos de cada bloco de acessórios.
def aux_cad_preenche_campos_bloco(dict_acessorio, block):
    """
    Função que preenche os campos de um bloco qualquer.
    Args:
        dict_acessorio -> Dicionário com os valores de preenchimento do bloco. (Dicionário)
        block -> Instância do bloco de acessório a ser preenchido. (Objeto)
    Returns:
        Sem retorno.
    """
    for attrib in block.GetAttributes():
        if attrib.TagString in dict_acessorio:
            attrib.TextString = dict_acessorio[attrib.TagString]
            sleep(0.5)

def aux_cad_insere_bornes(modelspace, y_borne, acess, dict_orig_dest):
    """
    Função que verifica se o bloco inserido possui bornes.
    Args:
        modelspace ->
        y_borne ->  Float que representa a coordenada de referência do bloco do acessório inserido. (Float)
        acess -> String que representa o bloco inserido. (String)
        dict_orig_dest ->
    Returns:
        Função sem retorno.
    """
    try:
        if acess in ['ACESSORIO_PTC', 'ACESSORIO_RAQ']:
            orig_x, orig_y, dest_x, dest_y = aux_cad_gera_coordenadas(acess, y_borne)
        else:
            orig_x, orig_y, dest_x, dest_y = aux_cad_gera_coordenadas(acess)

        dict_orig_dest = list(dict_orig_dest.values())[0]
        for n in range(len(list(dict_orig_dest.values()))):
            for orig_dest in list(dict_orig_dest.values())[n]:
                if list(orig_dest.keys())[0] == 'REGUA' and list(dict_orig_dest.keys())[n] == 'ORIGEM':
                    block = aux_cad_insere_bloco_regua(modelspace, orig_x, orig_y)
                    key = 'REGUA'
                if list(orig_dest.keys())[0] == 'REGUA' and list(dict_orig_dest.keys())[n] == 'DESTINO':
                    block = aux_cad_insere_bloco_regua(modelspace, dest_x + 3.0000, dest_y)
                    key = 'REGUA'
                if list(orig_dest.keys())[0] == 'NUM_BORNE' and list(dict_orig_dest.keys())[n] == 'ORIGEM':
                    block, orig_y = aux_cad_insere_bloco_borne(modelspace, orig_x, orig_y)
                    key = 'NUM_BORNE'
                if list(orig_dest.keys())[0] == 'NUM_BORNE' and list(dict_orig_dest.keys())[n] == 'DESTINO':
                    block, dest_y = aux_cad_insere_bloco_borne(modelspace, dest_x, dest_y)
                    key = 'NUM_BORNE'
                aux_cad_preenche_campos_bloco(orig_dest[key], block)
    except Exception as e:
        print(e)

def aux_cad_insere_bloco_borne(modelspace, x, y):
    """
    Função que insere um único borne dado as coordenadas x e y.
    Args:
        modelspace -> Objeto que representa o arquivo aberto. (Object)
        x -> Float que representa a coordenada x. (Float)
        y -> Float que representa a coordenada y. (Float)
    Returns:
    """
    try:
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
        block_borne = modelspace.InsertBlock(insertion_point, way_bloco_num_borne_ref, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        return block_borne, y - 4.0000
    except Exception as e:
        dicionario_erros[destino_atual].append(f'Problema ao inserir bloco do borne.\n Código erro: {e}')

def aux_cad_insere_bloco_regua(modelspace, x, y):
    """
    Função que insere uma única regua dado as coordenadas x e y.
    Args:
        modelspace -> Objeto que representa o arquivo aberto. (Object)
        x -> Float que representa a coordenada x. (Float)
        y -> Float que representa a coordenada y. (Float)
    Returns:
     """
    try:
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y + 4, 0))
        block = modelspace.InsertBlock(insertion_point, way_bloco_regua_ref, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        return block
    except Exception as e:
        dicionario_erros[destino_atual].append(f'Problema ao inserir bloco da regua.\n Código erro: {e}')

def aux_cad_insere_bloco_logo(coordenada_x, coordenada_y, arquivo, modelspace, logo):

    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (coordenada_x, coordenada_y, 0.0))
    modelspace.InsertBlock(insertion_point, arquivo, 1.0, 1.0, 1.0, 0.0)
    sleep(0.5)


def aux_cad_gera_coordenadas(tipo, y_borne=0):
    """
    Função que calcula as coordenadas da inserção de bornes.
    Args:
        tipo ->
        y_borne ->
    Returns:
        orig_x, orig_y -> Coordenadas da origem. (Float)
        dest_x, dest_y -> Coordenadas do destino. (Float)
    """
    try:
        orig_x = float(TbCoordenadasInsercaoBornes.objects.get(tb_cib_eqp=tipo).tb_cib_origem_x)
        orig_y = float(TbCoordenadasInsercaoBornes.objects.get(tb_cib_eqp=tipo).tb_cib_origem_y)
        dest_x = float(TbCoordenadasInsercaoBornes.objects.get(tb_cib_eqp=tipo).tb_cib_destino_x)
        dest_y = float(TbCoordenadasInsercaoBornes.objects.get(tb_cib_eqp=tipo).tb_cib_destino_y)
        orig_y += y_borne
        dest_y += y_borne

        return orig_x, orig_y, dest_x, dest_y
    except Exception as e:
        print(e)

def inserir_nova_pagina(arquivo, path_to_copy, nome_arquivo, numero_pagina):

    # global dicionario_erros, destino_atual
    try:
        copy_block(arquivo, f'{nome_arquivo} - F00{numero_pagina}' + '.dwg', path_to_copy)
    except Exception as e:
        print(e)
        #dicionario_erros[destino_atual].append(f'Não foi inserido índice e/ou capa.\n Código erro: {e}')


def exportar_erros_para_txt(path_to_save, erros_dwg, log_error_dict):
    path_to_save = path_to_save + r'\erros.txt'
    if erros_dwg:
        with open(path_to_save, 'w') as file:
            # Seção 1: Erros de geração DWG
            file.write("*** ERROS DE GERAÇÃO DWG ***\n\n")
            for chave, lista_erros in erros_dwg.items():
                file.write(f"{chave}:\n")
                for erro in lista_erros:
                    file.write(f"{erro}\n")
                file.write("\n")

        # Seção 2: Erros nos dicionários
        if log_error_dict:
            with open(path_to_save, 'a') as file:
                file.write("\n*** ERROS NA COLETA DE DADOS ***\n\n")
                for dicionario in log_error_dict:
                    for chave, lista_erros in dicionario.items():
                        file.write(f"{chave}:\n")
                        if lista_erros:  # Caso existam erros na lista
                            for erro in lista_erros:
                                file.write(f"{erro}\n")
                        else:
                            file.write("CHAVE: VALOR: (...);\n")
                        file.write("\n")  # Linha em branco entre as entradas

def function_coordenada_acess(os_str, acess):
    try:
        os_od = TbOsProjeto.objects.get(tb_os_p_num=os_str).pk
        id_acess_name = TbAcessoriosNamesStandard.objects.get(tb_ac_name_std=acess).tb_ac_name_id
        qs_acessorios_names_os = TbAcessoriosNamesOs.objects.get(tb_ac_name_os_id_ac_name=id_acess_name,
                                                                 tb_ac_name_os_id_os_p=os_od)

        y_delta = qs_acessorios_names_os.tb_ac_name_os_altura
    except Exception as e:
        print(e)
    return y_delta


def function_insert_block_ligacao(acad_obj, lista_funcao_os, os_str, tipo):
    """
    Função que insere o bloco da ligação no template.
    Args:
        acad_obj → Objeto do cad para manipulação.
        lista_funcao_os → Lista com as funções.
        os_str → String da ordem de serviço.
        tipo → String que define o tipo de ligação.
    -------
    """
    try:
        docs = acad_obj.ActiveDocument
        modelspace = docs.ModelSpace
        lista_dwg_names = [_ for _ in os.listdir(way_dwg_block_acess_equip_sinal + os_str) if os.path.isfile(os.path.join(way_dwg_block_acess_equip_sinal + os_str, _))]

        if f'{lista_funcao_os[0]}.dwg' in lista_dwg_names:
            block_path = way_dwg_block_acess_equip_sinal + os_str + '\\' + f'{lista_funcao_os[0]}.dwg'
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (0, 0, 0))
            insert_block = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
            insert_block.Explode()
            for obj in modelspace:
                if obj.EntityName == "AcDbBlockReference" and obj.Name == lista_funcao_os[0]:
                    obj.Delete()
                    break
    except Exception as e:
        print(e)


def function_adjustment_name_template(info_template, tag_destino, os_str):
    """
    Função que ajusta o nome dos templates ...
    """
    name_adjustment = ''
    type_equip = type_equip_eletric(tag_destino, os_str)

    if type_equip in ['PN']:
        if info_template == key_painel_stand_alone:
            name_adjustment = tipo_retangulo_maior
    else:
        name_adjustment = ''

    return  name_adjustment








# **********************************************************************************************************************
#                                           FUNÇÕES ATÓMICAS
# **********************************************************************************************************************
def type_equip_eletric(tag_equip, os_str):
    """
    Função atômica de pesquisa recorrente. Encontra o tipo de equipamento eletrico (origem ou destino)
    tipos: MO, PN, CA, TR, BR ou PNA.
    """
    os_id = search_id_area_os(os_str)
    return TbEquipEletric.objects.get(tb_eq_ele_tag=tag_equip, tb_eq_ele_id_os_p=os_id).tb_eq_ele_tipo

def search_id_area_os(os_str, str_area=''):
    """
    Função atômica de pesquisa recorrente. Função que encontra o id da ordem de serviço e/ou da área.
    """
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os_str).tb_os_p_id
    if str_area:
        return id_os, TbArea.objects.filter(tb_area_nome=str_area, tb_area_id_os_p=id_os).first().tb_area_id
    else:
        return id_os











