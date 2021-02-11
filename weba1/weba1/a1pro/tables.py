# -*- coding: utf-8 -*-
"""
Created on Wed Feb 10 08:59:58 2021

@author: doglas.anjos
"""
from .query import Query
from pyodbc import connect, IntegrityError


class Table:
    @staticmethod
    def create_table(data, table_name):
        if table_name == 'TbArea':
            return TbArea(data)
        elif table_name == 'TbSubArea':
            return TbSubArea(data)
        elif table_name == "TbOsProjeto":
            return TbOsProjeto(data)
        elif table_name == 'TbStatus':
            return TbStatus(data)
        elif table_name == 'TbTipoCabo':
            return TbTipoCabo(data)
        else:
            return ValueError("Valor de table_name inválido")
        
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
        self.inner_tables = 'tb_area INNER JOIN tb_os_projeto ON tb_area.tb_area_id_os_p = tb_os_projeto.tb_os_p_id'
        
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
        self.inner_tables = 'tb_sub_area INNER JOIN tb_area ON tb_area.tb_area_id = tb_sub_area.tb_sub_area_id_area'
        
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
        self.inner_tables = 'tb_status'
    
class TbTipoCabo(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_tc_id'
        self.unique_keys = ['tb_tc_nome']
        self.table = 'tb_status'
        self.default_keys = ['tb_tc_id', 'tb_tc_nome', 'tb_tc_desc']
        self.data = self.check_keys(data)
        self.table_son = {'tb_funcao_geral':'tb_fg_id_tc'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_tipo_cabo'
        
class TbFuncaoGeral(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_fg_id'
        self.unique_keys = ['tb_fg_id_tc', 'tb_fg_nome']
        self.table = 'tb_funcao_geral'
        self.default_keys = ['tb_fg_id', 'tb_fg_id_tc', 'tb_fg_desc', 'tb_fg_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_funcao_os':'tb_fos_id_fg'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_funcao_geral INNER JOIN tb_tipo_cabo ON tb_funcao_geral.tb_fg_id_tc = tb_tipo_cabo.tb_tc_id'

class TbFuncaoOs(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_fos_id'
        self.unique_keys = ['tb_fos_id_fg', 'tb_fos_id_os_p', 'tb_fos_nome']
        self.table = 'tb_funcao_geral'
        self.default_keys = ['tb_fos_id_fg', 'tb_fos_id_os_p', 'tb_fos_nome','tb_fos_id', 'tb_fos_desc']
        self.data = self.check_keys(data)
        self.table_son = {'tb_alimentador':'tb_ali_id_fos', 'tb_carga':'tb_carga_id_fos'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_funcao_os INNER JOIN tb_funcao_geral ON tb_funcao_geral.tb_fg_id = tb_fos_id_fg'\
                                         'INNER JOIN tb_os_projeto ON tb_fos_id_os_p = tb_os_p_id'    
                                          
class TbAlimentador(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_ali_id'
        self.unique_keys = ['tb_ali_id_sa', 'tb_ali_tipo', 'tb_ali_nome']
        self.table = 'tb_alimentador'
        self.default_keys = ['tb_ali_id',' tb_ali_id_sub_area ', 'tb_ali_id_fos',' tb_ali_id_stt', 'tb_ali_tipo' , 'tb_ali_nome' , 'tb_ali_desc' , 'tb_ali_fabricante',
                            'tb_ali_local_planta' , 'tb_ali_rev' ,' tb_ali_potencia' , 'tb_ali_corrente' ,' tb_ali_tensao' , 'tb_ali_grau_protecao']
        self.data = self.check_keys(data)
        self.table_son = {'tb_rel_alimentador':'tb_rela_id_ali', 'tb_cub':'tb_cub_id_ali'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_alimentador INNER JOIN tb_funcao_os ON tb_funcao_os.tb_fos_id = tb_alimentador.tb_ali_id_fos '\
                                           'INNER JOIN tb_sub_area ON tb_alimentador.tb_ali_id_sa = tb_sub_area.tb_sub_area_id'
                                           
class TbRelAlimentador(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_rela_id'
        self.unique_keys = ['tb_rela_id_ali', 'tb_rela_id_gav']
        self.table = 'tb_rel_alimentador'
        self.default_keys = ['tb_rela_id_ali', 'tb_rela_id_gav', 'tb_rela_id']
        self.data = self.check_keys(data)
        self.table_son = {}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_rel_alimentador INNER JOIN tb_rel_alimentador.tb_rela_id_ali = tb_alimentador.tb_ali_id '\
                                               'INNER JOIN tb_rel_alimentador.tb_rela_id_gav = tb_gav.tb_gav_id'

class TbCub(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_cub_id'
        self.unique_keys = ['tb_cub_id_ali', 'tb_cub_nome']
        self.table = 'tb_cub'
        self.default_keys = ['tb_cub_id', 'tb_cub_id_ali', 'tb_cub_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_alimentador':'tb_ali_id_cub'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_cub INNER JOIN tb_gav ON tb_gav.tb_gav_id_cub = tb_cub.tb_cub_id'

###########################
class TbGav(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_gav_id'
        self.unique_keys = ['tb_gav_id_cub', 'tb_gav_nome']
        self.table = 'tb_gav'
        self.default_keys = ['tb_gav_id', 'tb_gav_id_cub', 'tb_gav_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_rel_alimentador': 'tb_rela_id_gav', 'tb_rel_motor_acess':'tb_rca_id_gav_destino'}
        self.id = self.get_element_id()
        self.inner_tables = ''    
###############################

class TbRelCarga(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = 'tb_relc_id'
        self.unique_keys = ['tb_relc_id_carga', 'tb_relc_id_gav']
        self.table = 'tb_rel_carga'
        self.default_keys = ['tb_relc_id', 'tb_relc_id_carga', 'tb_relc_id_gav']
        self.data = self.check_keys(data)
        self.table_son = {}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_rel_carga INNER JOIN tb_rel_carga ON tb_rel_carga.tb_relc_id_carga = tb_carga.tb_carga_id'\
                                         'INNER JOIN tb_gav ON tb_rel_carga.tb_relc_id_gav = tb_gav.tb_gav_id'

                                          

        

class TbGenerics(Query):
    def __init__(self, data):
        self.con = connect("DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3")
        self.cursor = self.con.cursor()
        self.primary_key = ''
        self.unique_keys = []
        self.table = ''
        self.default_keys = []
        self.data = self.check_keys(data)
        self.table_son = {}
        self.id = self.get_element_id()
        self.inner_tables = ''    
                                          

        

        
    