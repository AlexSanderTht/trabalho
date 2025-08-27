# -*- coding: utf-8 -*-
"""
Created on Thu Jul 11 16:07:08 2019

@author: luiz.rocha
"""
import datetime
import os.path
import shutil

from openpyxl.utils import column_index_from_string as cifs, get_column_letter as gcl
from openpyxl.styles import PatternFill, Font
from openpyxl import load_workbook
from pandas import ExcelFile, DataFrame, isnull
from copy import copy
from win32com.client import Dispatch
from os import listdir, mkdir, remove, path as ospath
from tempfile import NamedTemporaryFile
from celery import shared_task
from celery_progress.backend import ProgressRecorder
from time import time
from pytesseract import image_to_string, pytesseract
from numpy import array
from os import path as ospath, remove
from pdf2image import convert_from_path
from os import listdir
from PIL import Image
from a1hub.utils import create_path, zip_path
import re
import os
import shutil
import locale
import base64
import zipfile
import pandas as pd
from materials.models import TbMaterial, TbFamily, TbMaterialRevision, TbRule, TbRuleItem
import numpy as np
from dateutil.relativedelta import relativedelta
from time import sleep
from a1hub.models import TbPerson, TbAniverSchedule
from django.db.models import Q

versao = '2.2.2'
base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
poppler_path = ospath.join(base_dir, 'poppler-0.68.0', 'bin')
pytesseract.tesseract_cmd = ospath.join(base_dir, 'Tesseract-OCR', 'tesseract.exe')


