# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from os import remove
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font
from openpyxl.utils import get_column_letter as gcl
from pandas import DataFrame, isnull, ExcelFile
from numpy import nan
from time import strftime
from tkinter import messagebox
from pyodbc import connect
from tempfile import NamedTemporaryFile

from a1ferramentas_a1rev import format_dim, reformat_dim, verifica_valor, create_path, zip_path, revisar_excel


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


def new_revision(template, rev, tipo_lista):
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


def input_mat_sec(file, df=DataFrame({}), eng=False):
    try:
        arq_rows = open(file).readlines()
        rows = [[y for y in x.split(";") if y != "\n"] for x in arq_rows]
        arq_rows = DataFrame(rows)
    except:
        raise Exception(f"Arquivo {file} não pode ser lido!")
    #Coleta dos dados
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    if not df.empty:
        if list(df.columns) != ['TAG', 'CODA1', 'QUANT', 'UNID', 'DESC', 'DIM', 'FAM', 'PESO']:
            raise Exception("Cabeçalho errado, o esperado seria ['TAG', 'CODA1', 'QUANT', 'UNID', 'DESC', 'DIM', 'FAM', 'PESO']")
    else:
        df = DataFrame({"TAG":[nan], "CODA1":[nan], "QUANT":[nan], "UNID":[nan], "DESC":[nan], "DIM":[nan], "FAM":[nan], "PESO":[nan]})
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
                raise Exception(f"Código {values} não está cadastrado no banco!")
            else:
                #Adiciona os ids enquanto o indice i for menor que o tamanho da lista.
                id_list = [(key[0], float(values[2]))]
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
            #Descritivos em inglês.
            cursor.execute("""select material_unit, tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family, material_weight 
            from tb_material inner join tb_material_eng on tb_material.material_id = tb_material_eng.tb_material_eng_tb_material_fk
            where material_code=?""", values[1])
            key1 = cursor.fetchone()
            #Descritivos em português.
            cursor.execute("""select material_unit, material_long_desc, material_dimension, family_name, material_weight 
            from tb_material inner join tb_family on tb_material.family_id = tb_family.family_id
            where material_code=?""", values[1])
            key2 = cursor.fetchone()
            if key1 and eng:
                #Lista em inglês e tem o descritivo.
                key = key1
            elif key2:
                #Caso não tenha descritivo em inglês ou a opção em inglês não foi marcada.
                key = key2
            else:
                key = key1
            #Caso o CODA1 esteja no banco de dados.
            new_row = True
            if df["TAG"].isin([values[0]]).any():
                area = df[df["TAG"]==values[0]]
                if area["CODA1"].isin([values[1]]).any():
                    new_row = False
                    pos = area[area["CODA1"]==values[1]].index[0]
            if new_row:
                mat = DataFrame({"TAG":[values[0]], "CODA1":[values[1]], "QUANT":[float(values[2])], "UNID":[key[0]], "DESC":[key[1]],
                                "DIM":[key[2]], "FAM":[key[3]], "PESO":[key[4]]})
                df = df.append(mat, ignore_index=True)
            else:
                df.at[pos, "QUANT"] = float(values[2]) + df["QUANT"].iloc[pos]
    con.close()
    df.dropna(subset=["TAG", "CODA1"], inplace=True)
    df.sort_values(by=["CODA1"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df


def output_mat_sec_sheet0(df, pyxl_sheet, pd_sheet, eng=False):
    max_column = 11
    if eng:
        status = ["-", "PURCHASE", "REMAINING/LEFTOVERS"]
    else:
        status = ["-", "COMPRA", "SOBRA"]
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row + 1
        if pd_sheet[0].isin([row["CODA1"]]).any():
            #Caso o código já exista na lista.
            ind = pd_sheet[pd_sheet[0]==row["CODA1"]].index[0]
            max_value = max(pd_sheet[5].iloc[ind], pd_sheet[6].iloc[ind])
        else:
            max_value = 0
        #Atualização dos campos.
        df_value = round(row["QUANT"] - max_value,2)
        pyxl_sheet.cell(row=loc,column=1).value = row["CODA1"]
        pyxl_sheet.cell(row=loc,column=2).value = row["DESC"]
        pyxl_sheet.cell(row=loc,column=3).value = row["UNID"]
        pyxl_sheet.cell(row=loc,column=4).value = row["DIM"]
        pyxl_sheet.cell(row=loc,column=5).value = row["FAM"]
        pyxl_sheet.cell(row=loc,column=6).value = max_value
        pyxl_sheet.cell(row=loc,column=7).value = round(row["QUANT"],2)
        pyxl_sheet.cell(row=loc,column=8).value = df_value
        if df_value == 0.0:
            pyxl_sheet.cell(row=loc,column=9).value = status[0]
        elif df_value > 0.0:
            pyxl_sheet.cell(row=loc,column=9).value = status[1]
        else:
            pyxl_sheet.cell(row=loc,column=9).value = status[2]
        pyxl_sheet.cell(row=loc,column=10).value = round(row["PESO"],2)
        pyxl_sheet.cell(row=loc,column=11).value = round(row["QUANT"]*row["PESO"],2)
        #Formatação
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1,max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==2:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"


def output_mat_sec_sheet1(df, pyxl_sheet, pd_sheet, rev_column):
    max_column = rev_column+2
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row + 1
        qtd_rev = 0
        #Encontra o índice caso existir e faz o balanço da quantidade anterior.
        if pd_sheet[0].isin([row["CODA1"]]).any():
            ind = pd_sheet[pd_sheet[0]==row["CODA1"]].index[0]
        else:
            ind = None
        #Atualização dos campos.
        pyxl_sheet.cell(row=loc,column=1).value = row["CODA1"]
        pyxl_sheet.cell(row=loc,column=2).value = row["DESC"]
        pyxl_sheet.cell(row=loc,column=3).value = row["UNID"]
        pyxl_sheet.cell(row=loc,column=4).value = row["DIM"]
        pyxl_sheet.cell(row=loc,column=5).value = row["FAM"]
        #Balanço
        for j in range(6, rev_column):
            qtd = 0
            if ind != None:                            
                if not isnull(pd_sheet[j-1].iloc[ind]):
                    qtd = pd_sheet[j-1].iloc[ind]
            qtd_rev += qtd
            pyxl_sheet.cell(row=loc,column=j).value = qtd
        pyxl_sheet.cell(row=loc,column=rev_column).value = round(row["QUANT"] - qtd_rev, 2)
        pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(row["PESO"],2)
        pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(row["QUANT"]*row["PESO"], 2)
        #Formatação das células.        
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1,max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==2:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"


def output_mat_sec_sheet2(df, pyxl_sheet, pd_sheet):
    df.sort_values(by=["TAG"], inplace=True)
    max_column = 10
    for index, row in df.iterrows():
        #Atualização caso a planilha seja Anexo II.
        loc = pyxl_sheet.max_row+1
        pyxl_sheet.cell(row=loc,column=1).value = row["TAG"]
        pyxl_sheet.cell(row=loc,column=2).value = row["CODA1"]
        pyxl_sheet.cell(row=loc,column=3).value = "-"
        pyxl_sheet.cell(row=loc,column=4).value = "-"
        pyxl_sheet.cell(row=loc,column=5).value = row["DESC"]
        pyxl_sheet.cell(row=loc,column=6).value = row["UNID"]
        pyxl_sheet.cell(row=loc,column=7).value = row["DIM"]
        pyxl_sheet.cell(row=loc,column=8).value = round(row["QUANT"],2)
        pyxl_sheet.cell(row=loc,column=9).value = round(row["QUANT"]*row["PESO"],2)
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


def mat_sec(list_dir, template, rev, eng=False):
    tmp = create_path()
    df = DataFrame({})
    for file in list_dir:
        df = input_mat_sec(file, df=df, eng=eng)
    pyxl_wb, pd_wb, title_list, rev_column = new_revision(template, rev, 'mat_sec')
    for title in title_list:
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title, skiprows=11, header=None)
        if pd_sheet.empty:
            pd_sheet = DataFrame(columns=[x for x in range(37)])
        if title == title_list[0]:
            output_mat_sec_sheet0(df, pyxl_sheet, pd_sheet, eng=eng)
        elif title == title_list[1]:
            output_mat_sec_sheet1(df, pyxl_sheet, pd_sheet, rev_column)
        elif title == title_list[2]:
            output_mat_sec_sheet2(df, pyxl_sheet, pd_sheet)
        else:
            pass
    dict_keys = {0:[1,1], 1:[1,1], 2:[1,2]}
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, 'A', 'B', rev, eng=eng, dict_keys=dict_keys, linha_inicial=12,
                            title_list=title_list, tipo_lista='mat_sec')
    new_template = tmp + '\\' + template.split('\\')[-1]
    pyxl_wb.save(new_template)
    zip_path(tmp)


