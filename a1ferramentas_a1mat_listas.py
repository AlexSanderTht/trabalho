# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""

from os import listdir, getcwd, remove
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import ExcelFile, DataFrame, np, read_csv
from tkinter import messagebox
from time import strftime
from translate import Translator
from numpy import float64

from a1ferramentas_a1tip import db_mat
from a1ferramentas_a1rev import verifica_valor, verificar_valores

def soma_mat_listas(loc_arq, dict_keys, **kwargs):
    """
    Recebe um diretório contendo arquivos em csv, 
    ao final retorna um DataFrame com os materiais somados.
    loc_arq : str
        U:\Programas\Python
    dict_keys: dict 
        {"OUT":["TAG", "TIPI", "QUANT"], "IN":["A", "B", "C"]}
        "OUT" : list
            Lista de colunas do DataFrame de saída.
        "IN" : list
            Lista de colunas do DataFrame de entrada.
        dict_keys["OUT"][0] : str
            Chave primário para identificação no dataframe.
        dict_keys["OUT"][1] : str
            Chave secundária para identificação no dataframe.
        dict_keys["OUT"][2] : str
            Chave para o somatório no dataframe.
    label : tkinter.Label
    """
    #Verifica se a pasta pode ser lida.
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        return DataFrame({})   
    #Cria um DataFrame vazio.
    mat = DataFrame({x:[np.nan] for x in dict_keys["OUT"]})
    for arq in list_dir:
        #Faz a verificação para arquivos csv.
        if ".csv" in arq:
            file = loc_arq+"/"+arq
            #Caso tenha um label para ser usado como barra de progresso.
            label = kwargs.get("label")
            if label:
                index_arq = list_dir.index(arq)+1
                len_dir = len(list_dir)
                label.place(width=int(350*index_arq/len_dir)+40)
                label.configure(text=str(index_arq)+"/"+str(len_dir))
                label.update()
            #Verifica se o arquivo pode ser lido.
            try:
                arq_rows = read_csv(file, sep=";", encoding="cp860")
            except:
                messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                return DataFrame({})
            #Faz a varredura dos valores que estão no arquivo e adiciona as informações no dataframe.
            for index, values in arq_rows.iterrows():
                #Verifica se a primera tag já existe na lista de materiais.
                if mat[dict_keys["OUT"][0]].isin([values[dict_keys["IN"][0]]]).any():
                    area = mat[mat[dict_keys["OUT"][0]]==values[dict_keys["IN"][0]]]
                    #Verifica se a segunda tag já existe dentro da área.
                    if area[dict_keys["OUT"][1]].isin([values[dict_keys["IN"][1]]]).any():
                        new_row = False
                        pos = area[area[dict_keys["OUT"][1]]==values[dict_keys["IN"][1]]].index[0]
                    else:
                        new_row = True
                else:
                    new_row = True
                #Atualiza a lista de materiais.
                if new_row:
                    df = DataFrame({dict_keys["OUT"][i]:[values[dict_keys["IN"][i]]] for i in range(mat.shape[1])})
                    mat = mat.append(df, ignore_index=True)
                else:
                    mat.at[pos, dict_keys["OUT"][2]] = values[dict_keys["IN"][2]] + mat[dict_keys["OUT"][2]].iloc[pos]
    #Remove os vazios, ordena por TAG1 e TAG2, reinicia o índice.    
    mat.dropna(subset=[dict_keys["OUT"][0], dict_keys["OUT"][1]], inplace=True)
    mat.sort_values(by=[dict_keys["OUT"][0]], inplace=True)
    mat.reset_index(inplace=True, drop=True)
    return mat


