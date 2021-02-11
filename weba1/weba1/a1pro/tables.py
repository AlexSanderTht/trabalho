# -*- coding: utf-8 -*-
"""
Created on Wed Feb 10 08:59:58 2021

@author: doglas.anjos
"""
from .query import Query
from pyodbc import connect, IntegrityError

class TbArea(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_area_id'
        self.unique_keys = ['tb_area_id_os_p','tb_area_nome']
        self.table = 'tb_area'
        self.data = data 
        self.default_keys = ['tb_area_id','tb_area_id_os_p', 'tb_area_desc', 'tb_area_nome']
        self.table_son = {'tb_sub_area':'tb_sub_area_id_area'}
        self.id = self.get_element_id()
        self.inner_tables = ''
        
class TbSubArea(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_sub_area_id'
        self.unique_keys = ['tb_sub_area_id_area', 'tb_sub_area_nome']
        self.table = 'tb_sub_area'
        self.default_keys = ['tb_sub_area_id', 'tb_sub_area_id_area', 'tb_sub_area_desc', 'tb_sub_area_nome']
        self.data = data
        self.id = self.get_element_id()
        
class TbOsProjeto(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_os_p_id'
        self.unique_keys = ['tb_os_p_id_os']
        self.table = 'tb_os_projeto'
        self.default_keys = ['tb_os_p_id', 'tb_os_p_num', 'tb_os_p_id_os', 'tb_os_p_desc', 'tb_os_p_projeto', 'tb_os_p_cliente',
                             'tb_os_p_uni_fabril', 'tb_os_p_path', 'tb_os_p_caracter_tag', 'tb_os_p_cod_cliente']
        self.data = self.check_keys(data)
        self.table_son = {'tb_area':'tb_area_id_os_p'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_os_projeto'
        
class TbStatus(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_stt_id'
        self.unique_keys = ['tb_tc_nome']
        self.table = 'tb_status'
        self.default_keys = ['tb_stt_id','tb_stt_desc_pt', 'tb_stt_desc_en', 'tb_stt_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_alimentador':'tb_alis_id_stt'}
        self.id = self.get_element_id()
        
class TbTipoCabo(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_tipo_cabo'
        self.unique_keys = ['tb_tc_nome']
        self.table = 'tb_status'
        self.default_keys = ['tb_tc_id', 'tb_tc_nome', 'tb_tc_desc']
        self.data = self.check_keys(data)
        self.table_son = {'tb_funcao_geral':'tb_fg_id_tc'}
        self.id = self.get_element_id()
        
    