from ezdxf.addons.iterdxf import modelspace

from .models import *

# ****** IMPORTS PROCESSAMENTO DWG
from .tipicos import CadControl
import win32com.client
import pythoncom

# ****** DEFINES
from .defines_di import *

# ****** IMPORTS GERAIS
from time import sleep
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from a1hub.utils import zip_path
from .tipicos import copy_block
from .add_a1_pro2 import funcao_aux_deletar_arquivos_bak
import os
from .diagrama_interligacao import function_catch_dwg_capa_indice_logoa1_logocliente
from .utils_general import *



# **********************************************************************************************************************
#                                   PROCESSAMENTO DWG DIAGRAMA INTERLIGAÇÃO
# **********************************************************************************************************************
@shared_task(bind=True, name='eletrica.funcao_dwg_diagram_inter')
def funcao_dwg_diagram_inter(self, os_str, dict_diagrama, path_to_save, all_journal, debug=False):

    """
    Função que gera o caderno do diagrama de interligação dado uma origem.
    Args:
        os_str → String do código da ordem de serviço. (String)
        dict_diagrama → Dicionário com dados das origens. (Dicionário)
        path_to_save → Caminho qual é salvo os DWGs do caderno para uma origem. (String)

    Obs:
        → A geração do din ocorre a partir de todos os destinos dos QDF, ou seja:
        Concessionária ⇨ TRAFO ⇨ QDF ⇨ CCMS (A PARTIR DAQUI) ⇨ ...
    """
    quantidade_paginas = len(dict_diagrama) + numero_paginas_inciais_diag_interligacao
    if not debug:
        progress = ProgressRecorder(funcao_dwg_diagram_inter)
        progress.set_progress(1, 3, 'Iniciando geração')
    pagina_atual = 2
    sleep(1)

    acad_obj = CadControl().win32
    sleep(3)
    for destino in dict_diagrama:
        off_set_sleep = 0.5
        for _ in range(3):
            pagina_atual = pagina_atual + 1
            sleep(1)
            if not debug:
                progress.set_progress(pagina_atual, quantidade_paginas, f'Gerando folha {pagina_atual} de {quantidade_paginas}')
            try:
                tipo = ''
                template_nome = function_adjustment_name_template(dict_diagrama[destino], destino, os_str)
                tipo = function_open_template(acad_obj, os_str, template_nome, dict_diagrama[destino])
                acad_obj.ActiveDocument.PurgeALL()
            except Exception as e:
                print(f'\n\n\n\n{e}\n\n\n\n')
                acad_obj.ActiveDocument.Close(False)
                continue

            # **************************** INICIO REGIÃO CRÍTICA ****************************
            try:
                model_space = acad_obj.ActiveDocument.ModelSpace
                dict_dwg = function_catch_dwg_capa_indice_logoa1_logocliente(os_str)
                sleep(off_set_sleep)
                function_insert_block_general(model_space, dict_dwg ,os_str, ['LOGO A1', 'LOGO CLIENTE'])
                sleep(off_set_sleep)
                function_insert_block_ligacao(acad_obj, dict_diagrama[destino], os_str, tipo)
                sleep(off_set_sleep)
                funcao_aux_inserir_dados_autocad_din(acad_obj, model_space, dict_diagrama[destino])
                sleep(off_set_sleep)
                aux_cad_insere_blocos_acessorios_motores(os_str, acad_obj, dict_diagrama[destino])
                sleep(off_set_sleep)
                aux_cad_verifica_bornes(model_space, dict_diagrama[destino], tipo)
            except Exception as e:
                print(f'\n\n\n\n{e}\n\n\n\n')
                acad_obj.ActiveDocument.Close(False)
                off_set_sleep += off_set_sleep + 0.2
                continue
            # **************************** FIM REGIÃO CRÍTICA ******************************
            sleep(0.5)
            acad_obj.ActiveDocument.SaveAs(function_begin_doc(dict_diagrama[destino], path_to_save))
            sleep(2)
            acad_obj.ActiveDocument.Close()
            sleep(2)
            break

    # ***** INCLUSÃO DE CAPA E INDICE
    try:
        if all_journal:
            path_indice, path_capa = function_take_indice_capa(os_str)
            inserir_nova_pagina(path_indice + '.dwg', path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 2)
            inserir_nova_pagina(path_capa + '.dwg', path_to_save, dict_diagrama[destino]['Titulo_tipico']['NÚMERO_CLIENTE'], 1)

        funcao_aux_deletar_arquivos_bak(path_to_save)

    except Exception as e:
        print(e)
        sleep(1)

    os.system(f"C:\\a1fer\\kill_cad.bat")
    sleep(1)
    zip_tmp_path = zip_path(path_to_save)
    return zip_tmp_path

