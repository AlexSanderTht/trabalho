from .models import *

# ****** IMPORTS PROCESSAMENTO DWG
from .tipicos import CadControl
import win32com.client
import pythoncom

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
# ***** VARIÁVEIS GLOBAIS
dicionario_erros = {}
destino_atual = ''
# **********************************************************************************************************************
#                                               PROCESSAMENTO DWG
# **********************************************************************************************************************

@shared_task(bind=True, name='eletrica.funcao_dwg_diagram_inter')
def funcao_dwg_diagram_inter(self, dict_diagrama, path_to_save, log_error_dict, file_capa, file_indice, file_logo_a1, file_logo_cliente, debug=False):
    """
    Função que insere os dados do diagrama de interligação.
    Args:
        dict_diagrama -> Dicionário com dados dos blocos. (Dicionário)
        path_to_save -> String com o caminho onde deve ser salvo o DWG. (String)
    """
    global destino_atual, dicionario_erros
    quantidade_paginas = len(dict_diagrama) + 2

    if not debug:
        progress = ProgressRecorder(funcao_dwg_diagram_inter)
        progress.set_progress(1, 3, 'Iniciando geração')

    pagina_atual = 2

    # ***** ABERTURA DO CAD
    acad_obj = CadControl().win32
    sleep(3)


    for destino in dict_diagrama:
        for _ in range(3):
            try:
                destino_atual = destino
                dicionario_erros[destino_atual] = []
                pagina_atual = pagina_atual + 1
                if not debug:
                    progress.set_progress(pagina_atual, quantidade_paginas, f'Gerando folha {pagina_atual} de {quantidade_paginas}')

                # IGNORA PARTES DO DICIONARIO QUE NÃO VAI MAIS SER USADO.
                if destino in ['TRAFO', 'TRAFO_NUPS', 'TRAFO_BR', 'TRAFO_NUPS_BR']:
                    continue
                for info_dict_dest in dict_diagrama[destino]:
                    try:
                        if info_dict_dest not in ['ACESSORIO_RAQ', 'ACESSORIO_PTC']:
                            way_template = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\{info_dict_dest}'
                            acad_obj.Documents.Open(way_template)
                            sleep(2)
                            tipo = info_dict_dest
                            break
                    except:
                        continue

                modelspace = acad_obj.ActiveDocument.ModelSpace
                # ***** INSERIR DADOS DO CAD
                funcao_aux_inserir_dados_autocad(modelspace, dict_diagrama[destino])
                aux_cad_insere_blocos_acessorios_motores(modelspace, dict_diagrama[destino])
                aux_cad_verifica_bornes(modelspace, dict_diagrama[destino], tipo)
                sleep(0.5)
                nome_final = dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE']
                num_folha = dict_diagrama[destino]['Titulo_tipico']['FOLHA']
                caminho_final = fr'{path_to_save}\{nome_final} - F{num_folha}'

                # ***** INSERIR LOGO A1
                aux_cad_insere_bloco_logo(-184.9999, 10.0000, file_logo_a1, modelspace, 'A1')

                # ***** INSERIR LOGO CLIENTE
                aux_cad_insere_bloco_logo(-162.7500, 10.0000, file_logo_cliente, modelspace, 'CLIENTE')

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


    # ***** INCLUSÃO DE CAPA E INDICE
    inserir_nova_pagina(file_indice, path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 2)
    inserir_nova_pagina(file_capa, path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 1)
    funcao_aux_deletar_arquivos_bak(path_to_save)
    if log_error_dict:
        dicionario_erros.update(log_error_dict)
    exportar_erros_para_txt(path_to_save)
    clean_global_var()


    sleep(1)
    os.system(f"C:\\a1fer\\kill_cad.bat")
    sleep(1)
    return zip_path(path_to_save)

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
def aux_cad_insere_blocos_acessorios_motores(modelspace, dict_equip):
    """
    Função que insere blocos de acessórios no diagrama de interligação.
    Args:
        acad_obj -> Instância do autocad. (Objeto)
        dict_acessorio -> Dicionário com informações do acessório inserido. (Dicionário)
        cord_y -> Inteiro que especifíca coordenada em Y. (INTEIRO)

    Returns:
        cord_y -> Inteiro com o valor da nova coordenada para nova inserção. (Inteiro)

    Observações:
        ponto referência -> (18.000, 222.0000)

    Lista dea acessórios:
    ENCODER
    ACESSORIO_PTC
    ACESSORIO_RAQ
    ...
    """
    y_coord = 0
    dict_dist = {'ACESSORIO_PTC': 51.0000,
                 'ACESSORIO_RAQ': 39.0000,
                 'FREIO': 39.0000,
                 'SINAL': 32.000}

    for acess in dict_equip:
        y_borne = 0
        if acess.startswith("ACESSORIO_"):
            if not y_coord:
                y_coord = 222.0000
                try:
                    quadrado_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\QUADRADO_REF.dwg'
                    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                    modelspace.InsertBlock(insertion_point, quadrado_path, 1.0, 1.0, 1.0, 0.0)
                    sleep(0.5)
                except Exception as e:
                    dicionario_erros[destino_atual].append(f'Problema ao inserir o quadrado em torno do motor.\n Código erro: {e}')
                sleep(0.5)
                if 'ENCODER' in dict_equip[acess]:
                    try:
                        block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\ENCODER.dwg'
                        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                        block_encoder = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                        sleep(0.5)
                    except Exception as e:
                            dicionario_erros[destino_atual].append(f'Problema ao inserir bloco do ENCODER.\n Código erro: {e}')
                    aux_cad_preenche_campos_bloco(dict_equip[acess], block_encoder)
                    y_borne = y_coord
                    y_coord -= 59.0000

            if dict_equip[acess] != 'ENCODER':
                try:
                    block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\{acess}.dwg'
                    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                    sleep(0.5)
                except Exception as e:
                    dicionario_erros[destino_atual].append(f'Problema ao inserir bloco do {acess}.\n Código erro: {e}')
                aux_cad_preenche_campos_bloco(dict_equip[acess], block_ref)
                y_borne = y_coord
                y_coord -= dict_dist[acess]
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
        block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\NUM_BORNE.dwg'
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
        block_borne = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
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
        block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\REGUA.dwg'
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y + 4, 0))
        block = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        return block
    except Exception as e:
        dicionario_erros[destino_atual].append(f'Problema ao inserir bloco da regua.\n Código erro: {e}')

