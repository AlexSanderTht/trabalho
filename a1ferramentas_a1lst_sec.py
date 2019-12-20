# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from os import listdir
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import DataFrame, np
from tkinter import messagebox

from a1ferramentas_a1rev import verifica_valor, verificar_valores
from a1ferramentas_a1mat_listas import list_template


def soma_lst_sec(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    mat = DataFrame({"TAG":[np.nan], "STS":[np.nan], "TIPI":[np.nan], "TIPO":[np.nan], "REV":[np.nan], "A":[np.nan], "B":[np.nan], "C":[np.nan],
                     "ELEV":[np.nan], "NOTA":[np.nan], "QUANT":[np.nan]})
    mat2 = DataFrame({})
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        return DataFrame({})
    eng = kwargs.get("eng")
    if eng:
        desc = "SEE DRAWING"
    else:
        desc = "VER DESENHO"
    for arq in list_dir:
        if "~$" not in arq:
            file = loc_arq+"/"+arq
            label = kwargs.get("label")
            if label:
                #Caso tenha um label para ser usado como barra de progresso.
                index_arq = list_dir.index(arq)+1
                len_dir = len(list_dir)
                label.place(width=int(350*index_arq/len_dir)+40)
                label.configure(text=f"ETAPA: 1/2\n{round(index_arq*100/len_dir, 2)}%")
                label.update()
            if "LISTA-SECUNDÁRIOS" in file:
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y for y in x.split(";") if y != "\n"] for x in arq_rows]
                    arq_rows = DataFrame(rows[1:], columns=rows[0])
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    return DataFrame({})
                
                if "LISTA-SECUNDÁRIOS_ESPECIAIS" in file:
                    for index, values in arq_rows.iterrows():
                        values["Número do Suporte"] = values["Número do Suporte"].replace("/", "")
                        values["DESENHO"] = values["DESENHO"].replace("\n", "")
                        df = DataFrame({"TAG":[values["Número do Suporte"]], "STS":[values["Status"]], "TIPI":[values["DESENHO"]], "TIPO":[values["TIPO"]],
                                        "REV":["-"], "A":["-"], "B":["-"], "C":["-"], "D":["-"], "ELEV":[desc], "NOTA":["-"], "QUANT":[1]})
                        mat = mat.append(df, ignore_index=True)
                elif "LISTA-SECUNDÁRIOS" in file:
                    for index, values in arq_rows.iterrows():
                        if values["NOTAS"] == " ":
                            values["NOTAS"] = "-"
                        df = DataFrame({"TAG":[values["Número do Suporte"]], "STS":[values["Status"]], "TIPI":[values["Típico"]], "TIPO":[values["Tipo"]],
                                        "REV":[values["REVISÃO DO SUPORTE"]], "A":[values["A"]], "B":[values["B"]], "C":[values["C"]], "D": [values["D"]], "ELEV":[values["Elevação"]],
                                        "NOTA":[values["NOTAS"]], "QUANT":[1]})
                        mat = mat.append(df, ignore_index=True)                         
    mat.dropna(subset=["TAG"], inplace=True)
    mat.sort_values(by=["TIPO", "TAG"], inplace=True)
    mat.reset_index(inplace=True, drop=True)
    return mat, mat2


