# -*- coding: utf-8 -*-
"""
Created on Tue Jan 12 08:37:47 2021

@author: luiz.rocha
"""

#Arquivo contendo todas as querys


from pyodbc import connect
from os import path as ospath
import pandas as pd
import numpy as np

from .ferramentas import Ferramentas

class Query:
    def __init__(self, connector, table='', primary_key='', unique_keys=[], data={}, default_keys=[], table_son={},
                 inner_tables=''):
        """
        Cria o objeto com os dados para manipulação do banco de dados.

        Parameters
        ----------
        connector : str
            Conector utilizado. 'DRIVER={SQL Server};SERVER=SQLEXPRESS;DATABASE=db;USER=;PASSWORD='
        table : str, optional
            Nome da tabela de referência. 'tb_cadastro'
        primary_key : str, optional
            Chave primária da tabela. 'tb_cd_id'
        unique_keys : list, optional
            Lista contendo strings com as colunas que são valores unicos na tabela. ['tb_cd_col1', 'tb_cd_col2']
        default_keys : list, optional
            Lista de colunas da tabela.
        table_son : dict, optional
            Dicionário contendo como chave o nome da tabela filha e respectiva chave estrangeira. {'tb_login':'tb_cd_id'}
            Se a tabela tiver files o elemento não é deletado
        inner_tables : str, optional
            String contendo a as tabelas conectadas.

        """
        self.connector = connector
        self.con = None
        self.cursor = None
        self.connect()
        self.table = table
        self.primary_key = primary_key
        self.unique_keys = unique_keys
        self.default_keys = default_keys
        self.table_son = table_son
        self.inner_tables = inner_tables

    def connect(self):
        """
        Cria uma nova conexão com o banco.
        """
        if not self.con or not self.cursor:
            self.con = connect(self.connector)
            self.cursor = self.con.cursor()

    def disconnect(self):
        """
        Encerra a conexão com o banco.
        """
        if self.con:
            self.con.close()
            self.con = None
            self.cursor = None

    def execute(self, query):
        """
        Executa a query fornecida.
        """
        try:
            self.cursor.execute(query)
        except Exception as e:
            raise Exception(f'Falha em {self.table} ao executar a query: {query}', e)

    def commit(self, query):
        """
        Insere o dado fornecido e retorna o id.
        """
        self.execute(query)
        q_id = self.cursor.fetchone()
        self.con.commit()
        # Se não encontrar o id então retorna 0.
        if q_id:
            return q_id[0]
        return 0

    def select_one(self, query):
        """
        Retorna uma linha do dado encontrado.
        """
        self.execute(query)
        columns = [column[0] for column in self.cursor.description]
        data = self.cursor.fetchone()
        # Series do pandas.
        if not data:
            return pd.Series(dtype=int)
        srs_data = pd.Series(tuple(data), index=columns)
        return srs_data

    def get_dtype(self):
        """
        Retorna um dicionário com as colunas do banco e o tipo de dado. {coluna1: int, coluna2: str}
        """
        self.execute(f'select * from {self.table}')
        dtype = {column[0]: column[1] for column in self.cursor.description}
        return dtype

    def select_all(self, query):
        """
        Retorna todas as linhas do dado encontrado.
        """
        self.execute(query)
        columns = [column[0] for column in self.cursor.description]
        data = self.cursor.fetchall()
        # DataFrame do pandas.
        if not data:
            return pd.DataFrame({})
        df_data = pd.DataFrame([tuple(x) for x in data], columns=columns)
        return df_data

    def check_keys(self, data):
        """
        Verifica se todas as chaves estão corretas, se não retorna erro.

        data : DataFrame
            Dataframe com os dados.
        """
        # Obtém as colunas exceto a coluna da chave primária.
        columns = [x for x in data.columns if x != self.primary_key]
        # Verifica se as colunas unícas estão no dado.
        lost_keys = [key for key in self.unique_keys if key not in columns]
        # Verifica se as colunas padrão estão no dado.
        wrong_keys = [key for key in columns if key not in self.default_keys]
        # Verifica se tem algum valor nulo nas colunas unícas.
        null_keys = [key for key in columns if key in self.unique_keys and data[key].isin(['NULL']).any()]
        if wrong_keys or lost_keys or null_keys:
            raise Exception((f' As seguintes chaves não estão conforme o padrão da tabela {self.table}: {wrong_keys},'
                             f' o padrão da tabela é {self.default_keys}'),
                            (f' As seguintes chaves estão faltando em {self.table}: {lost_keys},'
                             f' as chaves unicas são {self.unique_keys}'),
                             f' O valor das seguintes chaves não podem ser nulas {null_keys}'
                            )

    def get_element_id(self, row):
        """
        Busca o id do elemento criado

        row : dict, Series
            Dados do elemento contendo como chave o nome da coluna e seu respectivo valor. {'tb_cd_col1':2, 'tb_cd_col2':'abc'}
        """
        # Verifica se tem o id e se ele não é 0 e nem NULL.
        primary_key_status = row.get(self.primary_key, 0) not in (0, 'NULL')
        # Se o id não existir no banco então ele insere os dados.
        if primary_key_status:
            where_string = f'{self.primary_key} = {row[self.primary_key]}'
        else:
            where_string = ''
            for unique_key in self.unique_keys:
                if row.get(unique_key, '') == 'NULL':
                    where_string += f"{unique_key} IS {row.get(unique_key, '')} AND "
                else:
                    where_string += f"{unique_key} = '{row.get(unique_key, '')}' AND "
            where_string = where_string[:-5]
        element_query = f'SELECT * FROM {self.table} WHERE {where_string}'
        # Executa a query.
        element = self.select_one(element_query)
        # Se não encontrar o id então retorna 0.
        if element.empty:
            return 0, 'insert'
        else:
            element.fillna('NULL', inplace=True)
            # De preferência usa o id fornecido ao id encontrado.
            if primary_key_status:
                element_id = row[self.primary_key]
            else:
                element_id = element[self.primary_key]
            # Verifica se houve alteração dos dados , ignora a chave primária.
            new_data = [key for key in row.keys() if row[key] != element[key] and key != self.primary_key]
            if new_data:
                status = 'update'
            else:
                status = 'no changes'
            return int(element_id), status

    def get_data_id(self, data):
        """
        Obtém o id de todos os dados.

        data : dict, DataFrame, json, string
            Dado contendo como chave o nome da coluna e seu respectivo valor. {'tb_cd_col1':[2], 'tb_cd_col2':['abc']}
        """
        # Verifica o tipo de dado e transforma em um DataFrame.
        if type(data) == dict:
            df_data = pd.DataFrame({x:list(data[x]) for x in data})
        elif type(data) == str:
            if ospath.isfile(data):
                df_data = pd.read_excel(data, 0)
            else:
                df_data = pd.read_json(data)
        elif type(data) == pd.DataFrame:
            df_data = data.copy()
        else:
            raise Exception('Tipo de dado incorreto')
        # Remove nulos e aspas simples.
        df_data.fillna('NULL', inplace=True)
        df_data.replace("'", "`", regex=True, inplace=True)
        # Remove a coluna de status se tiver.
        if 'status' in df_data.columns:
            del df_data['status']
        # Verifica se o nome das colunas está correto.
        self.check_keys(df_data)
        # Verifica se já tem id no dataframe, se não consulta no banco e caso não encontre atribui 0 a coluna de id.
        df_data[[self.primary_key, 'status']] = [self.get_element_id(row) for index, row in df_data.iterrows()]
        return df_data

    def create_insert(self, data):
        """
        Cria a query de insert e update, executa as querys.

        data : DataFrame
            Dicionário contendo como chave o nome da coluna e seu respectivo valor. {'tb_cd_col1':[2], 'tb_cd_col2':['abc']}
        """
        # Obtém o tipo de dado de cada coluna.
        df_data = self.get_data_id(data)
        dtype = self.get_dtype()
        # Cria as querys.
        status_list = []
        for index, row in df_data.iterrows():
            row.get('status')
            if row['status'] != 'no changes':
                insert_columns = ''
                insert_values = ''
                update_values_columns = ''
                for key, value in row.iteritems():
                    if key not in (self.primary_key, 'status'):
                        # Verifica se for diferente de nulo formata o tipo de dado.
                        if value != 'NULL':
                            value = dtype[key](value)
                            if type(value) is str:
                                value = f"'{value}'"
                        insert_columns += f'{key}, '
                        insert_values += f"{value}, "
                        if key not in self.unique_keys:
                            update_values_columns += f"{key}={value}, "
                # Remove a virgua e o espaço que estão sobrando.
                update_values_columns = update_values_columns[:-2]
                insert_values = insert_values[:-2]
                insert_columns = insert_columns[:-2]
                # Executa as querys.
                if not row[self.primary_key]:
                    insert_query = (f"INSERT INTO {self.table} ({insert_columns}) OUTPUT INSERTED.{self.primary_key} "
                                    f"VALUES ({insert_values})")
                    df_data.at[index, self.primary_key] = self.commit(insert_query)
                    status = 'foi inserida'
                elif self.unique_keys != self.default_keys:
                    update_query = (f"UPDATE {self.table} SET {update_values_columns} OUTPUT INSERTED.{self.primary_key} "
                                    f"where {self.primary_key}={row[self.primary_key]}")
                    self.commit(update_query)
                    status = 'foi alterada'
                else:
                    status = 'não pode ser alterada'
            else:
                status = 'não teve alterações'
            status_list.append(status)
        # Cria a coluna de status.
        df_data['status'] = status_list
        return df_data

    def create_delete(self, data):
        """
        Cria a query de delet, executa a query se o elemento não tiver filhos.

        data : DataFrame
            Dicionário contendo como chave o nome da coluna e seu respectivo valor. {'tb_cd_col1':[2], 'tb_cd_col2':['abc']}
        """
        df_data = self.get_data_id(data)
        status_list = []
        for index, row in df_data.iterrows():
            table_son_len = 0
            for table_son_name, foreign_key in self.table_son.items():
                table_son_query = f'SELECT * FROM {table_son_name} WHERE {foreign_key} = {row[self.primary_key]}'
                table_son_len = len(self.select_all(table_son_query))
                if table_son_len:
                    break
            if not row[self.primary_key]:
                status = 'não foi encontrado o id'
            elif not table_son_len:
                table_query = (f'DELETE FROM {self.table} OUTPUT DELETED.{self.primary_key}'
                               f'WHERE {self.primary_key} = {row[self.primary_key]}')
                self.commit(table_query)
                status = 'foi excluida'
                df_data.at[index, self.primary_key] = 0
            else:
                status = 'não pode ser excluida, pois existem dados dependentes cadastrados'
            status_list.append(status)
        df_data['status'] = status_list
        return df_data

    def create_select(self, columns=[], search={}, file=False):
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
                if value == 'NULL':
                    where_string += f"{table_column} {ope1} {value} {ope2} "
                else:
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
        if file:
            tmp = Ferramentas().create_path()
            file = ospath.join(tmp, 'query.xlsx')
            data.to_excel(file, index=False)
            return file
        return data

class Table:
    """
    Tabela de exemplo.
    >>> Table.Table1()
    >>> Table('Tabela1').create()

    """
    con = 'DRIVER={odbc 64-bits driver};SERVER=db_server;DATABASE=database;USER=user;PASSWORD=password'
    def __init__(self, table_name):
        if table_name == 'Tabela1':
            self.create = self.Tabela1

    class Table1(Query):
        def __init__(self):
            self.connector = Table.con
            self.con = None
            self.cursor = None
            self.connect()

        @staticmethod
        def create_dict(a='NULL', b='NULL', c='NULL', **kwargs):
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (a, b, c)
            keys = ('a', 'b', 'c')
            return dict(zip(keys, values))
