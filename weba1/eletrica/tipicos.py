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
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from engenharia.a1ferramentas_a1mat_listas import create_txt_file
import xlwings as xw
from json import dumps, loads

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
    list_cod_a1_error = []
    for index, arquivo in enumerate(file_dwg):
        list_cod_a1_error.clear()
        if not debug:
            progress.set_progress(2, 4, 'Percorrendo arquivos - ' + str(index) + ' de ' + str(len(file_dwg)))
        try:
            acadModel = acad_obj.modelspace(arquivo)
            list_items = []
            # Cria chave para buscar o item pelo número dele e pega o TextString
            try:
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
                                        list_items.append(attrib.TextString)
                                        key = attrib.TagString + attrib.TextString
                                        break

                                for attrib in entity.GetAttributes():
                                    if attrib.TagString == name_block_tipico_coda1:
                                        if return_data_field_in_tb_material('material_id', attrib.TextString) == '-':
                                            list_cod_a1_error.append(attrib.TextString)
                                    all_datas[key][attrib.TagString] = attrib.TextString

                            if block_externo_is_valid:
                                for attrib in entity.GetAttributes():
                                    if attrib.TagString == 'QUANT':
                                        mult = attrib.TextString
                                        multiplicador_quant.append(mult)  # Joga os valores de QUANT para a lista
                                        break
                if not list_items:
                    raise Exception('Típico não tem nenhuma informação de material!')
                if len([i for i in set(list_items) if list_items.count(i) > 1]) > 0:
                    raise Exception('Tem numeros de items duplicados')
                # Cria o DataFrame
                if list_cod_a1_error:
                    raise Exception("Há códigos de materias que não existem no banco!")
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
            except Exception as e:
                if list_cod_a1_error:
                    adicional_string = "Materiais não encontrados: " + ','.join(list_cod_a1_error)
                else:
                    adicional_string = ''
                list_erros.append(arquivo.split('\\')[-1] + f' {e} ' + adicional_string)
        except:
            list_erros.append(arquivo.split('\\')[-1] + ' Não foi possivel abrir o arquivo, provávelmente foi salvo em uma versão superior do CAD 2008!' )  # Pega o nome do arquivo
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
        new_cols_in_template = {index_col_item_tipicos: index + 1, index_col_status_quant: row[key_total_estrutura_df],
                                index_col_status_msg: 'COMPRA'}
        for index_col in new_cols_in_template:
            sheet.cell(row=row_excel, column=index_col).border = border_format
            sheet.cell(row=row_excel, column=index_col, value=new_cols_in_template[index_col])
        for col in row.index:
            for index_col in map_index_cols_tipicos[col]:
                sheet.cell(row=row_excel, column=index_col, value=row[col])
                sheet.cell(row=row_excel, column=index_col).border = border_format
    max_row_sheet_rev = soma_quant_coda1.shape[0] + line_start_tipicos
    sheet.print_area = "A1:I"+str( max_row_sheet_rev - 1)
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
    if not return_query:
        return '-'
    data_field = return_query[0]
    con.close()
    return data_field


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
            name_sheet = 'PERFIS E ELEMENTOS DE FIXAÇÃO'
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


