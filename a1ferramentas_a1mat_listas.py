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
from pyodbc import connect
from tempfile import NamedTemporaryFile

from a1ferramentas_a1translator import format_dim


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


def list_template(template, rev, tipo_lista):
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        return None, None, None, None
    #Cria a aba DC para lista de primários caso não exista
    if tipo_lista == 'lst_pri' and 'DC' not in pyxl_wb.sheetnames:
        pyxl_wb.create_sheet(title='DC')
    if not rev:
        rev = 0
    #Remove a CAPA e o COVER A1.
    title_list = pyxl_wb.sheetnames[1:]
    if "COVER A1" in title_list:
        title_list.remove("COVER A1")
    elif "COVER ARAUCO" in title_list:
        title_list.remove("COVER ARAUCO")
    #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
    pyxl_sheet = pyxl_wb[title_list[1]]
    rev_column=0
    for j in range(1, pyxl_sheet.max_column+1):
        value = str(pyxl_sheet.cell(row=11, column=j).value)
        if "REV" in value:
            rev_column = j+1
    #Cria a coluna revisão atual.      
    if rev > 0:
        #Formatação da coluna de revisão.
        if rev_column != 0:
            pyxl_sheet.insert_cols(rev_column, 1)
            pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
            pyxl_sheet.cell(row=9, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=10, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
            pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
            pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
            pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))        
    else:
        rev_column-=1
    #Cria a coluna dos IDS em todas as planilhas.
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        if rev != 0:
            for i in range(12, pyxl_sheet.max_row+1):
                if pyxl_sheet.cell(row=i,column=1).value == None:
                    break
                if tipo_lista == 'lst_pri':
                    #Insere o ID para lista de primários.
                    if title == title_list[0]:
                        pyxl_sheet.cell(row=i,column=37).value = f"""{pyxl_sheet.cell(row=i,column=1).value}-{format_dim(pyxl_sheet.cell(row=i,column=8).value)}-{int(pyxl_sheet.cell(row=i,column=4).value)}-{int(pyxl_sheet.cell(row=i,column=3).value)}-{pyxl_sheet.cell(row=i,column=2).value}-{pyxl_sheet.cell(row=i,column=5).value}"""
                    elif title == title_list[1]:
                        pyxl_sheet.cell(row=i,column=30).value = f"""{pyxl_sheet.cell(row=i,column=1).value}-{format_dim(pyxl_sheet.cell(row=i,column=8).value)}-{int(pyxl_sheet.cell(row=i,column=4).value)}-{int(pyxl_sheet.cell(row=i,column=3).value)}-{pyxl_sheet.cell(row=i,column=2).value}-{pyxl_sheet.cell(row=i,column=5).value}"""                   
                    elif title == title_list[2]:
                        pyxl_sheet.cell(row=i,column=11).value = f"""{pyxl_sheet.cell(row=i,column=1).value}-{pyxl_sheet.cell(row=i,column=6).value}-{pyxl_sheet.cell(row=i,column=7).value}-{int(pyxl_sheet.cell(row=i,column=9).value)}-{int(pyxl_sheet.cell(row=i,column=8).value)}"""                   
                    elif title == title_list[3]:
                        pyxl_sheet.cell(row=i,column=9).value = f"""{pyxl_sheet.cell(row=i,column=1).value}-{int(pyxl_sheet.cell(row=i,column=8).value)}-{int(pyxl_sheet.cell(row=i,column=7).value)}-{pyxl_sheet.cell(row=i,column=4).value}"""                                     
                elif tipo_lista == 'lst_iso':
                    #Insere o ID para lista de isolamento.
                    if title == title_list[0]:
                        pyxl_sheet.cell(row=i,column=13).value = f"""{pyxl_sheet.cell(row=i,column=2).value}, {pyxl_sheet.cell(row=i,column=3).value}, {pyxl_sheet.cell(row=i,column=6).value}"""   
                    elif title == title_list[1]:
                        pyxl_sheet.cell(row=i,column=9).value = f"""{pyxl_sheet.cell(row=i,column=1).value}, {pyxl_sheet.cell(row=i,column=3).value}, {pyxl_sheet.cell(row=i,column=4).value}"""   
                    elif title == title_list[2]:
                        pyxl_sheet.cell(row=i,column=5).value = f"""{pyxl_sheet.cell(row=i,column=2).value}, {pyxl_sheet.cell(row=i,column=3).value}"""   
        else:
            for j in range(1, 38):#Maior coluna entre todas as listas.
                try:
                    pyxl_sheet.cell(row=12,column=j).value = '-'
                except:
                    pass
    bk_template = template.replace('.xlsx', '_bk.xlsx')
    pyxl_wb.save(bk_template)
    pd_wb = ExcelFile(bk_template)
    remove(bk_template)
    #Remove as linhas.
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)
    if tipo_lista == 'mat_lst':
        title_list = [title_list[-1]]
    return pyxl_wb, pd_wb, title_list, rev_column
