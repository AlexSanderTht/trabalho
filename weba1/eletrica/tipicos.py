import datetime
import os.path

from .defines import *
import win32com.client
import pandas as pd
import pythoncom
from openpyxl.utils import get_column_letter
from openpyxl import load_workbook, Workbook
from a1hub.utils import create_path, zip_path
from pyodbc import connect
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep
from weba1.settings import host_intra, password_intra, user_intra
from openpyxl.styles import Border, Alignment, Side, Font
import xlwings as xw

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
                            key_cod_cliente_estrutura_df: []}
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
            for index_col in map_index_cols_tipicos[col]:
                sheet.cell(row=row_excel, column=index_col, value=row[col])
                sheet.cell(row=row_excel, column=index_col).border = border_format
    max_row_sheet_rev = soma_quant_coda1.shape[0] + line_start_tipicos
    sheet.print_area = "A1:G"+str( max_row_sheet_rev - 1)
    dir_wb_base = os.path.join(tmp, 'lista de tipicos.xlsx')
    workbook.save(dir_wb_base)
    workbook.close()
    create_excel_sheets_separated(tmp + r'\lista de tipicos.xlsx', max_row_sheet_rev, tmp)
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
    """
    Funçãozinha que retorna o campo especifado do registro referente ao codigo
    Parameters
    ----------
    field: nome do campo na tabela de tb_material
    coda1: codigo que vai ser utilizado como parametro de pesquisa

    Returns
    -------
    O dado do campo solicitado
    """
    con, cursor = get_connection_db_materials()
    query_for_verify_exists = f"select {field} from tb_material where material_code = '{coda1}';"
    cursor.execute(query_for_verify_exists)
    return_query = cursor.fetchone()
    data_field = return_query[0]
    con.close()
    return data_field if data_field else '-'


def get_connection_db_materials():
    """
    Faz a conexao com o banco db_materials
    Returns
    -------
    Conexao e cursor
    """
    con = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=" + host_intra + ";DATABASE=db_materials;USER=" + user_intra + ";PASSWORD=" + password_intra + ";CHARSET=latin1",
        ansi=True)
    cursor = con.cursor()
    return con, cursor


def create_excel_sheets_separated(dir_workbook_base, max_row, temp_path):
    """
    Cria outro arquivo excel separando os codigos por abas
    Parameters
    ----------
    dir_workbook_base: diretorio do arquivo com controle de revisao gerado
    max_row: numero maximo de linhas do arquivo excel de controle de revisao
    temp_path: pasta temp criada para guardar o arquivo la dentro

    Returns
    -------
    None
    """
    wb_abas = xw.Book()
    wb_base = xw.Book(dir_workbook_base)
    capa_base = wb_base.sheets['CAPA']
    capa_base.api.Copy(Before=wb_abas.sheets(1).api)
    dir_wb_abas = os.path.join(temp_path, 'tipicos_por_abas.xlsx')
    wb_abas.save(dir_wb_abas)
    sheet_rev = wb_base.sheets[1]
    all_codes = [sheet_rev.range((row, index_col_cod_a1_tipicos)).value for row in range(10, max_row)]
    map_sheet_cols = cods_in_sheets(all_codes)
    max_col_base = load_workbook(dir_workbook_base).worksheets[1].max_column
    wb_abas.close()
    wb_abas = create_sheets_and_insert_header(map_sheet_cols.keys(), sheet_rev, max_col_base, dir_wb_abas, dir_workbook_base)
    for row in range(10, max_row):
        cod_a1 = sheet_rev.range((row, index_col_cod_a1_tipicos)).value
        for sheet_name in map_sheet_cols:
            if cod_a1 in map_sheet_cols[sheet_name]:
                index_row = get_row_number_insert_in_sheet(dir_wb_abas, sheet_name)
                sheet_rev.range((row, 1), (row, max_col_base)).copy(wb_abas.sheets[sheet_name].range((index_row, 1), (index_row, max_col_base)))
                wb_abas.save()
    wb_abas.app.quit()
    wb_abas_xl = load_workbook(dir_wb_abas)
    sheet_remove = wb_abas_xl.worksheets[-1]
    sheet_capa = wb_abas_xl['CAPA']
    wb_abas_xl.remove_sheet(sheet_remove)
    list_name_sheets_not_capa = [sheet.title for sheet in wb_abas_xl.worksheets if sheet.title != 'CAPA']
    wb_abas_xl.move_sheet(sheet_capa, offset=-len(list_name_sheets_not_capa))
    for sheet in wb_abas_xl.worksheets:
        if sheet.title != 'CAPA':
            max_row = sheet.max_row
            for row in range(10, max_row + 1):
                sheet.row_dimensions[row].height = 30
            sheet.print_area = f"A1:{get_column_letter(max_col_base)}{max_row}"
    wb_abas_xl.save(dir_wb_abas)


