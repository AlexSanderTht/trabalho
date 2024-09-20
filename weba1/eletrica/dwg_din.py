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
# **********************************************************************************************************************
#                                               PROCESSAMENTO DWG
# **********************************************************************************************************************
@shared_task(bind=True, name='eletrica.funcao_dwg_diagram_inter')
def funcao_dwg_diagram_inter(self, dict_diagrama, path_to_save, file_capa, file_indice, file_logo_a1, file_logo_cliente, debug=False):
    """
    Função que insere os dados do diagrama de interligação.
    Args:
        dict_diagrama -> Dicionário com dados dos blocos. (Dicionário)
        path_to_save -> String com o caminho onde deve ser salvo o DWG. (String)
    """


    quantidade_paginas = len(dict_diagrama) + 2

    if not debug:
        progress = ProgressRecorder(funcao_dwg_diagram_inter)
        progress.set_progress(1, 3, 'Iniciando geração')

    pagina_atual = 2

    ######## ABERTURA DO CAD
    acad_obj = CadControl().win32
    sleep(3)



    try:
        for destino in dict_diagrama:
            pagina_atual = pagina_atual + 1
            if not debug:
                progress.set_progress(pagina_atual, quantidade_paginas, f'Gerando folha {pagina_atual} de {quantidade_paginas}')

            # CONDIÇÃO TEMPORARIA:
            for info_dict_dest in dict_diagrama[destino]:
                try:

                    way_template = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\{info_dict_dest}'

                    acad_obj.Documents.Open(way_template)
                    sleep(2)
                    break
                except:
                    continue

            ModelSpace = acad_obj.ActiveDocument.ModelSpace
            ###### INSERIR DADOS DO CAD ######
            funcao_aux_inserir_dados_autocad(ModelSpace, dict_diagrama[destino])


            ###### INSERIR BLOCOS E PREENCHER COM DEMAIS DADOS ######
            aux_cad_insere_blocos_acessorios_motores(ModelSpace, dict_diagrama[destino])
            nome_final = dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE']
            num_folha = dict_diagrama[destino]['Titulo_tipico']['FOLHA']
            caminho_final = fr'{path_to_save}\{nome_final} - F{num_folha}'


            try:
                ### INSERIR LOGO A1 #########
                inserir_logo(-184.9999, 10.0000, file_logo_a1, ModelSpace)

            except:
                #### INSERIR LOG DE ERRO, NÃO FOI INSERIDO LOGO DA A1
                pass

            try:
                ### INSERIR LOGO CLIENTE #######
                inserir_logo(-162.7500, 10.0000, file_logo_cliente, ModelSpace)
            except:
                #### INSERIR LOG DE ERRO, NÃO FOI INSERIDO LOGO DO CLIENTE A1
                pass

            ###### SALVAR ARQUIVO #####
            acad_obj.ActiveDocument.SaveAs(caminho_final)
            sleep(2)

            ###### FECHAR ARQUIVO #####
            acad_obj.ActiveDocument.Close()
            sleep(2)




        try:
            inserir_nova_pagina(file_indice, path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 2)
        except:
            #### INSERIR LOG DE ERRO, NÃO FOI INSERIDO INDICE
            pass

        try:
            ###### INCLUSÃO DE CAPA E INDICE #######
            inserir_nova_pagina(file_capa, path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 1)
            funcao_aux_deletar_arquivos_bak(path_to_save)
        except:
            #### INSERIR LOG DE ERRO, NÃO FOI INSERIDO CAPA
            pass



    except Exception as e:
        print(e)

    sleep(1)
    os.system(f"C:\\a1fer\\kill_cad.bat")
    sleep(1)
    return zip_path(path_to_save)