@shared_task(bind=True, name='eletrica.rev_tipicos')
def rev_tipicos(self, dir_file_rev_ant, dir_file_rev_sup, rev_num, debug=False):
    """
    Faz o balanço da revisão dos tipicos
    Parameters
    ----------
    dir_file_rev_ant: Diretorio do arquivo de revisão anterior
    dir_file_rev_sup: Diretorio do arquivo de revisão superior
    rev_num: Número da revisão selecionado no front

    Returns
    -------
    dict com status e dado de retorno da execução da função
    """
    if not debug:
        progress = ProgressRecorder(rev_tipicos)
        progress.set_progress(1, 3, 'Verificando arquivos')
    df_file_ant = pd.read_excel(dir_file_rev_ant, sheet_name=1, header=7, skiprows=[8])
    df_file_sup = pd.read_excel(dir_file_rev_sup, sheet_name=1, header=7, skiprows=[8])
    error_in_cols = verify_num_cols_correct(df_file_ant, df_file_sup, rev_num)
    if not error_in_cols['error']:
        if not debug:
            progress.set_progress(2, 3, 'Fazendo Comparação dos arquivos')
        df_comp_rev = dataframe_comp_rev_with_status_in_cells(df_file_ant, df_file_sup, rev_num)
        max_row_comp_rev = df_comp_rev.shape[0]
        tmp_path, dir_file_new_rev = create_excel_comp_revs(df_comp_rev, dir_file_rev_ant, rev_num)
        if not debug:
            progress.set_progress(3, 3, 'Criando arquivo de abas separadas')
        create_excel_sheets_separated(dir_file_new_rev, max_row_comp_rev + line_start_tipicos, tmp_path)
        data_return = zip_path(tmp_path)
    else:
        tmp_error = create_path()
        create_txt_file(tmp_error, ',\n'.join(error_in_cols['msg_return']), 'TEM ALGO DE ERRADO COM SEUS ARQUIVOS\n',
                        'error_report.txt')
        data_return = zip_path(tmp_error)
    return {'status': error_in_cols, 'data_return': data_return}


def dataframe_comp_rev_with_status_in_cells(df_file_ant, df_file_sup, rev_num):
    """
    Cria um dataframe com o estado de cada celula a partir da comparação dos dados
    Parameters
    ----------
    df_file_ant: DataFrame arquivo rev anterior
    df_file_sup: DataFrame arquivo rev superior
    rev_num: número de revisão selecionado pelo front

    Returns
    -------
    Dataframe Montado
    """
    name_column_rev = f"REV.{rev_num}"
    new_rev = pd.DataFrame(columns=df_file_ant.columns)
    new_rev.insert(len(df_file_ant.columns) - 3, name_column_rev, [], allow_duplicates=True)
    for index_ant, row in df_file_ant.iterrows():
        search_code_df_sup = df_file_sup.query(f"`{col_coda1_in_df_comp_rev}` == '{row[col_coda1_in_df_comp_rev]}' ")
        if not search_code_df_sup.empty:
            for index_sup, row_search in search_code_df_sup.iterrows():
                if row_search[df_file_sup.columns[-1]] != 'CANCELADO':
                    if row_search[col_total_in_df_comp_rev] == row[col_total_in_df_comp_rev]:
                        status_msg = '-'
                    elif row_search[col_total_in_df_comp_rev] > row[col_total_in_df_comp_rev]:
                        status_msg = 'COMPRA'
                    else:
                        status_msg = 'SOBRA'
                    status_quant = row_search[col_total_in_df_comp_rev] - row[col_total_in_df_comp_rev]
                    row[df_file_ant.columns[-1]] = dumps({key_value_cell_comp_rev: status_msg,
                                                          key_status_cell_comp_rev: 'updated' if status_msg != row[
                                                              df_file_ant.columns[-1]] else 'same'})
                    row[df_file_ant.columns[-2]] = dumps({key_value_cell_comp_rev: status_quant,
                                                          key_status_cell_comp_rev: 'updated' if status_quant != row[
                                                              df_file_ant.columns[-2]] else 'same'})
                    cols_already_checked = [df_file_ant.columns[-1], df_file_ant.columns[-2]]
                    new_total = row_search[col_total_in_df_comp_rev]
                    for col in row.index:
                        if not col in cols_already_checked:
                            if col in cols_verify_update:
                                status = 'updated' if row_search[col] != row[col] else 'same'
                                value = row_search[col] if row_search[col] != row[col] else row[col]
                                row[col] = dumps({key_value_cell_comp_rev: value, key_status_cell_comp_rev: status})
                            else:
                                row[col] = dumps({key_value_cell_comp_rev: row[col], key_status_cell_comp_rev: 'same'})
                    new_rev = new_rev.append(row).fillna(
                        dumps({key_value_cell_comp_rev: new_total, key_status_cell_comp_rev: 'updated'}))
                    df_file_sup.drop([index_sup], axis=0, inplace=True)
                    df_file_ant.drop([index_ant], axis=0, inplace=True)
    if not df_file_ant.empty:
        for index, row in df_file_ant.iterrows():
            row[df_file_ant.columns[-1]] = 'CANCELADO'
            total = row[col_total_in_df_comp_rev]
            for col in row.index:
                row[col] = dumps({key_value_cell_comp_rev: row[col], key_status_cell_comp_rev: 'deleted'})
            new_rev = new_rev.append(row).fillna(
                dumps({key_value_cell_comp_rev: total, key_status_cell_comp_rev: 'deleted'}))
    if not df_file_sup.empty:
        for index, row in df_file_sup.iterrows():
            new_total = row[col_total_in_df_comp_rev]
            for col in row.index:
                if 'REV' in col:
                    row[col] = 0
                row[col] = dumps({key_value_cell_comp_rev: row[col], key_status_cell_comp_rev: 'new'})
            new_rev = new_rev.append(row).fillna(dumps({key_value_cell_comp_rev: new_total, key_status_cell_comp_rev: 'new'}))
    return new_rev


