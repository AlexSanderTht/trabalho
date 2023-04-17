import win32com.client
from time import sleep
from django.db.models import Q
from .models import *
from .defines import *
import pythoncom

x_position = 0
y_position = 1
x_length = 2

def take_y_position(elem):
    return elem[y_position]


def get_coordinates_lines_suport(doc1, layer_name, quant_suports):
    # dicionário para armazenar as coordenadas das linhas

    list_info_linhas = []
    list_of_y = []
    set_of_y = set()
    for entity in doc1.ModelSpace:
        if entity.ObjectName == 'AcDbLine' and entity.Layer == layer_name:
            # obtém as coordenadas da linha
            x_inicial = entity.StartPoint[x_position]
            y_inicial = entity.StartPoint[y_position]
            x_final = entity.EndPoint[x_position]

            # adiciona as coordenadas iniciais da linha ao dicionário e o tamanho da linha
            list_info_linhas.append([x_inicial, y_inicial, x_final - x_inicial])
            set_of_y.add(y_inicial)
    list_info_linhas.sort(key=take_y_position, reverse=True) # ordena a lista de suportes do mais acima até o mais abaixo
    list_of_y = list(set_of_y)
    list_of_y.sort(reverse=True)
    dict_info_linhas_aux = {}

    if quant_suports == len(list_info_linhas): # caso onde número de suportes recebidos no paramentro da função é igual ao número de linhas
        for index, list_sup in enumerate(list_info_linhas):
            dict_info_linhas_aux[index] = list_sup
    else:
        if quant_suports == len(list_of_y):# caso onde número de suportes recebidos no paramentro da função é igual ao número de posições Y, aqui temos 2 ou mais suportes por altura
            for index, value in enumerate(list_of_y):
                list_aux = list()
                for list_sup in list_info_linhas:
                    if list_sup[y_position] == value:
                        list_aux.append(list_sup)
                dict_info_linhas_aux[index] = list_aux
        else: # Caso onde há um problema pois número de suportes esperados é diferente do que está dentro do template tipico
            return None

    return dict_info_linhas_aux


def get_circles_existing(doc1):
    # Lista para armazenar as referências encontradas
    list_numbers = [entity.GetAttributes()[0].TextString
                    for entity in doc1.ModelSpace
                    if entity.Layer == 'SIMBOLOGIA COMUM']
    return list_numbers


def get_center_of_bandeja(qtd_bandejas, dict_info_linhas):
    """ Pega o último item da lista que corresponde ao tamanho da linha e divide pela quantidade. """
    last_item = dict_info_linhas[0][-1]
    return last_item / qtd_bandejas


def get_valor_bandeja_proxima(center_bandeja, dict_bandejas):
    """ Pega o valor da bandeja maior que zero. """
    valores = [i[0] for i in dict_bandejas.values() if center_bandeja - i[0] > 0]
    return max(valores)


def get_nome_bandeja(valor_bandeja_proxima, dict_bandejas, j):
    key = next(
        key for key, value in dict_bandejas.items() if value[0] == valor_bandeja_proxima and value[-1] == str(j))
    return key


