# -*- coding: utf-8 -*-
"""
Created on Tue Sep 24 15:51:23 2019

@author: luiz.rocha
"""

# -*- coding: utf-8 -*-
"""
Created on Tue Jul  9 16:06:49 2019

@author: luiz.rocha
"""
from os import listdir, getcwd
from numpy import dtype, vstack, array, delete, sort, size, extract
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import ExcelFile, read_csv
from tkinter import messagebox
from time import strftime

from a1ferramentas_a1tip import db_mat
from a1ferramentas_a1rev import verifica_valor


def soma_mat(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    data_type = dtype([("CODA1","<U12"),("QUANT", float),("TAG","<U15"),
                       ("UNID", "<U4"),("DESC", f"<U{2**16}"),("DIM","<U30"),
                       ("FAM","<U15"),("PESO", float)])
    value = [("",0.0,"","","","","",0.0)]
    mat = array(value, dtype=data_type) 
    pos = 0 
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        #print("Falha em carregar a pasta!")
        return    
    for arq in list_dir:
        if "~$" not in arq:
            file = loc_arq+"/"+arq
            index_arq = list_dir.index(arq)+1
            len_dir = len(list_dir)
            label = kwargs.get("label")
            if label:
                #Caso tenha um label para ser usado como barra de progresso.
                label.place(width=int(350*index_arq/len_dir)+40)
                label.configure(text=str(index_arq)+"/"+str(len_dir))
                label.update()
            if ".xsr" in file:
                #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    #print("Não foi possível ler o arquivo!")
                    return
                rows = [[y for y in x.split(" ") if y != ""] for x in arq_rows]
                for values in rows:
                    if len(values) >= 3:
                        key = db_mat(values[1])
                        if key:
                            #Caso o CODA1 esteja no banco de dados.
                            if values[0] not in mat["TAG"]:
                                #TAG nova.
                                newrow =  [(values[1], float(values[2]), values[0], key[4], key[2], key[6], key[16], key[7])]
                                newrow = array(newrow, dtype=data_type) 
                                mat = vstack((mat,newrow))
                            else:
                                #TAG existente.
                                mat_tag = extract(mat["TAG"]==values[0],arr=mat)
                                if values[1] not in mat_tag["CODA1"]:
                                    newrow =  [(values[1], float(values[2]), values[0], key[4], key[2], key[6], key[16], key[7])]
                                    newrow = array(newrow, dtype=data_type) 
                                    mat = vstack((mat,newrow))
                                else:
                                    pos = list(mat_tag["CODA1"]).index(values[1])
                                    mat["QUANT"][pos] += float(values[2])
                                  
    mat = delete(mat, (0), axis=0)
    mat = sort(mat, order="CODA1",axis=0)
    return mat


def imprimir_mat(template, array, rev):
    """
    Recebe os valores em:
        - template = local do arquivo que será usado como referência;
        - array = array do numpy com a lista de típicos somados;
        - rev = Número da revisão.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """    
    if template == "":
        template = f"{getcwd()}/TEM-011_MTO-SUP-SEC.xlsx"
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        #print("Arquivo selecionado deve ser do tipo .xlsx")
        return None, None, None
    
    title_list = ("Relatório Geral", "Anexo I Relat Revisões", "Anexo II Relat Total Suporte")
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title)
        if pyxl_sheet.max_row > pd_sheet.shape[0]+1:
            if rev == 0:
                pyxl_sheet.delete_rows(12, pyxl_sheet.max_row)
            else:
                pyxl_sheet.delete_rows(pd_sheet.shape[0]+2, pyxl_sheet.max_row)
    
    rev_column=0
    for i in range(size(array,0)):
        qtd_rev_ant = 0
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            if rev_column == 0 and title == "Anexo I Relat Revisões":
                #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
                max_column = pyxl_sheet.max_column
                for j in range(1, max_column+1):
                    value = pyxl_sheet.cell(row=11, column=j).value
                    if type(value) == str:
                        if "REV" in value:
                            rev_column = j+1
                if rev > 0:
                    pyxl_sheet.insert_cols(rev_column, 1)
                else:
                    rev_column-=1
                
                pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
                pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
                pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
                pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=10, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=9, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
            if title == "Relatório Geral":
                #Atualização caso a planilha seja Relatório Geral.
                max_column = 11
                if pd_sheet[pd_sheet.columns[0]].isin([array["CODA1"].item(i)]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==array["CODA1"].item(i)].index[0]+2
                    if qtd_rev_ant == 0:
                        #Quantidade da revisão anterior será utilizada para calcular o peso total
                        qtd_rev_ant = verifica_valor(pyxl_sheet.cell(row=loc,column=7).value,float)
                    
                    pyxl_sheet.cell(row=loc,column=6).value = round(qtd_rev_ant,2)
                    pyxl_sheet.cell(row=loc,column=7).value = round(qtd_rev_ant + array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=8).value = round(array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=11).value = round((qtd_rev_ant + array["QUANT"].item(i))*array["PESO"].item(i),2)
                    #Sinalização do status do material.
                    if array["QUANT"].item(i) == 0.0:
                        pyxl_sheet.cell(row=loc,column=9).value = "-"
                    elif array["QUANT"].item(i) > 0.0:
                        pyxl_sheet.cell(row=loc,column=9).value = "COMPRA"
                    elif array["QUANT"].item(i) < 0.0:
                        pyxl_sheet.cell(row=loc,column=9).value = "SOBRA"
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row+1
                    pyxl_sheet.cell(row=loc,column=1).value = array["CODA1"].item(i)
                    pyxl_sheet.cell(row=loc,column=2).value = array["DESC"].item(i)
                    pyxl_sheet.cell(row=loc,column=3).value = array["UNID"].item(i)
                    pyxl_sheet.cell(row=loc,column=4).value = array["DIM"].item(i)
                    pyxl_sheet.cell(row=loc,column=5).value = array["FAM"].item(i)
                    pyxl_sheet.cell(row=loc,column=6).value = 0
                    pyxl_sheet.cell(row=loc,column=7).value = round(array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=8).value = round(array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=9).value = "COMPRA"
                    pyxl_sheet.cell(row=loc,column=10).value = round(array["PESO"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=11).value = round(array["QUANT"].item(i)*array["PESO"].item(i),2)
            
            elif title == "Anexo I Relat Revisões":
                #Atualização caso a planilha seja Anexo I Relat Revisões.
                max_column = rev_column+2
                if pd_sheet[pd_sheet.columns[0]].isin([array["CODA1"].item(i)]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==array["CODA1"].item(i)].index[0]+2
                    pyxl_sheet.cell(row=loc,column=rev_column).value = round(array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=rev_column+2).value = round((qtd_rev_ant + array["QUANT"].item(i))*array["PESO"].item(i))
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row+1
                    pyxl_sheet.cell(row=loc,column=1).value = array["CODA1"].item(i)
                    pyxl_sheet.cell(row=loc,column=2).value = array["DESC"].item(i)
                    pyxl_sheet.cell(row=loc,column=3).value = array["UNID"].item(i)
                    pyxl_sheet.cell(row=loc,column=4).value = array["DIM"].item(i)
                    pyxl_sheet.cell(row=loc,column=5).value = array["FAM"].item(i)
                    pyxl_sheet.cell(row=loc,column=rev_column).value = round(array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(array["PESO"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(array["QUANT"].item(i)*array["PESO"].item(i),2)
            
            elif title == "Anexo II Relat Total Suporte":
                max_column = 10
                if pd_sheet[pd_sheet.columns[0]].isin([array["TAG"].item(i)]).any():
                    #Caso a tag já exista na lista.
                    area = pd_sheet[pd_sheet[pd_sheet.columns[0]]==array["TAG"].item(i)]#Coluna 0 é onde a tag fica no documento
                    if area[area.columns[1]].isin([array["CODA1"].item(i)]).any():
                        #Verifica se o código está dentro da tag e encontra a linha onde ele está no documento.
                        loc = area[pd_sheet[area.columns[1]]==array["CODA1"].item(i)].index[0]+2
                        pyxl_sheet.cell(row=loc,column=8).value = round(qtd_rev_ant + array["QUANT"].item(i),2)
                        pyxl_sheet.cell(row=loc,column=9).value = round((qtd_rev_ant + array["QUANT"].item(i))*array["PESO"].item(i),2)
                    else:
                        #Caso o código não esteja dentro da tag ele é adcionado ao final.
                        loc = area[pd_sheet[area.columns[1]]<array["CODA1"].item(i)].index[-1]+3
                        pyxl_sheet.insert_rows(loc)
                        pyxl_sheet.cell(row=loc,column=1).value = array["TAG"].item(i)
                        pyxl_sheet.cell(row=loc,column=2).value = array["CODA1"].item(i)
                        pyxl_sheet.cell(row=loc,column=3).value = "-"
                        pyxl_sheet.cell(row=loc,column=4).value = "-"
                        pyxl_sheet.cell(row=loc,column=5).value = array["DESC"].item(i)
                        pyxl_sheet.cell(row=loc,column=6).value = array["UNID"].item(i)
                        pyxl_sheet.cell(row=loc,column=7).value = array["DIM"].item(i)
                        pyxl_sheet.cell(row=loc,column=8).value = round(array["QUANT"].item(i),2)
                        pyxl_sheet.cell(row=loc,column=9).value = round(array["PESO"].item(i)*array["QUANT"].item(i),2)
                        pyxl_sheet.cell(row=loc,column=10).value = "-"
                    
                else:
                    #Caso a tag não exista na lista.
                    loc = pyxl_sheet.max_row+1
                    pyxl_sheet.cell(row=loc,column=1).value = array["TAG"].item(i)
                    pyxl_sheet.cell(row=loc,column=2).value = array["CODA1"].item(i)
                    pyxl_sheet.cell(row=loc,column=3).value = "-"
                    pyxl_sheet.cell(row=loc,column=4).value = "-"
                    pyxl_sheet.cell(row=loc,column=5).value = array["DESC"].item(i)
                    pyxl_sheet.cell(row=loc,column=6).value = array["UNID"].item(i)
                    pyxl_sheet.cell(row=loc,column=7).value = array["DIM"].item(i)
                    pyxl_sheet.cell(row=loc,column=8).value = round(array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=9).value = round(array["PESO"].item(i)*array["QUANT"].item(i),2)
                    pyxl_sheet.cell(row=loc,column=10).value = "-"
            
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if title == "Anexo II Relat Total Suporte" and j==5:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
                elif title != "Anexo II Relat Total Suporte" and j==2:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
                
    pyxl_sheet = pyxl_wb["Anexo I Relat Revisões"]
    for i in range(12, pyxl_sheet.max_row):
        if pyxl_sheet.cell(row=i,column=rev_column).value == None:
            pyxl_sheet.cell(row=i,column=rev_column).value = 0
        pyxl_sheet.cell(row=i, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
        pyxl_sheet.cell(row=i, column=rev_column).font = Font(name="Arial", sz=11)
        pyxl_sheet.cell(row=i, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
        
    return pyxl_wb, pd_wb, template