def cods_in_sheets(all_codes_a1):
    """
    Referencia todos os codigos com suas sheets
    Parameters
    ----------
    all_codes_a1: lista com todos os codigos do arquivo de controle de revisao

    Returns
    -------
    Dicionario referenciando a sheet com os codigos
    """
    names_sheets = {}
    query_id_j = "select rule_id from tb_rule where rule_code = 'J' AND rule_name = 'ELÉTRICA';"
    con, cursor = get_connection_db_materials()
    cursor.execute(query_id_j)
    id_j = cursor.fetchone()[first_element_queryset]
    for code_a1 in all_codes_a1:
        if 'J' in code_a1[first_element_list]:
            second_carac_cod = code_a1[1]
            query_name_sheet = f"select rule_name from tb_rule where rule_code = '{second_carac_cod}' and rule_owner = {id_j};"
            cursor.execute(query_name_sheet)
            name_sheet = cursor.fetchone()[first_element_queryset].replace('/', ' E ')
        else:
            name_sheet = 'GERAL'
        if not name_sheet in names_sheets:
            names_sheets[name_sheet] = []
        names_sheets[name_sheet].append(code_a1)
    return names_sheets


def create_sheets_and_insert_header(list_sheets, sheet_base, max_column_sheet_base, dir_wb_abas, dir_wb_base):
    """
    Cria as sheets que vai separar os codigos e ja cola o header do arquivo de revisao
    Parameters
    ----------
    list_sheets: Lista com todas as folhas que precisam ser criadas
    sheet_base: sheet do arquivo de controle de revisao
    max_column_sheet_base: numero maximo de colunas do arquivo de revisao
    dir_wb_abas: diretorio do arquivos de abas que esta sendo manipulado
    dir_wb_base: diretorio do arquivo de controle de revisao utilizado como base de dados

    Returns
    -------
    xlwings.Book com as abas criadas e cabeçalhos colados

    """
    for sheet_name in list_sheets:
        wb_abas = xw.Book(dir_wb_abas, update_links=False)
        wb_abas.sheets.add(sheet_name)
        new_sheet_created = wb_abas.sheets[sheet_name]
        sheet_base.range((1, 1), (9, max_column_sheet_base)).copy(new_sheet_created.range((1, 1), (9, max_column_sheet_base)))
        wb_abas.save()
        wb_abas.close()
        wb_base_px = load_workbook(dir_wb_base)
        wb_abas_px = load_workbook(dir_wb_abas)
        for index_col in range(1, max_column_sheet_base + 1):
            wb_abas_px[sheet_name].column_dimensions[get_column_letter(index_col)].width = wb_base_px.worksheets[1].column_dimensions[get_column_letter(index_col)].width
            wb_abas_px.save(dir_wb_abas)
    return xw.Book(dir_wb_abas, update_links=False)


def get_row_number_insert_in_sheet(dir_file_abas, sheet_name):
    """
    Devolve o numero da proxima linha inserida no arquivo separado por abas
    Parameters
    ----------
    dir_file_abas: diretorio do arquivos de abas que esta sendo manipulado
    sheet_name: nome da folha

    Returns
    -------
    Numero da linha é pra ser inserida
    """
    return load_workbook(dir_file_abas)[sheet_name].max_row + 1


