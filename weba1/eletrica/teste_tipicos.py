import os

import win32com.client
from time import sleep
from django.db.models import Q
from materials.models import TbMaterial
from .models import *
from .defines import *
import pythoncom
from a1hub.utils import create_path, zip_path
import shutil
import eletrica.add_a1_pro2
import pandas as pd
from .tipicos import insert_datas_doc_in_dwgs
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .tipicos import CadControl, copy_block, return_data_field_in_tb_material
from .materiais_elet import add_value_into_dict
from .add_a1_pro2 import funcao_add_a1_consulta_relatorioPDMS, funcao_add_a1_passar_dados_chumbador, encontra_endereco_chumbador, encontra_codigo_chumbador_endereco
import traceback

pos_x_position = 0
pos_y_position = 1
x_length = 2

def take_pos_y_position(elem):
    return elem[pos_y_position]


def get_coordinates_lines_suport(doc1, layer_name, quant_suports):
    # dicionário para armazenar as coordenadas das linhas

    list_info_linhas = []
    list_of_y = []
    set_of_y = set()
    for entity in doc1.ModelSpace:
        if entity.ObjectName == 'AcDbLine' and entity.Layer == layer_name:
            # obtém as coordenadas da linha
            x_inicial = entity.StartPoint[pos_x_position]
            y_inicial = entity.StartPoint[pos_y_position]
            x_final = entity.EndPoint[pos_x_position]

            if x_final < x_inicial:
                aux = x_inicial
                x_inicial = x_final
                x_final = aux

            # adiciona as coordenadas iniciais da linha ao dicionário e o tamanho da linha
            list_info_linhas.append([x_inicial, y_inicial, abs(x_final - x_inicial)])
            set_of_y.add(y_inicial)
    list_info_linhas.sort(key=take_pos_y_position, reverse=True) # ordena a lista de suportes do mais acima até o mais abaixo
    list_of_y = list(set_of_y)
    list_of_y.sort(reverse=True)
    dict_info_linhas_aux = {}
    if quant_suports == len(list_info_linhas): # caso onde número de suportes recebidos no paramentro da função é igual ao número de linhas
        for index, list_sup in enumerate(list_info_linhas):
            dict_info_linhas_aux[index] = list_sup
    else:
        return None

    return dict_info_linhas_aux


def get_circles_existing(doc1):
    """
    Função para obter os circulos dentro do dwg
    :param doc1:
    :return:
    """
    # Lista para armazenar as referências encontradas
    list_numbers = [entity.GetAttributes()[0].TextString
                    for entity in doc1.ModelSpace
                    if entity.Layer == layer_of_circles]
    return list_numbers


def delete_existing_circles(doc1, list_circles_to_delete):
    list_circles = [str(i) for i in list_circles_to_delete]
    for entity in doc1.ModelSpace:
        if entity.Layer == layer_of_circles:
            if entity.GetAttributes()[0].TextString in list_circles:
                sleep(0.5)
                entity.Delete()
                sleep(0.5)


def try_copy_block(doc):
    """ Função necessária para copiar todo o desenho. """
    try:
        # Seleciona todo o desenho
        doc.SendCommand('_AI_SELALL\n')
        sleep(0.3)
        # Copia o bloco para o clipboard
        doc.SendCommand('_copyclip\n')
        sleep(0.3)
    finally:
        # Fecha o documento
        close_doc(doc)
        sleep(0.5)


def gerar_tipico(acad, num_os, tipico_dict, id_doc, path_to_copy, repeticao_marca, logo_dwg_path=None):
    ObjOs = TbOsProjeto.objects.filter(tb_os_p_num=num_os)
    if ObjOs.exists():
        ObjOs = ObjOs[first_element_queryset]
    else:
        return False, 'Não foi possivel encontrar a OS'

    tipico = str(tipico_dict[key_tipico_area]) + '-' + str(tipico_dict[key_tipico_nome])
    if tipico_dict[key_tipico_nome] == 'PC20211DP':
        print()
    tipico_name = str() #Tratamento para subistituir o X nas posições do nome do tipico para pegar o dwg correto
    for index, letter in enumerate(tipico):
        if index in name_tipico_position_with_X:
            tipico_name += 'X'
        else:
            tipico_name += letter

    area_tipico = tipico_dict[key_tipico_area]
    ObjTemplate = TbGtTemplates.objects.filter(tb_gt_tem_tipico=tipico_name)
    if ObjTemplate.exists():
        ObjTemplate = ObjTemplate[first_element_queryset]
    else:
        return False, f'{tipico}: Não foi possivel encontrar o tipico {tipico}, cadastrado na base de dados'

    # Abre o documento contendo o bloco circulo
    obj_block_inser = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_indicador)
    if obj_block_inser.exists():
        obj_block_inser = obj_block_inser[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de inserção cadastrado"

    # abre bloco de cabeçalho para montagem da tabela
    obj_block_cabecalho = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_cabecalho)
    if obj_block_cabecalho.exists():
        obj_block_cabecalho = obj_block_cabecalho[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de cabeçalho cadastrado"

    # abre bloco de celula para montagem da tabela
    obj_block_celula = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_celula)
    if obj_block_celula.exists():
        obj_block_celula = obj_block_celula[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de celula cadastrado"

    # abre bloco de celula para montagem da tabela
    obj_block_celula_cancel = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_linha_cancelado)
    if obj_block_celula_cancel.exists():
        obj_block_celula_cancel = obj_block_celula_cancel[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de celula cancelado cadastrado"

    obj_block_ameba = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_ameba)
    if obj_block_ameba.exists():
        obj_block_ameba = obj_block_ameba[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de ameba cadastrado"

    obj_block_ameba_linha = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_ameba_linha)
    if obj_block_ameba_linha.exists():
        obj_block_ameba_linha = obj_block_ameba_linha[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de ameba cadastrado"

    # abre bloco de linha para montagem da tabela
    obj_block_linha = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_linha)
    if obj_block_linha.exists():
        obj_block_linha = obj_block_linha[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de celula cadastrado"

    search_block_linha_insert = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco='LINHA')
    if not search_block_linha_insert:
        return False, f'{tipico}: Não há nenhum bloco de linhas cadastrado'
    path_file_server = create_path_estructure(num_os)
    #merged_file = copy_block(ObjTemplate.tb_gt_tem_file, tipico + '.dwg', file_tmp_path=path_file_server)
    merged_file = copy_block(ObjTemplate.tb_gt_tem_file, tipico + '.dwg', file_tmp_path=path_to_copy)
    #arquivo_antigo = ObjTemplate.tb_gt_tem_file + '\\' + tipico + '.bak'
    # Inicializando o AutoCAD
    # acad = win32com.client.Dispatch("AutoCAD.Application.24.2", pythoncom.CoInitialize())
    # acad = win32com.client.Dispatch("AutoCAD.Application.20.1", pythoncom.CoInitialize())
    #old_tipico = return_tipico_if_exists(ObjOs, area_tipico, id_doc, tipico, tipico_dict[key_table_tipicos], ObjTemplate,
                     #                    1)
    #if old_tipico: # falta consertar essa parte e colocar o caminho completo com exteção no tipico.
        #tmp = path_file_server
        #shutil.copy(old_tipico, tmp + os.path.basename(old_tipico))
        #return True, tmp

