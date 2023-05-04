import win32com.client
from time import sleep
from django.db.models import Q
from .models import *
from .defines import *
import pythoncom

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


def teste_tipico():
    #path_blocks = r"C:\Users\doglas.anjos\Desktop\VVS\Blocos"
    file1 = r"C:\Users\doglas.anjos\Desktop\VVS\modelo.dwg"
    # file2 = r"C:\Users\vinicius.santos.A1\Desktop\Tipicos\Blocos\Bandeja_P.dwg"
    merged_file = r"C:\Users\doglas.anjos\Desktop\VVS\mergeado.dwg"

    # Inicializando o AutoCAD
    acad = win32com.client.Dispatch("AutoCAD.Application.24.2", pythoncom.CoInitialize())
    #acad = win32com.client.Dispatch("AutoCAD.Application.20.1", pythoncom.CoInitialize())
    acad.Visible = True
    # Abrindo o arquivo "file1.dwg"
    doc1 = acad.Documents.Open(file1)
    sleep(5.0)
    # dicionário para armazenar a qunatidade de bandejas por suporte
    dict_band_eletr = {1: ['B'], 2: ['B', 'E', 'E'], 3: ['E']}
    dict_band_eletr_aux = {}
    is_band_insert = False  # variavel de controle que informa se a bandeja ja foi inserida pelo menos 1 vez
    is_elet_insert = False  # variavel de controle que informa se a eletrocalha ja foi inserida pelo menos 1 vez
    space_betwen_elet_ban = 5
    list_qtd_bdj = {'B': [1, 2, 1]}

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
    is_band_insert = False
    is_elet_insert = False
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


                    ref_circle_x, ref_circle_y = obj_eletr_band.tb_block_tip_be_first_blk_x + 3, obj_eletr_band.tb_block_tip_be_first_blk_y  # esse 3 virá da tela de inserção de tipicos
                    ref_circle_x = ref_circle_x + coordenada_suport_x
                    ref_circle_y = ref_circle_y + coordenada_suport_y

                    # Abre o documento contendo o bloco circulo
                    obj_block_inser = TbBlocksTipicosInsercao.objects.filter(tb_blocks_in_bloco='INDICADOR')
                    if obj_block_inser.exists():
                        obj_block_inser = obj_block_inser[first_element_queryset]
                    else:
                        return "Não há um bloco de inserção cadastrado"
                    doc3 = acad.Documents.Open(obj_block_inser.tb_blocks_in_file)

                    # Obtém o raio do círculo e subtrai do eixo y
                    # circle_radius = next(entity.Radius for entity in doc3.ModelSpace if entity.ObjectName == 'AcDbCircle')
                    # ref_circle_y = ref_circle_y - circle_radius
                    # for entity in doc3.ModelSpace:
                    #     name = entity.EntityName
                    #     if name == 'AcDbAttributeDefinition':
                    #         if entity.TagString == 'N':
                    #             entity.TextString = 2
                    #         if entity.TagString == 'COD_A1MAT':
                    #             entity.TextString = 'A134FBC'

                    try_copy_block(doc3)
                    # try:
                        # ms = doc3.ModelSpace
                        # Seleciona Entidade do círculo e texto N
                        # list_entity_circle = [entity for entity in doc3.ModelSpace if
                        #                       entity.EntityName == 'AcDbCircle' or entity.TagString == 'N']
                        # selection = doc3.SelectionSets.Add("MySelectionSet")
                        # selection.SelectOnScreen()
                        # doc3.CopyObjects(doc3.GetSelectionSet(), None)
                        # doc1.ModelSpace.PasteSpecial(ref_circle_x, ref_circle_y, False)
                        # Cria uma seleção com as entidades selecionadas
                        # selection = doc3.SelectionSets
                        # selection.Add("minha_selecao")

                        # Gerar número diferente de list_circles_existing
                        # for i in range(1, 2):  # Gera range de círculos a partir de 1 até q quantidade de itens
                        #     for desc in list_entity_circle:
                        #         if hasattr(desc, "TagString"):  # Verifica se contém entidade correnpondente
                        #             if str(i) not in list_circles_existing:  # Verifica se ela não existe
                        #                 desc.TagString = str(i)  # Altera o conteúdo com base no novo número
                        # selection.Add(list_entity_circle[0])
                        # for entity in list_entity_circle:
                        #     selection.Add(entity)

                        # Copia as entidades selecionadas para a área de transferência
                        # selection.Copy()

                    # finally:
                        # Fecha o documento
                        # doc3.Close(False)

                        # Remove a seleção
                        # doc3.SelectionSets.Item("minha_selecao").Delete()
                        # sleep(500/1000)

                    # Cola o bloco de bandeja no modelo com as coordenadas
                    doc1.SendCommand(f'_pasteclip\n{ref_circle_x},{ref_circle_y}\n')
                    sleep(500/1000)


                # Abre o documento contendo o bloco
                doc2 = acad.Documents.Open(obj_eletr_band.tb_block_tip_be_path_dwg)

                # Copia desenho do documento 2 - Bandeja
                try_copy_block(doc2)

                # Cola o bloco de bandeja no modelo com as coordenadas
                doc1.SendCommand(f'_pasteclip\n{coordenada_suport_x},{coordenada_suport_y}\n')
                # sleep(10)
                len_band_elet_prev = obj_eletr_band.tb_block_tip_be_width

        except Exception as e:
            print(f"Erro ao executar loop ({0}): {e}")
    # Fecha e salva o típico
    doc1.SaveAs(merged_file)
    doc1.Close()

    print('antedegremon')