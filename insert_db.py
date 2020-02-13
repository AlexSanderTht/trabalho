# -*- coding: utf-8 -*-
"""
Created on Thu Feb 13 14:22:47 2020

@author: luiz.rocha
"""
from pandas import ExcelFile
from pyodbc import connect
#Modificar file para o arquivo que será utilizado para o insert.
file = 'P:/TRANSF/SC/BRACELL LIST-FOR-SAPNO_SPECS_TITANIO_SMO_DUPLEX 10.02.20 parcialmemte codificada.xlsx'
pd_wb = ExcelFile(file)
pd_sheet = pd_wb.parse(sheet_name='REF', skiprows=1, header=None)#remove a header
#Corrigir as posições caso necessário.
dict_map = {'material_code':0, 'family_name':1, 'material_long_desc':2, 'material_short_desc':3, 'material_dimension':[4,5], 'material_weight':6}
#Seleciona todas as familias.
#Selecionar banco e servidor
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_andritz;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_andritz;USER=root;PASSWORD=lembrei")
cursor = con.cursor()
#Seleciona as familias
cursor.execute("select family_name, family_id from tb_family")
family_map = {x[0]:x[1] for x in cursor.fetchall()}
new_family = []
for family_name in {name for name in pd_sheet[dict_map['family_name']]}:
    if family_name not in family_map:
        new_family.append(family_name)
#Seleciona os materiais.
cursor.execute("select material_code from tb_material")
material_map = {x[0] for x in cursor.fetchall()}
old_mat = []
for material_code in {code for code in pd_sheet[dict_map['material_code']]}:
    if material_code in material_map:
        old_mat.append(material_code)
#Formata o campo dimensão.
for index, row in pd_sheet.iterrows():
    material_code, material_long_desc, material_short_desc = row[dict_map['material_code']], row[dict_map['material_long_desc']].replace("'", ""), row[dict_map['material_short_desc']].replace("'", "")
    if 'TUBO' in row[dict_map['family_name']]:
        material_unit, material_unit_buy = 'M', 'KG'
    else:
        material_unit, material_unit_buy = 'PÇ', 'PÇ'
    material_dimension = row[dict_map['material_dimension'][0]]
    if row[dict_map['material_dimension'][1]] != '-':
        material_dimension += ' X '+row[dict_map['material_dimension'][1]]
    material_weight = row[dict_map['material_weight']]
    family_id = family_map[row[dict_map['family_name']]]
    if material_code not in material_map:
        text = f"""insert into tb_material (material_code, material_long_desc, material_short_desc, material_unit, material_unit_buy, material_dimension, material_weight, family_id) values ('{material_code}','{material_long_desc}','{material_short_desc}','{material_unit}','{material_unit_buy}','{material_dimension}',{material_weight},{family_id})"""
        cursor.execute(text)
    else:
        text = f"""update tb_material set material_code = '{material_code}', 
        material_long_desc = '{material_long_desc}', 
        material_short_desc = '{material_short_desc}',
        material_unit = '{material_unit}', 
        material_unit_buy = '{material_unit_buy}', 
        material_dimension = '{material_dimension}', 
        material_weight = {material_weight}, 
        family_id = {family_id}"""
        cursor.execute(text) 
    con.commit()