#    acad = CadControl().win32
#    acad.Visible = True
    excluded_list_of_numbers = list()
    # Abrindo o arquivo "file1.dwg"

    #doc1 = acad.Documents.Open(copy_block(ObjTemplate.tb_gt_tem_file, f'{ObjTemplate.tb_gt_tem_tipico}.dwg'))
    doc1 = acad.Documents.Open(merged_file)

    sleep(1.5)
    arquivo_antigo = merged_file
    logo_pos_x = ObjTemplate.tb_gt_tem_x_logo
    logo_pos_y = ObjTemplate.tb_gt_tem_y_logo

    modelspace = acad.ActiveDocument.ModelSpace
    block_path = logo_dwg_path
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (logo_pos_x, logo_pos_y, 0.0))
    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
    sleep(0.5)
        #doc_logo = acad.Documents.Open(copy_block(logo_dwg_path, block_logo + '.dwg'))
        #sleep(1.5)
        #insert_block_in_cad(doc1, doc_logo, logo_pos_x, logo_pos_y)
    quant_total_tipicos = 0
    for table in tipico_dict[key_table_tipicos]:
        quant_total_tipicos += table[key_qtde]

    edit_info_block(doc1, {key_tipico_quant: quant_total_tipicos})
    edit_info_block(doc1, {name_block_tipico_tipi: tipico})
    merged_file = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, merged_file, repeticao_marca, id_doc)
    #merged_file = path_file_server + '\\' + nome_arquivo + '.dwg'
    # dicionário para armazenar a qunatidade de bandejas por suporte
    dict_band_eletr = tipico_dict[key_tipico_mapa]
    dict_band_eletr_aux = {}
    is_band_insert = False  # variavel de controle que informa se a bandeja ja foi inserida pelo menos 1 vez
    is_elet_insert = False  # variavel de controle que informa se a eletrocalha ja foi inserida pelo menos 1 vez
    space_betwen_elet_ban = 2

    list_bandejas_fist = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_bandeja, tb_block_tip_be_first_blk=first_block).order_by('-tb_block_tip_be_width')
    list_bandejas = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_bandeja, tb_block_tip_be_first_blk=not_first_block).order_by('-tb_block_tip_be_width')
    list_eletrocalha_fist = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_eletrocalha, tb_block_tip_be_first_blk=first_block).order_by('-tb_block_tip_be_width')
    list_eletrocalha = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_eletrocalha, tb_block_tip_be_first_blk=not_first_block).order_by('-tb_block_tip_be_width')
    # Define o nome da layer de suporte
    layer_lines = "suport_stdr"

    # Percorre todas as entidades do desenho referente a layer_lines
    dict_info_linhas = get_coordinates_lines_suport(doc1, layer_lines, len(dict_band_eletr.keys()))
    quant_niveis = len(dict_info_linhas.keys())
    list_materiais_elet = list()
    list_materiais_band = list()
    quant_total_band = 0
    quant_total_elet = 0

    for key, values in dict_band_eletr.items():
        for item in values:
            if item == 'B':
                quant_total_band += 1
            else:
                quant_total_elet += 1

    ############################## a partir do dicionário mapa constroi um dicionário de objetos de bandeja e eletrocalha ##########################
    if dict_info_linhas: # caso não tiver o layer suport_stdr ele não vai inserir as bandejas somente os materiais
        for key, values in dict_band_eletr.items():
            x_len = float(dict_info_linhas[key-1][x_length])
            count_band = 0
            count_elet = 0
            quant_band_elet = 0
            var_ctrl = 1
            while var_ctrl:
                list_aux = list()
                for valu in values:
                    if valu == 'B':
                        if not is_band_insert:
                            if count_band < len(list_bandejas_fist):
                                list_aux.append(list_bandejas_fist[count_band])
                            else:
                                list_aux.append(list_bandejas_fist[len(list_bandejas_fist)-1])
                            is_band_insert = True
                        else:
                            if count_band < len(list_bandejas):
                                list_aux.append(list_bandejas[count_band])
                            else:
                                list_aux.append(list_bandejas[len(list_bandejas) - 1])
                    if valu == 'E':
                        if not is_elet_insert:
                            if count_elet < len(list_eletrocalha_fist):
                                list_aux.append(list_eletrocalha_fist[count_elet])
                            else:
                                list_aux.append(list_eletrocalha_fist[len(list_eletrocalha_fist) - 1])
                            is_elet_insert = True
                        else:
                            if count_elet < len(list_eletrocalha):
                                list_aux.append(list_eletrocalha[count_elet])
                            else:
                                list_aux.append(list_eletrocalha[len(list_eletrocalha) - 1])
                width_band_elet = 0
                for obj in list_aux:
                    width_band_elet += obj.tb_block_tip_be_width
                width_band_ele_total = (len(list_aux) + 1) * space_betwen_elet_ban + width_band_elet

                if width_band_ele_total < x_len:
                    dict_band_eletr_aux[key] = list_aux
                    break
                else:
                    for obj in list_aux:
                        if obj.tb_block_tip_be_first_blk and obj.tb_block_tip_be_type == bloco_bandeja:
                            is_band_insert = False
                        if obj.tb_block_tip_be_first_blk and obj.tb_block_tip_be_type == bloco_eletrocalha:
                            is_elet_insert = False

                    if (count_elet >= len(list_eletrocalha)) and (count_band >= len(list_bandejas)):
                        close_doc(doc1)
                        return False, f"{tipico}: Houve um problema na geração desse tipico, bandejas/eletrocalhas são maiores que o espaço no suporte"

                    if count_band > count_elet:
                        count_elet += 1
                    else:
                        count_band += 1
    ########################################################################################################################################################

    #################################### parte de inserir os circulos e também os materiais referentes ######################################
    for key, list_of_band_elet in dict_band_eletr_aux.items():
        try:
            width_band_elet = 0
            for obj in list_of_band_elet:
                width_band_elet += obj.tb_block_tip_be_width

            x_floor_len = float(dict_info_linhas[key - 1][x_length])

            # Pega o centro da bandeja

            rest_center_obj = (x_floor_len - width_band_elet) / (len(list_of_band_elet) + 1)
            coordenada_suport_x = dict_info_linhas[key - 1][pos_x_position]
            coordenada_suport_y = dict_info_linhas[key - 1][pos_y_position] - 0.375
            # Percorre a quantidade de bandejas para pegar as coordenadas
            len_band_elet_prev = 0
            for obj_eletr_band in list_of_band_elet:

                # Soma o centro da bandeja conforme o loop index do loop

                coordenada_suport_x += rest_center_obj + len_band_elet_prev
                # Abre o documento contendo o bloco
                #doc2 = acad.Documents.Open(copy_block(obj_eletr_band.tb_block_tip_be_path_dwg, bloco_bandeja + '.dwg'))

                block_path=obj_eletr_band.tb_block_tip_be_path_dwg
                modelspace = acad.ActiveDocument.ModelSpace
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (coordenada_suport_x, coordenada_suport_y, 0.0))
                block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
                    #doc2 = acad.Documents.Open(copy_block(obj_eletr_band.tb_block_tip_be_path_dwg, bloco_bandeja + '.dwg'))
                    #sleep(1)
                    #insert_block_in_cad(doc1, doc2, coordenada_suport_x, coordenada_suport_y)


                len_band_elet_prev = obj_eletr_band.tb_block_tip_be_width
                #close_doc(doc2)

        except Exception as e:
            close_doc(doc1)
            return False, f"{tipico}: Houve um problema ao gerar o tipico: {tipico}, contate o setor de desenvolvimento, ERROR:{e}"
    ##########################################################################################################################

    list_circles_existing = get_circles_existing(doc1)
    excluded_list_of_numbers.extend([int(i) for i in list_circles_existing])
    existing_circles_with_material = set()
    search_items_in_template = TbGtTemplatesMats.objects.filter(tb_gt_tem_mt_id_file=ObjTemplate)
    dict_materiais_tipicos = dict()
    list_sem_materiais_tipicos = list()
    dict_materiais_itens = dict()
    for template_mat in search_items_in_template:
        quant_materiais = 0
        nome_tipo_grupo = template_mat.tb_gt_tem_mt_id_gp.tb_gt_gp_tipo_grupo
        quant_materiais_grupos = template_mat.tb_gt_tem_mt_qnt_gp if template_mat.tb_gt_tem_mt_qnt_gp else 1
        if nome_tipo_grupo == 'NIVEIS':
            quant_materiais = quant_niveis * quant_materiais_grupos
        else:
            quant_materiais = quant_materiais_grupos
        existing_circles_with_material.add(str(template_mat.tb_gt_tem_mt_mat_num))
        obj_material = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_mat=template_mat.tb_gt_tem_mt_id_mat,
                                                                   tb_gt_mt_cd_id_os=ObjOs,
                                                                   tb_gt_mt_cd_id_area__tb_gt_areas_desc=area_tipico)
        if obj_material.exists():
            qtd_group = 1
            obj_mat_gp = TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_mat=template_mat.tb_gt_tem_mt_id_mat,
                                                                 tb_gt_mt_gp_id_gp=template_mat.tb_gt_tem_mt_id_gp)
            if obj_mat_gp.exists():
                obj_mat_gp = obj_mat_gp[first_element_queryset]
                qtd_group = obj_mat_gp.tb_gt_mt_gp_quant if obj_mat_gp.tb_gt_mt_gp_quant else 0
            obj_material = obj_material[first_element_queryset]
            dict_materiais_itens[obj_material.tb_gt_mt_cd_cod_mat] = template_mat.tb_gt_tem_mt_mat_num
            add_value_into_dict(dict_materiais_tipicos, obj_material.tb_gt_mt_cd_cod_mat, quant_materiais * qtd_group)
        else:
            list_sem_materiais_tipicos.append(f"Material: '{template_mat.tb_gt_tem_mt_id_mat.tb_gt_mat_nome}' não tem Material cadastrado na area {area_tipico}")

    if list_sem_materiais_tipicos:
        return False, f"{tipico}:" + '\n'.join(list_sem_materiais_tipicos)

    ########################################### deleta circulos do dwg que não são necessários #############################################

    list_of_circles_to_delete = list()
    for num_circles in list_circles_existing:
        if num_circles not in existing_circles_with_material:
            list_of_circles_to_delete.append(num_circles)
    delete_existing_circles(doc1, list_of_circles_to_delete)
    #########################################################################################################################################

    qnt_circles_band = len(list_materiais_band)
    qnt_circles_ele = len(list_materiais_elet)

    ####################################################### parte que insere a tabela nos típicos ###############################################################

    table_tipico_x = ObjTemplate.tb_gt_tem_x_table
    table_tipico_y = ObjTemplate.tb_gt_tem_y_table
    heigth_cabecalho = obj_block_cabecalho.tb_blocks_in_altura
    length_cabecalho = obj_block_cabecalho.tb_blocks_in_largura
    heigth_celula = obj_block_celula.tb_blocks_in_altura
    list_tables_exists = list()
    ObjSupBandConsolidado = TbDocumentosDetalhesTipicosSubBand.objects.filter(tb_doc_dt_sb_id_doc_dt__pk=id_doc,
                                                                              tb_doc_dt_sb_status='CONSOLIDADO',
                                                                              tb_doc_dt_sb_nome_tipico=tipico_name)
    if ObjSupBandConsolidado.exists():
        ObjSupBandConsolidado = ObjSupBandConsolidado[first_element_queryset]
        ObjMapTable = TbDocumentosDetalhesTipicosSubBand.objects.filter(tb_doc_dt_mt_id_doc_dt_sb=ObjSupBandConsolidado).order_by('tb_doc_dt_me_num_order')
        if ObjMapTable.exists():
            for ObjTable in ObjMapTable:
                list_tables_exists.append({key_tipico_gate: ObjTable.tb_doc_dt_mt_gate,
                                           key_tipico_L1: ObjTable.tb_doc_dt_mt_l1,
                                           key_tipico_L2: ObjTable.tb_doc_dt_mt_l2,
                                           key_tipico_H1: ObjTable.tb_doc_dt_mt_h1,
                                           key_tipico_H2: ObjTable.tb_doc_dt_mt_h2,
                                           key_tipico_D: ObjTable.tb_doc_dt_mt_d,
                                           key_tipico_quant: ObjTable.tb_doc_dt_mt_quant,
                                           })
    table_tipico_y -= heigth_cabecalho

    estrutura_tabela_gates = eletrica.add_a1_pro2.funcao_add_a1_definicao_estrutura_tabela_gates(tipico_dict)

    try:
        modelspace = acad.ActiveDocument.ModelSpace
        #block_path = obj_block_cabecalho.tb_blocks_in_file
        block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\POSSIBILIDADES - TABELAS DE GATE\\' + estrutura_tabela_gates + '\\CABEÇALHO.dwg'
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (table_tipico_x, table_tipico_y, 0.0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
    except:
        sleep(1)
        cabecalho_doc = acad.Documents.Open(copy_block(obj_block_cabecalho.tb_blocks_in_file, block_cabecalho + '.dwg'))
        sleep(1)
        insert_block_in_cad(doc1, cabecalho_doc, table_tipico_x, table_tipico_y)

    if not list_tables_exists:

        for topic in tipico_dict[key_table_tipicos]:
            # atualiza a informação do Y
            table_tipico_y -= heigth_celula
            # preenche as informações referentes ao cabeçalho colocado
            try:
                file=obj_block_celula.tb_blocks_in_file
                eletrica.add_a1_pro2.funcao_add_a1_inserir_tabela_gates(topic, acad, table_tipico_x, table_tipico_y, estrutura_tabela_gates)
            except:
                celula_doc = acad.Documents.Open(copy_block(obj_block_celula.tb_blocks_in_file, block_celula + '.dwg'))
                sleep(1)
                edit_info_block(celula_doc, topic)
                insert_block_in_cad(doc1, celula_doc, table_tipico_x, table_tipico_y)
    else:
        map_rev_table = return_table_to_insert_tipico(list_tables_exists, tipico_dict[key_table_tipicos])
        for topic in map_rev_table:
            status_linha, topic = topic
            table_tipico_y -= heigth_celula
            if status_linha == 'OLD':
                celula_doc = acad.Documents.Open(copy_block(obj_block_celula.tb_blocks_in_file, block_celula + '.dwg'))
                celula_length = obj_block_celula.tb_blocks_in_largura or 70
                um_setimo_length = celula_length/7
                sleep(1)
                edit_info_block(celula_doc, topic)
                insert_block_in_cad(doc1, celula_doc, table_tipico_x, table_tipico_y)
                if topic[key_tipico_status_L1]:
                    ameba_doc = acad.Documents.Open(copy_block(obj_block_ameba.tb_blocks_in_file, block_ameba + '.dwg'))
                    sleep(1)
                    insert_block_in_cad(doc1, ameba_doc, table_tipico_x + 1*um_setimo_length, table_tipico_y)
                if topic[key_tipico_status_L2]:
                    ameba_doc = acad.Documents.Open(copy_block(obj_block_ameba.tb_blocks_in_file, block_ameba + '.dwg'))
                    sleep(1)
                    insert_block_in_cad(doc1, ameba_doc, table_tipico_x + 2*um_setimo_length, table_tipico_y)
                if topic[key_tipico_status_D]:
                    ameba_doc = acad.Documents.Open(copy_block(obj_block_ameba.tb_blocks_in_file, block_ameba + '.dwg'))
                    sleep(1)
                    insert_block_in_cad(doc1, ameba_doc, table_tipico_x + 3*um_setimo_length, table_tipico_y)
                if topic[key_tipico_status_H1]:
                    ameba_doc = acad.Documents.Open(copy_block(obj_block_ameba.tb_blocks_in_file, block_ameba + '.dwg'))
                    sleep(1)
                    insert_block_in_cad(doc1, ameba_doc, table_tipico_x + 4*um_setimo_length, table_tipico_y)
                if topic[key_tipico_status_H2]:
                    ameba_doc = acad.Documents.Open(copy_block(obj_block_ameba.tb_blocks_in_file, block_ameba + '.dwg'))
                    sleep(1)
                    insert_block_in_cad(doc1, ameba_doc, table_tipico_x + 5*um_setimo_length, table_tipico_y)
                if topic[key_tipico_status_quant]:
                    ameba_doc = acad.Documents.Open(copy_block(obj_block_ameba.tb_blocks_in_file, block_ameba + '.dwg'))
                    sleep(1)
                    insert_block_in_cad(doc1, ameba_doc, table_tipico_x + 6*um_setimo_length, table_tipico_y)
            if status_linha == 'NEW':
                celula_doc = acad.Documents.Open(copy_block(obj_block_celula.tb_blocks_in_file, block_celula + '.dwg'))
                sleep(1)
                edit_info_block(celula_doc, topic)
                insert_block_in_cad(doc1, celula_doc, table_tipico_x, table_tipico_y)
                ameba_linha_doc = acad.Documents.Open(copy_block(obj_block_ameba_linha.tb_blocks_in_file, block_ameba_linha + '.dwg'))
                sleep(1)
                insert_block_in_cad(doc1, ameba_linha_doc, table_tipico_x, table_tipico_y)
            if status_linha == 'CANCEL':
                celula_doc = acad.Documents.Open(copy_block(obj_block_celula_cancel.tb_blocks_in_file, block_linha_cancelado + '.dwg'))
                sleep(1)
                edit_info_block(celula_doc, topic)



    ############################################################################################################################################
    dict_aux = sorted({v: k for k, v in dict_materiais_itens.items()}.items())
    dict_circles_materials = {v: k for k, v in dict(dict_aux).items()}
    #insere blocos dos materiais
    ObjBlockInsertLinha = search_block_linha_insert[first_element_queryset]
    heigth_linha = obj_block_linha.tb_blocks_in_altura or 0
    linha_tipico_x = ObjTemplate.tb_gt_tem_x_footer
    linha_tipico_y = ObjTemplate.tb_gt_tem_y_footer
    index_material_tuple_material_quant = 0
    index_quant_tuple_material_quant = 1
    dict_material = dict()
    #y_add=14
    dict_material_aux = dict()
    for key_material, material_item in dict_circles_materials.items():
        dict_material_aux[key_material] = dict_materiais_tipicos[key_material]
        desc_material = return_data_field_in_tb_material('material_short_desc', key_material)
        material_unit = return_data_field_in_tb_material('material_unit', key_material)
        material_dimension = return_data_field_in_tb_material('material_dimension', key_material)
        desc = (desc_material[:120] + '..') if len(desc_material) > 120 else desc_material
        desc += " - " + material_dimension
        dict_material = {name_block_tipico_quant: dict_materiais_tipicos[key_material],
                         name_bloco_tipico_item: material_item, name_block_tipico_coda1: key_material,
                         name_block_tipico_desc: desc, name_block_tipico_unid: material_unit
                         }
        #doc_linha = acad.Documents.Open(copy_block(ObjBlockInsertLinha.tb_blocks_in_file, block_linha + '.dwg'))
        sleep(0.7)
        #edit_info_block(doc_linha, dict_material)
        #insert_block_in_cad(doc1, doc_linha, linha_tipico_x, linha_tipico_y)
        linha_tipico_y = eletrica.add_a1_pro2.funcao_add_a1_inserir_materiais(acad, linha_tipico_x, linha_tipico_y, dict_material)
        #linha_tipico_y += heigth_linha

    # Fecha e salva o típico
    sleep(0.3)
    doc1.SaveAs(merged_file)
    sleep(1)
    os.remove(arquivo_antigo)
    close_doc(doc1)
    #arquivo_antigo = path_to_copy + '\\' + tipico + '.dwg'
    #os.remove(arquivo_antigo)
    #save_info_tipicos_sup_band(id_doc, tipico, quant_total_tipicos, tipico_dict[key_table_tipicos], dict_material_aux, 'SUP_BAND', merged_file)
    return True, merged_file


def create_path_estructure(os_num, rev=None):
    """
    Função para criar caminho para salvar internamente no servidor os tipicos gerados para não precisar gerar novamente
    :param os_num: str() numero da string
    :param rev: str() numero da revisao
    :return: str() path para o caminho criado ou existente
    """
    path_htdocs = 'C:\A1Fer\htdocs'
    path_tipicos_sup_band_global = os.path.join(path_htdocs, 'TIPICOS_SUPORTE_BANDEJA')
    if not os.path.exists(path_tipicos_sup_band_global):
        os.makedirs(path_tipicos_sup_band_global)

    path_os_tipicos_sup_band = os.path.join(path_tipicos_sup_band_global, f'{os_num}')

    if not os.path.exists(path_os_tipicos_sup_band):
        os.makedirs(path_os_tipicos_sup_band)

    if not rev:
        path_os_tipicos_livre = os.path.join(path_os_tipicos_sup_band, 'LIVRE')
        if not os.path.exists(path_os_tipicos_livre):
            os.makedirs(path_os_tipicos_livre)
        return path_os_tipicos_livre
    else:
        path_os_tipicos_rev = os.path.join(path_os_tipicos_sup_band, f'REV{rev}')
        if not os.path.exists(path_os_tipicos_rev):
            os.makedirs(path_os_tipicos_rev)
        return path_os_tipicos_rev


def return_table_to_insert_tipico(list_dict_old, list_dict_new):

    list_gates_acount = list()
    list_results = list()

    for old_topic in list_dict_old:
        inset_linha = False
        dict_insert_table = dict()

        for new_topic in list_dict_new:
            if new_topic[key_tipico_gate] == old_topic[key_tipico_gate]:
                list_gates_acount.append(new_topic[key_tipico_gate])
                inset_linha = True
                dict_insert_table.update(new_topic)
                if new_topic[key_tipico_L1] != old_topic[key_tipico_L1]:
                    dict_insert_table[key_tipico_status_L1] = True
                else:
                    dict_insert_table[key_tipico_status_L1] = False

                if new_topic[key_tipico_L2] != old_topic[key_tipico_L2]:
                    dict_insert_table[key_tipico_status_L2] = True
                else:
                    dict_insert_table[key_tipico_status_L2] = False

                if new_topic[key_tipico_D] != old_topic[key_tipico_D]:
                    dict_insert_table[key_tipico_status_D] = True
                else:
                    dict_insert_table[key_tipico_status_D] = False

                if new_topic[key_tipico_H1] != old_topic[key_tipico_H1]:
                    dict_insert_table[key_tipico_status_H1] = True
                else:
                    dict_insert_table[key_tipico_status_H1] = False

                if new_topic[key_tipico_H2] != old_topic[key_tipico_H2]:
                    dict_insert_table[key_tipico_status_H2] = True
                else:
                    dict_insert_table[key_tipico_status_H2] = False

                if new_topic[key_tipico_quant] != old_topic[key_tipico_quant]:
                    dict_insert_table[key_tipico_status_quant] = True
                else:
                    dict_insert_table[key_tipico_status_quant] = False
            list_results.append(('OLD', dict_insert_table))

        if not inset_linha:
            dict_insert_table.update(old_topic)
            dict_insert_table[key_tipico_status_quant] = False
            dict_insert_table[key_tipico_status_H2] = False
            dict_insert_table[key_tipico_status_H1] = False
            dict_insert_table[key_tipico_status_D] = False
            dict_insert_table[key_tipico_status_L2] = False
            dict_insert_table[key_tipico_status_L1] = False
            list_results.append(('CANCEL', dict_insert_table))

    for new_topic in list_dict_new:
        dict_insert_table = dict()
        if new_topic[key_tipico_gate] not in list_gates_acount:
            dict_insert_table.update(new_topic)
            dict_insert_table[key_tipico_status_quant] = False
            dict_insert_table[key_tipico_status_H2] = False
            dict_insert_table[key_tipico_status_H1] = False
            dict_insert_table[key_tipico_status_D] = False
            dict_insert_table[key_tipico_status_L2] = False
            dict_insert_table[key_tipico_status_L1] = False
            list_results.append(('NEW', dict_insert_table))

    return list_results


def save_info_tipicos_sup_band(id_doc, nome_tipico, quant_total, table, materials, tipo_tipico, path_file):
    ObjDetTip = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc)
    #nesse carinha aqui espera-se que a atual revisão esteja tudo como livre
    list_tipicos_exists = TbDocumentosDetalhesTipicosSubBand.objects.filter(tb_doc_dt_sb_tipo_suporte=tipo_tipico,
                                                                            tb_doc_dt_sb_id_doc_dt=ObjDetTip,
                                                                            tb_doc_dt_sb_status='LIVRE'
                                                                            ).order_by('tb_doc_dt_sb_num_order')

    if list_tipicos_exists.exists():
        tipico_is_in_rev = False
        last_page = 0
        for tipico in list_tipicos_exists:

            if tipico.tb_doc_dt_sb_nome_tipico == nome_tipico:
                tipico_is_in_rev = True

                save_table_in_tipico(tipico, table)
                save_materials_in_tipico(tipico, materials)

            last_page = tipico.tb_doc_dt_sb_num_order + 1

        if not tipico_is_in_rev:
            objsupband = TbDocumentosDetalhesTipicosSubBand(tb_doc_dt_sb_id_doc_dt=ObjDetTip,
                                                            tb_doc_dt_sb_nome_tipico=nome_tipico,
                                                            tb_doc_dt_sb_num_order=last_page,
                                                            tb_doc_dt_sb_rev=ObjDetTip.tb_doc_dt_rev_a1,
                                                            tb_doc_dt_sb_status='LIVRE',
                                                            tb_doc_dt_sb_tipo_suporte=tipo_tipico,
                                                            tb_doc_dt_sb_path_file=path_file,
                                                            tb_doc_dt_sb_descricao='',
                                                            tb_doc_dt_sb_quant_total=quant_total
                                                            )
            objsupband.save()
            save_table_in_tipico(objsupband, table)
            save_materials_in_tipico(objsupband, materials)

    else:
        objsupband = TbDocumentosDetalhesTipicosSubBand(tb_doc_dt_sb_id_doc_dt=ObjDetTip,
                                                        tb_doc_dt_sb_nome_tipico=nome_tipico,
                                                        tb_doc_dt_sb_num_order=0,
                                                        tb_doc_dt_sb_rev=ObjDetTip.tb_doc_dt_rev_a1,
                                                        tb_doc_dt_sb_status='LIVRE',
                                                        tb_doc_dt_sb_tipo_suporte=tipo_tipico,
                                                        tb_doc_dt_sb_path_file=path_file,
                                                        tb_doc_dt_sb_descricao='',
                                                        tb_doc_dt_sb_quant_total=quant_total
                                                        )
        objsupband.save()
        save_table_in_tipico(objsupband, table)
        save_materials_in_tipico(objsupband, materials)