def input_lst_pri_linhas(file):
    try:
        arq_rows = open(file).readlines()
        rows = [[y.replace(" ", "") for y in x.split(";")[:10] if y != "\n"] for x in arq_rows if x != arq_rows[0]]
        df2 = DataFrame(rows[:], columns=["NAME","ID","DESC","","-","TIPO","DIM","L","H","DESP"])
    except:
        raise Exception(f"Arquivo {file} não pode ser lido!")
    #Coleta dos dados
    df2["CODE"] = [f"{row['NAME']}-{row['TIPO']}-{row['DIM']}-{row['H']}-{row['L']}-{row['DESP']}"for index, row in df2.iterrows()]
    df2.dropna(subset=["NAME", "TIPO"], inplace=True)
    df2.sort_values(by=["TIPO"], inplace=True)
    df2.reset_index(inplace=True, drop=True)
    return df2


def input_lst_prim(file, eng=False):
    try:
        arq_rows = open(file).readlines()
        rows = [[y.replace(" ", "") for y in x.split(";") if y != "\n"] for x in arq_rows if x != arq_rows[0]]
        header = [y.replace(" ", "") for y in arq_rows[0].split(";") if y != "\n"]
        arq_rows = DataFrame(rows[:], columns=header)
    except:
        raise Exception(f"Arquivo {file} não pode ser lido!")
    #Coleta dos dados
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    df = DataFrame({"CODE":[nan], "TIPO":[nan], "SFRP":[nan], "L":[nan], "H":[nan], "DESP":[nan], "DESC":[nan], "UNID":[nan],
                     "DIM":[nan], "FAM":[nan], "QUANT":[nan], "PESOU":[nan], "PESOT":[nan]})
    new_code = ['tb_psup_code;tb_psup_pt_desc;tb_psup_eng_desc;tb_psup_h;tb_psup_l;tb_psup_weight;tb_psup_dimension\n']
    for index, values in arq_rows.iterrows():
        #Verifica se tem a descrição em inglês e se ela foi habilitada.
        values["QTD"] = verifica_valor(values["QTD"], float)
        values["PesoTotal(kg)"] = verifica_valor(values["PesoTotal(kg)"], float)
        values["H(mm)"] = str(int(values["H(mm)"]))
        values["L(mm)"] = str(int(round(float(values["L(mm)"]),0)))
        values["CODE"] = values["Tipo"]+"-"+values["Diam."]+"-"+values["H(mm)"]+"-"+values["L(mm)"]
        cursor.execute("""select tb_psup_eng_desc, tb_psup_pt_desc, tb_psup_weight from tb_primary_suports where tb_psup_code=?""", values["CODE"])
        key = cursor.fetchone()
        if not key:
            #Código não cadastrado deve ser incluido no log.
            
            new_code.append(f'{values["CODE"]};-;-;{values["H(mm)"]};{values["L(mm)"]};-;{values["Diam."]}\n')
        else:
            values["Diam."] = reformat_dim(values["Diam."])
            values["CODE"] += "-"+values["SpecFRP"]+"-"+values["DESP3"]
            description, weight = key[0], verifica_valor(key[2], float)
            if key[0] and eng:
                #Lista em inglês e tem o descritivo.
                description = key[0]
            elif key[1]:
                #Caso não tenha descritivo em inglês ou a opção em inglês não foi marcada.
                description = key[1]
            mat = DataFrame({"CODE":[values["CODE"]], "TIPO":[values["Tipo"]], "SFRP":[values["SpecFRP"]], "L":[values["L(mm)"]],
                            "H":[values["H(mm)"]], "DESP":[values["DESP3"]], "DESC":[description], "UNID":["PÇ"], "DIM":[values["Diam."]], 
                            "FAM":["SUPORTE"], "QUANT":[values["QTD"]], "PESOU":[weight], "PESOT":[values["QTD"]*weight]})
            df = df.append(mat, ignore_index=True)
    con.close()
    df.dropna(subset=["CODE"], inplace=True)
    df.sort_values(by=["CODE"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df


def output_lst_pri_sheet0(df, pyxl_sheet, pd_sheet, eng=False):
    max_column = 15
    df3 = DataFrame({"CODE":[nan], "DESC":[nan], "UNID":[nan], "TAM":[nan], "QNT":[nan], "SUP":[nan], "L":[nan], "H":[nan]})
    if eng:
            desc = ["PURCHASE", "REMAINING/LEFTOVERS"]
    else:
        desc = ["COMPRA", "SOBRA"]
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    for index, row in df.iterrows():
        loc = pyxl_sheet.max_row+1
        if pd_sheet[36].isin([row["CODE"]]).any():
            #Caso o código já exista na lista.
            ind = pd_sheet[pd_sheet[36]==row["CODE"]].index[0]
            max_value = max(pd_sheet[10].iloc[ind], pd_sheet[9].iloc[ind])
        else:
            max_value = 0
        #Adiciona a linha nova.
        pyxl_sheet.cell(row=loc,column=1).value = row["TIPO"]
        pyxl_sheet.cell(row=loc,column=2).value = row["SFRP"]
        pyxl_sheet.cell(row=loc,column=3).value = row["L"]
        pyxl_sheet.cell(row=loc,column=4).value = row["H"]
        pyxl_sheet.cell(row=loc,column=5).value = row["DESP"]
        pyxl_sheet.cell(row=loc,column=6).value = row["DESC"]
        pyxl_sheet.cell(row=loc,column=7).value = row["UNID"]
        pyxl_sheet.cell(row=loc,column=8).value = row['DIM']
        pyxl_sheet.cell(row=loc,column=9).value = row["FAM"]
        #Faz o balanço das revisões.
        df_value = round(row["QUANT"] - max_value, 2)
        pyxl_sheet.cell(row=loc,column=10).value = round(max_value,2)
        pyxl_sheet.cell(row=loc,column=11).value = round(row["QUANT"],2)
        pyxl_sheet.cell(row=loc,column=12).value = df_value
        if df_value == 0.0:
            pyxl_sheet.cell(row=loc,column=13).value = "-"
        elif df_value > 0.0:
            pyxl_sheet.cell(row=loc,column=13).value = desc[0]
        else:
            pyxl_sheet.cell(row=loc,column=13).value = desc[1]
        pyxl_sheet.cell(row=loc,column=14).value = round(row["PESOU"],2)
        pyxl_sheet.cell(row=loc,column=15).value = round(row["PESOT"],2)
        pyxl_sheet.cell(row=loc,column=37).value = row["CODE"]
        #Faz os DCs no relatório geral.
        cursor.execute(f"""
        select tb_supdc_supplied, tb_supdc_code, tb_rel_psup_supdc_size, tb_rel_psup_supdc_quantity, tb_supdc_pt_desc, tb_supdc_eng_desc 
        from tb_primary_suports inner join (tb_rel_primary_suports_dc inner join tb_suports_dc 
        on tb_rel_primary_suports_dc.tb_rel_psup_supdc_supdc_fk = tb_suports_dc.tb_supdc_pk) 
        on tb_primary_suports.tb_psup_pk = tb_rel_primary_suports_dc.tb_rel_psup_supdc_psup_fk
        where tb_primary_suports.tb_psup_code like '{row['TIPO']}-{format_dim(row['DIM'])}%'""")
        key = cursor.fetchall()
        j=16
        for values in key:
            if values[0] == "In Pieces" and j < 25:
                j = 25
            pyxl_sheet.cell(row=loc,column=j).value = values[1]
            pyxl_sheet.cell(row=loc,column=j+1).value = values[2]
            pyxl_sheet.cell(row=loc,column=j+2).value = values[3]
            j+=3
            #Contabiliza os DCs.
            dc_code = values[1]+"-"+row["H"]+"-"+row["L"]+'-'+str(values[2])
            qnt = values[3]*row["QUANT"]
            if values[5] and eng:
                #Lista em inglês e tem o descritivo.
                desc = values[5]
            elif values[4]:
                #Caso não tenha descritivo em inglês ou a opção em inglês não foi marcada.
                desc = values[4]
            else:
                desc = values[5]
            if df3["CODE"].isin([dc_code]).any():
                pos = df3[df3["CODE"]==dc_code].index[0]
                df3.at[pos, "QNT"] = df3["QNT"].iloc[pos] + qnt
            else:
                df3 = DataFrame({"CODE":[dc_code], "DESC":[desc], "UNID":["UN."], "TAM":[values[2]], "QNT":[qnt],
                                 "SUP":[values[0]], "L":[row["L"]], "H":[row["H"]]})
                df3 = df3.append(df3, ignore_index=True)
        #Formatação.
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1, max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==6:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
    con.close()
    df3.dropna(subset=["CODE"], inplace=True)
    df3.sort_values(by=["SUP", "CODE"], inplace=True)
    df3.reset_index(inplace=True, drop=True)
    return df3


def output_lst_pri_sheet1(df, pyxl_sheet, pd_sheet, rev_column):
    max_column = rev_column+2
    for index, row in df.iterrows():
        qtd_rev = 0
        loc = pyxl_sheet.max_row+1
        #Caso o código já exista na lista.
        if pd_sheet[29].isin([row["CODE"]]).any():
            ind = pd_sheet[pd_sheet[29]==row["CODE"]].index[0]
        else:
            ind = None
        #Atualização dos campos.
        pyxl_sheet.cell(row=loc,column=1).value = row["TIPO"]
        pyxl_sheet.cell(row=loc,column=2).value = row["SFRP"]
        pyxl_sheet.cell(row=loc,column=3).value = row["L"]
        pyxl_sheet.cell(row=loc,column=4).value = row["H"]
        pyxl_sheet.cell(row=loc,column=5).value = row["DESP"]
        pyxl_sheet.cell(row=loc,column=6).value = row["DESC"]
        pyxl_sheet.cell(row=loc,column=7).value = row["UNID"]
        pyxl_sheet.cell(row=loc,column=8).value = row['DIM']
        pyxl_sheet.cell(row=loc,column=9).value = row["FAM"]
        #Faz o balanço.
        for j in range(10, rev_column):
            qtd = 0
            if ind != None:
               if not isnull(pd_sheet[j-1].iloc[ind]):
                    qtd = pd_sheet[j-1].iloc[ind]
            qtd_rev += qtd
            pyxl_sheet.cell(row=loc,column=j).value = qtd
        pyxl_sheet.cell(row=loc,column=rev_column).value = round(row["QUANT"] - qtd_rev,2)
        pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(row["PESOU"],2)
        pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(row["PESOT"],2)
        pyxl_sheet.cell(row=loc,column=30).value = row["CODE"]
        #Formatação.
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1, max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==6:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"

def output_lst_pri_sheet2(df2, pyxl_sheet, pd_sheet):
    max_column = 10
    for index, row in df2.iterrows():
        #Atualização dos campos.
        loc = pyxl_sheet.max_row+1
        pyxl_sheet.cell(row=loc,column=1).value = row["NAME"]
        pyxl_sheet.cell(row=loc,column=2).value = row["ID"]
        pyxl_sheet.cell(row=loc,column=3).value = row["DESC"]
        pyxl_sheet.cell(row=loc,column=6).value = row["TIPO"]
        pyxl_sheet.cell(row=loc,column=7).value = row["DIM"]
        pyxl_sheet.cell(row=loc,column=8).value = row["L"]
        pyxl_sheet.cell(row=loc,column=9).value = row["H"]
        pyxl_sheet.cell(row=loc,column=10).value = row["DESP"]
        pyxl_sheet.cell(row=loc,column=11).value = row["CODE"]
        #Formatação das células.
        pyxl_sheet.merge_cells("C"+str(loc)+":E"+str(loc))
        pyxl_sheet.row_dimensions[loc].height = 30
        for j in range(1,max_column+1):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j==2:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"   


def output_lst_pri_sheet3(df3, pyxl_sheet, pd_sheet, rev_column):
    max_column = 8
    for index, row in df3.iterrows():
        loc = pyxl_sheet.max_row+1
        for j in range(1, 9):
            if j == 1:
                pyxl_sheet.cell(row=loc,column=j).value = row[j-1].split("-")[0]
            else:
                pyxl_sheet.cell(row=loc,column=j).value = row[j-1]
            #Formatação
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
            pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
            if j == 2:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
        pyxl_sheet.cell(row=loc,column=9).value = row[0]
    pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"


def input_lst_sec_esp(file, df=DataFrame({}), eng=False):
    try:
        arq_rows = open(file).readlines()
        rows = [[y for y in x.split(";") if y != "\n"] for x in arq_rows]
        arq_rows = DataFrame(rows[1:], columns=rows[0])
    except:
        raise Exception("Aviso", f"Arquivo {file} não pode ser lido!")
    if not df.empty:
        if list(df.columns) != ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'ELEV', 'NOTA', 'QUANT']:
            raise Exception("Cabeçalho errado, o esperado seria ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'ELEV', 'NOTA', 'QUANT']")
    else:  
        df = DataFrame({"TAG":[nan], "STS":[nan], "TIPI":[nan], "TIPO":[nan], "REV":[nan], "A":[nan], "B":[nan], "C":[nan],
                     "ELEV":[nan], "NOTA":[nan], "QUANT":[nan]})
    if eng:
        desc = "SEE DRAWING"
    else:
        desc = "VER DESENHO"
    for index, values in arq_rows.iterrows():
        #print(values)
        values["Número do Suporte"] = values["Número do Suporte"].replace("/", "")
        values["DESENHO"] = values["DESENHO"].replace("\n", "").replace('/', '')
        mat = DataFrame({"TAG":[values["Número do Suporte"]], "STS":[values["Status"]], "TIPI":[values["DESENHO"]], "TIPO":[values["TIPO"]],
                         "REV":["-"], "A":["-"], "B":["-"], "C":["-"], "D":["-"], "ELEV":[desc], "NOTA":["-"], "QUANT":[1]})
        df = df.append(mat, ignore_index=True)
    return df


def input_lst_sec(file, df=DataFrame({})):
    try:
        arq_rows = open(file).readlines()
        rows = [[y for y in x.split(";") if y != "\n"] for x in arq_rows]
        arq_rows = DataFrame(rows[1:], columns=rows[0])
    except:
        raise Exception("Aviso", f"Arquivo {file} não pode ser lido!")
    if not df.empty:
        if list(df.columns) != ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'ELEV', 'NOTA', 'QUANT']:
            raise Exception("Cabeçalho errado, o esperado seria ['TAG', 'STS', 'TIPI', 'TIPO', 'REV', 'A', 'B', 'C', 'ELEV', 'NOTA', 'QUANT']")
    else:  
        df = DataFrame({"TAG":[nan], "STS":[nan], "TIPI":[nan], "TIPO":[nan], "REV":[nan], "A":[nan], "B":[nan], "C":[nan],
                     "ELEV":[nan], "NOTA":[nan], "QUANT":[nan]})
    for index, values in arq_rows.iterrows():
        if values["NOTAS"] == " ":
            values["NOTAS"] = "-"
        mat = DataFrame({"TAG":[values["Número do Suporte"]], "STS":[values["Status"]], "TIPI":[values["Típico"]], "TIPO":[values["Tipo"]],
                        "REV":[values["REVISÃO DO SUPORTE"]], "A":[values["A"]], "B":[values["B"]], "C":[values["C"]], "D": [values["D"]], "ELEV":[values["Elevação"]],
                        "NOTA":[values["NOTAS"]], "QUANT":[1]})
        df = df.append(mat, ignore_index=True)
    return df


def input_lst_iso(file):
    try:
        pd_wb = ExcelFile(file)
    except:
        raise Exception('Arquivo precisa ser um excel!')
    mat1 = pd_wb.parse(sheet_name=pd_wb.sheet_names[0], skiprows=1, header=None) 
    mat1[4] = mat1[4].astype("str")
    for index, row in mat1.iterrows():
        mat1[0].at[index] = row[0].replace('/', '')
        mat1[1].at[index] = row[1].split('_')[0]
        mat1[4].at[index] = row[4].replace('degC', '')
        mat1[7].at[index] = float(row[7].replace('mm', ''))
    mat1[8] = [row[5]+", "+row[4]+", "+row[6] for index, row in mat1.iterrows()]
    mat1.sort_values(by=[8], inplace=True)
    mat1.reset_index(inplace=True, drop=True)
    return mat1    