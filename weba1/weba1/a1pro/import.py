
"""
Created on Tue Jan 12 10:14:23 2021

@author: doglas.anjos
"""
DB_SQL_SERVER ="DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3"
DB_MYSQL = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=maria.a1.ind.br;DATABASE=db_a1_pro_migrate;USER=root;PASSWORD=lembrei"
import pyodbc
import query as q


'''
def Importacao_os():
    my_sql_con = q.Query(DB_MYSQL)
    sql_server_con = q.Query(DB_SQL_SERVER)
    
    query_my_sql = "USE db_a1_pro_export"
    my_sql_con.insert(query_my_sql)
    query_my_sql = "SELECT os_numero AS numero, os_projeto AS nome, os_cliente AS cliente, os_unid_fabril AS fabr, os_cod_cliente AS cod,"\
    "os_caracter_tag AS tag, os_caminho AS caminho FROM j_os ORDER BY numero"
    list_os = my_sql_con.select(query_my_sql)
    
    for os_numero, projeto, cliente, fabrica, cod_cliente, tag, caminho in list_os:
        query = "USE [db_a1pro]"
        sql_server_con.insert(query)
        try: 
            query = f"INSERT INTO [dbo].[tb_os_projeto] (tb_os_num, tb_os_projeto, tb_os_cliente, tb_os_uni_fabril, tb_os_cod_cliente, tb_os_caracter_tag, tb_os_path, tb_os_num_proj)"\
                f"VALUES ({os_numero}, '{projeto}', '{cliente}', '{fabrica}', '{cod_cliente}', '{tag}', '{caminho}',{os_numero})"
            sql_server_con.insert(query)
        except pyodbc.IntegrityError:
            query = f"UPDATE [dbo].[tb_os_projeto] SET  tb_os_cliente ='{cliente}', tb_os_uni_fabril='{fabrica}', tb_os_cod_cliente='{cod_cliente}',"\
                f" tb_os_caracter_tag = '{tag}', tb_os_path = '{caminho}' WHERE tb_os_num = {os_numero}"
            sql_server_con.insert(query)
        '''
def Importacao_area_sub():
    my_sql_con = q.Query(DB_MYSQL)
    sql_server_con = q.Query(DB_SQL_SERVER)
    query_my_sql = "USE db_a1_pro_export"
    my_sql_con.insert(query_my_sql)

    
    query = "SELECT tb_os_num from dbo.tb_os_projeto"
    list_os = sql_server_con.sqlserver(query)
    query_my_sql = "SELECT os_numero from j_os"
    list_os = my_sql_con.select(query_my_sql)
    
    
    for num_os in list_os:
        pass
    
Importacao_os()