def save_table_in_tipico(tipico, table):
    list_tables = TbDocumentosDetalhesTipicosMapTable.objects.filter(tb_doc_dt_mt_id_doc_dt_sb=tipico
                                                                     ).order_by('tb_doc_dt_me_num_order')
    for table_in_list in list_tables:
        table_in_list.delete()  # deleta para inserir a proxima lista

    for index, item_table in enumerate(table):
        ObjMapTable = TbDocumentosDetalhesTipicosMapTable(tb_doc_dt_mt_id_doc_dt_sb=tipico,
                                                          tb_doc_dt_me_num_order=index + 1,
                                                          tb_doc_dt_mt_gate=item_table[key_tipico_gate],
                                                          tb_doc_dt_mt_l1=item_table[key_tipico_L1],
                                                          tb_doc_dt_mt_l2=item_table[key_tipico_L2],
                                                          tb_doc_dt_mt_h1=item_table[key_tipico_H1],
                                                          tb_doc_dt_mt_h2=item_table[key_tipico_H2],
                                                          tb_doc_dt_mt_d=item_table[key_tipico_D],
                                                          tb_doc_dt_mt_quant=item_table[key_qtde],
                                                          )
        ObjMapTable.save()


def save_materials_in_tipico(tipico, materials):
    list_materials = TbDocumentosDetalhesTipicosMateriais.objects.filter(tb_doc_dt_mt_id_doc_sb=tipico)

    for objmat in list_materials:
        objmat.delete()

    for mat, quant in materials.items():
        objmat = TbDocumentosDetalhesTipicosMateriais(tb_doc_dt_mt_id_doc_sb=tipico,
                                                      tb_doc_dt_mt_matcode=mat,
                                                      tb_doc_dt_mt_quant=quant)
        objmat.save()


