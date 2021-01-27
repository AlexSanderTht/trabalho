# -*- coding: utf-8 -*-
"""
Created on Tue Jan 12 08:37:47 2021

@author: luiz.rocha
"""

#Arquivo contendo todas as querys



from pyodbc import connect, IntegrityError
from django.http import HttpResponse

class Query:
    def __init__(self, con):
        self.__con = connect(con)
        self.__cursor = self.__con.cursor()

    def insert(self, table, data):
        insert_columns = ''
        insert_values = ''
        update_values_columns = ''
        for key, value in data.items():
            insert_columns += f'{key}, '
            insert_values += f"'{value}', "
            if key != list(data.keys())[0]:
                update_values_columns += f"{key}='{value}', "
        insert_query = f"INSERT INTO {table} ({insert_columns[:-2]}) VALUES ({insert_values[:-2]})"
        update_query = f"UPDATE {table} SET {update_values_columns[:-2]} where {list(data.keys())[0]}='{list(data.values())[0]}'"
        status = 'falhou'
        try:
            self.__cursor.execute(insert_query)
            self.__con.commit()
            status = 'foi inserida'
        except IntegrityError:
            self.__cursor.execute(update_query)
            self.__con.commit()
            status = 'foi alterada'
        self.__con.close()
        return status
        
    def select(self, query):
        self.__cursor.execute(query)
        key = self.__cursor.fetchall()
        self.__con.close()
        return key

    def exclude(self, table, table_id_column, table_son, data):
        #Busca o id do pai
        table_query = f'SELECT {table_id_column} FROM {table} WHERE {list(data.keys())[0]} = {list(data.values())[0]}'
        self.__cursor.execute(table_query)
        table_id = self.__cursor.fetchone()[0]
        #Verifica quantos filhos tem.
        table_son_query = f'SELECT * FROM {table_son} WHERE {table_id_column} = {table_id}'
        self.__cursor.execute(table_son_query)
        table_son_len = len(self.__cursor.fetchall())
        if not table_son_len:
            table_query = f'DELETE FROM {table} WHERE {table_id_column} = {table_id}'
            self.__cursor.execute(table_query)
            self.__con.commit()
            status =  'foi excluida'
        else:
            status = 'não foi excluida'
        self.__con.close()
        return status
    
#a1pro_db = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3"
#query = "SELECT * FROM dbo.tb_os_projeto"
#query="INSERT INTO [dbo].[tb_os_projeto] (dbo.tb_os_num, dbo.tb_os_desc, dbo.tb_os_cliente, dbo.tb_os_uni_fabril, dbo.tb_os_path,"\
#               " tb_os_caracter_tag, tb_os_cod_cliente)VALUES('2140','Valmet', '','','','','')"
#query="update [dbo].[tb_os_projeto] set dbo.tb_os_num='2140', dbo.tb_os_desc='Valmet', dbo.tb_os_cliente='',
# dbo.tb_os_uni_fabril='', dbo.tb_os_path='', tb_os_caracter_tag='', tb_os_cod_cliente=''"
#a1pro_q = Query("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
#a1=a1pro_q.select(query)
#query = "delete "