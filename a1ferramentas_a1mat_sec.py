# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from os import listdir, remove
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import ExcelFile, DataFrame, np
from tkinter import messagebox
from time import strftime
from pyodbc import connect

from a1ferramentas_a1tip import db_mat
from a1ferramentas_a1rev import verifica_valor


def soma_mat_sec(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    mat = DataFrame({"TAG":[np.nan], "CODA1":[np.nan], "QUANT":[np.nan], "UNID":[np.nan], "DESC":[np.nan], "DIM":[np.nan], "FAM":[np.nan], "PESO":[np.nan]})
    mat2 = DataFrame({})
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        return DataFrame({})
    eng = kwargs.get("eng")
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    for arq in list_dir:
        if "~$" not in arq:
            file = loc_arq+"/"+arq
            label = kwargs.get("label")
            if label:
                #Caso tenha um label para ser usado como barra de progresso.
                index_arq = list_dir.index(arq)+1
                len_dir = len(list_dir)
                label.place(width=int(350*index_arq/len_dir)+40)
                label.configure(text=str(index_arq)+"/"+str(len_dir))
                label.update()
            if ".txt" in file:
                #Caso o arquivo tenha a extensão .txt o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y for y in x.split(";") if y != "\n"] for x in arq_rows]
                    arq_rows = DataFrame(rows)
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    return DataFrame({})
                #Coleta dos dados
                for index, values in arq_rows.iterrows():
                    if eng:
                        cursor.execute("""select material_unit, tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family, material_weight 
                        from tb_material inner join tb_material_eng on tb_material.material_id = tb_material_eng.tb_material_eng_tb_material_fk
                        where material_code=?""", values[1])
                        key = cursor.fetchone()
                        if key:
                            unid, desc, dim, fam, peso = key[0], key[1], key[2], key[3], key[4]
                    else:
                        key = db_mat(values[1])
                        unid, desc, dim, fam, peso = key[4], key[2], key[6], key[16], key[7]
                    if key:
                        #Caso o CODA1 esteja no banco de dados.
                        new_row = True
                        if mat["TAG"].isin([values[0]]).any():
                            area = mat[mat["TAG"]==values[0]]
                            if area["CODA1"].isin([values[1]]).any():
                                new_row = False
                                pos = area[area["CODA1"]==values[1]].index[0]
                        if new_row:
                            df = DataFrame({"TAG":[values[0]], "CODA1":[values[1]], "QUANT":[float(values[2])], "UNID":[unid], "DESC":[desc], 
                                            "DIM":[dim], "FAM":[fam], "PESO":[peso]})
                            mat = mat.append(df, ignore_index=True)
                        else:
                            mat.at[pos, "QUANT"] = float(values[2]) + mat["QUANT"].iloc[pos]
                                  
    mat.dropna(subset=["TAG", "CODA1"], inplace=True)
    mat.sort_values(by=["CODA1"], inplace=True)
    mat.reset_index(inplace=True, drop=True)
    return mat, mat2


def imprimir_mat_sec(template, df, rev, **kwargs):
    """
    Recebe um DataFrame com os materiais somados,
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    template : str
        local do arquivo que será usado como referência;
    df : DataFrame 
        dataframe do pandas com a lista de materiais somados;
    rev : int
        Número da revisão.
    """  
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        return None, None
    #Remove as linhas vazias do template.
    title_list = ("Relatório Geral", "Anexo I Relat Revisões", "Anexo II Relat Total Suporte")
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title)
        if pyxl_sheet.max_row > pd_sheet.shape[0]+1:
            if rev == 0:
                pyxl_sheet.delete_rows(12, pyxl_sheet.max_row)
            else:
                pyxl_sheet.delete_rows(pd_sheet.shape[0]+2, pyxl_sheet.max_row)
    #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
    pyxl_sheet = pyxl_wb["Anexo I Relat Revisões"]
    rev_column=0
    for j in range(1, pyxl_sheet.max_column+1):
        value = pyxl_sheet.cell(row=11, column=j).value
        if "REV" in value:
            rev_column = j+1
    #Salva como backup para que o arquivo possar ser lido pelo pandas            
    if rev > 0:
        pyxl_sheet.insert_cols(rev_column, 1)
        bk_template = template.replace('.xlsx', '_bk.xlsx')
        pyxl_wb.save(bk_template)
        pd_wb = ExcelFile(bk_template)
        remove(bk_template)
        #Verifica se o CODA1 está no dataframe.
        for j in range(12, pyxl_sheet.max_row+1):
            if df["CODA1"].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
                pyxl_sheet.cell(row=j, column=rev_column).value = -1*pyxl_sheet.cell(row=j, column=rev_column-1).value
            else:
                pyxl_sheet.cell(row=j, column=rev_column).value = 0
            pyxl_sheet.cell(row=j, column=rev_column+2).value = 0
    else:
        rev_column-=1
    pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
    pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
    pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
    pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
    #Atualiza o campo total já solicitado pegando o valor de total necessário no projeto.
    pyxl_sheet = pyxl_wb["Relatório Geral"]
    for j in range(12, pyxl_sheet.max_row+1):
        #Verifica se o CODA1 está no dataframe.
        if df["CODA1"].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
            old_value = verifica_valor(pyxl_sheet.cell(row=j, column=7).value,float)
            if type(old_value) != float:
                old_value = 0
            pyxl_sheet.cell(row=j, column=6).value = old_value
            pyxl_sheet.cell(row=j, column=7).value = 0
            pyxl_sheet.cell(row=j, column=8).value = -1*old_value
            pyxl_sheet.cell(row=j, column=11).value = 0
    #zera as colunas quantidade e peso para recalcular.
    pyxl_sheet = pyxl_wb["Anexo II Relat Total Suporte"]
    for j in range(12, pyxl_sheet.max_row+1):
        if df["TAG"].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
            area = df[df["TAG"]==pyxl_sheet.cell(row=j, column=1).value]
            if area["CODA1"].isin([pyxl_sheet.cell(row=j, column=2).value]).any():
                pyxl_sheet.cell(row=j, column=8).value = 0
                pyxl_sheet.cell(row=j, column=9).value = 0
    #Varredura nos valores somados.
    label = kwargs.get("label")
    for i in range(df.shape[0]):
        #Caso tenha um label para ser usado como barra de progresso.
        if label:
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=str(i+1)+"/"+str(df.shape[0]))
            label.update()
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            #Atualização caso a planilha seja Relatório Geral.
            if title == "Relatório Geral":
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
                    pyxl_sheet.cell(row=loc,column=6).value = 0
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["DIM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=10).value = round(df["PESO"].iloc[i],2)
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_g_value = verifica_valor(pyxl_sheet.cell(row=loc,column=7).value,float)
                column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
                column_k_value = verifica_valor(pyxl_sheet.cell(row=loc,column=11).value,float)
                if type(column_g_value) != float:
                    column_g_value = 0.0
                if type(column_h_value) != float:
                    column_h_value = 0.0
                if type(column_k_value) != float:
                    column_k_value = 0.0
                pyxl_sheet.cell(row=loc,column=7).value = round(column_g_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=8).value = round(column_h_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=11).value = round(column_k_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
                #Sinalização do status do material.
                column_h_value = pyxl_sheet.cell(row=loc,column=8).value
                if column_h_value == 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "-"
                elif column_h_value > 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "COMPRA"
                elif column_h_value < 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "SOBRA"
            #Atualização caso a planilha seja Anexo I Relat Revisões.
            elif title == "Anexo I Relat Revisões":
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
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["DIM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(df["PESO"].iloc[i],2)
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_rev_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column).value,float)
                column_rev_plus2_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column+2).value,float)
                if type(column_rev_value) != float:
                    column_rev_value = 0.0
                if type(column_rev_plus2_value) != float:
                    column_rev_plus2_value = 0.0
                pyxl_sheet.cell(row=loc,column=rev_column).value = round(column_rev_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(column_rev_plus2_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
            #Atualização caso a planilha seja Anexo II.
            elif title == "Anexo II Relat Total Suporte":
                max_column = 10
                new_row = True
                if pd_sheet[pd_sheet.columns[0]].isin([df["TAG"].iloc[i]]).any():
                    #Caso a tag já exista na lista.
                    area = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TAG"].iloc[i]]#Coluna 0 é onde a tag fica no documento
                    if area[area.columns[1]].isin([df["CODA1"].iloc[i]]).any():
                        #Verifica se o código está dentro da tag e encontra a linha onde ele está no documento.
                        loc = area[area[area.columns[1]]==df["CODA1"].iloc[i]].index[0]+2
                        new_row = False
                    else:
                        #Caso o código não esteja dentro da tag ele é adcionado ao final.
                        area = pd_sheet[pd_sheet[pd_sheet.columns[0]]<df["TAG"].iloc[i]]
                        if area.empty:
                            area = pd_sheet[pd_sheet[pd_sheet.columns[0]]<df["TAG"].iloc[i]]
                            loc = area.index[0]+3
                        else:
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
                    pyxl_sheet.cell(row=loc,column=10).value = "-"
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=5).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["DIM"].iloc[i]
                #Quantidade da revisão anterior.
                column_h_value = verifica_valor(pyxl_sheet.cell(row=loc,column=8).value,float)
                column_i_value = verifica_valor(pyxl_sheet.cell(row=loc,column=9).value,float)
                if type(column_h_value) != float:
                    column_h_value = 0
                if type(column_i_value) != float:
                    column_i_value = 0
                pyxl_sheet.cell(row=loc,column=8).value = round(column_h_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=9).value = round(column_i_value + df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
            #Formatação das células.        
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
    #Formata as células da coluna revisão atual.            
    pyxl_sheet = pyxl_wb["Anexo I Relat Revisões"]
    for i in range(12, pyxl_sheet.max_row):
        if pyxl_sheet.cell(row=i,column=rev_column).value == None:
            pyxl_sheet.cell(row=i,column=rev_column).value = 0
        pyxl_sheet.cell(row=i, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
        pyxl_sheet.cell(row=i, column=rev_column).font = Font(name="Arial", sz=11)
        pyxl_sheet.cell(row=i, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
        
    return pyxl_wb, pd_wb
