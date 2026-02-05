import shutil
import os.path
from datetime import datetime
from .defines import *
import win32com.client
import pandas as pd
import pythoncom
from .models import *
from openpyxl.utils import get_column_letter
from openpyxl import load_workbook
from a1hub.utils import create_path, zip_path
from a1hub.models import TbPerson
from .utils import *
from pyodbc import connect
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import sleep
from weba1.settings import host_intra, password_intra, user_intra
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from engenharia.a1pro_a1mat_listas import create_txt_file
from materials.models import TbMaterial
import xlwings as xw
from json import dumps, loads
from math import ceil
from pdf2image import convert_from_path
from win32com.client import Dispatch
from time import time
from django.db.models import Q
from copy import deepcopy
import traceback
from a1hub.utils import copy_arq
from engenharia.convertdocs import convert_pdf_jpeg
from openpyxl.worksheet.copier import WorksheetCopy
import xlwings as xw
from shutil import copy2
from .rev_lista_cabos import append_capa_to_template

base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
poppler_path = os.path.join(base_dir, 'poppler-0.68.0', 'bin')
import random
import string


class CadControl:
    def __init__(self, ver_cad=None):
        if not ver_cad:
            lista_applicatiom = [ver_cad_2008, ver_cad_2016, ver_cad_2012, ver_cad_2023, ver_cad_2024, ver_cad_2021]
        else:
            lista_applicatiom = [ver_cad]
        error = True
        break_loop = False
        for i in lista_applicatiom:
            for j in range(0, 3):
                try:
                    # os.system(f"C:\\a1fer\\kill_cad.bat")
                    sleep(2)
                    win = win32com.client.Dispatch(i, pythoncom.CoInitialize())
                    sleep(1)
                    win.Visible = True
                    sleep(1)
                    self.versao_cad = i
                    self.win32 = win
                    self.modelspace(copy_block("C:\A1Fer\htdocs\Teste_DWG\Teste_DWG.dwg", 'teste.dwg'))
                    self.close()
                    error = False
                    break_loop = True
                    break
                except Exception:
                    continue

            if break_loop:
                break
        if error:
            raise Exception("Error Licence!, licence not found")

    def close(self):
        if self.versao_cad == ver_cad_2008:
            self.win32.ActiveDocument.close()
        else:
            self.win32.ActiveDocument.Close()
        sleep(2)

    def detect_dwg_version(self, file_path):
        """
        Detects the DWG version using the header information.
        """
        tmp = create_path()
        cad_aux = copy2(file_path, tmp)
        try:
            with open(cad_aux, 'rb') as dwg_file:
                header = dwg_file.read(6)
                version = header.decode('ascii', errors='ignore')
                return version
        except Exception as e:
            raise (f"Error detecting DWG version: {e}")

    def modelspace(self, file_path):
        ver_cad_file = self.detect_dwg_version(file_path)
        name_file = str(file_path).split('\\')[-1]
        if self.versao_cad == ver_cad_2008:
            if ver_cad_file in valid_cad_2008:
                acadModel = self.win32.Documents.open(file_path)  # Abre o Modelspace do .dwg
                sleep(3)
            else:
                raise f"Versão de CAD 2008, não é possivel abrir o arquivo {name_file}"
        else:
            if self.versao_cad == valid_cad_2012:
                if ver_cad_file not in valid_cad_2012:
                    raise f"Versão de CAD 2012, não é possivel abrir o arquivo {name_file}"

            if self.versao_cad == valid_cad_2016:
                if ver_cad_file not in valid_cad_2016:
                    raise f"Versão de CAD 2016, não é possivel abrir o arquivo {name_file}"

            acadModel = self.win32.Documents.Open(file_path)  # Abre o Modelspace do .dwg
            sleep(3)
        return acadModel.ModelSpace

    def quit(self):
        os.system(f"C:\\a1fer\\kill_cad.bat")

    def save(self, dir_save):
        self.win32.ActiveDocument.SaveAs(dir_save)

    def try_open_file(self):
        self.modelspace(copy_block("C:\A1Fer\htdocs\Teste_DWG\Teste_DWG.dwg", 'teste.dwg'))
        self.close()


def generate_random_string(len_string):
    string_radon = ''.join(random.choices(string.ascii_uppercase + string.digits, k=len_string))
    return string_radon


@shared_task(bind=True, name='eletrica.tipicos.percorre_dwg')
def percorre_dwg(self, file_dwg, file_xlsx, check_sapino, check_fabricante, debug=False):
    """
    Esta função tem por objetivo as seguintes etapas:
    - Ler o arquivo AutoCAD (.dwg) com a lib win32com.client;
    - Encontrar os materiais listados na parte inferior da folha;
    - Appendar os itens em um dataframe para posteriormente preencher o modelo Microsoft Excel.
    """
    try:
        tmp = create_path()  # cria pasta temporaria
        file = open(tmp + r'\report_erros.txt', 'w+')

        if not debug:
            progress = ProgressRecorder(percorre_dwg)
            progress.set_progress(1, 4, 'Abrindo AutoCAD ')
        acad_obj = CadControl(ver_cad_2008)
        all_datas = {}
        multiplicador_quant = []  # Lista com os valores de QUANT para pegar o multiplicador
        lista_df = []  # Lista com os DataFrames
        list_erros = []
        soma_quant_coda1 = pd.DataFrame({})
        # Abre o arquivo .dwg, percorre as entidades e, caso tenha bloco, pega os atributos dele e joga para o dicionário
        cad_problem_open_file = False
        list_cod_a1_error = []
        dict_principal = dict()
        dict_quant_total = dict()
        dict_erros = dict()
        for index, arquivo in enumerate(file_dwg):
            name_file = os.path.split(arquivo)[-1]
            dict_principal[name_file] = dict()
            list_cod_a1_error.clear()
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

                            list_valid_block_ext = [attrib.TagString
                                                    for attrib in entity.GetAttributes() if
                                                    attrib.TagString in list_itens_block_externo_tipico]

                            list_valid_block_ext_old = [attrib.TagString
                                                        for attrib in entity.GetAttributes() if
                                                        attrib.TagString in list_itens_block_externo_tipico_old]

                            block_externo_is_valid = True
                            if not all(x in list_valid_block_ext for x in list_itens_block_externo_tipico):
                                block_externo_is_valid = False

                            block_externo_old_is_valid = True
                            if not all(x in list_valid_block_ext_old for x in list_itens_block_externo_tipico_old):
                                block_externo_old_is_valid = False

                            if block_tipico_is_valid:
                                key = None
                                for attrib in entity.GetAttributes():
                                    if attrib.TagString == name_block_tipico_coda1:
                                        key = attrib.TextString
                                        break
                                if key:
                                    if key in dict_principal[name_file]:
                                        a1code_random = key + '__' + generate_random_string(5)
                                        dict_principal[name_file][a1code_random] = {}
                                    else:
                                        a1code_random = key
                                        dict_principal[name_file][a1code_random] = {}

                                    for attrib in entity.GetAttributes():
                                        if attrib.TagString == name_bloco_tipico_item:
                                            dict_principal[name_file][a1code_random][
                                                name_bloco_tipico_item] = attrib.TextString
                                        if attrib.TagString == name_block_tipico_quant:
                                            dict_principal[name_file][a1code_random][
                                                name_block_tipico_quant] = attrib.TextString
                                else:
                                    dict_erros[name_file] = "Problema com a chave CODA1 no bloco linha desse típico!"

                            if block_externo_is_valid or block_externo_old_is_valid:
                                for attrib in entity.GetAttributes():
                                    if attrib.TagString == name_block_tipico_quant:
                                        dict_quant_total[
                                            name_file] = attrib.TextString  # Joga os valores de QUANT para a lista
                                        break

            except:
                list_erros.append(arquivo.split('\\')[
                                      -1] + ' Não foi possivel abrir o arquivo, provávelmente foi salvo em uma versão superior do CAD 2008!')  # Pega o nome do arquivo
                cad_problem_open_file = True
            if not cad_problem_open_file:
                acad_obj.close()

        for nome_tipico, dict_mat_tipico in dict_principal.items():

            list_material = list()
            list_itens = list()
            list_quant = list()
            print(nome_tipico)
            for nome_material, itens_materiais in dict_principal[nome_tipico].items():
                list_material.append(str(nome_material).split("__")[0])
                list_itens.append(itens_materiais[name_bloco_tipico_item])
                list_quant.append(
                    str(itens_materiais[name_block_tipico_quant]).replace(",", "").replace(".", "").isnumeric())
            set_list_material = set(list_material)
            set_list_itens = set(list_itens)
            list_material_verify = [return_data_field_in_tb_material('material_code', i) for i in set_list_material]
            if len(set_list_itens) != len(list_itens):
                list_erros.append(f"Tipico {nome_tipico} contem itens repetidos")
            if len(set_list_material) != len(list_material):
                dict_aux = {i: list_material.count(i) for i in set_list_material}
                list_rep_mat = list()
                for key, value in dict_aux.items():
                    if value > 1:
                        list_rep_mat.append(key)
                list_erros.append(f"Tipico {nome_tipico} contem materiais repetidos -> {', '.join(list_rep_mat)}")
            if '-' in list_material_verify:
                list_aux = [i for i in set_list_material if i not in list_material_verify]
                list_erros.append(
                    f"Tipico {nome_tipico} contem materiais que não existem no banco do a1mat -> {', '.join(list_aux)}")

            if False in list_quant:
                list_erros.append(f"Tipico {nome_tipico} contem itens com quantidades que não são numericos")

        if not list_erros:
            estrutura_df = deepcopy(df_lista_materiais)
            for nome_tipico, dict_mat_tipico in dict_principal.items():
                for nome_material, itens_materiais in dict_principal[nome_tipico].items():
                    value_cod_cliente = return_data_field_in_tb_material('material_extra_1',
                                                                         nome_material) if check_sapino else '-'
                    desc = return_data_field_in_tb_material('material_long_desc', nome_material)
                    if check_fabricante:
                        desc += f" {return_data_field_in_tb_material('material_manufacturer', nome_material)} " \
                                f"- {return_data_field_in_tb_material('material_supplier', nome_material)}"
                    estrutura_df[key_cod_cliente_estrutura_df].append(value_cod_cliente if value_cod_cliente else '-')
                    estrutura_df[key_item_estrutura_df].append(itens_materiais[name_bloco_tipico_item])
                    estrutura_df[key_coda1_estrutura_df].append(nome_material)
                    estrutura_df[key_desc_estrutura_df].append(desc)
                    estrutura_df[key_unid_estrutura_df].append(
                        return_data_field_in_tb_material('material_unit', nome_material))
                    estrutura_df[key_quant_estrutura_df].append(convert_to_float(itens_materiais[name_block_tipico_quant]))
                    total_material = convert_to_float(itens_materiais[name_block_tipico_quant]) * convert_to_float(
                        dict_quant_total[nome_tipico])
                    estrutura_df[key_total_estrutura_df].append(total_material)
            df = pd.DataFrame(estrutura_df)
            lista_df.append(df)
            lista_todos_df = pd.concat(lista_df)
            soma_quant_coda1 = lista_todos_df.groupby([key_coda1_estrutura_df, key_desc_estrutura_df,
                                                       key_unid_estrutura_df, key_cod_cliente_estrutura_df])[
                [key_total_estrutura_df]].sum().reset_index()
            soma_quant_coda1[key_total_estrutura_df] = [ceil(i) for i in soma_quant_coda1[key_total_estrutura_df]]
            if not debug:
                progress = ProgressRecorder(percorre_dwg)
                progress.set_progress(3, 4, 'Preenchendo Excel')
            info_docs = get_info_docs_lista_material(dir_templete=file_xlsx)

            tmp = create_excel_rev0_lst_mat(soma_quant_coda1, info_docs, tmp,  'DOGLAS', lst_files_errors=list_erros)
        else:
            for item in list_erros:
                file.write(item + '\n')

        file.close()
        # acad_obj.quit()
        return zip_path(tmp)
    except Exception as e:
        print(e)

def meterials_from_dwg(acad_obj: CadControl, path_dwg):
    acadModel = acad_obj.modelspace(path_dwg)
    dict_materials = dict()
    list_cod_a1_error = list()
    multiplicador_quant = 0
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

                    list_valid_block_ext = [attrib.TagString
                                            for attrib in entity.GetAttributes() if
                                            attrib.TagString in list_itens_block_externo_tipico]

                    list_valid_block_ext_old = [attrib.TagString
                                                for attrib in entity.GetAttributes() if
                                                attrib.TagString in list_itens_block_externo_tipico_old]

                    block_externo_is_valid = True
                    if not all(x in list_valid_block_ext for x in list_itens_block_externo_tipico):
                        block_externo_is_valid = False

                    block_externo_old_is_valid = True
                    if not all(x in list_valid_block_ext_old for x in list_itens_block_externo_tipico_old):
                        block_externo_old_is_valid = False

                    if block_tipico_is_valid:
                        quant = ''
                        material = ''
                        for attrib in entity.GetAttributes():
                            if attrib.TagString == name_block_tipico_coda1:
                                material = return_data_field_in_tb_material('material_code', attrib.TextString)
                                if material == '-':
                                    list_cod_a1_error.append(attrib.TextString)
                                    break
                            if attrib.TagString == name_block_tipico_quant:
                                quant = attrib.TextString

                        if quant and material and (material != '-'):
                            if material in dict_materials:
                                dict_materials[material] += convert_to_float(quant)
                            else:
                                dict_materials[material] = convert_to_float(quant)

                    if block_externo_is_valid or block_externo_old_is_valid:
                        for attrib in entity.GetAttributes():
                            if attrib.TagString == 'QUANT':
                                mult = attrib.TextString
                                multiplicador_quant = convert_to_float(mult)  # pega o valor de QUANT global
                                break
        if not dict_materials:
            raise Exception('Típico não tem nenhuma informação de material!\n')
        # Cria o DataFrame
        if list_cod_a1_error:
            raise Exception("Há códigos de materias que não existem no banco!\n")
    except Exception as e:
        adicional_string = ''
        if list_cod_a1_error:
            adicional_string = "Materiais não encontrados: " + ','.join(list_cod_a1_error)
        acad_obj.close()
        return False, f'{e}{adicional_string}'

    for key, value in dict_materials.items():
        dict_materials[key] = value * multiplicador_quant

    acad_obj.close()
    return True, dict_materials