def function_insert_block_general(model_space, dict_dwg, os_str, insert_filter):
    """
    Função que insere blocos listados por uma lista de tuplas.
    Args:
        dict_dwg ⇾ Dicionário com estrutura tipo: {'nome_dwg': (coordenadas)};
        os_str ⇾ String da ordem de serviço. (String);
        insert_filter ⇾ Filtro do que vai ser gerado de dict_dwg. (Lista)
    """
    for nome_dwg, coord in dict_dwg.items():
        if nome_dwg in insert_filter:
            path_dwg = TbTempletesGeralDiOs.objects.get(tb_temp_geral_di_tipo=nome_dwg, tb_temp_geral_di_os_id_os_p=search_id_area_os(os_str)).tb_temp_geral_di_os_path
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, coord)
            model_space.InsertBlock(insertion_point, path_dwg + '.dwg', 1.0, 1.0, 1.0, 0.0)

def function_insert_block_ligacao(acad_obj, dict_dest, os_str, tipo):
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
        model_space = docs.ModelSpace
        lista_dwg_names = [_ for _ in os.listdir(way_dwg_block_geral + os_str) if os.path.isfile(os.path.join(way_dwg_block_geral + os_str, _))]
        if f'{dict_dest[tipo]["LIGACAO_OS"][0]}.dwg' in lista_dwg_names:
            block_path = way_dwg_block_geral + os_str + '\\' + f'{dict_dest[tipo]["LIGACAO_OS"][0]}.dwg'
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (0, 0, 0))
            insert_block = model_space.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
            insert_block.Explode()
            sleep(0.5)
            for obj in model_space:
                if (obj.EntityName == "AcDbBlockReference") and (obj.Name == dict_dest[tipo]["LIGACAO_OS"][0]):
                    obj.Delete()
                    docs.PurgeALL()
                    break
    except Exception as e:
        print(e)



def funcao_aux_inserir_dados_autocad_din(acad_obj, model_space, dados_blocos):
    """
    Função para inserir dados em atributos de blocos gerais no AutoCAD do diagrama de interligação.
    Args:
        modelspace → Objeto do AutoCAD para manipulação. (Objeto)
        dados_blocos → Dicionário contendo informações sobre os blocos e os seus atributos.
    """
   # Os sleeps podem ser necessário mudar a depender de qual CAD é instânciado.
    try:
        sleep_off_set = 1.5
        for obj in model_space:
            sleep(0.2)
            if obj.EntityName == "AcDbBlockReference":
                if obj.Name == "PAINEL":
                    if "PAINEL_INVERSOR" in dados_blocos:
                        dados_blocos['PAINEL'] = dados_blocos.pop("PAINEL_INVERSOR")
            if (obj.EntityName == "AcDbBlockReference") and (obj.Name in list(dados_blocos.keys())) and obj.Name != 'BORNES':
                sleep(sleep_off_set)
                print(f'nome bloco {obj.Name}')
                for attrib in obj.GetAttributes():
                    print(f'atrr: {attrib.TagString}')
                    if attrib.TagString in dados_blocos[obj.Name].keys():
                        x = attrib.TagString
                        print(f'atrr: {x}')
                        sleep(sleep_off_set)
                        if dados_blocos[obj.Name][x] is None:
                            attrib.TextString = '-'
                        else:
                            attrib.TextString = dados_blocos[obj.Name][x]
                        sleep(sleep_off_set)
                docs = acad_obj.ActiveDocument
                docs.SendCommand( f'_ATTSYNC N {obj.Name} \n')
    except Exception as e:
        print(e)