def create_excel_comp_revs(df_comp_rev, dir_file_rev_ant, rev_num):
    """
    Cria o excel de acordo com os dados do dataframe que ja tem a comparação feita
    Parameters
    ----------
    df_comp_rev: pandas.DataFrame com o valor e o status em cada celula em string json
    dir_file_rev_ant: diretorio do arquivo de revisão anterior
    rev_num: revisao selecionada no front

    Returns
    -------
    Diretorio da pasta temp que está o arquivo prontinho
    """
    wb_rev_ant = xw.Book(dir_file_rev_ant)
    wb_new_rev = xw.Book()
    wb_rev_ant.sheets['CAPA'].api.Copy(Before=wb_new_rev.sheets(1).api)
    num_max_col_rev_ant = num_cols_fix_rev0 + rev_num - 1
    sheet_rev_ant = wb_rev_ant.sheets(2)
    sheet_rev_ant.range((1, 1), (9, num_max_col_rev_ant)).copy(wb_new_rev.sheets(2).range((1, 1), (9, num_max_col_rev_ant)))
    tmp = create_path()
    name_file_ant = dir_file_rev_ant.split('\\')[-1].split('.')[0]
    dir_file_new_rev = os.path.join(tmp, f"{name_file_ant}_rev{rev_num}.xlsx")
    index_col_new_rev = num_max_col_rev_ant - 2
    wb_new_rev.sheets(2).range(f'{get_column_letter(index_col_new_rev)}:{get_column_letter(index_col_new_rev)}').insert()
    wb_new_rev.sheets(2).range((8, index_col_new_rev)).value = df_comp_rev.columns[-4]
    wb_rev_ant.close()
    wb_new_rev.save(dir_file_new_rev)
    wb_new_rev.app.quit()
    wb_new_rev_px = load_workbook(dir_file_new_rev)
    sheet_new_rev_px = wb_new_rev_px.worksheets[1]
    format_header_refs_cover_strange(wb_new_rev_px, rev_num)
    for index_col in range(1, sheet_new_rev_px.max_column):
        sheet_new_rev_px.column_dimensions[get_column_letter(index_col)].width = index_cols_with_width[index_col] if index_col in index_cols_with_width.keys() else 10
    border_format = Border(top=Side(style="thin"),
                           left=Side(style="thin"),
                           right=Side(style="thin"),
                           bottom=Side(style="thin"))
    align_cells = Alignment(horizontal='center', vertical='center', wrap_text=True)
    font_cells = Font(name='Arial', size=10)
    new_rows = [row for index, row in df_comp_rev.iterrows() if loads(row[list(df_comp_rev.columns)[0]])[key_status_cell_comp_rev] == 'new']
    index_rows_removed = []
    index_row = 0
    num_rows_not_removed = df_comp_rev.shape[0]
    for index, row in df_comp_rev.iterrows():
        index_row_insert_values = line_start_tipicos + index_row + len(new_rows)
        sheet_new_rev_px.row_dimensions[index_row_insert_values].height = 30
        for index_col, col in enumerate(row.index):
            datas_cell = loads(str(row[col]))
            if datas_cell[key_status_cell_comp_rev] == 'new':
                if not index in index_rows_removed:
                    df_comp_rev.drop([index], axis=0, inplace=True)
                    index_rows_removed.append(index)
                break
            else:
                if datas_cell[key_status_cell_comp_rev] != 'deleted':
                    color_bg = "FFFFFF" if datas_cell[key_status_cell_comp_rev] == 'same' else "FFFF00"
                    fill_cell = PatternFill(start_color=color_bg,
                                            end_color=color_bg,
                                            fill_type='solid')
                    index_col = index_col + 1
                    cell = sheet_new_rev_px.cell(row=index_row_insert_values, column=index_col)
                    cell.value = datas_cell[key_value_cell_comp_rev]
                    cell.border = border_format
                    cell.fill = fill_cell
                    cell.alignment = align_cells
                    cell.font = font_cells
                    if not index in index_rows_removed:
                        df_comp_rev.drop([index], axis=0, inplace=True)
                        index_rows_removed.append(index)
                else:
                    break
        index_row += 1
    index_rows_added = 0
    cells_yellow = PatternFill(start_color="FFFF00",
                               end_color="FFFF00",
                               fill_type='solid')
    for row in new_rows:
        index_row = line_start_tipicos + index_rows_added
        sheet_new_rev_px.row_dimensions[index_row].height = 30
        for index_col, col in enumerate(row.index):
            datas_cell = loads(str(row[col]))
            cell = sheet_new_rev_px.cell(row=index_row, column=index_col + 1)
            cell.value = datas_cell[key_value_cell_comp_rev]
            cell.border = border_format
            cell.fill = cells_yellow
            cell.alignment = align_cells
            cell.font = font_cells
        index_rows_added += 1
    font_format_strike = Font(strikethrough=True, name='Arial', size=10)
    index_rows_added = 0
    for index, row in df_comp_rev.iterrows():
        index_row_insert_removeds = num_rows_not_removed - df_comp_rev.shape[0] + line_start_tipicos + index_rows_added
        for index_col, col in enumerate(row.index):
            value_cells = loads(str(row[col]))[key_value_cell_comp_rev]
            cell = sheet_new_rev_px.cell(row=index_row_insert_removeds, column=index_col + 1)
            cell.value = value_cells
            cell.border = border_format
            cell.fill = cells_yellow
            cell.alignment = align_cells
            cell.font = font_format_strike
        index_rows_added += 1
    sheet_new_rev_px.print_area = f"A1:{get_column_letter(sheet_new_rev_px.max_column)}{num_rows_not_removed - df_comp_rev.shape[0] + line_start_tipicos}"
    sheet_new_rev_px.title = 'Lista Materiais'
    wb_new_rev_px.save(dir_file_new_rev)
    return tmp, dir_file_new_rev


