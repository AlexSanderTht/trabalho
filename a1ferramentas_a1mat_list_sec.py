# -*- coding: utf-8 -*-
"""
Created on Thu Mar 26 14:42:22 2020

@author: luiz.rocha
"""
from openpyxl.styles import Border, Alignment, Side, Font

from a1ferramentas_a1mat_sec import soma_mat_sec, imprimir_mat_sec
from a1ferramentas_a1lst_sec import soma_lst_sec, imprimir_lst_sec


def soma_mat_lst(loc_arq, **kwargs):
    df1 = soma_mat_sec(loc_arq, **kwargs)[0]
    df2 = soma_lst_sec(loc_arq, **kwargs)[0]
    return df1, df2
    

def imprimir_mat_lst(template, df, rev, tipo_lista, **kwargs):
    df2 = kwargs.get("df2")
    pyxl_wb1, pd_wb1, title_list1 = imprimir_mat_sec(template, df, rev, 'mat_sec', **kwargs)
    pyxl_wb2, pd_wb2, title_list2 = imprimir_lst_sec(template, df2, rev, tipo_lista, **kwargs)
    pyxl_sheet1 = pyxl_wb1[title_list1[-1]]
    pyxl_sheet2 = pyxl_wb2[title_list2[0]]
    for i in range(12, pyxl_sheet2.max_row+1):
        for j in range(1, pyxl_sheet2.max_column+1):
            pyxl_sheet1.cell(row=i,column=j).value = pyxl_sheet2.cell(row=i,column=j).value
            pyxl_sheet1.cell(row=i, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet1.cell(row=i, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet1.cell(row=i, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
    return pyxl_wb1, pd_wb1, title_list1 + title_list2