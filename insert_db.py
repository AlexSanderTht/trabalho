# -*- coding: utf-8 -*-
"""
Created on Thu Feb 13 14:22:47 2020

@author: luiz.rocha
"""
from pandas import ExcelFile, read_csv
from pyodbc import connect
#Modificar file para o arquivo que será utilizado para o insert.
file = r'P:\TRANSF\SC\BRACELL LIST-FOR-SAPNO_SPECS_TITANIO_SMO_DUPLEX 10.02.20 parcialmemte codificada.xlsx'.replace('\\', '/')
file = r'P:\TRANSF\SC\BRACELL LIST-FOR-SAPNO_SPECS_TITANIO_SMO_DUPLEX 10.02.20 parcialmemte codificada.csv'.replace('\\', '/')
file = r'P:\TRANSF\SC\BRACELL LIST-FOR-SAPNO_SPECS_TITANIO_SMO_DUPLEX complemento 11.02.20 parcialmemte codificada.csv'.replace('\\', '/')
file = r'P:\TRANSF\SC\BRACELL LIST-FOR-SAPNO_SPECS_TITANIO_SMO_DUPLEX complemento 13.02.20 parcialmemte codificada.csv'.replace('\\', '/')
pd_wb = ExcelFile(file)
pd_sheet = pd_wb.parse(sheet_name='REF', skiprows=1, header=None)#remove a header
pd_sheet = read_csv(file, skiprows=1, header=None)
#Corrigir as posições caso necessário.
dict_map = {'material_code':0, 'family_name':7, 'material_long_desc':2, 'material_short_desc':1, 'material_dimension':[5,9], 
            'material_weight':6, 'material_extra_1':8}
#Seleciona todas as familias.
#Selecionar banco e servidor
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_andritz;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_andritz;USER=root;PASSWORD=lembrei")
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials_andritz;USER=root;PASSWORD=lembrei")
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
pd_sheet[9] = ['-' for i in range(pd_sheet.shape[0])]
#Formata o campo dimensão.
for index, row in pd_sheet.iterrows():
    material_code = row[dict_map['material_code']]    
    material_long_desc = row[dict_map['material_long_desc']].replace("'", "")
    material_short_desc = row[dict_map['material_short_desc']].replace("'", "")
    if 'TUBO' in row[dict_map['family_name']]:
        material_unit, material_unit_buy = 'M', 'KG'
    else:
        material_unit, material_unit_buy = 'PÇ', 'PÇ'
    material_dimension = row[dict_map['material_dimension'][0]]
    if row[dict_map['material_dimension'][1]] != '-':
        material_dimension += ' X '+row[dict_map['material_dimension'][1]]
    material_weight = row[dict_map['material_weight']]
    if type(material_weight) == str:
        material_weight = material_weight.replace(',','.')
        if material_weight == '-':
            material_weight = 0
    family_id = family_map[row[dict_map['family_name']]]
    material_extra_1 = row[dict_map['material_extra_1']]
    cursor.execute(f"select * from tb_material where material_code = '{material_code}'")
    if not cursor.fetchone():
        text = f"""insert into tb_material (material_code, material_long_desc, material_short_desc, material_unit, 
        material_unit_buy, material_dimension, material_weight, family_id, material_extra_1) 
        values ('{material_code}','{material_long_desc}','{material_short_desc}','{material_unit}','{material_unit_buy}','{material_dimension}',
        {material_weight},{family_id}, '{material_extra_1}')"""
        cursor.execute(text)
    else:
        text = f"""update tb_material set
        material_long_desc = '{material_long_desc}', 
        material_short_desc = '{material_short_desc}',
        material_unit = '{material_unit}', 
        material_unit_buy = '{material_unit_buy}', 
        material_dimension = '{material_dimension}', 
        material_weight = {material_weight}, 
        family_id = {family_id},
        material_extra_1 = '{material_extra_1}'
        where material_code = '{material_code}'"""
        cursor.execute(text) 
    con.commit()