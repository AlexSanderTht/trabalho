# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from os import listdir
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from openpyxl.utils import get_column_letter as gcl
from pandas import DataFrame, isnull
from numpy import nan
from tkinter import messagebox
from pyodbc import connect

from a1ferramentas_a1mat_listas import list_template
from a1ferramentas_a1rev import verifica_valor, revisar_excel, create_path, zip_path
from a1ferramentas_a1translator import format_dim, reformat_dim


def lst_pri(list_dir, template, rev, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    tmp = create_path()
    yield tmp+'.zip'
    df = DataFrame({"CODE":[nan], "TIPO":[nan], "SFRP":[nan], "L":[nan], "H":[nan], "DESP":[nan], "DESC":[nan], "UNID":[nan],
                     "DIM":[nan], "FAM":[nan], "QUANT":[nan], "PESOU":[nan], "PESOT":[nan]})
    df2 = DataFrame({})
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    eng = kwargs.get("eng")
    new_code = ['tb_psup_code;tb_psup_pt_desc;tb_psup_eng_desc;tb_psup_h;tb_psup_l;tb_psup_weight;tb_psup_dimension\n']
    yield_dict = {'percent':0}
    for file in list_dir:
        if "~$" not in file:
            if 'LISTA-PRIM-LINHAS' in file:
                #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y.replace(" ", "") for y in x.split(";")[:10] if y != "\n"] for x in arq_rows if x != arq_rows[0]]

                    for row in rows:
                        if len(row) > 10:
                            print(row)

                    arq_rows = DataFrame(rows[:], columns=["NAME","ID","DESC","","-","TIPO","DIM","L","H","DESP"])
                except:
                    raise Exception(f"Arquivo {file} não pode ser lido!")
                #Coleta dos dados
                arq_rows["CODE"] = [f"{row['NAME']}-{row['TIPO']}-{row['DIM']}-{row['H']}-{row['L']}-{row['DESP']}"for index, row in arq_rows.iterrows()]
                arq_rows.dropna(subset=["NAME", "TIPO"], inplace=True)
                arq_rows.sort_values(by=["TIPO"], inplace=True)
                arq_rows.reset_index(inplace=True, drop=True)
                df2 = arq_rows
            elif 'LISTA-PRIM' in file:
                #Caso o arquivo tenha a extensão .xsr o programa faz uma varredura pelo arquivo para coletar os dados.
                try:
                    arq_rows = open(file).readlines()
                    rows = [[y.replace(" ", "") for y in x.split(";") if y != "\n"] for x in arq_rows if x != arq_rows[0]]
                    header = [y.replace(" ", "") for y in arq_rows[0].split(";") if y != "\n"]
                    arq_rows = DataFrame(rows[:], columns=header)
                except:
                    raise Exception(f"Arquivo {file} não pode ser lido!")
                #Coleta dos dados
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
        yield_dict['percent'] = 25*(list_dir.index(file) + 1) / len(list_dir)
        yield yield_dict
    #con.close()
    df.dropna(subset=["CODE"], inplace=True)
    df.sort_values(by=["CODE"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    with open(tmp+'/new_codes.txt', 'w') as new_file:
        new_file.writelines(new_code)
    if len(new_code) > 1:
        zip_path(tmp)
        yield_dict['percent'] = 100.0
        yield yield_dict
    else:
        #def imprimir_lst_pri(template, df, rev, tipo_lista, **kwargs):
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
        pyxl_wb, pd_wb, title_list, rev_column = list_template(template, rev, 'lst_pri')
        df3 = DataFrame({"CODE":[nan], "DESC":[nan], "UNID":[nan], "TAM":[nan], "QNT":[nan], "SUP":[nan], "L":[nan], "H":[nan]})
        yield_dict['percent'] = 25
        yield yield_dict
        for i in range(df.shape[0]):
            for title in title_list[:2]:
                pyxl_sheet = pyxl_wb[title]
                pd_sheet = pd_wb.parse(sheet_name=title, skiprows=11, header=None)
                if pd_sheet.empty:
                    pd_sheet = DataFrame(columns=[x for x in range(37)])
                #pd_sheet.dropna(subset=[2, 3], inplace=True)
                if title == title_list[0]:
                    #Atualização caso a planilha seja Relatório Geral.
                    max_column = 15
                    loc = pyxl_sheet.max_row+1
                    max_value = 0
                    if pd_sheet[36].isin([df["CODE"].iloc[i]]).any():
                        #Caso o código já exista na lista.
                        ind = pd_sheet[pd_sheet[36]==df["CODE"].iloc[i]].index[0]
                        max_value = max(pd_sheet[10].iloc[ind], pd_sheet[9].iloc[ind])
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
                    pyxl_sheet.cell(row=loc,column=37).value = df["CODE"].iloc[i]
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
                    j=16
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
                        if df3["CODE"].isin([dc_code]).any():
                            pos = df3[df3["CODE"]==dc_code].index[0]
                            df3.at[pos, "QNT"] = df3["QNT"].iloc[pos] + qnt
                        else:
                            df3 = DataFrame({"CODE":[dc_code], "DESC":[desc], "UNID":["UN."], "TAM":[values[2]], "QNT":[qnt],
                                            "SUP":[values[0]], "L":[df["L"].iloc[i]], "H":[df["H"].iloc[i]]})
                            df3 = df3.append(df3, ignore_index=True)
                #Atualização caso a planilha seja Anexo I Relat Revisões.
                elif title == title_list[1]:
                    max_column = rev_column+2
                    ind = None
                    old_value = 0
                    loc = pyxl_sheet.max_row+1
                    #Caso o código já exista na lista.
                    if pd_sheet[29].isin([df["CODE"].iloc[i]]).any():
                        ind = pd_sheet[pd_sheet[29]==df["CODE"].iloc[i]].index[0]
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
                    pyxl_sheet.cell(row=loc,column=30).value = df["CODE"].iloc[i]
                    #Faz o balanço.
                    for k in range(10, rev_column):
                        qtd = 0
                        if ind != None:
                           if not isnull(pd_sheet[k-1].iloc[ind]):
                                qtd = pd_sheet[k-1].iloc[ind]
                        old_value += qtd
                        pyxl_sheet.cell(row=loc,column=k).value = qtd
                    pyxl_sheet.cell(row=loc,column=rev_column).value = round(df["QUANT"].iloc[i] - old_value,2)
                    pyxl_sheet.cell(row=loc,column=rev_column+1).value = round(df["PESOU"].iloc[i],2)
                    pyxl_sheet.cell(row=loc,column=rev_column+2).value = round(df["PESOT"].iloc[i],2)
                #Formatação.
                #"""
                pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
                pyxl_sheet.row_dimensions[loc].height = 30
                for j in range(1,pyxl_sheet.max_column+1):
                    pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                    pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                    if j==6:
                        pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
                #"""
            yield_dict['percent'] = 25 * (i + 1) / df.shape[0] + 25
            yield yield_dict
        #Atualização para Anexo II
        title = title_list[2]
        max_column = 10
        pyxl_sheet = pyxl_wb[title]
        pd_sheet = pd_wb.parse(sheet_name=title)
        yield_dict['percent'] = 50
        yield yield_dict
        for i in range(df2.shape[0]):
            #Atualização dos campos.
            loc = pyxl_sheet.max_row+1
            pyxl_sheet.cell(row=loc,column=1).value = df2["NAME"].iloc[i]
            pyxl_sheet.cell(row=loc,column=2).value = df2["ID"].iloc[i]
            pyxl_sheet.cell(row=loc,column=3).value = df2["DESC"].iloc[i]
            pyxl_sheet.cell(row=loc,column=6).value = df2["TIPO"].iloc[i]
            pyxl_sheet.cell(row=loc,column=7).value = df2["DIM"].iloc[i]
            pyxl_sheet.cell(row=loc,column=8).value = df2["L"].iloc[i]
            pyxl_sheet.cell(row=loc,column=9).value = df2["H"].iloc[i]
            pyxl_sheet.cell(row=loc,column=10).value = df2["DESP"].iloc[i]
            pyxl_sheet.cell(row=loc,column=11).value = df2["CODE"].iloc[i]
            #Formatação das células.
            #"""
            pyxl_sheet.merge_cells("C"+str(loc)+":E"+str(loc))
            pyxl_sheet.row_dimensions[loc].height = 30
            for j in range(1,max_column+1):
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if j==2:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
            #"""
            yield_dict['percent'] = 25 * (i + 1) / df2.shape[0] + 50
            yield yield_dict
        pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
        #Atualização dos DC
        df3.dropna(subset=["CODE"], inplace=True)
        df3.sort_values(by=["SUP", "CODE"], inplace=True)
        df3.reset_index(inplace=True, drop=True)
        title = title_list[3]
        pyxl_sheet = pyxl_wb[title]
        max_column = 8
        yield_dict['percent'] = 75
        yield yield_dict
        for index, row in df3.iterrows():
            loc = pyxl_sheet.max_row+1
            for j in range(1, 9):
                if j == 1:
                    pyxl_sheet.cell(row=loc,column=j).value = row[j-1].split("-")[0]
                else:
                    pyxl_sheet.cell(row=loc,column=j).value = row[j-1]
                #"""
                #Formatação
                pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=loc, column=j).font = Font(name="Arial", sz=11)
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="center", vertical="center", wrapText=False)
                if j == 2:
                    pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
                #"""
            pyxl_sheet.cell(row=loc,column=9).value = row[0]
            yield_dict['percent'] = 25 * (index + 1) / df3.shape[0] + 75
            yield yield_dict
        pyxl_sheet.print_area = f"A1:{gcl(max_column)}{pyxl_sheet.max_row}"
        dict_keys = {0: [37, 37], 1: [30, 30], 2: [11, 11], 3: [9, 9]}
        pyxl_wb = revisar_excel(pyxl_wb, pd_wb, 'A', None, rev, eng=eng, dict_keys=dict_keys, linha_inicial=12, title_list=title_list, tipo_lista='lst_pri')
        new_template = tmp+'\\'+template.split('\\')[-1].replace('.xlsx', f'-rev{rev}.xlsx')
        pyxl_wb.save(new_template)
        zip_path(tmp)
        yield_dict['percent'] = 100.0
        yield yield_dict
