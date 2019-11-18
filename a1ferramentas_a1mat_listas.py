# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from os import remove
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import ExcelFile
from time import strftime
from tkinter import messagebox

from a1ferramentas_a1rev import verifica_valor
from pyodbc import connect


def list_db_mat(code):
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    list_group_id = []
    cursor.execute("select group_id from tb_group where group_code = 'DC-925-T02.1'")
    group_id = cursor.fetchone()[0]
    list_group_id.append((group_id, 1.0))
    cursor.execute("""select tb_group_sub.group_id, sub_qty
                      from tb_group inner join tb_group_sub 
                      on tb_group.group_id = tb_group_sub.sub_owner 
                      where tb_group.group_id = 525108""")
    for row in cursor.fetchall():
        list_group_id.append((row[0], row[1]))


def list_template(template, total_column, rev):
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        return None, None
    #Remove as linhas vazias do template.
    title_list = pyxl_wb.sheetnames[1:]
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title, skiprows=10)
        if not pd_sheet.empty:
            pd_sheet.dropna(axis=1, how="all", inplace=True)
            pd_sheet.dropna(axis=0, how="all", inplace=True)
        if pyxl_sheet.max_row > pd_sheet.shape[0]+11:
            if rev == 0:
                pyxl_sheet.delete_rows(12, pyxl_sheet.max_row)
            else:
                pyxl_sheet.delete_rows(pd_sheet.shape[0]+12, pyxl_sheet.max_row)
        #if pyxl_sheet.max_column > pd_sheet.shape[1]:
        #    pyxl_sheet.delete_cols(pd_sheet.shape[1]+1, pyxl_sheet.max_column)
    #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
    pyxl_sheet = pyxl_wb[title_list[1]]
    rev_column=0
    for j in range(1, pyxl_sheet.max_column+1):
        value = str(pyxl_sheet.cell(row=11, column=j).value)
        if "REV" in value:
            rev_column = j+1
    #Faz o balanço para todo o Anexo I.           
    if rev > 0:
        pyxl_sheet.insert_cols(rev_column, 1)
        bk_template = template.replace('.xlsx', '_bk.xlsx')
        pyxl_wb.save(bk_template)
        pd_wb = ExcelFile(bk_template)
        remove(bk_template)
        for i in range(12, pyxl_sheet.max_row+1):
            qtd = 0
            for j in range(1, rev_column):
                if "REV" in pyxl_sheet.cell(row=11, column=j).value:
                    qtd_rev_anterior = verifica_valor(pyxl_sheet.cell(row=i, column=j).value, float)
                    if type(qtd_rev_anterior) != float:
                        qtd_rev_anterior = 0.0
                    qtd += qtd_rev_anterior                
            pyxl_sheet.cell(row=i, column=rev_column).value = -1*qtd
            if type(pyxl_sheet.cell(row=11, column=rev_column+2).value) == str:
                pyxl_sheet.cell(row=i, column=rev_column+2).value = 0
    else:
        rev_column-=1
    #Formatação da coluna de revisão.
    pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
    pyxl_sheet.cell(row=1, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=2, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=3, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=4, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=5, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=6, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=7, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=8, column=rev_column).border = Border(left=Side(style="thin"))
    pyxl_sheet.cell(row=9, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
    pyxl_sheet.cell(row=10, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
    pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
    pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
    pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
    #Faz o balanço para todo o relatório geral.
    pyxl_sheet = pyxl_wb[title_list[0]]
    for i in range(12, pyxl_sheet.max_row+1):
        old_value = verifica_valor(pyxl_sheet.cell(row=i, column=total_column).value,float)
        if type(old_value) != float:
            old_value = 0
        if old_value != 0:
            pyxl_sheet.cell(row=i, column=total_column-1).value = old_value
            pyxl_sheet.cell(row=i, column=total_column).value = 0
            pyxl_sheet.cell(row=i, column=total_column+1).value = -1*old_value
            if type(pyxl_sheet.cell(row=11, column=total_column+4).value) == str:
                pyxl_sheet.cell(row=i, column=total_column+4).value = 0
    #Apaga os dados do Anexo II.
    if len(title_list) > 2:
        pyxl_sheet = pyxl_wb[title_list[2]]
        pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)
    return pyxl_wb, pd_wb, title_list, rev_column