def revisar_excel(pyxl_wb, pd_wb, key1, key2, rev, **kwargs):
    """
    Realiza a revisão entre dois arquivos xlsx.

    Parameters
    ----------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo da revisão atual.
    pd_wb : pandas.io.excel._base.ExcelFile
        Arquivo da revisão anterior.
    key1 : str
        Primeira coluna com ou sem repetição de valores.
    key2 : str
        Segunda coluna sem repetição, caso a primeira tenha repetição.
    rev : int
        Valor da revisão atual.
    **kwargs :
        new_template : bool
            Opção para não revisar independente da revisão.
        linha_inicial : int
            ìndice da linha para começar a revisão.
        dict_keys : dict
            Dicionário contendo os índice da aba e as colunas chave.
        sequential : bool
            Opção para comparar os documentos pela sequência das abas.
        tipo_lista : str
            Tipo da lista que está sendo revisada.
        title_list : list
            Lista com as abas que precisam ser revisadas.
        eng : bool
            Opção para revisar em inglês quando aplicável.


    Raises
    ------
    Exception
        Caso alguma chave esteja faltando ou a revisão.

    Returns
    -------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo da revisão atual com as devidas marcações.

    """
    if not key1:
        raise Exception("Chave 1 está faltando!")
    if not key2:
        key2 = key1

    key1 = verifica_valor(key1, str)
    if key1 == None:
        raise Exception("Chave 1 deve ser uma letra!")
    key2 = verifica_valor(key2, str)
    if key2 == None:
        raise Exception("Chave 2 deve ser uma letra!")
    try:
        rev = int(rev)
    except:
        raise Exception("Revisão deve ser um valor inteiro!")
    key1 = cifs(key1)
    key2 = cifs(key2)
    new_template = kwargs.get("new_template")
    lini = kwargs.get("linha_inicial")
    dict_keys = kwargs.get("dict_keys")
    sequential = kwargs.get("seq")
    tipo_lista = kwargs.get("tipo_lista")
    title_list = kwargs.get("title_list")
    eng = kwargs.get("eng")
    if not title_list:
        if tipo_lista == 'controladoria':
            title_list = [x for x in pyxl_wb.sheetnames if x.lower() == 'fc']
        else:
            ignore_title = ["capa", "legend1", "modelo de preenchimento", "cover"]
            title_list = [x for x in pyxl_wb.sheetnames if x.lower() not in ignore_title]
    if not lini:
        lini = 1
    if not sequential:
        # Verifica se o arquivo atual tem todas as planilhas da revisão anterior.
        for title in pd_wb.sheet_names:
            if title not in pyxl_wb.sheetnames:
                raise Exception(f"A planilha {title} está faltando no documento da revisão atual!")
    # print(title_list)
    ignore_index = ['mat_sec', 'lst_sec', 'lst_pri', 'lst_iso', 'new_lst_sec']
    for title in title_list:
        if tipo_lista == "controladoria":
            pd_title = 'Extrato'
        else:
            if sequential:
                ind = pyxl_wb.sheetnames.index(title)
                pd_title = pd_wb.sheet_names[ind]
            else:
                if title in pd_wb.sheet_names:
                    pd_title = title
                else:
                    pd_title = pyxl_wb.sheetnames[0]
        # Verifica se a revisão anterior tem dados e se as colunas chave existem.
        pd_sheet = pd_wb.parse(sheet_name=pd_title, skiprows=lini - 1, header=None)  # Revisão anterior.
        if dict_keys:
            ind = title_list.index(title)
            key1, key2 = dict_keys[ind][0], dict_keys[ind][1]
        if (key1 - 1) in pd_sheet.columns and (key1 - 1) in pd_sheet.columns:
            pd_sheet.dropna(subset=[key1 - 1, key2 - 1], inplace=True)
            pd_sheet.reset_index(inplace=True, drop=True)
        else:
            pd_sheet = DataFrame()
        if not pd_sheet.empty:
            pyxl_sheet = pyxl_wb[title]
            pyxl_sheet.sheet_view.view = "pageBreakPreview"
            # Revisão atual pelo pandas
            new_sheet = DataFrame(pyxl_sheet.values)
            new_sheet.dropna(subset=[key1 - 1, key2 - 1], inplace=True)
            new_sheet[key1 - 1] = [f_float_string(x) for x in new_sheet[key1 - 1]]
            new_sheet[key2 - 1] = [f_float_string(x) for x in new_sheet[key2 - 1]]
            pyxl_shape = (new_sheet.index[-1] + 1, new_sheet.shape[1])
            if pyxl_sheet.max_row > 500:
                pyxl_sheet.delete_rows(pyxl_shape[0] + 1, pyxl_sheet.max_row + 1)
            if pyxl_sheet.max_column > 100:
                pyxl_sheet.delete_cols(pyxl_shape[1] + 1, pyxl_sheet.max_column + 1)
            if rev != 0 and not new_template:
                del_list = []
                if key1 - 1 in pd_sheet.columns:
                    pd_sheet[key1 - 1] = [f_float_string(x) for x in pd_sheet[key1 - 1]]
                    pd_sheet[key2 - 1] = [f_float_string(x) for x in pd_sheet[key2 - 1]]
                    for m in range(lini, pyxl_sheet.max_row + 1):
                        # Separa por área e depois verifica se a sequência está na área.
                        # Converte as colunas chaves e os valores de comparação para string.
                        # verificar se tem repetição na coluna no caso de key1=key2
                        key1_value = f_float_string(pyxl_sheet.cell(row=m, column=key1).value)
                        key2_value = f_float_string(pyxl_sheet.cell(row=m, column=key2).value)
                        area = pd_sheet[pd_sheet[key1 - 1] == key1_value]
                        new_row = None
                        # pd_sheet[pd_sheet[column]==value] Separa a parte dos dados em quem o valor na coluna é o mesmo do valor informado.
                        if area[key2 - 1].isin([key2_value]).any() == False and pyxl_sheet.cell(row=m, column=key2).value != None:
                            new_row = True
                        elif pyxl_sheet.cell(row=m, column=key2).value != None:
                            # Só tem loc quando new_row é falso.
                            new_row = False
                            loc = area[area[key2 - 1] == str(pyxl_sheet.cell(row=m, column=key2).value)].index[0]
                        for n in range(1, pyxl_sheet.max_column + 1):
                            if (n - 1) == pd_sheet.shape[1]:
                                break
                            if new_row == True:
                                # Pinta a linha inteira de amarelo (linha nova).
                                pyxl_sheet.cell(row=m, column=n).fill = PatternFill(start_color="FFFFFF00",
                                                                                    end_color="FFFFFF00",
                                                                                    fill_type='solid')
                            elif new_row == False:
                                # Pinta o que mudou de amarelo (valor novo).
                                # print(f"Rev(n+1) {len(pyxl_sheet.cell(row=m, column=4).value)} : Rev(n) {len(pd_sheet[pd_sheet.columns[3]].iloc[loc])}")
                                if pyxl_sheet.cell(row=m, column=n).fill.fgColor.rgb == 'FFFFFF00':
                                    pyxl_sheet.cell(row=m, column=n).fill = PatternFill(start_color="FFFFFFFF",
                                                                                        end_color="FFFFFFFF",
                                                                                        fill_type='solid')
                                if verificar_valores(pyxl_sheet.cell(row=m, column=n).value, pd_sheet[n - 1].iloc[loc]):
                                    paint_cell = True
                                else:
                                    paint_cell = False
                                if tipo_lista == 'lst_iso':
                                    if pyxl_sheet.cell(row=m, column=10).value == '-':
                                        # Se não houve alteração então não precisa pintar.
                                        paint_cell = False
                                    elif n == 10 and verificar_valores(pyxl_sheet.cell(row=m, column=9).value,
                                                                       pd_sheet[8].iloc[loc]):
                                        # Se a coluna 9 mudou então a coluna 10 também é pintada.
                                        paint_cell = True
                                    elif n == 10 and (
                                            pyxl_sheet.cell(row=m, column=10).value == 'COMPRA' or pyxl_sheet.cell(
                                            row=m, column=10).value == 'PURCHASE'):
                                        # Compra sempre pinta
                                        paint_cell = True
                                if paint_cell:
                                    pyxl_sheet.cell(row=m, column=n).fill = PatternFill(start_color="FFFFFF00",
                                                                                        end_color="FFFFFF00",
                                                                                        fill_type='solid')
                        if new_row == False:
                            # Se a linha já existia então ela pode ter sido cancelada.
                            del_list.append(loc)
                # Linhas apagadas devem ser tachadas e inseridas em sequênia.
                append_del_list = True
                if tipo_lista == 'lst_pri' and title == title_list[2]:
                    append_del_list = False
                if append_del_list:
                    row_height = pyxl_sheet.row_dimensions[lini].height
                    if del_list:
                        pd_sheet = pd_sheet.drop(index=del_list)
                    pd_sheet.dropna(subset=[key1 - 1, key2 - 1], inplace=True)
                    pd_sheet.sort_values(by=[key1 - 1, key2 - 1], inplace=True)
                    pd_sheet.reset_index(inplace=True, drop=True)
                    plin = 0
                    for values in pd_sheet.values:
                        if values[key1 - 1] != "nan" and values[key2 - 1] != "nan":
                            by_index = True
                            if tipo_lista in ignore_index:
                                by_index = False
                            if by_index:
                                if new_sheet[key1 - 1].isin([values[key1 - 1]]).any():
                                    # Chave 1 com repetição de valores e chave 2 com valores em sequência.
                                    area = new_sheet[new_sheet[key1 - 1] == values[key1 - 1]]
                                    row = area[area[key2 - 1] < values[key2 - 1]]

                                else:
                                    # Chave 1 sem repetição de valores e com valores em sequência, chave 2 não informada.
                                    row = new_sheet[new_sheet[key1 - 1] < values[key1 - 1]]
                                if row.empty:
                                    row = new_sheet[new_sheet[key1 - 1] > values[key1 - 1]]
                                    if row.empty:
                                        m = pyxl_sheet.max_row + 1
                                    else:
                                        m = row.index[0] + 3 + plin
                                else:
                                    m = row.index[-1] + 2 + plin
                                pyxl_sheet.insert_rows(m, 1)
                                plin += 1
                            else:
                                m = pyxl_sheet.max_row + 1
                            # Texto e coluna da linha cancelada
                            if eng:
                                cancel_text = 'REMAINING/LEFTOVERS'
                            else:
                                cancel_text = 'SOBRA'
                            # Faz o balanço dos cancelados.
                            cancel_column = 0
                            if tipo_lista == 'mat_sec':
                                if title == title_list[0]:
                                    cancel_column = 9
                                    values[5] = max(values[5], values[6])
                                    values[6] = 0
                                    values[7] = -1 * values[5]
                            elif tipo_lista == 'new_lst_sec':
                                if title == title_list[2]:
                                    cancel_column = 9
                                    values[5] = max(values[5], values[6])
                                    values[6] = 0
                                    values[7] = -1 * values[5]
                                elif title == title_list[0]:
                                    cancel_column = 13
                                    values[11] = -1
                                elif title == title_list[1]:
                                    cancel_column = len(values)
                                    old_value = 0
                                    # Soma a quantidade até agora.
                                    for k in range(10, len(values)):
                                        qtd = 0
                                        if not isnull(values[k]):
                                            if values[k] != '-':
                                                qtd = values[k]
                                            else:
                                                break
                                        else:
                                            break
                                        try:
                                            old_value += int(qtd)
                                        except (TypeError, ValueError):
                                            # Ignora valores não numéricos (ex.: 'CANCELADO')
                                            continue
                                    # Adiciona o valor na coluna da revisão atual, sabendo que a célula está vazia.
                                    if k < len(values):
                                        values[k] = -1 * old_value
                                cancel_text = 'CANCELADO'
                            elif tipo_lista == 'lst_pri':
                                if title == title_list[0]:
                                    cancel_column = 13
                                    values[9] = max(values[9], values[10])
                                    values[10] = 0
                                    values[11] = -1 * values[9]
                                elif title == title_list[1]:
                                    old_value = 0
                                    k = 9  # Inicializa k com valor padrão
                                    # Soma a quantidade até agora.
                                    for k in range(9, len(values)):
                                        qtd = 0
                                        if not isnull(values[k]):
                                            qtd = values[k]
                                        else:
                                            break
                                        old_value += qtd
                                    # Adiciona o valor na coluna da revisão atual, sabendo que a célula está vazia.
                                    if k < len(values):
                                        values[k] = -1 * old_value
                            elif tipo_lista == 'lst_sec':
                                if title == title_list[0]:
                                    cancel_column = 13
                                    values[9] = 1
                                    values[10] = 0
                                    values[11] = -1
                                elif title == title_list[1]:
                                    cancel_column = len(values)
                                    old_value = 0
                                    k = 8  # Inicializa k com valor padrão
                                    # Soma a quantidade até agora.
                                    for k in range(8, len(values)):
                                        qtd = 0
                                        if not isnull(values[k]):
                                            qtd = values[k]
                                        else:
                                            break
                                        old_value += qtd
                                    # Adiciona o valor na coluna da revisão atual, sabendo que a célula está vazia.
                                    if k < len(values):
                                        values[k] = -1 * old_value
                                cancel_text = 'CANCELADO'
                            elif tipo_lista == 'mat_lst':
                                if title == title_list[0]:
                                    cancel_column = 9
                                    values[5] = max(values[5], values[6])
                                    values[6] = 0
                                    values[7] = -1 * values[5]
                                elif title == title_list[3]:
                                    cancel_column = 13
                                    values[9] = 1
                                    values[10] = 0
                                    print(values)
                                    values[11] = -1
                            elif tipo_lista == 'lst_iso':
                                if title == title_list[0]:
                                    cancel_column = 10
                                    values[6] = max(values[6], values[7])
                                    values[7] = 0
                                    values[8] = -1 * values[6]
                                elif title == title_list[1]:
                                    values[5] = 0
                            elif tipo_lista == 'instrumentos':
                                cancel_column, cancel_text = 29, 'CANCELADA'
                            elif tipo_lista == 'linhas':
                                cancel_column, cancel_text = 17, 'CANCELADA'
                            elif tipo_lista == 'valvulas':
                                cancel_column, cancel_text = 13, 'CANCELADA'
                            # Formata as linhas canceladas.
                            n = 1
                            pyxl_sheet.row_dimensions[pyxl_sheet.max_row].height = row_height
                            for value in values:
                                print(m)
                                print(value)
                                pyxl_sheet.cell(row=m, column=n).alignment = copy(
                                    pyxl_sheet.cell(row=m - 1, column=n).alignment)
                                pyxl_sheet.cell(row=m, column=n).border = copy(
                                    pyxl_sheet.cell(row=m - 1, column=n).border)
                                pyxl_sheet.cell(row=m, column=n).font = copy(pyxl_sheet.cell(row=m - 1, column=n).font)
                                pyxl_sheet.cell(row=m, column=n).fill = PatternFill(start_color="C65911",
                                                                                    end_color="C65911",
                                                                                    fill_type='solid')
                                pyxl_sheet.cell(row=m, column=n).font = Font(strikethrough=True)
                                pyxl_sheet.cell(row=m, column=n).value = value
                                n += 1
                            if cancel_column:
                                pyxl_sheet.cell(row=m, column=cancel_column).value = cancel_text
                                pyxl_sheet.cell(row=m, column=cancel_column).font = Font(strikethrough=False)
        # pyxl_sheet.print_area = "A1:"+gcl(pyxl_sheet.max_column)+str(pyxl_sheet.max_row)
    return pyxl_wb


