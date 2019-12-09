# -*- coding: utf-8 -*-
"""
Created on Mon Oct 14 16:25:53 2019

@author: luiz.rocha
"""
from pandas import ExcelFile, isnull
from os import getcwd
from pyodbc import connect
from tkinter.filedialog import  askopenfilename
from tkinter import (messagebox, Tk, Canvas, Button, Toplevel, Label, LabelFrame, ttk)


def format_dim(str_num):
    #Retorna o diâmetro formatado.
    str_num = str_num.replace("DN ", "").replace('"', "")
    int_num = str_num.split(".")
    if "/" in str_num:
        if len(int_num) == 2:
            float_num = int_num[1].split("/")
            float_num = float(float_num[0])/float(float_num[1])
            int_num = float(int_num[0])
        else:
            float_num = int_num[0].split("/")
            float_num = float(float_num[0])/float(float_num[1]) 
            int_num = 0.0
        return str(round(int_num+float_num, 2))+"in"
    else:
        int_num = float(int_num[0])
        float_num = 0
        return str(int(int_num+float_num))+"in"


def translate(template):
    try:
        pd_wb = ExcelFile(template)
        pd_sheet = pd_wb.parse(sheet_name=pd_wb.sheet_names[2], skiprows=11, header=None)
    except:
        messagebox.showinfo("Aviso", f"Arquivo selecionado não pode ser lido!")
        return
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=root;PASSWORD=lembrei")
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
    #Suportes primários que estão na lista de peso dos suportes primários.
    pd_sheet.dropna(subset=[2, 3], inplace=True)
    for index, row in pd_sheet.iterrows():
        #Caso dimensão L  estiver como não se aplica.
        if type(row[3]) == str:
            row.at[3] = '0'
        else:
            row.at[3] = str(int(row[3]))
        #Caso dimensão H  estiver como não se aplica.
        if type(row[2]) == str:
            row.at[2] = '0'
        else:
            row.at[2] = str(int(row[2]))
        #Converte o valor para float com 2 casas.
        row.at[1] = format_dim(row[1])
        if isnull(row[8]):
            row.at[8] = 0
        else:
            row.at[8] = round(row[8], 2)
        code = f"""{row[0]}-{row[1]}-{row[2]}-{row[3]}"""
        cursor.execute("select tb_primary_suports_pk from tb_primary_suports where tb_primary_suports_code=?", code)
        key = cursor.fetchone()
        if not key:
            cursor.execute(f"""insert into tb_primary_suports (tb_primary_suports_code, tb_primary_suports_pt_desc, tb_primary_suports_eng_desc,
                                                                tb_primary_suports_h, tb_primary_suports_l, tb_primary_suports_weight, tb_primary_suports_dimension) 
                               values ('{code}','{row[4]}','-',
                               {row[2]}, {row[3]}, {row[8]}, '{row[1]}')""") 
        else:
            cursor.execute(f"""update tb_primary_suports set tb_primary_suports_pt_desc = '{row[4]}', 
                           tb_primary_suports_eng_desc = '-',
                           tb_primary_suports_weight = {row[8]}
                           where tb_primary_suports_code = '{code}'""") 
        con.commit()
    #Lista de DC para primários.
    pd_sheet.dropna(subset=[0], inplace=True)
    for index, row in pd_sheet.iterrows():
        cursor.execute("select tb_suports_dc_pk from tb_suports_dc where tb_suports_dc_code=?", row[0])
        row[1] = row[1].replace("'", '"')
        key = cursor.fetchone()
        if not key:
            cursor.execute(f"""insert into tb_suports_dc (tb_suports_dc_code, tb_suports_dc_weight, tb_suports_dc_supplied, tb_suports_dc_eng_desc) 
                                   values ('{row[0]}', {0}, '{row[5]}', '{row[1]}')""") 
        else:
            cursor.execute(f"""update tb_suports_dc set tb_suports_dc_eng_desc = '{row[1]}', 
                           tb_suports_dc_weight = {0}
                           where tb_suports_dc_code =? """, row[0]) 
        con.commit()
    #Lista de suportes por DC.
    pd_sheet.dropna(subset=[2,3], inplace=True)
    for index, row in pd_sheet.iterrows():
        #Caso dimensão L  estiver como não se aplica.
        if type(row[3]) == str:
            row.at[3] = '0'
        else:
            row.at[3] = str(int(row[3]))
        #Caso dimensão H  estiver como não se aplica.
        if type(row[2]) == str:
            row.at[2] = '0'
        else:
            row.at[2] = str(int(row[2]))
        #Converte o valor para float com 2 casas.
        row.at[7] = format_dim(row[7])
        code = f"""{row[0]}-{row[7]}-{row[3]}-{row[2]}"""
        column = 33
        if isnull(row[column]):
            dc = '-'
        else:
            dc = row[column]
        if "-" in str(row[column+1]):
            sz = 0
        else:
            sz = row[column+1]
        if "-" in str(row[column+2]):
            qnt = 0
        else:
            qnt = row[column+2]
        #Encontra a chave primária da tabela primary_suports.
        cursor.execute("select tb_primary_suports_pk from tb_primary_suports where tb_primary_suports_code =?", code)
        key1 = cursor.fetchone()
        if not key1:
            cursor.execute(f"""insert into tb_primary_suports (tb_primary_suports_code) values ('{code}')""")
            con.commit()
            cursor.execute(f"select last_insert_id() from tb_primary_suports")
            key1 = cursor.fetchone()
        else:
            cursor.execute(f"""update tb_primary_suports set tb_primary_suports_eng_desc = '{row[5]}' 
                       where tb_primary_suports_code = '{code}'""") 
            con.commit()
        #Encontra a chave primária da tabela suports_dc.
        if '-' not in dc:
            cursor.execute("select tb_suports_dc_pk from tb_suports_dc where tb_suports_dc_code =?", dc)
            key2 = cursor.fetchone()
            if not key2:
                cursor.execute(f"""insert into tb_suports_dc (tb_suports_dc_code) values ('{dc}')""")
                con.commit()
                cursor.execute(f"select last_insert_id() from tb_suports_dc")
                key2 = cursor.fetchone()
        else:
            key2 = None
        #Verifica se a relação suportes dc já não foi criada
        if key1 and key2:
            dc_code = f'{code}-{dc}'
            cursor.execute(f"""select tb_primary_suports_dc_pk from tb_primary_suports_dc where 
                           tb_primary_suports_dc_tb_primary_suports_fk = {key1[0]} and
                           tb_primary_suports_dc_tb_suports_dc_fk = {key2[0]}""")
            key = cursor.fetchone()
            if not key:
                cursor.execute(f"""insert into tb_primary_suports_dc (tb_primary_suports_dc_tb_primary_suports_fk, tb_primary_suports_dc_tb_suports_dc_fk,
                                                                      tb_primary_suports_dc_size, tb_primary_suports_dc_quantity, tb_primary_suports_dc_code) 
                                       values ({key1[0]}, {key2[0]}, {sz}, {qnt}, '{dc_code}')""") 
            else:
                cursor.execute(f"""update tb_primary_suports_dc set tb_primary_suports_dc_size = {sz}, 
                               tb_primary_suports_dc_quantity = {qnt}
                               where tb_primary_suports_dc_pk =? """, key[0]) 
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

"""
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
"""    