def imprimir_mat_listas(template, df, keys, rev, tipo_lista, **kwargs):
    """
    Recebe os valores em:
        - template = local do arquivo que será usado como referência;
        - df = dataframe do pandas com a lista de materiais somados;
        - rev = Número da revisão.
        - keys = lista de strings
            key[0] : Chave primária
            key[1] : Chave secundária
            key[2] : Chave de somatório.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """  
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        #print("Arquivo selecionado deve ser do tipo .xlsx")
        return None, None, None
    
    #Deleta as linhas vazias que estão no template.
    title_list = pyxl_wb.sheetnames
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title, skiprows=10)
        if pyxl_sheet.max_row > pd_sheet.shape[0]+11:
            if rev == 0:
                pyxl_sheet.delete_rows(12, pyxl_sheet.max_row)
            else:
                pyxl_sheet.delete_rows(pd_sheet.shape[0]+12, pyxl_sheet.max_row)
        #Atualiza o campo total já solicitado pegando o valor de total necessário no projeto.
        if "Relatório" in title:
            total_column = 0
            peso_column = False
            for j in range(1, pyxl_sheet.max_column+1):
                if "TOTAL NECESSÁRIO" in pyxl_sheet.cell(row=11, column=j).value:
                    total_column = j
                elif "PESO TOTAL" in pyxl_sheet.cell(row=11, column=j).value:
                    peso_column = True
            for i in range(12, pyxl_sheet.max_row+1):
                #Verifica se a tag está no dataframe.
                if df[keys[0]].isin([pyxl_sheet.cell(row=i, column=1).value]).any():
                    old_value = verifica_valor(pyxl_sheet.cell(row=i, column=total_column).value,float)
                    if type(old_value) != float:
                        old_value = 0
                    pyxl_sheet.cell(row=j, column=total_column-1).value = old_value
                    pyxl_sheet.cell(row=j, column=total_column+1).value = -1*old_value
                    pyxl_sheet.cell(row=j, column=total_column).value = 0
                    if peso_column:
                        pyxl_sheet.cell(row=j, column=total_column+4).value = 0
        elif "Anexo I" in title:
            #Encontra a coluna onde os novos valores serão inseridos na planilha Anexo I Relat Revisões.
            rev_column=0
            for j in range(1, pyxl_sheet.max_column+1):
                if "REV" in pyxl_sheet.cell(row=11, column=j).value:
                    rev_column = j+1
            #Cria uma nova coluna caso o arquivo não seja revisão 0.            
            if rev > 0:
                #Salva como backup para que o arquivo possar ser lido pelo pandas
                pyxl_sheet.insert_cols(rev_column, 1)
                bk_template = template.replace('.xlsx', '_bk.xlsx')
                pyxl_wb.save(bk_template)
                bk_pd_wb = ExcelFile(bk_template)
                remove(bk_template)
            else:
                rev_column-=1
            for j in range(12, pyxl_sheet.max_row+1):
                #Verifica se a tag está no dataframe.
                if df[keys[0]].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
                    pyxl_sheet.cell(row=j, column=rev_column).value = -1*pyxl_sheet.cell(row=j, column=rev_column-1).value
                else:
                    pyxl_sheet.cell(row=j, column=rev_column).value = "-"
            #Formatação do cabeçalho.
            pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
            pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
            pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
            pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
            pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=10, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=9, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin")) 
        elif "Anexo II" in title:
            qtd_column = 0
            for j in range(1, pyxl_sheet.max_column+1):
                if "QTDE" in pyxl_sheet.cell(row=11, column=j).value:
                    qtd_column = j
            if qtd_column:
                for i in range(12, pyxl_sheet.max_row+1):
                    if df[keys[0]].isin([pyxl_sheet.cell(row=i, column=1).value]).any():
                        area = df[df[keys[0]]==pyxl_sheet.cell(row=i, column=1).value]
                        if area[keys[1]].isin([pyxl_sheet.cell(row=i, column=2).value]).any():
                            pyxl_sheet.cell(row=i, column=qtd_column).value = 0
                            pyxl_sheet.cell(row=i, column=qtd_column+1).value = 0
    #translator = Translator(to_lang="en", from_lang="pt")
    label = kwargs.get("label")
    for i in range(df.shape[0]):
        if label:
            #Caso tenha um label para ser usado como barra de progresso.
            label.place(width=int(350*i/df.shape[0])+40)
            label.configure(text=str(i)+"/"+str(df.shape[0]))
            label.update()
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title, skiprows=10)
            columns = list(pd_sheet.columns)
            columns = [(columns.index(x)+1,x) for x in columns]
            #Encontra a linha que deve ser atualizada.
            if pd_sheet[pd_sheet.columns[0]].isin([df[keys[0]].iloc[i]]).any():
                #Caso a tag já exista na lista.
                area = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df[keys[0]].iloc[i]]#Coluna 0 é onde a tag fica no documento
                if area[area.columns[1]].isin([df[keys[1]].iloc[i]]).any():
                    #Verifica se o código está dentro da tag e encontra a linha onde ele está no documento.
                    loc = area[pd_sheet[area.columns[1]]==df[keys[1]].iloc[i]].index[0]+12
                else:
                    #Caso o código não esteja dentro da tag ele é adcionado ao final.
                    loc = area.index[-1]+13
                    pyxl_sheet.insert_rows(loc)
            else:
                loc = pyxl_sheet.max_row
                if pyxl_sheet.cell(row=loc,column=1).value != df[keys[0]].iloc[i]:
                    loc += 1
            #Atualiza as informações que não são de soma.
            for index, col in columns:
                if col in df.columns and col != keys[2]:
                    pyxl_sheet.cell(row=loc, column=index).value = df[col].iloc[i]
            if title == "Relatório Geral":
                pyxl_sheet.cell(row=loc,column=total_column).value = pyxl_sheet.cell(row=loc,column=total_column).value + df[keys[2]].iloc[i]
                if peso_column:
                    pyxl_sheet.cell(row=loc,column=total_column+4).value = pyxl_sheet.cell(row=loc,column=total_column+4).value + df[keys[2]].iloc[i]*pyxl_sheet.cell(row=loc,column=total_column+3).value
                if tipo_lista == "mat_sec":
                    status_column = pyxl_sheet.cell(row=loc,column=total_column+1).value
                    if status_column == 0.0:
                        pyxl_sheet.cell(row=loc,column=total_column+2).value = "-"
                    elif status_column > 0.0:
                        pyxl_sheet.cell(row=loc,column=total_column+2).value = "COMPRA"
                    elif status_column < 0.0:
                        pyxl_sheet.cell(row=loc,column=total_column+2).value = "SOBRA"
                elif tipo_lista == "lst_sec":
                #Atualização caso a planilha seja Relatório Geral. 
            elif title == "Anexo I Relat Revisões":
                #Atualização caso a planilha seja Anexo I Relat Revisões.
            elif title == "Anexo II Relat Total Suporte":
                
            
            pyxl_sheet.print_area = f"A1:{gcl(pyxl_sheet.max_column)}{pyxl_sheet.max_row}"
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

