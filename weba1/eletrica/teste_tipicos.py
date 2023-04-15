import win32com.client
from time import sleep
from django.db.models import Q
import os
import pythoncom
from calc_cabos.models import TbBlocksTipicos


def get_coordinates_lines_suport(doc1, layer_name):
    # dicionário para armazenar as coordenadas das linhas
    dict_info_linhas = {}

    contador_linhas = 0
    for entity in doc1.ModelSpace:
        if entity.ObjectName == 'AcDbLine' and entity.Layer == layer_name:
            # obtém as coordenadas da linha
            x_inicial = entity.StartPoint[0]
            y_inicial = entity.StartPoint[1]
            x_final = entity.EndPoint[0]

            # adiciona as coordenadas iniciais da linha ao dicionário e o tamanho da linha
            dict_info_linhas[contador_linhas] = [x_inicial, y_inicial, x_final - x_inicial]
            contador_linhas += 1

    return dict_info_linhas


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
    path_blocks = r"C:\Users\vinicius.santos.A1\Desktop\Tipicos\Blocos"
    file1 = r"C:\Users\vinicius.santos.A1\Desktop\Tipicos\modelo.dwg"
    # file2 = r"C:\Users\vinicius.santos.A1\Desktop\Tipicos\Blocos\Bandeja_P.dwg"
    merged_file = r"C:\Users\vinicius.santos.A1\Desktop\Tipicos\mergeado.dwg"

    # Inicializando o AutoCAD
    acad = win32com.client.Dispatch("AutoCAD.Application.24.2", pythoncom.CoInitialize())
    # acad = win32com.client.Dispatch("AutoCAD.Application.20.1", pythoncom.CoInitialize())
    acad.Visible = True

    # Abrindo o arquivo "file1.dwg"
    doc1 = acad.Documents.Open(file1)

    # dicionário para armazenar a qunatidade de bandejas por suporte
    list_qtd_bdj = {'B': [1, 2, 1]}

    dict_bandejas = {f'{i.tb_block_tip_desc}.dwg': [i.tb_block_tip_width, i.tb_block_tip_ref] for i in
                     TbBlocksTipicos.objects.filter(Q(tb_block_tip_desc__startswith=f'{list(list_qtd_bdj.keys())[0]}'))}

    # Define o nome da layer de suporte
    layer_lines = "suport_stdr"

    # Percorre todas as entidades do desenho referente a layer_lines
    dict_info_linhas = get_coordinates_lines_suport(doc1, layer_lines)

    list_circles_existing = get_circles_existing(doc1)

    for i, qtd_bandejas in enumerate(list(list_qtd_bdj.values())[0]):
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