def get_info_docs_lista_material(area_obj: TbArea = None, num_doc=None, dir_templete=dir_template_tipicos):
    obj_dados_doc = TbDadosDocumentosListaMaterial.objects.filter(tb_ddlm_id_area=area_obj, tb_ddlm_n_doc_a1=num_doc)
    dict_dados = {
        'numero_a1': '',
        'numero_cliente': '',
        'revisao_a1': '',
        'revisao_cliente': '',
        'path_template': dir_templete,
        'path_capa': dir_template_capa,
        'path_template_abas': dir_template_tipicos_abas,
    }
    if obj_dados_doc.exists():
        obj_dados_doc = obj_dados_doc.first()
        dict_dados['numero_a1'] = obj_dados_doc.tb_ddlm_n_doc_a1
        dict_dados['numero_cliente'] = obj_dados_doc.tb_ddlm_n_doc_cliente
        dict_dados['revisao_a1'] = obj_dados_doc.tb_ddlm_n_rev_a1
        dict_dados['revisao_cliente'] = obj_dados_doc.tb_ddlm_n_rev_cliente
        if obj_dados_doc.tb_ddlm_path_templates:
            dict_dados['path_template'] = obj_dados_doc.tb_ddlm_path_templates
        if obj_dados_doc.tb_ddlm_path_capa:
            dict_dados['path_capa'] = obj_dados_doc.tb_ddlm_path_capa
        if obj_dados_doc.tb_ddlm_path_templates_abas:
            dict_dados['path_template_abas'] = obj_dados_doc.tb_ddlm_path_templates_abas
    return dict_dados


def create_excel_rev0_lst_mat(df, info_docs: dict, tmp, rev_mat='', lst_files_errors=None):
    try:
        tmp_aux = create_path()
        dir_template = shutil.copy2(info_docs['path_template'], tmp_aux)
        workbook = load_workbook(dir_template)
        sheet = workbook['Lista Materiais']
        df[key_item_estrutura_df] = [index + 1 for index, row in df.iterrows()]
        alignment_geral = Alignment(horizontal='center', vertical='center')
        alignment_desc = Alignment(horizontal='left', vertical='center', wrap_text=True)
        format_str_cancel = openpyxl.styles.Font(name="Tahoma", sz=10, bold=False, strikethrough=True)
        format_str = openpyxl.styles.Font(name="Tahoma", sz=10, bold=False)
        start_col = 6
        end_col = 10
        border_format = Border(top=Side(style="thin"),
                               left=Side(style="thin"),
                               right=Side(style="thin"),
                               bottom=Side(style="thin"))

        for col in range(start_col, end_col + 1):
            for row in range(line_start_fill_excel_export_material, line_start_fill_excel_export_material + df.shape[0]):
                sheet.cell(row=row, column=col).font = format_str
                sheet.cell(row=row, column=col).border = border_format

        for index, row in df.iterrows():
            row_excel = index + line_start_tipicos

            dict_row = dict(row)
            for col in row.index:
                for index_col in map_index_cols_tipicos[col]:
                    align = alignment_desc if index_col == index_col_desc_tipicos else alignment_geral
                    try:
                        value_or_string = float(row[col])
                    except:
                        value_or_string = row[col]
                    if 'TOTAL' in col:
                        sheet.cell(row=row_excel, column=index_col, value=value_or_string).number_format = '0'
                    else:
                        sheet.cell(row=row_excel, column=index_col, value=value_or_string)
                    sheet.cell(row=row_excel, column=index_col).border = border_format
                    sheet.cell(row=row_excel, column=index_col).alignment = align
                    sheet.cell(row=row_excel, column=index_col).font = format_str
                    if dict_row['TOTAL'] == 0 or dict_row['TOTAL'] == '0':
                        sheet.cell(row=row_excel, column=index_col).font = format_str_cancel

        max_row_sheet_rev = df.shape[0] + line_start_tipicos
        sheet.print_area = "A1:K" + str(max_row_sheet_rev - 1)

        # create_ref_dates_in_rev_cols(workbook)
        time_now = datetime.now().strftime('%H-%M-%S')
        dir_wb_base = os.path.join(tmp, f'lista de tipicos_{time_now}.xlsx')
        fill_info_docs_in_document(0, workbook.worksheets[0], info_docs)
        workbook.save(dir_wb_base)
        workbook.close()

        path_capa = copy2(dir_template_capa, tmp)
        append_capa_to_template(dir_wb_base, path_capa)

        create_excel_sheets_separated(dir_wb_base, max_row_sheet_rev, tmp, info_docs, rev_mat)
        if lst_files_errors:
            f = open(tmp + r'\report_erros.txt', 'a')
            list_file = [i for i in lst_files_errors]  # apenda lista de erros
            for i in list_file:
                f.write(i + '\n')
            f.close()
        # acad_obj.Quit()
        # Faz um zip da pasta com os reports
        return tmp
    except Exception as e:
        print(e)

