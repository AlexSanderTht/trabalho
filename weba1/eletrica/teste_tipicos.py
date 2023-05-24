import win32com.client
from time import sleep
from django.db.models import Q
from materials.models import TbMaterial
from .models import *
from .defines import *
import pythoncom
from a1hub.utils import create_path, zip_path
import shutil
import pandas as pd
from .tipicos import insert_datas_doc_in_dwgs
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from .tipicos import CadControl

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
        # Copia o bloco para o clipboard
        doc.SendCommand('_copyclip\n')
        sleep(1.3)
    finally:
        # Fecha o documento
        close_doc(doc)
        sleep(1.3)


def gerar_tipico(num_os, tipico_dict, logo_dwg_path=None):
    ObjOs = TbOsProjeto.objects.filter(tb_os_p_num=num_os)
    if ObjOs.exists():
        ObjOs = ObjOs[first_element_queryset]
    else:
        return False, 'Não foi possivel encontrar a OS'

    tipico = str(tipico_dict[key_tipico_area]) + '-' + str(tipico_dict[key_tipico_nome])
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

    # abre bloco de linha para montagem da tabela
    obj_block_linha = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_linha)
    if obj_block_linha.exists():
        obj_block_linha = obj_block_linha[first_element_queryset]
    else:
        return False, f"{tipico}: Não há um bloco de celula cadastrado"

    search_block_linha_insert = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco='LINHA')
    if not search_block_linha_insert:
        return False, f'{tipico}: Não há nenhum bloco de linhas cadastrado'
    merged_file = copy_block(ObjTemplate.tb_gt_tem_file, tipico + '.dwg')

    # Inicializando o AutoCAD
    # acad = win32com.client.Dispatch("AutoCAD.Application.24.2", pythoncom.CoInitialize())
    # acad = win32com.client.Dispatch("AutoCAD.Application.20.1", pythoncom.CoInitialize())
    acad = CadControl().win32
    acad.Visible = True
    excluded_list_of_numbers = list()
    # Abrindo o arquivo "file1.dwg"
    doc1 = acad.Documents.Open(copy_block(ObjTemplate.tb_gt_tem_file, f'{ObjTemplate.tb_gt_tem_tipico}.dwg'))
    sleep(2.5)
    logo_pos_x = ObjTemplate.tb_gt_tem_x_logo
    logo_pos_y = ObjTemplate.tb_gt_tem_y_logo
    doc_logo = acad.Documents.Open(copy_block(logo_dwg_path, block_logo + '.dwg'))
    sleep(2.5)
    insert_block_in_cad(doc1, doc_logo, logo_pos_x, logo_pos_y)

    quant_total_tipicos = 0
    for value in tipico_dict[key_tipico_quant]:
        quant_total_tipicos += float(value)

    edit_info_block(doc1, {key_tipico_quant: quant_total_tipicos})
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

    list_circles_existing = get_circles_existing(doc1)
    dict_circles_materials = {}
    excluded_list_of_numbers.extend([int(i) for i in list_circles_existing])
    search_items_in_template = TbGtTemplatesItems.objects.filter(tb_gt_tem_i_id_file=ObjTemplate)
    dict_items_rodape = {}

    ctcl_tipico_fix = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sustentacao_perfis_fix)
    ctcl_tipico_sus = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sustentacao_perfis_sus)
    ctcl_tipico_band_eletr = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sustentacao_fix_band)
    ctcl_tipico_eletr = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sustentacao_fix_band)
    ctcl_tipico_sup = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sustentacao_fix_sup)
    ctcl_tipico_perf = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=sustentacao_fix_perf)

    if ctcl_tipico_fix.exists() and ctcl_tipico_sus.exists() and\
            ctcl_tipico_band_eletr.exists() and ctcl_tipico_sup.exists() and ctcl_tipico_perf.exists() and ctcl_tipico_eletr.exists():
        ctcl_tipico_fix = ctcl_tipico_fix[first_element_queryset]
        ctcl_tipico_sus = ctcl_tipico_sus[first_element_queryset]
        ctcl_tipico_band_eletr = ctcl_tipico_band_eletr[first_element_queryset]
        ctcl_tipico_eletr = ctcl_tipico_eletr[first_element_queryset]
        ctcl_tipico_sup = ctcl_tipico_sup[first_element_queryset]
        ctcl_tipico_perf = ctcl_tipico_perf[first_element_queryset]
    else:
        close_doc(doc1)
        return False, f"{tipico}: Não há uma configuração na OS para o controle de tipicos por OS"
    # aqui procura dentro dos números que já estão pre-setados no template
    index_fix_sup = 0 # index para não pegar o mesmo material quando TbGerenciarTipicosMateriaisSusFix retornar uma lista com mais de 1 item
    index_fix_perf = 0
    ############################################# pega materiais dos circulos que existem no dwg e estão configurados na os ####################################
    for ObjItemTemplate in search_items_in_template:

        if ObjItemTemplate.tb_gt_tem_i_code:
            ObjMaterial = TbMaterial.objects.filter(material_code=ObjItemTemplate.tb_gt_tem_i_code)
            if ObjMaterial.exists():# caso onde o material está preenchido no template de forma manual
                ObjMaterial = ObjMaterial[first_element_queryset]
                dict_circles_materials[ObjItemTemplate.tb_gt_tem_i_num] = ObjMaterial, ObjItemTemplate.tb_gt_tem_i_qntd or 0
                continue

        tipo_sustentacao = ObjItemTemplate.tb_gt_tem_i_sus

        if tipo_sustentacao == sustentacao_perfis_fix:
            ObjGTMSF = TbGerenciarTipicosMateriaisSusFix.objects.filter(tb_gt_mat_sus_fix_id_os=ObjOs,
                                                             tb_gt_mat_sus_fix_id_area__tb_gt_areas_desc=area_tipico,
                                                             tb_gt_mat_sus_fix_id_items=ctcl_tipico_fix.tb_ct_os_id_item)
            if ObjGTMSF.exists():
                ObjGTMSF = ObjGTMSF[first_element_queryset]
                dict_circles_materials[ObjItemTemplate.tb_gt_tem_i_num] = TbMaterial.objects.get(material_code=ObjGTMSF.tb_gt_mat_sus_fix_material_code), ObjGTMSF.tb_gt_mat_sus_fix_quant

        if tipo_sustentacao == sustentacao_perfis_sus:
            ObjGTMSF = TbGerenciarTipicosMateriaisSusFix.objects.filter(tb_gt_mat_sus_fix_id_os=ObjOs,
                                                             tb_gt_mat_sus_fix_id_area__tb_gt_areas_desc=area_tipico,
                                                             tb_gt_mat_sus_fix_id_items=ctcl_tipico_sus.tb_ct_os_id_item)
            if ObjGTMSF.exists():
                ObjGTMSF = ObjGTMSF[first_element_queryset]
                dict_circles_materials[ObjItemTemplate.tb_gt_tem_i_num] = TbMaterial.objects.get(material_code=ObjGTMSF.tb_gt_mat_sus_fix_material_code), ObjGTMSF.tb_gt_mat_sus_fix_quant

        if tipo_sustentacao == sustentacao_fix_sup:
            ObjGTMSF = TbGerenciarTipicosMateriaisSusFix.objects.filter(tb_gt_mat_sus_fix_id_os=ObjOs,
                                                             tb_gt_mat_sus_fix_id_area__tb_gt_areas_desc=area_tipico,
                                                             tb_gt_mat_sus_fix_id_items__tb_gt_items_sus_id_tipo=ctcl_tipico_sup.tb_ct_os_id_tipo)
            if ObjGTMSF.exists() and len(ObjGTMSF) >= (index_fix_sup + 1):
                dict_circles_materials[ObjItemTemplate.tb_gt_tem_i_num] = TbMaterial.objects.get(material_code=ObjGTMSF[index_fix_sup].tb_gt_mat_sus_fix_material_code), ObjGTMSF[index_fix_sup].tb_gt_mat_sus_fix_quant * ObjTemplate.tb_gt_tem_num_fixacao
                index_fix_sup += 1

        if tipo_sustentacao == sustentacao_fix_perf:
            ObjGTMSF = TbGerenciarTipicosMateriaisSusFix.objects.filter(tb_gt_mat_sus_fix_id_os=ObjOs,
                                                                        tb_gt_mat_sus_fix_id_area__tb_gt_areas_desc=area_tipico,
                                                                        tb_gt_mat_sus_fix_id_items__tb_gt_items_sus_id_tipo=ctcl_tipico_perf.tb_ct_os_id_tipo)
            if ObjGTMSF.exists() and len(ObjGTMSF) >= (index_fix_perf + 1):
                dict_circles_materials[ObjItemTemplate.tb_gt_tem_i_num] = TbMaterial.objects.get(
                    material_code=ObjGTMSF[index_fix_perf].tb_gt_mat_sus_fix_material_code), ObjGTMSF[index_fix_sup].tb_gt_mat_sus_fix_quant * ObjTemplate.tb_gt_tem_num_perfilados
                index_fix_perf += 1

    ObjGTMSFBand = TbGerenciarTipicosMateriaisSusFix.objects.filter(tb_gt_mat_sus_fix_id_os=ObjOs,
                                                                tb_gt_mat_sus_fix_id_area__tb_gt_areas_desc=area_tipico,
                                                                tb_gt_mat_sus_fix_id_items__tb_gt_items_sus_id_tipo=ctcl_tipico_band_eletr.tb_ct_os_id_tipo)

    ObjGTMSFElet = TbGerenciarTipicosMateriaisSusFix.objects.filter(tb_gt_mat_sus_fix_id_os=ObjOs,
                                                                tb_gt_mat_sus_fix_id_area__tb_gt_areas_desc=area_tipico,
                                                                tb_gt_mat_sus_fix_id_items__tb_gt_items_sus_id_tipo=ctcl_tipico_eletr.tb_ct_os_id_tipo)

    ######################################################################################################################################

    list_materiais_band = [(TbMaterial.objects.get(material_code=obj.tb_gt_mat_sus_fix_material_code), obj.tb_gt_mat_sus_fix_quant * quant_total_band) for obj in ObjGTMSFBand]
    list_materiais_elet = [(TbMaterial.objects.get(material_code=obj.tb_gt_mat_sus_fix_material_code), obj.tb_gt_mat_sus_fix_quant * quant_total_elet) for obj in ObjGTMSFElet]

    ########################################### deleta circulos do dwg que não são necessários #############################################
    existing_circles_with_material = [str(i) for i in dict_circles_materials.keys()]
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

    for topic in list_table_tipico:
        table_tipico_y -= heigth_cabecalho  # atualiza a informação do Y -> essa informação está no começo por o cad posiciona pela borda inderior esquerda isso é uma compensação
        fill_or_jump = [False if (info == 0 or info == '0') else True for info in tipico_dict[topic]]
        if (False in fill_or_jump) and (True not in fill_or_jump):
            table_tipico_y = ObjTemplate.tb_gt_tem_y_table
            continue
        #preenche o cabeçalho
        cabecalho_doc = acad.Documents.Open(copy_block(obj_block_cabecalho.tb_blocks_in_file, block_cabecalho + '.dwg'))
        sleep(1)
        if topic == key_tipico_gate:
            info_to_fill = '-'
        else:
            info_to_fill = 'mm'
        edit_info_block(cabecalho_doc, {block_indicador_cab_1: topic, block_indicador_cab_2: info_to_fill})
        insert_block_in_cad(doc1, cabecalho_doc, table_tipico_x, table_tipico_y)

        # preenche as informações referentes ao cabeçalho colocado
        table_tipico_y -= heigth_cabecalho / 2
        for info in tipico_dict[topic]:
            celula_doc = acad.Documents.Open(copy_block(obj_block_celula.tb_blocks_in_file, block_celula + '.dwg'))
            edit_info_block(celula_doc, {block_celula_cel: info})
            insert_block_in_cad(doc1, celula_doc, table_tipico_x, table_tipico_y)
            table_tipico_y -= heigth_celula  # atualiza a informação do Y

        table_tipico_x += length_cabecalho
        table_tipico_y = ObjTemplate.tb_gt_tem_y_table
    ############################################################################################################################################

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
                # coordenada_end_block = dict_info_linhas[key - 1][pos_y_position] - 0.375  # Subtrai altura a partir de 0 do eixo X

                if obj_eletr_band.tb_block_tip_be_first_blk == 1:
                    # Pega a chave referente ao nome do bloco

                    if obj_block_inser.tb_blocks_in_largura:
                        qnt_use = qnt_circles_band if obj_eletr_band.tb_block_tip_be_type == bloco_bandeja else qnt_circles_ele
                        ref_circle_x, ref_circle_y = (obj_eletr_band.tb_block_tip_be_first_blk_x) , obj_eletr_band.tb_block_tip_be_first_blk_y - (obj_block_inser.tb_blocks_in_altura/2) # esse 3 virá da tela de inserção de tipicos
                        ref_circle_x = ref_circle_x + coordenada_suport_x
                        ref_circle_y = ref_circle_y + coordenada_suport_y
                        for num_circle in range(1, qnt_use + 1):
                            doc3 = acad.Documents.Open(copy_block(obj_block_inser.tb_blocks_in_file, block_indicador + '.dwg'))
                            sleep(1.7)
                            number_of_insert_circle = count_sequential_numbers_not_in_list(excluded_list_of_numbers)
                            excluded_list_of_numbers.append(number_of_insert_circle)
                            edit_info_block(doc3, {block_indicador_value: number_of_insert_circle})
                            insert_block_in_cad(doc1, doc3, ref_circle_x, ref_circle_y)
                            ref_circle_x += obj_block_inser.tb_blocks_in_largura
                            # parte para inserir os materiais da bandeja/eletrocalha
                            if obj_eletr_band.tb_block_tip_be_type == bloco_bandeja:
                                dict_circles_materials[number_of_insert_circle] = list_materiais_band[num_circle - 1]
                            if obj_eletr_band.tb_block_tip_be_type == bloco_eletrocalha:
                                dict_circles_materials[number_of_insert_circle] = list_materiais_elet[num_circle - 1]
                    else:
                        close_doc(doc1)
                        return False, f"{tipico}: No bloco INDICADOR não há dimenções, necessário ajustar essa configuração"

                # Abre o documento contendo o bloco
                doc2 = acad.Documents.Open(copy_block(obj_eletr_band.tb_block_tip_be_path_dwg, bloco_bandeja + '.dwg'))
                sleep(1.5)
                insert_block_in_cad(doc1, doc2, coordenada_suport_x, coordenada_suport_y)
                len_band_elet_prev = obj_eletr_band.tb_block_tip_be_width
                #close_doc(doc2)

        except Exception as e:
            close_doc(doc1)
            return False, f"{tipico}: Houve um problema ao gerar o tipico: {tipico}, contate o setor de desenvolvimento, ERROR:{e}"
    ##########################################################################################################################

    #insere blocos dos materiais
    dict_circles_materials = dict(sorted(dict_circles_materials.items()))
    ObjBlockInsertLinha = search_block_linha_insert[first_element_queryset]
    heigth_linha = obj_block_linha.tb_blocks_in_altura
    linha_tipico_x = ObjTemplate.tb_gt_tem_x_footer
    linha_tipico_y = ObjTemplate.tb_gt_tem_y_footer
    index_material_tuple_material_quant = 0
    index_quant_tuple_material_quant = 1
    for num_item, tuple_material_quant in dict_circles_materials.items():
        ObjMater = tuple_material_quant[index_material_tuple_material_quant]
        desc = (ObjMater.material_short_desc[:180] + '..') if len(ObjMater.material_short_desc) > 180 else ObjMater.material_short_desc
        dict_material = {name_block_tipico_quant: tuple_material_quant[index_quant_tuple_material_quant],
                         name_bloco_tipico_item: num_item, name_block_tipico_coda1: ObjMater.material_code,
                         name_block_tipico_desc: desc, name_block_tipico_unid: ObjMater.material_unit
                         }
        doc_linha = acad.Documents.Open(copy_block(ObjBlockInsertLinha.tb_blocks_in_file, block_linha + '.dwg'))
        edit_info_block(doc_linha, dict_material)
        insert_block_in_cad(doc1, doc_linha, linha_tipico_x, linha_tipico_y)
        linha_tipico_y += heigth_linha

    # Fecha e salva o típico
    doc1.SaveAs(merged_file)
    close_doc(doc1)

    return True, merged_file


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
    sleep(0.5)