def verifica_valor(valor, tipo):
    """
    Verifica se o valor pode ser de outro tipo.

    Parameters
    ----------
    valor : float, str
        Valor que será convertido.
    tipo : TYPE
        Tipo que será aplicado.

    Returns
    -------
    valor : float, str
        Valor convertido.

    """
    try:
        valor = tipo(valor)
    except:
        valor = str(valor)

    if type(valor) == str:
        if not valor.isalpha():
            # String com número.
            try:
                if tipo != str:
                    valor = float(valor.split(' ')[0].replace(",", "."))
                    if tipo == int:
                        valor = int(valor)
            except:
                return valor
        elif valor == 'None' or valor == "nan":
            valor = None
    return valor


def verificar_valores(valor1, valor2):
    """
    Verifica se dois valores são diferentes utilizando a
    função verifica_valor().

    Parameters
    ----------
    valor1 : float, str
        Primeiro valor.
    valor2 : float, str
        Segundo valor.

    Returns
    -------
    bool
        retorna True quando os valores são diferentes.

    """
    if isnull(valor1):
        valor1 = None
    if isnull(valor2):
        valor2 = None
    if valor1 == None and valor2 == None:
        return False
    if valor1 != None and valor2 == None:
        return True
    elif valor2 != None and valor1 == None:
        return True

    valor1 = verifica_valor(valor1, float)
    valor2 = verifica_valor(valor2, float)
    if type(valor1) != float or type(valor2) != float:
        valor1 = verifica_valor(valor1, str)
        valor2 = verifica_valor(valor2, str)

    if type(valor1) == float and type(valor2) == float:
        if valor1 != valor2:
            return True
    elif type(valor1) == str and type(valor2) == str:
        if valor1.replace(" ", "").lower() != valor2.replace(" ", "").lower():
            return True
    elif type(valor1) != type(valor2):
        return False
    return False