@shared_task(bind=True, name='eletrica.processa_dados_revit')
def processa_dados_revit(self, file_revit, file_template, dir_dwgs, file_capa, dados_cabecalho, debug=False):
    try:
        if not debug:
            progress = ProgressRecorder(processa_dados_revit)
            progress.set_progress(1, 3, 'Extraindo informações dos arquivos')
        #if file_capa is not None:
        #    adicionar_aba(file_capa, file_template, dados_cabecalho)
        tmp = create_path()
        ################ PROCESSA ARQUIVOS DE AUTOCAD ##########################

        if dir_dwgs:
            dir_dwgs = processar_diretorio_dwg(dir_dwgs)
            files_dwgs = [f for f in os.listdir(dir_dwgs) if f.lower().endswith('.dwg')]
            dados_extrair = {}
            if len(files_dwgs) != 0:
                if not debug:
                    progress.set_progress(1, 3, 'Extraindo informações dos Autocad')
                acad = CadControl().win32
                sleep(3)
                lista_dados = []

                for file in files_dwgs:
                    acad.Documents.Open(dir_dwgs + '\\' + file)
                    sleep(2)

                    quantidade = funcao_aux_extrair_quantidade(acad, {'Formato': ['QUANT']})
                    materiais_in_dwg = funcao_aux_extrair_materiais(acad, quantidade, {'Componente': ['CODA1', 'QUANT', 'UNID']})
                    for cod, quants in materiais_in_dwg.items():
                        if cod in dados_extrair:
                            quants.update({'VALOR': ceil(float(dados_extrair[cod]['VALOR']) + float(materiais_in_dwg[cod]['VALOR']))})
                            dados_extrair.update({cod: quants})
                        else:
                            dados_extrair.update({cod: quants})

                    #dados_extrair = {chave: {'VALOR': (valor * quantidade), 'RESTO': 0, 'UNID':  for chave, valor in dados_extrair.items()}
                    acad.ActiveDocument.Close()
                    sleep(2)
                os.system(f"C:\\a1fer\\kill_cad.bat")

            if not debug:
                progress.set_progress(1, 3, 'Extraindo informações do Excel')

        ################ EXTRAI DADOS DO EXCEL ##########################
        if file_revit:
            workbook = load_workbook(file_revit)
            sheet = workbook.active  # Ou use workbook['Nome_da_Planilha']
            # Obter os valores da primeira linha (cabeçalhos)
            headers = {cell.value: idx for idx, cell in enumerate(sheet[1])}

            # Dicionário acumulador para armazenar os dados processados
            result = {}

            # Percorrer as linhas da planilha
            for row in sheet.iter_rows(min_row=1, max_row=sheet.max_row):
                codigo = row[headers['A1_CÓDIGO']].value  # Substitua pelo nome correto do cabeçalho
                unidade = row[headers['A1_UNIDADE']].value
                comprimento = row[headers['Comprimento']].value
                contagem = row[headers['Contagem']].value

                # Ignorar linhas onde a célula da primeira coluna é vazia
                if codigo is None or len(codigo) != 11:
                    continue



                # Verificar se a coluna 7 contém um valor numérico
                try:
                    if comprimento is not None and comprimento != '' and unidade != 'PÇ':
                        comprimento_value = float(comprimento)

                        final_value, resto = arredondamento_eletroduto(comprimento_value, unidade)

                        #if cell_4 in ["PÇ DE 3000MM", "PÇ DE 6000MM"]:
                        #    final_value = comprimento_value
                        #    unidade = cell_4
                        #if cell_4 == "PÇ DE 3000MM":
                        #    comprimento_value, resto = arredonda_personalizado(comprimento_value, 3000, 1700)
                        #    final_value = int((comprimento_value + 3000 - 1) // 6000)
                        #elif cell_4 == "PÇ DE 6000MM":
                        #    comprimento_value, resto = arredonda_personalizado(comprimento_value, 6000, 4800)
                        #    final_value = int((comprimento_value + 6000 - 1) // 6000)
                        #else:
                        #    final_value = int((comprimento_value + 1 - 1) // 1)
                        #    resto = 0

                    if unidade == 'PÇ':
                        contagem_value = float(contagem)
                        final_value = int((contagem_value + 1 - 1) // 1)
                        resto = 0
                    # Se a chave já existir, somar os valores
                    if codigo in result:
                        result[codigo]['VALOR'] += final_value
                        result[codigo]['RESTO'] += resto
                    else:
                        result[codigo] = {}
                        result[codigo]['VALOR'] = final_value
                        result[codigo]['UNID'] = unidade
                        result[codigo]['RESTO'] = resto
                except:
                    continue


            # Fechar o workbook
            workbook.close()

        ############### MATERIAIS EXCEL + MATERIAIS AUTOCAD #########
        if dir_dwgs and file_revit:
            result = juntar_e_somar(result, dados_extrair)

        ##################### TRANSFORMA DICIONÁRIO #######################
        lista_erros = list()
        estrutura_df = {'ITEM': [], 'CODA1': [], 'DESCRICAO': [], 'UNID': [], 'QUANT': [], 'TOTAL': [], 'COD_CLIENTE': []}
        item = 0
        for key in result.keys():
            item = item + 1
            if result[key]['RESTO'] != 0:
                final_value, resto = arredondamento_eletroduto(result[key]['RESTO'], result[key]['UNID'])
                result[key]['VALOR'] = result[key]['VALOR'] + final_value
                if resto:
                    result[key]['VALOR'] = result[key]['VALOR'] + 1

            try:
                descricao = TbMaterial.objects.get(material_code=key).material_long_desc
                unit = TbMaterial.objects.get(material_code=key).material_unit
            except:
                descricao = "Material não encontrado"
                unit = "-"
                lista_erros.append(f'Material {key} não encontrado \n')
            quant = result[key]['VALOR']
            estrutura_df['ITEM'].append(str(item))
            estrutura_df['CODA1'].append(key)
            estrutura_df['DESCRICAO'].append(descricao)
            estrutura_df['UNID'].append(unit)
            estrutura_df['QUANT'].append(float(quant))
            estrutura_df['TOTAL'].append(float(quant))
            estrutura_df['COD_CLIENTE'].append('-')


        if not debug:
            progress.set_progress(2, 3, 'Gerando a lista de materiais')

        ###################### GERA DOCUMENTO EXCEL #######################
        # Retornar o resultado caso precise utilizá-lo em outro lugar
        lista_df = []
        df = pd.DataFrame(estrutura_df)
        lista_df.append(df)
        lista_todos_df = pd.concat(lista_df)
        soma_quant_coda1 = lista_todos_df.groupby([key_coda1_estrutura_df, key_desc_estrutura_df, key_unid_estrutura_df, key_cod_cliente_estrutura_df])[[key_total_estrutura_df]].sum().reset_index()
        soma_quant_coda1[key_total_estrutura_df] = [ceil(i) for i in soma_quant_coda1[key_total_estrutura_df]]
        info_docs = get_info_docs_lista_material()
        if file_capa is not None:
            info_docs['path_capa'] = file_capa
        if dados_cabecalho['CHECKBOX CLIENTE'] is True:
            QsCabecalho = TbListaMateriaisRevit.objects.filter(tb_lm_revit_num_fornecedor=dados_cabecalho['NUMERO FORNECEDOR']).first()
            info_docs['numero_cliente'] = QsCabecalho.tb_lm_revit_num_cliente
            info_docs['revisao_cliente'] = QsCabecalho.tb_lm_revit_rev_cliente
        if dados_cabecalho['CHECKBOX FORNECEDOR'] is True:
            QsCabecalho = TbListaMateriaisRevit.objects.filter(tb_lm_revit_num_fornecedor=dados_cabecalho['NUMERO FORNECEDOR']).first()
            info_docs['numero_a1'] = QsCabecalho.tb_lm_revit_num_fornecedor
            info_docs['revisao_a1'] = QsCabecalho.tb_lm_revit_rev_fornecedor

        tmp = create_excel_rev0_lst_mat(soma_quant_coda1, info_docs, tmp, lst_files_errors=lista_erros)

        return zip_path(tmp)
    except Exception as e:
        print(e)

def parse_input(value):
    """
    Converte uma string numérica em um float, aceitando
    formatos com '.' ou ',' como separadores decimais.
    Também lida com números inteiros representados como strings.
    """
    try:
        # Substitui ',' por '.' para padronizar o separador decimal
        standardized_value = value.replace(',', '.')
        return float(standardized_value)
    except (ValueError, AttributeError):
        raise ValueError(f"Entrada inválida: '{value}' não pode ser convertida para float.")



def processar_diretorio_dwg(diretorio_ou_arquivo):
    # Verifica se termina com .dwg (ignora maiúsculas/minúsculas)
    if diretorio_ou_arquivo.lower().endswith('.dwg'):
        # Retorna apenas o diretório
        return os.path.dirname(diretorio_ou_arquivo)
    # Caso contrário, retorna como está
    return diretorio_ou_arquivo


def funcao_aux_extrair_materiais(acad_obj, quantidade, dados_blocos):
    model_space = acad_obj.ActiveDocument.ModelSpace
    dados_extrair = {}
    for nome_bloco, atributos in dados_blocos.items():
        for obj in model_space:
            if obj.EntityName == "AcDbBlockReference" and obj.Name in dados_blocos:
                HasAttributes = obj.HasAttributes
                if HasAttributes:
                    chave = None
                    elemento = None
                    for attrib in obj.GetAttributes():
                        if attrib.TagString in ['CODA1']:
                            chave = attrib.TextString
                        if attrib.TagString in ['QUANT']:
                            elemento = attrib.TextString
                        if attrib.TagString in ['UNID']:
                            unid = attrib.TextString
                    if chave is not None and elemento is not None:
                        dados_extrair.update({chave: {'VALOR': parse_input(elemento) * quantidade, 'RESTO': 0, 'UNID': unid}})

    return dados_extrair


def funcao_aux_extrair_quantidade(acad_obj, dados_blocos):
    model_space = acad_obj.ActiveDocument.ModelSpace
    dados_extrair = {}
    for nome_bloco, atributos in dados_blocos.items():
        for obj in model_space:
            if obj.EntityName == "AcDbBlockReference" and obj.Name in dados_blocos:
                HasAttributes = obj.HasAttributes
                if HasAttributes:
                    for attrib in obj.GetAttributes():
                        if attrib.TagString in ['QUANT']:
                            return float(attrib.TextString)

    return dados_extrair


def arredondamento_eletroduto(comprimento_value, unidade):
    if unidade == "PÇ DE 3000MM":
        final_value, resto = arredonda_personalizado(comprimento_value, 3000, 1700)
        #final_value = int((comprimento_value + 3000 - 1) // 6000)
    else:
        # unidade == "PÇ DE 6000MM"
        final_value, resto = arredonda_personalizado(comprimento_value, 6000, 4800)
        #final_value = int((comprimento_value + 6000 - 1) // 6000)
    return final_value, resto


def arredonda_personalizado(valor, base, tolerancia):
    # Passo 1: Determinar o múltiplo inferior mais próximo de 'valor'
    multiplo_inferior = (valor // base) * base
    resto = valor - multiplo_inferior
    # Passo 2: Verificar se o valor está dentro da tolerância
    if resto < tolerancia:
        return multiplo_inferior / base, resto
    else:
        return (multiplo_inferior + base) / base, 0


# Função para juntar os dicionários e somar as chaves repetidas entre os dicionários
def juntar_e_somar(dict1, dict2):
    # Agora vamos combinar os dicionários e somar as chaves repetidas entre eles
    resultado = dict1.copy()  # Faz uma cópia do primeiro dicionário

    # Iterar pelo segundo dicionário somado
    for chave, valor in dict2.items():
        if chave in resultado:
            resultado[chave]['VALOR'] += valor['VALOR']  # Soma os valores se a chave já existir
        else:
            resultado[chave] = valor  # Caso contrário, adiciona a chave

    return resultado


def adicionar_aba(arquivo_origem, arquivo_destino, dados_cabecalho):
    # Inicialize a COM
    pythoncom.CoInitialize()

    # Obter os dados do banco de dados com base no número do fornecedor
    QsetCabecalho = TbListaMateriaisRevit.objects.get(tb_lm_revit_num_fornecedor=dados_cabecalho['NUMERO FORNECEDOR'])

    # Inicializar as variáveis com base nas condições (verificando os checkboxes)
    if dados_cabecalho['CHECKBOX FORNECEDOR']:
        numero_fornecedor = dados_cabecalho['NUMERO FORNECEDOR']
        revisao_fornecedor = QsetCabecalho.tb_lm_revit_rev_fornecedor
    else:
        numero_fornecedor = None
        revisao_fornecedor = None

    if dados_cabecalho['CHECKBOX CLIENTE']:
        numero_cliente = QsetCabecalho.tb_lm_revit_num_cliente
        revisao_cliente = QsetCabecalho.tb_lm_revit_rev_cliente
    else:
        numero_cliente = None
        revisao_cliente = None

    try:
        # Abrir o arquivo de origem e o arquivo de destino
        app = xw.App(visible=False)  # Excel não será mostrado
        wb_origem = app.books.open(arquivo_origem)
        wb_destino = app.books.open(arquivo_destino)

        # Copiar a primeira aba do arquivo de origem
        aba_origem = wb_origem.sheets[0]  # A primeira aba do arquivo de origem

        # Copiar a aba para o arquivo de destino
        aba_origem.copy(after=wb_destino.sheets[0])  # Colocar a cópia após a primeira aba do destino

        # Acessar a primeira aba do arquivo de destino (onde foi copiada a aba)
        aba_destino = wb_destino.sheets[0]
        aba_destino.api.Unprotect()
        # Adicionar os valores nas células específicas, se as variáveis existirem
        if numero_fornecedor and revisao_fornecedor:
            aba_destino.range('E2').value = numero_fornecedor
            aba_destino.range('I2').value = revisao_fornecedor

        if numero_cliente and revisao_cliente:
            aba_destino.range('E4').value = numero_cliente
            aba_destino.range('I4').value = revisao_cliente

        # Salvar o arquivo de destino com a nova aba e dados inseridos
        wb_destino.save()

        # Fechar os arquivos
        wb_origem.close()
        wb_destino.close()
        app.quit()

    finally:
        # Desinicializar a COM ao final do processo
        pythoncom.CoUninitialize()


def fill_codes_status_in_ocult_sheet(status_sheet, df_codes_with_status):
    for index, row in df_codes_with_status.iterrows():
        row_insert = index + 1
        for col in row.index:
            status_sheet.cell(column=map_cols_in_sheet_status[col], row=row_insert).value = row[col]


def fill_info_docs_in_document(rev_num, sheet, info_docs: dict):
    """
    Insere a data da nova revisao na capa
    Parameters
    ----------
    rev_num: Numero da revisao
    sheet: Capa

    Returns
    -------

    """
    try:
        dict_col_rev = dict_revision_lista_materiais.copy()
        if info_docs:
            sheet['H2'].value = info_docs['numero_a1']
            sheet['K2'].value = info_docs['revisao_a1']
            sheet['H4'].value = info_docs['numero_cliente']
            sheet['K4'].value = info_docs['revisao_cliente']
            sheet['C7'].value = str(sheet['C7'].value).replace('XXXX', info_docs['numero_a1'])

        sheet[dict_col_rev[rev_num]].value = datetime.now().strftime('%d/%m/%Y')
    except Exception as e:
        print(e)

def fill_datas_in_capa_abas(rev_num, sheet_capa, data):
    """
    Insere a data da nova revisao na capa
    Parameters
    ----------
    rev_num: Numero da revisao
    sheet_capa: Capa

    Returns
    -------

    """
    line_insert = line_start_fill_datas_capa + rev_num
    sheet_capa.cell(row=line_insert, column=index_col_num_rev_capa).value = rev_num
    sheet_capa.cell(row=line_insert, column=index_col_data_capa).value = data


def fill_datas_xlwings(rev_num, sheet_capa):
    """
    Insere a data da nova revisao na capa
    Parameters
    ----------
    rev_num: Numero da revisao
    sheet_capa: Capa

    Returns
    -------

    """
    sheet_capa.range((line_start_fill_datas_capa, index_col_num_rev_capa + rev_num)).value = rev_num
    sheet_capa.range((line_start_fill_datas_capa, index_col_data_capa + rev_num)).value = datetime.now().strftime('%m/%d/%Y')
    # sheet_capa.range((line_insert, index_col_data_capa)).number_format = 'dd/mm/YYYY'


def create_excel_sheets_separated(dir_base, max_row, temp_path, info_docs, rev_mat=''):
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
    try:
        tmp_path = create_path()
        wb_abas = xw.Book()

        dir_workbook_base = copy2(dir_base, tmp_path)
        dir_workbook_capa = copy2(info_docs['path_capa'], tmp_path)
        wb_base = xw.books.open(dir_workbook_base, update_links=False)
        # capa_base = wb_base.sheets['CAPA']
        # capa_base.api.Copy(Before=wb_abas.sheets(1).api)
        time_now = datetime.now().strftime('%H-%M-%S')
        dir_wb_abas = os.path.join(temp_path, f'abas_tipicos_geracao_{time_now}.xlsx')
        wb_abas.save(dir_wb_abas)
        sheet_rev = wb_base.sheets[1]
        all_codes = [sheet_rev.range((row, index_col_cod_a1_tipicos)).value for row in range(10, max_row)]
        map_sheet_cols = cods_in_sheets(all_codes)
        count_sheets = {sheet_name: 0 for sheet_name in map_sheet_cols}
        if 'MANGUEIRAS' in count_sheets and rev_mat == 'DOGLAS':
            count_sheets['MANGUEIRAS'] = count_sheets.pop('MANGUEIRA')

        max_col_base = load_workbook(dir_workbook_base).worksheets[1].max_column
        wb_abas.close()
        # Caminho do template excel

        # Copia o arquivo template para a nova pasta
        dir_wb_abas = os.path.join(temp_path, f'abas_tipicos_geracao_{time_now}.xlsx')
        shutil.copy(dir_template_tipicos_abas, dir_wb_abas)
        append_capa_to_template(dir_wb_abas, dir_workbook_capa)
        wb_abas = create_sheets_and_insert_header(map_sheet_cols.keys(), sheet_rev, max_col_base, dir_wb_abas,
                                                  dir_workbook_base)

        name_abas_using = set()
        for row in range(10, max_row):
            try:
                cod_a1 = sheet_rev.range((row, index_col_cod_a1_tipicos)).value

                for sheet_name in map_sheet_cols:

                    if rev_mat == 'DOGLAS' and sheet_name == 'MANGUEIRA':
                        sheet_name_correct = 'MANGUEIRAS'
                    else:
                        sheet_name_correct = sheet_name

                    name_abas_using.add(sheet_name_correct)
                    if cod_a1 in map_sheet_cols[sheet_name]:
                        count_sheets[sheet_name] += 1
                        index_row = get_row_number_insert_in_sheet(dir_wb_abas, sheet_name_correct)
                        sheet_rev.range((row, 1), (row, max_col_base)).copy(wb_abas.sheets[sheet_name_correct].range((index_row, 1), (index_row, max_col_base)))
                        wb_abas.sheets[sheet_name_correct].range(f'A{index_row}').value = count_sheets[sheet_name]
                        wb_abas.sheets[sheet_name_correct].api.PageSetup.PrintArea = f"A1:K{line_start_tipicos + count_sheets[sheet_name]}"
                        wb_abas.sheets[sheet_name_correct].api.Rows(index_row + 1).Delete()
                        wb_abas.save()
                    if sheet_name_correct == 'MANGUEIRA':
                        fill_info_docs_in_document(0, wb_abas.sheets['MANGUEIRAS'], info_docs)
                    else:
                        fill_info_docs_in_document(0, wb_abas.sheets[sheet_name_correct], info_docs)
            except Exception as e:
                print(e)

        for sheet_name in map_sheet_cols:
            ...

        # criar uma lista com o nome das planilhas que não são a CAPA
        try:
            list_name_sheets_not_capa = [sheet.name for sheet in wb_abas.sheets if sheet.name != 'CAPA']
            list_sheets_delete = list()
            for name_sheet in list_name_sheets_not_capa:
                if name_sheet not in name_abas_using:
                    list_sheets_delete.append(name_sheet)
        except Exception as e:
            print(e)

        # mover a planilha CAPA para a posição correta
        try:
            wb_abas.sheets['CAPA'].api.Move(Before=wb_abas.sheets[list_name_sheets_not_capa[0]].api)
        except IndexError:  # só vai cai nesse index caso o arquivo conter somente a capa
            pass
        # selecionar a planilha de base
        try:
            wb_base = xw.Book(dir_workbook_base)
            sheet_base = wb_base.sheets[1]
        except Exception as e:
            print(e)


        # iterar sobre todas as planilhas e ajustar as dimensões das colunas
        for sheet in wb_abas.sheets:
            try:
                if sheet.name != 'CAPA':
                    if sheet.name not in list_sheets_delete:
                        # fix_refs_shit_in_new_sheet(sheet_capa, sheet)
                        for index_col in range(1, sheet_base.api.UsedRange.Columns.Count + 1):
                            sheet.api.Columns(index_col).ColumnWidth = sheet_base.api.Columns(index_col).ColumnWidth
                    else:
                        sheet.delete()
            except Exception as e:
                print(e)
            # else:
            #     for i in range(0, 5):
            #         sheet.range(f'O{line_start_fill_datas_capa + i}').value = capa_base[f"O{line_start_fill_datas_capa + i}"].value

        wb_abas.save()
        wb_abas.close()
        # workbook = load_workbook(dir_wb_abas)
        # for i in range(0, 5):
        #     fill_datas_in_capa_abas(i, workbook.worksheets[0], capa_base[f"O{line_start_fill_datas_capa + i}"].value)
        # workbook.save(dir_wb_abas)
        # workbook.close()
        wb_base.app.quit()
        # wb_abas_xl = load_workbook(dir_wb_abas)
        # sheet_remove = wb_abas_xl.worksheets[-1]
        # sheet_capa = wb_abas_xl['CAPA']
        # wb_abas_xl.remove_sheet(sheet_remove)
        # list_name_sheets_not_capa = [sheet.title for sheet in wb_abas_xl.worksheets if sheet.title != 'CAPA']
        # wb_abas_xl.move_sheet(sheet_capa, offset=-len(list_name_sheets_not_capa))
        # sheet_base = load_workbook(dir_workbook_base).worksheets[1]
        # for sheet in wb_abas_xl.worksheets:
        #     if sheet.title != 'CAPA':
        #         # sheet.print_area = f"A1:{get_column_letter(max_col_base)}{max_row}"
        #         fix_refs_shit_in_new_sheet(sheet_capa, sheet)
        #         for index_col in range(1, max_col_base + 1):
        #             sheet.column_dimensions[get_column_letter(index_col)].width = sheet_base.column_dimensions[get_column_letter(index_col)].width
        # wb_abas_xl.save(dir_wb_abas)
    except Exception as e:
        print(e)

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
    query_id_k = "select rule_id from tb_rule where rule_code = 'K' AND rule_name = 'INSTRUMENTAÇÃO';"
    con, cursor = get_connection_db_materials()
    cursor.execute(query_id_k)
    id_k = cursor.fetchone()[first_element_queryset]
    for code_a1 in all_codes_a1:
        if 'J' in code_a1[first_element_list]:
            second_carac_cod = code_a1[1]
            query_name_sheet = f"select rule_name from tb_rule where rule_code = '{second_carac_cod}' and rule_owner = {id_j};"
            cursor.execute(query_name_sheet)

            name_sheet = cursor.fetchone()[first_element_queryset].replace('/', ' E')
            if name_sheet == 'DUTOS (ELETROCALHAS) E ACESSÓRIOS':
                name_sheet = 'ELETROCALHAS E ACESSÓRIOS'
            elif name_sheet == 'AUTOMACAO':
                name_sheet = 'AUTOMAÇÃO'
            elif name_sheet == 'ILUMINAÇÃO E TOMADAS E ACESSÓRIOS':
                name_sheet = 'ILUMINAÇÃO TOMADAS E ACESSÓRIOS'
            elif name_sheet == 'PAINEL E CAIXA E ACESSÓRIOS':
                name_sheet = 'PAINEL CAIXA E ACESSÓRIOS'
            elif name_sheet == 'PERFILADOS':
                name_sheet = 'PERFILADOS E ACESSÓRIOS'
            elif name_sheet == 'SECCIONADORAS, BOTOEIRAS E ACESSÓRIOS':
                name_sheet = 'SECCION. BOTOEIRAS E ACESSÓRIOS'
            elif name_sheet == 'SUPORTE MODULAR':
                name_sheet = 'SUPORTE MODULAR E ACESSÓRIOS'
            elif name_sheet == 'VOZ E DADOS,':
                name_sheet = 'VOZ E DADOS'
        elif 'K' in code_a1[first_element_list]:
            second_carac_cod = code_a1[1]
            query_name_sheet = f"select rule_name from tb_rule where rule_code = '{second_carac_cod}' and rule_owner = {id_k};"
            cursor.execute(query_name_sheet)
            name_sheet = cursor.fetchone()[first_element_queryset].replace('/', ' E')
            if name_sheet == 'CHAVE DE POSIÇÃO (VÁLVULA ESFERA)':
                name_sheet = 'CHAVE POSIÇÃO - VÁLVULA ESFERA'
            elif name_sheet == 'VÁLVULAS ON EOFF':
                name_sheet = 'VÁLVULAS ON-OFF'
            elif name_sheet == 'MANGUEIRAS':
                name_sheet = 'MANGUEIRA'
            elif name_sheet == 'PREPARAÇAO DE AR':
                name_sheet = 'PREPARAÇÃO DE AR'
            elif name_sheet == 'VÁLVUVLAS DE CONTROLE':
                name_sheet = 'VÁLVULAS DE CONTROLE'
        elif 'M' in code_a1[first_element_list]:
            name_sheet = 'PERFIS E ELEMENTOS DE FIXAÇÃO'
        else:
            name_sheet = 'OUTROS'
        if len(name_sheet) > 31:
            name_sheet = name_sheet[:30]
        if not name_sheet in names_sheets:
            names_sheets[name_sheet] = []

        names_sheets[name_sheet].append(code_a1)
    return dict(sorted(names_sheets.items(), reverse=True))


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
    # for sheet_name in list_sheets:
    #     wb_abas = xw.Book(dir_wb_abas, update_links=False)
    #
    #     wb_abas.sheets.add(sheet_name)
    #     new_sheet_created = wb_abas.sheets[sheet_name]
    #     sheet_base.range((1, 1), (9, max_column_sheet_base)).copy(new_sheet_created.range((1, 1), (9, max_column_sheet_base)))
    #     new_sheet_created.range('C5:D6').value = sheet_name
    #     #new_sheet_created.range(f'F10:A15000').number_format = '0'
    #     wb_abas.save()
    #     wb_abas.close()
    #     # wb_base_px = load_workbook(dir_wb_base)
    #     # wb_abas_px = load_workbook(dir_wb_abas)
    #     # for index_col in range(1, max_column_sheet_base + 1):
    #     #     wb_abas_px[sheet_name].column_dimensions[get_column_letter(index_col)].width = wb_base_px.worksheets[1].column_dimensions[get_column_letter(index_col)].width
    #     # wb_abas_px.save(dir_wb_abas)

    return xw.Book(dir_wb_abas, update_links=False)


def fix_refs_shit_in_new_sheet(sheet_capa, new_sheet):
    refs_new_sheet = {'C2': 'P38', 'C4': 'P40', 'E2': 'R46', 'E4': 'R43', 'I2': 'X46', 'I4': 'X43', 'F9': 'O4',
                      'G9': 'O5',
                      'H9': 'O6', 'I9': 'O7', 'J9': 'O8'}
    for ref in refs_new_sheet:
        new_sheet[ref].value = f'={sheet_capa.title}!{refs_new_sheet[ref]}'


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
    wb = load_workbook(dir_file_abas)
    ws = wb[sheet_name]

    for row in reversed(range(1, ws.max_row + 1)):
        if any(cell.value not in (None, '') for cell in ws[row]):
            return row + 1  # próxima linha realmente vazia

    return 1  # planilha está completamente vazia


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

    try:
        workbook_ant = load_workbook(dir_file_rev_ant)
        all_df_ant = []  
        for worksheet in workbook_ant.worksheets[1:]:  
            datas_df_ant = pd.DataFrame(worksheet.values)
            df_file_ant = datas_df_ant.loc[9:]
            df_file_ant.columns = list(datas_df_ant.loc[7].values)
            df_file_ant.dropna(how='all', inplace=True)
            df_file_ant = df_file_ant.dropna(subset=['CÓDIGO A1'])
            df_file_ant = df_file_ant.sort_values(by='DESCRIÇÃO COMPLETA')
            if None in list(df_file_ant.columns):
                df_file_ant.drop([None], axis=1, inplace=True)
            all_df_ant.append(df_file_ant)  
        
       
        df_file_ant = pd.concat(all_df_ant, ignore_index=True) if all_df_ant else pd.DataFrame()
        
        workbook_sup = load_workbook(dir_file_rev_sup)
        all_df_sup = []  
        for worksheet in workbook_sup.worksheets[1:]: 
            datas_df_sup = pd.DataFrame(worksheet.values)
            df_file_sup = datas_df_sup.loc[9:]
            df_file_sup.columns = list(datas_df_sup.loc[7].values)
            df_file_sup.dropna(how='all', inplace=True)
            df_file_sup = df_file_sup.sort_values(by='DESCRIÇÃO COMPLETA')
            if None in list(df_file_sup.columns):
                df_file_sup.drop([None], axis=1, inplace=True)
            all_df_sup.append(df_file_sup)
        
      
        df_file_sup = pd.concat(all_df_sup, ignore_index=True) if all_df_sup else pd.DataFrame()
        error_in_cols = verify_num_cols_correct(df_file_ant, df_file_sup, rev_num)
        if not error_in_cols['error']:
            if not debug:
                progress.set_progress(2, 3, 'Fazendo Comparação dos arquivos')
            df_comp_rev = dataframe_comp_rev_with_status_in_cells(df_file_ant, df_file_sup, rev_num)
            order_column_item_in_df_compare_revs(df_comp_rev)
            max_row_comp_rev = df_comp_rev.shape[0]
            info_docs = get_info_docs_lista_material()
            tmp_path, dir_file_new_rev = create_excel_comp_revs(df_comp_rev, dir_file_rev_ant, rev_num, info_docs)
            if not debug:
                progress.set_progress(3, 3, 'Criando arquivo de abas separadas')

            create_excel_sheets_separated(dir_file_new_rev, max_row_comp_rev + line_start_tipicos, tmp_path, info_docs)
            data_return = zip_path(tmp_path)
        else:
            tmp_error = create_path()
            create_txt_file(tmp_error, ',\n'.join(error_in_cols['msg_return']), 'TEM ALGO DE ERRADO COM SEUS ARQUIVOS\n',
                            'error_report.txt')
            data_return = zip_path(tmp_error)
        #return {'status': error_in_cols, 'data_return': data_return}
        return data_return
    except Exception as e:
        print(e)
def order_column_item_in_df_compare_revs(df):
    count_rows = 0
    for index, row in df.iterrows():
        count_rows += 1
        data_cell_json = loads(row[df.columns[0]])
        row[df.columns[0]] = dumps({key_value_cell_comp_rev: count_rows, key_status_cell_comp_rev:
            data_cell_json[key_status_cell_comp_rev]})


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
    index_col_new_rev = num_cols_until_rev0 + rev_num - 1
    new_rev = pd.DataFrame(columns=df_file_ant.columns)
    for index_ant, row in df_file_ant.iterrows():
        search_code_df_sup = df_file_sup.query(f"`{col_coda1_in_df_comp_rev}` == '{row[col_coda1_in_df_comp_rev]}' ")
        if not search_code_df_sup.empty:
            for index_sup, row_search in search_code_df_sup.iterrows():
                if int(row_search[new_rev.columns[-1]]) > 0:
                    value_actual_quant = row[new_rev.columns[-1]]
                    balance = row_search[new_rev.columns[-1]] - row[new_rev.columns[-1]]
                    row[new_rev.columns[index_col_new_rev]] = balance
                    total_sup = row_search['TOTAL NECESSÁRIO DO PROJETO']
                    for index_col, name_col in enumerate(new_rev.columns):
                        if (not index_col in all_index_not_verify_update) or (index_col == index_col_new_rev):
                            status = 'updated' if row_search[new_rev.columns[index_col]] != row[
                                new_rev.columns[index_col]] else 'same'
                            if total_sup == 0 and status == 'updated':
                                status = 'deleted'
                            if total_sup == 0 and status == 'same':
                                status = 'deleted_same'
                            if index_col == index_col_new_rev and (balance == 0 or balance == '0'):
                                status = 'same'
                            row[new_rev.columns[index_col]] = dumps({key_value_cell_comp_rev: row_search[
                                new_rev.columns[index_col]] if index_col != index_col_new_rev else row[
                                new_rev.columns[index_col]], key_status_cell_comp_rev: status})
                        else:
                            row[new_rev.columns[index_col]] = dumps(
                                {key_value_cell_comp_rev: row[new_rev.columns[index_col]],
                                 key_status_cell_comp_rev: 'same'})
                    new_rev = pd.concat([new_rev, row.to_frame().T], ignore_index=True)
                    df_file_sup.drop([index_sup], axis=0, inplace=True)
                    df_file_ant.drop([index_ant], axis=0, inplace=True)
                else:
                    df_file_sup.drop([index_sup], axis=0, inplace=True)
        else:
            balance = 0
            if row[new_rev.columns[-1]] != 0:
                row[new_rev.columns[index_col_new_rev]] = -1 * row[new_rev.columns[-1]]
                row[new_rev.columns[-1]] = 0
                for index_col, name_col in enumerate(new_rev.columns):
                    row[new_rev.columns[index_col]] = dumps(
                        {key_value_cell_comp_rev: row[new_rev.columns[index_col]], key_status_cell_comp_rev: 'deleted'})
                new_rev = new_rev.append(row)
            else:
                row[new_rev.columns[index_col_new_rev]] = 0
                for index_col, name_col in enumerate(new_rev.columns):
                    row[new_rev.columns[index_col]] = dumps(
                        {key_value_cell_comp_rev: row[new_rev.columns[index_col]], key_status_cell_comp_rev: 'deleted'})
                new_rev = new_rev.append(row)
            df_file_ant.drop([index_ant], axis=0, inplace=True)

    if not df_file_ant.empty:
        for index, row in df_file_ant.iterrows():
            row[df_file_ant.columns[index_col_new_rev]] = -1 * row[new_rev.columns[-1]]
            row[new_rev.columns[-1]] = 0
            for index_col, name_col in enumerate(df_file_ant.columns):
                row[df_file_ant.columns[index_col]] = dumps(
                    {key_value_cell_comp_rev: row[df_file_ant.columns[index_col]],
                     key_status_cell_comp_rev: 'deleted'})
            new_rev = new_rev.append(row)
    if not df_file_sup.empty:
        for index, row in df_file_sup.iterrows():
            row[df_file_sup.columns[index_col_new_rev]] = row[df_file_sup.columns[-1]]
            total_sup = row['TOTAL']
            for index_col, name_col in enumerate(df_file_ant.columns):
                value = row[df_file_sup.columns[index_col]] if (not index_col in all_index_cols_rev) or (
                            index_col == index_col_new_rev) else 0 if index_col < index_col_new_rev else None
                status = 'new'
                if total_sup == 0:
                    status = 'new_deleted'
                row[df_file_sup.columns[index_col]] = dumps(
                    {key_value_cell_comp_rev: value, key_status_cell_comp_rev: status})
            new_rev = new_rev.append(row)
    return new_rev


def create_ref_dates_in_rev_cols(wb):
    """
    Cria a referencia de datas das colunas de revisao
    Parameters
    ----------
    wb: arquivo excel(workbook)

    Returns
    -------

    """
    dict_refs = {6: 4, 7: 5, 8: 6, 9: 7, 10: 8}
    sheet_rev_control = wb.worksheets[1]
    capa = wb.worksheets[0]
    for col_num in dict_refs:
        sheet_rev_control.cell(row=9, column=col_num).value = datetime.now().strftime('%d/%m/%Y')


def create_ref_dates_in_rev_cols_xlwings(wb):
    """
    Cria a referencia de datas das colunas de revisao
    Parameters
    ----------
    wb: arquivo excel(workbook)

    Returns
    -------

    """
    dict_refs = {6: 4, 7: 5, 8: 6, 9: 7, 10: 8}
    sheet_rev_control = wb.sheets[1]
    capa = wb.sheets[0]
    for col_num in dict_refs:
        sheet_rev_control.range((9, col_num)).value = f'={capa.name}!O{dict_refs[col_num]}'


def create_excel_comp_revs(df_comp_rev, dir_file_rev_ant, rev_num, info_docs=None):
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
    tmp = create_path()
    path_capa = info_docs['path_capa']
    path_template = info_docs['path_template']
    path_capa = copy2(path_capa, tmp)
    path_template = copy2(path_template, tmp)
    append_capa_to_template(path_template, path_capa)

    # wb_rev_ant = xw.Book(dir_file_rev_ant, update_links=False)
    # wb_new_rev = xw.Book()
    # wb_rev_ant.sheets['CAPA'].api.Copy(Before=wb_new_rev.sheets(1).api)
    # sheet_rev_ant = wb_rev_ant.sheets(2)
    # sheet_rev_ant.range((1, 1), (9, 11)).copy(wb_new_rev.sheets(2).range((1, 1), (9, 11)))
    #
    name_file_ant = dir_file_rev_ant.split('\\')[-1].split('.')[0]
    dir_file_new_rev = os.path.join(tmp, f"{name_file_ant}_rev{rev_num}.xlsx")
    # wb_rev_ant.close()
    # wb_new_rev.save(dir_file_new_rev)

    # wb_new_rev.app.quit()

    wb_new_rev_px = xw.Book(path_template, update_links=False)
    sheet_new_rev_px = wb_new_rev_px.sheets[1]
    for index_col in range(1, 11 + 1):
        sheet_new_rev_px.range(get_column_letter(index_col) + ":" + get_column_letter(index_col)).column_width = \
        index_cols_with_width[index_col] if index_col in index_cols_with_width.keys() else 10
    index_row = line_start_tipicos
    for index, row in df_comp_rev.iterrows():
        for index_col, col in enumerate(row.index):
            datas_cell = loads(str(row[col]))
            color_bg = "FFFFFF" if 'same' in datas_cell[key_status_cell_comp_rev] else "FFFF99"
            font_cells = Font(name='Tahoma', size=10,
                              strikethrough=True if 'deleted' in datas_cell[key_status_cell_comp_rev] else False)
            index_col = index_col + 1
            align_center = -4108
            align_left = -4131
            cell = sheet_new_rev_px.range((index_row, index_col))
            cell.value = datas_cell[key_value_cell_comp_rev]
            cell.api.Borders.Weight = 2
            cell.api.Borders.LineStyle = 1
            cell.api.Borders.ColorIndex = 1
            cell.color = color_bg
            cell.api.Font.Name = font_cells.name
            cell.api.Font.Size = font_cells.size
            cell.api.Font.Strikethrough = font_cells.strikethrough
            cell.api.HorizontalAlignment = align_center if index_col != 4 else align_left
            cell.api.VerticalAlignment = align_center
            cell.api.WrapText = True
        index_row += 1
    # sheet_new_rev_px.api.PageSetup.PrintArea = f"A1:{get_column_letter(sheet_new_rev_px.cells.last_cell.column)}{df_comp_rev.shape[0] + line_start_tipicos - 1}"
    sheet_new_rev_px.name = 'Lista Materiais'
    input_data_lista_material_revisao(wb_new_rev_px, rev_num)
    fill_datas_xlwings(rev_num, wb_new_rev_px.sheets[1])
    fill_info_docs_in_document(0, wb_new_rev_px.sheets[1], info_docs)
    # create_ref_dates_in_rev_cols_xlwings(wb_new_rev_px)
    wb_new_rev_px.app.read_only = False
    wb_new_rev_px.save(dir_file_new_rev)
    wb_new_rev_px.close()
    # wb_new_rev_px.api.quit()
    return tmp, dir_file_new_rev


def input_data_lista_material_revisao(wb, rev_info):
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
    sheet = wb.sheets[1]
    dict_col_rev = dict_revision_lista_materiais.copy()
    sheet[dict_col_rev[rev_info]].value = datetime.now().strftime('%d/%m/%Y')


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
    if len(df_file_ant.columns) != 11:
        error = True
        msg_return.append('Arquivo de revisão anterior é invalido')
    if len(df_file_sup.columns) != 11:
        error = True
        msg_return.append('Arquivo de revisão superior é invalido')
    if not error:
        num_cols_should_have = 6 + rev_num - 1
        num_last_column_df_ant = discover_last_column_completed(df_file_ant)
        if num_cols_should_have != num_last_column_df_ant:
            error = True
            msg_return.append('O arquivo de revisão anterior não condiz com a revisão selecionada')
        num_last_column_df_sup = discover_last_column_completed(df_file_sup)
        if num_last_column_df_sup != num_cols_until_rev0:
            error = True
            msg_return.append('O arquivo de revisão superior está em uma revisão diferente da esperada')
    return {'error': error, 'msg_return': msg_return}


def discover_last_column_completed(df):
    """
    Pega o index da ultima coluna que foi preenchida
    Parameters
    ----------
    df: DataFrame que quer ver a ultima coluna q esta preenchida

    Returns
    -------
    Index da ultima coluna preenchida
    """
    for index, row in df.iterrows():
        for index_col, col in enumerate(row.index):
            if row[col] == None:
                num_last_column = index_col
                return num_last_column


def verifica_iniciais_person(inicial):
    search_inicial = TbPerson.objects.filter(tb_per_initials=inicial, tb_per_status=1)
    id_person = None
    if search_inicial:
        id_person = search_inicial[0].pk
    return id_person


def update_or_register_doc_gerar_tipicos(dados_doc, ObjOs):
    """
    Cria ou Atualiza um documento de detalhes de tipicos
    Parameters
    ----------
    dados_doc: dados do documento que vem do front
    ObjOs: Os selecionada

    Returns
    -------
    mensagem de retorno
    """
    ObjTipoDoc = TbTipoDocDetalhesTipicos.objects.get(tb_td_dt_nome=dados_doc['tipo_doc'])
    ObjStatus = TbStatus.objects.get(pk=dados_doc['status'])
    data_in_datetime = datetime.strptime(dados_doc['data'], "%Y-%m-%d")
    try:
        ObjFinalidade = TbFinalidade.objects.get(pk=dados_doc['finalidade'])
    except:
        ObjFinalidade = None
    error = False
    id_doc = None
    if dados_doc['doc_selected']:
        ObjDadosDoc = TbDocumentosDetalhesTipicos.objects.get(pk=dados_doc['doc_selected'])
        ObjDadosDoc.tb_doc_dt_id_os = ObjOs
        ObjDadosDoc.tb_doc_dt_id_tipo_doc = ObjTipoDoc
        ObjDadosDoc.tb_doc_dt_desc_doc = dados_doc['desc_doc']
        ObjDadosDoc.tb_doc_dt_num_doc = dados_doc['num_doc']
        ObjDadosDoc.tb_doc_dt_num_cliente = dados_doc['num_cliente']
        ObjDadosDoc.tb_doc_dt_rev_a1 = dados_doc['rev_a1']
        ObjDadosDoc.tb_doc_dt_rev_cliente = dados_doc['rev_cliente']
        ObjDadosDoc.tb_doc_dt_data = data_in_datetime
        ObjDadosDoc.tb_doc_dt_desc_rev = dados_doc['desc_rev']
        ObjDadosDoc.tb_doc_dt_id_status = ObjStatus
        ObjDadosDoc.tb_doc_dt_id_person_elab = dados_doc['elaborado']
        ObjDadosDoc.tb_doc_dt_id_person_verif = dados_doc['verificado']
        ObjDadosDoc.tb_doc_dt_id_person_aprov = dados_doc['aprovado']
        ObjDadosDoc.tb_doc_dt_desc_tipo = dados_doc['desc_tipo']
        ObjDadosDoc.tb_doc_dt_desc_area = dados_doc['desc_area']
        ObjDadosDoc.tb_doc_dt_id_finalidade = ObjFinalidade
        ObjDadosDoc.save()
        id_doc = ObjDadosDoc.pk
        msg_return = f"Documento {dados_doc['num_doc']} atualizado com sucesso!!"
    else:
        search_doc_exists = TbDocumentosDetalhesTipicos.objects.filter(tb_doc_dt_id_os=ObjOs,
                                                                       tb_doc_dt_num_doc=dados_doc['num_doc'])
        if not search_doc_exists:
            ObjDadosDoc = TbDocumentosDetalhesTipicos(tb_doc_dt_id_os=ObjOs, tb_doc_dt_id_tipo_doc=ObjTipoDoc,
                                                      tb_doc_dt_desc_doc=dados_doc['desc_doc'],
                                                      tb_doc_dt_num_doc=dados_doc['num_doc'],
                                                      tb_doc_dt_desc_area=dados_doc['desc_area'],
                                                      tb_doc_dt_desc_tipo=dados_doc['desc_tipo'],
                                                      tb_doc_dt_num_cliente=dados_doc['num_cliente'],
                                                      tb_doc_dt_rev_a1=dados_doc['rev_a1'],
                                                      tb_doc_dt_rev_cliente=dados_doc['rev_cliente'],
                                                      tb_doc_dt_data=data_in_datetime,
                                                      tb_doc_dt_desc_rev=dados_doc['desc_rev'],
                                                      tb_doc_dt_id_status=ObjStatus,
                                                      tb_doc_dt_id_person_elab=dados_doc['elaborado'],
                                                      tb_doc_dt_id_person_verif=dados_doc['verificado'],
                                                      tb_doc_dt_id_finalidade=ObjFinalidade,
                                                      tb_doc_dt_id_person_aprov=dados_doc['aprovado'])
            ObjDadosDoc.save()
            id_doc = ObjDadosDoc.pk
            msg_return = f"Documento {dados_doc['num_doc']} criado com sucesso!!"
        else:
            msg_return = 'Já existe um documento com esse número relacionado a essa OS'
            error = True
    search_notas_exists_in_doc = TbNotasDocDetalhesTipicos.objects.filter(tb_notas_doc_dt_id_doc=ObjDadosDoc)
    if search_notas_exists_in_doc:
        for ObjNotasExists in search_notas_exists_in_doc:
            ObjNotasExists.delete()
    for nota in dados_doc['notas']:
        NewObjNota = TbNotasDocDetalhesTipicos(tb_notas_doc_dt_id_doc=ObjDadosDoc, tb_notas_doc_dt_nota=nota)
        NewObjNota.save()
    return {'error': error, 'msg_return': msg_return, 'id_doc': id_doc}


def create_dict_dados_doc_front(ObjDadosDoc):
    sigla_person_elaborado = TbPerson.objects.get(pk=ObjDadosDoc.tb_doc_dt_id_person_elab).tb_per_initials
    sigla_person_verificado = TbPerson.objects.get(pk=ObjDadosDoc.tb_doc_dt_id_person_verif).tb_per_initials
    sigla_person_aprovado = TbPerson.objects.get(pk=ObjDadosDoc.tb_doc_dt_id_person_aprov).tb_per_initials
    data = ObjDadosDoc.tb_doc_dt_data.strftime('%Y-%m-%d')
    return {
        'tipo_doc': ObjDadosDoc.tb_doc_dt_id_tipo_doc.tb_td_dt_nome,
        'desc_doc': ObjDadosDoc.tb_doc_dt_desc_doc,
        'num_cliente': ObjDadosDoc.tb_doc_dt_num_cliente,
        'notas': [ObjNota.tb_notas_doc_dt_nota for ObjNota in
                  TbNotasDocDetalhesTipicos.objects.filter(tb_notas_doc_dt_id_doc=ObjDadosDoc)],
        'rev_a1': ObjDadosDoc.tb_doc_dt_rev_a1,
        'rev_cliente': ObjDadosDoc.tb_doc_dt_rev_cliente,
        'status': ObjDadosDoc.tb_doc_dt_id_status.pk,
        'data': data,
        'desc_rev': ObjDadosDoc.tb_doc_dt_desc_rev,
        'elaborado': {'sigla': sigla_person_elaborado, 'id': ObjDadosDoc.tb_doc_dt_id_person_elab},
        'verificado': {'sigla': sigla_person_verificado, 'id': ObjDadosDoc.tb_doc_dt_id_person_verif},
        'aprovado': {'sigla': sigla_person_aprovado, 'id': ObjDadosDoc.tb_doc_dt_id_person_aprov}
    }

def lista_contem_outros_itens(lista_maior, lista_menor):
    return all(item in lista_maior for item in lista_menor)


def insert_datas_bloco_capa(attribs, ObjDoc, folha_num):
    """
    Utilizada para preencher os dados da capa
    Parameters
    ----------
    attribs: Atributos para inserir seus determinados valores
    ObjDoc: Documento selecionado no front
    folha_num: numero da folha que vai dentro do arquivo

    Returns
    -------
    None
    """
    for attrib in attribs:
        if attrib.TagString == 'T7':
            attrib.TextString = folha_num
        elif attrib.TagString == 'T2':
            attrib.TextString = ObjDoc.tb_doc_dt_id_os.tb_os_p_projeto
        elif attrib.TagString == 'T6':
            attrib.TextString = ObjDoc.tb_doc_dt_num_doc
        elif attrib.TagString == 'T4':
            attrib.TextString = ObjDoc.tb_doc_dt_desc_doc if ObjDoc.tb_doc_dt_desc_doc else ''
        elif attrib.TagString == 'T12':
            attrib.TextString = ObjDoc.tb_doc_dt_id_os.tb_os_p_num
        elif attrib.TagString == 'T13':
            ObjPerson = TbPerson.objects.get(pk=ObjDoc.tb_doc_dt_id_person_elab)
            attrib.TextString = ObjPerson.tb_per_initials
        elif attrib.TagString == 'T14':
            ObjPerson = TbPerson.objects.get(pk=ObjDoc.tb_doc_dt_id_person_verif)
            attrib.TextString = ObjPerson.tb_per_initials
        elif attrib.TagString == 'T15':
            ObjPerson = TbPerson.objects.get(pk=ObjDoc.tb_doc_dt_id_person_aprov)
            attrib.TextString = ObjPerson.tb_per_initials
        elif attrib.TagString == 'T16':
            attrib.TextString = ObjDoc.tb_doc_dt_data.strftime('%d/%m/%Y')
        elif attrib.TagString == 'T17':
            attrib.TextString = ObjDoc.tb_doc_dt_rev_a1
        elif attrib.TagString == 'T19':
            attrib.TextString = ObjDoc.tb_doc_dt_num_cliente if ObjDoc.tb_doc_dt_num_cliente else ''
        elif attrib.TagString == 'T20':
            attrib.TextString = ObjDoc.tb_doc_dt_rev_cliente


def insert_datas_bloco_baixo(attribs, ObjDoc, folha_num):
    """
    Preenche os dados de um bloco especifico que geralmente é localizado na parte inferior dos tipicos
    Parameters
    ----------
    attribs: atributos que a função vai atribuir o valor
    ObjDoc: Documento selecionado para utilizar de seus dados
    folha_num: Numero da folha

    Returns
    -------
    None
    """
    for attrib in attribs:
        if attrib.TagString == num_client_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_num_cliente if ObjDoc.tb_doc_dt_num_cliente else ''
        elif attrib.TagString == folha_dwg:
            attrib.TextString = folha_num
        elif attrib.TagString == data_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_data.strftime('%d/%m/%Y')
        elif attrib.TagString == projeto_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_id_os.tb_os_p_projeto
        elif attrib.TagString == cliente_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_id_os.tb_os_p_cliente
        elif attrib.TagString == tipico_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_desc_doc


def insert_datas_bloco_cima(attribs, ObjDoc, quant=0):
    """
    Preenche os dados de um bloco especifico que geralmente é localizado na parte superior dos tipicos
    Parameters
    ----------
    attribs: atributos que a função vai atribuir o valor
    ObjDoc: Documento selecionado para utilizar de seus dados

    Returns
    -------
    None
    """
    for attrib in attribs:
        if attrib.TagString == num_doc_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_num_doc
        elif attrib.TagString == rev_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_rev_a1
        # elif attrib.TagString == desc_dwg:
        #    attrib.TextString = ObjDoc.tb_doc_dt_desc_doc if ObjDoc.tb_doc_dt_desc_doc else ''
        elif attrib.TagString == projeto_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_id_os.tb_os_p_projeto
        elif attrib.TagString == cliente_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_id_os.tb_os_p_cliente
        elif attrib.TagString == quant_dwg and quant != 0:
            attrib.TextString = quant


def insert_datas_bloco_capa_a1(attribs, ObjDoc, folha_num):
    for attrib in attribs:
        if attrib.TagString == tipo_doc_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_id_tipo_doc.tb_td_dt_nome
        elif attrib.TagString == area_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_id_os.tb_os_p_projeto
        elif attrib.TagString == desc_doc_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_desc_doc if ObjDoc.tb_doc_dt_desc_doc else ''
        elif attrib.TagString == num_client_capa_a1_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_num_cliente if ObjDoc.tb_doc_dt_num_cliente else ''
        elif attrib.TagString == rev_client_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_rev_cliente
        elif attrib.TagString == num_doc_capa_a1_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_num_doc
        elif attrib.TagString == rev_a1_capa_a1_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_rev_a1
        elif attrib.TagString == folha_dwg:
            attrib.TextString = folha_num
        elif attrib.TagString == desenhista_dwg:
            ObjPerson = TbPerson.objects.get(pk=ObjDoc.tb_doc_dt_id_person_elab)
            attrib.TextString = ObjPerson.tb_per_initials
        elif attrib.TagString == verificador_dwg:
            ObjPerson = TbPerson.objects.get(pk=ObjDoc.tb_doc_dt_id_person_verif)
            attrib.TextString = ObjPerson.tb_per_initials
        elif attrib.TagString == aprovador_dwg:
            ObjPerson = TbPerson.objects.get(pk=ObjDoc.tb_doc_dt_id_person_aprov)
            attrib.TextString = ObjPerson.tb_per_initials
        elif attrib.TagString == data_desenho_dwg:
            attrib.TextString = ObjDoc.tb_doc_dt_data.strftime('%d/%m/%Y')


@shared_task(bind=True, name='eletrica.register_file_block_insert')
def register_file_block_insert(self, file, bloco, debug=False):
    """
    Registra os blocos de inserção e transforma eles em imagem para exibição no front
    Parameters
    ----------
    ----------
    file: Diretorio do arquivo enviado no front
    bloco: Bloco que esse arquivo está sendo inserido
    debug: Controle de debug do celery

    Returns
    -------
    Mensagem de status do que foi ocorrido dentro da função
    """
    if not debug:
        progress = ProgressRecorder(register_file_block_insert)
        progress.set_progress(1, 3, 'Verificando diretorios!')
    if not os.path.exists(dir_path_gerenciar_tipicos):
        os.mkdir(dir_path_gerenciar_tipicos)
    path_blocks = os.path.join(dir_path_gerenciar_tipicos, name_path_block_gerenciar_tipicos)
    if not os.path.exists(path_blocks):
        os.mkdir(path_blocks)
    name_file = f'{bloco}.dwg'
    dir_file = os.path.join(path_blocks, name_file)
    if not debug:
        progress.set_progress(2, 3, 'Colocando o arquivo no diretorio especifico!')
    if os.path.exists(dir_file):
        for file_in_path in os.listdir(path_blocks):
            if bloco in file_in_path:
                os.remove(os.path.join(path_blocks, file_in_path))
    shutil.move(file, dir_file)
    if not debug:
        progress.set_progress(3, 3, 'Trasformando DWG em imagem')
    dir_img = convert_dwg_for_img([dir_file])
    ObjBlock = TbBlocksTipicosInsercao.objects.get(tb_blocks_in_bloco=bloco) if TbBlocksTipicosInsercao.objects.filter(
        tb_blocks_in_bloco=bloco) else TbBlocksTipicosInsercao(tb_blocks_in_bloco=bloco)
    ObjBlock.tb_blocks_in_file = dir_file
    ObjBlock.tb_blocks_in_img = dir_img
    ObjBlock.save()
    return f'Arquivo do bloco {bloco} salvo com sucesso!!'


@shared_task(bind=True, name='eletrica.register_file_block_insert_band_elet')
def register_file_block_insert_band_elet(self, file, dict_block, debug=False):
    bloco = dict_block['nome_tipico']
    band_ele_selected = dict_block['band_ele_selected']
    if not debug:
        progress = ProgressRecorder(register_file_block_insert_band_elet)
        progress.set_progress(1, 3, 'Verificando diretorios!')
    if not os.path.exists(dir_path_gerenciar_tipicos):
        os.mkdir(dir_path_gerenciar_tipicos)
    path_blocks = os.path.join(dir_path_gerenciar_tipicos, name_path_block_gerenciar_tipicos_band_elet)
    if not os.path.exists(path_blocks):
        os.mkdir(path_blocks)
    name_file = f'{bloco}.dwg'
    dir_file = os.path.join(path_blocks, name_file)
    if not debug:
        progress.set_progress(2, 3, 'Colocando o arquivo no diretorio especifico!')
    if os.path.exists(dir_file):
        for file_in_path in os.listdir(path_blocks):
            if bloco in file_in_path:
                os.remove(os.path.join(path_blocks, file_in_path))
    shutil.move(file, dir_file)
    if not debug:
        progress.set_progress(3, 3, 'Trasformando DWG em imagem')
    dir_img = convert_dwg_for_img([dir_file])
    if band_ele_selected != 'null':
        ObjBlock = TbBlocksTipicosBandElet.objects.get(tb_block_tip_be_id=band_ele_selected)
        query_verify_name_exists = TbBlocksTipicosBandElet.objects.filter(Q(tb_block_tip_be_name=bloco),
                                                                          ~Q(tb_block_tip_be_id=band_ele_selected))
    else:
        ObjBlock = TbBlocksTipicosBandElet(tb_block_tip_be_name=bloco)
        query_verify_name_exists = TbBlocksTipicosBandElet.objects.filter(tb_block_tip_be_name=bloco)
    if not query_verify_name_exists:
        ObjBlock.tb_block_tip_be_path_dwg = dir_file
        ObjBlock.tb_block_tip_be_path_img = dir_img
        ObjBlock.tb_block_tip_be_hight = float(dict_block['altura_bandeja'] or 0)
        ObjBlock.tb_block_tip_be_width = float(dict_block['largura_bandeja'] or 0)
        ObjBlock.tb_block_tip_be_x_ini_blk = float(dict_block['pos_x_ini'] or 0)
        ObjBlock.tb_block_tip_be_y_ini_blk = float(dict_block['pos_y_ini'] or 0)
        ObjBlock.tb_block_tip_be_type = 'BANDEJA' if 'B' in str(
            dict_block['tipo_bandeja_eletrocalha']).upper() else 'ELETROCALHA'
        ObjBlock.tb_block_tip_be_first_blk = 1 if 'S' in dict_block['primeiro_bloco'] else 0
        ObjBlock.tb_block_tip_be_first_blk_x = float(dict_block['pos_x_insert'] or 0)
        ObjBlock.tb_block_tip_be_first_blk_y = float(dict_block['pos_y_insert'] or 0)
        ObjBlock.save()
        msg_return = f'Arquivo do bloco {bloco} salvo com sucesso!!'
        status = True
    else:
        msg_return = f'Ja temos um bloco com esse nome no nosso banco!!'
        status = False
    return {'msg_return': msg_return, 'status': status}


def return_block_file(key):
    block = 'CABEÇALHO'
    if key == 'block_celula':
        block = 'CELULA'
    elif key == 'block_tag':
        block = 'TAG'
    elif key == 'block_linha':
        block = 'LINHA'
    elif key == 'block_corpo':
        block = 'CORPO'
    elif key == 'block_indicador':
        block = 'INDICADOR'
    elif key == 'block_chumbador':
        block = 'CHUMB_CABECALHO'
    elif key == 'block_chumb_linha':
        block = 'CHUMB_LINHA'
    elif key == 'block_indice_linha':
        block = 'INDICE_LINHA'
    return block


def converte_gerenciar_tipicos(dwg):
    """
    Função de conversão de DWG para PDF
    Input: STR
        arq: Caminho completo do arquivo que será verificado
    Returns: STR
        path: caminho do arquivo convertido
        '': Erro de conversão
    """
    dsapp = Dispatch('DraftSight.Application', pythoncom.CoInitialize())  # Abre o Draft Sight
    pdf = dwg.replace('.dwg', ".pdf")
    dsdoc = dsapp.OpenDocument2(dwg, 0, 0)  # Default, Default.
    name = [x.Name for x in dsdoc.GetSheets()[:2]][0]  # Pega apenas o primeiro
    # Obtem o texto do layout se existir, se não obtem o texto do modelo.
    dsdoc.GetSheet(name).Activate()
    # alterar todos os textos para o text_type
    settings = dsapp.GetPrintManager()
    settings.SetSheets([name])
    settings.Printer = 'PDF'
    settings.Quality = 2  # Normal 300dpi
    settings.PaperSize = 'ISO_expand_A3_(420.00_x_297.00_MM)'
    settings.SetPrintMargins(2, 2, 2, 2)  # Pode dar problema na área de impressão
    settings.Orientation = 0  # Portrait
    settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
    # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
    settings.ScaleToFit = True
    settings.PrintOnCenter = True
    settings.PrintSheetLast = True
    settings.HideGeometryOnSheet = False
    settings.PrintOut(1, pdf)  # N copies.
    pdfs = pdf

    # Fecha todos os documentos que tem o mesmo nome básico.
    time_close = time()
    done = False

    while True:
        doc_list = dsapp.GetDocuments()
        dtime = time() - time_close
        if not doc_list or dtime > 30 or done:
            break

        if type(doc_list) != list:
            doc_list = [doc_list]
        for close_this in doc_list:
            for c in close_this[::-1]:
                # print(c.GetPathName())
                if c.GetPathName():
                    if os.path.basename(dwg) in c.GetPathName():
                        dsapp.CloseDocument(c.GetPathName(), False)
                        done = False
                    elif 'NONAME_0' in c.GetPathName():
                        done = True
                        break
            if done:
                break
    return pdfs


def dwg_to_list_pdf_gerenciar_tipicos(list_of_files):
    """
    Função para converter o que estiver no diretório tudo para PDF
    :param list_of_files: list() lista com os caminhos absolutos
    :return: tuple() lista caom caminhos e lista de errors
    """
    list_of_pdfs = []
    list_of_errors = ''
    for file in list_of_files:  # Se for DWG
        try:
            pdfs = converte_gerenciar_tipicos(file)
            list_of_pdfs.append(pdfs)
        except Exception as Ex:
            list_of_errors += f"O DOC {file} nao foi convertido! Error {Ex}\n"
    return list_of_pdfs, list_of_errors


def convert_dwg_for_img(dir_file):
    list_of_pdf, list_of_errors = dwg_to_list_pdf_gerenciar_tipicos(dir_file)
    dir_img = ''
    for indx, pdf in enumerate(list_of_pdf):
        try:
            page = convert_from_path(pdf_path=pdf, poppler_path=poppler_path)[0]
            fileimg = dir_file[0].replace('.dwg', '.jpg')
            page.save(fileimg, "JPEG")
            dir_img = fileimg
        except Exception as e:
            print()
    return dir_img


def controle_tipicos_materiais_os(ObjOs):
    """
    Monta um dicionario todo modelado com os dados de controle de típicos registrados
    Parameters
    ----------
    ObjOs: Os selecionada pelo usuario

    Returns
    -------
    O dicionario
    """
    all_objs_mats_cods = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_os=ObjOs)
    col_mat = 'Materiais'
    list_header_table = []
    dict_mat_desc = {}
    for ObjMatCode in all_objs_mats_cods:
        list_header_table.append(ObjMatCode.tb_gt_mt_cd_id_area.tb_gt_areas_nome)
    list_header_table = list(set(list_header_table))
    list_header_table.insert(0, col_mat)
    dict_table_return = {col: [] for col in list_header_table}
    all_objs_mats = TbGerenciarTipicosMateriais.objects.all()
    for ObjMat in all_objs_mats:
        search_objs_mats_code_os = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_os=ObjOs,
                                                                              tb_gt_mt_cd_id_mat=ObjMat)
        if search_objs_mats_code_os:
            dict_table_return[col_mat].append(ObjMat.tb_gt_mat_nome)
            areas_use = []
            for ObjMatCode in search_objs_mats_code_os:
                dict_table_return[ObjMatCode.tb_gt_mt_cd_id_area.tb_gt_areas_nome].append(
                    ObjMatCode.tb_gt_mt_cd_cod_mat)
                areas_use.append(ObjMatCode.tb_gt_mt_cd_id_area.tb_gt_areas_nome)
                dict_mat_desc[ObjMatCode.tb_gt_mt_cd_cod_mat] = verify_material_code_controle_tipicos(
                    ObjMatCode.tb_gt_mt_cd_cod_mat, desc=True)
            for col in dict_table_return:
                if col != col_mat:
                    if not col in areas_use:
                        dict_table_return[col].append('-')
    return dict_table_return, dict_mat_desc


