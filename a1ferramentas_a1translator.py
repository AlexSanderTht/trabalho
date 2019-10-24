# -*- coding: utf-8 -*-
"""
Created on Mon Oct 14 16:25:53 2019

@author: luiz.rocha
"""
from pandas import ExcelFile
from pyodbc import connect
from tkinter import messagebox


def translate(template):
    try:
        pd_wb = ExcelFile(template)
        pd_sheet = pd_wb.parse(sheet_name=pd_wb.sheet_names[0])
    except:
        messagebox.showinfo("Aviso", f"Arquivo selecionado não pode ser lido!")
        return
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    for index, row in pd_sheet.iterrows():
        cursor.execute("select material_id, family_id from tb_material where material_code =?", row[0])
        material_id, family_id = cursor.fetchone()
        cursor.execute(f"""insert into tb_material_eng (tb_material_eng_long_desc, tb_material_eng_dimension, tb_material_eng_family,
                                                        tb_material_eng_tb_material_FK, tb_material_eng_tb_family_FK)
                           values ('{row[1]}','{row[2]}','{row[3]}', {material_id}, {family_id})""") 
        con.commit()
    con.close()
    