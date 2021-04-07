# -*- coding: utf-8 -*-
"""
Created on Fri Jul 12 14:22:29 2019

@author: luiz.rocha
"""
from pyodbc import connect
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side
from numpy import dtype, vstack, array, delete, sort, nan
from pandas import DataFrame


from .a1ferramentas_a1tip import arredondar, db_mat

  

def db_puma(motor_id):
    """
    Recebe uma string com o motor_id e retorna as informações do banco de dados.
    """
    con = connect("DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=P:\APL\ELETRICA\A1PRO\DB_PUMA\BD_A1PRO_PUMA.mdb;")
    cursor = con.cursor()
    cursor.execute("""SELECT motor_cancel, gerar_cabo, det_tip_cd, motor_sinais, motor_acessorios 
                   FROM j_det_tipicos INNER JOIN (j_det_tipicos_os INNER JOIN j_motores ON j_det_tipicos_os.det_tip__os_id = j_motores.det_tip_id)
                   ON j_det_tipicos.det_tip_id = j_det_tipicos_os.det_tip_id
                   WHERE motor_id=?""", motor_id)
    key = cursor.fetchone()
    con.close()
    if key:
        if key[0] == 1 and key[1] == 2:
            return key[2], key[3], key[4]
    return None, None, None


def soma_cabos(rotas):
    """
    Recebe o caminho para o relátorio de rotas para cabos,
    após retorna um array com os cabos somados    
    """
    try:
        pyxl_wb = load_workbook(rotas)
        pyxl_sheet = pyxl_wb["LOG-ROTA-CABOS"]
    except:
        #messagebox.showinfo("Aviso", "Relatório de cabos deve ter a extensão .xlsx e ter a planilha 'LOG-ROTA-CABOS'!")
        #print("Arquivo selecionado deve ser do tipo .xlsx")
        return
    df = DataFrame({'dim':[nan], 'comp.destino':[nan], 'qtd':[nan]})
    for i in range(2, pyxl_sheet.max_row+1):
        if "CNL:" not in str(pyxl_sheet.cell(row=i,column=1).value):
            motor_id = str(pyxl_sheet.cell(row=i,column=2).value)
            det_tip_cd, motor_sinais, motor_acessorios = db_puma(motor_id)
            if det_tip_cd:
                if det_tip_cd[5] == ("8" or "9" or "0") or "-S" in det_tip_cd:#Se o documento não tiver -S então é um cabo de alimetnação.
                    qtd_acs = 0
                    qtd_sin = 0
                    for acs in motor_acessorios.split(","):
                        if acs:
                            if int(acs) != 1:
                                qtd_acs+=1
                    for sin in motor_sinais.split(","):
                        if sin:
                            if int(sin) != 1:
                                qtd_sin+=1
                    coef = qtd_acs+qtd_sin
                    #print(f'motor_id: {motor_id} ; QtdSA: {coef}')                    
                elif str(pyxl_sheet.cell(row=i,column=9).value) == "1 x 1":
                    coef = 1/3
                else:
                    coef = 1
                if coef != 0:
                    dim = "0"+det_tip_cd[5]
                    if dim == "00":
                        dim = "10"
                    comp = pyxl_sheet.cell(row=i, column=19).value
                    #Dim está na lista de materiais.
                    if df["dim"].isin([dim]).any():
                        pos = df[df['dim']==dim].index[0]
                        df.at[pos, 'comp.destino'] = df['comp.destino'].iloc[pos] + comp * coef
                        df.at[pos, 'qtd'] = df['qtd'].iloc[pos] + coef
                    else:
                        # Cria uma nova linha.
                        mat = DataFrame({'dim':[dim], 'comp.destino':[comp], 'qtd':[coef]})
                        df = df.append(mat, ignore_index=True)
    df.dropna(subset=["dim"], inplace=True)
    df.sort_values(by=["dim"], inplace=True)
    df.reset_index(inplace=True, drop=True)
    return df