def remove_dup_str(remove_list, text):
    """
    Função para remover substrings de uma string apartir de uma lista com as substrings que devem ser removidas.

    Parameters
    ----------
    remove_list : list
        Lista com as strings que serão removidas.
    text : str
        Texto base.

    Returns
    -------
    text : str
        Texto após as remoções.

    """
    for remove_str in remove_list:
        if text.count(remove_str) > 1:
            text = text.replace(remove_str, "", 1)
    return text


def f_float_string(value):
    """
    Formata um valor flutuante para string.

    Parameters
    ----------
    value : float
    :param value:
    :return:
    """
    if type(value) != str:
        value = str(value)
    if not value.isalpha():
        # string com número
        try:
            value = float(value)
            if value == int(value):
                return str(value).split('.')[0]
        except:
            pass
    return value


def carregar_excel(file1, file2):
    """
    Carrega os arquivos de revisão.

    Parameters
    ----------
    file1 : str
        Caminho do arquivo da revisão anterior.
    file2 : str
        Caminho do arquivo da revisão atual.

    Raises
    ------
    Exception
        Caso algum arquivo não possa ser lido.

    Returns
    -------
    pyxl_wb : openpyxl.workbook.workbook.Workbook
        Arquivo da revisão atual.
    pd_wb : pandas.io.excel._base.ExcelFile
        Arquivo da revisão anterior.

    """
    try:
        pd_wb = ExcelFile(file1)
    except:
        raise Exception('Arquivo de revisão anterior deve ter a extensão .xlsx')
    try:
        pyxl_wb = load_workbook(file2)
    except:
        raise Exception('Arquivo de revisão atual deve ter a extensão .xlsx')
    return pyxl_wb, pd_wb




def rec_sheet(old_file, new_file):
    """
    Recupera as abas do arquivo anterior

    Parameters
    ----------
    old_file : str
        Caminho do arquivo da revisão anterior.
    new_file : TYPE
        Caminho do arquivo da revisão atual.

    """
    titles = ("CAPA", "LEGEND1", "MODELO DE PREENCHIMENTO", "COVER")
    excel1 = Dispatch("Excel.Application")
    excel2 = Dispatch("Excel.Application")
    wb_excel1 = excel1.Workbooks.open(old_file)
    wb_excel2 = excel2.Workbooks.open(new_file)
    # Apaga as abas na revisão atual.
    for title in [sheet.Name for sheet in wb_excel2.Worksheets]:
        if title in titles:
            sheet_template = wb_excel2.Worksheets(title)
            sheet_template.Delete()
    # Recupera as aba da revisão anterior.
    for title in [sheet.Name for sheet in wb_excel1.Worksheets]:
        if title in titles:
            sheet_template = wb_excel2.Worksheets(1)
            sheet_file = wb_excel1.Worksheets(title)
            sheet_file.Copy(Before=sheet_template)
    wb_excel1.Save()
    wb_excel1.Close()
    wb_excel2.Save()
    wb_excel2.Close()


def format_dim(str_num):
    """
    Retorna o diâmetro formatado. 1.1/2" -> 1.5in

    Parameters
    ----------
    str_num : str
        String com a dimenção que sera formatada.

    Returns
    -------
    dim : str
        String formatada.

    """
    str_num = str_num.replace("DN ", "").replace('"', "")
    int_num = str_num.split(".")
    if "/" in str_num:
        if len(int_num) == 2:
            float_num = int_num[1].split("/")
            float_num = float(float_num[0]) / float(float_num[1])
            int_num = float(int_num[0])
        else:
            float_num = int_num[0].split("/")
            float_num = float(float_num[0]) / float(float_num[1])
            int_num = 0.0
        dim = str(round(int_num + float_num, 2)) + "in"
    else:
        int_num = float(int_num[0])
        float_num = 0
        dim = str(int(int_num + float_num)) + "in"
    return dim


def reformat_dim(str_num):
    """
    Retorna o diâmetro formatado. 1.5in -> DN 1.1/2"
    faz o inverso da função format_dim

    Parameters
    ----------
    str_num : str
        String com a dimenção que será formatada.

    Returns
    -------
    dim : str
        String formatada.

    """
    str_num = str_num.replace('in', '')
    int_num = str_num.split(".")
    float_num = ''
    if "." in str_num:
        if int_num[0] == '0':
            int_num[0] = ''
        else:
            int_num[0] += '.'
        if int_num[1] == '5':
            float_num = '1/2'
        elif int_num[1] == '75':
            float_num = '3/4'
        elif int_num[1] == '25':
            float_num = '1/4'
    int_num = int_num[0]
    dim = 'DN ' + int_num + float_num + '"'
    return dim


def text_img(file): #Função que extrai texto da imagem
    """
    Função para converster a imagem para texto
    :param file: str() caminho absoluto da imagem
    :return: str() string da conversão
    """
    img = Image.open(file).convert('L')  # Para converter imagem em PB
    xf, yf = img.size
    imag = array(img)
    remove(file)
    yi = int(0.12*yf)
    yff = int(0.81*yf)
    xi = int(0.687*xf)
    img = imag[yi:yff, xi:xf]
    text_data = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '')
    return text_data

def text_img_no_compress(file): #Função que extrai texto da imagem
    """
    Função para converster a imagem para texto sem compreensão
    :param file: str() caminho absoluto da imagem
    :return: str() string da conversão
    """
    img = Image.open(file).convert('L')  # Para converter imagem em PB
    xf, yf = img.size
    imag = array(img)
    remove(file)
    text_data = image_to_string(imag, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '')
    return text_data

