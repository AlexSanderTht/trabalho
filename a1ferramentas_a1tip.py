# -*- coding: utf-8 -*-
"""
Created on Tue Jul  9 16:06:49 2019

@author: luiz.rocha
"""
from os import listdir, getcwd, remove
from win32com.client import Dispatch
from numpy import dtype, vstack, array, delete, sort, size
from pyodbc import connect
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side
from pandas import ExcelFile
from time import strftime, sleep
from tkinter import messagebox


def arredondar(qtd):
    """
    Arredonda se a primeira casa decimal for menor ou igual que 5.
    """
    try:
        float(qtd)
    except:
        return 0.0
    
    val1 = qtd
    val2 = int(qtd)
    dval = val1 - val2
    if round(dval,1) <= 0.5 and dval != 0:
        return val2+1
    else:
        return round(val1)


def db_mat(material_code, *args):
    """
    Recebe um CODA1 e retorna as informações do banco de dados.
    """
    #Verificação no banco de dados do A1Mat.
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    cursor.execute("select material_code from tb_material where material_code=?",material_code)
    if cursor.fetchone():
        #Seleciona tudo de tb_material e de tb_family
        cursor.execute("select * from tb_material inner join tb_family on  tb_material.family_id = tb_family.family_id where material_code=?",material_code)
        return cursor.fetchone()
    else:
        if args:
            #print(f"{material_code} não está cadastrado")
            messagebox.showinfo("Aviso", f"{material_code} não está cadastrado no banco de dados do A1Mat, verifique o arquivo {args}")
        return


def soma_tip(loc_arq, **kwargs):
    """
    Recebe um diretório contendo arquivos em dwg e xlsx, 
    após retorna um array com os típicos somados.
    """
    data_type = dtype([("CODA1","<U12"),("QUANT", float),("UNID", "<U4"),
                       ("DESC", f"<U{2**16}"),("EXT1","<U12"),("EXT2","<U12")])
    value = [("",0.0,"","","","")]
    mat = array(value, dtype=data_type) 
    pos = 0
    qtd_float = 0
    
    try:
        list_dir = listdir(loc_arq)
    except:
        messagebox.showinfo("Aviso", "Falha em carregar a pasta!")
        #print("Falha em carregar a pasta!")
        return
    
    for t in range(2):
        try:    
            acad = Dispatch("AutoCAD.Application")
        except:
            if t >=1:
                messagebox.showinfo("Aviso", "Falha na criação do AutoCAD.Application, execute o AutoCAD e tente novamente!")
                #print("Falha na criação do AutoCAD.Application, execute o AutoCAD e tente novamente!")
                return
            else:
                sleep(30)
    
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
            if ".dwg" in file:
                #Típicos dentro de arquivos do autocad.
                try:
                    acad.Documents.Open(file)
                except:
                    messagebox.showinfo("Aviso", f"Versão do arquivo {file} não é suportada pela versão do AutoCAD que está ativa!")
                    #print("Versão do arquivo não é suportada pela versão do AutoCAD que está ativa!")
                    return
                
                for entity in acad.ActiveDocument.ModelSpace:
                    name = entity.EntityName
                    if name == 'AcDbBlockReference':
                        HasAttributes = entity.HasAttributes
                        if HasAttributes:
                            for attrib in entity.GetAttributes():
                                #Se o CODA1 vir primeiro então atualiza a posição, se não atualiza a quantidade.
                                tag_str = attrib.TagString
                                if tag_str == "CODA1":
                                    coda1 = attrib.TextString
                                    coda1 = coda1.replace(" ", "")
                                    key = db_mat(coda1, file)
                                    if not key:
                                        #return
                                        pass
                                    if coda1 not in mat["CODA1"]:
                                        #Cria uma nova linha.
                                        newrow =  [(coda1, 0.0,key[4],key[2],key[11],key[12])]
                                        newrow = array(newrow, dtype=data_type) 
                                        mat = vstack((mat,newrow))
                                    
                                    #Posição no array
                                    pos = list(mat["CODA1"]).index(coda1)
                                    if qtd_float != 0:
                                        mat["QUANT"][pos] += qtd_float
                                if tag_str == "QUANT":
                                    qtd_str = attrib.TextString
                                    if ',' in qtd_str:
                                        qtd_str = qtd_str.replace(',','.',1)
                                        
                                    if qtd_str.replace('.','',1).replace('-','').isdigit():
                                        if pos != 0:
                                            mat["QUANT"][pos] += arredondar(float(qtd_str))
                                        else:
                                            qtd_float = arredondar(float(qtd_str))
                    pos, qtd_float = 0, 0
                acad.Documents.Close()
            
            elif ".xlsx" in file:
                #Típicos dentro de arquivos do excel.
                try:
                    wb = load_workbook(file)
                except:
                    messagebox.showinfo("Aviso", f"Não foi possível abrir o arquivo {file}!")
                    return
                if "Lista Materiais" in wb.sheetnames:
                    sheet = wb["Lista Materiais"]
                    for i in range(10,sheet.max_row+1):
                        key = db_mat(sheet.cell(row=i, column=2).value, file)
                        if not key:
                            return
                        if sheet.cell(row=i, column=2).value not in mat["CODA1"]:#Caso novo CODA1.
                            newrow =  [(sheet.cell(row=i, column=2).value, arredondar(sheet.cell(row=i, column=13).value), key[4], key[2], key[11], key[12])]
                            newrow = array(newrow, dtype=data_type) 
                            mat = vstack((mat,newrow))
                        
                        else:
                            pos = list(mat["CODA1"]).index(sheet(row=i, column=2).value)
                            mat["QUANT"][pos] += arredondar(sheet.cell(row=i, column=13).value)
                                  
    mat = delete(mat, (0), axis=0)
    mat = sort(mat, order="CODA1",axis=0)
    return mat


def imprimir_tip(template, array, ext1, ext2, rev):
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
        template = f"{getcwd()}/Template_LME.xlsx"
    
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
