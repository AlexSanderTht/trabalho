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
    #Retorna o diâmetro formatado. 1.1/5" -> 1.5in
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


def reformat_dim(str_num):
    #Retorna o diâmetro formatado. 1.5in -> DN 1.1/2"
    str_num = str_num.replace('in', '')
    int_num = str_num.split(".")
    float_num = ''
    if "." in str_num:
        if int_num[1] == '5':
            float_num = '.1/2' 
        elif int_num[1] == '75':
            float_num = '.3/4'
        elif int_num[1] == '25':
            float_num = '.1/4'
    int_num = int_num[0]
    return 'DN '+int_num+float_num+'"'

def translate(template):
    try:
        pd_wb = ExcelFile(template)
<<<<<<< HEAD
        pd_sheet = pd_wb.parse(sheet_name=pd_wb.sheet_names[-1], skiprows=11, header=None)
=======

        pd_sheet = pd_wb.parse(sheet_name=pd_wb.sheet_names[4], skiprows=11, header=None)

        pd_sheet = pd_wb.parse(sheet_name=pd_wb.sheet_names[10], skiprows=1, header=None)
>>>>>>> a94f5941105b3552727f57c74748068988c5d806
    except:

        messagebox.showinfo("Aviso", f"Arquivo selecionado não pode ser lido!")
        return
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
    cursor = con.cursor()
    #Lista de materiais em inglês.
    not_list = []
    for index, row in pd_sheet.iterrows():
        cursor.execute("select material_id, family_id from tb_material where material_code =?", row[0])
        key = cursor.fetchone()
        if key:
            material_id, family_id = key[0], key[1]
            cursor.execute(f"""insert into tb_material_eng (tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_pt_family,
                                                            tb_material_pt_tb_material_fk, tb_material_pt_tb_family_fk)
                               values ('{row[1]}','{row[2]}','{row[3]}', {material_id}, {family_id})""") 
            con.commit()
        else:
            not_list.append(row[0])
    #Suportes primários que estão na lista de peso dos suportes primários. template = PESO SUPORTES PRIMARIOS 10-06-19 NAO EMITIDA1-2 (1) PESO VARIAVEL.xlsx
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
        #"""
<<<<<<< HEAD
        row.at[7] = format_dim(row[7])
        if isnull(row[13]) or type(row[13]) != float:
            row.at[13] = 0
=======
        row.at[1] = format_dim(row[1])
        if isnull(row[8]) or type(row[8]) != float:
<<<<<<< HEAD
=======
<<<<<<< HEAD
        if isnull(row[8]) or type(row[8]) != float:
=======
        if isnull(row[8]):
>>>>>>> bf4ce438cae63a3683b9fd10d310ecae4c9d616d
>>>>>>> 62c08b7486d80abc9f57605f0989df52586c7859
=======
>>>>>>> d7aadc41bb789f8a7e026a9f7ea448a01b0679d5
            row.at[8] = 0
>>>>>>> a94f5941105b3552727f57c74748068988c5d806
        else:
            row.at[13] = round(row[13], 2)
        #"""
        code = f"""{row[0]}-{row[7]}-{row[3]}-{row[2]}"""
        #code = row[0]
        cursor.execute("select tb_psup_pk from tb_primary_suports where tb_psup_code=?", code)
        key = cursor.fetchone()
        if not key:
<<<<<<< HEAD
            cursor.execute(f"""insert into tb_primary_suports (tb_psup_code, tb_psup_pt_desc, tb_psup_eng_desc,
                                                                tb_psup_h, tb_psup_l, tb_psup_weight, tb_psup_dimension) 
                               values ('{code}','{row[4]}','-',
                               {row[2]}, {row[3]}, {row[8]}, '{row[1]}')""") 
<<<<<<< HEAD
        else:
            cursor.execute(f"""update tb_primary_suports set tb_psup_pt_desc = '{row[4]}', 
                           tb_psup_eng_desc = '-',
                           tb_psup_weight = {row[8]}
                           where tb_psup_code = '{code}'""") 
        con.commit()
    #Lista de DC para primários. template = LISTA SUPORTES PRIMARIOS AC + DC.xlsx pd_wb.sheet_names[5]
    pd_sheet.dropna(subset=[0], inplace=True)
    for index, row in pd_sheet.iterrows():
        cursor.execute("select tb_supdc_pk from tb_suports_dc where tb_supdc_code=?", row[0])
        row[1] = row[1].replace("'", '"')
        key = cursor.fetchone()
        if not key:
            cursor.execute(f"""insert into tb_suports_dc (tb_supdc_code, tb_supdc_pt_desc) 
                                   values ('{row[0]}', '{row[1]}')""") 
        else:
            cursor.execute(f"""update tb_suports_dc set tb_supdc_pt_desc = '{row[1]}'
                           where tb_supdc_code =? """, row[0]) 
        con.commit()
    #Lista de suportes por DC. template = LISTA COMPLETA DC SUP PRIM.xls pd_wb.sheet_names[1]
    pd_sheet.dropna(subset=[2,3], inplace=True)
    #Daqui