def aux_cad_insere_blocos_acessorios_motores(os_str, acad_obj, dict_equip):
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
    try:
        docs = acad_obj.ActiveDocument
        model_space = docs.ModelSpace
        y_coord = 0
        for acess in dict_equip:
            y_borne = 0
            if acess.startswith("ACESSORIO_"):
                y_delta = function_coordenada_acess(os_str, acess)
                if not y_coord:
                    y_coord = 222.0000
                    try:
                        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0.0000))
                        model_space.InsertBlock(insertion_point, way_bloco_quadrado_ref, 1.0, 1.0, 1.0, 0.0)
                        sleep(0.5)
                    except Exception as e:
                        print(e)
                    if 'ENCODER' in dict_equip:
                        try:
                            path_os_bloco = way_dwg_block_geral + os_str + 'ENCODER'
                            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0.0000))
                            block_encoder = model_space.InsertBlock(insertion_point, path_os_bloco, 1.0, 1.0, 1.0, 0.0)
                            sleep(0.5)
                        except Exception as e:
                            print(e)
                        aux_cad_preenche_campos_bloco(dict_equip[acess], block_encoder)
                        y_borne = y_coord
                        y_coord -= y_delta
                if acess != 'ENCODER':
                    try:
                        block_path = way_dwg_block_geral + os_str + '\\' + f'{acess}.dwg'
                        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (-18.0000, y_coord, 0.0000))
                        block_ref = model_space.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                        sleep(0.5)
                    except Exception as e:
                        print(e)
                    aux_cad_preenche_campos_bloco(dict_equip[acess], block_ref)
                    y_borne = y_coord
                    y_coord -= y_delta
                aux_cad_verifica_bornes(model_space, dict_equip, acess, y_borne)
    except Exception as e:
        print(e)

def aux_cad_verifica_bornes(model_space, dict_equip, tipo, y_borne=0):
    """
    Função que verifica se existe bornes comparando os TAGS dos cabos dos acessórios/paineis dentro do dicionário dos
     bornes. Caso existe valor na chave regua, conta os dicionários NUM_BORNE e insere a quantidade de bornes
     correspondente a NUM_BORNE.
    Args:
        modelspace →
        dict_equip →
        tipo →
        y_borne →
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
                # A PRINCÍPIO, CONDIÇÃO NECESSÁRIA PARA PEGAR ~~ TODOS OS BORNES ~~ RESTANTES.
                if 'TRAFO_PAINEL' in dict_equip:
                    for info in dict_equip['TRAFO_PAINEL']:
                        if info.startswith('TAG_CABO_FORMACAO'):
                            lista_tag_cabo.append(dict_equip['TRAFO_PAINEL'][info][:dict_equip['TRAFO_PAINEL'][info].find(' ')])
        if lista_tag_cabo:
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
                            aux_cad_insere_bornes(model_space, y_borne, tipo, dict_equip['BORNES'][i_tag])

    except Exception as e:
        print(e)

def aux_cad_preenche_campos_bloco(dict_acessorio, block):
    """
    Função que preenche os campos de um bloco qualquer.
    Args:
        dict_acessorio → Dicionário com os valores de preenchimento do bloco. (Dicionário)
        block → Instância do bloco de acessório a ser preenchido. (Objeto)
    Returns:
        Sem retorno.
    """
    print(block)
    print( block.GetAttributes()[0].TextString)
    try:
        for attrib in block.GetAttributes():
            if attrib.TagString in dict_acessorio:
                attrib.TextString = dict_acessorio[attrib.TagString]
                sleep(0.5)
    except Exception as e:
        print(e)
def aux_cad_insere_bornes(model_space, y_borne, acess, dict_orig_dest):
    """
    Função que verifica se o bloco inserido possui bornes.
    Args:
        modelspace →
        y_borne → Float que representa a coordenada de referência do bloco do acessório inserido. (Float)
        acess → String que representa o bloco inserido. (String)
        dict_orig_dest →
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
                    block = aux_cad_insere_bloco_regua(model_space, orig_x, orig_y)
                    key = 'REGUA'
                if list(orig_dest.keys())[0] == 'REGUA' and list(dict_orig_dest.keys())[n] == 'DESTINO':
                    block = aux_cad_insere_bloco_regua(model_space, dest_x + 3.0000, dest_y)
                    key = 'REGUA'
                if list(orig_dest.keys())[0] == 'NUM_BORNE' and list(dict_orig_dest.keys())[n] == 'ORIGEM':
                    block, orig_y = aux_cad_insere_bloco_borne(model_space, orig_x, orig_y)
                    key = 'NUM_BORNE'
                if list(orig_dest.keys())[0] == 'NUM_BORNE' and list(dict_orig_dest.keys())[n] == 'DESTINO':
                    block, dest_y = aux_cad_insere_bloco_borne(model_space, dest_x, dest_y)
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
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
    block_borne = modelspace.InsertBlock(insertion_point, way_bloco_num_borne_ref, 1.0, 1.0, 1.0, 0.0)
    sleep(0.5)
    return block_borne, y - 4.0000


