from .utils import Query
import pandas as pd
from .defines import *


class A1MaterialGroup(Query):

    def __init__(self, arq_path):
        super().__init__('a1mat')
        self.arc_path = arq_path
        self.list_actual_code, self.list_new_codes = self.arq_to_db_materiais_group_items()

    def arq_to_db_materiais_group_items(self):
        """
        Pega path recebido na instancia do objeto, abre o arquivo e retorna a lista de códigos atuais e antigos
        :return: tuple() (actual_list, new_list)
        """
        df_items = pd.read_csv(self.arc_path, sep=';')
        return list(df_items['group_code_actual']), list(df_items['group_code_new'])

    def copy_sub_group_items_db_materials(self):
        """
        Faz a cópia de um grupo para outro grupo com um nome diferente
        :return: list() lista com códigos novos que já existiam no banco
        """
        list_problem_codes = list()
        for index, code_name_actual in enumerate(self.list_actual_code):
            code_name_new = self.list_new_codes[index]
            group_item_actual = self.select_group(code_name_actual)
            group_item_new = self.select_group(code_name_new)
            group_id_actual, catalog_id_actual, group_code_actual, group_name_actual = group_item_actual
            if group_item_new:
                list_problem_codes.append(str(code_name_actual) + str(code_name_new))
                continue
            self.insert_new_group_code(code_name_new, group_name_actual, catalog_id_actual)
            group_item_new = self.select_group(code_name_new)
            group_id_new, catalog_id_new, group_code_new, group_name_new = group_item_new

            sub_group_items = self.select_sub_group(group_id_actual)
            for sub_group_item in sub_group_items:
                sub_id, sub_owner, group_id, sub_qty = sub_group_item
                self.insert_new_sub_code(group_id_new, group_id, sub_qty)
        return list_problem_codes

    def select_group(self, code_name):
        """
        Função para selecionar registro no banco de dados na tabela tb_group
        :param code_name: str() codigo no banco de dados
        :return: registro da tabela tb_group
        """
        query = sql_to_filter_group_code % code_name
        return self.select_one(query)

    def select_sub_group(self, group_id):
        """
        Função para selecionar registro no banco de dados na tabela tb_sub_group
        :param group_id: str() codigo no banco de dados
        :return: registro da tabela tb_group
        """
        query = sql_to_filter_grup_code_sub % group_id
        return self.select_all(query)

    def insert_new_group_code(self, code_group_new, name_group_old, id_catalog):
        """
        Função para inserir novo registro na tabela tb_group
        :param code_group_new: str() group_code no banco
        :param name_group_old: str() group_name no banco
        :param id_catalog: int() catalog_id no banco
        :return: None
        """
        query = sql_to_insert_into_tb_group % (id_catalog, str(code_group_new), str(name_group_old))
        self.execute(query)

    def insert_new_sub_code(self, sub_owner_id, group_id, sub_qty):
        """
        Função para inserir novo registro ta tabela tb_sub_group
        :param sub_owner_id: int() sub_owner no banco
        :param group_id: int() group_id no banco
        :param sub_qty: int() sub_qty no banco
        :return: None
        """
        query = sql_to_insert_into_tb_sub_group % (sub_owner_id, group_id, str(sub_qty))
        self.execute(query)

