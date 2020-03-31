# -*- coding: utf-8 -*-
"""
Created on Thu Feb 13 14:22:47 2020

@author: luiz.rocha
"""
from pandas import ExcelFile
from pyodbc import connect

def code_redu(code):
    """
    Reduz os códigos com tamanho maior que 15.
    """
    #mapa de tamanhos, complementar conforme necessidade.
    code_map = {'0006':'00', '0008':'00', '0010':'00', '0015':'0D', '0020':'0E', '0025':'01', '0030':'1B', '0032':'1B', '0040':'1D', '0050':'02', '0060':'2D', 
                '0065':'2D', '0080':'03', '0090':'3D', '0100':'04', '0125':'05', '0150':'06', '0175':'07', '0200':'08', '0250':'10', '0300':'12', '0350':'14', 
                '0400':'16', '0450':'18', '0500':'20', '0550':'22', '0600':'24', '0650':'26', '0700':'28', '0750':'30', '0800':'32', '0850':'34', '0900':'36',
                '0950':'38', '1000':'40', '1050':'42', '1100':'44', '1150':'46', '1200':'48', '1250':'50', '1300':'52', '1350':'54', '1400':'56', '1450':'58', 
                '1500':'60', '1550':'62', '1600':'64', '1650':'66', '1700':'68', '1750':'70', '1800':'72', '1850':'74', '1900':'76', '1950':'78', '2000':'80',
                '2050':'82', '2100':'84', '2150':'86', '2200':'88', '2250':'90', '2300':'92', '2350':'94', '2400':'96', '2450':'98', '2500':'100', '2550':'102',
                '0003':'00'}
    if len(code) > 15:# and (code[:2] == 'RE' or code[:2] == 'RC' or code[0] == 'T'):
        for p in range(6, 14):
            if code[p].isnumeric():
                break
        redu_code = code[:p]+code_map[code[p:p+4]]+code_map[code[p+4:p+8]]+code[p+8:]
    else:
        redu_code = code
        code = '-'
    return redu_code, code

#Modificar file para o arquivo que será utilizado para o insert.
#file = r'U:\Programas\insert_db\CODES-PRK.xlsx'.replace('\\', '/')
file ="P:/TRANSF/lgs/Pasta1.xlsx"
pd_wb = ExcelFile(file)
pd_sheet = pd_wb.parse(sheet_name=0, skiprows=1, header=None)#remove a header
pd_sheet.fillna('', inplace=True)
#Corrigir as posições caso necessário.
dict_map = {'material_code':0, 'family_name':1, 'material_long_desc':2, 'material_short_desc':3, 'material_dimension':[4,5], 
            'material_weight':6}
#Seleciona todas as familias.
#Selecionar banco e servidor.
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_andritz;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")#Login do SEA
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_andritz;USER=root;PASSWORD=lembrei")#Login master
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials_abdritz;USER=root;PASSWORD=lembrei")#login master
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
#Verifica os duplicados.
count=0
cursor.execute('''
                SELECT 
                material_id,
                material_code, 
                material_extra_1, 
                COUNT(*) occurrences
                FROM tb_material
                where material_extra_1 != '-' and material_extra_1 != ''
                GROUP BY
                material_extra_1
                HAVING 
                COUNT(*) > 1;
               ''')
for row in cursor.fetchall():
    code = code_redu(row[2])
    if code != row[1]:
        count+=1
        #cursor.execute('delete from tb_material where material_id={row[0]}')
#Formata o campo dimensão.
for index, row in pd_sheet.iterrows():
    material_code, material_extra_1 = code_redu(row[dict_map['material_code']])
    material_long_desc = row[dict_map['material_long_desc']].replace("'", "")
    material_short_desc = row[dict_map['material_short_desc']].replace("'", "")
    if 'TUB' in row[dict_map['family_name']]:
        material_unit, material_unit_buy = 'M', 'KG'
    else:
        material_unit, material_unit_buy = 'PÇ', 'PÇ'
    material_dimension = row[dict_map['material_dimension'][0]]
    if row[dict_map['material_dimension'][1]] != '-':
        material_dimension += ' X '+row[dict_map['material_dimension'][1]]
    material_weight = row[dict_map['material_weight']]
    try:
        material_weight = float(material_weight)
    except:
        material_weight = 0.0
    if type(material_weight) == str:
        material_weight = material_weight.replace(',','.')
        if material_weight == '-':
            material_weight = 0
    family_id = family_map[row[dict_map['family_name']]]
    cursor.execute(f"select material_long_desc from tb_material where material_code = '{material_code}'")
    desc = cursor.fetchone()
    if not desc:
        text = f"""insert into tb_material (material_code, material_long_desc, material_short_desc, material_unit, 
        material_unit_buy, material_dimension, material_weight, family_id, material_extra_1) 
        values ('{material_code}','{material_long_desc}','{material_short_desc}','{material_unit}','{material_unit_buy}','{material_dimension}',
        {material_weight},{family_id}, '{material_extra_1}')"""
        cursor.execute(text)
    else:
        if desc[0] != material_long_desc:
            print('new desc')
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
    print((index+1)/len(pd_sheet))