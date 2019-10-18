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

from a1ferramentas_a1tip import db_mat
from a1ferramentas_a1rev import verifica_valor


def soma_lst_pri(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    mat = DataFrame({"CODE":[np.nan], "TIPO":[np.nan], "SFRP":[np.nan], "L":[np.nan], "H":[np.nan], "DESP":[np.nan], "DESC":[np.nan], "UNID":[np.nan], 
                     "DIM":[np.nan], "FAM":[np.nan], "QUANT":[np.nan], "PESOU":[np.nan], "PESOT":[np.nan]})
    mat2 = DataFrame({})
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        return DataFrame({})   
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
            if "LISTA-PRIM-LINHAS" in file:
                #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y.replace(" ", "") for y in x.split(";") if y != "\n"] for x in arq_rows]
                    arq_rows = DataFrame(rows[1:], columns=["CODE","ID","DESC","","-","TIPO","DIM","L","H","DESP"])
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    return DataFrame({})
                #Coleta dos dados
                arq_rows.dropna(subset=["CODE", "TIPO"], inplace=True)
                arq_rows.sort_values(by=["TIPO"], inplace=True)
                arq_rows.reset_index(inplace=True, drop=True)
                mat2 = arq_rows
            elif file == loc_arq+"/LISTA-PRIM":
                #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y.replace(" ", "") for y in x.split(";") if y != "\n"] for x in arq_rows]
                    arq_rows = DataFrame(rows[1:], columns=rows[0])
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    return DataFrame({})
                #Coleta dos dados
                for index, values in arq_rows.iterrows():
                    """
                    key = db_mat(values[1])
                    if key:
                        #Caso o CODA1 esteja no banco de dados.
                    """
                    values["QTD"] = verifica_valor(values["QTD"], float)
                    values["PesoTotal(kg)"] = verifica_valor(values["PesoTotal(kg)"], float)
                    values["Diam."] = "DN "+values["Diam."].replace('in', '"')
                    df = DataFrame({"CODE":[values["CODE"]], "TIPO":[values["Tipo"]], "SFRP":[values["SpecFRP"]], "L":[values["L(mm)"]], 
                                    "H":[values["H(mm)"]], "DESP":[values["DESP3"]], "DESC":["-"], "UNID":["-"], "DIM":[values["Diam."]], 
                                    "FAM":["-"], "QUANT":[values["QTD"]], "PESOU":[values["PesoUnit.(Kg)"]], "PESOT":[values["PesoTotal(kg)"]]})
                    mat = mat.append(df, ignore_index=True)
                                  
    mat.dropna(subset=["TIPO", "DIM"], inplace=True)
    mat.sort_values(by=["TIPO"], inplace=True)
    mat.reset_index(inplace=True, drop=True)
    return mat, mat2


def imprimir_lst_pri(template, df, rev, **kwargs):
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
    df2 = kwargs.get("df2")
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        return None, None
    
    title_list = ("Relatório Geral", "Anexo I Relat Revisões", "Anexo II Primários por Linha")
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
        #Verifica se a tag está no dataframe.
        code = f"""{pyxl_sheet.cell(row=12, column=1).value}-{pyxl_sheet.cell(row=12, column=8).value.replace('"', 'in').replace('DN ', '')}-{pyxl_sheet.cell(row=12, column=4).value}-{pyxl_sheet.cell(row=12, column=3).value}-{pyxl_sheet.cell(row=12, column=5).value}"""
        if df["CODE"].isin([code]).any():
            old_value = verifica_valor(pyxl_sheet.cell(row=j, column=11).value,float)
            if type(old_value) != float:
                old_value = 0
            pyxl_sheet.cell(row=j, column=10).value = old_value
            pyxl_sheet.cell(row=j, column=11).value = 0
            pyxl_sheet.cell(row=j, column=12).value = -1*old_value
            pyxl_sheet.cell(row=j, column=15).value = 0
    #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
    pyxl_sheet = pyxl_wb["Anexo I Relat Revisões"]
    rev_column=0
    max_column = pyxl_sheet.max_column
    for j in range(1, max_column+1):
        value = pyxl_sheet.cell(row=11, column=j).value
        if "REV" in value:
            rev_column = j+1
    #Salva como backup para que o arquivo possar ser lido pelo pandas.
    if rev > 0:
        pyxl_sheet.insert_cols(rev_column, 1)
        bk_template = template.replace('.xlsx', '_bk.xlsx')
        pyxl_wb.save(bk_template)
        pd_wb = ExcelFile(bk_template)
        remove(bk_template)
        for j in range(12, pyxl_sheet.max_row+1):
            #Verifica se a tag está no dataframe.
            code = f"""{pyxl_sheet.cell(row=12, column=1).value}-{pyxl_sheet.cell(row=12, column=8).value.replace('"', 'in').replace('DN ', '')}-{pyxl_sheet.cell(row=12, column=4).value}-{pyxl_sheet.cell(row=12, column=3).value}-{pyxl_sheet.cell(row=12, column=5).value}"""
            if df["CODE"].isin([code]).any():
                pyxl_sheet.cell(row=j, column=rev_column).value = -1*pyxl_sheet.cell(row=j, column=rev_column-1).value
            else:
                pyxl_sheet.cell(row=j, column=rev_column).value = "-"
            pyxl_sheet.cell(row=j, column=rev_column+2).value = 0
    else:
        rev_column-=1    
    pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
    pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
    pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
    pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
    #zera as colunas para recalcular.
    """
    pyxl_sheet = pyxl_wb["Anexo II Primários por Linha"]
    for j in range(12, pyxl_sheet.max_row+1):
        pyxl_sheet.cell(row=j, column=8).value = 0
        pyxl_sheet.cell(row=j, column=9).value = 0
    """
    #
    #translator = Translator(to_lang="en", from_lang="pt")
    title_list = ("Relatório Geral", "Anexo I Relat Revisões")
    label = kwargs.get("label")
    for i in range(df.shape[0]):
        if label:
            #Caso tenha um label para ser usado como barra de progresso.
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=str(i)+"/"+str(df.shape[0]))
            label.update()
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            if title == "Relatório Geral":
                #Atualização caso a planilha seja Relatório Geral.
                max_column = 15                 
                
                
                new_row = True
                if pd_sheet[pd_sheet.columns[0]].isin([df["TIPO"].iloc[i]]).any():
                    #Caso a tag já exista na lista.
                    area = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TIPO"].iloc[i]]#Coluna 0 é onde a tag fica no documento
                    if area[area.columns[7]].isin([df["DIM"].iloc[i]]).any():
                        #Verifica se o código está dentro da tag e encontra a linha onde ele está no documento.
                        loc = area[area[area.columns[7]]==df["DIM"].iloc[i]].index[0]+2
                        new_row = False
                    else:
                        #Caso o código não esteja dentro da tag ele é adcionado ao final.
                        loc = area.index[-1]+3
                        pyxl_sheet.insert_rows(loc)
                else:
                    #Caso a tag não exista na lista.
                    loc = pyxl_sheet.max_row+1
                
                if new_row:
                    pyxl_sheet.cell(row=loc,column=1).value = df["TIPO"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=10).value = 0
                
                
                
                code = f"""{pyxl_sheet.cell(row=12, column=1).value}-{pyxl_sheet.cell(row=12, column=8).value.replace('"', 'in').replace('DN ', '')}-{pyxl_sheet.cell(row=12, column=4).value}-{pyxl_sheet.cell(row=12, column=3).value}-{pyxl_sheet.cell(row=12, column=5).value}"""
                if pd_sheet[pd_sheet.columns[0]].isin([df["CODA1"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["CODA1"].iloc[i]].index[0]+2
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row+1
                    pyxl_sheet.cell(row=loc,column=1).value = df["TIPO"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=10).value = 0
                
                
                
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=2).value = df["SFRP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["L"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["H"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["DESP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = df['DIM'].iloc[i]
                pyxl_sheet.cell(row=loc,column=9).value = df["FAM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=14).value = df["PESOU"].iloc[i]
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_k_value = verifica_valor(pyxl_sheet.cell(row=loc,column=11).value,float)
                column_l_value = verifica_valor(pyxl_sheet.cell(row=loc,column=12).value,float)
                column_o_value = verifica_valor(pyxl_sheet.cell(row=loc,column=15).value,float)
                if type(column_k_value) != float:
                    column_k_value = 0.0
                if type(column_l_value) != float:
                    column_l_value = 0.0
                if type(column_o_value) != float:
                    column_o_value = 0.0
                pyxl_sheet.cell(row=loc,column=11).value = round(column_k_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=12).value = round(column_l_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=15).value = round(column_o_value + df["PESOT"].iloc[i],2)
                #Sinalização do status do material.
                column_l_value = pyxl_sheet.cell(row=loc,column=12).value
                if column_l_value == 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "-"
                elif column_l_value > 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "COMPRA"
                elif column_l_value < 0.0:
                    pyxl_sheet.cell(row=loc,column=9).value = "SOBRA"
            elif title == "Anexo I Relat Revisões":
                #Atualização caso a planilha seja Anexo I Relat Revisões.
                max_column = rev_column+2
                new_row = True
                if pd_sheet[pd_sheet.columns[0]].isin([df["TIPO"].iloc[i]]).any():
                    #Caso a tag já exista na lista.
                    area = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TIPO"].iloc[i]]#Coluna 0 é onde a tag fica no documento
                    if area[area.columns[7]].isin([df["DIM"].iloc[i]]).any():
                        #Verifica se o código está dentro da tag e encontra a linha onde ele está no documento.
                        loc = area[area[area.columns[7]]==df["DIM"].iloc[i]].index[0]+2
                        new_row = False
                    else:
                        #Caso o código não esteja dentro da tag ele é adcionado ao final.
                        loc = area.index[-1]+3
                        pyxl_sheet.insert_rows(loc)
                else:
                    #Caso a tag não exista na lista.
                    loc = pyxl_sheet.max_row+1
                if new_row:
                    pyxl_sheet.cell(row=loc,column=1).value = df["TIPO"].iloc[i]
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=2).value = df["SFRP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["L"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["H"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["DESP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = df['DIM'].iloc[i]
                pyxl_sheet.cell(row=loc,column=9).value = df["FAM"].iloc[i]
                pyxl_sheet.cell(row=loc,column=rev_column+1).value = df["PESOU"].iloc[i]
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_rev_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column).value,float)
                column_rev_plus2_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column+2).value,float)
                if type(column_rev_value) != float:
                    column_rev_value = 0.0
                if type(column_rev_plus2_value) != float:
                    column_rev_plus2_value = 0.0
                pyxl_sheet.cell(row=loc,column=rev_column).value = round(column_rev_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(column_rev_plus2_value + df["PESOT"].iloc[i],2)                   
            #Formatação
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if j==6:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
                
    pyxl_sheet = pyxl_wb["Anexo I Relat Revisões"]
    for i in range(12, pyxl_sheet.max_row):
        if pyxl_sheet.cell(row=i,column=rev_column).value == None:
            pyxl_sheet.cell(row=i,column=rev_column).value = 0
        pyxl_sheet.cell(row=i, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
        pyxl_sheet.cell(row=i, column=rev_column).font = Font(name="Arial", sz=11)
        pyxl_sheet.cell(row=i, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
    #Atualização para Anexo II
    title = "Anexo II Primários por Linha"
    pyxl_sheet = pyxl_wb[title]
    pd_sheet = pd_wb.parse(sheet_name=title)
    for i in range(df2.shape[0]):
        if label:
            #Caso tenha um label para ser usado como barra de progresso.
            label.place(width=int(350*i/df2.shape[0])+40)
            label.configure(text=str(i)+"/"+str(df2.shape[0]))
            label.update()
        max_column = 10
        new_row = True
        if pd_sheet[pd_sheet.columns[0]].isin([df2["CODE"].iloc[i]]).any():
            #Caso a tag já exista na lista.
            area = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df2["CODE"].iloc[i]]#Coluna 0 é onde a tag fica no documento
            if area[area.columns[5]].isin([df2["TIPO"].iloc[i]]).any():
                #Verifica se o código está dentro da tag e encontra a linha onde ele está no documento.
                loc = area[area[area.columns[5]]==df2["TIPO"].iloc[i]].index[0]+2
                new_row = False
            else:
                #Caso o código não esteja dentro da tag ele é adcionado ao final.
                loc = area.index[-1]+3
                pyxl_sheet.insert_rows(loc)
        else:
            #Caso a tag não exista na lista.
            loc = pyxl_sheet.max_row+1
        
        if new_row:
            pyxl_sheet.cell(row=loc,column=1).value = df2["CODE"].iloc[i]
            pyxl_sheet.cell(row=loc,column=6).value = df2["TIPO"].iloc[i]
        #Atualização dos campos.
        pyxl_sheet.cell(row=loc,column=2).value = df2["ID"].iloc[i]
        pyxl_sheet.cell(row=loc,column=3).value = df2["DESC"].iloc[i]
        pyxl_sheet.cell(row=loc,column=7).value = df2["DIM"].iloc[i]
        pyxl_sheet.cell(row=loc,column=8).value = df2["L"].iloc[i]
        pyxl_sheet.cell(row=loc,column=9).value = df2["H"].iloc[i]
        pyxl_sheet.cell(row=loc,column=10).value = df2["DESP"].iloc[i]
        #Formatação das células.        
        pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1,max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==2:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
        
    return pyxl_wb, pd_wb