def format_header_refs_cover_strange(wb, rev_num):
    """
    Corrige o cabeçalho da folha de controle de revisao
    Parameters
    ----------
    wb: openpyxl.Workbook do arquivo de nova revisão que está sendo gerado
    rev_num: numero da revisão selecionado no front

    Returns
    -------
    None
    """
    sheet = wb.worksheets[1]
    capa = wb.worksheets[0]
    cells_ref = {'E4': 'R43', 'E6': 'P43', 'C2': 'P38'}
    for cell in cells_ref:
        sheet[cell].value = f'={capa.title}!{cells_ref[cell]}'


def verify_num_cols_correct(df_file_ant, df_file_sup, rev_num):
    """
    Verifica se o numero de colunas dos arquivos estão corretos de acordo com a revisão selecionada no front
    Parameters
    ----------
    df_file_ant: pandas.DataFrame do arquivo de revisão anterior
    df_file_sup: pandas.DataFrame do arquivo de revisão superior
    rev_num

    Returns
    -------
    bool avisando se contem erro ou não
    """
    error = False
    msg_return = []
    if len(df_file_ant.columns) < num_cols_fix_rev0 or len(df_file_ant.columns) < num_cols_fix_rev0 + rev_num - 1:
        error = True
        msg_return.append('Seu arquivo de revisão anterior não está com o número de colunas batendo com o número da revisão solicitada')
    if len(df_file_sup.columns) != num_cols_fix_rev0:
        error = True
        msg_return.append('Arquivo de revisão superior com número de colunas diferente do esperado')
    return {'error': error, 'msg_return': msg_return}


