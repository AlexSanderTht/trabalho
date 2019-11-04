# -*- coding: utf-8 -*-
"""
Created on Wed Jul 17 16:18:13 2019

@author: luiz.rocha
"""
from pyodbc import connect
from csv import writer


def lista_mat():
    """
    Retorna todos os materiais do db_mat.
    """
    file1 = r"U:\Programas\A1MatExport\Exportacao_Mysql.csv"
    file2 = r"U:\Programas\A1MatExport\A1MatMetalica.csv"
    file3 = r"U:\Programas\A1MatExport\DetRefUpdate.csv"
    #file1 = r"P:\SEA\PDMS\ADM\A1MAT_IMPORTACOES\Exportacao_Mysql.csv"
    #file2 = r"P:\SEA\PDMS\ADM\A1MAT_IMPORTACOES\A1MatMetalica.csv"
    file3 = r"P:\SEA\PDMS\ADM\A1MAT_IMPORTACOES\DetRefUpdate.csv"
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    cursor.execute("select * from tb_material inner join tb_family on  tb_material.family_id = tb_family.family_id")
    lista1 = []
    lista2 = []
    lista3 = []
    for valores in cursor.fetchall():
        """
        if "MPAE" == valores[1][:4] or "T" == valores[1][:1]:
            if "TTU" in valores[1][:3]:
                lista1.append((valores[1],f"CMPT-{valores[1][:5]}",f"A1-{valores[1]}",f"Uweight ({str(valores[7]/1000).replace(',','.')})"))
            else:
                lista1.append((valores[1],f"CMPT-{valores[1][:5]}",f"A1-{valores[1]}",f"Cweight ({str(valores[7]).replace(',','.')})"))
        """
        if "MPAE" == valores[1][:4]:
            lista3.append((valores[1][:9], valores[2].split("X")[0]))
        elif "T" == valores[1][:1]:
            lista3.append((valores[1][:9], valores[2].split("DN")[0]))        
        family_name = valores[-1]
        lista = list(valores[1:-3])
        lista.insert(-3, family_name)
        lista2.append(lista)
    lista3 = set(lista3)
    con.close()
    with open(file1, 'w', newline='') as f1:
        c1 = writer(f1, delimiter=";")
        for row in lista1:
            c1.writerow([value for value in row])

    with open(file2, 'w', newline='') as f2:
        c2 = writer(f2, delimiter=";")
        for row in lista2:
            c2.writerow([value for value in row])
    
    #Consultar todos os códigos no banco.
    with open(file3, 'w', newline='') as f3:
        c3 = writer(f3, delimiter=";")
        for row in lista3:
            c3.writerow([value for value in row])

    
lista_mat()