@shared_task(bind=True, name='geral.utils.pdfdwg_to_text')
def pdfdwg_to_text(self, path, string_to_decode=None, debug=True):
    """
    Função que recebe o caminho para conversão dos pdfs e o decode selecionado.
    :param path: str() caminho absoluto
    :param string_to_decode: str() string para decode regex
    :param debug: bool() boleano para debugar a função
    :return: str() zip file com os arquivos txt
    """
    list_of_pdf, list_of_errors = dwg_to_list_pdf(path)
    files_txt = list()
    if not debug:
        progress = ProgressRecorder(pdfdwg_to_text)
        progress.set_progress(1, 3, 'Convertendo arquivos ')

    if string_to_decode:
        regex_decode = convert_decode_to_regex(string_to_decode)
    else:
        regex_decode = ''

    path_temp = create_path()
    for indx, pdf in enumerate(list_of_pdf):
        pages = convert_from_path(pdf_path=pdf, poppler_path=poppler_path)
        list_image = list()
        file_name_txt = ''
        dir_list = str(pdf).split('\\')
        new_file_name = path_temp + '\\' + dir_list[-1]

        if not debug:
            progress = ProgressRecorder(pdfdwg_to_text)
            progress.set_progress(indx, len(list_of_pdf), f'Convertendo arquivo {dir_list[-1]} ')

        for index, page in enumerate(pages):
            fileimg = f"{pdf[:-4]}-p{index + 1}.jpg"
            list_image.append(fileimg)
            page.save(fileimg, "JPEG")
            try:
                t = text_img_no_compress(fileimg)  # Recebe o texto total da imagem fornecida
                if regex_decode:
                    list_regex = re.findall(regex_decode, t)
                    t = '\n'.join(list_regex)
            except:
                t = f"Erro de conversão do texto 000000000 PG {index+1}"
            file_name_txt += t
        create_txt_file(file_name_txt, new_file_name)
    return zip_path(path_temp)


def convert_decode_to_regex(decode):
    """
    Função que converte a string decode para REGEX
    :param decode: str() string para decodificação
    :return: str() regex
    """
    special_characters = r" !\"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"
    caracter_num = 'N'
    caracter_letra = 'L'
    caracter_num_ou_letra = 'X'
    string_decode = ''
    for caracter in decode:
        caracter = str(caracter).upper()
        if caracter in special_characters:
            string_decode += caracter
        elif caracter == caracter_num:
            string_decode += '[0-9]'
        elif caracter == caracter_letra:
            string_decode += '[a-zA-Z]'
        elif caracter == caracter_num_ou_letra:
            string_decode += '[a-zA-Z0-9]'
        else:
            string_decode += '[+]'
    return string_decode


def create_txt_file(file_txt, file_name):
    """
    função que salva o texto desejado em um arquivo
    :param file_txt: str() string texto para colocar no arquivo
    :param file_name:
    :return:
    """
    file_txt_name = str(file_name[:-4]) + '.txt'
    file = open(file_txt_name, '+w')
    file.write(file_txt)
    file.close()


def dwg_to_list_pdf(list_of_files):
    """
    Função para converter o que estiver no diretório tudo para PDF
    :param list_of_files: list() lista com os caminhos absolutos
    :return: tuple() lista caom caminhos e lista de errors
    """
    list_of_pdfs = []
    list_of_errors = ''
    for file in list_of_files:
        if '.dwg' in file:  # Se for DWG
            try:
                pdfs = converte(file)
                list_of_pdfs.append(pdfs)
            except Exception as Ex:
                list_of_errors += f"O DOC {file} nao foi convertido! Error {Ex}\n"
        else:  # Se não for DWG, com certeza é PDF
            list_of_pdfs.append(file)
    return list_of_pdfs, list_of_errors


def converte(dwg):
    """
    Função de conversão de DWG para PDF
    Input: STR
        arq: Caminho completo do arquivo que será verificado
    Returns: STR
        path: caminho do arquivo convertido
        '': Erro de conversão
    """
    pdfs = [] #Lista dos PDFS convertidos para o arquivo
    dsapp = Dispatch('DraftSight.Application') #Abre o Draft Sight
    pdf = dwg.replace(dwg[-4:], ".pdf")
    dsdoc = dsapp.OpenDocument2(dwg, 0, 0)  # Default, Default.
    name = [x.Name for x in dsdoc.GetSheets()[:2]][0] #Pega apenas o primeiro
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
    pdf_file = dwg.replace(dwg[-4:], ".pdf")
    settings.PrintOut(1, pdf_file)  # N copies.
    pdfs.append(pdf.replace(pdf[-4:], f".pdf"))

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
                print(c.GetPathName())
                if c.GetPathName():
                    if ospath.basename(dwg) in c.GetPathName():
                        dsapp.CloseDocument(c.GetPathName(), False)
                        done = False
                    elif 'NONAME_0' in c.GetPathName():
                        done = True
                        break
            if done:
                break

    return pdfs


