# -*- coding: utf-8 -*-
"""
Created on Thu Jul 18 17:17:32 2019

@author: luiz.rocha
"""
from pandas import read_excel, ExcelFile, isnull, DataFrame
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side, Font, PatternFill
from openpyxl.utils import get_column_letter
from os import path as ospath
from celery import shared_task
from celery_progress.backend import ProgressRecorder

from .a1ferramentas_a1rev import verificar_valores, revisar_excel, create_path, zip_path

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


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def gerar_lista(self, lista, query, tipo_lista, rev):
    """
    Recebe em:
        - lista = arquivo da lista/template;
        - query = arquivo da query;
        - tipo_lista = string com o tipo de lista.
        - rev = revisão atual.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """
    progress_recorder = ProgressRecorder(self)
    progress_recorder.set_progress(0, 3, 'Carregando documentos')
    try:
        pyxl_wb = load_workbook(lista)
        pd_wb = ExcelFile(lista)
    except:
        raise Exception("Selecione um arquivo da lista revisada ou template com a extensão .xlsx")
    try:
        qr_sheet = read_excel(query,sheet_name="Query", skiprows=1)
    except:
        raise Exception("Selecione um arquivo que possua a planilha Query")
    #key["Coluna na query", "Coluna na lista", "quantidade de colunas da query"], valor inicial é 0.
    if tipo_lista == "Lista Instrumentos":
        key = (qr_sheet.columns[3],2, 44)
        key1, key2 = "C", "B"
    elif tipo_lista == "Lista de Linhas":
        key = (qr_sheet.columns[6], 6, 27)
        key1, key2 = "G", None
    elif tipo_lista == "Lista Valv. Manuais":
        key = (qr_sheet.columns[3], 1, 18)
        key1, key2 = "B", None
    elif tipo_lista not in pyxl_wb.sheetnames:
        raise Exception(f"A lista/template não tem a planilha {tipo_lista}")
    else:
        raise Exception("Selecione um tipo de lista!")

    if qr_sheet.shape[1] != key[2]:
        raise Exception(f"A query não tem {key[2]} colunas para ser do tipo {tipo_lista}")
    progress_recorder.set_progress(1, 3, 'Atualizando o documento')
    #Converte a chave primaria para string para que evitar erros na comparação.
    pyxl_sheet = pyxl_wb[tipo_lista]
    pd_sheet = pd_wb.parse(sheet_name=tipo_lista)
    pd_sheet[pd_sheet.columns[key[1]]] = pd_sheet[pd_sheet.columns[key[1]]].astype(str)
    qr_sheet[key[0]] = qr_sheet[key[0]].astype(str)
    #qr_sheet.sort_values(by=[key[0]], inplace=True)
    #qr_sheet.reset_index(drop=True, inplace=True)
    lin=11
    lini=12
    new_temp = False
    if tipo_lista == "Lista Instrumentos":
        lin+=1
        lini=14
        if pyxl_sheet.cell(row=14, column=1).value == None:
            #Caso especial quando a revisão está certificada.
            new_temp = True
        #Verifica se tem a tabela de sinais e desfaz a mescla.
        if pd_sheet[pd_sheet.columns[9]].isin(["SINAIS FÍSICOS - (SDCD)"]).any():
            dlin = pd_sheet[pd_sheet[pd_sheet.columns[9]]=="SINAIS FÍSICOS - (SDCD)"].index[0]
            for b in range(2,14):
                if b != 8:
                    if b == 2 or b == 9:
                        pyxl_sheet.unmerge_cells("J"+str(dlin+b)+":R"+str(dlin+b))
                    else:
                        pyxl_sheet.unmerge_cells("J"+str(dlin+b)+":P"+str(dlin+b))
                        pyxl_sheet.unmerge_cells("Q"+str(dlin+b)+":R"+str(dlin+b))
    pyxl_sheet.delete_rows(lini, pd_sheet.shape[0])#Refaz a lista.
    for i in range(0, qr_sheet.shape[0]):
        if isnull(qr_sheet[qr_sheet.columns[0]].iloc[i]):
            break
        if isnull(qr_sheet[qr_sheet.columns[4]].iloc[i]):
            #Caso que acontece na lista de instrumentos em que uma linha deve ser pulada.
            lin += 1
            for j in range(1, pyxl_sheet.max_column+1):
                pyxl_sheet.cell(row=lin+1,column=j).fill = PatternFill(start_color="B4B4B4",end_color="B4B4B4",fill_type='solid')
        #Verifica se a sequência da query está na lista e separa a sequência por malha.
        malha = DataFrame({})
        if pd_sheet[pd_sheet.columns[key[1]]].isin([qr_sheet[key[0]].iloc[i]]).any():
            malha = pd_sheet[pd_sheet[pd_sheet.columns[key[1]]] == qr_sheet[key[0]].iloc[i]]
            #Verifica se é lista de Instrumentos.
            if tipo_lista == "Lista Instrumentos":
                #Verifica se a malha está no lista.
                if malha[malha.columns[1]].isin([qr_sheet[qr_sheet.columns[2]].iloc[i]]).any():
                    malha = malha[malha[malha.columns[1]] == qr_sheet[qr_sheet.columns[2]].iloc[i]]
        lin+=1
        new_rev = False
        for j in range(1, qr_sheet.shape[1]):
            col, j = cfind(j, tipo_lista)
            if col == 0:
                break            
            valor = qr_sheet[qr_sheet.columns[col-1]].iloc[i]
            if valor == 1 and tipo_lista == "Lista Instrumentos":
                valor = "X"
            elif type(valor) == str and tipo_lista == "Lista de Linhas":
                if "No" in valor:
                    valor = "N"
                elif "Yes" in valor:
                    valor = "S"
            elif isnull(valor):
                valor = "-"
            if malha.empty:
                old_value = ""
            else:
                old_value = malha[malha.columns[j-1]].iloc[0]
            if verificar_valores(old_value, valor) and not new_rev and j > 1:
                new_rev = True
            pyxl_sheet.cell(row=lin, column=j).value = valor
        #Atualiza a revisão caso exista mudanças.
        if new_rev:
            pyxl_sheet.cell(row=lin, column=j).value = rev
        else:
            pyxl_sheet.cell(row=lin, column=j).value = malha[malha.columns[j-1]].iloc[0]           
    #Formatação
    for i in range(12, pyxl_sheet.max_row+1):
        for j in range(1, pyxl_sheet.max_column+1):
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
        pyxl_sheet.cell(row=lin+3,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[10]]==1].shape[0] + sinais[sinais[sinais.columns[9]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+4,column=10).value = "AI4 (4 fios)"
        pyxl_sheet.cell(row=lin+4,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[11]]==1].shape[0] + sinais[sinais[sinais.columns[10]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+5,column=10).value = "A0"
        pyxl_sheet.cell(row=lin+5,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[12]]==1].shape[0] + sinais[sinais[sinais.columns[11]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+6,column=10).value = "DI"
        pyxl_sheet.cell(row=lin+6,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[13]]==1].shape[0] + sinais[sinais[sinais.columns[12]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+7,column=10).value = "D0"
        pyxl_sheet.cell(row=lin+7,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[14]]==1].shape[0] + sinais[sinais[sinais.columns[13]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+9,column=10).value = "SINAIS REDE - (PROFIBUS DP)"
        pyxl_sheet.cell(row=lin+10,column=10).value = "AI"
        pyxl_sheet.cell(row=lin+10,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[15]]==1].shape[0] + sinais[sinais[sinais.columns[14]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+11,column=10).value = "A0"
        pyxl_sheet.cell(row=lin+11,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[16]]==1].shape[0] + sinais[sinais[sinais.columns[15]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+12,column=10).value = "DI"
        pyxl_sheet.cell(row=lin+12,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[17]]==1].shape[0] + sinais[sinais[sinais.columns[16]]=='X'].shape[0]
        pyxl_sheet.cell(row=lin+13,column=10).value = "D0"
        pyxl_sheet.cell(row=lin+13,column=17).value = qr_sheet[qr_sheet[qr_sheet.columns[18]]==1].shape[0] + sinais[sinais[sinais.columns[17]]=='X'].shape[0]
    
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
    progress_recorder.set_progress(2, 3, 'Revisando o documento')
    tmp = create_path()
    pyxl_sheet.print_area = "A1:"+get_column_letter(pyxl_sheet.max_column)+str(lin)
    
    new_sheet = DataFrame(pyxl_sheet.values)
    pd_sheet[pd_sheet[pd_sheet.columns[6]]=='6085']
    
    
    pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, rev, new_template=new_temp, linha_inicial=lini)
    new_template = ospath.join(tmp, 'revisado-' + ospath.basename(lista))
    pyxl_wb.save(new_template)
    zip_file = zip_path(tmp)
    progress_recorder.set_progress(3, 3, 'Revisando o documento')
    return zip_file
