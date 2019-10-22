# -*- coding: utf-8 -*-
"""
Created on Mon Oct 14 16:25:53 2019

@author: luiz.rocha
"""
from pandas import ExcelFile
from pyodbc import connect
from tkinter import messagebox


def create_table():
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    cursor.execute("""create table tb_material_eng (material_eng_id mediumint(255) unsigned auto_increment not null
                                                    material_code varchar(11),
                                                    material_eng_long_desc varchar(255),
                                                    material_eng_dimension varchar(255),
                                                    material_eng_family varchar(255),
                                                    primary key (material_eng_id),
                                                    foreign key (material_code) references tb_material(material_code))""")
    con.commit()
    con.close()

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
        cursor.execute(f"""insert into tb_material_eng (material_code, material_eng_long_desc, material_eng_dimension, material_eng_family)
        values ('{row[0]}','{row[1]}','{row[2]}','{row[3]}')""") 
        con.commit()
    con.close()
    