@shared_task(bind=True, name='geral.utils.percorre_template_a1mat')
def percorre_template_a1mat(self, file, user_info, debug=False):
    """
    Esta função percorre o modelo Excel de códigos do A1mat
    e cadastra os valores conforme a validação do preenchimento
    """
    # Cria o celery recorder
    if not debug:
        progress = ProgressRecorder(percorre_template_a1mat)
        progress.set_progress(1, 5, 'Verificando permissão de cadastro...')
        sleep(2)

    if 'A1MatCadastro' not in user_info:
        return {'error': 'Você não possui permissão de cadastro nesta ferramenta!'}

    # Atualiza o status do celery
    if not debug:
        progress.set_progress(2, 5, 'Abrindo arquivo Microsoft Excel...')
        sleep(1)

    try:
        document = pd.read_excel(file, sheet_name="Códigos", header=7, usecols='B:XFD')
    except:
        return {'error': 'Não foi possível abrir o arquivo, pois esta diferente do padrão!'}

    columns_db = ['material_code', 'material_long_desc', 'material_short_desc',
                  'material_unit', 'material_unit_buy', 'material_dimension', 'material_weight',
                  'material_manufacturer', 'material_supplier', 'family_id', 'material_extra_1',
                  'material_extra_2', 'material_extra_3']

    header_columns_template = ['CÓDIGO', 'DESCRIÇÃO COMPLETA', 'RESCRIÇÃO RESUMIDA', 'UNIDADE',
                               'UNIDADE DE COMPRA', 'DIMENSÃO', 'PESO', 'FABRICANTE', 'FORNECEDOR',
                               'FAMÍLIA', 'EXTRA 1', 'EXTRA 2', 'EXTRA 3']

    required_header_columns_template = ['CÓDIGO', 'DESCRIÇÃO COMPLETA', 'RESCRIÇÃO RESUMIDA', 'UNIDADE',
                                         'DIMENSÃO', 'PESO', 'FAMÍLIA', 'EXTRA 3']

    if list(document.columns)[:len(header_columns_template)] != header_columns_template:
        return {'error': 'O Cabeçalho do arquivo que você enviou não está conforme o padrão!'}

    if document.empty:
        return {'error': 'Preencha o arquivo para prosseguir com o cadastro!'}

    # Lista de tipagem das colunas
    list_type_validation = ['string', 'string', 'string', 'string', 'string', 'string', 'numeric', 'string', 'string', 'string', 'string', 'string', 'string']

    # Cria lista de erros vazia
    dict_errors = {}
    list_error = []

    # Atualiza o status do celery
    if not debug:
        progress.set_progress(3, 5, 'Verificando preenchimento do arquivo...')
        sleep(1)

    # Verifica se cada coluna tem o tipo de dados correto
    for col, dtype in zip(header_columns_template, list_type_validation):
        # Verifica se a coluna não contém NaN
        if not document[col].isnull().values.any():
            if dtype == 'numeric':
                is_correct = pd.to_numeric(document[col], errors='coerce').notnull().all()
            else:
                is_correct = document[col].apply(lambda x: isinstance(x, str)).all()

            if not is_correct:
                index = document.loc[~document[col].apply(
                    lambda x: isinstance(x, str) if dtype == 'string' else pd.Series(
                        pd.to_numeric(x, errors='coerce')).notnull().all())].index.tolist()
                dtype = 'número' if dtype == 'numeric' else 'texto'
                value = document[col][index[0]]
                list_error.append(f"A coluna '{col}' deve ser do tipo {dtype} \n ( linha: '{index[0]}', valor: '{value}' ) \n ")
                dict_errors['error'] = list_error

        elif col in required_header_columns_template and document[col].isna().any():
            linhas = document.loc[document[col].isnull()].index.tolist()
            list_error.append(f"A coluna'{col}' possui dados vazios \n ( linha(s): '{linhas if len(linhas) > 1 else linhas[0]}' ) \n ")
            dict_errors['error'] = list_error

    # Verifica se foram encontrados erros de tipagem
    if bool(dict_errors):
        return dict_errors

    # Itera sobre a lista columns_db e o cabeçalho, e adiciona cada par chave-valor ao dicionário
    dict_header = {header_col: db_col for db_col, header_col in zip(columns_db, header_columns_template)}

    # Renomeia colunas.
    document.rename(columns=dict_header, inplace=True)

    # Caso esteja preenchido com PC reescreve para PÇ
    document.loc[document['material_unit'] == 'PC', 'material_unit'] = 'PÇ'

    # Seta a coluna 'material_unit' para uppercase
    document['material_unit'] = document['material_unit'].str.upper()

    # Verifica se a unidade está preenchida corretamente
    document['unit_exists'] = [np.nan if x not in ['PÇ', 'M'] else x
                               for x in document['material_unit']]

    # Verifica se a família existe
    document['family_id'] = [TbFamily.objects.get(family_name=i).pk
                             if TbFamily.objects.filter(family_name=i).exists()
                             else f"Família '{i}' não encontrada"
                             for i in document['family_id']]

    # Caso a família não exista preenche a coluna family_error para retornar os erros posteriormente
    document['family_error'] = [i if 'Família' in str(i)
                             else np.nan
                             for i in document['family_id']]

    if not document['family_error'].isnull().values.any():
        # Percorre os valores diferentes de NaN na coluna "family_error"
        for index, value in document["family_error"].items():
            if not pd.isna(value):
                list_error.append(f"'{value}' na(s) linha(s): {index}")
                dict_errors['error'] = list_error

    if document['unit_exists'].isnull().values.any():
        # Percorre os valores diferentes de NaN na coluna "family_error"
        for index, value in document["unit_exists"].items():
            if not pd.isna(value):
                list_error.append(f"Unidade '{value}' não encontrada na(s) linha(s): {index}")
                dict_errors['error'] = list_error

    # Verifica se foram encontrados erros de preenchimento na família
    if bool(dict_errors):
        return dict_errors

    # Rescreve todos os valores NaN para '-'
    document = document.fillna('-')

    try:
        # Iterar pelas linhas do arquivo
        for index, row in document.iterrows():
            # Atualiza o status do celery
            if not debug:
                progress.set_progress(4, 5, 'Salvando cadastros - ' + str(index) + ' de ' + str(len(document.index)))
                sleep(300/1000)

            # Cria Objeto acessivel no models.
            obj_material = TbMaterial.objects.filter(material_code=row['material_code'])

            # Verifica se o objeto existe e atualiza os dados
            if obj_material.exists():
                obj_material = obj_material[0]
                obj_material.material_code = row['material_code']
                obj_material.material_long_desc = row['material_long_desc']
                obj_material.material_short_desc = row['material_short_desc']
                obj_material.material_unit = row['material_unit']
                obj_material.material_unit_buy = row['material_unit_buy']
                obj_material.material_dimension = row['material_dimension']
                obj_material.material_weight = row['material_weight']
                obj_material.material_manufacturer = row['material_manufacturer']
                obj_material.material_supplier = row['material_supplier']
                obj_material.family_id = row['family_id']
                obj_material.material_extra_1 = row['material_extra_1']
                obj_material.material_extra_2 = row['material_extra_2']
                obj_material.material_extra_3 = row['material_extra_3']
                obj_material.save()

                # Busca revisão se existente.
                obj_material_rev = TbMaterialRevision.objects.filter(material_revision_code=row['material_code'])

                # Verifica se o objeto existe e atualiza os dados
                if obj_material_rev.exists():
                    obj_material_rev = TbMaterialRevision(
                        material_revision_id_material=obj_material.pk,
                        material_revision_code=row['material_code'],
                        material_revision_long_desc=row['material_long_desc'],
                        material_revision_short_desc=row['material_short_desc'],
                        material_revision_unit=row['material_unit'],
                        material_revision_unit_buy=row['material_unit_buy'],
                        material_revision_dimension=row['material_dimension'],
                        material_revision_weight=row['material_weight'],
                        material_revision_manufacturer=row['material_manufacturer'],
                        material_revision_supplier=row['material_supplier'],
                        material_revision_family_id=row['family_id'],
                        material_revision_extra_1=row['material_extra_1'],
                        material_revision_extra_2=row['material_extra_2'],
                        material_revision_extra_3=row['material_extra_3'],
                        material_revision_log_user=user_info['username'],
                        material_revision_log_date=datetime.datetime.now() - relativedelta(hours=3),
                        material_revision_rev=obj_material_rev[0].material_revision_rev + 1)
                    obj_material_rev.save()

                # Caso não exista cria um novo material
                else:
                    obj_material_rev = TbMaterialRevision(
                                              material_revision_id_material=obj_material.pk,
                                              material_revision_code=row['material_code'],
                                              material_revision_long_desc=row['material_long_desc'],
                                              material_revision_short_desc=row['material_short_desc'],
                                              material_revision_unit=row['material_unit'],
                                              material_revision_unit_buy=row['material_unit_buy'],
                                              material_revision_dimension=row['material_dimension'],
                                              material_revision_weight=row['material_weight'],
                                              material_revision_manufacturer=row['material_manufacturer'],
                                              material_revision_supplier=row['material_supplier'],
                                              material_revision_family_id=row['family_id'],
                                              material_revision_extra_1=row['material_extra_1'],
                                              material_revision_extra_2=row['material_extra_2'],
                                              material_revision_extra_3=row['material_extra_3'],
                                              material_revision_log_user=user_info['username'],
                                              material_revision_log_date=datetime.datetime.now() - relativedelta(hours=3),
                                              material_revision_rev=0)
                    obj_material_rev.save()

            # Caso não exista cria um novo material
            else:
                obj_material = TbMaterial(material_code=row['material_code'],
                                          material_long_desc=row['material_long_desc'],
                                          material_short_desc=row['material_short_desc'],
                                          material_unit=row['material_unit'],
                                          material_unit_buy=row['material_unit_buy'],
                                          material_dimension=row['material_dimension'],
                                          material_weight=row['material_weight'],
                                          material_manufacturer=row['material_manufacturer'],
                                          material_supplier=row['material_supplier'],
                                          family_id=row['family_id'],
                                          material_extra_1=row['material_extra_1'],
                                          material_extra_2=row['material_extra_2'],
                                          material_extra_3=row['material_extra_3'])
                obj_material.save()

                obj_material_rev = TbMaterialRevision(
                    material_revision_id_material=obj_material.pk,
                    material_revision_code=row['material_code'],
                    material_revision_long_desc=row['material_long_desc'],
                    material_revision_short_desc=row['material_short_desc'],
                    material_revision_unit=row['material_unit'],
                    material_revision_unit_buy=row['material_unit_buy'],
                    material_revision_dimension=row['material_dimension'],
                    material_revision_weight=row['material_weight'],
                    material_revision_manufacturer=row['material_manufacturer'],
                    material_revision_supplier=row['material_supplier'],
                    material_revision_family_id=row['family_id'],
                    material_revision_extra_1=row['material_extra_1'],
                    material_revision_extra_2=row['material_extra_2'],
                    material_revision_extra_3=row['material_extra_3'],
                    material_revision_log_user=user_info['username'],
                    material_revision_log_date=datetime.datetime.now() - relativedelta(hours=3),
                    material_revision_rev=0)
                obj_material_rev.save()

        return {'success': 'Códigos cadastrados com sucesso'}

    except Exception as e:
        return {'error': f"Falha ao cadastrar materiais. Erro: {str(e)}"}