def aux_cad_insere_bloco_regua(modelspace, x, y):
    """
    Função que insere uma única regua dado as coordenadas x e y.
    Args:
        modelspace -> Objeto que representa o arquivo aberto. (Object)
        x -> Float que representa a coordenada x. (Float)
        y -> Float que representa a coordenada y. (Float)
    Returns:
     """
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y + 4, 0))
    block = modelspace.InsertBlock(insertion_point, way_bloco_regua_ref, 1.0, 1.0, 1.0, 0.0)
    sleep(0.5)
    return block


def aux_cad_insere_bloco_logo(coordenada_x, coordenada_y, arquivo, modelspace, logo):

    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (coordenada_x, coordenada_y, 0.0))
    modelspace.InsertBlock(insertion_point, arquivo, 1.0, 1.0, 1.0, 0.0)
    sleep(0.5)


def aux_cad_gera_coordenadas(tipo, y_borne=0):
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

    copy_block(arquivo, f'{nome_arquivo}_F00{numero_pagina}' + '.dwg', path_to_copy)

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

def function_adjustment_name_template(dict_destiny, tag_destino, os_str):
    """
    Função provisória para pegar o template certo.
    """
    for key in list(dict_destiny.keys()):
        if key in ['PAINEL_CARGA', 'PAINEL_INVERSOR']:
            name_adjustment = tipo_temp_retangulo_maior
            break
        elif key in ['MOTOR_DOL', 'MOTOR_VFD']:
            if key == 'MOTOR_DOL':
                name_adjustment = tipo_temp_motor_dol
                break
            else:
                name_adjustment = tipo_temp_motor_vfd
                break
    else:
        name_adjustment = tipo_temp_retangulo_menor

    return  name_adjustment

def function_open_template(acad_obj, os_str, template_nome,  dict_diagrama):

    way_template_dwg = way_template_diagrama_interligacao + os_str + '\\' + template_nome
    acad_obj.Documents.Open(way_template_dwg)
    sleep(2)

    for key in list(dict_diagrama.keys()):
        if key in ['MOTOR_DOL', 'MOTOR_VFD', 'PAINEL', 'PAINEL_AUX', 'PAINEL_INVERSOR', 'SINAL_PAINEL_INVERSOR', 'SINAL_PAINEL']:
            tipo = key

    if tipo == 'PAINEL_AUX' and 'PAINEL_CARGA_AUXILIAR' in list(dict_diagrama.keys()):
        dict_diagrama['PAINEL_TRAFO_COMPARTILHADO'] = dict_diagrama.pop(tipo)
        tipo = 'PAINEL_TRAFO_COMPARTILHADO'

    return tipo

def function_begin_doc(dict_diagrama, path_to_save):
    nome_final = dict_diagrama['Titulo_tipico']['NÚMERO_CLIENTE']
    num_folha = dict_diagrama['Titulo_tipico']['FOLHA']
    if num_folha < 10:
        caminho_final = fr'{path_to_save}\{nome_final}_F00{num_folha}'
    elif (num_folha >= 10) and (num_folha <= 100):
        caminho_final = fr'{path_to_save}\{nome_final}_F0{num_folha}'
    else:
        caminho_final = fr'{path_to_save}\{nome_final}_F{num_folha}'
    return caminho_final


def function_take_indice_capa(os_str):

    try:
        path_indice = TbTempletesGeralDiOs.objects.get(tb_temp_geral_di_os_id_os_p=search_id_area_os(os_str), tb_temp_geral_di_tipo='ÍNDICE').tb_temp_geral_di_os_path
        path_capa = TbTempletesGeralDiOs.objects.get(tb_temp_geral_di_os_id_os_p=search_id_area_os(os_str), tb_temp_geral_di_tipo='CAPA').tb_temp_geral_di_os_path

        return path_indice, path_capa
    except Exception as e:
        print(e)
def type_equip_eletric(tag_equip, os_str):
    """
    Função atômica de pesquisa recorrente. Encontra o tipo de equipamento eletrico (origem ou destino)
    tipos: MO, PN, CA, TR, BR ou PNA.
    """
    os_id = search_id_area_os(os_str)
    return TbEquipEletric.objects.get(tb_eq_ele_tag=tag_equip, tb_eq_ele_id_os_p=os_id).tb_eq_ele_tipo













