# -*- coding: utf-8 -*-
"""
Created on Thu Jul 11 16:07:08 2019

@author: luiz.rocha
"""
from openpyxl.utils import column_index_from_string as cifs, get_column_letter as gcl
from openpyxl.styles import PatternFill, Font
from tkinter import messagebox
from pandas import ExcelFile, DataFrame, isnull
from openpyxl import load_workbook
from copy import copy
from win32com.client import Dispatch
#from PIL import Image, ImageTk
#from numpy import zeros
from tkinter import Label


def progress_bar(label=None, size=1, text=''):
    """
    Cria a barra de progresso com o preenchimento por imagem.
    """
    if size < 1:
        size=1
    #Verifica se é um label para ser usado como barra de progresso.
    if type(label) == type(Label()):
        progress = True
        #width = label.winfo_width()
        #height = label.winfo_height()
        #img = zeros((height, width, 3)).astype("uint8")
    else:
        progress = False
    for count in range(size+1):
        stats = count/size
        #ind = int(stats*width)+1
        label_text = f'{text}\nStatus: {int(100*stats)}%'
        if progress:
            """
            img[:,:ind,0] = 245#R
            img[:,:ind,1] = 140#G
            img[:,:ind,2] = 50#B
            img[:,ind:,0] = 255#R
            img[:,ind:,1] = 255#G
            img[:,ind:,2] = 255#B
            img2 = Image.fromarray(img)
            photo = ImageTk.PhotoImage(img2)
            """
            label.configure(text=label_text)#, image=photo)
            yield label.update()
        else:
            print(label_text)
            yield None


def fc_extrato(template):
    """
    Recebe um template com fc e extrato, 
    retorna extrato pelo pandas e fc pelo openpyxl.
    """
    if template == "":
        messagebox.showinfo("Aviso", "Arquivo está faltando!")
        return None, None
    pyxl_wb, pd_wb = load_workbook(template), ExcelFile(template)
    for title in pyxl_wb.sheetnames:
        if "FC" in title:
            pyxl_sheet = pyxl_wb[title]
            pyxl_sheet.insert_cols(2, 1)
    return pyxl_wb, pd_wb      


def remove_dup_str(remove_list, text):
    """
    Função para remover substrings de uma string apartir de uma lista com as substrings que devem ser removidas.
    """
    for remove_str in remove_list:
        if text.count(remove_str) > 1:
            text = text.replace(remove_str, "", 1)
    return text


def verifica_valor(valor, tipo):
    """
    Verifica se o valor é float ou string sem numeros, 
    retorna o valor verificado se estiver tudo certo,
    se não retorna o próprio valor.
    """
    try:
        valor = tipo(valor)
    except:
        valor = str(valor)
    
    if type(valor) == str:
        if not valor.isalpha():
            #String com número.
            try:
                if tipo != str:
                    valor = float(valor.replace(",","."))
                    if tipo == int:
                        valor = int(valor)
            except:
                return valor
        elif valor == 'None' or valor == "nan":
            valor = None
    
    return valor


def verificar_valores(valor1, valor2):
    """
    Verifica se dois valores são diferentes utilizando a
    função verifica_valor().
    retorna True quando os valores são diferentes
    """
    if isnull(valor1):
        valor1 = None
    
    if isnull(valor2):
        valor2 = None
    if valor1 == None and valor2 == None:
        return False
    if valor1 != None and valor2 == None:
        return True
    elif valor2 != None and valor1 == None:
        return True

    if valor1 == None and valor2 == None:
        return False
    if valor1 != None and valor2 == None:
        return True
    elif valor2 != None and valor1 == None:
        return True

    valor1 = verifica_valor(valor1, float)
    valor2 = verifica_valor(valor2, float)
    if type(valor1) != float or type(valor2) != float:
        valor1 = verifica_valor(valor1, str)
        valor2 = verifica_valor(valor2, str)

    if type(valor1) == float and type(valor2) == float:
        if valor1 != valor2:
            return True
    elif type(valor1) == str and type(valor2) == str:
        if valor1.replace(" ", "") != valor2.replace(" ", ""):
            return True
    elif type(valor1) != type(valor2):
        return False
    
    return False

