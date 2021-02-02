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

    def execute(self, query):
        self.__cursor.execute(query)
        self.__con.commit()

    def select_one(self, query):
        self.__cursor.execute(query)
        data = self.__cursor.fetchone()
        return data

    def select_all(self, query):
        #antigo select
        self.__cursor.execute(query)
        data = self.__cursor.fetchall()
        return data

    def close(self):
        self.__con.close()

    def insert(self, insert_query, update_query=''):
        status = 'falhou'
        try:
            self.execute(insert_query)
            status = 'foi inserida'
        except IntegrityError:
            self.execute(update_query)
            status = 'foi alterada'
        return status

    def create_insert(self, table, unique_key, data, owner_data=[]):
        if owner_data:
            for fk_data in owner_data:
                fk_id = self.get_element_id(fk_data['table'], fk_data['table_id_column'],
                                        fk_data['table_key'], fk_data['table_value'])
                data.update({fk_data['table_id_column']: fk_id})
        insert_columns = ''
        insert_values = ''
        update_values_columns = ''
        for key, value in data.items():
            insert_columns += f'{key}, '
            insert_values += f"'{value}', "
            if key != unique_key:
                update_values_columns += f"{key}='{value}', "
        # Remove a virgua e o espaço que estão sobrando.
        update_values_columns = update_values_columns[:-2]
        insert_values = insert_values[:-2]
        insert_columns = insert_columns[:-2]
        # Cria as querys.
        insert_query = f"INSERT INTO {table} ({insert_columns}) VALUES ({insert_values})"
        update_query = f"UPDATE {table} SET {update_values_columns} where {unique_key}='{data[unique_key]}'"
        status = self.insert(insert_query, update_query)
        return status

    def get_element_id(self, table, table_id_column, table_key, table_value):
        # Busca o id do elemento.
        table_query = f'SELECT {table_id_column} FROM {table} WHERE {table_key} = {table_value}'
        data = self.select_one(table_query)
        table_id = data[0]
        return table_id

    def create_exclude(self, table, table_id_column, table_key, table_value, list_table_son=[]):
        #Busca o id do pai
        table_id = self.get_element_id(table, table_id_column, table_key, table_value)
        #Verifica quantos filhos tem.
        table_son_len = 0
        for table_son in list_table_son:
            table_son_query = f'SELECT * FROM {table_son} WHERE {table_id_column} = {table_id}'
            self.__cursor.execute(table_son_query)
            table_son_len = len(self.__cursor.fetchall())
            if table_son_len:
                break
        if not table_son_len:
            table_query = f'DELETE FROM {table} WHERE {table_id_column} = {table_id}'
            self.execute(table_query)
            status =  'foi excluida'
        else:
            status = 'não pode ser excluida, pois existem dados dependentes cadastrados.'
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