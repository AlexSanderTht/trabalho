# -*- coding: utf-8 -*-
"""
Created on Thu Feb 13 14:22:47 2020

@author: luiz.rocha
"""
from pandas import ExcelFile, read_csv
from pyodbc import connect

from weba1.weba1.a1ferramentas_a1rev import verifica_valor

def insert_mat(file,modo_up):
    """
    

    Parameters
    ----------
    file : STR
        Caminho da planilha do excel que se deseja inserir ou atualizar no db_materials.tb_materials.
    modo_up : TYPE
        Modo de operação TRUE para atualização somente e False para cadastro novo.

    Returns
    -------
    None.

    """
    pd_wb = ExcelFile(file)
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=0, header=None)#remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)
    #modo_up = True #Seleciona o modo update das informações

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=root;PASSWORD=lembrei")#Login master
    cursor = con.cursor()
    
    for row in pd_sheet.iterrows():
        suporte = [row[1][0],row[1][1],row[1][2],row[1][3],row[1][4],row[1][5],row[1][6]]
        
        cursor.execute(f"SELECT tb_psup_code FROM tb_primary_suports WHERE tb_psup_code = '{row[1][0]}'")
        sups = cursor.fetchone()
        
        if not(sups):
            try:
                cursor.execute(f"""INSERT INTO tb_primary_suports (tb_psup_code,tb_psup_pt_desc,tb_psup_eng_desc,tb_psup_h,tb_psup_l,tb_psup_weight,
                               tb_psup_dimension) VALUES ('{suporte[0]}','{suporte[1]}','{suporte[2]}','{suporte[3]}','{suporte[4]}',
                                                         '{suporte[5]}','{suporte[6]}')""")
            except Exception as Ex:
                print(Ex)
    con.commit()
    
def update_db_materials_andritz(file):
    """
    Essa função atualiza erros no banco de dados, o template de input dee ser uma planilha do excel

    Returns
    -------
    None.

    """
    pd_wb = ExcelFile(file)
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=1, header=None)#remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=root;PASSWORD=lembrei")#Login master
    cursor = con.cursor()
    
    for row in pd_sheet.iterrows():
        s = [row[1][0],row[1][1],row[1][2],row[1][3],row[1][4],row[1][5],row[1][6],row[1][7],row[1][8],
             row[1][9],row[1][10],row[1][11],row[1][12]]

        cursor.execute(f"SELECT material_code FROM tb_material WHERE material_code = '{row[1][0]}'")
        sups = cursor.fetchone()
    
        if not(sups):
            try:
                cursor.execute(f"""INSERT INTO tb_material (material_code,material_long_desc,material_short_desc,material_unit,
                               material_unit_buy,material_dimension,material_weight,material_manufacturer,material_supplier,family_id,
                               material_extra_1,material_extra_2,material_extra_3) VALUES ('{s[0]}','{s[1]}','{s[2]}','{s[3]}','{s[4]}','{s[5]}','{s[6]}',
                                                                                           '{s[7]}','{s[8]}','{s[9]}','{s[10]}','{s[11]}','{s[12]}')""")
            except Exception as Ex:
                print(Ex)
        else:
            try:
                querry = f"""update tb_material set
                        material_long_desc = '{s[1]}', 
                        material_short_desc = '{s[2]}',
                        material_unit = '{s[3]}',
                        material_unit_buy = '{s[4]}', 
                        material_dimension = '{s[5]}', 
                        material_weight = {s[6]},
                        material_manufacturer = '{s[7]}',
                        material_supplier = '{s[8]}',
                        family_id = '{s[9]}',
                        material_extra_1 = '{s[10]}',
                        material_extra_2 = '{s[11]}',
                        material_extra_3 = '{s[12]}'
                        where material_code = '{s[0]}'"""
                cursor.execute(querry)
            except Exception as Ex:
                print(Ex)
        
    con.commit()
        