def aux_cad_insere_bloco_logo(coordenada_x, coordenada_y, arquivo, modelspace, logo):

    global dicionario_erros, destino_atual
    try:
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (coordenada_x, coordenada_y, 0.0))
        modelspace.InsertBlock(insertion_point, arquivo, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
    except Exception as e:
        dicionario_erros[destino_atual].append(f'Problema ao inserir bloco da logo {logo}.\n Código erro: {e}')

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

    global dicionario_erros, destino_atual
    try:
        copy_block(arquivo, f'{nome_arquivo} - F{numero_pagina}' + '.dwg', path_to_copy)
    except Exception as e:
        dicionario_erros[destino_atual].append(f'Não foi inserido índice e/ou capa.\n Código erro: {e}')

def exportar_erros_para_txt(path):

    global dicionario_erros

    try:
        with open(fr'{path}\ERROR.txt', 'w') as arquivo:
            for chave, erros in dicionario_erros.items():
                if erros:
                    arquivo.write(f"*************** {chave} ***************\n")
                    for i, erro in enumerate(erros):
                        arquivo.write(f"{i+1}) {erro};\n")

                    arquivo.write("\n")
    except Exception as e:
        print(e)

def clean_global_var():

    global dicionario_erros, destino_atual
    dicionario_erros = {}
    destino_atual = ''


