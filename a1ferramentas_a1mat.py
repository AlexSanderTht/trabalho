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
from os import listdir, getcwd, remove
from numpy import dtype, vstack, array, delete, sort, size
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side
from pandas import ExcelFile
from tkinter import messagebox

from a1ferramentas_a1tip import db_mat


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
                label.place(width=int(350*index_arq/len_dir)+40)
                label.configure(text=str(index_arq)+"/"+str(len_dir))
                label.update()
            if ".xsr" in file:
                try:
                    arq_rows = open(file).readlines()
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    #print("Versão do arquivo não é suportada pela versão do AutoCAD que está ativa!")
                    return
                rows = [[y for y in x.split(" ") if y != ""] for x in arq_rows]
                for values in rows:
                    key = db_mat(values[1], file)
                    if not key:
                        return
                    if values[1] not in mat["CODA1"]:#Caso novo CODA1.
                        newrow =  [(values[1], values[2], values[0], key[4], key[2], key[6], key[16], key[7])]
                        newrow = array(newrow, dtype=data_type) 
                        mat = vstack((mat,newrow))
                    
                    else:
                        pos = list(mat["CODA1"]).index(values[1])
                        mat["QUANT"][pos] += values[2]
                                  
    mat = delete(mat, (0), axis=0)
    mat = sort(mat, order="CODA1",axis=0)
    return mat

pd_sheet = pd_wb.parse(sheet_name="Anexo I Relat Revisões")
pyxl_sheet = pyxl_wb["Relatório Geral"]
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
                pyxl_sheet.insert_cols(rev_column, 1)
            
            
            if title == "Anexo II Relat Total Suporte":
                ref_column = 1
            else:
                ref_column = 0
            
            if pd_sheet[pd_sheet.columns[ref_column]].isin([array["CODA1"].item(i)]).any():
                #Caso o código já exista na lista.
                loc = pd_sheet[pd_sheet[pd_sheet.columns[ref_column]]==array["CODA1"].item(i)].index[0]+2
                if qtd_rev_ant == 0 and title == "Relatório Geral":
                    #Quantidade da revisão anterior será utilizada para calcular o peso total
                    qtd_rev_ant = pyxl_sheet.cell(row=loc,column=7).value
                
                if title == "Relatório Geral":
                    #Atualização caso a planilha seja Relatório Geral.
                    pyxl_sheet.cell(row=loc,column=6).value = qtd_rev_ant
                    pyxl_sheet.cell(row=loc,column=7).value = qtd_rev_ant + array["QUANT"].item(i)
                    pyxl_sheet.cell(row=loc,column=8).value = array["QUANT"].item(i)
                    pyxl_sheet.cell(row=loc,column=11).value = (qtd_rev_ant + array["QUANT"].item(i))*array["PESO"].item(i)
                    #Sinalização do status do material.
                    if array["QUANT"].item(i) == 0.0:
                        pyxl_sheet.cell(row=loc,column=9).value = "-"
                    elif array["QUANT"].item(i) > 0.0:
                        pyxl_sheet.cell(row=loc,column=9).value = "COMPRA"
                    elif array["QUANT"].item(i) < 0.0:
                        pyxl_sheet.cell(row=loc,column=9).value = "SOBRA"
                elif title == "Anexo I Relat Revisões":
                    #Atualização caso a planilha seja Anexo I Relat Revisões.
                    pyxl_sheet.cell(row=loc,column=rev_column).value = array["QUANT"].item(i)
                    pyxl_sheet.cell(row=loc,column=rev_column+2).value = (qtd_rev_ant + array["QUANT"].item(i))*array["PESO"].item(i)
                elif title == "Anexo II Relat Total Suporte":
                    #Atualização caso a planilha seja Anexo II Relat Total Suporte.
                    pyxl_sheet.cell(row=loc,column=8).value = qtd_rev_ant + array["QUANT"].item(i)
                    pyxl_sheet.cell(row=loc,column=9).value = (qtd_rev_ant + array["QUANT"].item(i))*array["PESO"].item(i)
                
            else:
                #Caso o código não exista na lista.
                loc = pyxl_sheet.max_row+1
                if title == "Anexo II Relat Total Suporte":
                    pass
                else:
                    pyxl_sheet.cell(row=loc,column=1).value = array["CODA1"].item(i)
                    pyxl_sheet.cell(row=loc,column=2).value = array["DESC"].item(i)
                    pyxl_sheet.cell(row=loc,column=3).value = array["UNID"].item(i)
                    pyxl_sheet.cell(row=loc,column=4).value = array["DIM"].item(i)
                    pyxl_sheet.cell(row=loc,column=5).value = array["FAM"].item(i)
                    
                    
                pyxl_sheet.cell(row=loc,column=1).value = loc - 9
                pyxl_sheet.cell(row=loc,column=2).value = array["CODA1"].item(i)
                if ext1:
                    pyxl_sheet.cell(row=loc,column=3).value = array["EXT1"].item(i)
                
                if ext2:
                    pyxl_sheet.cell(row=loc,column=4).value = array["DESC"].item(i)+" -"+array["EXT2"].item(i)
                else:
                    pyxl_sheet.cell(row=loc,column=4).value = array["DESC"].item(i)
            
                pyxl_sheet.cell(row=loc,column=5).value = array["UNID"].item(i)
                pyxl_sheet.cell(row=loc,column=rev_column).value = array["QUANT"].item(i)
                pyxl_sheet.cell(row=loc,column=13).value = array["QUANT"].item(i)
                
    return pyxl_wb, pd_wb, template
