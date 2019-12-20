# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from os import listdir
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from openpyxl.utils import get_column_letter as gcl
from pandas import DataFrame, np, isnull
from tkinter import messagebox
from pyodbc import connect

from a1ferramentas_a1mat_listas import list_template
from a1ferramentas_a1rev import verifica_valor, verificar_valores
from a1ferramentas_a1translator import format_dim, reformat_dim


def soma_lst_pri(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    mat = DataFrame({"CODE":[np.nan], "TIPO":[np.nan], "SFRP":[np.nan], "L":[np.nan], "H":[np.nan], "DESP":[np.nan], "DESC":[np.nan], "UNID":[np.nan], 
                     "DIM":[np.nan], "FAM":[np.nan], "QUANT":[np.nan], "PESOU":[np.nan], "PESOT":[np.nan]})
    mat2 = DataFrame({})
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        return DataFrame({})   
    for arq in list_dir:
        if "~$" not in arq:
            file = loc_arq+"/"+arq
            label = kwargs.get("label")
            eng = kwargs.get("eng")
            if "LISTA-PRIM-LINHAS" in file:
                #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y.replace(" ", "") for y in x.split(";") if y != "\n"] for x in arq_rows if x[37] != "2" and x != arq_rows[0]]
                    arq_rows = DataFrame(rows[:], columns=["CODE","ID","DESC","","-","TIPO","DIM","L","H","DESP"])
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
                    rows = [[y.replace(" ", "") for y in x.split(";") if y != "\n"] for x in arq_rows if x[3] != "2" and x != arq_rows[0]]
                    header = [y.replace(" ", "") for y in arq_rows[0].split(";") if y != "\n"]
                    arq_rows = DataFrame(rows[:], columns=header)
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    return DataFrame({})
                #Coleta dos dados
                for index, values in arq_rows.iterrows():
                    if label:
                        #Caso tenha um label para ser usado como barra de progresso.
                        label.place(width=int(340*(index+1)/arq_rows.shape[0])+50)
                        label.configure(text=f"ETAPA: 1/4\n{round(100*(index+1)/arq_rows.shape[0], 2)}%")
                        label.update()
                    #Verifica se tem a descrição em inglês e se ela foi habilitada.
                    values["QTD"] = verifica_valor(values["QTD"], float)
                    values["PesoTotal(kg)"] = verifica_valor(values["PesoTotal(kg)"], float)
                    values["H(mm)"] = str(int(values["H(mm)"]))
                    values["L(mm)"] = str(int(values["L(mm)"]))
                    values["CODE"] = values["Tipo"]+"-"+values["Diam."]+"-"+values["H(mm)"]+"-"+values["L(mm)"]
                    values["Diam."] = reformat_dim(values["Diam."])
                    key = False
                    cursor.execute("""select tb_psup_eng_desc, tb_psup_weight from tb_primary_suports where tb_psup_code=?""", values["CODE"])
                    key1 = cursor.fetchone()
                    cursor.execute("""select tb_psup_pt_desc, tb_psup_weight from tb_primary_suports where tb_psup_code=?""", values["CODE"])
                    values["CODE"] += "-"+values["SpecFRP"]
                    key2 = cursor.fetchone()
                    if not key1 or not key2:
                        print(values["CODE"])
                    else:
                        if key1[1] and eng:
                            #Lista em inglês e tem o descritivo.
                            key = key1
                        elif key2[1]:
                            #Caso não tenha descritivo em inglês ou a opção em inglês não foi marcada.
                            key = key2
                        else:
                            key = key1
                        df = DataFrame({"CODE":[values["CODE"]], "TIPO":[values["Tipo"]], "SFRP":[values["SpecFRP"]], "L":[values["L(mm)"]], 
                                        "H":[values["H(mm)"]], "DESP":[values["DESP3"]], "DESC":[key[0]], "UNID":["PÇ"], "DIM":[values["Diam."]], 
                                        "FAM":["SUPORTE"], "QUANT":[values["QTD"]], "PESOU":[key[1]], "PESOT":[values["QTD"]*key[1]]})
                        mat = mat.append(df, ignore_index=True)
    con.close()                             
    mat.dropna(subset=["CODE"], inplace=True)
    mat.sort_values(by=["CODE"], inplace=True)
    mat.reset_index(inplace=True, drop=True)
    mat2.dropna(subset=["CODE"], inplace=True)
    mat2.sort_values(by=["CODE"], inplace=True)
    mat2.reset_index(inplace=True, drop=True)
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
    eng = kwargs.get("eng")
    pyxl_wb, pd_wb, title_list, rev_column = list_template(template, 11, rev)
    pyxl_sheet = pyxl_wb[title_list[0]]
    pd_sheet = pd_wb.parse(sheet_name=title_list[0], skiprows=11, header=None, usecols=[0,1,2,3,4,5,6,7,8,9,10,13,14]) 
    pd_sheet.dropna(subset=[2,3], inplace=True)
    pd_sheet.insert(0, "CODE", [f"{row[0]}-{int(row[3])}-{int(row[2])}-{format_dim(row[7])}-{row[1]}" for index, row in pd_sheet.iterrows()], True)
    pd_sheet[9] = [max(row[9], row[10]) for index, row in pd_sheet.iterrows()]
    pd_sheet[14] = 0
    pd_sheet.drop(columns=10, axis=1, inplace=True)
    pd_sheet.columns = ["CODE","TIPO","SFRP","L","H","DESP","DESC","UNID","DIM","FAM","QUANT","PESOU","PESOT"]
    df = df.append(pd_sheet, ignore_index=True)
    df.drop_duplicates(["CODE"], keep="first", inplace=True)
    df.reset_index(inplace=True, drop=True)
    df["H"] = df["H"].astype(int).astype(str)
    df["L"] = df["L"].astype(int).astype(str)    
    pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)#apagar
    pyxl_sheet = pyxl_wb[title_list[1]]
    pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)#apagar
    label = kwargs.get("label")
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    mat3 = DataFrame({"CODE":[np.nan], "DESC":[np.nan], "UNID":[np.nan], "TAM":[np.nan], "QNT":[np.nan], "SUP":[np.nan], "L":[np.nan], "H":[np.nan]})
    for i in range(df.shape[0]):
        if label:
            #Caso tenha um label para ser usado como barra de progresso.
            label.place(width=int(300*i/df.shape[0])+50)
            label.configure(text=f"ETAPA: 2/4\n{round((i+1)*100/df.shape[0], 2)}%")
            label.update()
        for title in title_list:
            pyxl_sheet = pyxl_wb[title]
            pd_sheet = pd_wb.parse(sheet_name=title, skiprows=11, header=None)
            #pd_sheet.dropna(subset=[2, 3], inplace=True)
            if title == title_list[0]:
                #Atualização caso a planilha seja Relatório Geral.
                max_column = 15                 
                loc = pyxl_sheet.max_row+1
                old_row = False
                max_value = 0
                if pd_sheet[0].isin([df["TIPO"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    area = pd_sheet[pd_sheet[0]==df["TIPO"].iloc[i]]
                    for j, value in area.iterrows():
                        code = f"""{value[0]}-{format_dim(value[7])}-{int(value[3])}-{int(value[2])}-{value[1]}"""
                        if code == df["CODE"].iloc[i]:
                            old_row = True
                            break
                    if old_row:
                        max_value = max(pd_sheet[10].iloc[j], pd_sheet[9].iloc[j])
                #Adiciona a lnha nova.
                pyxl_sheet.cell(row=loc,column=1).value = df["TIPO"].iloc[i]
                pyxl_sheet.cell(row=loc,column=2).value = df["SFRP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["L"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["H"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["DESP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = df['DIM'].iloc[i]
                pyxl_sheet.cell(row=loc,column=9).value = df["FAM"].iloc[i]
                #Faz o balanço das revisões.
                df_value = df["QUANT"].iloc[i] - max_value
                pyxl_sheet.cell(row=loc,column=10).value = round(max_value,2)
                pyxl_sheet.cell(row=loc,column=11).value = round(df["QUANT"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=12).value = round(df_value,2)
                if eng:
                    desc = ["PURCHASE", "REMAINING/LEFTOVERS"]  
                else:
                    desc = ["COMPRA", "SOBRA"]          
                if df_value == 0.0:
                    pyxl_sheet.cell(row=loc,column=13).value = "-"
                elif df_value > 0.0:
                    pyxl_sheet.cell(row=loc,column=13).value = desc[0]
                elif df_value < 0.0:
                    pyxl_sheet.cell(row=loc,column=13).value = desc[1]
                pyxl_sheet.cell(row=loc,column=14).value = round(df["PESOU"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=15).value = round(df["PESOT"].iloc[i],2)
                #Faz os DCs no relatório geral.
                cursor.execute(f"""
                select tb_supdc_supplied, tb_supdc_code, tb_rel_psup_supdc_size, tb_rel_psup_supdc_quantity, tb_supdc_pt_desc, tb_supdc_eng_desc 
                from tb_primary_suports inner join (tb_rel_primary_suports_dc inner join tb_suports_dc 
                on tb_rel_primary_suports_dc.tb_rel_psup_supdc_supdc_fk = tb_suports_dc.tb_supdc_pk) 
                on tb_primary_suports.tb_psup_pk = tb_rel_primary_suports_dc.tb_rel_psup_supdc_psup_fk
                where tb_primary_suports.tb_psup_code like '{df['TIPO'].iloc[i]}-{format_dim(df['DIM'].iloc[i])}%'""")
                key = cursor.fetchall()
                j=19
                for values in key:
                    if values[0] == "In Pieces" and j < 25:
                        j = 25
                    pyxl_sheet.cell(row=loc,column=j).value = values[1]
                    pyxl_sheet.cell(row=loc,column=j+1).value = values[2]
                    pyxl_sheet.cell(row=loc,column=j+2).value = values[3]
                    j+=3
                    #Contabiliza os DCs.
                    dc_code = values[1]+"-"+df["H"].iloc[i]+"-"+df["L"].iloc[i]+'-'+str(values[2])
                    qnt = values[3]*df["QUANT"].iloc[i]
                    if values[5] and eng:
                        #Lista em inglês e tem o descritivo.
                        desc = values[5]
                    elif values[4]:
                        #Caso não tenha descritivo em inglês ou a opção em inglês não foi marcada.
                        desc = values[4]
                    else:
                        desc = values[5]
                    if mat3["CODE"].isin([dc_code]).any():
                        pos = mat3[mat3["CODE"]==dc_code].index[0]
                        mat3.at[pos, "QNT"] = mat3["QNT"].iloc[pos] + qnt
                    else:
                        df3 = DataFrame({"CODE":[dc_code], "DESC":[desc], "UNID":["UN."], "TAM":[values[2]], "QNT":[qnt], 
                                        "SUP":[values[0]], "L":[df["L"].iloc[i]], "H":[df["H"].iloc[i]]})
                        mat3 = mat3.append(df3, ignore_index=True)
            #Atualização caso a planilha seja Anexo I Relat Revisões.
            elif title == title_list[1]:
                max_column = rev_column+2
                old_row = False
                old_value = 0
                loc = pyxl_sheet.max_row+1
                if pd_sheet[0].isin([df["TIPO"].iloc[i]]).any():
                    #Caso o código já exista na lista.
                    area = pd_sheet[pd_sheet[0]==df["TIPO"].iloc[i]]
                    for j, value in area.iterrows():
                        code = f"""{value[0]}-{format_dim(value[7])}-{int(value[3])}-{int(value[2])}-{value[1]}"""
                        if code == df["CODE"].iloc[i]:
                            old_row = True
                            break
                #Atualização dos campos.
                pyxl_sheet.cell(row=loc,column=1).value = df["TIPO"].iloc[i]
                pyxl_sheet.cell(row=loc,column=2).value = df["SFRP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=3).value = df["L"].iloc[i]
                pyxl_sheet.cell(row=loc,column=4).value = df["H"].iloc[i]
                pyxl_sheet.cell(row=loc,column=5).value = df["DESP"].iloc[i]
                pyxl_sheet.cell(row=loc,column=6).value = df["DESC"].iloc[i]
                pyxl_sheet.cell(row=loc,column=7).value = df["UNID"].iloc[i]
                pyxl_sheet.cell(row=loc,column=8).value = df['DIM'].iloc[i]
                pyxl_sheet.cell(row=loc,column=9).value = df["FAM"].iloc[i]
                #Faz o balanço.
                if old_row:
                    for k in range(10, rev_column+1):
                        if isnull(pd_sheet[k-1].iloc[j]):
                            pyxl_sheet.cell(row=loc,column=k).value = 0
                        else:
                            old_value += pd_sheet[k-1].iloc[j]
                            pyxl_sheet.cell(row=loc,column=k).value = pd_sheet[k-1].iloc[j]
                pyxl_sheet.cell(row=loc,column=rev_column).value = round(df["QUANT"].iloc[i] - old_value,2)
                pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(df["PESOU"].iloc[i],2)
                pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(df["PESOT"].iloc[i],2)
            #Formatação.
            pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,pyxl_sheet.max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if j==6:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
    """
    #Formatação da coluna de revisão.
    if eng:
        desc = ["PURCHASE", "REMAINING/LEFTOVERS"]  
    else:
        desc = ["COMPRA", "SOBRA"]          
    for i in range(12, pyxl_sheet.max_row+1):
        for title in title_list[:-1]:
            pyxl_sheet = pyxl_wb[title]
            if title == title_list[0]:
                #Sinalização do status do material.
                column_j_value = verifica_valor(pyxl_sheet.cell(row=i,column=10).value,float)
                column_k_value = verifica_valor(pyxl_sheet.cell(row=i,column=11).value,float)
                if type(column_j_value) != float:
                    column_j_value = 0.0
                if type(column_k_value) != float:
                    column_k_value = 0.0
                pyxl_sheet.cell(row=i,column=12).value = round(column_k_value - column_j_value,2)
                column_l_value = pyxl_sheet.cell(row=i,column=12).value
                if type(column_l_value) != float:
                    column_l_value = 0.0
                if column_l_value == 0.0:
                    pyxl_sheet.cell(row=i,column=13).value = "-"
                elif column_l_value > 0.0:
                    pyxl_sheet.cell(row=i,column=13).value = desc[0]
                elif column_l_value < 0.0:
                    pyxl_sheet.cell(row=i,column=13).value = desc[1]
            elif title == title_list[1]:
                if pyxl_sheet.cell(row=i,column=rev_column).value == None:
                    pyxl_sheet.cell(row=i,column=rev_column).value = 0
                pyxl_sheet.cell(row=i, column=rev_column).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=i, column=rev_column).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=i, column=rev_column).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
    """
    #Atualização para Anexo II
    title = title_list[2]
    max_column = 10
    pyxl_sheet = pyxl_wb[title]
    pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)
    pd_sheet = pd_wb.parse(sheet_name=title)
    for i in range(df2.shape[0]):
        if label:
            #Caso tenha um label para ser usado como barra de progresso.
            label.place(width=int(350*i/df2.shape[0])+40)
            label.configure(text=f"ETAPA: 3/4\n{round((i+1)*100/df2.shape[0], 2)}%")
            label.update()
        #Atualização dos campos.
        loc = pyxl_sheet.max_row+1
        pyxl_sheet.cell(row=loc,column=1).value = df2["CODE"].iloc[i]
        pyxl_sheet.cell(row=loc,column=6).value = df2["TIPO"].iloc[i]
        pyxl_sheet.cell(row=loc,column=2).value = df2["ID"].iloc[i]
        pyxl_sheet.cell(row=loc,column=3).value = df2["DESC"].iloc[i]
        pyxl_sheet.cell(row=loc,column=7).value = df2["DIM"].iloc[i]
        pyxl_sheet.cell(row=loc,column=8).value = df2["H"].iloc[i]
        pyxl_sheet.cell(row=loc,column=9).value = df2["L"].iloc[i]
        pyxl_sheet.cell(row=loc,column=10).value = df2["DESP"].iloc[i]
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
    #Atualização dos DC
    mat3.dropna(subset=["CODE"], inplace=True)
    mat3.sort_values(by=["SUP", "CODE"], inplace=True)
    mat3.reset_index(inplace=True, drop=True)
    title = title_list[3]
    pyxl_sheet = pyxl_wb[title]
    pyxl_sheet.delete_rows(12, pyxl_sheet.max_row+1)
    max_column = 8
    for index, row in mat3.iterrows():
        if label:
            #Caso tenha um label para ser usado como barra de progresso.
            label.place(width=int(350*i/df2.shape[0])+40)
            label.configure(text=f"ETAPA: 4/4\n{round((index+1)*100/mat3.shape[0], 2)}%")
            label.update()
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
    return pyxl_wb, pd_wb, title_list
