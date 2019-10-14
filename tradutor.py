# -*- coding: utf-8 -*-
"""
Created on Mon Oct 14 16:25:53 2019

@author: luiz.rocha
"""
from googletrans import Translator
from openpyxl import load_workbook
translator = Translator()
template = r"U:\Programas\A1MatListas\A4-5005-741-01-7510.xlsx"
pyxl_wb = load_workbook(template)
pyxl_sheet = pyxl_wb["Relatório Geral"]
for i in range(12, pyxl_sheet.max_row+1):
    print(i)
    src_string = pyxl_sheet.cell(row=i, column=2).value
    try:
        dest_string = translator.translate(src_string, dest="en", src="pt").text
        pyxl_sheet.cell(row=i, column=2).value = dest_string
    except:
        pass
    src_string = pyxl_sheet.cell(row=i, column=5).value
    try:
        dest_string = translator.translate(src_string, dest="en", src="pt").text
        pyxl_sheet.cell(row=i, column=5).value = dest_string
    except:
        pass
pyxl_wb.save("teste.xlsx")