def imprimir_lst_sec(template, df, rev, **kwargs):
    """
    Recebe os valores em:
        - template = local do arquivo que será usado como referência;
        - df = dataframe do pandas com a lista de materiais somados;
        - rev = Número da revisão.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """  
    pyxl_wb, pd_wb, title_list, rev_column = list_template(template, 10, rev)
    label = kwargs.get("label")
    eng = kwargs.get("eng")
    for i in range(df.shape[0]):
        if label:
            #Caso tenha um label para ser usado como barra de progresso.
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=f"ETAPA: 2/2\n{round((i+1)*100/df.shape[0], 2)}%")
            label.update()
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            if title == title_list[0]:
                #Atualização caso a planilha seja Relatório Geral.
                max_column = 14
                if pd_sheet[pd_sheet.columns[0]].isin([df["TAG"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TAG"].iloc[i]].index[0]+2
                    new_row = False
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["TAG"].iloc[i]:
                        loc += 1
                    pyxl_sheet.cell(row=loc,column=1).value = df["TAG"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=5).value = df["REV"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=9).value = 0
                    if eng:
                        pyxl_sheet.cell(row=loc,column=12).value = "MANUFACTURE"
                    else:
                        pyxl_sheet.cell(row=loc,column=12).value = "FABRICA"
                    new_row = True
                #Verifica se existe alguma alteração para marcar a revisão.
                new_value = False
                if "SPECIAL" in df["TIPO"].iloc[i]:
                    new_value = False
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=2).value,df["TIPI"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=3).value,df["TIPO"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=6).value,df["A"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=7).value,df["B"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=8).value,df["C"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=9).value,df["D"].iloc[i]):
                    new_value = True
                #Atualização dos campos
                pyxl_sheet.cell(row=loc,column=2).value = df["TIPI"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["TIPO"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["ELEV"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["A"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["B"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = df["C"].iloc[i]
                pyxl_sheet.cell(row=loc,column=9).value = df["D"].iloc[i]
                pyxl_sheet.cell(row=loc,column=14).value = df["NOTA"].iloc[i]
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_e_value = verifica_valor(pyxl_sheet.cell(row=loc,column=5).value,float)
                column_j_value = verifica_valor(pyxl_sheet.cell(row=loc,column=10).value,float)
                if type(column_e_value) != float:
                    column_e_value = 0.0
                if type(column_j_value) != float:
                    column_j_value = 0.0
                pyxl_sheet.cell(row=loc,column=11).value = round(df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=12).value = round(df["QUANT"].iloc[i] - column_j_value,2)
                #Marca revisa caso houver mudanças.
                if eng:
                    revision = "REVIEW"
                else:
                    revision = "REVISA"
                if not new_row:
                    if new_value:
                        pyxl_sheet.cell(row=loc,column=5).value = round(column_e_value + 1,2)
                        pyxl_sheet.cell(row=loc,column=13).value = revision
                    else:
                        pyxl_sheet.cell(row=loc,column=13).value = "-" 
            elif title == title_list[1]:
                #Atualização caso a planilha seja Anexo I Relat Revisões.
                max_column = rev_column+1
                if pd_sheet[pd_sheet.columns[0]].isin([df["TAG"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TAG"].iloc[i]].index[0]+2
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["TAG"].iloc[i]:
                        loc += 1
                    pyxl_sheet.cell(row=loc,column=1).value = df["TAG"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=4).value = df["REV"].iloc[i]
                #Atualização dos campos.                
                pyxl_sheet.cell(row=loc,column=2).value = df["TIPI"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["TIPO"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["A"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["B"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["C"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = df["D"].iloc[i]
                pyxl_sheet.cell(row=loc,column=rev_column+1).value = df["NOTA"].iloc[i]
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_d_value = verifica_valor(pyxl_sheet.cell(row=loc,column=4).value,float)
                column_rev_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column).value,float)
                if type(column_d_value) != float:
                    column_d_value = 0.0
                if type(column_rev_value) != float:
                    column_rev_value = 0.0
                if new_value and not new_row:
                    pyxl_sheet.cell(row=loc,column=4).value = column_d_value+1
                pyxl_sheet.cell(row=loc,column=rev_column).value = round(column_rev_value + df["QUANT"].iloc[i],2)                    
            #Formatação das células.
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
    #Formatação da coluna revisão.            
    pyxl_sheet = pyxl_wb[title_list[1]]
    for i in range(12, pyxl_sheet.max_row):
        if pyxl_sheet.cell(row=i,column=rev_column).value == None:
            pyxl_sheet.cell(row=i,column=rev_column).value = 0
        pyxl_sheet.cell(row=i, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
        pyxl_sheet.cell(row=i, column=rev_column).font = Font(name="Arial", sz=11)
        pyxl_sheet.cell(row=i, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
        
    return pyxl_wb, pd_wb, title_list
