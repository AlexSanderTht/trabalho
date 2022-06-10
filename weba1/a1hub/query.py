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
from django.db.models.query import QuerySet


from .utils import create_path


class Query:
    def __init__(self, app, table):
        """
        Cria os objetos com os dados para manipulação do banco de dados.

        Parameters
        ----------
        app : str
            Nome do aplicativo onde a tabela está.
        table : str
            Nome da tabela que será utilizada.

        """
        mod = __import__(f'{app}.models', fromlist=[table])
        self.table = getattr(mod, table)

    def load_data(self, data):
        """
        Transforma os dados em um dataframe.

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
        df_data.fillna(None, inplace=True)
        df_data.replace("'", "`", regex=True, inplace=True)
        # Verifica se o nome das colunas está correto.
        columns = self.dtype().keys()
        wrong_keys = [key for key in df_data.columns if key not in columns]
        if wrong_keys:
            raise Exception((f' As seguintes chaves não estão conforme o padrão da tabela: {wrong_keys},'
                             f' o padrão da tabela é {columns}'))
        return df_data

    def dtype(self):
        data_types = {field.name:field for field in self.table._meta.get_fields()}
        return data_types

    def create_insert(self, data):
        """
        Cria a query de insert e update, executa as querys.

        data : dict, DataFrame, json, string
            Chama a função load data para transformar os dados em um dataframe.
        """
        # Transforma os dados em um dataframe.
        df_data = self.load_data(data)
        # Cria a lista de objetos para inserção no banco.
        batch_size = 100
        objs = (QuerySet(self.table(**row)) for index, row in df_data.iterrows())
        query = self.objects.none().union(*objs)
        query.bulk_create(batch_size=batch_size)
        df_data = pd.DataFrame(query.values())
        return df_data

    def create_delete(self, **kwargs):
        """
        Cria a query de delete.

        Parameters
        ----------
        kwargs : dict, optional
            Kwargs para o filtro de objetos.

        """
        query = self.table.objects.filter(**kwargs)
        query.delete()
        df_data = pd.DataFrame(query.values())
        return df_data

    def create_select(self, file=False, **kwargs):
        """
        Cria a query de select.

        Parameters
        ----------
        file : bool, optional
            Opção para gerar arquivo.
        kwargs : dict, optional
            Kwargs para o filtro de objetos.

        """
        query = self.table.objects.filter(**kwargs)
        df_data = pd.DataFrame(query.values())
        if file:
            tmp = create_path()
            file = ospath.join(tmp, 'query.xlsx')
            df_data.to_excel(file, index=False)
            return file
        return df_data