def verify_material_code_controle_tipicos(material_code, desc=False):
    ok = False
    search_material = TbMaterial.objects.filter(material_code=material_code)
    if search_material.exists():
        ok = True
        if desc:
            search_material = search_material[first_element_queryset]
            return search_material.material_long_desc
    return ok


def convert_empty_str_for_none(string):
    try:
        string = float(string)
    except ValueError:
        if string == 'null' or string == '':
            return None
        else:
            return string


@shared_task(bind=True, name='eletrica.register_file_template_gt')
def register_files_templates_gerenciar_tipicos(self, list_file_dwg, medidas, id_chumb, quant_chumb, fix_perfil,
                                               datas_mats, vista_planta, debug=False):
    """
    Registra o TEMPLATE no diretorio específico e transforma ele em imagem para exibição no front
    Parameters

    :param self: filha de shared task
    :param list_file_dwg: Diretorio do arquivo enviado pelo front
    :param datas_items: Dados respectivos aos items do arquivo
    :param debug: Controla o modo debug do celery
    :return: str() string de status
    """
    if not debug:
        progress = ProgressRecorder(register_files_templates_gerenciar_tipicos)
        progress.set_progress(1, 3, 'Verificando diretorios!')
    if not os.path.exists(dir_path_gerenciar_tipicos):
        os.mkdir(dir_path_gerenciar_tipicos)
    dir_path_blocks = os.path.join(dir_path_gerenciar_tipicos, dir_blocks)
    if not os.path.exists(dir_path_blocks):
        os.mkdir(dir_path_blocks)
    dir_path_templates = os.path.join(dir_path_blocks, name_path_templates_gerenciar_tipicos)
    if not os.path.exists(dir_path_templates):
        os.mkdir(dir_path_templates)
    index = 0
    name_chumb = None if (id_chumb == 0 or id_chumb == '0') else id_chumb
    for tipico_name, file_dwg in list_file_dwg.items():
        index += 1
        new_dir_file = os.path.join(dir_path_templates, f"{tipico_name}.dwg")
        if not debug:
            progress.set_progress(index, len(list_file_dwg),
                                  f'Colocando o arquivo {tipico_name} no diretorio especifico!')
        if os.path.exists(new_dir_file):
            for file_in_path in os.listdir(dir_path_templates):
                if tipico_name in file_in_path:
                    os.remove(os.path.join(dir_path_templates, file_in_path))
        shutil.move(file_dwg, new_dir_file)
        if not debug:
            progress.set_progress(index, len(list_file_dwg), f'Trasformando {tipico_name} em imagem')
        dir_img = convert_dwg_for_img([new_dir_file])
        template_selected = TbGtTemplates.objects.filter(tb_gt_tem_tipico=tipico_name)

        if fix_perfil:
            tipo_fixacao = fixacao_perfil
        else:
            tipo_fixacao = fixacao_perfilado
        if template_selected.exists():
            ObjTemplate = template_selected[first_element_queryset]
            ObjTemplate.tb_gt_tem_file = new_dir_file
            ObjTemplate.tb_gt_tem_tipico = tipico_name
            ObjTemplate.tb_gt_tem_img_template = dir_img
            ObjTemplate.tb_gt_tem_x_footer = medidas['x_footer']
            ObjTemplate.tb_gt_tem_y_footer = medidas['y_footer']
            ObjTemplate.tb_gt_tem_x_table = medidas['x_table']
            ObjTemplate.tb_gt_tem_y_table = medidas['y_table']
            ObjTemplate.tb_gt_tem_x_logo = medidas['x_logo']
            ObjTemplate.tb_gt_tem_y_logo = medidas['y_logo']
            ObjTemplate.tb_gt_tem_fixacao = tipo_fixacao
            ObjTemplate.tb_gt_tem_quant_chumbs = quant_chumb
            ObjTemplate.tb_gt_tem_chumbs = name_chumb
            ObjTemplate.tb_gt_tem_vista_planta = vista_planta
            search_mats_delete = TbGtTemplatesMats.objects.filter(tb_gt_tem_mt_id_file=ObjTemplate)
            for ObjMatTemplate in search_mats_delete:
                ObjMatTemplate.delete()
        else:
            ObjTemplate = TbGtTemplates(tb_gt_tem_file=new_dir_file, tb_gt_tem_tipico=tipico_name,
                                        tb_gt_tem_img_template=dir_img, tb_gt_tem_x_footer=medidas['x_footer'],
                                        tb_gt_tem_y_footer=medidas['y_footer'], tb_gt_tem_x_table=medidas['x_table'],
                                        tb_gt_tem_y_table=medidas['y_table'], tb_gt_tem_x_logo=medidas['x_logo'],
                                        tb_gt_tem_y_logo=medidas['y_logo'], tb_gt_tem_quant_chumbs=quant_chumb,
                                        tb_gt_tem_fixacao=tipo_fixacao, tb_gt_tem_chumbs=name_chumb,
                                        tb_gt_tem_vista_planta=vista_planta)
        ObjTemplate.save()
        for id_gp in datas_mats:
            ObjGp = TbGerenciarTipicosGrupos.objects.get(pk=id_gp)
            for dict_mat in datas_mats[id_gp]:
                ObjMat = TbGerenciarTipicosMateriais.objects.get(pk=dict_mat['id_mat'])
                ObjMatTemplate = TbGtTemplatesMats(tb_gt_tem_mt_id_file=ObjTemplate, tb_gt_tem_mt_id_mat=ObjMat,
                                                   tb_gt_tem_mt_mat_num=dict_mat['num_item'],
                                                   tb_gt_tem_mt_id_gp=ObjGp, tb_gt_tem_mt_qnt_gp=dict_mat['quant_gp'])
                ObjMatTemplate.save()
    return f'Tipicos cadastrados com sucesso!!'


