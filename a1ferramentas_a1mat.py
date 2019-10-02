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
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import ExcelFile, DataFrame, np, read_excel
from tkinter import messagebox
from time import strftime

from a1ferramentas_a1tip import db_mat
from a1ferramentas_a1rev import verifica_valor


def soma_mat(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    mat = DataFrame({"CODA1":[np.nan], "QUANT":[np.nan], "TAG":[np.nan], "UNID":[np.nan], "DESC":[np.nan], "DIM":[np.nan], "FAM":[np.nan], "PESO":[np.nan]})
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
                rows = [x for x in rows if "-" in x[0]]
                for values in rows:
                    if len(values) >= 3:
                        key = db_mat(values[1])
                        if key:
                            #Caso o CODA1 esteja no banco de dados.
                            if not mat["TAG"].isin([values[0]]).any():
                                #TAG nova.
                                df = DataFrame({"CODA1":[values[1]], "QUANT":[float(values[2])], "TAG":[values[0]], "UNID":[key[4]], "DESC":[key[2]], 
                                                "DIM":[key[6]], "FAM":[key[16]], "PESO":[key[7]]})
                                mat = mat.append(df, ignore_index=True)
                            else:
                                area = mat[mat["TAG"]==values[0]]
                                if not area["CODA1"].isin([values[1]]).any():
                                    #CODA1 novo.
                                    df = DataFrame({"CODA1":[values[1]], "QUANT":[float(values[2])], "TAG":[values[0]], "UNID":[key[4]], "DESC":[key[2]], 
                                                "DIM":[key[6]], "FAM":[key[16]], "PESO":[key[7]]})
                                    mat = mat.append(df, ignore_index=True)
                                else:
                                    pos = area[area["CODA1"]==values[1]].index[0]
                                    mat.at[pos, "QUANT"] = float(values[2]) + mat["QUANT"].iloc[pos]
                                  
    mat.dropna(subset=["TAG", "CODA1"], inplace=True)
    mat.sort_values(by=["CODA1"], inplace=True)
    mat.reset_index(inplace=True)
    return mat


def imprimir_mat(template, df, rev):
    """
    Recebe os valores em:
        - template = local do arquivo que será usado como referência;
        - df = dataframe do padas com a lista de materiais somados;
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
    
    #Atualiza o campo total já solicitado pegando o valor de total necessário no projeto.
    pyxl_sheet = pyxl_wb["Relatório Geral"]
    for j in range(12, pyxl_sheet.max_row+1):
        old_value = verifica_valor(pyxl_sheet.cell(row=j, column=7).value,float)
        if old_value == None:
            old_value = 0
        pyxl_sheet.cell(row=j, column=6).value = old_value
        pyxl_sheet.cell(row=j, column=8).value = -1*old_value
        pyxl_sheet.cell(row=j, column=7).value = 0
        pyxl_sheet.cell(row=j, column=11).value = 0
    
    #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
    rev_column=0
    pyxl_sheet = pyxl_wb["Anexo I Relat Revisões"]
    max_column = pyxl_sheet.max_column
    for j in range(1, max_column+1):
        value = pyxl_sheet.cell(row=11, column=j).value
        if type(value) == str:
            if "REV" in value:
                rev_column = j+1
                
    if rev > 0:
        #Salva como backup para que o arquivo possar ser lido pelo pandas
        pyxl_sheet.insert_cols(rev_column, 1)
        bk_template = template.replace('.xlsx', '_bk.xlsx')
        pyxl_wb.save(bk_template)
        bk_pd_wb = ExcelFile(bk_template)
        remove(bk_template)
    else:
        rev_column-=1
    
    if rev > 0:
        #Utiliza o valor da revisão anterior.
        for j in range(12, pyxl_sheet.max_row+1):
            pyxl_sheet.cell(row=j, column=rev_column).value = -1*pyxl_sheet.cell(row=j, column=rev_column-1).value
    else:
        for j in range(12, pyxl_sheet.max_row+1):
            pyxl_sheet.cell(row=j, column=rev_column).value = 0
    
    for j in range(12, pyxl_sheet.max_row+1):
            pyxl_sheet.cell(row=j, column=rev_column+2).value = 0
    
    pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
    pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
    pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
    pyxl_sheet.cell(row=10, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
    pyxl_sheet.cell(row=9, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
    
    #zera as colunas para recalcular.
    pyxl_sheet = pyxl_wb["Anexo II Relat Total Suporte"]
    for j in range(12, pyxl_sheet.max_row+1):
        pyxl_sheet.cell(row=j, column=8).value = 0
        pyxl_sheet.cell(row=j, column=9).value = 0
    
    for i in range(df.shape[0]):
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            if title == "Relatório Geral":
                #Atualização caso a planilha seja Relatório Geral.
                max_column = 11
                if pd_sheet[pd_sheet.columns[0]].isin([df["CODA1"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["CODA1"].iloc[i]].index[0]+2
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["CODA1"].iloc[i]:
                        loc += 1

                    pyxl_sheet.cell(row=loc,column=1).value = df["CODA1"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=3).value = df["UNID"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=4).value = df["DIM"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=6).value = 0
                    pyxl_sheet.cell(row=loc,column=10).value = round(df["PESO"].iloc[i],2)
                
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_g_value = verifica_valor(pyxl_sheet.cell(row=loc,column=7).value,float)
                column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
                column_l_value = verifica_valor(pyxl_sheet.cell(row=loc,column=11).value,float)
                if column_g_value == None:
                    column_g_value = 0
                if column_h_value == None:
                    column_h_value = 0
                if column_l_value == None:
                    column_l_value = 0
                pyxl_sheet.cell(row=loc,column=7).value = round(column_g_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=8).value = round(column_h_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=11).value = round(column_l_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
                
                #Sinalização do status do material.
                column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
                if column_h_value == None:
                    column_h_value = 0
                
                if column_h_value == 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "-"
                elif column_h_value > 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "COMPRA"
                elif column_h_value < 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "SOBRA"
            
            elif title == "Anexo I Relat Revisões":
                #Atualização caso a planilha seja Anexo I Relat Revisões.
                max_column = rev_column+2
                if pd_sheet[pd_sheet.columns[0]].isin([df["CODA1"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["CODA1"].iloc[i]].index[0]+2
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["CODA1"].iloc[i]:
                        loc += 1

                    pyxl_sheet.cell(row=loc,column=1).value = df["CODA1"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=3).value = df["UNID"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=4).value = df["DIM"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(df["PESO"].iloc[i],2)
                
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_rev_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column).value,float)
                column_rev_plus2_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column+2).value,float)
                if column_rev_value == None:
                    column_rev_value = 0
                if column_rev_plus2_value == None:
                    column_rev_plus2_value = 0
                
                pyxl_sheet.cell(row=loc,column=rev_column).value = round(column_rev_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(column_rev_plus2_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
            
            elif title == "Anexo II Relat Total Suporte":
                max_column = 10
                new_row = True
                if pd_sheet[pd_sheet.columns[0]].isin([df["TAG"].iloc[i]]).any():
                    #Caso a tag já exista na lista.
                    area = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TAG"].iloc[i]]#Coluna 0 é onde a tag fica no documento
                    if area[area.columns[1]].isin([df["CODA1"].iloc[i]]).any():
                        #Verifica se o código está dentro da tag e encontra a linha onde ele está no documento.
                        loc = area[pd_sheet[area.columns[1]]==df["CODA1"].iloc[i]].index[0]+2
                        new_row = False
                    else:
                        #Caso o código não esteja dentro da tag ele é adcionado ao final.
                        loc = area.index[-1]+3
                        pyxl_sheet.insert_rows(loc)
                    
                else:
                    #Caso a tag não exista na lista.
                    loc = pyxl_sheet.max_row+1
                
                if new_row:
                    pyxl_sheet.cell(row=loc,column=1).value = df["TAG"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=2).value = df["CODA1"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=3).value = "-"
                    pyxl_sheet.cell(row=loc,column=4).value = "-"
                    pyxl_sheet.cell(row=loc,column=5).value = df["DESC"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=6).value = df["UNID"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=7).value = df["DIM"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=10).value = "-"
                
                column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
                column_i_value = verifica_valor(pyxl_sheet.cell(row=loc,column=9).value,float)
                if column_h_value == None:
                    column_h_value = 0
                if column_i_value == None:
                    column_i_value = 0
                
                pyxl_sheet.cell(row=loc,column=8).value = round(column_h_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=9).value = round(column_i_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
                    
            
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
    if rev > 0:
        pd_wb = bk_pd_wb
    for i in range(12, pyxl_sheet.max_row):
        if pyxl_sheet.cell(row=i,column=rev_column).value == None:
            pyxl_sheet.cell(row=i,column=rev_column).value = 0
        pyxl_sheet.cell(row=i, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
        pyxl_sheet.cell(row=i, column=rev_column).font = Font(name="Arial", sz=11)
        pyxl_sheet.cell(row=i, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
        
    return pyxl_wb, pd_wb, template
