# -*- coding: utf-8 -*-
"""
Created on Mon Sep  9 14:33:24 2019

@author: luiz.rocha
@author: marcelo.filho
"""

from win32com.client import Dispatch
from os import listdir
from tkinter import messagebox
#from tkinter import Tk, messagebox
#from tkinter.filedialog import askdirectory
from openpyxl import Workbook

#root = Tk()
#path = askdirectory()
#root.mainloop()

def new_book(path, book_type):
    try:
        files = listdir(path)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        #print("Falha em carregar a pasta!")
        return
    template = f"{path}/book_{path.split('/')[-1]}.xlsx"
    wb = Workbook()
    wb.save(template)#Template vazio
    excel1 = Dispatch("Excel.Application")
    excel2 = Dispatch("Excel.Application")
    wb_template = excel1.Workbooks.open(template)
    sheet_template = wb_template.Worksheets(1)#Planilha Vazia na ultima posição.
    for file in files:
        if ".xls" in file:
            wb_file = excel2.Workbooks.open(path+"/"+file)
            title_list = [sheet.Name for sheet in wb_file.Worksheets]
            for title in title_list:
                sheet_file = wb_file.Worksheets(title)#Planilha com dados.
                sheet_file.Copy(Before=sheet_template)#Com after não criava nada.
                #Edição para cada tipo de book.
                if book_type == "Comos":#Caso especial para o Comos.
                    if "@Project" in file:
                        wb_template.Worksheets(title).Name = "CAPA"
                    else:
                        value = sheet_file.Range("O20").Value
                        if value != None:
                            wb_template.Worksheets(title).Name = value
                    
            wb_file.Close()
    
    title_list = [sheet.Name for sheet in wb_template.Worksheets]
    sheet_template.Delete()#Planilha "Sheet" não está sendo deletada.
    
    if "CAPA" in title_list:
        sheet_template = wb_template.Worksheets("CAPA")
        sheet_template.Move(Before=wb_template.Worksheets(1))
    elif "LEGEND1" in title_list:
        sheet_template = wb_template.Worksheets("LEGEND1") 
        sheet_template.Move(Before=wb_template.Worksheets(1))
        
    wb_template.Save()
    wb_template.Close()
    return template