def reduce_names_cards_dwgs_exists(name):
    return f'{name[:13]}...'


def copy_os_controle_tipicos(ObjOsCopy, ObjOsPaste):
    search_registers_exists_os_paste = TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_os=ObjOsPaste)
    for ObjMatCodeOsPaste in search_registers_exists_os_paste:
        ObjMatCodeOsPaste.delete()
    for ObjMatCodeOsCopy in TbGerenciarTipicosMatsCodes.objects.filter(tb_gt_mt_cd_id_os=ObjOsCopy):
        NewObjMaterial = ObjMatCodeOsCopy
        NewObjMaterial.pk = None
        NewObjMaterial.tb_gt_mt_cd_id_os = ObjOsPaste
        NewObjMaterial.save()
    return f'Materiais da OS {ObjOsCopy.tb_os_p_num} copiados para a OS {ObjOsPaste.tb_os_p_num}!!'


def register_controle_tipicos_os(datas_front, ObjOs: TbOsProjeto):
    ObjItem = None
    if datas_front['item']:
        ObjItem = TbGerenciarTipicosItemsSusFix.objects.get(pk=datas_front['item'])
        ObjTipo = ObjItem.tb_gt_items_sus_id_tipo
    else:
        ObjTipo = TbGerenciarTipicosTiposSusFix.objects.get(pk=datas_front['tipo'])
    search_controle_tp_os = TbControleTipicosOs.objects.filter(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=datas_front['sus'])
    if search_controle_tp_os:
        ObjControleTipicosOs = search_controle_tp_os[first_element_queryset]
        action = 'atualizado'
    else:
        ObjControleTipicosOs = TbControleTipicosOs(tb_ct_os_id_os=ObjOs, tb_ct_os_sus=datas_front['sus'])
        action = 'criado'
    ObjControleTipicosOs.tb_ct_os_id_item = ObjItem
    ObjControleTipicosOs.tb_ct_os_id_tipo = ObjTipo
    ObjControleTipicosOs.save()
    return f'Controle de tipicos na OS {ObjOs.tb_os_p_num} {action} com sucesso!!'


