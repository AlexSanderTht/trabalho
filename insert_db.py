# -*- coding: utf-8 -*-
"""
Created on Thu Feb 13 14:22:47 2020

@author: luiz.rocha
"""
from pandas import ExcelFile, DataFrame
from pyodbc import connect
from datetime import datetime
from weba1.geral.utils import verifica_valor
from requests import get
from a1ferramentas_a1listdoc import auth_gd
from weba1.settings import host_intra, password_intra, user_intra
def download(Nome,path,tipo_item): # Realiza o download dos documentos compactados
    
    url = f"https://greendocs.a1.ind.br/api/v2/files?NomeDocumento={Nome}&TipoItem={tipo_item}"
    req = get(url,auth=auth_gd()) # Tenta download do item no greendocs qualidade
    #print(req.text) #Imprime no console o status
    
    if req.status_code == 200 or req.status_code == 204: #Se deu boa, faz download
        url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={Nome}&TipoItem={tipo_item}'
        request1 = get(url, auth=auth_gd()) #Requisição para consulta do nome do documento
        
        #if ".zip" in request1.json()['Arquivos'][0]['Nome_Arquivo']:
        arq = path+"/"+request1.json()['Arquivos'][0]['Nome_Arquivo']
        try:
            with open(arq, 'wb') as f:
                f.write(req.content) #Escreve o conteúdo do arquivo no zip selecionado
        except Exception as Ex:
            print(Ex)
        print("Nome do arquivo: " + str(arq))
        return True #Encerra e retorna que deu certo
    
    else: #Se não funcionou o download retorna o nome e a função é chamada novamente para tentar com nome diferente
        print(f"Errado Code: {Nome} e status: {req.status_code}")

def download_greendocs(arq, destino):
    with open(arq) as tx:
        arqs = tx.readlines()
    arqs = [arq.replace('\n','') for arq in arqs if len(arq) > 5]
        
        
    tipo_item = "30024" #Tipo item dos isométricos de projeto
    num_os = "2121" #Os selecionada para os isométricos que se desejam obter
    campos = f'"Tipo_de_documento":"ISO - Desenho de Isométrico","Numero_da_OS":"{num_os}"' #Campos dos isométricos por os
    url = "https://greendocs.a1.ind.br/api/v2/items?projeto=30024&idTipoItem="+tipo_item+"&camposPesquisa={"+campos+"}&retornaMetadados=1" 
    
    r = get(url,auth=auth_gd())
    list_docs = [(x['Nome_Documento'], x['NumeroRevisao'], x['Numero_do_cliente']) for x in r.json() if x['Numero_do_cliente'] in arqs]

    for doc in list_docs:
        download(doc[0],destino,30024)
        

def insert_new_codes(path):  # Função para cadastrar os 'new_codes' em listas de primários
    if '.xlsx' in path:
        pd_wb = ExcelFile(path)
        pd_sheet = pd_wb.parse(sheet_name=0,skiprows=1, header=None)
    elif '.txt' in path:
        #Carrega o arquivo de faltantes.
        arq_rows = open(path, encoding="utf8").readlines()
        rows = [[y.strip() for y in x.split(";") if y != "\n"] for x in arq_rows if x != arq_rows[0]]
        header = [y.strip() for y in arq_rows[0].split(";") if y != "\n"]
        
        pd_sheet = DataFrame(rows[:], columns=None)
    else:
        return
    
    # Caminho para dumps: P:\APL\SEA\Dumps\db_materials_tb_material_del_07_04_2021.sql
    if input('Fez o dump? (Y/N)') == 'Y':
        # Deixar server 'devel' para testes antes de enviar ao servidor não esqueça de fazer DUMP do banco
        con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")
        cursor = con.cursor()
    
        #Lista de suportes primários faltantes.
        for index, row in pd_sheet.iterrows():
            cursor.execute("select tb_psup_pk from tb_primary_suports where tb_psup_code =?", row[0])
            key = cursor.fetchone()
            peso = verifica_valor(row[5], float)
            
            if type(peso) != float:
                peso = 0.0
            peso = round(peso, 2)
            if not key:
                cursor.execute(f"""insert into tb_primary_suports (tb_psup_code, tb_psup_pt_desc, tb_psup_eng_desc,
                                    tb_psup_h, tb_psup_l, tb_psup_weight, tb_psup_dimension)
                                   values ('{row[0]}','{row[1]}','{row[2]}', {int(row[3])}, {int(row[4])}, {(peso)}, '{row[6]}')""")
                
            else:
                cursor.execute(f"""update tb_primary_suports set tb_psup_pt_desc = '{row[1]}', 
                               tb_psup_eng_desc = '{row[2]}', tb_psup_weight = {peso} where tb_psup_code = '{row[0]}'""")
            con.commit()
    else:  # Fornece o caminho para realização do Dump
        date = datetime.strftime(datetime.now(),'%d_%M_%Y')
        print(f'Faz dump no caminho: P:\APL\SEA\Dumps\db_materials_tb_material_del_{date}.sql')