def get_circle_reference(nome_bandeja):
    list_ref = [(i.tb_block_tip_x, i.tb_block_tip_y) for i in
     TbBlocksTipicos.objects.filter(Q(tb_block_tip_desc__startswith=nome_bandeja.split('.')[0]))][0]
    return list_ref[0], list_ref[1]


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
    # acad = win32com.client.Dispatch("AutoCAD.Application.20.1", pythoncom.CoInitialize())
    acad.Visible = True

    # Abrindo o arquivo "file1.dwg"
    doc1 = acad.Documents.Open(file1)

    # dicionário para armazenar a qunatidade de bandejas por suporte
    dict_band_eletr = {1: ['E', 'B'], 2: ['B', 'E', 'E'], 3: ['B']}
    dict_band_eletr_aux = {}
    is_band_insert = False  # variavel de controle que informa se a bandeja ja foi inserida pelo menos 1 vez
    is_elet_insert = False  # variavel de controle que informa se a eletrocalha ja foi inserida pelo menos 1 vez
    space_betwen_elet_ban = 5
    list_qtd_bdj = {'B': [1, 2, 1]}

    list_bandejas_fist = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_bandeja, tb_block_tip_be_first_blk=first_block)
    list_bandejas = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_bandeja, tb_block_tip_be_first_blk=not_first_block)
    list_eletrocalha_fist = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_eletrocalha, tb_block_tip_be_first_blk=first_block)
    list_eletrocalha = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_type=bloco_eletrocalha, tb_block_tip_be_first_blk=not_first_block)
    # Define o nome da layer de suporte
    layer_lines = "suport_stdr"

    for key, values in dict_band_eletr.items():
        dict_band_eletr_aux[key] = list()
        for valu in values:
            if valu == 'B':
                if not is_band_insert:
                    dict_band_eletr_aux[key].append(list_bandejas_fist)
                    is_band_insert = True
                else:
                    dict_band_eletr_aux[key].append(list_bandejas)
            if valu == 'E':
                if not is_elet_insert:
                    dict_band_eletr_aux[key].append(list_eletrocalha_fist)
                    is_elet_insert = True
                else:
                    dict_band_eletr_aux[key].append(list_eletrocalha_fist)

    # Percorre todas as entidades do desenho referente a layer_lines
    dict_info_linhas = get_coordinates_lines_suport(doc1, layer_lines, len(dict_band_eletr.keys()))

    for key, values in dict_info_linhas.items():
        x_len = dict_info_linhas[key][x_length]
        count_band = 0
        count_elet = 0
        quant_band_elet = 0
        # for valu in values:
        #     if valu == 'B':
        #         if not is_band_insert:
        #             dict_band_eletr_aux[key].append(list_bandejas_fist)
        #             is_band_insert = True
        #         else:
        #             dict_band_eletr_aux[key].append(list_bandejas)
        #     if valu == 'E':
        #         if not is_elet_insert:
        #             dict_band_eletr_aux[key].append(list_eletrocalha_fist)
        #             is_elet_insert = True
        #         else:
        #             dict_band_eletr_aux[key].append(list_eletrocalha_fist)
        while(True):




        print("oi")

    if not dict_info_linhas:
        doc1.Close()
        return "Houve um problema na geração desse tipico"

    list_circles_existing = get_circles_existing(doc1)

    for flor_of_band_elet in dict_band_eletr.keys():
        try:
            # Pega o centro da bandeja
            centro_bandeja = get_center_of_bandeja(qtd_bandejas, dict_info_linhas)

            # Percorre a quantidade de bandejas para pegar as coordenadas
            for j in range(qtd_bandejas):
                if i in dict_info_linhas:
                    # Verifica qual a Bandeja/Eletrocalha compatível
                    valor_bandeja_proxima = get_valor_bandeja_proxima(centro_bandeja, dict_bandejas)

                    # Pega a metade do resto da Bandeja/Eletrocalha
                    resto = (centro_bandeja - valor_bandeja_proxima)

                    # Soma o centro da bandeja conforme o loop index do loop
                    coordenada_start_block = dict_info_linhas[i][0] + (resto / 2) + centro_bandeja * j
                    coordenada_end_block = dict_info_linhas[i][1] - 0.375  # Subtrai altura a partir de 0 do eixo X

                    if i == 0:
                        # Pega a chave referente ao nome do bloco
                        nome_bandeja = get_nome_bandeja(valor_bandeja_proxima, dict_bandejas, 1)
                        ref_circle_x, ref_circle_y = get_circle_reference(nome_bandeja)
                        ref_circle_x = ref_circle_x + coordenada_start_block
                        ref_circle_y = ref_circle_y + dict_info_linhas[i][1]

                        # Abre o documento contendo o bloco circulo
                        doc3 = acad.Documents.Open(r"C:\Users\vinicius.santos.A1\Desktop\Tipicos\Indicador.dwg")

                        # Obtém o raio do círculo e subtrai do eixo y
                        circle_radius = next(entity.Radius for entity in doc3.ModelSpace if entity.ObjectName == 'AcDbCircle')
                        ref_circle_y = ref_circle_y - circle_radius

                        try:
                            # Seleciona Entidade do círculo e texto N
                            list_entity_circle = [entity for entity in doc3.ModelSpace if
                                                  entity.EntityName == 'AcDbCircle' or entity.TagString == 'N']

                            # Cria uma seleção com as entidades selecionadas
                            selection = doc3.SelectionSets.Add("minha_selecao")

                            # Gerar número diferente de list_circles_existing
                            for i in range(1, 2):  # Gera range de círculos a partir de 1 até q quantidade de itens
                                for desc in list_entity_circle:
                                    if hasattr(desc, "TagString"):  # Verifica se contém entidade correnpondente
                                        if str(i) not in list_circles_existing:  # Verifica se ela não existe
                                            desc.TagString = str(i)  # Altera o conteúdo com base no novo número

                            for entity in list_entity_circle:
                                selection.Add(entity)

                            # Copia as entidades selecionadas para a área de transferência
                            selection.Copy()

                        finally:
                            # Fecha o documento
                            doc3.Close(False)

                            # Remove a seleção
                            doc3.SelectionSets.Item("minha_selecao").Delete()
                            sleep(500 / 1000)

                        # Cola o bloco de bandeja no modelo com as coordenadas
                        doc1.SendCommand(f'_pasteclip\n{ref_circle_x},{ref_circle_y}\n')
                        sleep(500 / 1000)
                    else:
                        # Pega a chave referente ao nome do bloco
                        nome_bandeja = get_nome_bandeja(valor_bandeja_proxima, dict_bandejas, 0)

                    # Abre o documento contendo o bloco
                    doc2 = acad.Documents.Open(f"{path_blocks}\\{nome_bandeja}")

                    # Copia desenho do documento 2 - Bandeja
                    try_copy_block(doc2)

                    # Cola o bloco de bandeja no modelo com as coordenadas
                    doc1.SendCommand(f'_pasteclip\n{coordenada_start_block},{coordenada_end_block}\n')
                    sleep(500 / 1000)

        except Exception as e:
            print(f"Erro ao executar loop ({i}): {e}")
    # Fecha e salva o típico
    doc1.SaveAs(merged_file)
    doc1.Close()

    print('antedegremon')