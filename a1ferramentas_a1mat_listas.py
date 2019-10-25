# -*- coding: utf-8 -*-
"""
Created on Wed Oct  9 18:05:58 2019

@author: luiz.rocha
"""
from a1ferramentas_a1mat_sec import soma_mat_sec, imprimir_mat_sec
from a1ferramentas_a1lst_sec import soma_lst_sec, imprimir_lst_sec
from a1ferramentas_a1lst_pri import soma_lst_pri, imprimir_lst_pri
from pyodbc import connect

def list_db_mat(code):
    con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=a1tip;PASSWORD=yMPd4XPoEM5bed6wOUKr")
    cursor = con.cursor()
    list_group_id = []
    cursor.execute("select group_id from tb_group where group_code = 'DC-925-T02.1'")
    group_id = cursor.fetchone()[0]
    list_group_id.append((group_id, 1.0))
    cursor.execute("""select tb_group_sub.group_id, sub_qty
                      from tb_group inner join tb_group_sub 
                      on tb_group.group_id = tb_group_sub.sub_owner 
                      where tb_group.group_id = 525108""")
    for row in cursor.fetchall():
        list_group_id.append((row[0], row[1]))
    