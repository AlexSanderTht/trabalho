# -*- coding: utf-8 -*-
"""
Created on Tue Sep 24 15:51:23 2019

@author: luiz.rocha
"""

# -*- coding: utf-8 -*-
"""
Created on Tue Jul  9 16:06:49 2019

@author: luiz.rocha
"""
from os import listdir, getcwd, remove
from numpy import dtype, vstack, array, delete, sort, size
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side
from pandas import ExcelFile
from tkinter import messagebox

from a1ferramentas_a1tip import arredondar, db_mat


def soma_mat(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em txt, 
    após retorna um array com os materiais somados.
    """
    data_type = dtype([("CODA1","<U12"),("QUANT", float),("TAG","<U15"),
                       ("UNID", "<U4"),("DESC", f"<U{2**16}"),("DIM","<U30"),
                       ("FAM","<U15"),("PESO", float)])
    value = [("",0.0,"","","","","",0.0)]
    mat = array(value, dtype=data_type) 
    pos = 0 
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        #print("Falha em carregar a pasta!")
        return    
    for arq in list_dir:
        if "~$" not in arq:
            file = loc_arq+"/"+arq
            index_arq = list_dir.index(arq)+1
            len_dir = len(list_dir)
            label = kwargs.get("label")
            if label:
                label.place(width=int(350*index_arq/len_dir)+40)
                label.configure(text=str(index_arq)+"/"+str(len_dir))
                label.update()
            if ".xsr" in file:
                try:
                    arq_rows = open(file).readlines()
                except:
                    messagebox.showinfo("Aviso", f"Arquivo {file} não pode ser lido!")
                    #print("Versão do arquivo não é suportada pela versão do AutoCAD que está ativa!")
                    return
                rows = [[y for y in x.split(" ") if y != ""] for x in arq_rows]
                for values in rows:
                    key = db_mat(values[1], file)
                    if not key:
                        return
                    if values[1] not in mat["CODA1"]:#Caso novo CODA1.
                        newrow =  [(values[1], values[2], values[0], key[4], key[2], key[6], key[10], key[7])]
                        newrow = array(newrow, dtype=data_type) 
                        mat = vstack((mat,newrow))
                    
                    else:
                        pos = list(mat["CODA1"]).index(values[1])
                        mat["QUANT"][pos] += values[2]
                                  
    mat = delete(mat, (0), axis=0)
    mat = sort(mat, order="CODA1",axis=0)
    return mat


def imprimir_mat(template, array, ext1, ext2, rev):
    """
    Recebe os valores em:
        - template = local do arquivo que será usado como referência;
        - array = array do numpy com a lista de típicos somados;
        - ext1 = True se precisar de SAP;
        - ext2 = True se precisar de REF,FAB;
        - rev = Número da revisão.
    ao final retorna um workbook do openpyxl e um dataframe do pandas.
    """
    
    title_list = {"JA": ["ATERRAMENTO E ACESSÓRIOS"], "JC": ["CABOS"], "JD": ["DUTOS-ELETROCALHAS E ACESSÓRIOS"],
                  "JE": ["ELETRODUTOS E ACESSÓRIOS"], "JI": ["ILUMINAÇÃO E ACESSÓRIOS"], "JL": ["LEITOS E ACESSÓRIOS"], 
                  "JM": ["MANGUEIRAS"], "JP": ["PERFILADO E ACESSÓRIOS"], "JS": ["SECC-BOTOEIRAS E ACESSÓRIOS"], 
                  "JT": ["TERMINAIS"], "JB": ["PAINÉIS E ACESSÓRIOS"], "MP": ["PERFIS E ELEMENTOS DE FIXAÇÃO"], "OU": ["OUTROS"]}
    
    new_list = {array["CODA1"].item(i)[:2] for i in range(len(array["CODA1"]))}
    new_list.discard("KW")
    
    if template == "":
        template = f"{getcwd()}/TEM-011_MTO-SUP-SEC.xlsx"
    
    try:
        pyxl_wb = load_workbook(template)
        pyxl_wb.save(template.replace(".xlsx", "_bk.xlsx"))
        pyxl_wb.close()
        excel = Dispatch("Excel.Application")
        wb = excel.Workbooks.open(template.replace(".xlsx", "_bk.xlsx"))
        name_list = [sheet.Name for sheet in wb.Worksheets]
        sheet = wb.Worksheets[1]
        for key in title_list:
            title = title_list[key][0]
            if title not in name_list and key in new_list:
                sheet.Copy(Before=wb.Worksheets[1])
                wb.Worksheets[1].Name = key
        wb.Save()
        wb.Close()
    except:
         messagebox.showinfo("Aviso", "Não foi possível cria o template, feche o arquivo e tente novamente!")
         return None, None, None
    
    try:
        pyxl_wb = load_workbook(template.replace(".xlsx", "_bk.xlsx"))
        pd_wb = ExcelFile(template.replace(".xlsx", "_bk.xlsx"))
        remove(template.replace(".xlsx", "_bk.xlsx"))
    except:
        messagebox.showinfo("Aviso", "Arquivo selecionado deve ser do tipo .xlsx")
        #print("Arquivo selecionado deve ser do tipo .xlsx")
        return None, None, None
    
    if rev == 0:
        rev_column = 6
    elif rev == 1:
        rev_column = 8
    elif rev == 2:
        rev_column = 9
    elif rev == 3:
        rev_column = 10
    elif rev == 4:
        rev_column = 12
    
    for i in range(size(array,0)):
        #Verifica a família do típico e criar uma nova planilha caso ela não exista.
        if "JA" in array["CODA1"].item(i):
            title, key = title_list.get("JA")[0], "JA"
        elif "JC" in array["CODA1"].item(i) or "KW" in array["CODA1"].item(i):
            title, key = title_list.get("JC")[0], "JC"
        elif "JD" in array["CODA1"].item(i):
            title, key = title_list.get("JD")[0], "JD"
        elif "JE" in array["CODA1"].item(i):
            title, key = title_list.get("JE")[0], "JE"
        elif "JI" in array["CODA1"].item(i):
            title, key = title_list.get("JI")[0], "JI"
        elif "JL" in array["CODA1"].item(i):
            title, key = title_list.get("JL")[0], "JL"
        elif "JM" in array["CODA1"].item(i):
            title, key = title_list.get("JM")[0], "JM"
        elif "JP" in array["CODA1"].item(i):
            title, key = title_list.get("JP")[0], "JP"
        elif "JS" in array["CODA1"].item(i):
            title, key = title_list.get("JS")[0], "JS"
        elif "JT" in array["CODA1"].item(i):
            title, key = title_list.get("JT")[0], "JT"
        elif "JB" in array["CODA1"].item(i):
            title, key = title_list.get("JB")[0], "JB"
        elif "M" in array["CODA1"].item(i):
            title, key = title_list.get("MP")[0], "MP"
        else:
            title, key = title_list.get("OU")[0], "OU"
        
        #Verifica se a planilha existe, se não cria nova planilha.
        if title in pyxl_wb.sheetnames:
            pyxl_sheet = pyxl_wb[title]
        else:
            pyxl_sheet = pyxl_wb[key]
            pyxl_sheet.title = title
            pyxl_sheet.delete_rows(10, pyxl_sheet.max_row)
            pyxl_sheet.cell(row=5, column=3).value = title
            pyxl_sheet.print_options.horizontalCentered = True
            pyxl_sheet.print_title_rows = "1:9"
            pyxl_sheet.page_setup.orientation = pyxl_sheet.ORIENTATION_LANDSCAPE
            pyxl_sheet.page_setup.paperSize = pyxl_sheet.PAPERSIZE_A4
            pyxl_sheet.page_margins.__init__(left=0.23,right=0.19,top=0.19,bottom=0.58,header=0.19,footer=0.38)#Pixels
            for j in range(1,14):
                pyxl_sheet.cell(row=9,column=j).border = Border(left=Side(style="medium"), right=Side(style="medium"), bottom=Side(style="medium"))
    
        #Verificar se a planilha existe, se não utiliza a primeira planilha.
        if title in pd_wb.sheet_names:
            pd_sheet = pd_wb.parse(sheet_name=title)
        else:
            pd_sheet = pd_wb.parse(sheet_name=pyxl_wb.sheetnames[0])
        
        #Soma os típicos separados por famílias, típicos novos são adicionados ao final da lista.
        if pd_sheet[pd_sheet.columns[1]].isin([array["CODA1"].item(i)]).any():
            loc = pd_sheet[pd_sheet[pd_sheet.columns[1]]==array["CODA1"].item(i)].index[0]+2
            pyxl_sheet.cell(row=loc,column=rev_column).value = array["QUANT"].item(i)
            pyxl_sheet.cell(row=loc,column=13).value += array["QUANT"].item(i)
        else:
            loc = pyxl_sheet.max_row+1
            pyxl_sheet.cell(row=loc,column=1).value = loc - 9
            pyxl_sheet.cell(row=loc,column=2).value = array["CODA1"].item(i)
            if ext1:
                pyxl_sheet.cell(row=loc,column=3).value = array["EXT1"].item(i)
            
            if ext2:
                pyxl_sheet.cell(row=loc,column=4).value = array["DESC"].item(i)+" -"+array["EXT2"].item(i)
            else:
                pyxl_sheet.cell(row=loc,column=4).value = array["DESC"].item(i)
            
            pyxl_sheet.cell(row=loc,column=5).value = array["UNID"].item(i)
            pyxl_sheet.cell(row=loc,column=rev_column).value = array["QUANT"].item(i)
            pyxl_sheet.cell(row=loc,column=13).value = array["QUANT"].item(i)
            
        #Formatação da tabela.
        pyxl_sheet.cell(row=9, column=rev_column).value = strftime("%d/%m/%y")
        pyxl_sheet.print_area = "A1:M"+str(pyxl_sheet.max_row)
        for j in range(1,14):
            pyxl_sheet.cell(row=loc, column=j).border = Border(top=Side(style="thin"), left=Side(style="thin"), right=Side(style="thin"), bottom=Side(style="thin"))
            if j==6:
                pyxl_sheet.merge_cells("F"+str(loc)+":G"+str(loc))
            if j==10:
                pyxl_sheet.merge_cells("J"+str(loc)+":K"+str(loc))
            if j == 4:
                pyxl_sheet.cell(row=loc, column=j).alignment = Alignment(horizontal="left", vertical="center", wrapText=True)
            else:
                pyxl_sheet.cell(row=loc,column=j).alignment = Alignment(horizontal="center", vertical="center")
    
    if "Lista Materiais" in pyxl_wb.sheetnames:
        pyxl_wb.remove(pyxl_wb["Lista Materiais"])        
    
    return pyxl_wb, pd_wb, template
