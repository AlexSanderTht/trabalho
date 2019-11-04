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
                label.place(width=int(340*index_arq/len_dir)+50)
                label.configure(text=f"ETAPA: 1/3\n{round(index_arq*100/len_dir, 2)}%")
                label.update()
            if ".csv" in file or ".txt" in file:
                #Caso o arquivo tenha a extensão .txt o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y for y in x.split(";") if y != "\n"] for x in arq_rows]
                    arq_rows = DataFrame(rows)
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    return DataFrame({}), DataFrame({})
                #Coleta dos dados
                for index, values in arq_rows.iterrows():
                    #Seleciona as três primeiras colunas e remove os espaços da string.
                    values = values[:3]
                    values[0] = values[0].replace(" ", "").replace('"', "")
                    values[1] = values[1].replace(" ", "")
                    values[2] = values[2].replace(" ", "")
                    #Verifica se é um código.
                    cursor.execute("select material_id from tb_material where material_code=?", values[1])
                    if not cursor.fetchone():
                        cursor.execute("select group_id from tb_group where group_code=?", values[1])
                        key = cursor.fetchone()
                        #Verifica se é um conjunto.
                        if not key:
                            messagebox.showinfo("Aviso", f"Os descritivos não foram encontrados em {arq} para o código {values[1]}")
                            return DataFrame({})
                        else:
                            #Adiciona os ids enquanto o indice i for menor que o tamanho da lista.
                            id_list = [(key[0], values[2])]
                            i=0
                            while i < len(id_list):
                                cursor.execute("""select tb_group_sub.group_id, sub_qty 
                                               from tb_group inner join tb_group_sub on tb_group.group_id = tb_group_sub.sub_owner 
                                               where tb_group.group_id=?""", id_list[i][0])
                                for ids, qty in cursor.fetchall():
                                    id_list.append((ids, qty*id_list[i][1]))
                                i+=1
                        #pega os materiais dos conjuntos multiplicados pela quantidade.
                        new_values = []
                        for ids, qty in id_list:
                            cursor.execute("""select material_code, item_qty
                                           from tb_group_item inner join tb_material
                                           on tb_group_item.material_id = tb_material.material_id
                                           where group_id=?""", ids)
                            for key in cursor.fetchall():
                                new_values.append((values[0], key[0], key[1]*qty))
                    else:
                        new_values = [(values[0], values[1], values[2])]
                    #Pega os descritivos dos ids encontrados.
                    for values in new_values:
                        key = False
                        #Verifica se é uma lista com os descritivos em inglês.
                        if eng:
                            cursor.execute("""select material_unit, tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family, material_weight 
                            from tb_material inner join tb_material_eng on tb_material.material_id = tb_material_eng.tb_material_eng_tb_material_fk
                            where material_code=?""", values[1])
                            key = cursor.fetchone()
                        #O descritivo em português será utilizado caso não exista um descritivo em inglês.
                        if not key:
                            cursor.execute("""select material_unit, material_long_desc, material_dimension, family_name, material_weight 
                            from tb_material inner join tb_family on tb_material.family_id = tb_family.family_id
                            where material_code=?""", values[1])
                            key = cursor.fetchone()
                        #Caso o CODA1 esteja no banco de dados.
                        new_row = True
                        if mat["TAG"].isin([values[0]]).any():
                            area = mat[mat["TAG"]==values[0]]
                            if area["CODA1"].isin([values[1]]).any():
                                new_row = False
                                pos = area[area["CODA1"]==values[1]].index[0]
                        if new_row:
                            df = DataFrame({"TAG":[values[0]], "CODA1":[values[1]], "QUANT":[float(values[2])], "UNID":[key[0]], "DESC":[key[1]], 
                                            "DIM":[key[2]], "FAM":[key[3]], "PESO":[key[4]]})
                            mat = mat.append(df, ignore_index=True)
                        else:
                            mat.at[pos, "QUANT"] = float(values[2]) + mat["QUANT"].iloc[pos]
    #Organiza por código e remove os nulos.                              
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
    title_list = pyxl_wb.sheetnames[1:]
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title, skiprows=10)
        pd_sheet.dropna(axis=1, how="all", inplace=True)
        pd_sheet.dropna(axis=0, how="all", inplace=True)
        if pyxl_sheet.max_row > pd_sheet.shape[0]+11:
            if rev == 0:
                pyxl_sheet.delete_rows(12, pyxl_sheet.max_row)
            else:
                pyxl_sheet.delete_rows(pd_sheet.shape[0]+12, pyxl_sheet.max_row)
        if pyxl_sheet.max_column > pd_sheet.shape[1]:
            pyxl_sheet.delete_cols(pd_sheet.shape[1]+1, pyxl_sheet.max_column)
    #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
    pyxl_sheet = pyxl_wb[title_list[1]]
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
        for i in range(12, pyxl_sheet.max_row+1):
            qtd_rev_anterior = verifica_valor(pyxl_sheet.cell(row=j, column=rev_column-1).value, float)
            if type(qtd_rev_anterior) != float:
                qtd_rev_anterior = 0.0
            pyxl_sheet.cell(row=i, column=rev_column).value = -1*qtd_rev_anterior
            pyxl_sheet.cell(row=i, column=rev_column+2).value = 0
            #Formatação da coluna de revisão
            pyxl_sheet.cell(row=i, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=i, column=rev_column).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=i, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
    else:
        rev_column-=1
    pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
    pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
    pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
    pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
    #Atualiza o campo total já solicitado pegando o valor de total necessário no projeto.
    pyxl_sheet = pyxl_wb[title_list[0]]
    for j in range(12, pyxl_sheet.max_row+1):
        #Faz o balanço para todo o relatório geral.
        old_value = verifica_valor(pyxl_sheet.cell(row=j, column=7).value,float)
        if type(old_value) != float:
            old_value = 0
        pyxl_sheet.cell(row=j, column=6).value = old_value
        pyxl_sheet.cell(row=j, column=7).value = 0
        pyxl_sheet.cell(row=j, column=8).value = -1*old_value
        pyxl_sheet.cell(row=j, column=11).value = 0
    #Varredura nos valores somados, skiprows=10.
    label = kwargs.get("label")
    for i in range(df.shape[0]):
        #Caso tenha um label para ser usado como barra de progresso.
        if label:
            label.place(width=int(300*i/df.shape[0])+50)
            label.configure(text=f"ETAPA: 2/3\n{round((i+1)*100/df.shape[0], 2)}%")
            label.update()
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            #Atualização caso a planilha seja Relatório Geral.
            if title == title_list[0]:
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
            #Atualização caso a planilha seja Anexo I Relat Revisões.
            elif title == title_list[1]:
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
            #Formatação das células.        
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if j==2:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    #Organiza por tag para refazer Anexo II.
    df.sort_values(by=["TAG"], inplace=True)
    max_column = 10
    pyxl_sheet = pyxl_wb[title_list[2]]
    pyxl_sheet.delete_rows(12, pyxl_sheet.max_row)
    for i in range(df.shape[0]):
        #Caso tenha um label para ser usado como barra de progresso.
        if label:
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=f"ETAPA: 3/3\n{round((i+1)*100/df.shape[0], 2)}")
            label.update()
        #Atualização caso a planilha seja Anexo II.
        loc = pyxl_sheet.max_row+1
        pyxl_sheet.cell(row=loc,column=1).value = df["TAG"].iloc[i]
        pyxl_sheet.cell(row=loc,column=2).value = df["CODA1"].iloc[i]
        pyxl_sheet.cell(row=loc,column=3).value = "-"
        pyxl_sheet.cell(row=loc,column=4).value = "-"
        pyxl_sheet.cell(row=loc,column=5).value = df["DESC"].iloc[i]
        pyxl_sheet.cell(row=loc,column=6).value = df["UNID"].iloc[i]
        pyxl_sheet.cell(row=loc,column=7).value = df["DIM"].iloc[i]
        pyxl_sheet.cell(row=loc,column=8).value = round(df["QUANT"].iloc[i],2)
        pyxl_sheet.cell(row=loc,column=9).value = round(df["QUANT"].iloc[i]*df["PESO"].iloc[i],2)
        pyxl_sheet.cell(row=loc,column=10).value = "-"
        #Formatação das células.        
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1,max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==5:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
    #Faz o balanço no anexo I.            
    pyxl_sheet = pyxl_wb[title_list[0]]
    eng = kwargs.get("eng")
    if eng:
        status = ["-", "PURCHASE", "REMAINING/LEFTOVERS"]
    else:
        status = ["-", "COMPRA", "SOBRA"]
    for i in range(12, pyxl_sheet.max_row+1):
        column_h_value = verifica_valor(pyxl_sheet.cell(row=i,column=8).value,float)
        if type(column_h_value) != float:
            column_h_value = 0.0
        if column_h_value == 0.0:
            pyxl_sheet.cell(row=i,column=9).value = status[0]
        elif column_h_value > 0.0:
            pyxl_sheet.cell(row=i,column=9).value = status[1]
        elif column_h_value < 0.0:
            pyxl_sheet.cell(row=i,column=9).value = status[2]
        
    return pyxl_wb, pd_wb
