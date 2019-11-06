# -*- coding: utf-8 -*-
"""
Created on Mon Oct 14 16:25:53 2019

@author: luiz.rocha
"""
from pandas import ExcelFile
from os import getcwd
from pyodbc import connect
from tkinter.filedialog import  askopenfilename
from tkinter import (messagebox, Tk, Canvas, Button, Toplevel, Label, LabelFrame, ttk)

def translate(template):
    try:
        pd_wb = ExcelFile(template)
        pd_sheet = pd_wb.parse(sheet_name=pd_wb.sheet_names[1], skiprows=9)
    except:
        messagebox.showinfo("Aviso", f"Arquivo selecionado não pode ser lido!")
        return
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    #Lista de materiais em inglês.
    not_list = []
    for index, row in pd_sheet.iterrows():
        cursor.execute("select material_id, family_id from tb_material where material_code =?", row[0])
        key = cursor.fetchone()
        if key:
            material_id, family_id = key[0], key[1]
            cursor.execute(f"""insert into tb_material_eng (tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family,
                                                            tb_material_eng_tb_material_fk, tb_material_eng_tb_family_fk)
                               values ('{row[1]}','{row[2]}','{row[3]}', {material_id}, {family_id})""") 
            con.commit()
        else:
            not_list.append(row[0])
    #Lista de primários
    for index, row in pd_sheet.iterrows():
        cursor.execute(f"""insert into tb_primary_suports (tb_primary_suports_code, tb_primary_suports_pt_desc, tb_primary_suports_eng_desc,
                                                            tb_primary_suports_l, tb_primary_suports_h, tb_primary_suports_weight, tb_primary_suports_dimension)
                               values ('{row[0]-row[1]-row[3]-row[2]}','{row[4]}','-', {row[3]}, {row[2]}, {row[9]}, '{row[1]}')""") 
        con.commit()
    con.close()


def a1trans_open():
    """
    Abre a janela do A1Translate.
    """
    def sel_arq1():
        nonlocal arq1
        arq1 = askopenfilename()
        if arq1 != "":
            f7_l1.config(text="Arquivo 1: "+arq1.split("/")[-1])
        else:
            f7_l1.config(text="Selecione o arquivo com os descritivos.")
    
    def trans_doc():
        table = f7_cb1.get()
        if arq1 != "" and table in table_list:
            translate(arq1, table)
            messagebox.showinfo("Aviso", "Descritivos adicionados com sucesso!")
        
    
    #GUI A1Rev.
    frame7 = Toplevel()
    frame7.resizable(False,False)
    frame7.title("A1Translator")
    frame7.focus_set()
    frame7.grab_set()
    frame7.iconbitmap(getcwd()+"\A1Ferramentas.ico")
    bg7 = Canvas(frame7, bg="white", width=400, height=55)
    arq1 = ""
    f7_lf1 = LabelFrame(frame7, text="Arquivos")
    f7_lf1.place(width=400,height=60,x=0,y=0)
    f7_b1 = Button(f7_lf1, text="...", command=sel_arq1)
    f7_b1.place(width=20, height=20, x=0, y=0)
    f7_l1 = Label(f7_lf1, text="Selecione o arquivo com os descritivos.", bg="orange", anchor="nw")
    f7_l1.place(width=300, height=20, x=20, y=0)
    f7_b2 = Button(f7_lf1, text="Incluir", command=trans_doc)
    f7_b2.place(width=100, height=40, x=295, y=0)
    f7_l1 = Label(f7_lf1, text="Selecione a tabela.", bg="orange", anchor="nw")
    f7_l1.place(x=20, y=20)
    table_list = ["tb_materials", "tb_materials_eng", "tb_primary_suports"]
    f7_cb1 = ttk.Combobox(f7_lf1, values=table_list, width=24)
    f7_cb1.place(x=124, y=20)
    bg7.pack()
    frame7.mainloop()


root = Tk()
root.resizable(False,False)
root.title("A1Ferramentas")
root.iconbitmap(getcwd()+"\A1Ferramentas.ico")
bg = Canvas(root, bg="white", width=450, height=350)
lf7 = LabelFrame(root)
lf7.place(width=450,height=50,x=0,y=300)
b7 = Button(lf7, text="A1Translator", command=a1trans_open, bg="orange")
b7.place(width=100, height=40, x=0, y=0)
l1 = Label(lf7, wraplength=350,text="Insere os descritivos no banco db_materials para as tabelas listadas.",bg="orange", justify="left",anchor="nw")
l1.place(x=100,y=0)
bg.pack()
root.mainloop()    