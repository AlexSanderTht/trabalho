# -*- coding: utf-8 -*-
"""
Created on Fri Jul 12 14:22:29 2019

@author: luiz.rocha
"""
from pyodbc import connect
from openpyxl import load_workbook
from openpyxl.styles import Border, Alignment, Side
from numpy import dtype, vstack, array, delete, sort
from tkinter import messagebox
from os import getcwd

from a1ferramentas_a1tip import arredondar, db_mat
  

def db_puma(motor_id, cursor):
    """
    Recebe uma string com o motor_id e retorna as informações do banco de dados.
    """ 
    cursor.execute("""SELECT motor_cancel, gerar_cabo, det_tip_cd, motor_sinais, motor_acessorios 
                   FROM j_det_tipicos INNER JOIN (j_det_tipicos_os INNER JOIN j_motores ON j_det_tipicos_os.det_tip__os_id = j_motores.det_tip_id)
                   ON j_det_tipicos.det_tip_id = j_det_tipicos_os.det_tip_id
                   WHERE motor_id=?""", motor_id)
    key = cursor.fetchone()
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
        messagebox.showinfo("Aviso", "Relatório de cabos deve ter a extensão .xlsx e ter a planilha 'LOG-ROTA-CABOS'!")
        #print("Arquivo selecionado deve ser do tipo .xlsx")
        return
    
    con = connect("DRIVER={Microsoft Access Driver (*.mdb, *.accdb)};DBQ=P:\APL\ELETRICA\A1PRO\DB_PUMA\BD_A1PRO_PUMA.mdb;")
    cursor = con.cursor() 
    data_type = dtype([("dim","<U3"),("comp.destino", float),("qtd", float)])
    value = [("", 0.0,0.0)]
    cabos = array(value, dtype=data_type)     
    for i in range(2, pyxl_sheet.max_row+1):
        if "CNL:" not in str(pyxl_sheet.cell(row=i,column=1).value):
            motor_id = str(pyxl_sheet.cell(row=i,column=2).value)
            motor_id = "29785"
            det_tip_cd, motor_sinais, motor_acessorios = db_puma(motor_id, cursor)
            if det_tip_cd:
                if det_tip_cd[5] == ("8" or "9" or "0") or "-S" in det_tip_cd:#Se o documento são tiver -S então é um cabo de alimetnação.
                    qtd_acs = 0
                    qtd_sin = 0
                    for acs in motor_acessorios.split(","):
                        if int(acs) != 1 and acs != None:
                            qtd_acs+=1
                    for sin in motor_sinais.split(","):
                        if int(sin) != 1 and sin != None:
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
                    
                    #Dim não está na lista de materiais.
                    if dim not in cabos["dim"]:
                        #Cria uma nova linha.
                        newrow =  [(dim,pyxl_sheet.cell(row=i,column=19).value*coef,coef)]
                        newrow = array(newrow, dtype=data_type)
                        cabos = vstack((cabos,newrow))
                    else:
                        pos = list(cabos["dim"]).index(dim)
                        cabos["comp.destino"][pos] += pyxl_sheet.cell(row=i,column=19).value*coef
                        cabos["qtd"][pos] += coef

    cabos = delete(cabos, (0), axis=0)
    cabos = sort(cabos, order="dim",axis=0)
    return cabos


