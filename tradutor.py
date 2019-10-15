# -*- coding: utf-8 -*-
"""
Created on Mon Oct 14 16:25:53 2019

@author: luiz.rocha
"""
from goslate import Goslate
from openpyxl import load_workbook
translator = Goslate()
template = r"U:\Programas\A1MatListas\Mat_Sec\LGA\rev0_TEM-011_MTO-SUP-SEC.xlsx"
pyxl_wb = load_workbook(template)
pyxl_sheet = pyxl_wb["Relatório Geral"]
for i in range(12, pyxl_sheet.max_row+1):
    print(i)
    src_string = pyxl_sheet.cell(row=i, column=2).value
    try:
        dest_string = translator.translate(src_string, target_language="en", source_language="pt")
        pyxl_sheet.cell(row=i, column=2).value = dest_string
    except:
        pass
    src_string = pyxl_sheet.cell(row=i, column=5).value
    try:
        dest_string = translator.translate(src_string, target_language="en", source_language="pt")
        pyxl_sheet.cell(row=i, column=5).value = dest_string
    except:
        pass
pyxl_wb.save(r"U:\Programas\A1MatListas\Mat_Sec\LGA\tra_rev0_TEM-011_MTO-SUP-SEC.xlsx")