def return_tipico_if_exists(ObjOs, area_tipico, id_doc, nome_tipico, table, ObjTemplate, quant_niveis):

    search_items_in_template = TbGtTemplatesMats.objects.filter(tb_gt_tem_mt_id_file=ObjTemplate)
    dict_materiais_tipicos = dict()
    list_sem_materiais_tipicos = list()
    dict_materiais_itens = dict()
    for template_mat in search_items_in_template:
        quant_materiais = 0
        nome_tipo_grupo = template_mat.tb_gt_tem_mt_id_gp.tb_gt_gp_tipo_grupo
        quant_materiais_grupos = template_mat.tb_gt_tem_mt_qnt_gp if template_mat.tb_gt_tem_mt_qnt_gp else 1
        if nome_tipo_grupo == 'NIVEIS':
            quant_materiais = quant_niveis * quant_materiais_grupos
        else:
            quant_materiais = quant_materiais_grupos
        obj_material = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_mat=template_mat.tb_gt_tem_mt_id_mat,
                                                                   tb_gt_mt_cd_id_os=ObjOs,
                                                                   tb_gt_mt_cd_id_area__tb_gt_areas_desc=area_tipico)
        if obj_material.exists():
            qtd_group = 1
            obj_mat_gp = TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_mat=template_mat.tb_gt_tem_mt_id_mat,
                                                                 tb_gt_mt_gp_id_gp=template_mat.tb_gt_tem_mt_id_gp)
            if obj_mat_gp.exists():
                obj_mat_gp = obj_mat_gp[first_element_queryset]
                qtd_group = obj_mat_gp.tb_gt_mt_gp_quant if obj_mat_gp.tb_gt_mt_gp_quant else 0
            obj_material = obj_material[first_element_queryset]
            dict_materiais_itens[obj_material.tb_gt_mt_cd_cod_mat] = template_mat.tb_gt_tem_mt_mat_num
            add_value_into_dict(dict_materiais_tipicos, obj_material.tb_gt_mt_cd_cod_mat, quant_materiais * qtd_group)
        else:
            list_sem_materiais_tipicos.append(f"Material: '{template_mat.tb_gt_tem_mt_id_mat.tb_gt_mat_nome}' não tem Material cadastrado na area {area_tipico}")

    ObjDetTip = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc)
    qs_sup_band = TbDocumentosDetalhesTipicosSubBand.objects.filter(tb_doc_dt_sb_tipo_suporte='SUP_BAND',
                                                                    tb_doc_dt_sb_id_doc_dt=ObjDetTip,
                                                                    tb_doc_dt_sb_nome_tipico=nome_tipico).order_by(
                                                                    '-tb_doc_dt_sb_num_order')
    if qs_sup_band.exists():
        qs_sup_band = qs_sup_band[first_element_queryset]
        for dict_line_table in table:
            line_table_in_db = TbDocumentosDetalhesTipicosMapTable.objects.filter(tb_doc_dt_mt_id_doc_dt_sb=qs_sup_band,
                                                                                  tb_doc_dt_mt_gate=dict_line_table[key_tipico_gate],
                                                                                  tb_doc_dt_mt_l1=dict_line_table[key_tipico_L1],
                                                                                  tb_doc_dt_mt_l2=dict_line_table[key_tipico_L2],
                                                                                  tb_doc_dt_mt_h1=dict_line_table[key_tipico_H1],
                                                                                  tb_doc_dt_mt_h2=dict_line_table[key_tipico_H2],
                                                                                  tb_doc_dt_mt_d=dict_line_table[key_tipico_D],
                                                                                  tb_doc_dt_mt_quant=dict_line_table[key_qtde],
                                                                                  )
            if not line_table_in_db.exists():
                return None
        for material, quant in dict_materiais_tipicos.items():
            line_materials = TbDocumentosDetalhesTipicosMateriais.objects.filter(tb_doc_dt_mt_id_doc_sb=qs_sup_band,
                                                                                 tb_doc_dt_mt_matcode=material,
                                                                                 tb_doc_dt_mt_quant__lt=quant + delta_float,
                                                                                 tb_doc_dt_mt_quant__gt=quant - delta_float,
                                                                                 )
            if not line_materials:
                return None
    else:
        return None
    return qs_sup_band.tb_doc_dt_sb_path_file


