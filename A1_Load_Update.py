# -*- coding: utf-8 -*-
"""
Created on Thu Jul  2 15:04:34 2020

@author: marcelo.filho
"""

# Module Imports
import mariadb
import sys

# Connect to MariaDB Platform
try:
    conn = mariadb.connect(
        user="root",
        password="lembrei", #Melhor senha, essa é braba
        host="127.0.0.1",
        port=3306,
        database="db_a1_load")
except mariadb.Error as e:
    print(f"Error connecting to MariaDB Platform: {e}")
    sys.exit(1)

# Get Cursor
cur = conn.cursor()

#import textract
#text = textract.process("U:/a1_load_new/A1_LOAD_marcelo_filho/STL202.pdf")
#print(text)

import xlrd
FILE = "P:/PRJ/OS/CC 060-314 Padrões_de_Suporte_de_Tubulação/05_Mecanica/01_CADERNO DE SUPORTE PADRÃO/DC POR SUPORTE.xlsx"
book = xlrd.open_workbook(FILE) #abre a workbook que contém o arquivo
rel = book.sheet_by_index(5)
linha = [] # Cria a lista da linha em questão pela primeira vez

for i in range(1,rel.nrows):
    sup = rel.cell(rowx=i, colx=0).value
    dc = rel.cell(rowx=i, colx=1).value
    if len(linha) == 0:
        linha.append(sup) # Insere na linha o suporte
    linha.append(dc)
    if i<rel.nrows:
        if sup != rel.cell(rowx=i+1, colx=0).value: # Se a próxima linha conter o mesmo código, incrementa um DC
            for i in range(16):
                if i>=len(linha):
                    linha.append("")
            try:
                cur.execute(f"""INSERT INTO Tb_sup_dc (Tb_sub_dc_sup,Tb_sup_dc_dc_01,Tb_sup_dc_dc_02,Tb_sup_dc_dc_03,Tb_sup_dc_dc_04,Tb_sup_dc_dc_05,
                                Tb_sup_dc_dc_06,Tb_sup_dc_dc_07,Tb_sup_dc_dc_08,Tb_sup_dc_dc_09,Tb_sup_dc_dc_10,Tb_sup_dc_dc_11,Tb_sup_dc_dc_12,
                                Tb_sup_dc_dc_13,Tb_sup_dc_dc_14,Tb_sup_dc_dc_15) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",linha)
            except:
                next
            linha = [] # Reseta a linha
        else:
            next
    else:
        for i in range(16):
            if i>=len(linha):
                linha.append("")
        try:
            cur.execute(f"""INSERT INTO Tb_sup_dc (Tb_sub_dc_sup,Tb_sup_dc_dc_01,Tb_sup_dc_dc_02,Tb_sup_dc_dc_03,Tb_sup_dc_dc_04,Tb_sup_dc_dc_05,
                            Tb_sup_dc_dc_06,Tb_sup_dc_dc_07,Tb_sup_dc_dc_08,Tb_sup_dc_dc_09,Tb_sup_dc_dc_10,Tb_sup_dc_dc_11,Tb_sup_dc_dc_12,
                            Tb_sup_dc_dc_13,Tb_sup_dc_dc_14,Tb_sup_dc_dc_15) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",linha)
        except:
            next
        linha = [] # Reseta a linha

cur.close()


arq = "U:/A1PCP/41161167978759002915550030000009661006511041.xml"
import xmltodict

with open(arq) as arquivo:
    doc = xmltodict.parse(arq)
    print(doc["nfeProc"]["NFe"]["infNFe"]["ide"]["cUF"])