def edit_info_block(doc_principal, dict_info: dict):
    """
    Funcao para editar a informacao dentro do bloco
    :param doc_principal: Documents.Open() bloco principal
    :param dict_info: dict() chaves e valores que se deseja encontrar dentro do DWG
    :return: None
    """
    sleep(1.7)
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
                            sleep(0.2)
    sleep(0.5)


def copy_block(path_block_to_copy, name_file):
    """
    Funcao para copiar um bloco para uma pasta temporaria
    :param path_block_to_copy: caminho do bloco que se deseja copiar
    :param name_file: nome do bloco que se deseja colar
    :return: caminho do bloco copiado.
    """
    temp_path = create_path()
    path_copy = temp_path + '\\' + name_file
    shutil.copy(path_block_to_copy, path_copy)

    return path_copy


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
    excel = pd.read_excel(xlsx_pdms, sheet_name=[0], usecols=columns_excel_tipicos_usable)
    df = pd.DataFrame(excel[0])
    df.rename(columns={column_excel_tipico_dist_l: key_tipico_L1,
                       column_excel_tipico_dist_h: key_tipico_H1,
                       column_excel_tipico_dim_entr_niveis: key_tipico_D,
                       column_excel_tipico_h2: key_tipico_H2,
                       column_excel_tipico_l2: key_tipico_L2,
                       column_excel_tipico_quant: key_tipico_quant,
                       column_excel_tipico_band_eletro: key_band_eletro}, inplace=True)

    # Agrupe os dados pela coluna 'TIPICO'
    grouped = df.groupby(column_excel_tipico_tipico)

    # Crie uma lista vazia para armazenar os resultados
    results = []
    if not debug:
        progress.set_progress(2, 3, 'Organizando dados do Excel')
    for name, group in grouped:
        list_gates = list()  # GATE
        list_L1 = list()  # DIST.L
        list_H1 = list()  # DIST.H
        list_H2 = list()  # H 2
        list_L2 = list()  # L 2
        list_D = list()  # DIM ENTRE NÍVEL
        list_quant = list()  # qtd total

        mapa = dict()
        first_tipico = 0
        list_niveis = set()
        tipo = str()
        for index, row in group.iterrows():
            tipo = row[column_excel_tipico_tipo]
            gate = row[column_excel_tipico_gate]
            if 'GATE_' in gate:
                first_tipico += 1
                list_gates.append(str(gate.replace('GATE_', "")))
                list_L1.append(str(row[key_tipico_L1]))
                list_L2.append(str(row[key_tipico_L2]))
                list_H1.append(str(row[key_tipico_H1]))
                list_H2.append(str(row[key_tipico_H2]))
                list_quant.append(str(row[key_tipico_quant]))
                list_D.append(str(row[key_tipico_D]))
            else:
                if first_tipico == 1:
                    if row[key_tipico_D] in list_niveis:
                        mapa[row[key_tipico_D]].append(row[key_band_eletro])
                    else:
                        mapa[int(row[key_tipico_D])] = list(row[key_band_eletro])

                    list_niveis.add(row[key_tipico_D])

        results.append({key_tipico_nome: name, key_tipico_area: tipo, key_tipico_L1: list_L1,
                       key_tipico_L2: list_L2, key_tipico_H1: list_H1, key_tipico_H2: list_H2,
                       key_tipico_gate: list_gates, key_tipico_quant: list_quant, key_tipico_mapa: mapa,
                       key_tipico_D: list_D})

    list_results = list()
    list_erros = list()
    if not debug:
        progress.set_progress(3, 3, 'Iniciando criação dos tipicos!!')
    for index, dict_mapa in enumerate(results):
        if not debug:
            progress.set_progress(index + 1, len(results), f'Tipico {index + 1}/{len(results)}')
        try:
            bool_result, path_or_result = gerar_tipico(num_os, dict_mapa, logo_dwg_path=logo_dwg)
        except:
            list_erros.append(f"{dict_mapa[key_tipico_nome]} houve um erro no CAD gerando o tipico")
            continue

        if bool_result:
            list_results.append(path_or_result)
        else:
            list_erros.append(path_or_result)
    path_to_copy = create_path()

    file_error = open(path_to_copy + '\\' + 'falha_de_tipicos.txt', 'w+')
    for error in list_erros:
        file_error.write(f'{error}\n')
    file_error.close()
    list_results.append(capa_dwg)
    copy_all_files_to_one_directory(list_results, path_to_copy)
    list_files_path_pasted = [os.path.join(path_to_copy, file_name) for file_name in os.listdir(path_to_copy)]
    if not debug:
        progress.set_progress(1, 1, 'Preenchendo cabeçalhos dos tipicos')
    path_files_attribs_insert = insert_datas_doc_in_dwgs(list_files_path_pasted, id_doc, 'num_doc', debug=True)
    return path_files_attribs_insert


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