def gerar_talas(acad, num_os, id_doc, area_tipico, path_to_copy, logo_dwg_path=None):
    ObjOs = TbOsProjeto.objects.filter(tb_os_p_num=num_os)
    if ObjOs.exists():
        ObjOs = ObjOs[first_element_queryset]
    else:
        return False, 'Não foi possivel encontrar a OS'

    # abre bloco de linha para montagem da tabela
    obj_block_linha = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_linha)
    if obj_block_linha.exists():
        obj_block_linha = obj_block_linha[first_element_queryset]
    else:
        return False, f"Não há um bloco de Linha cadastrado"
    #acad = CadControl().win32
    #acad.Visible = True
    ids_chumbadores = [celula.pk for celula in TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='TALAS')]
    list_tala_os = TbGtTalasOs.objects.filter(tb_gt_t_os_id_os=ObjOs, tb_gt_t_os_id_tala__in=ids_chumbadores)
    heigth_linha = obj_block_linha.tb_blocks_in_altura or 0
    list_of_tipicos_talas = list()
    for index, tala_os in enumerate(list_tala_os):
        tala = tala_os.tb_gt_t_os_id_tala
        main_file = copy_block(tala.tb_gt_ftc_dir_dwg, f'0003__TALA__{index}' + '.dwg', path_to_copy)
        #main_file = copy_block(tala.tb_gt_ftc_dir_dwg, 'TALA' + '.dwg')
        repeticao_marca = False
        for _ in range(3):
            try:
                sleep(1)
                doc1 = acad.Documents.Open(main_file)
                sleep(1.5)
                arquivo_antigo = main_file
                main_file = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, main_file, repeticao_marca, id_doc)
                #group_tala = TbGtTalasGroup.objects.filter(tb_gt_ta_gr_id_gt_ftc=tala)
                #material_pos_x = tala.tb_gt_ftc_rodape_x
                #material_pos_y = tala.tb_gt_ftc_rodape_y
                list_of_circles_to_delete = list()
                #if group_tala.exists():
                #    group_tala = group_tala[first_element_queryset]
                #    materials_group_talas = TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_gp=group_tala.tb_gt_ta_gr_id_gt_gp)
                #    y_add=14
                #    for index_material, material_gp in enumerate(materials_group_talas):
                #        material = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_os=ObjOs,
                #                                                tb_gt_mt_cd_id_area__tb_gt_areas_desc=area_tipico,
                #                                                tb_gt_mt_cd_id_mat=material_gp.tb_gt_mt_gp_id_mat)
                #        if material.exists():
                #            material = material[first_element_queryset]

                #            sleep(1)
                #            desc_material = return_data_field_in_tb_material('material_short_desc', material.tb_gt_mt_cd_cod_mat)
                #            material_unit = return_data_field_in_tb_material('material_unit', material.tb_gt_mt_cd_cod_mat)
                #            material_dimension = return_data_field_in_tb_material('material_dimension', material.tb_gt_mt_cd_cod_mat)
                #            desc = (desc_material[:120] + '..') if len(desc_material) > 120 else desc_material
                #            desc += " - " + material_dimension
                #            dict_material = {name_block_tipico_quant: material_gp.tb_gt_mt_gp_quant,
                #                            name_bloco_tipico_item: index_material + 1, name_block_tipico_coda1: material.tb_gt_mt_cd_cod_mat,
                #                            name_block_tipico_desc: desc, name_block_tipico_unid: material_unit
                #                            }
                #            material_pos_y = eletrica.add_a1_pro2.funcao_add_a1_inserir_materiais(acad, material_pos_x, material_pos_y, dict_material)

                #        else:
                #            list_of_circles_to_delete.append(index_material + 1)
                delete_existing_circles(doc1, list_of_circles_to_delete)
                sleep(0.5)
                logo_pos_x = tala.tb_gt_ftc_logo_x
                logo_pos_y = tala.tb_gt_ftc_logo_y
                modelspace = acad.ActiveDocument.ModelSpace
                block_path = logo_dwg_path
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,(logo_pos_x, logo_pos_y, 0.0))
                block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
            #doc_logo = acad.Documents.Open(copy_block(logo_dwg_path, block_logo + '.dwg'))
            #sleep(1)
            #insert_block_in_cad(doc1, doc_logo, logo_pos_x, logo_pos_y)

        #main_file = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, main_file)
                sleep(1)
                doc1.SaveAs(main_file)
                sleep(1)
                close_doc(doc1)
                os.remove(arquivo_antigo)
                list_of_tipicos_talas.append(main_file)
                break
            except Exception as e:
                repeticao_marca = True
                acad.ActiveDocument.Close(False)
                if _ == 2:
                    os.remove(main_file)
                    return False, f"{tala} : Houve um problema ao gerar o tipico de tala: {tala}, contate o setor de desenvolvimento, ERROR:{e}"

    return True, list_of_tipicos_talas


