# -*- coding: utf-8 -*-
"""
Created on Thu Jul 11 16:07:08 2019

@author: luiz.rocha
"""
from openpyxl.utils import column_index_from_string as cifs
from openpyxl.styles import PatternFill
from tkinter import messagebox
from pandas import ExcelFile
from openpyxl import load_workbook


def verifica_valor(valor, tipo):
    """
    Verifica se o valor é float ou string sem numeros, 
    retorna o valor verificado se estiver tudo certo,
    se não retorna None.
    """
    try:
        valor = tipo(valor)
    except:
        valor = str(valor)
    
    if type(valor) == str:
        if not valor.isalpha():
            #String com número.
            try:
                valor = float(valor.replace(",","."))
                if tipo == int:
                    valor = int(valor)
            except:
                valor = None
        elif valor == 'None':
            valor = ""
    
    if type(valor) != tipo:
        valor = None
    return valor


def verificar_valores(valor1, valor2):
    """
    Verifica se dois valores são diferentes utilizando a
    função verifica_valor().
    """
    valor1 = verifica_valor(valor1, float)
    if valor1 == None:
        valor1 = verifica_valor(valor1, str)
    
    valor2 = verifica_valor(valor2, float)
    if valor2 == None:
        valor2 = verifica_valor(valor2, str)
    
    if type(valor1) == float and type(valor2) == float:
        if valor1 != valor2:
            return True
    elif type(valor1) == str and type(valor2) == str:
        if valor1.replace(" ", "") != valor2.replace(" ", ""):
            return True
    return False

def carregar_excel(file1, file2):
    """
    Carrega os arquivos de revisão.
    """
    if file1 == "":
        messagebox.showinfo("Aviso", "Arquivo n está faltando!")
        return None, None
    
    if file2 == "":
        messagebox.showinfo("Aviso", "Arquivo n+1 está faltando!")
        return None, None
    
    return load_workbook(file2), ExcelFile(file1)


def revisar_excel(pyxl_wb, pd_wb, key1, key2, rev):
    """
    Recebe os valores em:
        - pyxl_wb = workbook do openpyxl (n+1);
        - pd_wb = workbook do pandas (n);
        - key1 = coluna principal;
        - key2 = coluna seundária;
        - rev = revisão atual;
    ao final retorna um workbook do openpyxl.
    """
    if not key1:
        messagebox.showinfo("Aviso", "Chave 1 está faltando!")
        #print("key0 está faltando")
        return
    if not key2:
        key2 = key1
    
    key1 = verifica_valor(key1, str)
    if key1 == None:
        messagebox.showinfo("Aviso", "Chave 1 deve ser uma letra!")
        return
    key2 = verifica_valor(key2, str)
    if key2 == None:
        messagebox.showinfo("Aviso", "Chave 2 deve ser uma letra!")
        return
    
    try:
        rev = int(rev)
    except:
        messagebox.showinfo("Aviso", "Revisão deve ser um valor inteiro!")
        return
    
    key1 = cifs(key1)
    key2 = cifs(key2)
    
    for title in pyxl_wb.sheetnames:
        if title != "CAPA" and title != "LEGEND1":
            if title in pd_wb.sheet_names:
                pd_sheet = pd_wb.parse(sheet_name=title)
            else:
                pd_sheet = pd_wb.parse(sheet_name=pyxl_wb.sheetnames[0])
            
            pyxl_sheet = pyxl_wb[title]
            pyxl_sheet.sheet_view.view ="pageBreakPreview"
            if rev !=0:
                del_list = []
                for m in range(1, pyxl_sheet.max_row+1):
                    #Separa por área e depois verifica se a sequência está na área.
                    #Converte as colunas chaves e os valores de comparação para string.
                    pd_sheet[pd_sheet.columns[key1-1]] = pd_sheet[pd_sheet.columns[key1-1]].astype(str)
                    pd_sheet[pd_sheet.columns[key2-1]] = pd_sheet[pd_sheet.columns[key2-1]].astype(str)
                    area = pd_sheet[pd_sheet[pd_sheet.columns[key1-1]]==str(pyxl_sheet.cell(row=m, column=key1).value)]
                    new_row = None
                    #pd_sheet[pd_sheet[column]==value] Separa a parte dos dados em quem o valor na coluna é o mesmo do valor informado.
                    if area[area.columns[key2-1]].isin([str(pyxl_sheet.cell(row=m, column=key2).value)]).any() == False and pyxl_sheet.cell(row=m, column=key2).value != None:
                        new_row = True
                    elif pyxl_sheet.cell(row=m, column=key2).value != None:
                        new_row = False
                        loc = area[area[area.columns[key2-1]]==str(pyxl_sheet.cell(row=m, column=key2).value)].index[0]
                    
                    for n in range(1,pyxl_sheet.max_column+1):
                        if new_row == True:
                            #Pinta a linha inteira de amarelo (linha nova).
                            pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFF0F",end_color="FFFF0F",fill_type='solid')
                        elif new_row == False:
                            #Pinta o que mudou de amarelo (valor novo).
                            #print(f"Rev(n+1) {len(pyxl_sheet.cell(row=m, column=4).value)} : Rev(n) {len(pd_sheet[pd_sheet.columns[3]].iloc[loc])}")
                            if pyxl_sheet.cell(row=m,column=n).fill.fgColor.rgb == '00FFFF0F':
                                pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFFFF",end_color="FFFFFF",fill_type='solid')
                            
                            if verificar_valores(pyxl_sheet.cell(row=m,column=n).value, pd_sheet[pd_sheet.columns[n-1]].iloc[loc]):
                                pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFF0F",end_color="FFFF0F",fill_type='solid')
                    if new_row == False:
                        del_list.append(loc)
                
                #Linhas apagadas.
                if del_list:
                    m+=2
                    pd_sheet = pd_sheet.drop(index=del_list)
                    for values in pd_sheet.values:
                        if values[key1-1] != "nan" and values[key2-1] != "nan":
                            n=1
                            for value in values:
                                pyxl_sheet.cell(row=m, column=n).value = value
                                pyxl_sheet.cell(row=m, column=n).fill = PatternFill(start_color="FF0000",end_color="FF0000",fill_type='solid')
                                n+=1
                            m+=1
                                        
    return pyxl_wb