def material_extra_1_weight(path):
    pd_wb = ExcelFile(path)
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=1, header=None) #remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials_andritz;USER="+user_intra+";PASSWORD="+password_intra+"")#Login master
    cursor = con.cursor()

    for row in pd_sheet.iterrows():
        cursor.execute(f"SELECT * FROM db_materials_andritz.tb_material where material_code = '{row[1][0]}';")
        if cursor.fetchone():
            querry = f"update tb_material set material_extra_1 = '{row[1][1]}' where material_code = '{row[1][0]}'"
            cursor.execute(querry)

    con.commit()


def consulta_verify(plan):
    pd_wb = ExcelFile(plan)
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=1, header=None) #remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)
    #modo_up = True #Seleciona o modo update das informações

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials_andritz;USER="+user_intra+";PASSWORD="+password_intra+"")#Login master
    cursor = con.cursor()

    for row in pd_sheet.iterrows():
        cursor.execute(f"SELECT * FROM db_materials_andritz.tb_material where material_code = '{row[1][0]}';")
        print(cursor.fetchone())
        querry = f"update tb_material set material_extra_1 = '{row[1][7]}' where material_code = '{row[1][0]}'"
        cursor.execute(querry)
    con.commit()

    
def material_weight(path):  # Recebe códigos egera planilha no caminho fornecido
    conn = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials_andritz;USER="+user_intra+";PASSWORD="+password_intra+"")
    cur = conn.cursor()
    cur.execute("SELECT material_code,material_weight,material_extra_1 FROM tb_material")
    codes = cur.fetchall()
    codigos = [[code[2], code[1]] if (code[2] != '-' and code[2] != None) else [code[0],code[1]] for code in codes] #list Comprehension
    df = DataFrame(codigos,columns=['material_code', 'material_weight'])
    df.to_excel(path,index=False)
    
def material_code(plan):
    """
    Se já estiver cadastrado, não muda
    Se não estiver, cadastra, mas 
    Returns
    -------
    None. Mas realiza cadastros e atualizações de itens no banco de dados

    """
    pd_wb = ExcelFile(plan)
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=1, header=None) #remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)
    #modo_up = True #Seleciona o modo update das informações

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials_andritz;USER="+user_intra+";PASSWORD="+password_intra+"")#Login master
    cursor = con.cursor()

    for row in pd_sheet.iterrows():
        dim = row[1][4] if row[1][5] == '-' else row[1][4]+' X '+row[1][5]
        
        #cursor.execute(f"SELECT family_id FROM tb_family WHERE family_name = '{row[1][1]}'")
        #if cursor.fetchone():
        #    family = cursor.fetchone()
        #else:
        family = row[1][1]
        mat = [row[1][0], row[1][2], row[1][3], 'PÇ', 'PÇ', dim, row[1][6], '', '', family, row[1][7], '', '']
        print(mat)
        cursor.execute(f"SELECT material_code FROM tb_material WHERE material_extra_1 = '{mat[10]}'")
        sups = cursor.fetchone()
        
        if len(sups) < 3:
            try:
                cursor.execute(f"""INSERT INTO tb_material (material_code,material_long_desc,material_short_desc,material_unit,
                               material_unit_buy,material_dimension,material_weight,material_manufacturer,material_supplier,family_id,
                               material_extra_1,material_extra_2,material_extra_3) VALUES ('{mat[0]}','{mat[1]}','{mat[2]}','{mat[3]}','{mat[4]}','{mat[5]}',
                                                                                          '{mat[6]}','{mat[7]}','{mat[8]}','{mat[9]}','{mat[10]}','{mat[11]}','{mat[12]}')""")
            except Exception as Ex:
                print(Ex)
                print(row)
        
        else:
            try:
                querry = f"""update tb_material set
                            material_code = '{mat[0]}',
                            material_long_desc = '{mat[1]}', 
                            material_short_desc = '{mat[2]}',
                            material_unit = '{mat[3]}',
                            material_unit_buy = '{mat[4]}', 
                            material_dimension = '{mat[5]}', 
                            material_weight = {mat[6]},
                            material_manufacturer = '{mat[7]}',
                            material_supplier = '{mat[8]}',
                            family_id = '{mat[9]}',
                            material_extra_2 = '{mat[11]}',
                            material_extra_3 = '{mat[12]}'
                            where material_extra_1 = '{mat[10]}'"""
                cursor.execute(querry)
            except:
                print(querry)
    
    con.commit()
    

def insert_mat(file):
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
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=1, header=None)#remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)
    #modo_up = True #Seleciona o modo update das informações

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")#Login master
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
    
def update_db_materials(file,db):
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

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE="+db+";USER="+user_intra+";PASSWORD="+password_intra+"")#Login master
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
            continue #Não atualiza para não interferir em romaneios da fábrica
            '''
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
            '''
        
    con.commit()
    con.close()
        
def insert_db_materials(file):
    pd_wb = ExcelFile(file)
    pd_sheet = pd_wb.parse(sheet_name=0, skiprows=1, header=None)#remove a header
    pd_sheet.fillna('-', inplace=True)
    pd_sheet.drop_duplicates([0], keep="last", inplace=True)
    pd_sheet.reset_index(drop=True, inplace=True)

    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")#Login master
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