def gerar_bandejas_eletrocalhas(acad, num_os, id_doc, all_maps, path_to_copy, logo_dwg_path=None):

    # abre bloco de linha para montagem da tabela
    obj_block_linha = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_linha)
    if obj_block_linha.exists():
        obj_block_linha = obj_block_linha[first_element_queryset]
    else:
        return False, f"Não há um bloco de Linha cadastrado"

    ObjOs = TbOsProjeto.objects.filter(tb_os_p_num=num_os)
    list_of_errors = list()
    list_tipicos_band_elet = list()
    if ObjOs.exists():
        ObjOs = ObjOs[first_element_queryset]
    else:
        return False, 'Não foi possivel encontrar a OS'

    # Abre o documento contendo o bloco circulo
    obj_block_inser = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_indicador)
    if obj_block_inser.exists():
        obj_block_inser = obj_block_inser[first_element_queryset]
    else:
        return False, f"Não há um bloco de inserção cadastrado"
    obj_bandeja = None
    obj_eletrocalha = None
    #objs_eletrocalha_bandeja_os = TbGtChumbsOs.objects.filter(tb_gt_c_os_id_os=ObjOs, tb_gt_c_os_type='BAND_ELET')
    #if objs_eletrocalha_bandeja_os.exists():
    #    if len(objs_eletrocalha_bandeja_os) >= 2:
    #        for obj_eletrocalha_bandeja in objs_eletrocalha_bandeja_os:
    #            if 'LEITO' in str(obj_eletrocalha_bandeja.tb_gt_c_os_id_chumb.tb_gt_ftc_dir_dwg).upper():
    #                obj_bandeja = obj_eletrocalha_bandeja.tb_gt_c_os_id_chumb
    #            else:
    #                obj_eletrocalha = obj_eletrocalha_bandeja.tb_gt_c_os_id_chumb
    #        if not obj_bandeja or not obj_bandeja:
    #            return False, 'Não há uma configuração de bandejas na OS'
    #    else:
    #        return False, 'Não há uma configuração de bandejas na OS'
    #else:
    #    return False, 'Não há uma configuração de bandejas na OS'

    #area_tipico = all_maps['AREA']
    #del all_maps['AREA']
    list_bandeja = list()
    dict_unique_obj_band = dict()
    dict_quan_obj_band = dict()
    for nome_tipico, dict_band_elet in all_maps.items():

        #tipico = str(area_tipico) + '-' + str(nome_tipico)
        tipico_name = str()  # Tratamento para subistituir o X nas posições do nome do tipico para pegar o dwg correto
        for index, letter in enumerate(nome_tipico):
            if index in name_tipico_position_with_X:
                tipico_name += 'X'
            else:
                tipico_name += letter

        ObjTemplate = TbGtTemplates.objects.filter(tb_gt_tem_tipico=tipico_name)
        if ObjTemplate.exists():
            ObjTemplate = ObjTemplate[first_element_queryset]
        else:
            list_of_errors.append(f'{nome_tipico}: Não foi possivel encontrar o tipico {nome_tipico}, cadastrado na base de dados')
            continue
        if dict_band_elet['B'] != 0:
            obj_band_elet = TbGerenciarTipicosGpsBandejas.objects.filter(tb_gt_gp_band_tipo='BANDEJA',
                                                                        tb_gt_gp_band_vista_planta=0,
                                                                        tb_gt_gp_fixacao=ObjTemplate.tb_gt_tem_fixacao)
            dicionario_elemento = dict()
            if obj_band_elet.exists():
                obj_band_elet = obj_band_elet[first_element_queryset]
                if obj_band_elet.pk not in dict_unique_obj_band:
                    dict_unique_obj_band[obj_band_elet.pk] = obj_band_elet
                    add_value_into_dict(dicionario_elemento, nome_tipico[0:2], dict_band_elet['B'])
                    add_value_into_dict(dict_quan_obj_band, obj_band_elet.pk, dicionario_elemento)
                    #add_value_into_dict(dict_quan_obj_band, obj_band_elet.pk, (dict_band_elet['B'], nome_tipico[0:2]))
                else:

                    add_value_into_dict(dict_quan_obj_band[obj_band_elet.pk], nome_tipico[0:2],dict_band_elet['B'])
                    #add_value_into_dict(dicionario_elemento, nome_tipico[0:2], dict_band_elet['B'])
                    #add_value_into_dict(dict_quan_obj_band, obj_band_elet.pk, dicionario_elemento)
                    #add_value_into_dict(dict_quan_obj_band, obj_band_elet.pk, (dict_band_elet['B'], nome_tipico[0:2]))
                    #search = dict_quan_obj_band[obj_band_elet.pk]
                    #for chave, valor in search.itens():
                    #add_value_into_dict(dicionario_elemento, nome_tipico[0:2], dict_band_elet['B'])
                    #if dicionario_elemento in dict_quan_obj_band[obj_band_elet.pk]:
                        #dict_quan_obj_band[obj_band_elet.pk] += dicionario_elemento[0]
                    #    add_value_into_dict(dict_quan_obj_band[obj_band_elet.pk], nome_tipico[0:2], dict_band_elet['B'])
                    #else:
                    #    add_value_into_dict(dict_quan_obj_band[obj_band_elet.pk], nome_tipico[0:2],dict_band_elet['B'])

        if dict_band_elet['E'] != 0:

            obj_band_elet = TbGerenciarTipicosGpsBandejas.objects.filter(tb_gt_gp_band_tipo='ELETROCALHA',
                                                                        tb_gt_gp_band_vista_planta=0,
                                                                        tb_gt_gp_fixacao=ObjTemplate.tb_gt_tem_fixacao)
            dicionario_elemento = dict()
            if obj_band_elet.exists():
                obj_band_elet = obj_band_elet[first_element_queryset]
                if obj_band_elet.pk not in dict_unique_obj_band:
                    dict_unique_obj_band[obj_band_elet.pk] = obj_band_elet

                    add_value_into_dict(dicionario_elemento, nome_tipico[0:2], dict_band_elet['E'])
                    #dict_quan_obj_band[obj_band_elet.pk]=dicionario_elemento
                    add_value_into_dict(dict_quan_obj_band, obj_band_elet.pk, dicionario_elemento)
                    #add_value_into_dict(dict_quan_obj_band, obj_band_elet.pk, [dict_band_elet['E'], nome_tipico[0:2]])
                else:
                    add_value_into_dict(dict_quan_obj_band[obj_band_elet.pk], nome_tipico[0:2],dict_band_elet['E'])
                    #add_value_into_dict(dict_quan_obj_band, obj_band_elet.pk, [dict_band_elet['E'], nome_tipico[0:2]])
                    #search=dict_quan_obj_band[obj_band_elet.pk]
                    #for chave, valor in search.itens():
                    #    if chave in search:
                    #        search[chave] += valor
                    #for chave, valor in dict_quan_obj_band:


    #acad = CadControl().win32
    #acad.Visible = True
    heigth_linha = obj_block_linha.tb_blocks_in_altura or 0

    for key, value in dict_unique_obj_band.items():
        for key2, value2 in dict_quan_obj_band[key].items():
            index_tipicos = 1
            materias_obj = TbGerenciarTipicosMatsGp.objects.filter(tb_gt_mt_gp_id_gp_band=value)
            #if value.tb_gt_gp_band_tipo == 'BANDEJA':
            #    file_name = copy_block(obj_bandeja.tb_gt_ftc_dir_dwg, f'0004__BANDEJA__{index_tipicos}' + '.dwg')
            #    main_file = acad.Documents.Open(file_name)
            #    sleep(1)
            #    ref_circle_x = obj_bandeja.tb_gt_ftc_tabela_x
            #    ref_circle_y = obj_bandeja.tb_gt_ftc_tabela_y
            #    ref_rodape_x = obj_bandeja.tb_gt_ftc_rodape_x
            #    ref_rodape_y = obj_bandeja.tb_gt_ftc_rodape_y
            #    ref_logo_x = obj_bandeja.tb_gt_ftc_logo_x
            #    ref_logo_y = obj_bandeja.tb_gt_ftc_logo_y
            #else:
            #    file_name = copy_block(obj_eletrocalha.tb_gt_ftc_dir_dwg, f'0004__ELETROCALHA__{index_tipicos}' + '.dwg')
            #    main_file = acad.Documents.Open(file_name)
            #    sleep(1)
            #    ref_circle_x = obj_eletrocalha.tb_gt_ftc_tabela_x
            #    ref_circle_y = obj_eletrocalha.tb_gt_ftc_tabela_y
            #    ref_rodape_x = obj_eletrocalha.tb_gt_ftc_rodape_x
            #    ref_rodape_y = obj_eletrocalha.tb_gt_ftc_rodape_y
            #    ref_logo_x = obj_eletrocalha.tb_gt_ftc_logo_x
            #    ref_logo_y = obj_eletrocalha.tb_gt_ftc_logo_y
            tipo_tipico = TbGerenciarTipicosGpsBandejas.objects.get(pk = key).pk
            #antigo#if tipo_tipico.tb_gt_gp_fixacao == 'PERFIL':
            #antigo#    letras_fixacao = 'C:\A1Fer\htdocs\GERENCIAR_TIPICOS\BAND_ELET\FX-EP'
            #antigo#else:
            #antigo#    letras_fixacao = 'C:\A1Fer\htdocs\GERENCIAR_TIPICOS\BAND_ELET\FX-PP'
            #antigo#if tipo_tipico.tb_gt_gp_band_tipo == 'ELETROCALHA':

            #antigo#    letras_band = 'C01.dwg'
            #antigo#else:
            #antigo#    letras_band = 'L01.dwg'

            id_arquivo = TbGpBandElet.objects.get(tb_gp_be_id_gps_band=tipo_tipico).tb_gp_be_id_gt_ftc.pk
            id_get_file = TbGpBandElet.objects.get(tb_gp_be_id_gps_band=tipo_tipico).pk

            #antigo#template_file = TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_dir_dwg__startswith=letras_fixacao, tb_gt_ftc_dir_dwg__endswith=letras_band,tb_gt_ftc_tipo='BAND_ELET').first()
            template_file = TbGtFilesTalasChumb.objects.filter(pk=id_arquivo,tb_gt_ftc_tipo='BAND_ELET').first()
            ref_circle_x = template_file.tb_gt_ftc_tabela_x
            ref_circle_y = template_file.tb_gt_ftc_tabela_y
            ref_rodape_x = template_file.tb_gt_ftc_rodape_x
            ref_rodape_y = template_file.tb_gt_ftc_rodape_y
            ref_logo_x = template_file.tb_gt_ftc_logo_x
            ref_logo_y = template_file.tb_gt_ftc_logo_y

            file_name = copy_block(template_file.tb_gt_ftc_dir_dwg, f'0004__ELETROCALHA__{index_tipicos}' + '.dwg', path_to_copy)
            repeticao_marca = False
            for _ in range(3):
                try:
                    sleep(1)
                    main_file = acad.Documents.Open(file_name)
                    sleep(1.5)
                    arquivo_antigo = file_name
                #file_name = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, file_name)

                    eletrica.add_a1_pro2.funcao_add_a1_adapta_pela_area(value2, key2, acad)

                    new_file = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, file_name, repeticao_marca, id_doc)

                    eletrica.add_a1_pro2.funcao_aux_inserir_dados_autocad(acad, {'Formato': {'QUANT': value2}})
                    sleep(1)
                #edit_info_block(main_file, {key_tipico_quant: value2})
                    modelspace = acad.ActiveDocument.ModelSpace
                    block_path = logo_dwg_path
                    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,(ref_logo_x, ref_logo_y, 0.0))
                    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                    sleep(0.5)
                #doc_logo = acad.Documents.Open(copy_block(logo_dwg_path, block_logo + '.dwg'))
                #sleep(1)
                #insert_block_in_cad(main_file, doc_logo, ref_logo_x, ref_logo_y)
            #y_add=14
                    for index, obj_mat in enumerate(materias_obj):
            #doc3 = acad.Documents.Open(copy_block(obj_block_inser.tb_blocks_in_file, block_indicador + '.dwg'))
            #sleep(1)
            #edit_info_block(doc3, {block_indicador_value: index + 1})
            #insert_block_in_cad(main_file, doc3, ref_circle_x, ref_circle_y)
            #ref_circle_x += obj_block_inser.tb_blocks_in_largura

                        ids_materiais = [celula.pk for celula in materias_obj]
                        ids_gps_materiais = [celula.tb_gt_mt_gp_id_mat.pk for celula in TbGerenciarTipicosMatsGp.objects.filter(pk__in=ids_materiais)]
                        id_find_mat = TbGpMatBandElet.objects.get(tb_gp_mbe_item_number=index + 1, tb_gp_mbe_id_gt_mat__in=ids_gps_materiais, tb_gp_mbe_id_gt_be=id_get_file).tb_gp_mbe_id_gt_mat.pk
                        id_gerenciar_tipicos_mats = TbGerenciarTipicosMateriais.objects.get(pk=id_find_mat).pk
                        QsetFindMat = TbGerenciarTipicosMatsGp.objects.get(tb_gt_mt_gp_id_mat=id_gerenciar_tipicos_mats, tb_gt_mt_gp_id_gp_band=key)
                        obj_cod_material = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_mat=QsetFindMat.tb_gt_mt_gp_id_mat,
                                                                          tb_gt_mt_cd_id_os=ObjOs,
                                                                          tb_gt_mt_cd_id_area__tb_gt_areas_desc=key2)
                        if obj_cod_material.exists():
                            obj_cod_material = obj_cod_material[first_element_queryset]
                #doc_linha = acad.Documents.Open(copy_block(obj_block_linha.tb_blocks_in_file, block_linha + '.dwg'))
                            sleep(1)
                            desc_material = return_data_field_in_tb_material('material_short_desc', obj_cod_material.tb_gt_mt_cd_cod_mat)
                            material_unit = return_data_field_in_tb_material('material_unit', obj_cod_material.tb_gt_mt_cd_cod_mat)
                            material_dimension = return_data_field_in_tb_material('material_dimension', obj_cod_material.tb_gt_mt_cd_cod_mat)
                            desc = (desc_material[:120] + '..') if len(desc_material) > 120 else desc_material
                            desc += " - " + material_dimension
                            dict_material = {name_block_tipico_quant: QsetFindMat.tb_gt_mt_gp_quant,
                                            name_bloco_tipico_item: index + 1,
                                            name_block_tipico_coda1: obj_cod_material.tb_gt_mt_cd_cod_mat,
                                            name_block_tipico_desc: desc, name_block_tipico_unid: material_unit
                                            }
                #edit_info_block(doc_linha, dict_material)
                #insert_block_in_cad(main_file, doc_linha, ref_rodape_x, ref_rodape_y)
                            ref_rodape_y = eletrica.add_a1_pro2.funcao_add_a1_inserir_materiais(acad, ref_rodape_x, ref_rodape_y, dict_material)
                    #ref_rodape_y += heigth_linha
                        else:
                            return False, f"Não há um código de material associaldo a esse material: {obj_mat.tb_gt_mt_gp_id_mat.tb_gt_mat_nome}"
                #file_name = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, file_name)
                    index_tipicos += 1
                    sleep(1)
                    main_file.SaveAs(new_file)
                    sleep(1)
                    acad.ActiveDocument.Close()
                    os.remove(arquivo_antigo)
                    list_tipicos_band_elet.append(new_file)
                    break
                except Exception as e:
                    repeticao_marca = True
                    acad.ActiveDocument.Close(False)
                    if _ == 2:
                        os.remove(file_name)
                        tipico = ''#letras_fixacao[-5:] + letras_band
                        return False, f"{tipico} : Houve um problema ao gerar o tipico de fixação de bandeja: {tipico}, contate o setor de desenvolvimento, ERROR:{e}"

    return True, list_tipicos_band_elet


