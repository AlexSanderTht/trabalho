# -*- coding: utf-8 -*-
"""
Created on Thu Jul 18 17:17:32 2019

@author: luiz.rocha
"""
from pandas import read_excel, ExcelFile, isnull, DataFrame
from openpyxl import load_workbook
from tkinter import messagebox
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from openpyxl.utils import get_column_letter

from a1ferramentas_a1rev import verificar_valores

def cfind(p, lista):
    """
    Recebe uma posição e o tipo de lista, 
    depois retorna a coluna correspondente da query a a atualização da posição.
    """
    val = p
    if lista == "Lista Instrumentos":
        if p > 1:
            val+=1
        if p > 20:
            val+=1
        if p > 29:
            val = 0
    elif lista == "Lista de Linhas":
        val +=1
        if p > 2:
            p+=1
        if p >= 18:
            p+=1
            val = 0
    elif lista == "Lista Valv. Manuais":
        val +=2
        if p > 13:
            val = 0
    return val, p


def gerar_lista(lista, query, tipo_lista, rev):
    """
    Recebe em:
        - lista = arquivo da lista/template;
        - query = arquivo da query;
        - tipo_lista = string com o tipo de lista.
        - rev = revisão atual.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """
    try:
        pyxl_wb = load_workbook(lista)
        pd_wb = ExcelFile(lista)
    except:
        messagebox.showinfo("Aviso", "Selecione um arquivo da lista revisada ou template com a extensão .xlsx")
        return None, None
    
    try:
        qr_sheet = read_excel(query,sheet_name="Query", skiprows=1)
    except:
        messagebox.showinfo("Aviso", "Selecione um arquivo que possua a planilha Query")
        return None, None
    
    #key["Coluna na query", "Coluna na lista", "quantidade de colunas da query"], valor inicial é 0.
    if tipo_lista == "Lista Instrumentos":
        key = (qr_sheet.columns[3],2, 44)
    elif tipo_lista == "Lista de Linhas":
        key = (qr_sheet.columns[6], 6, 27)
    elif tipo_lista == "Lista Valv. Manuais":
        key = (qr_sheet.columns[3], 1, 18)

    if tipo_lista == "":
        messagebox.showinfo("Aviso", f"Selecione um tipo de lista!")
        return None, None
    
    if tipo_lista not in pyxl_wb.sheetnames:
        messagebox.showinfo("Aviso", f"A lista/template não tem a planilha {tipo_lista}")
        return None, None
    
    if qr_sheet.shape[1] != key[2]:
        messagebox.showinfo("Aviso", f"A query não tem {key[2]} colunas para ser do tipo {tipo_lista}")
        return None, None
    
    pyxl_sheet = pyxl_wb[tipo_lista]
    pd_sheet = pd_wb.parse(sheet_name=tipo_lista)
    pd_sheet[pd_sheet.columns[key[1]]] = pd_sheet[pd_sheet.columns[key[1]]].astype(str)
    qr_sheet[key[0]] = qr_sheet[key[0]].astype(str)
    qr_sheet = qr_sheet.sort_values(by=[key[0]])
    lin=11
    lini=12
    plin=0#Arrasta todas as linhas
    new_temp = False
    #Lista de instrumentos.
    if tipo_lista == "Lista Instrumentos":
        lin+=1
        lini=14
        if pyxl_sheet.cell(row=14, column=1).value == None:
            #Caso especial quando a revisão está certificada.
            new_temp = True
        #Verifica se tem a tabela de sinais e deleta as linhas caso existir.
        if pd_sheet[pd_sheet.columns[9]].isin(["SINAIS FÍSICOS - (SDCD)"]).any():
            dlin = pd_sheet[pd_sheet[pd_sheet.columns[9]]=="SINAIS FÍSICOS - (SDCD)"].index[0]
            for b in range(2,14):
                if b != 8:
                    if b == 2 or b == 9:
                        pyxl_sheet.unmerge_cells("J"+str(dlin+b)+":R"+str(dlin+b))
                    else:
                        pyxl_sheet.unmerge_cells("J"+str(dlin+b)+":P"+str(dlin+b))
                        pyxl_sheet.unmerge_cells("Q"+str(dlin+b)+":R"+str(dlin+b))
            pyxl_sheet.delete_rows(dlin+1, 14)
        
        for j in range(1, pyxl_sheet.max_column+1):
            pyxl_sheet.cell(row=13,column=j).fill = PatternFill(start_color="B4B4B4",end_color="B4B4B4",fill_type='solid')
            
    for i in range(0, qr_sheet.shape[0]):
        if isnull(qr_sheet[qr_sheet.columns[0]].iloc[i]):
            pass
            #break
        if isnull(qr_sheet[qr_sheet.columns[4]].iloc[i]):
            lin += 1
            for j in range(1, pyxl_sheet.max_column+1):
                pyxl_sheet.cell(row=lin+1,column=j).fill = PatternFill(start_color="B4B4B4",end_color="B4B4B4",fill_type='solid')
        #Verifica se a sequência da query está na lista e separa a sequência por malha.
        if pd_sheet[pd_sheet.columns[key[1]]].isin([qr_sheet[key[0]].iloc[i]]).any():
            malha = pd_sheet[pd_sheet[pd_sheet.columns[key[1]]] == qr_sheet[key[0]].iloc[i]]
            #Verifica se é lista de Instrumentos.
            if tipo_lista == "Lista Instrumentos":
                #Verifica se a malha está no lista.
                if malha[malha.columns[1]].isin([qr_sheet[qr_sheet.columns[2]].iloc[i]]).any():
                    malha = malha[malha[malha.columns[1]] == qr_sheet[qr_sheet.columns[2]].iloc[i]]
                    lin = malha[malha.columns[key[1]]].index[-1] + 2 + plin
                else:
                    lin = malha[malha.columns[key[1]]].index[-1] + 3 + plin
                    pyxl_sheet.insert_rows(lin)
                    plin+=1

            else:
                lin = malha[malha.columns[key[1]]].index[-1] + 2 + plin
        elif rev != 0 and new_temp == False:
            #Sequência nova.
            malha = pd_sheet[pd_sheet[pd_sheet.columns[key[1]]] < qr_sheet[key[0]].iloc[i]]
            if malha.empty:
                lin = lini+plin
            else:
                lin = malha[malha.columns[key[1]]].index[-1] + 3 + plin
            if tipo_lista == "Lista Instrumentos" and isnull(qr_sheet[qr_sheet.columns[4]].iloc[i]) == True:
                pyxl_sheet.insert_rows(lin, 2)
                plin+=2
                if lin != lini:
                    lin+=1
                else:
                    for j in range(1, pyxl_sheet.max_column+1):
                        pyxl_sheet.cell(row=lin+1,column=j).fill = PatternFill(start_color="FFFFFFFF",end_color="FFFFFFFF",fill_type='solid')
                    
            else:
                pyxl_sheet.insert_rows(lin)
                plin+=1
        else:
            lin+=1
        new_rev = False
        for j in range(1, qr_sheet.shape[1]):
            col, j = cfind(j, tipo_lista)
            if col == 0:
                break
            
            valor = qr_sheet[qr_sheet.columns[col-1]].iloc[i]
            if valor == "1" and tipo_lista == "Lista Instrumentos":
                valor = "X"
            elif type(valor) == str and tipo_lista == "Lista de Linhas":
                if "No" in valor:
                    valor = "N"
                elif "Yes" in valor:
                    valor = "S"
            elif isnull(valor) and tipo_lista != "Lista Instrumentos":
                valor = "-"
            old_value = pyxl_sheet.cell(row=lin, column=j).value
            print(old_value, valor)
            if verificar_valores(old_value, valor) and not new_rev and j > 1:
                new_rev = True
            #pyxl_sheet.cell(row=lin, column=j).value = valor
        if new_rev:
            pyxl_sheet.cell(row=lin, column=j).value = rev
        
    #Formatação
    for i in range(12, pyxl_sheet.max_row+1):
        for j in range(1, pyxl_sheet.max_column+1):
            if pyxl_sheet.cell(row=i, column=j).font.strike:
                pyxl_sheet.cell(row=i,column=j).font = Font(name="Tahoma", strikethrough=True)
            else:
                pyxl_sheet.cell(row=i,column=j).font = Font(name="Tahoma")
            pyxl_sheet.cell(row=i,column=j).alignment = Alignment(horizontal="center", vertical="center")
            if tipo_lista == "Lista Instrumentos":
                pyxl_sheet.cell(row=i,column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                max_width = len(str(pyxl_sheet.cell(row=i, column=j).value))
                if max_width > int(pyxl_sheet.column_dimensions["D"].width) and j == 4:
                    pyxl_sheet.column_dimensions["D"].width = max_width+4
                if max_width > int(pyxl_sheet.column_dimensions["E"].width) and j == 5:
                    pyxl_sheet.column_dimensions["E"].width = max_width+4
                if max_width > int(pyxl_sheet.column_dimensions["G"].width) and j == 7:
                    pyxl_sheet.column_dimensions["G"].width = max_width+4
                if max_width > int(pyxl_sheet.column_dimensions["H"].width) and j == 8:
                    pyxl_sheet.column_dimensions["H"].width = max_width+4
    
            elif tipo_lista == "Lista de Linhas":
                pyxl_sheet.cell(row=i,column=j).border = Border(top=Side(style="hair"), left=Side(style="hair"), right=Side(style="hair"), bottom=Side(style="hair"))
                if j == 1:
                    pyxl_sheet.cell(row=i,column=j).value = i - 11
                if j == 2:
                    pyxl_sheet.merge_cells("B"+str(i)+":C"+str(i))
                if j == 17:
                    pyxl_sheet.merge_cells("Q"+str(i)+":R"+str(i))
            
            elif tipo_lista == "Lista Valv. Manuais":
                pyxl_sheet.cell(row=i,column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                if j == 1:
                    pyxl_sheet.cell(row=i,column=j).value = i - 11

    #Refaz a tabela de sinais para lista de instrumentos
    if tipo_lista == "Lista Instrumentos":
        lin = pyxl_sheet.max_row        
        sinais = DataFrame({})
        for i in range(pd_sheet.shape[0]):
            if qr_sheet[qr_sheet.columns[3]].isin([pd_sheet[pd_sheet.columns[2]].iloc[i]]).any() == False:
                sinais = sinais.append(pd_sheet.loc[[i]])
        pyxl_sheet.cell(row=lin+2,column=10).value = "SINAIS FÍSICOS - (SDCD)"
        pyxl_sheet.cell(row=lin+3,column=10).value = "AI2 (2 fios)"
        pyxl_sheet.cell(row=lin+3,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[10]]=='1'].shape[0] + sinais[sinais[sinais.columns[9]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+4,column=10).value = "AI4 (4 fios)"
        pyxl_sheet.cell(row=lin+4,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[11]]=='1'].shape[0] + sinais[sinais[sinais.columns[10]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+5,column=10).value = "A0"
        pyxl_sheet.cell(row=lin+5,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[12]]=='1'].shape[0] + sinais[sinais[sinais.columns[11]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+6,column=10).value = "DI"
        pyxl_sheet.cell(row=lin+6,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[13]]=='1'].shape[0] + sinais[sinais[sinais.columns[12]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+7,column=10).value = "D0"
        pyxl_sheet.cell(row=lin+7,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[14]]=='1'].shape[0] + sinais[sinais[sinais.columns[13]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+9,column=10).value = "SINAIS REDE - (PROFIBUS DP)"
        pyxl_sheet.cell(row=lin+10,column=10).value = "AI"
        pyxl_sheet.cell(row=lin+10,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[15]]=='1'].shape[0] + sinais[sinais[sinais.columns[14]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+11,column=10).value = "A0"
        pyxl_sheet.cell(row=lin+11,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[16]]=='1'].shape[0] + sinais[sinais[sinais.columns[15]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+12,column=10).value = "DI"
        pyxl_sheet.cell(row=lin+12,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[17]]=='1'].shape[0] + sinais[sinais[sinais.columns[16]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+13,column=10).value = "D0"
        pyxl_sheet.cell(row=lin+13,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[18]]=='1'].shape[0] + sinais[sinais[sinais.columns[17]]=='X'].shape[0]
    
        for b in range(2,14):
            if b != 8:
                pyxl_sheet.cell(row=lin+b,column=10).font = Font(name="Tahoma",bold=True)
                pyxl_sheet.cell(row=lin+b,column=17).font = Font(name="Tahoma",bold=True)
                pyxl_sheet.cell(row=lin+b,column=10).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
                pyxl_sheet.cell(row=lin+b,column=17).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))

            if b == 2 or b == 9:
                pyxl_sheet.merge_cells("J"+str(lin+b)+":R"+str(lin+b))
            else:
                pyxl_sheet.merge_cells("J"+str(lin+b)+":P"+str(lin+b))
                pyxl_sheet.merge_cells("Q"+str(lin+b)+":R"+str(lin+b))
                pyxl_sheet.cell(row=lin+b,column=17).alignment = Alignment(horizontal="center", vertical="center")
        lin+=14
                    
    pyxl_sheet.print_area = "A1:"+get_column_letter(pyxl_sheet.max_column)+str(lin)    
    return pyxl_wb, pd_wb, new_temp
