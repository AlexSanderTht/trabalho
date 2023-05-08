import win32com.client
from time import sleep
from django.db.models import Q
from materials.models import *
from .models import *
from .defines import *
import pythoncom
from a1hub.utils import create_path
import shutil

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

            # adiciona as coordenadas iniciais da linha ao dicionário e o tamanho da linha
            list_info_linhas.append([x_inicial, y_inicial, x_final - x_inicial])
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
    # Lista para armazenar as referências encontradas
    list_numbers = [entity.GetAttributes()[0].TextString
                    for entity in doc1.ModelSpace
                    if entity.Layer == 'SIMBOLOGIA COMUM']
    return list_numbers


def try_copy_block(doc):
    """ Função necessária para copiar todo o desenho. """
    try:
        # Seleciona todo o desenho
        doc.SendCommand('_AI_SELALL\n')
        # Copia o bloco para o clipboard
        doc.SendCommand('_copyclip\n')
        sleep(500 / 1000)
    finally:
        # Fecha o documento
        doc.Close()
        sleep(500 / 1000)


def teste_tipico(ObjOs: TbOsProjeto, tipico):
    merged_file = r"C:\Users\ramon.peretti\Desktop\VVS\mergeado.dwg"
    ObjTemplate = TbGtTemplates.objects.filter(tb_gt_tem_tipico=tipico)
    # Inicializando o AutoCAD
    # acad = win32com.client.Dispatch("AutoCAD.Application.24.2", pythoncom.CoInitialize())
    acad = win32com.client.Dispatch("AutoCAD.Application.20.1", pythoncom.CoInitialize())
    acad.Visible = True
    excluded_list_of_numbers = list()
    # Abrindo o arquivo "file1.dwg"
    doc1 = acad.Documents.Open(copy_block(ObjTemplate.tb_gt_tem_file, f'{ObjTemplate.tb_gt_tem_tipico}.dwg'))
    sleep(5.0)
    # dicionário para armazenar a qunatidade de bandejas por suporte
    dict_band_eletr = {1: ['B'], 2: ['B', 'E', 'E'], 3: ['E']}
    dict_band_eletr_aux = {}
    is_band_insert = False  # variavel de controle que informa se a bandeja ja foi inserida pelo menos 1 vez
    is_elet_insert = False  # variavel de controle que informa se a eletrocalha ja foi inserida pelo menos 1 vez
    space_betwen_elet_ban = 5

    list_bandejas_fist = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_bandeja, tb_block_tip_be_first_blk=first_block).order_by('-tb_block_tip_be_width')
    list_bandejas = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_bandeja, tb_block_tip_be_first_blk=not_first_block).order_by('-tb_block_tip_be_width')
    list_eletrocalha_fist = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_eletrocalha, tb_block_tip_be_first_blk=first_block).order_by('-tb_block_tip_be_width')
    list_eletrocalha = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_eletrocalha, tb_block_tip_be_first_blk=not_first_block).order_by('-tb_block_tip_be_width')
    # Define o nome da layer de suporte
    layer_lines = "suport_stdr"

    # Percorre todas as entidades do desenho referente a layer_lines
    dict_info_linhas = get_coordinates_lines_suport(doc1, layer_lines, len(dict_band_eletr.keys()))
    # position 0: posicao de x onde comeca linha que tem que inserir
    # position 1: posicao de y onde comeca linha que tem que inserir
    # position 2: comprimento da linha que representa o sup
    qnt_circles_band = 4
    qnt_circles_ele = 3
    position_x_linha = 25
    position_y_linha = 14
    qnt_linhas = 3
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
                    return "Houve um problema na geração desse tipico, bandejas/eletrocalhas são maiores que o espaço no suporte"

                if count_band > count_elet:
                    count_elet += 1
                else:
                    count_band += 1

    if not dict_info_linhas:
        doc1.Close()
        return "Houve um problema na geração desse tipico"

    list_circles_existing = get_circles_existing(doc1)
    excluded_list_of_numbers.extend([int(i) for i in list_circles_existing])
    search_items_in_template = TbGtTemplatesItems.objects.filter(tb_gt_tem_i_id_file=ObjTemplate)
    dict_items_rodape = {}
    # for ObjItemTemplate in search_items_in_template:
    #     if ObjItemTemplate.tb_gt_tem_i_sus == 'code':
    #         ObjMaterial = TbMaterial.objects.get(material_code=ObjItemTemplate.tb_gt_tem_i_code)
    #         dict_items_rodape[ObjItemTemplate.tb_gt_tem_i_num] = {
    #             'coda1': ObjItemTemplate.tb_gt_tem_i_code,
    #             'desc': ObjMaterial.material_long_desc,
    #             'qnt': 1,
    #             'unid': ObjItemTemplate.material_unit
    #         }
    #     else:
    #         search_material_in_os = ''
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

                    # Abre o documento contendo o bloco circulo
                    obj_block_inser = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco=block_indicador)
                    if obj_block_inser.exists():
                        obj_block_inser = obj_block_inser[first_element_queryset]
                    else:
                        return "Não há um bloco de inserção cadastrado"

                    if obj_block_inser.tb_blocks_in_largura:
                        qnt_use = qnt_circles_band if obj_eletr_band.tb_block_tip_be_type == bloco_bandeja else qnt_circles_ele
                        ref_circle_x, ref_circle_y = (obj_eletr_band.tb_block_tip_be_first_blk_x) , obj_eletr_band.tb_block_tip_be_first_blk_y - (obj_block_inser.tb_blocks_in_altura/2) # esse 3 virá da tela de inserção de tipicos
                        ref_circle_x = ref_circle_x + coordenada_suport_x
                        ref_circle_y = ref_circle_y + coordenada_suport_y
                        for num_circle in range(1, qnt_use + 1):
                            doc3 = acad.Documents.Open(copy_block(obj_block_inser.tb_blocks_in_file, block_indicador + '.dwg'))
                            sleep(3)
                            number_of_insert_circle = count_sequential_numbers_not_in_list(excluded_list_of_numbers)
                            excluded_list_of_numbers.append(number_of_insert_circle)
                            edit_info_block(doc3, {block_indicador_value: number_of_insert_circle})
                            insert_block_in_cad(doc1, doc3, ref_circle_x, ref_circle_y)
                            ref_circle_x += obj_block_inser.tb_blocks_in_largura
                    else:
                        return "Para posicionar o indicador precisamos das suas medidas"

                # Abre o documento contendo o bloco
                doc2 = acad.Documents.Open(copy_block(obj_eletr_band.tb_block_tip_be_path_dwg, bloco_bandeja + '.dwg'))

                insert_block_in_cad(doc1, doc2, coordenada_suport_x, coordenada_suport_y)
                len_band_elet_prev = obj_eletr_band.tb_block_tip_be_width

        except Exception as e:
            print(f"Erro ao executar loop ({0}): {e}")
    search_block_linha_insert = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco='LINHA')
    if not search_block_linha_insert:
        return 'Não temos nenhum bloco de linhas cadastrado'
    ObjBlockInsertLinha = search_block_linha_insert[first_element_queryset]
    if ObjBlockInsertLinha.tb_blocks_in_altura:
        for num_linhas in range(1, qnt_linhas + 1):
            doc_linha = acad.Documents.Open(ObjBlockInsertLinha.tb_blocks_in_file)
            try_copy_block(doc_linha)
            doc1.SendCommand(f'_pasteclip\n{position_x_linha},{position_y_linha}\n')
            position_y_linha += ObjBlockInsertLinha.tb_blocks_in_altura + 1.5
            sleep(500 / 1000)
    else:
        return 'Preencha a altura do bloco de LINHA'
    # Fecha e salva o típico
    doc1.SaveAs(merged_file)
    doc1.Close()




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
    sleep(3)


def edit_info_block(doc_principal, dict_info: dict):
    """
    Funcao para editar a informacao dentro do bloco
    :param doc_principal: Documents.Open() bloco principal
    :param dict_info: dict() chaves e valores que se deseja encontrar dentro do DWG
    :return: None
    """
    entry = doc_principal.ModelSpace
    for key, value in dict_info.items():
        for entity in entry:
            name = entity.EntityName
            if name == 'AcDbBlockReference':
                HasAttributes = entity.HasAttributes
                if HasAttributes:
                    attribs = entity.GetAttributes()
                    for attrib in attribs:
                        if attrib.TagString == key:
                            attrib.TextString = value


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