def return_dict_manage_birthday():
    """
    Função para montar DataFrame dos colaboradores
    e dicionário com informações de templates de email.

    OBS.: Lembrando sempre de além de adicionar o template(.jpg ou .png) na pasta fora do projeto,
    deve ser adicionado também na pasta aniversariantes dentro de STATIC.
    """

    # Monta dataframe da tabela de gerenciamento de aniversariantes
    users = pd.DataFrame([(
        aniver.tb_an_sc_id_person.tb_per_id_cg,
        aniver.tb_an_sc_id_person.tb_per_initials,
        aniver.tb_an_sc_id_person.tb_per_name,
        aniver.tb_an_sc_send_aniv,
        aniver.tb_an_sc_send_aniv_work,
        aniver.tb_an_sc_send_consider_aniv_work,
        aniver.tb_an_sc_send_consider_time_work if aniver.tb_an_sc_send_consider_time_work else 0,
        aniver.tb_an_sc_id_person.tb_per_id_cg)
        for aniver in TbAniverSchedule.objects.filter(tb_an_sc_id_person__tb_per_status=1,
                                                      tb_an_sc_id_person__tb_per_initials__isnull=False)])

    # Converte a coluna de id do colaborador para string
    users[0] = users[0].astype(int).astype(str)
    users[7] = users[7].astype(int).astype(str)

    # Renomeia colunas Dataframe de colaboradores
    colab = users.rename(columns={0: 'FOTO_ID_CG', 1: 'INICIAIS', 2: 'NOME', 3: 'CHECK_ANIV',
                                  4: 'CHECK_ANIV_WORK', 5: 'CHECK_CONSIDER_ANIV_WORK', 6: 'DATE_ANIV_WORK', 7: 'PER_ID_CG'})

    # Busca as fotos da intranet
    images_intranet = pd.read_html('http://intranet.a1.ind.br/cadastros/intranet/fotos/')[0]

    # Seleciona apenas a coluna name e dropa os valores 'nan'
    filter_df = images_intranet['Name'].dropna()

    # Filtra os valores que não começam com '-' ou 'P'
    filter_df = filter_df.loc[~filter_df.str.startswith(('-', 'P'))].to_frame()

    # Quebra a string para pegar apenas o nome do arquivo que corresponde ao id_cg
    filter_df['ID_CG'] = [i.split('.')[0] for i in filter_df['Name']]

    # Junta os dois DataFrames através das colunas correspondentes
    joined_df = pd.merge(colab, filter_df, left_on='FOTO_ID_CG', right_on='ID_CG', how='left')

    # Adiciona link completo da imagem
    joined_df['FOTO_ID_CG'] = [f'http://intranet.a1.ind.br/cadastros/intranet/fotos/{i}'
                               if isinstance(i, str) else "not_found"
                               for i in joined_df['Name']]

    # Remove a coluna Name e ID_CG
    joined_df = joined_df.drop(['Name', 'ID_CG'], axis=1)

    # Reescreve os valores das colunas checkbox para checked
    joined_df['CHECK_ANIV'] = joined_df['CHECK_ANIV'].replace({0: '', 1: 'checked'})
    joined_df['CHECK_ANIV_WORK'] = joined_df['CHECK_ANIV_WORK'].replace({0: '', 1: 'checked'})
    joined_df['CHECK_CONSIDER_ANIV_WORK'] = joined_df['CHECK_CONSIDER_ANIV_WORK'].replace({0: '', 1: 'checked'})

    # Converte a coluna datetime para date no formato do input HTML
    joined_df['DATE_ANIV_WORK'] = [i.strftime('%Y-%m-%d') if not isinstance(i, int) else i for i in
                                   joined_df['DATE_ANIV_WORK']]

    # Caminho para imagens aniversariantes
    path_aniv = 'C:\\A1fer\\htdocs\\a1ferramentas\\weba1\\static\\aniversariantes\\'

    # Lista caminho das imagens de aniversariantes
    images_aniv = [f for f in os.listdir(path_aniv)
                  if os.path.isfile(os.path.join(path_aniv, f))
                  and "Erro" not in f and f.endswith(".png") or f.endswith(".jpg")]

    # Monta lista de dicionários com informações dos arquivos de imagem
    file_info = [{'nome_extensao': f,
                  'caminho': f"aniversariantes/{f}",
                  'config': f"aniversariantes/config_template/config_{f}",
                  'tamanho': f"{os.stat(os.path.join(path_aniv, f)).st_size / (1024 * 1024):.2f} MB"
                            if os.stat(os.path.join(path_aniv, f)).st_size > (1024 * 1024)
                            else f"{os.stat(os.path.join(path_aniv, f)).st_size / 1024:.2f} KB",
                  'criado': datetime.datetime.fromtimestamp(os.path.getctime(os.path.join(path_aniv, f))).strftime('%A, %d de %B de %Y, %H:%M:%S'),
                  'modificado': datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(path_aniv, f))).strftime('%A, %d de %B de %Y, %H:%M:%S')
                  } for f in images_aniv]

    context = {'file_info': file_info, 'users': joined_df.sort_values('NOME'), 'range': range(100)}
    return context