def gerar_chumbadores(acad, num_os, id_doc, all_maps, path_to_copy, logo_dwg_path=None):

    ObjOs = TbOsProjeto.objects.filter(tb_os_p_num=num_os)
    list_of_errors = list()
    list_tipicos_band_elet = list()
    if ObjOs.exists():
        ObjOs = ObjOs[first_element_queryset]
    else:
        return False, 'Não foi possivel encontrar a OS'

    # abre bloco de cabecalho para montagem da tabela
    obj_block_cabecalho_tabela = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_chumb_cabecalho)
    if obj_block_cabecalho_tabela.exists():
        obj_block_cabecalho_tabela = obj_block_cabecalho_tabela[first_element_queryset]
    else:
        list_of_errors.append(f"Não há um bloco de cabeçalho para a tabela de chumbadores")

    # abre bloco de linha para montagem da tabela
    obj_block_linha_tabela = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_chumb_linha)
    if obj_block_linha_tabela.exists():
        obj_block_linha_tabela = obj_block_linha_tabela[first_element_queryset]
    else:
        list_of_errors.append(f"Não há um bloco de linha para a tabela de chumbadores")


    dict_chumbadores = dict()
    dict_chumbs_tipicos = dict()
    for index_chumb, dict_mapa in enumerate(all_maps):
        quant_tipicos = len(dict_mapa['TABLE'])
        real_tipico_name = str(dict_mapa[key_tipico_area]) + '-' + str(dict_mapa[key_tipico_nome])
        tipico = str(dict_mapa[key_tipico_area]) + '-' + str(dict_mapa[key_tipico_nome])
        tipico_name = str()  # Tratamento para subistituir o X nas posições do nome do tipico para pegar o dwg correto
        for index, letter in enumerate(tipico):
            if index in name_tipico_position_with_X:
                tipico_name += 'X'
            else:
                tipico_name += letter
        os_id = ObjOs.pk
        try:
            meio_tipico = tipico_name[3:]
            endereco = encontra_endereco_chumbador(meio_tipico, os_id)
            codigo_chumbador = encontra_codigo_chumbador_endereco(endereco)
        except:
            continue
        ObjTemplate = TbGtTemplates.objects.filter(tb_gt_tem_tipico=tipico_name)
        if codigo_chumbador:
            ObjTemplate = ObjTemplate[first_element_queryset]
            if ObjTemplate.tb_gt_tem_chumbs:
                add_value_into_dict(dict_chumbadores, codigo_chumbador, quant_tipicos * dict_mapa[key_table_tipicos][first_element_queryset][key_qtde])
                if ObjTemplate.tb_gt_tem_chumbs in dict_chumbs_tipicos:
                    dict_chumbs_tipicos[codigo_chumbador].append((real_tipico_name, endereco, quant_tipicos * dict_mapa[key_table_tipicos][first_element_queryset][key_qtde]))
                else:
                    dict_chumbs_tipicos[codigo_chumbador] = [(real_tipico_name, endereco, quant_tipicos * dict_mapa[key_table_tipicos][first_element_queryset][key_qtde])]
        else:
            list_of_errors.append(f'{tipico}: Não foi possivel encontrar o tipico {tipico}, cadastrado na base de dados')

    #acad = CadControl().win32
    #acad.Visible = True
    dict_chumbadores = funcao_add_a1_consulta_relatorioPDMS(os_id)
    for key, value in dict_chumbadores.items():
        #objs_chumbs_os = TbGtChumbsOs.objects.filter(tb_gt_c_os_id_os=ObjOs, tb_gt_c_os_type='CHUMBADORES', tb_gt_c_os_id_chumb__tb_gt_ftc_dir_dwg__icontains=key)
        endereco = TbGtFilesTalasChumb.objects.get(tb_gt_ftc_dir_dwg__icontains=key).tb_gt_ftc_dir_dwg
        objs_chumbs_os = TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_dir_dwg=endereco)
        if not objs_chumbs_os.exists():
            return False, 'Não há uma configuração de chumbadores na OS'
        else:
            objs_chumbs_os = objs_chumbs_os[first_element_queryset]
            #antigo#ref_logo_x = objs_chumbs_os.tb_gt_c_os_id_chumb.tb_gt_ftc_logo_x
            #antigo#ref_logo_y = objs_chumbs_os.tb_gt_c_os_id_chumb.tb_gt_ftc_logo_y
            ref_logo_x = objs_chumbs_os.tb_gt_ftc_logo_x
            ref_logo_y = objs_chumbs_os.tb_gt_ftc_logo_y
            #ref_table_x = objs_chumbs_os.tb_gt_c_os_id_chumb.tb_gt_ftc_tabela_x
            #ref_table_y = objs_chumbs_os.tb_gt_c_os_id_chumb.tb_gt_ftc_tabela_y
            #file_name = copy_block(objs_chumbs_os.tb_gt_c_os_id_chumb.tb_gt_ftc_dir_dwg, f'0005__{key}' + '.dwg', path_to_copy)
            try:
                file_name = copy_block(endereco, f'0005__{key}' + '.dwg', path_to_copy)
            except Exception as e:
                print()
            repeticao_marca = False
            for _ in range(3):
                try:
                    sleep(1)
                    acad.Documents.Open(file_name)
                    arquivo_antigo = file_name
                    sleep(1.5)
            #edit_info_block(main_file, {key_tipico_quant: value})
                    modelspace = acad.ActiveDocument.ModelSpace
                    sleep(1)
                    funcao_add_a1_passar_dados_chumbador(modelspace, value)
                    sleep(1)
                    new_file = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, file_name, repeticao_marca, id_doc)
                    modelspace = acad.ActiveDocument.ModelSpace
                    block_path = logo_dwg_path
                    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8,(ref_logo_x, ref_logo_y, 0.0))
                    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                    sleep(0.5)
                #doc_logo = acad.Documents.Open(copy_block(logo_dwg_path, block_logo + '.dwg'))
                #sleep(1)
                #insert_block_in_cad(main_file, doc_logo, ref_logo_x, ref_logo_y)
                    list_of_tipicos = dict_chumbs_tipicos[key]
                    heigth_cabecalho = obj_block_cabecalho_tabela.tb_blocks_in_altura or 0
            #doc_cabecalho = acad.Documents.Open(copy_block(obj_block_cabecalho_tabela.tb_blocks_in_file, block_tag + '.dwg'))
            #ref_table_y -= heigth_cabecalho
            #sleep(1)
            #insert_block_in_cad(main_file, doc_cabecalho, ref_table_x, ref_table_y)
            #heigth_linha = obj_block_linha_tabela.tb_blocks_in_altura or 0
            #for tuple_name_qtd in list_of_tipicos:
            #    ref_table_y -= heigth_linha
            #    nome_tipico, qtd_tipicos = tuple_name_qtd
            #    doc_tag = acad.Documents.Open(copy_block(obj_block_linha_tabela.tb_blocks_in_file, block_tag + '.dwg'))
            #    sleep(1)
            #    edit_info_block(doc_tag, {key_tag_sup: nome_tipico, key_qtd: qtd_tipicos})
            #    insert_block_in_cad(main_file, doc_tag, ref_table_x, ref_table_y)
        #file_name = eletrica.add_a1_pro2.funcao_add_a1_inserir_titulo(acad, num_os, file_name)
                    sleep(1)
                    acad.ActiveDocument.SaveAs(new_file)
                    sleep(1)
                    acad.ActiveDocument.Close()
                    sleep(1)
                    os.remove(arquivo_antigo)
                    list_tipicos_band_elet.append(new_file)
                    break
                except Exception as e:
                    repeticao_marca = True
                    acad.ActiveDocument.Close(False)
                    if _ == 2:
                        os.remove(file_name)
                        return False, f"{file_name} : Houve um problema ao gerar o tipico de fixação de bandeja, contate o setor de desenvolvimento, ERROR:{e}"

    return True, list_tipicos_band_elet


def insert_block_in_cad(doc_principal, doc_to_insert, x_to_insert, y_to_insert):
    """
    Função para copiar um bloco de um DWG para outro
    :param doc_principal: Documents.Open() bloco principal que se colará o bloco de cópia
    :param doc_to_insert: Documents.Open() bloco que será copiado
    :param x_to_insert: float() posição em X para a cola
    :param y_to_insert: float() posição em Y para a cola
    :return:
    """
    try_copy_block(doc_to_insert)
    doc_principal.SendCommand(f'_pasteclip\n{x_to_insert},{y_to_insert}\n')
    sleep(1.3)


def edit_info_block(doc_principal, dict_info: dict):
    """
    Funcao para editar a informacao dentro do bloco
    :param doc_principal: Documents.Open() bloco principal
    :param dict_info: dict() chaves e valores que se deseja encontrar dentro do DWG
    :return: None
    """
    sleep(0.5)
    entry = doc_principal.ModelSpace
    for key, value in dict_info.items():
        for entity in entry:
            name = entity.EntityName
            if name == 'AcDbBlockReference':
                HasAttributes = entity.HasAttributes
                if HasAttributes:
                    attribs = entity.GetAttributes()
                    sleep(0.1)
                    for attrib in attribs:
                        if attrib.TagString == key:
                            attrib.TextString = value
                            sleep(0.1)
    sleep(0.4)


def count_sequential_numbers_not_in_list(excluded_list):
    """
    Contador sequencial para se contar as bolinhas dentro do tipico
    :param excluded_list: lista de numeros que serao excluidos da contagem
    :return: numero da contagem
    """
    max_num = 100
    for num in range(1, max_num):
        if num in excluded_list:
            continue
        else:
            return num


