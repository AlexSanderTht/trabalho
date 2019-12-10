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
    mat1[8] = [row[5]+", "+row[4].replace("degC", "")+", "+row[6] for index, row in mat1.iterrows()]
    return mat1, mat2


def imprimir_lts_iso(template, df, rev, **kwargs):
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
    
    #Varredura nos valores somados, skiprows=10.
    label = kwargs.get("label")
    for i in range(df.shape[0]):
        #Caso tenha um label para ser usado como barra de progresso.
        if label:
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=f"ETAPA: 2/3\n{round((i+1)*100/df.shape[0], 2)}%")
            label.update()
        for title in title_list[:2]:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            #Atualização caso a planilha seja Relatório Geral.
            if title == title_list[0]:
                max_column = 12
                if pd_sheet[pd_sheet.columns[0]].isin([df["CODA1"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["CODA1"].iloc[i]].index[0]+2
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["CODA1"].iloc[i]:
                        loc += 1
                    pyxl_sheet.cell(row=loc,column=1).value = df["CODA1"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=6).value = 0
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["DIM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=10).value = round(df["PESO"].iloc[i],2)
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_g_value = verifica_valor(pyxl_sheet.cell(row=loc,column=7).value,float)
                column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
                column_k_value = verifica_valor(pyxl_sheet.cell(row=loc,column=11).value,float)
                if type(column_g_value) != float:
                    column_g_value = 0.0
                if type(column_h_value) != float:
                    column_h_value = 0.0
                if type(column_k_value) != float:
                    column_k_value = 0.0
                pyxl_sheet.cell(row=loc,column=7).value = column_g_value + df["QUANT"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = column_h_value + df["QUANT"].iloc[i]
                pyxl_sheet.cell(row=loc,column=11).value = column_k_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i]
            #Atualização caso a planilha seja Anexo I Relat Revisões.
            elif title == title_list[1]:
                max_column = rev_column+2
                if pd_sheet[pd_sheet.columns[0]].isin([df["CODA1"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["CODA1"].iloc[i]].index[0]+2
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["CODA1"].iloc[i]:
                        loc += 1
                    pyxl_sheet.cell(row=loc,column=1).value = df["CODA1"].iloc[i]
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["DIM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(df["PESO"].iloc[i],2)
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_rev_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column).value,float)
                column_rev_plus2_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column+2).value,float)
                if type(column_rev_value) != float:
                    column_rev_value = 0.0
                if type(column_rev_plus2_value) != float:
                    column_rev_plus2_value = 0.0
                pyxl_sheet.cell(row=loc,column=rev_column).value = column_rev_value + df["QUANT"].iloc[i]
                pyxl_sheet.cell(row=loc,column=rev_column+2).value = column_rev_plus2_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i]
            #Formatação das células.        
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if j==2:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    #Organiza por tag para refazer Anexo II.
    df.sort_values(by=["TAG"], inplace=True)
    max_column = 10
    pyxl_sheet = pyxl_wb[title_list[2]]
    for i in range(df.shape[0]):
        #Caso tenha um label para ser usado como barra de progresso.
        if label:
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=f"ETAPA: 3/3\n{round((i+1)*100/df.shape[0], 2)}")
            label.update()
        #Atualização caso a planilha seja Anexo II.
        loc = pyxl_sheet.max_row+1
        pyxl_sheet.cell(row=loc,column=1).value = df["TAG"].iloc[i]
        pyxl_sheet.cell(row=loc,column=2).value = df["CODA1"].iloc[i]
        pyxl_sheet.cell(row=loc,column=3).value = "-"
        pyxl_sheet.cell(row=loc,column=4).value = "-"
        pyxl_sheet.cell(row=loc,column=5).value = df["DESC"].iloc[i]
        pyxl_sheet.cell(row=loc,column=6).value = df["UNID"].iloc[i]
        pyxl_sheet.cell(row=loc,column=7).value = df["DIM"].iloc[i]
        pyxl_sheet.cell(row=loc,column=8).value = round(df["QUANT"].iloc[i],2)
        pyxl_sheet.cell(row=loc,column=9).value = round(df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
        pyxl_sheet.cell(row=loc,column=10).value = "-"
        #Formatação das células.        
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1,max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==5:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
    #Faz o balanço no anexo I.            
    eng = kwargs.get("eng")
    if eng:
        status = ["-", "PURCHASE", "REMAINING/LEFTOVERS"]
    else:
        status = ["-", "COMPRA", "SOBRA"]
    rows = pyxl_wb[title_list[0]].max_row+1    
    for i in range(12, rows):
        for title in title_list[:2]:
            pyxl_sheet = pyxl_wb[title]
            if title == title_list[0]:
                pyxl_sheet.cell(row=i,column=7).value = round(pyxl_sheet.cell(row=i,column=7).value, 2)
                pyxl_sheet.cell(row=i,column=8).value = round(pyxl_sheet.cell(row=i,column=8).value, 2)
                pyxl_sheet.cell(row=i,column=11).value = round(pyxl_sheet.cell(row=i,column=11).value, 2)
                column_h_value = verifica_valor(pyxl_sheet.cell(row=i,column=8).value,float)
                if type(column_h_value) != float:
                    column_h_value = 0.0
                if column_h_value == 0.0:
                    pyxl_sheet.cell(row=i,column=9).value = status[0]
                elif column_h_value > 0.0:
                    pyxl_sheet.cell(row=i,column=9).value = status[1]
                elif column_h_value < 0.0:
                    pyxl_sheet.cell(row=i,column=9).value = status[2]
            elif title == title_list[1]:
                if pyxl_sheet.cell(row=i,column=rev_column-1).value == None:
                    pyxl_sheet.cell(row=i,column=rev_column-1).value = 0
                pyxl_sheet.cell(row=i,column=rev_column).value = round(pyxl_sheet.cell(row=i,column=rev_column).value, 2)
                pyxl_sheet.cell(row=i,column=rev_column+2).value = round(pyxl_sheet.cell(row=i,column=rev_column+2).value, 2)
    return pyxl_wb, pd_wb