def register_update_tipo_mat_fc(datas_front):
    ObjTipoMatFC = TbTiposMateriaisForca.objects.get(pk=datas_front['tipo_selected']) if datas_front[
        'tipo_selected'] else TbTiposMateriaisForca()
    ObjTipoMatFC.tb_tm_fc_nome = datas_front['nome']
    ObjTipoMatFC.tb_tm_fc_fix = datas_front['fix']
    ObjTipoMatFC.save()
    return f"{datas_front['nome']} salvo!!"


def copy_block(path_block_to_copy, name_file, file_tmp_path=None):
    """
    Funcao para copiar um bloco para uma pasta temporaria
    :param path_block_to_copy: caminho do bloco que se deseja copiar
    :param name_file: nome do bloco que se deseja colar
    :return: caminho do bloco copiado.
    """
    if not file_tmp_path:
        temp_path = create_path()
    else:
        temp_path = file_tmp_path
    path_copy = temp_path + '\\' + name_file
    if path_block_to_copy != path_copy and not os.path.exists(path_copy):
        shutil.copy(path_block_to_copy, path_copy)

    return path_copy


@shared_task(bind=True, name='eletrica.convert_dwgs_in_images_and_register')
def convert_dwgs_in_images_and_register(self, datas_forms, list_files, band_elet_gp={}, debug=False):
    if not debug:
        progress = ProgressRecorder(convert_dwgs_in_images_and_register)
        progress.set_progress(1, 1, 'Preparando diretórios!!')
    if not os.path.exists(dir_path_gerenciar_tipicos):
        os.mkdir(dir_path_gerenciar_tipicos)
    path_talas_chumbs = os.path.join(dir_path_gerenciar_tipicos, datas_forms['tala_chumbs'])
    if not os.path.exists(path_talas_chumbs):
        os.mkdir(path_talas_chumbs)
    for index, file in enumerate(list_files):
        if not debug:
            progress.set_progress(index + 1, len(list_files), 'Convertendo arquivos DWG em imagem!!')
        new_dir_file = os.path.join(path_talas_chumbs, os.path.basename(file))
        shutil.move(file, new_dir_file)
        dir_img = convert_dwg_for_img([new_dir_file])
        ObjTalasChumbs = TbGtFilesTalasChumb() if not datas_forms[
            'id_file_selected'] else TbGtFilesTalasChumb.objects.get(pk=datas_forms['id_file_selected'])
        tipo_tala_chumbs = datas_forms['tala_chumbs']
        ObjTalasChumbs.tb_gt_ftc_tipo = tipo_tala_chumbs
        ObjTalasChumbs.tb_gt_ftc_dir_dwg = new_dir_file
        ObjTalasChumbs.tb_gt_ftc_img_dwg = dir_img
        ObjTalasChumbs.tb_gt_ftc_rodape_x = datas_forms['x_rodape']
        ObjTalasChumbs.tb_gt_ftc_rodape_y = datas_forms['y_rodape']
        ObjTalasChumbs.tb_gt_ftc_tabela_x = datas_forms['x_table']
        ObjTalasChumbs.tb_gt_ftc_tabela_y = datas_forms['y_table']
        ObjTalasChumbs.tb_gt_ftc_logo_x = datas_forms['x_logo']
        ObjTalasChumbs.tb_gt_ftc_logo_y = datas_forms['y_logo']
        ObjTalasChumbs.save()
        if band_elet_gp:
            objects_mat_gp_band_elet = TbGpBandElet.objects.filter(tb_gp_be_id_gt_ftc=ObjTalasChumbs)
            for i in objects_mat_gp_band_elet:
                i.delete()
            obj_ger_mat = TbGerenciarTipicosGpsBandejas.objects.get(pk=list(band_elet_gp.keys())[0])
            objects_mat_gp_band_elet = TbGpBandElet(tb_gp_be_id_gt_ftc=ObjTalasChumbs, tb_gp_be_id_gps_band=obj_ger_mat)
            objects_mat_gp_band_elet.save()
            for key, value in band_elet_gp.items():
                for dicts in band_elet_gp[key]:
                    obj_gtp = TbGerenciarTipicosMateriais.objects.get(pk=dicts['id_mat'])
                    obj_mat_band_elet = TbGpMatBandElet(tb_gp_mbe_id_gt_be=objects_mat_gp_band_elet,
                                                        tb_gp_mbe_item_number=dicts['num_item'],
                                                        tb_gp_mbe_id_gt_mat=obj_gtp)
                    obj_mat_band_elet.save()

        # if tipo_tala_chumbs == 'TALAS':
        #     ObjGroup = TbGerenciarTipicosGrupos.objects.get(tb_gt_gp_id=datas_forms['group_talas'] if datas_forms['group_talas'] else 0)
        #     ObjTalasGroup = TbGtTalasGroup.objects.filter(tb_gt_ta_gr_id_gt_ftc=ObjTalasChumbs)
        #     if ObjTalasGroup.exists():
        #         ObjTalasGroup = ObjTalasGroup[first_element_queryset]
        #         ObjTalasGroup.tb_gt_ta_gr_id_gt_gp = ObjGroup
        #     else:
        #         ObjTalasGroup = TbGtTalasGroup(tb_gt_ta_gr_id_gt_ftc=ObjTalasChumbs, tb_gt_ta_gr_id_gt_gp=ObjGroup)
        #
        #     ObjTalasGroup.save()

    return f"Arquivos de {datas_forms['tala_chumbs']} registrados com sucesso!!"