def funcao_aux_cad_insere_bloco(acad_obj, acess, dict_acessorio, cord_y):
    """
    Função que insere blocos de acessórios no diagrama de interligação.
    Args:
        acad_obj -> Instância do autocad. (Objeto)
        dict_acessorio -> Dicionário com informações do acessório inserido.
        cord_y -> Inteiro que especifíca coordenada em Y. (INTEIRO)

    Returns:
        cord_y -> Inteiro com o valor da nova coordenada para nova inserção. (Inteiro)

    Observações:
        ponto referência -> (18.000, 222.0000)
    """
    try:
        modelspace = acad_obj.ActiveDocument.ModelSpace
        if not cord_y:
            cord_y = 222.0000
            quadrado_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\QUADRADO_REF.dwg'
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, cord_y, 0))
            modelspace.InsertBlock(insertion_point, quadrado_path, 1.0, 1.0, 1.0, 0.0)
            if 'ENCODER' in dict_acessorio[acess]:
                block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\ENCODER.dwg'
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, cord_y, 0))
                block_encoder = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                for attrib in block_encoder.GetAttributes():
                    if attrib.TagString in dict_acessorio[acess]:
                        attrib.TextString = dict_acessorio[acess][attrib.TagString]
                        sleep(0.5)
                cord_y -= 59.0000

        if dict_acessorio[acess] != 'ENCODER':
            block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\{acess}.dwg'
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, cord_y, 0))
            block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)

            for attrib in block_ref.GetAttributes():
                if attrib.TagString in dict_acessorio[acess]:
                    attrib.TextString = dict_acessorio[acess][attrib.TagString]
                    sleep(0.5)

            dict_dist = {'ACESSORIO_PTC': 51.0000,
                         'ACESSORIO_RAQ': 39.0000,
                         'FREIO': 39.0000,
                         'SINAL': 32.000}

            cord_y -= dict_dist[acess]
        return cord_y
    except Exception as e:
        print(e)

def funcao_verifica_tipo_partida(dict_infos, tag_motor):

    if ('MOTOR_DOL' or 'MOTOR_VFD') in dict_infos[tag_motor]:
        if dict_infos[tag_motor]['MOTOR_DOL']:
            print(dict_infos[tag_motor]['MOTOR_DOL'])
        else:
            print(dict_infos[tag_motor]['MOTOR_VFD'])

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
def aux_cad_insere_blocos_acessorios_motores(modelspace, dict_acessorio):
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

    for acess in dict_acessorio:
        if acess.startswith("ACESSORIO_"):
            if not y_coord:
                y_coord = 222.0000
                quadrado_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\QUADRADO_REF.dwg'
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                modelspace.InsertBlock(insertion_point, quadrado_path, 1.0, 1.0, 1.0, 0.0)

                if 'ENCODER' in dict_acessorio[acess]:
                    block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\ENCODER.dwg'
                    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                    block_encoder = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                    aux_cad_insere_campos_bloco(dict_acessorio[acess], block_encoder)
                    y_coord -= 59.0000

            if dict_acessorio[acess] != 'ENCODER':
                block_path = fr'C:\A1fer\htdocs\GERENCIAR_TIPICOS\DIAGRAMA DE INTERLIGACAO\{acess}.dwg'
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0))
                block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
                aux_cad_insere_campos_bloco(dict_acessorio[acess], block_ref)
                y_coord -= dict_dist[acess]

# Função que preenche os campos de cada bloco de acessórios.
def aux_cad_insere_campos_bloco(dict_acessorio, block):
    """
    Função que preenche os campos de cada bloco de acessórios.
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

def aux_cad_insere_bornes_bloco():

    #aux_cad_insere_campos_bloco
    pass


def inserir_nova_pagina(arquivo, path_to_copy, nome_arquivo, numero_pagina):
    copy_block(arquivo, f'{nome_arquivo} - F{numero_pagina}' + '.dwg', path_to_copy)
    pass



def inserir_logo(coordenada_x, coordenada_y, arquivo, modelspace):
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (coordenada_x, coordenada_y, 0.0))
    block_ref = modelspace.InsertBlock(insertion_point, arquivo, 1.0, 1.0, 1.0, 0.0)
    sleep(0.5)
    pass



