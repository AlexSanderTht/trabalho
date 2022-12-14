import datetime
from .defines import *
import win32com.client
import pandas as pd
import pythoncom
from openpyxl import load_workbook
from a1hub.utils import create_path, zip_path
from pyodbc import connect
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep
from weba1.settings import host_intra, password_intra, user_intra
from openpyxl.styles import Border, Alignment, Side, Font


class CadControl:
    def __init__(self):
        lista_applicatiom = [ver_cad_2016, ver_cad_2008, ver_cad_2012]
        error = True
        for i in lista_applicatiom:
            try:
                win = win32com.client.Dispatch(i, pythoncom.CoInitialize())
                win.Visible = True
                self.versao_cad = i
                self.win32 = win
                error = False
                break
            except:
                continue
        if error:
            raise Exception("Error Licence!, licence not found")

    def close(self):
        if self.versao_cad == ver_cad_2008:
            self.win32.ActiveDocument.close()
        else:
            self.win32.ActiveDocument.Close()
        sleep(1)

    def modelspace(self, file_path):
        acadModel = self.win32.Documents.Open(file_path)  # Abre o Modelspace do .dwg
        sleep(3)
        return acadModel.ModelSpace

    def quit(self):
        self.win32.Quit()



@shared_task(bind=True, name='eletrica.tipicos.percorre_dwg')
def percorre_dwg(self, file_dwg, file_xlsx, check_sapino, check_fabricante, debug=False):
    """
    Esta função tem por objetivo as seguintes etapas:
    - Ler o arquivo AutoCAD (.dwg) com a lib win32com.client;
    - Encontrar os materiais listados na parte inferior da folha;
    - Appendar os itens em um dataframe para posteriormente preencher o modelo Microsoft Excel.
    """

    tmp = create_path()  # cria pasta temporaria
    file = open(tmp + r'\report_erros.txt', 'w+')
    file.close()
    if not debug:
        progress = ProgressRecorder(percorre_dwg)
        progress.set_progress(1, 4, 'Abrindo AutoCAD ')
    acad_obj = CadControl()
    all_datas = {}
    multiplicador_quant = []  # Lista com os valores de QUANT para pegar o multiplicador
    lista_df = []  # Lista com os DataFrames
    list_erros = []
    soma_quant_coda1 = pd.DataFrame({})
    # Abre o arquivo .dwg, percorre as entidades e, caso tenha bloco, pega os atributos dele e joga para o dicionário
    cad_problem_open_file = False
    for index, arquivo in enumerate(file_dwg):
        if not debug:
            progress.set_progress(2, 4, 'Percorrendo arquivos - ' + str(index) + ' de ' + str(len(file_dwg)))
        try:
            acadModel = acad_obj.modelspace(arquivo)

            # Cria chave para buscar o item pelo número dele e pega o TextString
            for entity in acadModel:
                name = entity.EntityName
                if name == 'AcDbBlockReference':
                    HasAttributes = entity.HasAttributes
                    if HasAttributes:
                        key = None

                        list_valid_block = [True if attrib.TagString in list_itens_block_tipico else False
                                            for attrib in entity.GetAttributes()]
                        block_tipico_is_valid = True
                        for i in list_valid_block:
                            if not i:
                                block_tipico_is_valid = False

                        list_valid_block_ext = [True if attrib.TagString in list_itens_block_externo_tipico else False
                                                for attrib in entity.GetAttributes()]

                        block_externo_is_valid = True
                        for i in list_valid_block_ext:
                            if not i:
                                block_externo_is_valid = False

                        if block_tipico_is_valid:
                            for attrib in entity.GetAttributes():
                                if attrib.TagString == 'ITEM':
                                    all_datas[attrib.TagString + attrib.TextString] = {}
                                    key = attrib.TagString + attrib.TextString
                                    break

                            for attrib in entity.GetAttributes():
                                if attrib.TagString == name_block_tipico_coda1:
                                    if return_data_field_in_tb_material('material_id', attrib.TextString) == '-':
                                        raise 'Codigo invalido então tipico morre'
                                all_datas[key][attrib.TagString] = attrib.TextString

                        if block_externo_is_valid:
                            for attrib in entity.GetAttributes():
                                if attrib.TagString == 'QUANT':
                                    mult = attrib.TextString
                                    multiplicador_quant.append(mult)  # Joga os valores de QUANT para a lista
                                    break

            # Cria o DataFrame
            estrutura_df = {key_item_estrutura_df: [], key_coda1_estrutura_df: [], key_desc_estrutura_df: [],
                            key_unid_estrutura_df: [], key_quant_estrutura_df: [], key_total_estrutura_df: [],
                            key_cod_cliente_estrutura_df: [], 'NOME_TIPICO': []}
            # Preenche o DataFrame
            for key in all_datas:
                value_cod_cliente = return_data_field_in_tb_material('material_extra_1', all_datas[key]['CODA1']) if check_sapino else '-'
                desc = return_data_field_in_tb_material('material_long_desc', all_datas[key]['CODA1'])
                if check_fabricante:
                    desc += f" {return_data_field_in_tb_material('material_supplier', all_datas[key]['CODA1'])}"
                estrutura_df[key_cod_cliente_estrutura_df].append(value_cod_cliente)
                estrutura_df[key_item_estrutura_df].append(all_datas[key][key_item_estrutura_df])
                estrutura_df[key_coda1_estrutura_df].append(all_datas[key][key_coda1_estrutura_df])
                estrutura_df[key_desc_estrutura_df].append(desc)
                estrutura_df[key_unid_estrutura_df].append(all_datas[key][key_unid_estrutura_df])
                estrutura_df[key_quant_estrutura_df].append(float(str(all_datas[key][key_quant_estrutura_df]).replace(",", '.').replace('-', '0')))
                estrutura_df['NOME_TIPICO'].append(arquivo)
            for index, result in enumerate(estrutura_df[key_quant_estrutura_df]):
                multiplicador = float(str(multiplicador_quant[0]).replace(",", "."))  # Cria o multiplicador
                total = multiplicador * result
                estrutura_df[key_total_estrutura_df].append(total)
            df = pd.DataFrame(estrutura_df)
            lista_df.append(df)
            lista_todos_df = pd.concat(lista_df)
            soma_quant_coda1 = lista_todos_df.groupby([key_coda1_estrutura_df, key_desc_estrutura_df,
                                                       key_unid_estrutura_df, key_cod_cliente_estrutura_df])[
                [key_total_estrutura_df]].sum().reset_index()
            multiplicador_quant.clear()  # limpa a lista para pegar os valores do próximo arquivo
            all_datas = {}
        except:
            list_erros.append(arquivo.split('\\')[-1] + ' materiais não encontrados.')  # Pega o nome do arquivo
            cad_problem_open_file = True
        if not cad_problem_open_file:
            acad_obj.close()

    acad_obj.quit()
    if not debug:
        progress = ProgressRecorder(percorre_dwg)
        progress.set_progress(3, 4, 'Preenchendo Excel')
    workbook = load_workbook(file_xlsx)
    sheet = workbook.active
    for index, row in soma_quant_coda1.iterrows():
        row_excel = index + line_start_tipicos
        sheet.row_dimensions[row_excel].height = 30
        border_format = Border(top=Side(style="thin"),
                               left=Side(style="thin"),
                               right=Side(style="thin"),
                               bottom=Side(style="thin"))
        sheet.cell(row=row_excel, column=index_col_item_tipicos).border = border_format
        sheet.cell(row=row_excel, column=index_col_item_tipicos, value=index + 1)
        for col in row.index:
            sheet.cell(row=row_excel, column=map_index_cols_tipicos[col], value=row[col])
            sheet.cell(row=row_excel, column=map_index_cols_tipicos[col]).border = border_format
    sheet.print_area = "A1:G"+str(soma_quant_coda1.shape[0] + line_start_tipicos)
    workbook.save(tmp + r'\lista de tipicos.xlsx')
    workbook.close()

    f = open(tmp + r'\report_erros.txt', 'a')
    list_file = [i for i in list_erros]  # apenda lista de erros
    for i in list_file:
        f.write(i + '\n')
    f.close()
    # acad_obj.Quit()
    # Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file


def return_data_field_in_tb_material(field, coda1):
    con, cursor = get_connection_db_materials()
    query_for_verify_exists = f"select {field} from tb_material where material_code = '{coda1}';"
    cursor.execute(query_for_verify_exists)
    return_query = cursor.fetchone()
    data_field = return_query[0]
    con.close()
    return data_field if data_field else '-'


def get_connection_db_materials():
    con = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=" + host_intra + ";DATABASE=db_materials;USER=" + user_intra + ";PASSWORD=" + password_intra + ";CHARSET=latin1",
        ansi=True)
    cursor = con.cursor()
    return con, cursor