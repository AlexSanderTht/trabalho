import datetime

import win32com.client
import pandas as pd
import pythoncom
from openpyxl import load_workbook
from a1hub.utils import create_path, zip_path
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep


def funcao_find_licence_CAD():
    lista_applicatiom = ['AutoCAD.Application.20.1', 'AutoCAD.Application.18.2', 'AutoCAD.Application.17.1']
    for i in lista_applicatiom:
        try:
            win = win32com.client.Dispatch(i, pythoncom.CoInitialize())
            win.Visible = True
            return win
        except:
            continue
    raise Exception("Error Licence!, licence not found")


@shared_task(bind=True, name='eletrica.tipicos.percorre_dwg')
def percorre_dwg(self, file_dwg, file_xlsx, num_linha, num_coluna_cod_a1, num_coluna_desc, num_coluna_unidade,
                 num_coluna_rev0, num_coluna_total, debug=True):
    """
    Esta função tem por objetivo as seguintes etapas:
    - Ler o arquivo AutoCAD (.dwg) com a lib win32com.client;
    - Encontrar os materiais listados na parte inferior da folha;
    - Appendar os itens em um dataframe para posteriormente preencher o modelo Microsoft Excel.
    """
    hour_now = datetime.datetime.now()
    tmp = create_path()  # cria pasta temporaria
    file = open(tmp + r'\report_erros.txt', 'w+')
    file.close()
    if not debug:
        progress = ProgressRecorder(percorre_dwg)
        progress.set_progress(1, 4, 'Abrindo AutoCAD ')
    acad = funcao_find_licence_CAD()
    all_datas = {}
    multiplicador_quant = []  # Lista com os valores de QUANT para pegar o multiplicador
    lista_df = []  # Lista com os DataFrames
    list_erros = []
    soma_quant_coda1 = pd.DataFrame({})
    # Abre o arquivo .dwg, percorre as entidades e, caso tenha bloco, pega os atributos dele e joga para o dicionário
    for index, arquivo in enumerate(file_dwg):
        if not debug:
            progress.set_progress(2, 4, 'Percorrendo arquivos - ' + str(index) + ' de ' + str(len(file_dwg)))
        try:
            acadModel = acad.Documents.Open(arquivo).ModelSpace  # Abre o Modelspace do .dwg
            # Cria chave para buscar o item pelo número dele e pega o TextString
            for entity in acadModel:
                name = entity.EntityName
                if name == 'AcDbBlockReference':
                    HasAttributes = entity.HasAttributes
                    if HasAttributes:
                        key = None
                        for attrib in entity.GetAttributes():
                            if attrib.TagString == 'QUANT':
                                mult = attrib.TextString
                                multiplicador_quant.append(mult)  # Joga os valores de QUANT para a lista
                            if attrib.TagString == 'ITEM':
                                all_datas[attrib.TagString + attrib.TextString] = {}
                                key = attrib.TagString + attrib.TextString
                            if key:
                                all_datas[key][attrib.TagString] = attrib.TextString


            # Cria o DataFrame
            estrutura_df = {'ITEM': [], 'CODA1': [], 'DESCRICAO': [], 'UNID': [], 'QUANT': [], 'TOTAL': []}

            # Preenche o DataFrame
            for key in all_datas:
                estrutura_df['ITEM'].append(all_datas[key]['ITEM'])
                estrutura_df['CODA1'].append(all_datas[key]['CODA1'])
                estrutura_df['DESCRICAO'].append(all_datas[key]['DESCRICAO'])
                estrutura_df['UNID'].append(all_datas[key]['UNID'])
                estrutura_df['QUANT'].append(int(all_datas[key]['QUANT']))
            for result in estrutura_df['QUANT']:
                multiplicador = int(multiplicador_quant[0])  # Cria o multiplicador
                total = multiplicador * result
                estrutura_df['TOTAL'].append(total)

            df = pd.DataFrame(estrutura_df)
            lista_df.append(df)
            lista_todos_df = pd.concat(lista_df)
            soma_quant_coda1 = lista_todos_df.groupby(['CODA1', 'DESCRICAO', 'UNID'])[
                ['QUANT', 'TOTAL']].sum().reset_index()
            multiplicador_quant.clear()  # limpa a lista para pegar os valores do próximo arquivo
            acad.ActiveDocument.close()  # Fecha o arquivo que foi aberto

        except:
            list_erros.append(arquivo.split('\\')[-1] + ' materiais não encontrados.')  # Pega o nome do arquivo
            acad.ActiveDocument.close()  # Fecha o arquivo que foi aberto
            #acad.Quit()  # Fecha os arquivos que foram abertos

    if not debug:
        progress = ProgressRecorder(percorre_dwg)
        progress.set_progress(3, 4, 'Preenchendo Excel')
    workbook = load_workbook(file_xlsx)
    sheet = workbook.active
    for index, row in soma_quant_coda1.iterrows():
        row_excel = index + num_linha
        sheet.cell(row=row_excel, column=num_coluna_cod_a1, value=row['CODA1'])
        sheet.cell(row=row_excel, column=num_coluna_desc, value=row['DESCRICAO'])
        sheet.cell(row=row_excel, column=num_coluna_unidade, value=row['UNID'])
        sheet.cell(row=row_excel, column=num_coluna_rev0, value=row['QUANT'])
        sheet.cell(row=row_excel, column=num_coluna_total, value=row['TOTAL'])
    workbook.save(tmp + r'\lista de tipicos.xlsx')
    workbook.close()

    f = open(tmp + r'\report_erros.txt', 'a')
    list_file = [i for i in list_erros]  # apenda lista de erros
    for i in list_file:
        f.write(i + '\n')
    f.close()
    acad.Quit()
    # Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file
