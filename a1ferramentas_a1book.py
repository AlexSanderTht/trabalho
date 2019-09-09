# -*- coding: utf-8 -*-
"""
Created on Mon Sep  9 14:33:24 2019

@author: luiz.rocha
@author: marcelo.filho
"""

from win32com.client import Dispatch
from os import listdir
from tkinter import Tk
from tkinter.filedialog import askdirectory
from openpyxl import Workbook

#A linha máxima e a coluna máxima precisam ser encontrados.
#Valor caindo em lugar diferente na planihla Arq1
root = Tk()
path = askdirectory()
files = listdir(path)
template = f"{path}/template.xlsx"
wb = Workbook()
wb.save(template)#Template vazio
excel1 = Dispatch("Excel.Application")
excel2 = Dispatch("Excel.Application")
wb_template = excel1.Workbooks.open(template)
n = 0
for file in files:
    if ".xlsx" in file:
        wb_file = excel2.Workbooks.open(path+"/"+file)
        title_list = [sheet.Name for sheet in wb_file.Worksheets]
        for title in title_list:
            sheet_file = wb_file.Worksheets(title)#Planilha com dados.
            sheet_template = wb_template.Worksheets[n]#Planilha Vazia na ultima posição.
            sheet_template.Copy(Before=wb_template.Worksheets[0])#Copia sheet_template para a posição 0.
            sheet_template = wb_template.Worksheets[0]
            sheet_template.Name = title
            sheet_template.PasteSpecial(sheet_file.Range("A1:Z26").Copy())#Copia a planilha com dados e cola na planilha 0.
            n+=1#incrementa o indice da ultima posição.
        wb_file.Close()
        
wb_template.Save()
wb_template.Close()


root.mainloop()