=======
=======
            pass
            #cursor.execute(f"""insert into tb_primary_suports (tb_psup_code, tb_psup_pt_desc, tb_psup_eng_desc,
            #                                                    tb_psup_h, tb_psup_l, tb_psup_weight, tb_psup_dimension) 
<<<<<<< HEAD
            #                   values ('{code}', '{row[8]}', '{row[9]}',
            #                   {row[2]}, {row[3]}, {row[7]}, '{row[1]}')""") 
=======
            #                   values ('{code}',
            #                   {row[2]}, {row[3]}, {row[4]}, '{row[1]}')""") 
>>>>>>> 8f4ece99078fd120a0716df3ca4c0eef78e22457
>>>>>>> a94f5941105b3552727f57c74748068988c5d806
        else:
            cursor.execute(f"""update tb_primary_suports set 
                           tb_psup_weight = {row[13]}
                           where tb_psup_code = '{code}'""") 
    con.commit()
    #Lista de DC para primários. template = LISTA SUPORTES PRIMARIOS AC + DC.xlsx pd_wb.sheet_names[5]
    pd_sheet.dropna(subset=[0], inplace=True)
    for index, row in pd_sheet.iterrows():
        cursor.execute("select tb_supdc_pk from tb_suports_dc where tb_supdc_code=?", row[0])
        #row[1] = row[1].replace("'", '"')
        key = cursor.fetchone()
        if not key:
            cursor.execute(f"""insert into tb_suports_dc (tb_supdc_code, tb_supdc_weight, tb_supdc_supplied, tb_supdc_eng_desc) 
                                   values ('{row[0]}', {0}, '{row[5]}', '{row[1]}')""") 
        else:
            cursor.execute(f"""update tb_suports_dc set 
                           tb_supdc_supplied = '{row[1]}'
                           where tb_supdc_code =? """, row[0]) 
        con.commit()
    #Lista de suportes por DC. template = LISTA COMPLETA DC SUP PRIM.xls pd_wb.sheet_names[1]
    pd_sheet.dropna(subset=[2,3], inplace=True)
    #Daqui
<<<<<<< HEAD
<<<<<<< HEAD
>>>>>>> 62c08b7486d80abc9f57605f0989df52586c7859
    components = [15,18,21,24,27,30,33]
    for x in components:
        for index, row in pd_sheet.iterrows():
            #Caso dimensão L  estiver como não se aplica.
            row.at[3] = int(row[3])
            #Caso dimensão H  estiver como não se aplica.
            row.at[2] = int(row[2])
            #Converte o valor para float com 2 casas.
            row.at[7] = format_dim(row[7])
            if isnull(row[13]):
                row.at[13] = 0
            else:
                row.at[13] = round(float(row[13]), 2)
            code = f"""{row[0]}-{row[7]}-{row[3]}-{row[2]}"""
            column = x
            if isnull(row[column]):
                dc = '-'
            else:
                dc = row[column]
            if type(row[column+1]) != int:
                sz = 0
            else:
                sz = row[column+1]
            if type(row[column+2]) != int:
                qnt = 0
            else:
                qnt = row[column+2]
            #Encontra a chave primária da tabela primary_suports.
            cursor.execute("select tb_psup_pk from tb_primary_suports where tb_psup_code =?", code)
            key1 = cursor.fetchone()
            if not key1:
                cursor.execute(f"""insert into tb_primary_suports (tb_psup_code, tb_psup_eng_desc,
                                                                    tb_psup_h, tb_psup_l, tb_psup_weight, tb_psup_dimension) 
                                   values ('{code}','{row[5]}',
                                   {row[3]}, {row[2]}, {row[13]}, '{row[7]}')""")
                con.commit()
                cursor.execute(f"select last_insert_id() from tb_primary_suports")
                key1 = cursor.fetchone()
            else:
                cursor.execute(f"""update tb_primary_suports set tb_psup_eng_desc = '{row[5]}' 
                               where tb_psup_code = '{code}'""") #tb_psup_weight = {row[13]}
                con.commit()
            #Encontra a chave primária da tabela suports_dc.
            if '-' not in dc:
                cursor.execute("select tb_supdc_pk from tb_suports_dc where tb_supdc_code =?", dc)
                key2 = cursor.fetchone()
                if not key2:
                    if x <= 21:
                        cursor.execute(f"""insert into tb_suports_dc (tb_supdc_code, tb_supdc_supplied) values ('{dc}','Assembled')""")
                        con.commit()
                    else:
                        cursor.execute(f"""insert into tb_suports_dc (tb_supdc_code, tb_supdc_supplied) values ('{dc}','In Pieces')""")
                        con.commit()
                    cursor.execute(f"select last_insert_id() from tb_suports_dc")
                    key2 = cursor.fetchone()
            else:
                key2 = None
            #Verifica se a relação suportes dc já não foi criada
            if key1 and key2 and sz and qnt:
                dc_code = f'{code}-{dc}'
                cursor.execute(f"""select tb_rel_psup_supdc_pk from tb_rel_primary_suports_dc where 
                               tb_rel_psup_supdc_psup_fk = {key1[0]} and
                               tb_rel_psup_supdc_supdc_fk = {key2[0]}""")
                key = cursor.fetchone()
                if not key:
                    print(key1[0], key2[0], sz, qnt, dc_code)
                    cursor.execute(f"""insert into tb_rel_primary_suports_dc (tb_rel_psup_supdc_psup_fk, tb_rel_psup_supdc_supdc_fk,
                                                                          tb_rel_psup_supdc_size, tb_rel_psup_supdc_quantity, tb_rel_psup_supdc_code) 
                                           values ({key1[0]}, {key2[0]}, {sz}, {qnt}, '{dc_code}')""") 
                else:
                    cursor.execute(f"""update tb_rel_primary_suports_dc set tb_rel_psup_supdc_size = {sz}, 
                                   tb_rel_psup_supdc_quantity = {qnt}
                                   where tb_rel_psup_supdc_pk =? """, key[0]) 
                con.commit()
        #Aki.
        con.close()