def gerar_mat(cabos, opcoes, template):
    """
    Recebe os valores em:
        - cabos = array contendo os cabos somados;
        - opcoes = array contendo as opções para típicos.
        - template = arquivo onde as informações serão salvas.
    ao final retorna um workbook.
    """
    #return deve ser wb, arq1 = None, template
    if template != "":
        try:
            pyxl_wb = load_workbook(template)
            pyxl_wb["Lista Materiais"]
        except:
            #messagebox.showinfo("Aviso", "Template deve ter a extensão .xlsx e ter a planilha 'Lista Materiais'!")
            return None, template
    else:
        template = "Template_LME.xlsx"
        wb= load_workbook(template)
        wb["Lista Materiais"]
    opcoes = {'type':['ELET', 'ABRA', 'PRFL', 'LUVA', 'COND1'],
              'code':['JEECPEAF', 'JEABUVAI', 'MPELIAC2JF0', 'JELCPEAF', 'JECORA'],
              'options':['B', 'S', '', '', 'C0'],
              'value':[3, 2, 0.3, 25, 25]}
    opcoes = DataFrame(opcoes)
    for index, row in opcoes.iterrows():
        if row["value"]!= 0:
            if row["type"] == "ELET" and len(row["code"]) < 8:
                #messagebox.showinfo("Aviso", "Eletroduto deve ter 8 caractéres!")
                return None, template
            elif row["type"][:4] == "COND" and len(row["code"]) < 6:
                #messagebox.showinfo("Aviso", "Condulete deve ter 6 caractéres!")
                return None, template
            elif row["type"] == "LUVA" and len(row["code"]) < 8:
                #messagebox.showinfo("Aviso", "Luva deve ter 8 caractéres!")
                return None, template
            elif row["type"] == "ABRA" and len(row["code"]) < 8 and row["options"] == "S":
                #messagebox.showinfo("Aviso", "Abraçadeira deve ter 8 caractéres!")
                return None, template
            elif row["type"] == "PRFL" and len(row["code"]) < 11:
                #messagebox.showinfo("Aviso", "Perfil L deve ter 11 caractéres!")
                return None, template
    #Lista de tipicos com seus atributos.
    tip_planta = DataFrame({'CODA1':[nan], 'QUANT':[nan], 'UNID':[nan], 'DESC':[nan]})
    rosca = ""
    abra = ""
    dist_sup = 0
    sum_qtd_elet = 0
    for id_cabo, cabo in cabos.iterrows():
        qtd_elet = 0
        for id_opcao, opcao in opcoes.iterrows():
            if opcao["value"] != 0:
                #Código para eletrodutos.
                if opcao["type"] == "ELET":
                    rosca = opcao["options"]
                    coda1 = opcao["code"]+cabo["dim"]+rosca
                    qtd_elet = arredondar(cabo["comp.destino"]/opcao["value"])
                    qtd = qtd_elet
                    sum_qtd_elet += cabo["comp.destino"]
                #Código para conduletes.
                elif opcao["type"][:4] == "COND":
                    coda1 = opcao["code"]+opcao["options"]+cabo["dim"].replace("0","2",1)+rosca
                    qtd = arredondar(cabo["qtd"]*(opcao["value"]/100))
                #Código para abraçadeiras.
                elif opcao["type"] == "ABRA" and opcao["options"] == "S":
                    abra = opcao["options"]
                    dist_sup = opcao["value"]
                    coda1 = opcao["code"]+cabo["dim"]+"0"
                    qtd = arredondar(cabo["comp.destino"]/opcao["value"])
                #Código para luvas.
                elif opcao["type"] == "LUVA":
                    if rosca == "S":
                        qtd = (1+opcao["value"]/100)*qtd_elet
                    else:
                        qtd = (opcao["value"]/100)*qtd_elet
                    qtd = arredondar(qtd)
                    coda1 = opcao["code"]+cabo["dim"]+rosca
                if not tip_planta["CODA1"].isin([coda1]).any():
                    key = db_mat(coda1)
                    if key:
                        mat = DataFrame({'CODA1':[coda1], 'QUANT':[qtd], 'UNID':[key[4]], 'DESC':[key[2]],})
                        tip_planta = tip_planta.append(mat, ignore_index=True)
    #Código para perfil L.
    if abra == "S":
        pos = opcoes[opcoes['type']=='PRFL'].index[0]
        prfl_value = opcoes["value"].iloc[pos]
        if prfl_value != 0:
            coda1 = opcoes["code"].iloc[pos]
            qtd = arredondar((sum_qtd_elet/dist_sup)*prfl_value)
            key = db_mat(coda1)
            if key:
                mat = DataFrame({'CODA1': [coda1], 'QUANT': [qtd], 'UNID': [key[4]], 'DESC': [key[2]], })
                tip_planta = tip_planta.append(mat, ignore_index=True)
    tip_planta.dropna(subset=["CODA1"], inplace=True)
    tip_planta.sort_values(by=["CODA1"], inplace=True)
    tip_planta.reset_index(inplace=True, drop=True)
    title = "Lista Materiais"
    sheet = pyxl_wb[title]
    sheet.delete_rows(10, sheet.max_row)
    for n, row in tip_planta.iterrows():
        sheet.cell(row=n+10, column=1).value = n+1
        sheet.cell(row=n+10, column=2).value = row["CODA1"]
        sheet.cell(row=n+10, column=4).value = row["DESC"]
        sheet.cell(row=n+10, column=5).value = row["UNID"]
        sheet.cell(row=n+10, column=6).value = row["QUANT"]
        sheet.cell(row=n+10, column=13).value = row["QUANT"]
        #Formatação
        sheet.print_area = "A1:M"+str(sheet.max_row)
        for m in range(1,14):
            sheet.cell(row=n+10,column=m).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            if m==6:
                sheet.merge_cells("F"+str(n+10)+":G"+str(n+10))
            if m==10:
                sheet.merge_cells("J"+str(n+10)+":K"+str(n+10))
            if m == 4:
                sheet.cell(row=n+10, column=m).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
            else:
                sheet.cell(row=n+10,column=m).alignment = Alignment(horizontal="center", vertical="center")
    
    return pyxl_wb, template