def carregar_excel(file1, file2):
    """
    Carrega os arquivos de revisão.
    """
    try:
        pd_wb = ExcelFile(file1)
    except:
        raise Exception('Arquivo de revisão anterior deve ter a extensão .xlsx')
    try:
        pyxl_wb = load_workbook(file2)
    except:
        raise Exception('Arquivo de revisão atual deve ter a extensão .xlsx')
    return pyxl_wb, pd_wb


def revisar_excel(pyxl_wb, pd_wb, key1, key2, rev, **kwargs):
    """
    Recebe os valores em:
        - pyxl_wb = workbook do openpyxl (n+1);
        - pd_wb = workbook do pandas (n);
        - key1 = coluna principal;
        - key2 = coluna seundária;
        - rev = revisão atual;
        **kwargs
        - new_template = caso especial de revisão certificada.
    ao final retorna um workbook do openpyxl.
    """
    if not key1:
        messagebox.showinfo("Aviso", "Chave 1 está faltando!")
        return
    if not key2:
        key2 = key1
    
    key1 = verifica_valor(key1, str)
    if key1 == None:
        messagebox.showinfo("Aviso", "Chave 1 deve ser uma letra!")
        return
    key2 = verifica_valor(key2, str)
    if key2 == None:
        messagebox.showinfo("Aviso", "Chave 2 deve ser uma letra!")
        return
    
    try:
        rev = int(rev)
    except:
        messagebox.showinfo("Aviso", "Revisão deve ser um valor inteiro!")
        return
    key1 = cifs(key1)
    key2 = cifs(key2)
    new_template = kwargs.get("new_template")
    lini = kwargs.get("linha_inicial")
    dict_keys = kwargs.get("dict_keys")
    sequential = kwargs.get("seq")
    tipo_lista = kwargs.get("tipo_lista")
    title_list = kwargs.get("title_list")
    eng = kwargs.get("eng")    
    if title_list:
        ignore_title = [x for x in pyxl_wb.sheetnames if x not in title_list]
    else:
        if tipo_lista != 'controladoria':
            title_list = pyxl_wb.sheetnames
            ignore_title = ["CAPA", "LEGEND1", "MODELO DE PREENCHIMENTO", "COVER"]
        else:
            ignore_title = pyxl_wb.sheetnames
            ignore_title.remove("FC")  
    if not lini:
        lini=1
    if not sequential:
        #Verifica se o arquivo atual tem todas as planilhas da revisão anterior.
        for title in pd_wb.sheet_names:
            if title not in pyxl_wb.sheetnames:
                messagebox.showinfo("Aviso", f"A planilha {title} está faltando no documento da revisão atual!")
                return
    #print(title_list)
    ignore_index = ['mat_sec', 'lst_sec', 'lst_pri', 'lst_iso']
    for title in pyxl_wb.sheetnames:
        if title not in ignore_title:
            #print(title)
            if tipo_lista == "controladoria":
                pd_title = 'Extrato'
            else:
                if sequential:
                    ind = pyxl_wb.sheetnames.index(title)
                    pd_title = pd_wb.sheet_names[ind]
                else:
                    if title in pd_wb.sheet_names:
                        pd_title = title
                    else:
                        pd_title = pyxl_wb.sheetnames[0]
            pd_sheet = pd_wb.parse(sheet_name=pd_title, skiprows=lini-1, header=None)#Revisão anterior.
            if not pd_sheet.empty:
                if dict_keys:
                    ind = title_list.index(title)
                    key1, key2 = dict_keys[ind][0], dict_keys[ind][1]
                pd_sheet.dropna(axis=1, how="all", inplace=True)
                pyxl_sheet = pyxl_wb[title]
                pyxl_sheet.sheet_view.view ="pageBreakPreview"
                if rev !=0 and new_template != True:
                    del_list = []
                    if key1-1 in pd_sheet.columns:
                        pd_sheet[key1-1] = pd_sheet[key1-1].astype(str)
                        pd_sheet[key2-1] = pd_sheet[key2-1].astype(str)
                        for m in range(lini, pyxl_sheet.max_row+1):
                            #Separa por área e depois verifica se a sequência está na área.
                            #Converte as colunas chaves e os valores de comparação para string.
                            #verificar se tem repetição na coluna no caso de key1=key2
                            area = pd_sheet[pd_sheet[key1-1]==str(pyxl_sheet.cell(row=m, column=key1).value)]
                            new_row = None
                            #pd_sheet[pd_sheet[column]==value] Separa a parte dos dados em quem o valor na coluna é o mesmo do valor informado.
                            if area[key2-1].isin([str(pyxl_sheet.cell(row=m, column=key2).value)]).any() == False and pyxl_sheet.cell(row=m, column=key2).value != None:
                                new_row = True
                            elif pyxl_sheet.cell(row=m, column=key2).value != None:
                                new_row = False
                                loc = area[area[key2-1]==str(pyxl_sheet.cell(row=m, column=key2).value)].index[0]                   
                            for n in range(1, pyxl_sheet.max_column+1):
                                if (n-1) == pd_sheet.shape[1]:
                                    break
                                if new_row == True:
                                    #Pinta a linha inteira de amarelo (linha nova).
                                    pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFFFF00",end_color="FFFFFF00",fill_type='solid')
                                elif new_row == False:
                                    #Pinta o que mudou de amarelo (valor novo).
                                    #print(f"Rev(n+1) {len(pyxl_sheet.cell(row=m, column=4).value)} : Rev(n) {len(pd_sheet[pd_sheet.columns[3]].iloc[loc])}")
                                    if pyxl_sheet.cell(row=m,column=n).fill.fgColor.rgb == 'FFFFFF00':
                                        pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFFFFFF",end_color="FFFFFFFF",fill_type='solid')
                                    if verificar_valores(pyxl_sheet.cell(row=m,column=n).value, pd_sheet[n-1].iloc[loc]):
                                        paint_cell = True
                                    else:
                                        paint_cell = False
                                    if tipo_lista == 'lst_iso':
                                        if pyxl_sheet.cell(row=m,column=10).value == '-':
                                            #Se não houve alteração então não precisa pintar.
                                            paint_cell = False
                                        elif n==10 and verificar_valores(pyxl_sheet.cell(row=m,column=9).value, pd_sheet[8].iloc[loc]):
                                            #Se a coluna 9 mudou então a coluna 10 também é pintada.
                                            paint_cell = True
                                        elif n==10 and (pyxl_sheet.cell(row=m,column=10).value == 'COMPRA' or pyxl_sheet.cell(row=m,column=10).value == 'PURCHASE'):
                                            #Compra sempre pinta    
                                            paint_cell = True
                                    if paint_cell:
                                        pyxl_sheet.cell(row=m,column=n).fill = PatternFill(start_color="FFFFFF00",end_color="FFFFFF00",fill_type='solid')
                            if new_row == False:
                                del_list.append(loc)                
                    #Linhas apagadas devem ser tachadas e inseridas em sequênia.
                    row_height = pyxl_sheet.row_dimensions[lini].height
                    if del_list:
                        pd_sheet = pd_sheet.drop(index=del_list)
                    try:
                        pd_sheet.dropna(subset=[key1-1, key2-1], inplace=True)
                    except:
                        pass
                    pd_sheet.sort_values(by=[key1-1, key2-1], inplace=True)
                    pd_sheet.reset_index(inplace=True, drop=True)
                    new_sheet = DataFrame(pyxl_sheet.values)
                    #new_sheet.fillna(value=np.nan, inplace=True)
                    #new_sheet = new_sheet.dropna(subset=[key1-1, key2-1])
                    new_sheet[key1-1] = new_sheet[key1-1].astype(str)
                    new_sheet[key2-1] = new_sheet[key2-1].astype(str)
                    #new_sheet.sort_values(by=[key1-1, key2-1], inplace=True)
                    #new_sheet.reset_index(inplace=True, drop=True)
                    plin=0
                    for values in pd_sheet.values:
                        if values[key1-1] != "nan" and values[key2-1] != "nan":
                            by_index = True
                            if tipo_lista in ignore_index:
                                by_index = False
                            if by_index:
                                if new_sheet[key1-1].isin([values[key1-1]]).any():
                                    #Chave 1 com repetição de valores e chave 2 com valores em sequência.
                                    area = new_sheet[new_sheet[key1-1] == values[key1-1]]
                                    row = area[area[key2-1] < values[key2-1]]
                                    
                                else:
                                    #Chave 1 sem repetição de valores e com valores em sequência, chave 2 não informada.
                                    row = new_sheet[new_sheet[key1-1] < values[key1-1]]
                                if row.empty:
                                    row = new_sheet[new_sheet[key1-1] > values[key1-1]]
                                    if row.empty:
                                        m = pyxl_sheet.max_row+1
                                    else:
                                        m = row.index[0]+3+plin
                                else:
                                    m = row.index[-1]+2+plin
                                pyxl_sheet.insert_rows(m, 1)
                                plin+=1
                            else:
                                m = pyxl_sheet.max_row+1
                            #Texto e coluna da linha cancelada
                            if eng:
                                cancel_text = 'REMAINING/LEFTOVERS'
                            else:
                                cancel_text = 'SOBRA'
                            #Faz o balanço dos cancelados.
                            cancel_column = 0
                            if tipo_lista == 'mat_sec':
                                if title == title_list[0]:
                                    cancel_column = 9
                                    values[5] = max(values[5], values[6])
                                    values[6] = 0
                                    values[7] = -1*values[5]
                                elif title == title_list[1]:
                                    pass
                            elif tipo_lista == 'lst_pri':
                                if title == title_list[0]:
                                    cancel_column = 13
                                    values[9] = max(values[9], values[10])
                                    values[10] = 0
                                    values[11] = -1*values[9]
                                elif title == title_list[1]:
                                    old_value = 0
                                    for k in range(9, 29):
                                        qtd = 0
                                        if not isnull(values[k]):
                                             qtd = values[k]
                                        else:
                                            break
                                        old_value += qtd
                                    values[k] = -1*old_value
                            elif tipo_lista == 'lst_sec':
                                if title == title_list[0]:
                                    cancel_column = 13
                                    values[9] = 1
                                    values[10] = 0
                                    values[11] = -1
                                elif title == title_list[1]:
                                    cancel_column = len(values)
                                    if values[-3] == 1:
                                        values[-2] = -1
                                    else:
                                        values[-2] = 0
                                cancel_text = 'CANCELADO'
                            elif title == 'Lista Instrumentos':
                                cancel_column, cancel_text = 29, 'CANCELADA'
                            elif title == 'Lista de Linhas':
                                cancel_column, cancel_text = 17, 'CANCELADA'
                            elif title == 'Lista Valv. Manuais':
                                cancel_column, cancel_text = 13, 'CANCELADA'
                            #Formata as linhas canceladas.
                            n=1
                            pyxl_sheet.row_dimensions[pyxl_sheet.max_row].height = row_height
                            for value in values:
                                pyxl_sheet.cell(row=m, column=n).alignment = copy(pyxl_sheet.cell(row=m-1, column=n).alignment)
                                pyxl_sheet.cell(row=m, column=n).border =copy(pyxl_sheet.cell(row=m-1, column=n).border)
                                pyxl_sheet.cell(row=m, column=n).font = copy(pyxl_sheet.cell(row=m-1, column=n).font)
                                pyxl_sheet.cell(row=m, column=n).fill = PatternFill(start_color="FFFFFF00",end_color="FFFFFF00",fill_type='solid')
                                pyxl_sheet.cell(row=m, column=n).font = Font(strikethrough=True)
                                pyxl_sheet.cell(row=m, column=n).value = value
                                n+=1
                            if cancel_column:
                                pyxl_sheet.cell(row=m, column=cancel_column).value = cancel_text
                                pyxl_sheet.cell(row=m, column=cancel_column).font = Font(strikethrough=False)                   
            #pyxl_sheet.print_area = "A1:"+gcl(pyxl_sheet.max_column)+str(pyxl_sheet.max_row)
                                        
    return pyxl_wb

def rec_sheet(old_file, new_file):
    titles = ("CAPA", "LEGEND1", "MODELO DE PREENCHIMENTO", "COVER")
    excel1 = Dispatch("Excel.Application")
    excel2 = Dispatch("Excel.Application")
    wb_excel1 = excel1.Workbooks.open(old_file)
    wb_excel2 = excel2.Workbooks.open(new_file)
    #Apaga as abas na revisão atual.
    for title in [sheet.Name for sheet in wb_excel2.Worksheets]:
        if title in titles:
            sheet_template = wb_excel2.Worksheets(title)
            sheet_template.Delete()
    #Recupera as aba da revisão anterior.
    for title in [sheet.Name for sheet in wb_excel1.Worksheets]:
        if title in titles:
            sheet_template = wb_excel2.Worksheets(1)    
            sheet_file = wb_excel1.Worksheets(title)
            sheet_file.Copy(Before=sheet_template)
    wb_excel1.Save()
    wb_excel1.Close()
    wb_excel2.Save()
    wb_excel2.Close()