<<<<<<< HEAD
=======
=======
=======
>>>>>>> d7aadc41bb789f8a7e026a9f7ea448a01b0679d5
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
        #"""
        row.at[7] = format_dim(row[7])
        #if isnull(row[8]) or type(row[8]) != float:
        #    row.at[8] = 0
        #else:
        #    row.at[8] = round(row[8], 2)
        #"""
        code = f"""{row[0]}-{row[7]}-{row[3]}-{row[2]}"""
        for column in [15, 18, 21, 24, 27, 30, 33]:
            if column > 21:
                supplied = "In Pieces"
            else:
                supplied = "Assembled"
            if isnull(row[column]):
                dc = '-'
            else:
                dc = row[column]
            if type(row[column+1]) == str:
                sz = 0
            else:
                sz = row[column+1]
            if type(row[column+2]) == str:
                qnt = 0
            else:
                qnt = row[column+2]
            #Encontra a chave primária da tabela primary_suports.
            cursor.execute("select tb_psup_pk from tb_primary_suports where tb_psup_code =?", code)
            key1 = cursor.fetchone()
            if not key1:
                cursor.execute(f"""insert into tb_primary_suports (tb_psup_code, tb_psup_pt_desc,
                                                                    tb_psup_h, tb_psup_l, tb_psup_dimension) 
                                   values ('{code}','{row[5]}',
                                   {row[3]}, {row[2]}, '{row[7]}')""")
                con.commit()
                cursor.execute(f"select last_insert_id() from tb_primary_suports")
                key1 = cursor.fetchone()
            else:
                cursor.execute(f"""update tb_primary_suports set tb_psup_pt_desc = '{row[5]}' 
                               where tb_psup_code = '{code}'""") 
            #Encontra a chave primária da tabela suports_dc.
            if '-' not in dc:
                cursor.execute("select tb_supdc_pk from tb_suports_dc where tb_supdc_code =?", dc)
                key2 = cursor.fetchone()
                if not key2:
                    cursor.execute(f"""insert into tb_suports_dc (tb_supdc_code, tb_supdc_supplied) values ('{dc}', '{supplied}')""")
                    con.commit()
                    cursor.execute(f"select last_insert_id() from tb_suports_dc")
                    key2 = cursor.fetchone()
            else:
                key2 = None
            #Verifica se a relação suportes dc já não foi criada
            if key1 and key2 and sz and qnt:
                dc_code = f'{row[0]}-{row[7]}-{dc}'
                cursor.execute(f"""select tb_rel_psup_supdc_pk from tb_rel_primary_suports_dc where tb_rel_psup_supdc_code = '{dc_code}'""")
                key = cursor.fetchone()
                if not key:
                    cursor.execute(f"""insert into tb_rel_primary_suports_dc (tb_rel_psup_supdc_psup_fk, tb_rel_psup_supdc_supdc_fk,
                                                                          tb_rel_psup_supdc_size, tb_rel_psup_supdc_quantity, tb_rel_psup_supdc_code) 
                                           values ({key1[0]}, {key2[0]}, {sz}, {qnt}, '{dc_code}')""") 
                else:
                    cursor.execute(f"""update tb_rel_primary_suports_dc set 
                                   tb_rel_psup_supdc_psup_fk = {key1[0]},
                                   tb_rel_psup_supdc_supdc_fk = {key2[0]},
                                   tb_rel_psup_supdc_size = {sz}, 
                                   tb_rel_psup_supdc_quantity = {qnt}
                                   where tb_rel_psup_supdc_pk =? """, key[0]) 
    con.commit()
    #Aki.
    con.close()
<<<<<<< HEAD
>>>>>>> bf4ce438cae63a3683b9fd10d310ecae4c9d616d
>>>>>>> 62c08b7486d80abc9f57605f0989df52586c7859
=======
>>>>>>> d7aadc41bb789f8a7e026a9f7ea448a01b0679d5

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