def insert_db_materials(file):
    pd_wb = ExcelFile(file)
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=0, header=None)#remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=root;PASSWORD=lembrei")#Login master
    cursor = con.cursor()
    
    for row in pd_sheet.iterrows():
        s = [row[1][0],row[1][1],row[1][2],row[1][3],row[1][4],row[1][5],row[1][6],
             '','','','','','']
        
        cursor.execute(f"SELECT material_code FROM tb_material WHERE material_code = '{row[1][0]}'")
        sups = cursor.fetchone()
        
        if not(sups):
            try:
                cursor.execute(f"""INSERT INTO tb_material (material_code,material_long_desc,material_short_desc,material_unit,
                               material_unit_buy,material_dimension,material_weight,material_manufacturer,material_supplier,family_id,
                               material_extra_1,material_extra_2,material_extra_3) VALUES ('{s[0]}','{s[1]}','{s[2]}','{s[3]}','{s[4]}',
                                                                                           '{s[5]}','{s[6]}','{s[7]}','{s[8]}','{s[9]}',
                                                                                           '{s[10]}','{s[11]}','{s[12]}')""")
            except Exception as Ex:
                print(Ex)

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
        if 'IEBST' in code:
            redu_code = code.replace('IEBST', 'EBST')
        else:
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
file = r"P:\TRANSF\RMO\Suportes_Luiz.xlsx"#"INSERIR ARQUIVO"
pd_wb = ExcelFile(file)
pd_sheet = read_csv(file, sep=';', header=None, skiprows=1)
pd_sheet = pd_wb.parse(sheet_name=0, skiprows=0, header=None)#remove a header
pd_sheet.fillna('-', inplace=True)
pd_sheet.drop_duplicates([0], keep="last", inplace=True)
pd_sheet.reset_index(drop=True, inplace=True)
#Corrigir as posições caso necessário, mapa long_desc = en e short_desc = pt.
dict_map = {'material_code':0, 'family_name':1, 'material_long_desc':2, 'material_short_desc':3, 'material_dimension':[4,11], 
            'material_weight':6}

#Seleciona todas as familias.
#Selecionar banco e servidor.
#con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_andritz;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")#Login do SEA
#con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials_mapa;USER=root;PASSWORD=lembrei")#Login master
#con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials_mapa;USER=root;PASSWORD=lembrei")#login master
#Selecionar servidor e banco de acordo com projeto e finalidade.
#devel = teste; mysql = Produção; db_materials = A1; db_materials_andritz = Andritz, db_materials_mapa = Mapa.
con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_materials;USER=root;PASSWORD=lembrei")#Login master
cursor = con.cursor()
#Seleciona as familias
famis = ''
for fami in set(pd_sheet[dict_map['family_name']]):
    famis += ", '"+fami+"'"
famis = famis[2:]
cursor.execute(f"select family_name, family_id from tb_family where family_name in ({famis})")
family_map = {x[0]:x[1] for x in cursor.fetchall()}
new_family = []
for fami in set(pd_sheet[dict_map['family_name']]):
    if fami not in family_map:
        new_family.append(fami)
#Seleciona os materiais.
codes = ''
for code in pd_sheet[dict_map['material_code']]:
    codes += ", '"+code+"'"
codes = codes[2:]
cursor.execute(f"select material_code, material_extra_1 from tb_material where material_code in ({codes}) or material_extra_1 in ({codes})")
old_codes = [x[0] if x[1] == '-' else x[1] for x in cursor.fetchall()]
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
        cursor.execute(f'delete from tb_material where material_id={row[0]}')
        con.commit()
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
    material_weight = verifica_valor(material_weight, float)
    if type(material_weight) != float:
        material_weight = 0.0
    family_id = family_map[row[dict_map['family_name']]]
    if material_extra_1 != '-':
        cursor.execute(f"select material_id from tb_material where material_extra_1 = '{material_extra_1}'")
    else:
        cursor.execute(f"select material_id from tb_material where material_code = '{material_code}'")
    material_id = cursor.fetchone()
    if not material_id:
        text = f"""insert into tb_material (material_code, material_long_desc, material_short_desc, material_unit, 
        material_unit_buy, material_dimension, material_weight, family_id, material_extra_1,
        material_manufacturer, material_supplier, material_extra_2, material_extra_3) 
        values ('{material_code}','{material_long_desc}','{material_short_desc}','{material_unit}','{material_unit_buy}','{material_dimension}',
        {material_weight},{family_id}, '{material_extra_1}', ' ', ' ', ' ', ' ')"""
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
        material_extra_1 = '{row[8]}',
        material_manufacturer = '{row[9]}',
        material_supplier = '{row[10]}',
        material_extra_2 = ' ',
        material_extra_3 = ' '
        where material_id = {material_id[0]}"""
        cursor.execute(text)
    con.commit()
    print((index+1)/len(pd_sheet))