@shared_task(bind=True, name='eletrica.convert_dwgs_forca_in_images_and_register')
def convert_dwgs_forca_in_images_and_register(self, datas_forms, list_files, debug=False):
    if not debug:
        progress = ProgressRecorder(convert_dwgs_forca_in_images_and_register)
        progress.set_progress(1, 1, 'Preparando diretórios!!')
    if not os.path.exists(dir_path_gerenciar_tipicos):
        os.mkdir(dir_path_gerenciar_tipicos)
    path_talas_chumbs = os.path.join(dir_path_gerenciar_tipicos, 'ALIMENTACAO CARGAS')
    if not os.path.exists(path_talas_chumbs):
        os.mkdir(path_talas_chumbs)
    path_talas_chumbs = os.path.join(path_talas_chumbs, datas_forms['pasta_destino'])
    if not os.path.exists(path_talas_chumbs):
        os.mkdir(path_talas_chumbs)
    for index, file in enumerate(list_files):
        if not debug:
            progress.set_progress(index + 1, len(list_files), 'Convertendo arquivos DWG em imagem!!')
        new_dir_file = os.path.join(path_talas_chumbs, os.path.basename(file))
        shutil.move(file, new_dir_file)
        # list_of_pdf, list_of_errors = dwg_to_list_pdf_gerenciar_tipicos([new_dir_file])
        list_of_pdf = gera_pdf_dwg_forca(new_dir_file)
        dir_img = convert_pdf_jpeg(list_of_pdf, True)
        # dir_img = convert_pdf_to_png(list_of_pdf, path_talas_chumbs)
        ObjForca = TbGtFilesForca() if not datas_forms['id_file_selected'] else TbGtFilesForca.objects.get(
            pk=datas_forms['id_file_selected'])

        nome_arquivo = os.path.basename(new_dir_file)
        nome_arquivo = nome_arquivo.replace(".dwg", "")

        ObjForca.tb_gfsf_nome = nome_arquivo
        ObjForca.tb_gfsf_tipo = datas_forms['tipo_tipico']
        ObjForca.tb_gfsf_dir_dwg = new_dir_file
        ObjForca.tb_gfsf_img_dwg = dir_img
        ObjForca.tb_gfsf_rodape_x = datas_forms['x_rodape']
        ObjForca.tb_gfsf_rodape_y = datas_forms['y_rodape']
        ObjForca.tb_gfsf_tabela_x = datas_forms['x_table']
        ObjForca.tb_gfsf_tabela_y = datas_forms['y_table']
        ObjForca.tb_gfsf_logo_x = datas_forms['x_logo']
        ObjForca.tb_gfsf_logo_y = datas_forms['y_logo']
        ObjForca.save()

    return f"Arquivos registrados com sucesso!!"