def completa_tip(material_code):
    """
    Recebe uma string com o típico incompleto e retorna as próximas opções de letras
    """
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    cursor.execute(f"select material_code, material_long_desc from tb_material where material_code like '{material_code}%'")
    return {x[0].replace(material_code,"")[0]:x[1] for x in cursor.fetchall()}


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
            wb= load_workbook(template)
            wb["Lista Materiais"]
        except:
            messagebox.showinfo("Aviso", "Template deve ter a extensão .xlsx e ter a planilha 'Lista Materiais'!")
            return None, template
    else:
        template = f"{getcwd()}/Template_LME.xlsx"
        wb= load_workbook(template)
        wb["Lista Materiais"]
    
    for i in range(len(opcoes)):
        if opcoes["Valor"].item(i) != 0:
            if opcoes["TAG"].item(i) == "ELET" and len(opcoes["CODA1"].item(i)) < 8:
                messagebox.showinfo("Aviso", "Eletroduto deve ter 8 caractéres!")
                return None, template
            elif opcoes["TAG"].item(i) == "COND" and len(opcoes["CODA1"].item(i)) < 6:
                messagebox.showinfo("Aviso", "Condulete deve ter 6 caractéres!")
                return None, template
            elif opcoes["TAG"].item(i) == "LUVA" and len(opcoes["CODA1"].item(i)) < 8:
                messagebox.showinfo("Aviso", "Luva deve ter 8 caractéres!")
                return None, template
            elif opcoes["TAG"].item(i) == "ABRA" and len(opcoes["CODA1"].item(i)) < 8 and opcoes["Opção"].item(i) == "S":
                messagebox.showinfo("Aviso", "Abraçadeira deve ter 8 caractéres!")
                return None, template
            elif opcoes["TAG"].item(i) == "PRFL" and len(opcoes["CODA1"].item(i)) < 11:
                messagebox.showinfo("Aviso", "Perfil L deve ter 11 caractéres!")
                return None, template
    #Lista de tipicos com seus atributos.
    data_type = dtype([("CODA1","<U12"),("QUANT", float),("UNID", "<U4"),("DESC", f"<U{2**16}")])
    value = [("", 0.0, "", "")]
    tip_planta = array(value, dtype=data_type)
    rosca = ""
    abra = ""
    dist_sup = 0
    sum_qtd_elet = 0
    for i in range(len(cabos)):
        qtd_elet = 0
        for pos in range(len(opcoes)):
            if opcoes["Valor"].item(pos) != 0:
                #Código para eletrodutos.
                if opcoes["TAG"].item(pos) == "ELET":
                    rosca = opcoes["Opção"].item(pos)
                    CODA1 = opcoes["CODA1"].item(pos)+cabos["dim"].item(i)+rosca
                    qtd_elet = arredondar(cabos["comp.destino"].item(i)/opcoes["Valor"].item(pos))
                    qtd = qtd_elet
                    sum_qtd_elet += cabos["comp.destino"].item(i)
                
                #Código para conduletes.
                elif opcoes["TAG"].item(pos) == "COND":
                    CODA1 = opcoes["CODA1"].item(pos)+opcoes["Opção"].item(pos)+cabos["dim"].item(i).replace("0","2",1)+rosca
                    qtd = arredondar(cabos["qtd"].item(i)*(opcoes["Valor"].item(pos)/100))
                
                #Código para abraçadeiras.
                elif opcoes["TAG"].item(pos) == "ABRA" and opcoes["Opção"].item(pos) == "S":
                    abra = opcoes["Opção"].item(pos)
                    dist_sup = opcoes["Valor"].item(pos)
                    CODA1 = opcoes["CODA1"].item(pos)+cabos["dim"].item(i)+"0"
                    qtd = arredondar(cabos["comp.destino"].item(i)/opcoes["Valor"].item(pos))
                
                #Código para luvas.
                elif opcoes["TAG"].item(pos) == "LUVA":
                    if rosca == "S":
                        qtd = (1+opcoes["Valor"].item(pos)/100)*qtd_elet
                    else:
                        qtd = (opcoes["Valor"].item(pos)/100)*qtd_elet
                    qtd = arredondar(qtd)
                    CODA1 = opcoes["CODA1"].item(pos)+cabos["dim"].item(i)+rosca
                    
                if CODA1 not in tip_planta["CODA1"]:
                    key = db_mat(CODA1)
                    if key:
                        newrow = [(CODA1,qtd,key[4],key[2])]
                        newrow = array(newrow, dtype=data_type) 
                        tip_planta = vstack((tip_planta,newrow))
    
    #Código para perfil L.
    if abra == "S":
        pos = list(opcoes["TAG"]).index("PRFL")
        if opcoes["Valor"].item(pos) != 0:
            CODA1 = opcoes["CODA1"].item(pos)
            qtd = arredondar((sum_qtd_elet/dist_sup)*opcoes["Valor"].item(pos))
            key = db_mat(CODA1)
            if key:
                newrow = [(CODA1,qtd,key[4],key[2])]
                newrow = array(newrow, dtype=data_type) 
                tip_planta = vstack((tip_planta,newrow))
    
    tip_planta = delete(tip_planta, (0), axis=0)
    tip_planta = sort(tip_planta, order="CODA1",axis=0)
    title = "Lista Materiais"
    sheet = wb[title]
    sheet.delete_rows(10, sheet.max_row)
    
    for n in range(len(tip_planta)):
        sheet.cell(row=n+10, column=1).value = n+1
        sheet.cell(row=n+10, column=2).value = tip_planta["CODA1"].item(n)
        sheet.cell(row=n+10, column=4).value = tip_planta["DESC"].item(n)
        sheet.cell(row=n+10, column=5).value = tip_planta["UNID"].item(n)
        sheet.cell(row=n+10, column=6).value = tip_planta["QUANT"].item(n)
        sheet.cell(row=n+10, column=13).value = tip_planta["QUANT"].item(n)
        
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
    
    return wb, template


