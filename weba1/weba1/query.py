# -*- coding: utf-8 -*-
"""
Created on Tue Jan 12 08:37:47 2021

@author: luiz.rocha
"""

#Arquivo contendo todas as querys


from pyodbc import connect, IntegrityError

class Query:
    def __init__(self, con, table='', primary_key='', unique_keys=[], data={}, default_keys=[], table_son={},
                 inner_tables=''):
        """
        Cria o objeto com os dados para manipulação do banco de dados.

        Parameters
        ----------
        con : str
            Conector utilizado. 'DRIVER={SQL Server};SERVER=SQLEXPRESS;DATABASE=db;USER=;PASSWORD='
        table : str, optional
            Nome da tabela de referência. 'tb_cadastro'
        primary_key : str, optional
            Chave primária da tabela. 'tb_cd_id'
        unique_keys : list, optional
            Lista contendo strings com as colunas que são valores unicos na tabela. ['tb_cd_col1', 'tb_cd_col2']
        data : dict, optional
            Dicionário contendo como chave o nome da coluna e seu respectivo valor. {'tb_cd_col1':2, 'tb_cd_col2':'abc'}
        default_keys : list, optional
            Lista de colunas da tabela.
        table_son : dict, optional
            Dicionário contendo como chave o nome da tabela filha e respectiva chave estrangeira. {'tb_login':'tb_cd_id'}
            Se a tabela tiver files o elemento não é deletado
        inner_tables : str, optional
            String contendo a as tabelas conectadas.

        """
        self.connector = con
        self.table = table
        self.primary_key = primary_key
        self.unique_keys = unique_keys
        self.default_keys = default_keys
        self.data = self.check_keys(data)
        self.table_son = table_son
        self.inner_tables = inner_tables
        self.id = self.get_element_id()

    def execute(self, query):
        """
        Executa a query fornecida.
        """
        con = connect(self.connector)
        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha em {self.table} ao executar a query: {query}', e)
        con.commit()#
        con.close()

    def select_one(self, query):
        """
        Retorna uma linha do dado encontrado.
        """
        con = connect(self.connector)
        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha em {self.table} ao executar a query: {query}', e)
        data = cursor.fetchone()#
        con.close()
        return data

    def select_all(self, query):
        """
        Retorna todas as linhas do dado encontrado.
        """
        con = connect(self.connector)
        cursor = con.cursor()
        try:
            cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha em {self.table} ao executar a query: {query}', e)
        data = cursor.fetchall()#
        con.close()
        return data

    def check_keys(self, data):
        """
        Verifica se todas as chaves estão corretas, se não retorna erro.
        """
        if not data:
            return None
        lost_keys = [key for key in self.unique_keys if key not in data]
        wrong_keys = [key for key in data if key not in self.default_keys]
        null_keys = [key for key in data if key in self.unique_keys and (data[key] == 'NULL' or data[key] == None)]
        if wrong_keys or lost_keys or null_keys:
            raise Exception((f' As seguintes chaves não estão conforme o padrão da tabela {self.table}: {wrong_keys},'
                             f' o padrão da tabela é {self.default_keys}'),
                            (f' As seguintes chaves estão faltando em {self.table}: {lost_keys},'
                             f' as chaves unicas são {self.unique_keys}'),
                            (f' O valor das seguintes chaves não podem ser nulas {null_keys}')
                            )
        else:
            return data

    def get_element_id(self):
        """
        Busca o id do elemento criado
        """
        if not self.data:
            return None
        where_string = ''
        for unique_key in self.unique_keys:
            if self.data.get(unique_key, '') == 'NULL':
                where_string += f"{unique_key} IS {self.data.get(unique_key, '')} AND "
            else:
                where_string += f"{unique_key} = '{self.data.get(unique_key, '')}' AND "
        where_string = where_string[:-5]
        element_query = f'SELECT {self.primary_key} FROM {self.table} WHERE {where_string}'
        data = self.select_one(element_query)
        if data:
            elment_id = data[0]
        else:
            elment_id = None
        return elment_id

    def create_insert(self):
        """
        Cria a query de insert e update, executa as querys.
        """
        insert_columns = ''
        insert_values = ''
        update_values_columns = ''
        for key, value in self.data.items():
            insert_columns += f'{key}, '
            if value == 'NULL':
                insert_values += f"{value}, "
            else:
                insert_values += f"'{value}', "
            if key not in self.unique_keys:
                if value == 'NULL':
                    update_values_columns += f"{key}={value}, "
                else:
                    update_values_columns += f"{key}='{value}', "
        # Remove a virgua e o espaço que estão sobrando.
        update_values_columns = update_values_columns[:-2]
        insert_values = insert_values[:-2]
        insert_columns = insert_columns[:-2]
        # Cria as querys.
        if self.id == None:
            insert_query = f"INSERT INTO {self.table} ({insert_columns}) VALUES ({insert_values})"
            self.execute(insert_query)
            self.id = self.get_element_id()
            status = 'foi inserida'
        elif self.unique_keys != self.default_keys:
            update_query = f"UPDATE {self.table} SET {update_values_columns} where {self.primary_key}={self.id}"
            self.execute(update_query)
            status = 'foi alterada'
        else:
            status = 'não pode ser alterada'
        return status, self.id

    def create_delete(self):
        """
        Cria a query de delet, executa a query se o elemento não tiver filhos.
        """
        table_son_len = 0
        for table_son_name, foreign_key in self.table_son.items():
            table_son_query = f'SELECT * FROM {table_son_name} WHERE {foreign_key} = {self.id}'
            table_son_len = len(self.select_all(table_son_query))
            if table_son_len:
                break
        if not table_son_len:
            table_query = f'DELETE FROM {self.table} WHERE {self.primary_key} = {self.id}'
            self.execute(table_query)
            self.id = None
            status = 'foi excluida'
        else:
            status = 'não pode ser excluida, pois existem dados dependentes cadastrados.'
        return status

    def create_select(self, columns=[], search={}):
        """
        Cria a query de select all.

        Parameters
        ----------
        columns : list, optional
            Colunas que serão selecionadas. ['tb_cadastro.tb_cd_name']
        search : dict, optional
            Dicionário contendo como chave a tabela e coluna de busca e o valor buscado. {'tb_cadastro.tb_cd_col1':3}

        """
        where_string = ''
        if search:
            wrong_tables = []
            for table_column, value in search.items():
                ope1 = '='
                ope2 = 'AND'
                if type(value) == dict:
                    ope1 = value.get('ope1', ope1)
                    ope2 = value.get('ope2', ope2)
                    value = value.get('value', 'NULL')
                where_string += f"{table_column} {ope1} '{value}' {ope2} "
                #Verifica se a tabela está no inner join
                table = table_column.split('.')[0]
                if table not in self.inner_tables:
                    wrong_tables.append(table_column)
            where_string = f'where {where_string[:-5]}'
            if wrong_tables:
                raise Exception(f'As seguintes tabelas não foram encontradas {wrong_tables}')
        select_string = ''
        if columns:
            for column in columns:
                select_string += f'{column}, '
            select_string = select_string[:-2]
        else:
            select_string = '*'
        select_query = f'select {select_string} from {self.inner_tables} {where_string}'
        data = self.select_all(select_query)
        return data

class Table:
    con = 'abc'
    class Table1(Query):
        def __init__(self, data):
            self.data = data
            self.connector = Table.con
            
        @staticmethod
        def create_dict(a='NULL', b='NULL', c='NULL', **kwargs):
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (a, b, c)
            keys = ('a', 'b', 'c')
            return dict(zip(keys, values))
        
#a1pro_db = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3"
#query = "SELECT * FROM dbo.tb_os_projeto"
#query="INSERT INTO [dbo].[tb_os_projeto] (dbo.tb_os_num, dbo.tb_os_desc, dbo.tb_os_cliente, dbo.tb_os_uni_fabril, dbo.tb_os_path,"\
#               " tb_os_caracter_tag, tb_os_cod_cliente)VALUES('2140','Valmet', '','','','','')"
#query="update [dbo].[tb_os_projeto] set dbo.tb_os_num='2140', dbo.tb_os_desc='Valmet', dbo.tb_os_cliente='',
# dbo.tb_os_uni_fabril='', dbo.tb_os_path='', tb_os_caracter_tag='', tb_os_cod_cliente=''"
#a1pro_q = Query("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
#a1=a1pro_q.select(query)
#query = "delete "