def soma_mat_sec(loc_arq, **kwargs):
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
            if ".xsr" in file:
                print(file)
                #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    #print("Não foi possível ler o arquivo!")
                    return DataFrame({})
                rows = [[y for y in x.split(" ") if y != ""] for x in arq_rows]
                rows = [x for x in rows if "-" in x[0]]
                for values in rows:
                    if len(values) >= 3:
                        key = db_mat(values[1])
                        print(values)
                        if key:
                            #Caso o CODA1 esteja no banco de dados.
                            if not mat["TAG"].isin([values[0]]).any():
                                #TAG nova.
                                df = DataFrame({"CODA1":[values[1]], "QUANT":[float(values[-1])], "TAG":[values[0]], "UNID":[key[4]], "DESC":[key[2]], 
                                                "DIM":[key[6]], "FAM":[key[16]], "PESO":[key[7]]})
                                mat = mat.append(df, ignore_index=True)
                            else:
                                area = mat[mat["TAG"]==values[0]]
                                if not area["CODA1"].isin([values[1]]).any():
                                    #CODA1 novo.
                                    df = DataFrame({"CODA1":[values[1]], "QUANT":[float(values[-1])], "TAG":[values[0]], "UNID":[key[4]], "DESC":[key[2]], 
                                                "DIM":[key[6]], "FAM":[key[16]], "PESO":[key[7]]})
                                    mat = mat.append(df, ignore_index=True)
                                else:
                                    pos = area[area["CODA1"]==values[1]].index[0]
                                    mat.at[pos, "QUANT"] = float(values[-1]) + mat["QUANT"].iloc[pos]
                                  
    mat.dropna(subset=["TAG", "CODA1"], inplace=True)
    mat.sort_values(by=["CODA1"], inplace=True)
    mat.reset_index(inplace=True)
    return mat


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
        #Verifica se a tag está no dataframe.
        if df["TAG"].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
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
        for j in range(12, pyxl_sheet.max_row+1):
            #Verifica se a tag está no dataframe.
            if df["TAG"].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
                pyxl_sheet.cell(row=j, column=rev_column).value = -1*pyxl_sheet.cell(row=j, column=rev_column-1).value
            else:
                pyxl_sheet.cell(row=j, column=rev_column).value = 0
            pyxl_sheet.cell(row=j, column=rev_column+2).value = 0
    else:
        rev_column-=1
        for j in range(12, pyxl_sheet.max_row+1):
            pyxl_sheet.cell(row=j, column=rev_column).value = 0
            pyxl_sheet.cell(row=j, column=rev_column+2).value = 0
    
    pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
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
    #
    translator = Translator(to_lang="en", from_lang="pt")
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
                max_column = 11
                if pd_sheet[pd_sheet.columns[0]].isin([df["CODA1"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["CODA1"].iloc[i]].index[0]+2
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["CODA1"].iloc[i]:
                        loc += 1
                    trans_str = kwargs.get("trans_str")
                    if trans_str:
                        try:
                            pyxl_sheet.cell(row=loc,column=2).value = translator.translate(df["DESC"].iloc[i])
                            pyxl_sheet.cell(row=loc,column=5).value = translator.translate(df["FAM"].iloc[i])
                        except:
                            pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                            pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                    else:
                        pyxl_sheet.cell(row=loc,column=2).value = df["DESC"].iloc[i]
                        pyxl_sheet.cell(row=loc,column=5).value = df["FAM"].iloc[i]
                    
                    pyxl_sheet.cell(row=loc,column=1).value = df["CODA1"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=3).value = df["UNID"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=4).value = df["DIM"].iloc[i]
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


def soma_lst_sec(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    mat = DataFrame({"TAG":[np.nan], "STS":[np.nan], "TIPI":[np.nan], "TIPO":[np.nan], "REV":[np.nan], "A":[np.nan], "B":[np.nan], "C":[np.nan],
                     "ELEV":[np.nan], "NOTA":[np.nan], "QUANT":[np.nan]})
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        #print("Falha em carregar a pasta!")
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
            if "." not in file:
                try:
                    arq_rows = open(file).readlines()
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    #print("Não foi possível ler o arquivo!")
                    return DataFrame({})
                
                if "LISTA-SECUNDÁRIOS" in file and "ESPECIAIS" not in file:
                        #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                    rows = [[y for y in x.split(";") if y != ""] for x in arq_rows]
                    rows = [x for x in rows if "-" in x[1]]
                    for values in rows:
                        if values[11] == " ":
                            values[11] = "-"
                        if not mat["TAG"].isin([values[1]]).any():
                            #TAG nova.
                            df = DataFrame({"TAG":[values[1]], "STS":[values[2]], "TIPI":[values[3]], "TIPO":[values[4]], "REV":[values[5]], "A":[values[6]], 
                                            "B":[values[7]], "C":[values[8]], "ELEV":[values[10]], "NOTA":[values[11]], "QUANT":[1]})
                            mat = mat.append(df, ignore_index=True)
                        else:
                            pos = mat[mat["TAG"]==values[1]].index[0]
                            mat.at[pos, "QUANT"] = 1 + mat["QUANT"].iloc[pos]
                
                elif "LISTA-SECUNDÁRIOS_ESPECIAIS" in file:
                    rows = [[y for y in x.split(";") if y != ""] for x in arq_rows]
                    rows = [x for x in rows if "-" in x[0]]
                    for values in rows:
                        values[0] = values[0].replace("/", "")
                        #values[3] = values[3].replace(r"\n", "")
                        if not mat["TAG"].isin([values[1]]).any():
                            #TAG nova.
                            df = DataFrame({"TAG":[values[0]], "STS":[values[2]], "TIPI":[values[3]], "TIPO":[values[1]], "REV":[0], "A":["-"], 
                                            "B":["-"], "C":["-"], "ELEV":["VER DESENHO"], "NOTA":["-"], "QUANT":[1]})
                            mat = mat.append(df, ignore_index=True)
                        else:
                            pos = mat[mat["TAG"]==values[0]].index[0]
                            mat.at[pos, "QUANT"] = 1 + mat["QUANT"].iloc[pos]
                                  
    mat.dropna(subset=["TAG"], inplace=True)
    mat.sort_values(by=["TIPO"], inplace=True)
    mat.reset_index(inplace=True)
    return mat


def imprimir_lst_sec(template, df, rev):
    """
    Recebe os valores em:
        - template = local do arquivo que será usado como referência;
        - df = dataframe do padas com a lista de materiais somados;
        - rev = Número da revisão.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """  
    if template == "":
        template = f"{getcwd()}/FTB-071-TUB-A1E-LI-0010.xlsx"
    try:
        pyxl_wb = load_workbook(template)
        pd_wb = ExcelFile(template)
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        #print("Arquivo selecionado deve ser do tipo .xlsx")
        return None, None, None
    
    #Deleta as linhas vazias que estão no template.
    title_list = ("Relatório Geral", "Anexo I Relat Revisões")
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
        if df["TAG"].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
            old_value = verifica_valor(pyxl_sheet.cell(row=j, column=10).value,float)
            if old_value == None:
                old_value = 0
            pyxl_sheet.cell(row=j, column=9).value = old_value
            pyxl_sheet.cell(row=j, column=11).value = -1*old_value
            pyxl_sheet.cell(row=j, column=10).value = 0
    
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
        for j in range(12, pyxl_sheet.max_row+1):
            #Verifica se a tag está no dataframe.
            if df["TAG"].isin([pyxl_sheet.cell(row=j, column=1).value]).any():
                pyxl_sheet.cell(row=j, column=rev_column).value = -1*pyxl_sheet.cell(row=j, column=rev_column-1).value
            else:
                pyxl_sheet.cell(row=j, column=rev_column).value = "-"
    else:
        rev_column-=1
        for j in range(12, pyxl_sheet.max_row+1):
            pyxl_sheet.cell(row=j, column=rev_column).value = 0
    
    pyxl_sheet.column_dimensions[gcl(rev_column)].width = 13
    pyxl_sheet.cell(row=11, column=rev_column).value = f"REV. {rev} {strftime('%d/%m/%y')}"
    pyxl_sheet.cell(row=11, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=True)
    pyxl_sheet.cell(row=11, column=rev_column).font = Font(name="Arial", sz=11, bold=True)
    pyxl_sheet.cell(row=11, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
    pyxl_sheet.cell(row=10, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
    pyxl_sheet.cell(row=9, column=rev_column).border = Border(top=Side(style="thin"), bottom=Side(style="thin"))
    
    for i in range(df.shape[0]):
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title)
            if title == "Relatório Geral":
                #Atualização caso a planilha seja Relatório Geral.
                max_column = 13
                if pd_sheet[pd_sheet.columns[0]].isin([df["TAG"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TAG"].iloc[i]].index[0]+2
                    new_row = False
                else:
                    #Caso o código não exista na lista.
                    """
                    if df["TIPO"].iloc[i] == "ESPECIAL":
                        #Verifica se o suporte é especial.
                        loc = pyxl_sheet.max_row
                    else:
                        malha = pd_sheet[pd_sheet[pd_sheet.columns[1]] != "ESPECIAL"].index[-1]
                    """
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["TAG"].iloc[i]:
                        loc += 1
                    
                    if df["TIPO"].iloc[i] == "ESPECIAL":
                        pyxl_sheet.cell(row=loc,column=5).value = "-"
                    else:
                        pyxl_sheet.cell(row=loc,column=5).value = df["REV"].iloc[i]
                    
                    pyxl_sheet.cell(row=loc,column=1).value = df["TAG"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=9).value = 0
                    pyxl_sheet.cell(row=loc,column=12).value = "FABRICA"
                    new_row = True
                
                new_value = False
                if df["TIPO"].iloc[i] == "ESPECIAL":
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
                
                pyxl_sheet.cell(row=loc,column=2).value = df["TIPI"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["TIPO"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["ELEV"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["A"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["B"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = df["C"].iloc[i]
                pyxl_sheet.cell(row=loc,column=13).value = df["NOTA"].iloc[i]
                
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_e_value = verifica_valor(pyxl_sheet.cell(row=loc,column=5).value,float)
                column_j_value = verifica_valor(pyxl_sheet.cell(row=loc,column=10).value,float)
                column_k_value = verifica_valor(pyxl_sheet.cell(row=loc,column=11).value,float)
                if column_e_value == None:
                    column_e_value = 0
                if column_j_value == None:
                    column_j_value = 0
                if column_k_value == None:
                    column_k_value = 0
                pyxl_sheet.cell(row=loc,column=10).value = round(column_j_value + df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=11).value = round(column_k_value + df["QUANT"].iloc[i],2)
                
                if not new_row:
                    if new_value:
                        pyxl_sheet.cell(row=loc,column=5).value = round(column_e_value + 1,2)
                        pyxl_sheet.cell(row=loc,column=12).value = "REVISA"
                    else:
                        pyxl_sheet.cell(row=loc,column=12).value = "-"
            
            elif title == "Anexo I Relat Revisões":
                #Atualização caso a planilha seja Anexo I Relat Revisões.
                max_column = rev_column+1
                if pd_sheet[pd_sheet.columns[0]].isin([df["TAG"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    loc = pd_sheet[pd_sheet[pd_sheet.columns[0]]==df["TAG"].iloc[i]].index[0]+2
                    new_row = False
                else:
                    #Caso o código não exista na lista.
                    loc = pyxl_sheet.max_row
                    if pyxl_sheet.cell(row=loc,column=1).value != df["TAG"].iloc[i]:
                        loc += 1
                    if rev > 0:
                        pyxl_sheet.cell(row=loc,column=rev_column-1).value = 0
                    pyxl_sheet.cell(row=loc,column=1).value = df["TAG"].iloc[i]
                    pyxl_sheet.cell(row=loc,column=4).value = 0
                    new_row = True
                
                new_value = False
                if df["TIPO"].iloc[i] == "ESPECIAL":
                    new_value = False
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=2).value,df["TIPI"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=3).value,df["TIPO"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=5).value,df["A"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=6).value,df["B"].iloc[i]):
                    new_value = True
                elif verificar_valores(pyxl_sheet.cell(row=loc,column=7).value,df["C"].iloc[i]):
                    new_value = True
                
                pyxl_sheet.cell(row=loc,column=2).value = df["TIPI"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["TIPO"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["A"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["B"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["C"].iloc[i]
                pyxl_sheet.cell(row=loc,column=rev_column+1).value = df["NOTA"].iloc[i]
                
                #Quantidade da revisão anterior será utilizada para calcular o valor atual.
                column_d_value = verifica_valor(pyxl_sheet.cell(row=loc,column=4).value,float)
                column_rev_value = verifica_valor(pyxl_sheet.cell(row=loc,column=rev_column).value,float)
                if column_d_value == None:
                    column_d_value = 0
                if column_rev_value == None:
                    column_rev_value = 0
                
                if new_value and not new_row:
                    pyxl_sheet.cell(row=loc,column=4).value = column_d_value+1
                
                pyxl_sheet.cell(row=loc,column=rev_column).value = round(column_rev_value + df["QUANT"].iloc[i],2)                    
            
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                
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
