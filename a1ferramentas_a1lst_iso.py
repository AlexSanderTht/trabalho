# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
#from os import listdir
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import DataFrame, ExcelFile #, np
#from openpyxl import load_workbook
#from tkinter import messagebox
#from pyodbc import connect

from a1ferramentas_a1rev import verifica_valor, progress_bar
from a1ferramentas_a1mat_listas import list_template

def soma_lst_iso(arq1, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    mat2 = DataFrame({})
    pd_wb = ExcelFile(arq1)
    mat1 = pd_wb.parse(sheet_name=pd_wb.sheet_names[0], skiprows=1, header=None) 
    mat1[4] = mat1[4].astype("str")
    label = kwargs.get("label")
    bar = progress_bar(label, mat1.shape[0], 'ETAPA 1/2')
    next(bar)
    for index, row in mat1.iterrows():
        mat1[0].at[index] = row[0].replace('/', '')
        mat1[1].at[index] = row[1]
        mat1[4].at[index] = row[4].replace('degC', '')
        try:
            mat1[7].at[index] = float(row[7].replace('mm', ''))#float(row[7])
        except:
            mat1[7].at[index] = float(row[7])
            
        next(bar)
    mat1[8] = [str(row[5])+", "+str(row[4])+", "+str(row[6]) for index, row in mat1.iterrows()]
    mat1[9] = [str(row[1])+", "+str(row[5])+", "+str(row[4]) for index, row in mat1.iterrows()]
    mat1[10] = [str(row[1])+", "+str(row[3]) for index, row in mat1.iterrows()]
    
    #mat1.sort_values(by=[8], inplace=True)
    #mat1.reset_index(inplace=True, drop=True)
    #mat1.drop_duplicates([8], inplace=True)
    #mat1.reset_index(inplace=True, drop=True)
    return mat1, mat2


def format_line(pyxl_sheet, loc, max_column, left_list):
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
    pyxl_sheet.row_dimensions[loc].height = 30
    for j in range(1,max_column+1):
        pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
        pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
        pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
        if j in left_list:
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
        
        #if title == title_list[0] and j==2:
        #    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
        #elif title == title_list[1] and j==3:
        #    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)


def imprimir_lst_iso(template, df_bk, rev, tipo_lista, **kwargs):
    """
    Recebe um DataFrame com os materiais somados,
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    template : str
        local do arquivo que será usado como referência;
    df_bk : DataFrame 
        dataframe do pandas com a lista de materiais somados;
    rev : int
        Número da revisão.
    """
    pyxl_wb, pd_wb, title_list, rev_column = list_template(template, rev, tipo_lista)
    #Varredura nos valores somados.
    label = kwargs.get("label")
    #Atualização caso a planilha seja Relatório Geral.
    df = df_bk.copy()
    df.sort_values(by=[8], inplace=True)
    df.reset_index(inplace=True, drop=True)
    title = title_list[0]
    pyxl_sheet = pyxl_wb[title]
    pd_sheet = pd_wb.parse(sheet_name=title, header=None, skiprows=11)
    max_column = 12
    bar = progress_bar(label, df.shape[0], 'ETAPA 2/4')
    next(bar)
    for i in range(df.shape[0]):
        loc = pyxl_sheet.max_row
        if pyxl_sheet.cell(row=loc,column=13).value != df[8].iloc[i]:
            loc += 1
        #Caso o código já exista na lista.
        max_value = 0
        if pd_sheet[12].isin([df[8].iloc[i]]).any():
            ind = pd_sheet[pd_sheet[12]==df[8].iloc[i]].index[0]
            max_value = max(pd_sheet[6].iloc[ind], pd_sheet[7].iloc[ind])
        #Atualização dos campos.
        pyxl_sheet.cell(row=loc,column=1).value = '-'
        pyxl_sheet.cell(row=loc,column=2).value = df[5].iloc[i]
        pyxl_sheet.cell(row=loc,column=3).value = df[4].iloc[i]
        if "Tub" in str(df[5].iloc[i]):
            pyxl_sheet.cell(row=loc,column=4).value = 'm'
        else:
            pyxl_sheet.cell(row=loc,column=4).value = 'pç'
        pyxl_sheet.cell(row=loc,column=5).value = '-'
        pyxl_sheet.cell(row=loc,column=6).value = df[6].iloc[i]
        pyxl_sheet.cell(row=loc,column=7).value = max_value
        pyxl_sheet.cell(row=loc,column=11).value = '-'
        pyxl_sheet.cell(row=loc,column=12).value = '-'
        pyxl_sheet.cell(row=loc,column=13).value = df[8].iloc[i]
        #Quantidade anterior será utilizada para calcular o valor atual.
        column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
        if type(column_h_value) != float:
            column_h_value = 0.0
        pyxl_sheet.cell(row=loc,column=8).value = column_h_value + float(df[7].iloc[i])
        format_line(pyxl_sheet, loc, max_column, [2])
        next(bar)
    #Atualização caso a planilha seja Anexo II Relat Revisões.        
    df = df_bk.copy()
    df.sort_values(by=[9], inplace=True)
    df.reset_index(inplace=True, drop=True)
    title = title_list[1]
    pyxl_sheet = pyxl_wb[title]
    pd_sheet = pd_wb.parse(sheet_name=title, header=None, skiprows=11)
    max_column = 8    
    bar = progress_bar(label, df.shape[0], 'ETAPA 3/4')
    next(bar)     
    for i in range(df.shape[0]):        
        loc = pyxl_sheet.max_row
        if pyxl_sheet.cell(row=loc,column=9).value != df[9].iloc[i]:
            loc += 1
        pyxl_sheet.cell(row=loc,column=1).value = df[1].iloc[i]
        pyxl_sheet.cell(row=loc,column=2).value = '-'
        pyxl_sheet.cell(row=loc,column=3).value = df[5].iloc[i]
        pyxl_sheet.cell(row=loc,column=4).value = df[4].iloc[i]
        if "Tub" in df[5].iloc[i]:
            pyxl_sheet.cell(row=loc,column=5).value = 'm'
        else:
            pyxl_sheet.cell(row=loc,column=5).value = 'pç'
        #Quantidade anterior será utilizada para calcular o valor atual.
        column_f_value = verifica_valor(pyxl_sheet.cell(row=loc,column=6).value,float)
        if type(column_f_value) != float:
            column_f_value = 0.0
        pyxl_sheet.cell(row=loc,column=6).value = column_f_value + float(df[7].iloc[i])        
        pyxl_sheet.cell(row=loc,column=7).value = '-'
        pyxl_sheet.cell(row=loc,column=8).value = df[6].iloc[i]
        pyxl_sheet.cell(row=loc,column=9).value = df[9].iloc[i]
        #Formatação das células.
        format_line(pyxl_sheet, loc, max_column, [3])
        next(bar)     
    #Atualização caso a planilha seja Anexo III. 
    df = df_bk.copy()
    df.sort_values(by=[10], inplace=True)
    df.drop_duplicates([10], inplace=True)
    df.reset_index(inplace=True, drop=True)  
    title = title_list[2]
    pyxl_sheet = pyxl_wb[title]
    pd_sheet = pd_wb.parse(sheet_name=title, header=None, skiprows=11)    
    item_ind = 1
    max_column = 4
    bar = progress_bar(label, df.shape[0], 'ETAPA 4/4')
    next(bar)     
    for i in range(df.shape[0]):
        loc = pyxl_sheet.max_row+1
        pyxl_sheet.cell(row=loc,column=1).value = item_ind
        pyxl_sheet.cell(row=loc,column=2).value = df[1].iloc[i]
        pyxl_sheet.cell(row=loc,column=3).value = df[3].iloc[i]
        pyxl_sheet.cell(row=loc,column=5).value = df[10].iloc[i]
        #pyxl_sheet.cell(row=loc,column=4).value = rev
        #Formatação das células.
        item_ind += 1
        format_line(pyxl_sheet, loc, max_column, [])
        next(bar)    
    #Faz o balanço no Relatório Geral.            
    eng = kwargs.get("eng")
    if eng:
        status = ["-", "PURCHASE", "REMAINING/LEFTOVERS"]
    else:
        status = ["-", "COMPRA", "SOBRA"]
    pyxl_sheet = pyxl_wb[title_list[0]]    
    for i in range(12, pyxl_sheet.max_row+1):
        pyxl_sheet.cell(row=i,column=9).value = pyxl_sheet.cell(row=i,column=8).value - pyxl_sheet.cell(row=i,column=7).value
        pyxl_sheet.cell(row=i,column=7).value = round(pyxl_sheet.cell(row=i,column=7).value, 2)
        pyxl_sheet.cell(row=i,column=8).value = round(pyxl_sheet.cell(row=i,column=8).value, 2)
        pyxl_sheet.cell(row=i,column=9).value = round(pyxl_sheet.cell(row=i,column=9).value, 2)
        column_h_value = verifica_valor(pyxl_sheet.cell(row=i,column=9).value,float)
        if type(column_h_value) != float:
            column_h_value = 0.0
        if column_h_value == 0.0:
            pyxl_sheet.cell(row=i,column=10).value = status[0]
        elif column_h_value > 0.0:
            pyxl_sheet.cell(row=i,column=10).value = status[1]
        elif column_h_value < 0.0:
            pyxl_sheet.cell(row=i,column=10).value = status[2]
    #Faz o balanço no anexo II.   
    pyxl_sheet = pyxl_wb[title_list[1]]    
    for i in range(12, pyxl_sheet.max_row+1):
        pyxl_sheet.cell(row=i,column=6).value = round(pyxl_sheet.cell(row=i,column=6).value, 2)
    return pyxl_wb, pd_wb, title_list