def return_message_update_image(file, nome_arquivo, user):
    """
    Função para substituir arquivos de imagem originais e movê-los para pasta old
    """
    try:
        # Pastas de referência para salvar arquivos
        path_template_aniv = 'C:\\A1fer\\htdocs\\rhdevel\\'
        path_template_aniv_static = 'C:\\A1fer\\htdocs\\a1ferramentas\\weba1\\static\\aniversariantes\\'

        # Cria a subpasta 'old_template' se ainda não existir
        subpasta = os.path.join(path_template_aniv, 'old_template')
        os.makedirs(subpasta, exist_ok=True)

        # Cria caminho completo do Novo arquivo
        caminho_arquivo = os.path.join(path_template_aniv, nome_arquivo)

        # Pega a data e hora atual no formato string
        datetime_now = datetime.datetime.now().strftime('%d_%m_%Y_%H_%M_%S')

        # Move o arquivo original para a subpasta 'old_template'
        shutil.move(caminho_arquivo, os.path.join(subpasta, f'{nome_arquivo.split(".")[0]}_{user}_{datetime_now}.{nome_arquivo.split(".")[1]}'))

        # Salva o novo arquivo com o nome definido em nome_arquivo nas pastas de controle
        with open(os.path.join(path_template_aniv, nome_arquivo), 'wb') as f:
            f.write(open(file, 'rb').read())
        with open(os.path.join(path_template_aniv_static, nome_arquivo), 'wb') as f:
            f.write(open(file, 'rb').read())

        return {'success': f'Arquivo {nome_arquivo} alterado com sucesso!'}

    except Exception as e:
        return {'error': f"Erro ao substituir arquivo: {str(e)}"}


def return_message_update_data_aniv(dict_request):
    try:
        # Percorre o dicionário para reescrever os valores conforme o banco
        dict_rewriten = {key: 1 if value is True else 0
                        if value is False else None
                        if value == '' else value
                        for key, value in dict_request.items()}

        # Busca o objeto TbPerson através do id e após o objeto TbAniverSchedule
        obj_tb_person = TbPerson.objects.get(tb_per_id_cg=str(dict_rewriten['id_cg']).replace(',0', ''))
        obj_tb_person_aniv = TbAniverSchedule.objects.filter(tb_an_sc_id_person=obj_tb_person)

        # Verifica se o objeto existe por segurança
        if obj_tb_person_aniv.exists():
            obj_tb_person_aniv = obj_tb_person_aniv[0]
            obj_tb_person_aniv.tb_an_sc_send_aniv = dict_rewriten['check_aniv']
            obj_tb_person_aniv.tb_an_sc_send_aniv_work = dict_rewriten['check_aniv_work']
            obj_tb_person_aniv.tb_an_sc_send_consider_aniv_work = dict_rewriten['check_consider']
            obj_tb_person_aniv.tb_an_sc_send_consider_time_work = dict_rewriten['data_considerar']
            obj_tb_person_aniv.save()
        else:
            return {'error': f"Erro ao alterar dados de aniversariante {dict_rewriten['nome']}, "
                             f"Usuário não existe no banco"}

        return {'success': f"Dados do colaborador {dict_rewriten['nome']} alterados com sucesso!"}
    except Exception as e:
        return {'error': f"Erro ao alterar dados de aniversariantes: {str(e)}"}


def bring_matcode_desc(matcode:str):
    str_desc = ''
    obj_owner = None
    compound_letter = ''
    obj_material = TbMaterial.objects.filter(material_code=matcode)
    if obj_material.exists():
        obj_material = obj_material.first()
        return obj_material.material_long_desc
    for index, letter in enumerate(matcode):

        if index == 0:
            obj_rule = TbRule.objects.filter(rule_owner=0, rule_code=letter)
            if obj_rule.exists():
                obj_rule = obj_rule.first()
                #str_desc = obj_rule.rule_name
                obj_owner = obj_rule
            else:
                return str_desc
        else:
            compound_letter += letter
            if compound_letter:
                obj_rule = TbRule.objects.filter(rule_owner=obj_owner.pk, rule_code=compound_letter)
            else:
                obj_rule = TbRule.objects.filter(rule_owner=obj_owner.pk, rule_code=letter)

            if obj_rule.exists():
                obj_rule = obj_rule.first()
                if index > 2:
                    str_desc += f' {obj_rule.rule_name}'
                obj_owner = obj_rule
                compound_letter = ''
            else:
                obj_rule = TbRule.objects.filter(Q(rule_owner=obj_owner.pk) & (Q(rule_code='-') | Q(rule_code='--')))
                if obj_rule.exists():
                    # obj_rule = obj_rule.first()
                    for obj_rul in obj_rule:
                        obj_rule_item = TbRuleItem.objects.filter(rule_id=obj_rul.pk, item_code=compound_letter)
                        if obj_rule_item.exists():
                            obj_rule_item = obj_rule_item.first()
                            str_desc += f' {obj_rule_item.item_name}'
                            compound_letter = ''
                            obj_owner = obj_rul
                            break
                else:
                    continue

    return str_desc

