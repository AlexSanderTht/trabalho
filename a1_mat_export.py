# -*- coding: utf-8 -*-
"""
Created on Wed Jul 17 16:18:13 2019

@author: luiz.rocha
"""
from pyodbc import connect
from csv import writer
from weba1.settings import host_intra, password_intra, user_intra

def rmv_dup(text):
    """
    Adiciona 'GENÉRICOS' na lista de remoção e remove a primeira parte do texto caso exista alguma repetição com a segunda parte.
    """
    text_list = text.split(",")
    if "GENÉRICOS" in text_list[0]:
        text_list[0] = ""
    for rmv_str in text_list[1].split(" "):
        if rmv_str in text_list[0]:
            text_list[0] = ""
    text2 = ""
    for sub_str in text_list:
        sub_str = sub_str.strip(" ")
        text2+= sub_str+" "
    return text2.strip(" ")
    

def lista_mat():
    """
    Retorna todos os materiais do db_mat.
    """
    #file1 = r"U:\Programas\A1MatExport\Exportacao_Mysql.csv"
    #file2 = r"U:\Programas\A1MatExport\A1MatMetalica.csv"
    #file3 = r"U:\Programas\A1MatExport\DetRefUpdate.csv"
    file1 = r"P:\SEA\PDMS\ADM\A1MAT_IMPORTACOES\Exportacao_Mysql.csv"
    file2 = r"P:\SEA\PDMS\ADM\A1MAT_IMPORTACOES\A1MatMetalica.csv"
    file3 = r"P:\SEA\PDMS\ADM\A1MAT_IMPORTACOES\DetRefUpdate.csv"
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")
    cursor = con.cursor()
    cursor.execute("select * from tb_material inner join tb_family on  tb_material.family_id = tb_family.family_id")
    lista1 = []
    lista2 = []
    for valores in cursor.fetchall():
        if "MPAE" == valores[1][:4] or "T" == valores[1][:1]:
            if "TTU" in valores[1][:3]:
                lista1.append((valores[1],f"CMPT-{valores[1][:5]}",f"A1-{valores[1]}",f"Uweight ({str(valores[7]/1000).replace(',','.')})"))
            else:
                lista1.append((valores[1],f"CMPT-{valores[1][:5]}",f"A1-{valores[1]}",f"Cweight ({str(valores[7]).replace(',','.')})"))
        family_name = valores[-1]
        lista = list(valores[1:-3])
        lista.insert(-3, family_name)
        lista2.append(lista)
    with open(file1, 'w', newline='') as f1:
        c1 = writer(f1, delimiter=";")
        for row in lista1:
            c1.writerow([value for value in row])

    with open(file2, 'w', newline='') as f2:
        c2 = writer(f2, delimiter=";")
        for row in lista2:
            c2.writerow([value for value in row])
    #Lista com todas as combinações de materiais.
    for mode in ("w", "a"):
        if mode == "w":
            id_list = [(5298, "T", "")]
        elif mode == "a":
            id_list = [(77403, "MPAE", "CONJUNTO PARAFUSO ESTOJO,")]
        lista3 = []
        i=0
        while i < len(id_list):
            print(i)
            cursor.execute("""select rule_id, rule_code, rule_name from tb_rule where rule_owner=?""", id_list[i][0])
            rule_itens = cursor.fetchall()
            if rule_itens:
                for ids, code, name in rule_itens:
                    if "-" in code:
                        cursor.execute("""select item_code, item_name from tb_rule_item where rule_id=?""", ids)
                        rule_itens2 = cursor.fetchall()
                        if rule_itens2:
                            for code2, name2 in rule_itens2:
                                code = id_list[i][1]+code2
                                name = id_list[i][2]+name2+","
                                if len(code) < 9:
                                    id_list.append((ids, code, name))
                                elif len(code) == 9:
                                    lista3.append((code, rmv_dup(name)))
                    else:
                        code = id_list[i][1]+code
                        name = id_list[i][2]+name+","
                        if len(code) < 9:
                            id_list.append((ids, code, name))
                        elif len(code) == 9:
                            lista3.append((code, rmv_dup(name)))
            i+=1
        with open(file3, mode, newline='') as f3:
            c3 = writer(f3, delimiter=";")
            for row in lista3:
                c3.writerow([value.replace('"', "''") for value in row])

    con.close()
lista_mat()
