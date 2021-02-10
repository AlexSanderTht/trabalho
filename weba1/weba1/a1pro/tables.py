# -*- coding: utf-8 -*-
"""
Created on Wed Feb 10 08:59:58 2021

@author: doglas.anjos
"""
from query import Query
from pyodbc import connect, IntegrityError

class tb_area(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_area_id'
        self.unique_keys = ['tb_area_id_os_p','tb_area_nome']
        self.table = 'tb_area'
        self.data = data #{'tb_area_nome':data['area-cod'],'tb_area_desc':data['area-desc']} 
        self.table_son = {'tb_sub_area':'tb_sub_area_id_area'}
        self.id = self.get_element_id()
        
class tb_sub_area(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_sub_area_id'
        self.unique_keys = ['tb_sub_area_id_area', 'tb_sub_area_nome']
        self.table = 'tb_sub_area'
        self.data = data#{'tb_sub_area_nome':data['sub-area-cod'],'tb_sub_area_desc':data['sub-area-desc']} 
        self.id = None#self.__get_element_id()
        
class TbOsProjeto(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_os_p_id'
        self.unique_keys = ['tb_os_p_id_os']
        self.table = 'tb_os_projeto'
        self.data = data#{'tb_os_p_num':data['os-num'],'tb_os_p_cliente':data['os-client'],
                         #  'tb_os_p_num_proj':data['os-project-num'], 'tb_os_uni_fabril':data['os-unid-fabril'],
                        #   'tb_os_p_path':data['os-path'], 'tb_os_p_caracter_tag':data['os-sep'],
                         #  'tb_os_p_cod_cliente':data['os-client-initial'], 'tb_os_p_projeto': data['os-project']
                        #   } 
        self.table_son = {'tb_area':'tb_area_id_os_p'}
        self.id = self.get_element_id()