def op_tip(**kwargs):
    """
    Se kargs estiver vazio retorna um array como template para as opções de típicos.
    Se não atualiza as opções para típicos
    """
    data_type = dtype([("TAG","<U6"),("CODA1","<U12"),("Opção", "<U4"),("Valor", float)])
    if kwargs:
        array_tip = kwargs.get("array_tip")
        tag_tip = kwargs.get("tag_tip")
        coda1_tip = kwargs.get("coda1_tip")
        opcao_tip = kwargs.get("opcao_tip")
        valor_tip = kwargs.get("valor_tip")
        pos = ""
        cond_list = []
        if tag_tip == "ELET" and "JEE" in coda1_tip:
            tip_ok = True
        elif tag_tip == "ABRA" and "JEAB" in coda1_tip:
            tip_ok = True
        elif tag_tip == "PRFL" and "MPE" in coda1_tip:
            tip_ok = True
        elif tag_tip == "LUVA" and "JEL" in coda1_tip:
            tip_ok = True
        elif tag_tip == "COND" and "JECO" in coda1_tip:
            if opcao_tip not in array_tip["Opção"]:
                newrow =  [("COND","",opcao_tip,0.0)]
                newrow = array(newrow, dtype=data_type)
                array_tip = vstack((array_tip,newrow))
            
            cond_list = [i for i in range(array_tip.size) if array_tip["TAG"].item(i) == "COND"]
            pos = list(array_tip["Opção"]).index(opcao_tip)
            if valor_tip == "" or opcao_tip == "":
                array_tip = delete(array_tip, pos, axis=0)
                return array_tip
            
            tip_ok = True
        else:
            tip_ok = False
        
        if pos == "":
            pos = list(array_tip["TAG"]).index(tag_tip)
        
        if tip_ok:
            if cond_list:
                for i in cond_list:
                    array_tip["CODA1"][i] = coda1_tip
            else:
                array_tip["CODA1"][pos] = coda1_tip
            array_tip["Opção"][pos] = opcao_tip
            try:
                valor_tip = float(valor_tip)
            except:
                return array_tip
            array_tip["Valor"][pos] = valor_tip
        return array_tip

    else:
        """
        value = [[("ELET", "JEECPEAF", "B", 3.0)],
              [("ABRA", "JEABUVAI", "S", 2.0)],
              [("PRFL", "MPELIAC2JF0", "-", 0.3)],
              [("LUVA", "JELCPEAF", "-", 25.0)],
              [("COND", "JECORA", "C0", 25.0)]]
        """
        value = [[("ELET", "JEE", "-", 0.0)],
              [("ABRA", "JEAB", "-", 0.0)],
              [("PRFL", "MPE", "-", 0.0)],
              [("LUVA", "JEL", "-", 0.0)]]
        array_tip = array(value, dtype=data_type)
        return array_tip