@shared_task(bind=True, name='eletrica.lista_tipicos')
def lista_tipicos(self, num_os, id_doc, xlsx_pdms, capa_dwg, logo_dwg, debug=False):
    if not debug:
        progress = ProgressRecorder(lista_tipicos)
        progress.set_progress(1, 3, 'Lendo Excel')

    try:
        excel = pd.read_excel(xlsx_pdms, sheet_name=[0], usecols=columns_excel_tipicos_usable)
        eletrica.add_a1_pro2.atualiza_endereco_relatorioPDMS(xlsx_pdms)

        df = pd.DataFrame(excel[0])
        df.rename(columns={column_excel_tipico_dist_l: key_tipico_L1,
                           column_excel_tipico_dist_h: key_tipico_H1,
                           column_excel_tipico_dim_entr_niveis: key_tipico_D,
                           column_excel_tipico_h2: key_tipico_H2,
                           column_excel_tipico_l2: key_tipico_L2,
                           column_excel_tipico_quant: key_tipico_quant,
                           column_excel_tipico_band_eletro: key_band_eletro}, inplace=True)

        # Agrupe os dados pela coluna 'TIPICO'
        #grouped = df.groupby(column_excel_tipico_tipico)
        grouped = df.groupby([column_excel_tipico_tipico, column_excel_tipico_tipo])

        # Crie uma lista vazia para armazenar os resultados
        results = []
        if not debug:
            progress.set_progress(2, 3, 'Organizando dados do Excel')
        area_tipicos = 'SC'
        dict_band_elet = dict()
        for name, group in grouped:
            dict_table = dict()
            name = name[0]
            mapa = dict()
            first_tipico = 0
            list_niveis = set()
            tipo = str()
            list_niveis_tables = list()
            quantidade = group['QUANT'].iloc[0]
            quantidade_gates = 0
        #for dicionario in group.iterrows():
            #a = dicionario['TIPICO']
            #dicionario['TIPICO'] = dicionario['TIPICO'][0]
            for index, row in group.iterrows():
                tipo = row[column_excel_tipico_tipo]
                gate = row[column_excel_tipico_gate]
                if 'GATE_' in gate:
                    first_tipico += 1
                    quantidade_gates = quantidade_gates + 1
                    quantidade = row['QUANT']
                    list_niveis_tables.append({key_tipico_gate: gate.replace('GATE_', ""),
                                  key_tipico_L1: row[key_tipico_L1] if (row[key_tipico_L1] != 0 and row[key_tipico_L1] != '0') else "-",
                                  key_tipico_L2: row[key_tipico_L2] if (row[key_tipico_L2] != 0 and row[key_tipico_L2] != '0') else "-",
                                  key_tipico_H1: row[key_tipico_H1] if (row[key_tipico_H1] != 0 and row[key_tipico_H1] != '0') else "-",
                                  key_tipico_H2: row[key_tipico_H2] if (row[key_tipico_H2] != 0 and row[key_tipico_H2] != '0') else "-",
                                  key_qtde: row[key_tipico_quant] if (row[key_tipico_quant] != 0 and row[key_tipico_quant] != '0') else "-",
                                  key_tipico_D: row[key_tipico_D] if (row[key_tipico_D] != 0 and row[key_tipico_D] != '0') else "-",
                                  })
                else:

                    if row[key_tipico_L1]=='-':
                        if str(tipo + '-' + name) in dict_band_elet:
                            if row[key_band_eletro] == 'B':
                                #dict_band_elet[name]['B'] += 1
                                dict_band_elet[tipo + '-' + name]['B'] += quantidade
                            else:
                                #dict_band_elet[name]['E'] += 1
                                dict_band_elet[tipo + '-' + name]['E'] += quantidade
                        else:
                            if row[key_band_eletro] == 'B':
                                #dict_band_elet[name] = {'E': 0, 'B': 1}
                                dict_band_elet[tipo + '-' + name] = {'E': 0, 'B': quantidade}
                            else:
                                #dict_band_elet[name] = {'E': 1, 'B': 0}
                                dict_band_elet[tipo + '-' + name] = {'E': quantidade, 'B': 0}
                    if first_tipico == 1:
                        if row[key_tipico_D] in list_niveis:
                            mapa[row[key_tipico_D]].append(row[key_band_eletro])
                        else:
                            mapa[int(row[key_tipico_D])] = list(row[key_band_eletro])
                        list_niveis.add(row[key_tipico_D])
            results.append(
                {key_tipico_nome: name, key_tipico_area: tipo, key_table_tipicos: list_niveis_tables, key_tipico_mapa: mapa})
            #area_tipicos = tipo
        #dict_band_elet['AREA'] = area_tipicos
        list_results = list()
        list_erros = list()
        #dados_formatados = []
        #for dicionario in results:
        #    dicionario['TIPICO'] = dicionario['TIPICO'][0]

        if not debug:
            progress.set_progress(3, 3, 'Iniciando criação dos tipicos!!')

        acad = CadControl().win32
        sleep(3)
        acad.Visible = True
        eletrica.add_a1_pro2.reinicia_variaveis_globais()
        path_to_copy = create_path()
        for index, dict_mapa in enumerate(results):
            if not debug:
                progress.set_progress(index + 1, len(results), f'Tipico {index + 1}/{len(results)}')
            repeticao_marca = False
            for _ in range(3):
                try:
                    bool_result, path_or_result = gerar_tipico(acad, num_os, dict_mapa, id_doc, path_to_copy, repeticao_marca, logo_dwg_path=logo_dwg)
                    #bool_result, path_or_result = False, ''
                    break
                except Exception as e:
                    repeticao_marca = True
                    os.system(f"C:\\a1fer\\kill_cad.bat")
                    acad = CadControl().win32
                    sleep(3)
                    if _ == 2:
                        list_erros.append(f"{dict_mapa[key_tipico_nome]} houve um erro no CAD gerando o tipico -> \n{traceback.format_exc()}")
                        continue

            if bool_result:
                list_results.append(path_or_result)
            else:
                list_erros.append(path_or_result)
        os.system(f"C:\\a1fer\\kill_cad.bat")
        #path_to_copy = create_path()
        if not debug:
            progress.set_progress(4, 7, f'Gerando Tipicos de chumbadores')
        try:
            acad = CadControl().win32
            return_response_chumb, list_of_chumb = gerar_chumbadores(acad, num_os, id_doc, results, path_to_copy, logo_dwg_path=logo_dwg)
            os.system(f"C:\\a1fer\\kill_cad.bat")
            #return_response_chumb, list_of_chumb = False, ''
        except Exception:
            return_response_chumb, list_of_chumb = False, f"Houve um problema com o cad na tipicos de chumbadores -> \n{traceback.format_exc()}"

        if not debug:
            progress.set_progress(5, 7, f'Gerando Tipicos de eletrocalhas e bandejas')
        try:
            acad = CadControl().win32
            return_response_band, list_of_band_elet = gerar_bandejas_eletrocalhas(acad, num_os, id_doc, dict_band_elet, path_to_copy, logo_dwg_path=logo_dwg)
            os.system(f"C:\\a1fer\\kill_cad.bat")
            #return_response_band, list_of_band_elet = False, ''
        except Exception:
            return_response_band, list_of_band_elet = False, "Houve um problema com o cad na tipicos de bandeja e eletrocalha -> \n{traceback.format_exc()}"
        if not debug:
            progress.set_progress(6, 7, f'Gerando Tipicos de talas')
        try:
            acad = CadControl().win32
            return_response_talas, list_of_talas = gerar_talas(acad, num_os, id_doc, area_tipicos, path_to_copy, logo_dwg_path=logo_dwg)
            os.system(f"C:\\a1fer\\kill_cad.bat")
            #return_response_talas, list_of_talas = False, ''
        except Exception :
            return_response_talas, list_of_talas = False, f"Houve um problema com o cad na geração de talas -> \n{traceback.format_exc()}"

        file_error = open(path_to_copy + '\\' + 'falha_de_tipicos.txt', 'w+')
        for error in list_erros:
            file_error.write(f'{error}\n')
        if not return_response_talas:
            file_error.write(f'\n\nTALAS:\n\n')
            file_error.write(f'{list_of_talas}\n')
        #else:
        #    copy_all_files_to_one_directory(list_of_talas, path_to_copy)
        if not return_response_band:
            file_error.write(f'\n\nBANDEJAS E ELETROCALHAS:\n\n')
            file_error.write(f'{list_of_band_elet}\n')
        #else:
        #    copy_all_files_to_one_directory(list_of_band_elet, path_to_copy)
        if not return_response_chumb:
            file_error.write(f'\n\nCHUMBADORES:\n\n')
            file_error.write(f'{list_of_chumb}\n')
        #else:
        #    copy_all_files_to_one_directory(list_of_chumb, path_to_copy)
        file_error.close()
        new_path_capa = copy_block(capa_dwg, '0001__capa_dwg' + '.dwg', path_to_copy)
        #list_results.append(new_path_capa)
        #copy_all_files_to_one_directory(list_results, path_to_copy)
        list_files_path_pasted = [os.path.join(path_to_copy, file_name) for file_name in os.listdir(path_to_copy) if ('dwg' in file_name or 'DWG' in file_name)]
        list_files_errors = [os.path.join(path_to_copy, file_name) for file_name in os.listdir(path_to_copy) if ('txt' in file_name or 'TXT' in file_name)]
        if not debug:
            progress.set_progress(1, 1, 'Preenchendo cabeçalhos dos tipicos')
        eletrica.add_a1_pro2.atualiza_dicionarios_relatorioPDMS(results)
        #path_files_attribs_insert = insert_datas_doc_in_dwgs(list_files_path_pasted,id_doc, 'num_doc', error_list=list_files_errors,debug=True)
        acad = CadControl().win32
        path_files_attribs_insert = eletrica.add_a1_pro2.funcao_add_a1_gerar_indices(acad, path_to_copy, id_doc, 'num_doc', error_list=list_files_errors, debug=True)
        #list_of_inputs = [xlsx_pdms, capa_dwg, logo_dwg]
        #lista_temporarios_completa = list_results + list_of_inputs + list_of_band_elet + list_of_chumb + list_of_talas
        #eletrica.add_a1_pro2.funcao_add_a1_trata_arquivos_temporarios(lista_temporarios_completa)
        sleep(1)
        os.system(f"C:\\a1fer\\kill_cad.bat")
        sleep(1)

        return path_files_attribs_insert

    except Exception as e:
        print(e)
def copy_all_files_to_one_directory(list_of_directory: list, path_to_copy):
    """
    Função para copiar todos os arquivos em um determinado diretório para um determinado caminho
    :param list_of_directory: list() lista contendo todos os arquivos que serão copidos
    :param path_to_copy: str() caminho em que a copia será realizada
    :return: None
    """
    for directory in list_of_directory:
        file_name_list = str(directory).split('\\')
        shutil.copy(directory, path_to_copy + '\\' + file_name_list[-1])


def close_doc(doc):
    """
    Função para fechar o documento cad
    :param doc: Documents.Open() bloco principal
    :return: None
    """
    sleep(1)
    doc.Close()
    sleep(1)
