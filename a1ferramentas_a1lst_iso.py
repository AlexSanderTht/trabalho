# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from os import listdir
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import DataFrame, np, ExcelFile
from openpyxl import load_workbook
from tkinter import messagebox
from pyodbc import connect

from a1ferramentas_a1rev import verifica_valor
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
    for index, row in mat1.iterrows():
        mat1[1].at[index] = row[1].split("_")[0]
        mat1[4].at[index] = row[4].replace("degC", "")
    mat1[8] = [row[5]+", "+row[4]+", "+row[6] for index, row in mat1.iterrows()]
    mat1.sort_values(by=[1], inplace=True)
    mat1.reset_index(inplace=True, drop=True)
    return mat1, mat2


def imprimir_lst_iso(template, df, rev, **kwargs):
    """
    Recebe um DataFrame com os materiais somados,
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    template : str
        local do arquivo que será usado como referência;
    df : DataFrame 
        dataframe do pandas com a lista de materiais somados;
    rev : int
        Número da revisão.
    """
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        return None, None
    
    title_list = pyxl_wb.sheetnames[1:]    
    #Faz o balanço para todo o relatório geral.
    pyxl_sheet = pyxl_wb[title_list[0]]
    pd_sheet = pd_wb.parse(sheet_name=title_list[0], header=None, skiprows=11)
    tam = pd_sheet.shape[0]+12
    for i in range(12, tam):
        column_g_value = verifica_valor(pyxl_sheet.cell(row=i, column=7).value,float)
        column_h_value = verifica_valor(pyxl_sheet.cell(row=i, column=8).value,float)
        if type(column_g_value) != float:
            column_g_value = 0
        if type(column_h_value) != float:
            column_h_value = 0
        pyxl_sheet.cell(row=i, column=7).value = max(column_g_value, column_h_value)
        pyxl_sheet.cell(row=i, column=8).value = 0
    pyxl_sheet.delete_rows(tam, pyxl_sheet.max_row+1)
    #Apaga os dados do Anexo II.
    pyxl_sheet = pyxl_wb[title_list[1]]
    pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)
    #Apaga os dados do Anexo III.
    pyxl_sheet = pyxl_wb[title_list[2]]
    pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)
    #Varredura nos valores somados.
    label = kwargs.get("label")
    for i in range(df.shape[0]):
        #Caso tenha um label para ser usado como barra de progresso.
        if label:
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=f"ETAPA: 1/1\n{round((i+1)*100/df.shape[0], 2)}%")
            label.update()
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title, header=None, skiprows=11)
            #Atualização caso a planilha seja Relatório Geral.
            if title == title_list[0]:
                max_column = 12
                pd_sheet[12] = [row[1]+", "+str(row[2])+", "+row[5] for index, row in pd_sheet.iterrows()]
                if pd_sheet[12].isin([df[8].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[12]==df[8].iloc[i]].index[0]+12
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    code = pyxl_sheet.cell(row=loc,column=2).value+", "+str(pyxl_sheet.cell(row=loc,column=3).value)+", "+pyxl_sheet.cell(row=loc,column=6).value
                    if code != df[8].iloc[i]:
                        loc += 1
                    pyxl_sheet.cell(row=loc,column=7).value = 0
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=1).value = '-'
                pyxl_sheet.cell(row=loc,column=2).value = df[5].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df[4].iloc[i]
                if "Tub" in df[5].iloc[i]:
                    pyxl_sheet.cell(row=loc,column=4).value = 'm'
                else:
                    pyxl_sheet.cell(row=loc,column=4).value = 'pç'
                pyxl_sheet.cell(row=loc,column=5).value = '-'
                pyxl_sheet.cell(row=loc,column=6).value = df[6].iloc[i]
                pyxl_sheet.cell(row=loc,column=11).value = '-'
                pyxl_sheet.cell(row=loc,column=12).value = '-'
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
                if type(column_h_value) != float:
                    column_h_value = 0.0
                pyxl_sheet.cell(row=loc,column=8).value = column_h_value + df[7].iloc[i]
            #Atualização caso a planilha seja Anexo I Relat Revisões.
            elif title == title_list[1]:
                max_column = 8
                loc = pyxl_sheet.max_row+1
                pyxl_sheet.cell(row=loc,column=1).value = df[1].iloc[i]
                pyxl_sheet.cell(row=loc,column=2).value = '-'
                pyxl_sheet.cell(row=loc,column=3).value = df[5].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df[4].iloc[i]
                if "Tub" in df[5].iloc[i]:
                    pyxl_sheet.cell(row=loc,column=5).value = 'm'
                else:
                    pyxl_sheet.cell(row=loc,column=5).value = 'pç'
                pyxl_sheet.cell(row=loc,column=6).value = df[7].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = '-'
                pyxl_sheet.cell(row=loc,column=8).value = df[6].iloc[i]
            #Atualização Anexo III.
            elif title == title_list[2]:
                max_column = 4
                loc = pyxl_sheet.max_row
                if pyxl_sheet.cell(row=loc,column=2).value != df[1].iloc[i]:
                    loc += 1
                pyxl_sheet.cell(row=loc,column=1).value = i+1
                pyxl_sheet.cell(row=loc,column=2).value = df[1].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df[3].iloc[i]
                #pyxl_sheet.cell(row=loc,column=4).value = rev
            #Formatação das células.        
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if title == title_list[0] and j==2:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
                elif title == title_list[1] and j==3:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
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
    return pyxl_wb, pd_wb, title_list
