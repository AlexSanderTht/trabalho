# -*- coding: utf-8 -*-
"""
Created on Mon Oct 14 16:25:53 2019

@author: luiz.rocha
"""
from pandas import ExcelFile
from pyodbc import connect

def create_table():
    #con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_spec;USER=dbspec;PASSWORD=BJurKgK8l2I3bsWXwBM9")
    cursor = con.cursor()
    cursor.execute("""create table tb_material_eng (material_code varchar(11)),
                                                    material_eng_long_desc varchar(255),
                                                    material_eng_family varchar(255),
                                                    material_eng_dimension varchar(255))""")
    con.commit()
    con.close()

def translate(template):
    pd_wb = ExcelFile(template)
    pd_sheet = pd_wb.parse(sheet_name=pd_wb.sheet_names[0])
    for row in cursor.fetchall():
        print(row)
        src_string = row
        dest_string = translator.translate(src_string, target_language="en", source_language="pt")
    