@shared_task(bind=True, name='eletrica.convert_dwgs_blocos_in_images_and_register')
def convert_dwgs_blocos_in_images_and_register(self, datas_forms, list_files, debug=False):
    if not debug:
        progress = ProgressRecorder(convert_dwgs_blocos_in_images_and_register)
        progress.set_progress(1, 1, 'Preparando diretórios!!')
    if not os.path.exists(dir_path_gerenciar_tipicos):
        os.mkdir(dir_path_gerenciar_tipicos)
    path_talas_chumbs = os.path.join(dir_path_gerenciar_tipicos, 'BLOCKS')
    if not os.path.exists(path_talas_chumbs):
        os.mkdir(path_talas_chumbs)
    path_talas_chumbs = os.path.join(path_talas_chumbs, 'GERAL')
    if not os.path.exists(path_talas_chumbs):
        os.mkdir(path_talas_chumbs)
    for index, file in enumerate(list_files):
        if not debug:
            progress.set_progress(index + 1, len(list_files), 'Convertendo arquivos DWG em imagem!!')
        new_dir_file = os.path.join(path_talas_chumbs, os.path.basename(file))
        shutil.move(file, new_dir_file)
        # list_of_pdf, list_of_errors = dwg_to_list_pdf_gerenciar_tipicos([new_dir_file])
        list_of_pdf = gera_pdf_dwg_blocos(new_dir_file)
        dir_img = convert_pdf_jpeg(list_of_pdf, True)
        # dir_img = convert_pdf_to_png(list_of_pdf, path_talas_chumbs)
        ObjBlocos = TbGtFilesBlocosTipicos.objects.filter(tb_gfbt_tipo=datas_forms['chaveId']).first()

        if ObjBlocos:
            ObjBlocos.tb_gfbt_img_dwg = dir_img
            ObjBlocos.tb_gfbt_dir_dwg = new_dir_file
            ObjBlocos.tb_gfbt_dist_max_y = float(datas_forms['altura_bloco'])
            ObjBlocos.tb_gfbt_dist_max_x = float(datas_forms['comprimento_bloco'])
            ObjBlocos.tb_gfbt_posicao_insert_x = float(datas_forms['insercao_x_bloco'])
            ObjBlocos.tb_gfbt_posicao_insert_y = float(datas_forms['insercao_y_bloco'])
            ObjBlocos.save()
        else:
            ObjBlocos = TbGtFilesBlocosTipicos(tb_gfbt_tipo=datas_forms['chaveId'], tb_gfbt_img_dwg=dir_img,
                                               tb_gfbt_dir_dwg=new_dir_file,
                                               tb_gfbt_dist_max_x=datas_forms['comprimento_bloco'],
                                               tb_gfbt_dist_max_y=datas_forms['altura_bloco'],
                                               tb_gfbt_posicao_insert_x=datas_forms['insercao_x_bloco'],
                                               tb_gfbt_posicao_insert_y=datas_forms['insercao_y_bloco'])
            ObjBlocos.save()

    return f"Arquivos registrados com sucesso!!"


def gera_pdf_dwg_forca(dwg):
    """
    Função de conversão de DWG para PDF
    Input: STR
        arq: Caminho completo do arquivo que será verificado
    Returns: STR
        path: caminho do arquivo convertido
        '': Erro de conversão
    """
    dsapp = Dispatch('DraftSight.Application', pythoncom.CoInitialize())  # Abre o DraftSight

    try:
        pdf = dwg.replace('.dwg', ".pdf")
        dsdoc = dsapp.OpenDocument2(dwg, 0, 0)  # Default, Default.

        # Configuração de impressão para a área do Model
        settings = dsapp.GetPrintManager()

        # Reseta a impressora para evitar cache de configuração
        settings.Printer = ''
        settings.Printer = 'PDF'

        # Configurações de qualidade e papel
        settings.Quality = 2  # Qualidade 300dpi
        # settings.PaperSize = 'ISO_A4 (210.00 x 297.00 MM)'
        settings.SetPrintMargins(0, 0, 0, 0)  # Margens em mm

        # Configura a orientação para retrato (0) ou paisagem (1)
        settings.Orientation = 1  # 0 para retrato, 1 para paisagem
        print(f"Orientação configurada para: {settings.Orientation}")

        # Define a área de impressão para o Model
        settings.SetPrintRange(0, '', False, 0, 0, 210, 297)
        settings.ScaleToFit = True
        settings.PrintOnCenter = False
        # settings.PrintSheetLast = True
        # settings.HideGeometryOnSheet = False

        # Imprime para o PDF
        print(f"Arquivo: {dwg}, Impressora: {settings.Printer}, Orientação: {settings.Orientation}")
        settings.PrintOut(1, pdf)

    except Exception as e:
        print("Erro durante a conversão:", e)
        return ''  # Retorna string vazia em caso de erro

    # Fecha todos os documentos que têm o mesmo nome básico.
    time_close = time()
    done = False

    while True:
        doc_list = dsapp.GetDocuments()
        dtime = time() - time_close
        if not doc_list or dtime > 30 or done:
            break

        if type(doc_list) != list:
            doc_list = [doc_list]
        for close_this in doc_list:
            for c in close_this[::-1]:
                if c.GetPathName():
                    if os.path.basename(dwg) in c.GetPathName():
                        dsapp.CloseDocument(c.GetPathName(), False)
                        done = False
                    elif 'NONAME_0' in c.GetPathName():
                        done = True
                        break
            if done:
                break
    return pdf


def gera_pdf_dwg_blocos(dwg):
    """
    Função de conversão de DWG para PDF
    Input: STR
        arq: Caminho completo do arquivo que será verificado
    Returns: STR
        path: caminho do arquivo convertido
        '': Erro de conversão
    """
    dsapp = Dispatch('DraftSight.Application', pythoncom.CoInitialize())  # Abre o DraftSight

    try:
        pdf = dwg.replace('.dwg', ".pdf")
        dsdoc = dsapp.OpenDocument2(dwg, 0, 0)  # Default, Default.
        name = [x.Name for x in dsdoc.GetSheets()[:2]][0]  # Pega apenas o primeiro
        # Configuração de impressão para a área do Model
        settings = dsapp.GetPrintManager()
        settings.SetSheets([name])
        settings.Printer = 'PDF'
        settings.Quality = 2  # Normal 300dpi
        settings.PaperSize = 'ISO_expand_A3_(420.00_x_297.00_MM)'
        settings.SetPrintMargins(2, 2, 2, 2)  # Pode dar problema na área de impressão
        settings.Orientation = 0  # Portrait
        settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
        # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
        settings.ScaleToFit = True
        settings.PrintOnCenter = True
        settings.PrintSheetLast = True
        settings.HideGeometryOnSheet = False
        settings.PrintOut(1, pdf)  # N copies.

    except Exception as e:
        print("Erro durante a conversão:", e)
        return ''  # Retorna string vazia em caso de erro

    # Fecha todos os documentos que têm o mesmo nome básico.
    time_close = time()
    done = False

    while True:
        doc_list = dsapp.GetDocuments()
        dtime = time() - time_close
        if not doc_list or dtime > 30 or done:
            break

        if type(doc_list) != list:
            doc_list = [doc_list]
        for close_this in doc_list:
            for c in close_this[::-1]:
                if c.GetPathName():
                    if os.path.basename(dwg) in c.GetPathName():
                        dsapp.CloseDocument(c.GetPathName(), False)
                        done = False
                    elif 'NONAME_0' in c.GetPathName():
                        done = True
                        break
            if done:
                break
    return pdf


def order_chumbs_per_groups(ObjOs, type_chumb='CHUMBADORES'):
    if type_chumb == 'CHUMBADORES':
        all_chumbs = TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='CHUMBADORES')
    else:
        all_chumbs = TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='BAND_ELET')
    list_groups = list(
        set([os.path.basename(ObjChumbs.tb_gt_ftc_dir_dwg).split('_')[0].replace('.dwg', '') for ObjChumbs in
             all_chumbs]))
    dict_return = {gp: [] for gp in list_groups}
    for ObjChumbs in all_chumbs:
        name_file = os.path.basename(ObjChumbs.tb_gt_ftc_dir_dwg)
        for gp in list_groups:
            if gp in name_file:
                exists_in_os = False
                search_file_in_os = TbGtChumbsOs.objects.filter(tb_gt_c_os_id_os=ObjOs, tb_gt_c_os_id_chumb=ObjChumbs)
                if search_file_in_os:
                    exists_in_os = True
                dict_return[gp].append({'name_file': name_file, 'id_file': ObjChumbs.pk, 'check': exists_in_os})
    return dict_return


# ----------------------------------------------------------------------------------------------------------------------
# FUNÇÕES PROBLEMATICAS:

@shared_task(bind=True, name='eletrica.insert_datas_doc_in_dwgs')
def insert_datas_doc_in_dwgs(self, list_dir, id_doc, save_method, quant=0, error_list=None, debug=False):
    """
    Insere os dados referentes ao documento dentro dos blocos nos arquivos DWG
    Parameters
    ----------
    list_dir: Lista com o diretorio de todos os arquivos enviados no front
    id_doc: id do Documento selecionado para preencher os arquivos com seus dados
    save_method: Metodo de salvamento selecionado no front

    Returns
    -------
    Diretorio de todos os arquivos
    """
    if not debug:
        progress = ProgressRecorder(insert_datas_doc_in_dwgs)
        progress.set_progress(1, 2, 'Abrindo o Autocad')
    ObjDoc = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc)
    acad_obj = CadControl()
    list_files_error = []
    tmp = create_path()

    acad_obj = CadControl()
    if not debug:
        progress.set_progress(2, 2, 'Percorrendo os arquivos')
    for index, dir_file in enumerate(list_dir):
        try:
            acad_obj.try_open_file()
        except:
            acad_obj = CadControl()
        sheet_num = index + 1
        if not debug:
            progress.set_progress(sheet_num, len(list_dir), f'Percorrendo: {sheet_num} de {len(list_dir)}.\nAguarde...')
        only_name_file = dir_file.split('\\')[-1]
        try:
            acadModel = acad_obj.modelspace(dir_file)
            for entity in acadModel:
                name = entity.EntityName
                if name == 'AcDbBlockReference':
                    HasAttributes = entity.HasAttributes
                    if HasAttributes:
                        attribs = [attrib.TagString for attrib in entity.GetAttributes()]
                        if all_attribs_capa == attribs or lista_contem_outros_itens(attribs, all_attribs_capa):
                            atributos = entity.GetAttributes()
                            sleep(0.5)
                            insert_datas_bloco_capa(atributos, ObjDoc, sheet_num)
                        elif (all_attribs_bloco_baixo == attribs or lista_contem_outros_itens(attribs,
                                                                                              all_attribs_bloco_baixo)) or (
                                all_attribs_bloco_cima == attribs or lista_contem_outros_itens(attribs,
                                                                                               all_attribs_bloco_cima)):
                            atributos = entity.GetAttributes()
                            sleep(0.5)
                            insert_datas_bloco_baixo(atributos, ObjDoc, sheet_num)
                        elif all_attribs_bloco_cima_2 == attribs or lista_contem_outros_itens(attribs,
                                                                                              all_attribs_bloco_cima_2):
                            atributos = entity.GetAttributes()
                            sleep(0.5)
                            insert_datas_bloco_cima(atributos, ObjDoc, quant=quant)
                        elif all_attribs_capa_a1 == attribs or lista_contem_outros_itens(attribs, all_attribs_capa_a1):
                            atributos = entity.GetAttributes()
                            sleep(0.5)
                            insert_datas_bloco_capa_a1(atributos, ObjDoc, sheet_num)
            ##########################
            if sheet_num != 1:
                sheet_num = sheet_num + 1
            ##########################
            if save_method == 'num_doc':
                file_name = f'{ObjDoc.tb_doc_dt_num_doc}-F{sheet_num}.dwg'
            elif save_method == 'num_cliente':
                file_name = f'{ObjDoc.tb_doc_dt_num_cliente}-F{sheet_num}.dwg' if ObjDoc.tb_doc_dt_num_cliente else only_name_file
            else:
                file_name = only_name_file

            sleep(0.5)
            dir_save = os.path.join(tmp, file_name)
            acad_obj.save(dir_save)

            sleep(0.5)
            acad_obj.close()



        except Exception as e:
            msg_error = only_name_file + ': ' + str(e) + '\n' + traceback.format_exc() + '\n\n\n'
            list_files_error.append(msg_error)
    acad_obj.quit()
    if not debug:
        progress.set_progress(1, 1, 'Finalizando')
    for file in error_list:
        try:
            copy_arq(file, tmp)
        except:
            pass
    if len(list_files_error) > 0:
        create_txt_file(tmp, ';\n'.join(list_files_error), 'PROBLEMAS NESSES ARQUIVOS:\n', 'files_error.txt')
    return zip_path(tmp)