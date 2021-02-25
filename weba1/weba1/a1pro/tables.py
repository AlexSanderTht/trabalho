# -*- coding: utf-8 -*-
"""
Created on Wed Feb 10 08:59:58 2021

@author: doglas.anjos
"""
from weba1.weba1.query import Query


class Table:
    @staticmethod
    def create_table(data, table_name):
        conn = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3"
        if table_name == 'TbArea':
            return TbArea(data,conn)
        elif table_name == 'TbSubArea':
            return TbSubArea(data, conn)
        elif table_name == "TbOsProjeto":
            return TbOsProjeto(data, conn)
        elif table_name == 'TbStatus':
            return TbStatus(data, conn)
        elif table_name == 'TbTipoCabo':
            return TbTipoCabo(data, conn)
        elif table_name == 'TbFuncaoGeral':
            return TbFuncaoGeral(data, conn)
        elif table_name == 'TbFuncaoOs':
            return TbFuncaoOs(data, conn)
        elif table_name == 'TbAlimentador':
            return TbAlimentador(data, conn)
        elif table_name == 'TbRelAlimentador':
            return TbRelAlimentador(data, conn)
        elif table_name == 'TbCub':
            return TbCub(data, conn)
        elif table_name == 'TbGav':
            return TbGav(data, conn)
        elif table_name == 'TbRelCarga':
            return TbRelCarga(data, conn)
        elif table_name == 'TbCarga':
            return TbCarga(data, conn)
        elif table_name == 'TbCargaAuxiliar':
            return TbCargaAuxiliar(data, conn)
        elif table_name == 'TbMotor':
            return TbMotor(data, conn)
        elif table_name == 'TbTipoPartida':
            return TbTipoPartida(data, conn)
        elif table_name == 'TbCarcaca':
            return TbCarcaca(data, conn)
        elif table_name == 'TbAcessorios':
            return TbAcessorios(data, conn)
        elif table_name == 'TbAcessoriosOs':
            return TbAcessoriosOs(data, conn)
        elif table_name == 'TbRelCargaAcess':
            return TbRelCargaAcess(data, conn)
        elif table_name == 'TbSinais':
            return TbSinais(data, conn)
        elif table_name == 'TbSinaisOs':
            return TbSinaisOs(data, conn)
        elif table_name == 'TbRelCargaSinais':
            return TbRelCargaSinais(data, conn)
        else:
            return ValueError("Valor de table_name inválido")
        

class TbArea(Query):
    default_keys = ['tb_area_id_os_p', 'tb_area_desc', 'tb_area_nome']
       
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_area_id'
        self.unique_keys = ['tb_area_id_os_p','tb_area_nome']
        self.table = 'tb_area'
        self.data = data 
        self.default_keys = ['tb_area_id_os_p', 'tb_area_desc', 'tb_area_nome']
        self.table_son = {'tb_sub_area':'tb_sub_area_id_area'}
        self.id = self.get_element_id()
        self.default_keys = ['tb_area_id_os_p', 'tb_area_desc', 'tb_area_nome']
        self.inner_tables = 'tb_area INNER JOIN tb_os_projeto ON tb_area.tb_area_id_os_p = tb_os_projeto.tb_os_p_id'

    @staticmethod
    def create_dict():
        return {'tb_area_id_os_p':'NULL', 'tb_area_desc':'NULL', 'tb_area_nome':'NULL'}
        
        
class TbSubArea(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_sub_area_id'
        self.unique_keys = ['tb_sub_area_id_area', 'tb_sub_area_nome']
        self.table = 'tb_sub_area'
        self.default_keys = ['tb_sub_area_id', 'tb_sub_area_id_area', 'tb_sub_area_desc', 'tb_sub_area_nome']
        self.table_son = {'tb_alimentador': 'tb_ali_id_sub_area','tb_carga':'tb_carga_id_sub_area'}
        self.data = data
        self.id = self.get_element_id()
        self.inner_tables = 'tb_sub_area INNER JOIN tb_area ON tb_area.tb_area_id = tb_sub_area.tb_sub_area_id_area'
    
    @staticmethod
    def create_dict():
        return {'tb_sub_area_id':'NULL', 'tb_sub_area_id_area':'NULL', 'tb_sub_area_desc': 'NULL', 'tb_sub_area_nome':'NULL'}
        pass
    
class TbOsProjeto(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_os_p_id'
        self.unique_keys = ['tb_os_p_num']
        self.table = 'tb_os_projeto'
        self.default_keys = ['tb_os_p_num', 'tb_os_p_id_os', 'tb_os_p_num_proj', 'tb_os_p_projeto', 'tb_os_p_cliente', 'tb_os_p_desc_proj',
                             'tb_os_p_uni_fabril', 'tb_os_p_path', 'tb_os_p_caracter_tag', 'tb_os_p_cod_cliente']
        self.data = self.check_keys(data)
        self.table_son = {'tb_area':'tb_area_id_os_p'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_os_projeto'
    
    @staticmethod
    def create_dict():
        return {'tb_os_p_num':'NULL', 'tb_os_p_id_os':'NULL', 'tb_os_p_num_proj':'NULL',
                      'tb_os_p_desc_proj':'NULL', 'tb_os_p_cliente':'NULL', 'tb_os_p_uni_fabril':'NULL',
                      'tb_os_p_path':'NULL', 'tb_os_p_caracter_tag':'NULL', 'tb_os_p_cod_cliente':'NULL'}

class TbStatus(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_stt_id'
        self.unique_keys = ['tb_tc_nome']
        self.table = 'tb_status'
        self.default_keys = ['tb_stt_id','tb_stt_desc_pt', 'tb_stt_desc_en', 'tb_stt_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_alimentador':'tb_alis_id_stt'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_status'
        
    @staticmethod
    def create_dict():
        return  {'tb_stt_id':'NULL','tb_stt_desc_pt':'NULL', 'tb_stt_desc_en':'NULL', 'tb_stt_nome':'NULL'}
    
class TbTipoCabo(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_tc_id'
        self.unique_keys = ['tb_tc_nome']
        self.table = 'tb_status'
        self.default_keys = ['tb_tc_id', 'tb_tc_nome', 'tb_tc_desc']
        self.data = self.check_keys(data)
        self.table_son = {'tb_funcao_geral':'tb_fg_id_tc'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_tipo_cabo'
    
    @staticmethod
    def create_dict():
        return {'tb_tc_id':'NULL', 'tb_tc_nome':'NULL', 'tb_tc_desc':'NULL'}
    
class TbFuncaoGeral(Query):
    
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_fg_id'
        self.unique_keys = ['tb_fg_id_tc', 'tb_fg_nome']
        self.table = 'tb_funcao_geral'
        self.default_keys = ['tb_fg_id', 'tb_fg_id_tc', 'tb_fg_desc', 'tb_fg_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_funcao_os':'tb_fos_id_fg'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_funcao_geral INNER JOIN tb_tipo_cabo ON tb_funcao_geral.tb_fg_id_tc = tb_tipo_cabo.tb_tc_id'
    
    @staticmethod
    def create_dict():
        return  {'tb_fg_id':'NULL', 'tb_fg_id_tc':'NULL', 'tb_fg_desc':'NULL', 'tb_fg_nome':'NULL'}
    
class TbFuncaoOs(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_fos_id'
        self.unique_keys = ['tb_fos_id_fg', 'tb_fos_id_os_p', 'tb_fos_nome']
        self.table = 'tb_funcao_geral'
        self.default_keys = ['tb_fos_id_fg', 'tb_fos_id_os_p', 'tb_fos_nome','tb_fos_id', 'tb_fos_desc']
        self.data = self.check_keys(data)
        self.table_son = {'tb_alimentador':'tb_ali_id_fos', 'tb_carga':'tb_carga_id_fos'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_funcao_os INNER JOIN tb_funcao_geral ON tb_funcao_geral.tb_fg_id = tb_fos_id_fg'\
                                         'INNER JOIN tb_os_projeto ON tb_fos_id_os_p = tb_os_p_id'    
    @staticmethod
    def create_dict():
        return {'tb_fos_id_fg':'NULL', 'tb_fos_id_os_p':'NULL', 'tb_fos_nome':'NULL','tb_fos_id':'NULL', 'tb_fos_desc':'NULL'}

class TbAlimentador(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_ali_id'
        self.unique_keys = ['tb_ali_id_sub_area', 'tb_ali_tipo', 'tb_ali_nome']
        self.table = 'tb_alimentador'
        self.default_keys = ['tb_ali_id',' tb_ali_id_sub_area ', 'tb_ali_id_fos',' tb_ali_id_stt', 'tb_ali_tipo' , 'tb_ali_nome' , 'tb_ali_desc' , 'tb_ali_fabricante',
                            'tb_ali_local_planta' , 'tb_ali_rev' ,' tb_ali_potencia' , 'tb_ali_corrente' ,' tb_ali_tensao' , 'tb_ali_grau_protecao']
        self.data = self.check_keys(data)
        self.table_son = {'tb_rel_alimentador':'tb_rela_id_ali', 'tb_cub':'tb_cub_id_ali'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_alimentador INNER JOIN tb_funcao_os ON tb_funcao_os.tb_fos_id = tb_alimentador.tb_ali_id_fos '\
                                           'INNER JOIN tb_sub_area ON tb_alimentador.tb_ali_id_sub_area = tb_sub_area.tb_sub_area_id'\
                                           'INNER JOIN tb_status on tb_status.tb_stt_id = tb_alimentador.tb_ali_id_stt'
    @staticmethod
    def create_dict():                                  
        return {'tb_ali_id':'NULL',' tb_ali_id_sub_area':'NULL', 'tb_ali_id_fos':'NULL',' tb_ali_id_stt':'NULL', 'tb_ali_tipo':'NULL',
                'tb_ali_nome':'NULL' , 'tb_ali_desc':'NULL' , 'tb_ali_fabricante':'NULL', 'tb_ali_local_planta':'NULL' , 'tb_ali_rev':'NULL' ,
                ' tb_ali_potencia':'NULL' , 'tb_ali_corrente':'NULL' ,' tb_ali_tensao':'NULL' , 'tb_ali_grau_protecao':'NULL'}
    
class TbRelAlimentador(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_rela_id'
        self.unique_keys = ['tb_rela_id_ali', 'tb_rela_id_gav']
        self.table = 'tb_rel_alimentador'
        self.default_keys = ['tb_rela_id_ali', 'tb_rela_id_gav', 'tb_rela_id']
        self.data = self.check_keys(data)
        self.table_son = {}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_rel_alimentador INNER JOIN tb_rel_alimentador.tb_rela_id_ali = tb_alimentador.tb_ali_id '\
                                               'INNER JOIN tb_rel_alimentador.tb_rela_id_gav = tb_gav.tb_gav_id'

    @staticmethod
    def create_dict():
        return {'tb_rela_id_ali':'NULL', 'tb_rela_id_gav':'NULL', 'tb_rela_id':'NULL'}
    
class TbCub(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_cub_id'
        self.unique_keys = ['tb_cub_id_ali', 'tb_cub_nome']
        self.table = 'tb_cub'
        self.default_keys = ['tb_cub_id', 'tb_cub_id_ali', 'tb_cub_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_alimentador':'tb_ali_id_cub'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_cub INNER JOIN tb_gav ON tb_gav.tb_gav_id_cub = tb_cub.tb_cub_id'

    @staticmethod
    def create_dict():
        return {'tb_cub_id':'NULL', 'tb_cub_id_ali':'NULL', 'tb_cub_nome':'NULL'}
    
class TbGav(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_gav_id'
        self.unique_keys = ['tb_gav_id_cub', 'tb_gav_nome']
        self.table = 'tb_gav'
        self.default_keys = ['tb_gav_id', 'tb_gav_id_cub', 'tb_gav_nome']
        self.data = self.check_keys(data)
        self.table_son = {'tb_rel_alimentador': 'tb_rela_id_gav', 'tb_rel_motor_acess':'tb_rca_id_gav_destino', 'tb_rel_carga_acess': 'tb_rca_os_id_gav_destino', 'tb_rel_carga_sinais':'tb_rcs_id_gav_destino'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_gav INNER JOIN tb_cub ON tb_cub.tb_cub_id = tb_gav.tb_gav_id_cub'

    @staticmethod
    def create_dict():
        return {'tb_gav_id':'NULL', 'tb_gav_id_cub':'NULL', 'tb_gav_nome':'NULL'}

class TbRelCarga(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_relc_id'
        self.unique_keys = ['tb_relc_id_carga', 'tb_relc_id_gav']
        self.table = 'tb_rel_carga'
        self.default_keys = ['tb_relc_id', 'tb_relc_id_carga', 'tb_relc_id_gav']
        self.data = self.check_keys(data)
        self.table_son = {}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_rel_carga INNER JOIN tb_carga ON tb_rel_carga.tb_relc_id_carga = tb_carga.tb_carga_id'\
                                         'INNER JOIN tb_gav ON tb_rel_carga.tb_relc_id_gav = tb_gav.tb_gav_id'
    
    @staticmethod
    def create_dict():               
        return {'tb_relc_id':'NULL', 'tb_relc_id_carga':'NULL', 'tb_relc_id_gav':'NULL'}

class TbCarga(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_carga_id'
        self.unique_keys = ['tb_carga_nome', 'tb_carga_id_sub_area']
        self.table = 'tb_carga'
        self.default_keys = ['tb_carga_id', 'tb_carga_id_fos', 'tb_carga_id_sub_area', 'tb_carga_id_stt', 'tb_carga_id_stt',
                             'tb_carga_potencia', 'tb_carga_tensao','tb_carga_corrente', 'tb_carga_nome', 'tb_carga_fabricante'
                             'tb_carga_rev']
        self.data = self.check_keys(data)
        self.table_son = {'tb_motor':'tb_motor_id_carga', 'tb_carga_auxiliar':'tb_ca_id_carga', 'tb_rel_carga_sinais':'tb_rcs_id_carga', 'tb_rel_carga_acess':'tb_rca_id_carga'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_carga INNER JOIN tb_funcao_os ON tb_funcao_os.tb_fos_id = tb_carga.tb_carga_id_fos '\
                                           'INNER JOIN tb_sub_area ON tb_carga.tb_carga_id_sub_area = tb_sub_area.tb_sub_area_id'\
                                           'INNER JOIN tb_status ON tb_status.tb_stt_id = tb_carga.tb_carga_id_stt'

    @staticmethod
    def create_dict():
        return {'tb_carga_id':'NULL', 'tb_carga_id_fos':'NULL', 'tb_carga_id_sub_area':'NULL', 'tb_carga_id_stt':'NULL',
                'tb_carga_id_stt':'NULL', 'tb_carga_potencia':'NULL', 'tb_carga_tensao':'NULL','tb_carga_corrente':'NULL',
                'tb_carga_nome':'NULL', 'tb_carga_fabricante':'NULL', 'tb_carga_rev':'NULL'}
    
class TbCargaAuxiliar(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_ca_id'
        self.unique_keys = ['tb_ca_id_carga']
        self.table = 'tb_carga_auxiliar'
        self.default_keys = ['tb_ca_id', 'tb_ca_id_carga', 'tb_ca_desc']
        self.data = self.check_keys(data)
        self.table_son = {'tb_carga':'tb_ca_id_carga'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_carga_auxiliar INNER JOIN tb_carga_auxiliar ON tb_carga_auxiliar.tb_ca_id_carga = tb_carga.tb_carga_id'    
    
    @staticmethod
    def create_dict():
        return {'tb_ca_id':'NULL', 'tb_ca_id_carga':'NULL', 'tb_ca_desc':'NULL'}
    
class TbMotor(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_motor_id'
        self.unique_keys = ['tb_motor_is_carga']
        self.table = 'tb_motor'
        self.default_keys = ['tb_motor_id', 'tb_motor_id_carga', 'tb_motor_id_carcaca', 'tb_motor_npolos', 'tb_motor_rotacao',
                             'tb_motor_id_tp', 'tb_motor_partida', 'tb_motor_ip', 'tb_motor_tipo_rotor', 'tb_motor_construcao',
                             'tb_motor_obs', 'tb_motor_numero', 'tb_motor_desc_pt', 'tb_motor_desc_en', 'tb_motor_flux_n']
        self.data = self.check_keys(data)
        self.table_son = {'tb_tipo_partida':'tb_tp_id', 'tb_carcaca':'tb_carcaca_id'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_motor INNER JOIN tb_carga ON tb_carga.tb_carga_id = tb_motor.tb_motor_id_carga'\
                                     'INNER JOIN tb_cargaca ON tb_carcaca.tb_carcaca_id = tb_motor.tb_motor_id_carcaca'\
                                     'INNER JOIN tb_tipo_partida ON tb_tipo_partida.tb_tp_id = tb_motor.tb_motor_id_tp'
    @staticmethod
    def create_dict():
        return {'tb_motor_id':'NULL', 'tb_motor_id_carga':'NULL', 'tb_motor_id_carcaca':'NULL', 'tb_motor_npolos':'NULL',
                'tb_motor_rotacao':'NULL', 'tb_motor_id_tp':'NULL', 'tb_motor_partida':'NULL', 'tb_motor_ip':'NULL', 
                'tb_motor_tipo_rotor':'NULL', 'tb_motor_construcao':'NULL', 'tb_motor_obs':'NULL', 'tb_motor_numero':'NULL',
                'tb_motor_desc_pt':'NULL', 'tb_motor_desc_en':'NULL', 'tb_motor_flux_n':'NULL'}
    
class TbTipoPartida(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_tp_id'
        self.unique_keys = ["tb_tp_nome"]
        self.table = 'tb_tipo_partida'
        self.default_keys = ['tb_tp_id', 'tb_tp_nome', 'tb_tp_desc']
        self.data = self.check_keys(data)
        self.table_son = {'tb_motor':'tb_motor_id_tp'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_tipo_partida'
        
    @staticmethod
    def create_dict():
        return {'tb_tp_id':'NULL', 'tb_tp_nome':'NULL', 'tb_tp_desc':'NULL'}
    
class TbCarcaca(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_carcaca'
        self.unique_keys = ['tb_carcaca_desc_bsp', 'tb_carcaca_desc_metrica']
        self.table = 'tb_carcaca'
        self.default_keys = ['tb_carcaca_id','tb_carcaca_desc_bsp', 'tb_carcaca_desc_metrica']
        self.data = self.check_keys(data)
        self.table_son = {'tb_motor':'tb_motor_id_carcaca'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_carcaca'    
        
    @staticmethod
    def create_dict():
        return {'tb_carcaca_id':'NULL','tb_carcaca_desc_bsp':'NULL', 'tb_carcaca_desc_metrica':'NULL'}
    
class TbAcessorios(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_acess_id'
        self.unique_keys = ['tb_acess_nome', 'tb_acess_tensao']
        self.table = 'tb_acessorios'
        self.default_keys = ['tb_acess_id', 'tb_acess_nome', 'tb_acess_desc', 'tb_acess_tensao']
        self.data = self.check_keys(data)
        self.table_son = {'tb_acessorios_os':'tb_acess_os_id_acess'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_acessorios'    
        
    @staticmethod
    def create_dict():
        return {'tb_acess_id':'NULL', 'tb_acess_nome':'NULL', 'tb_acess_desc':'NULL', 'tb_acess_tensao':'NULL'}
    
class TbAcessoriosOs(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_acess_os_id'
        self.unique_keys = ['tb_acess_os_id_os_p', 'tb_acess_os_id_acess']
        self.table = 'tb_acessorios_os'
        self.default_keys = ['tb_acess_os_id_os_p', 'tb_acess_os_id_acess', 'tb_acess_os_id']
        self.data = self.check_keys(data)
        self.table_son = {'tb_rel_carga_acess':'tb_rca_id_acess_os'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_acessorios_os INNER JOIN tb_acessorios ON tb_acessorios.tb_acess_id = tb_acessorios_os.tb_acess_os_id_acess'\
                                             'INNER JOIN tb_os_projeto ON tb_os_projeto.tb_os_p_id = tb_acessorio_os.tb_acess_os_id_os_p'
    @staticmethod
    def create_dict():
        return {'tb_acess_os_id_os_p':'NULL', 'tb_acess_os_id_acess':'NULL', 'tb_acess_os_id':'NULL'}
    
class TbRelCargaAcess(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_rca_id'
        self.unique_keys = ['tb_rca_id_acess_os', 'tb_rca_id_carga', 'tb_rca_id_gav_destino']
        self.table = 'tb_rel_carga_acess'
        self.default_keys = ['tb_rca_id', 'tb_rca_id_acess_os', 'tb_rca_id_carga', 'tb_rca_id_gav_destino']
        self.data = self.check_keys(data)
        self.table_son = {}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_rel_carga_acess INNER JOIN tb_carga ON tb_carga.tb_carga_id = tb_rel_carga_acess.tb_rca_id_carga'\
                                               'INNER JOIN tb_acessorios_os ON tb_acessorios_os.tb_acess_os_id = tb_rel_carga_acess.tb_rca_id_acess_os'\
                                               'LEFT  JOIN tb_gav ON tb_gav.tb_gav_id = tb_rel_carga_acess.tb_rca_id_gav_destino'
                                                   
    @staticmethod
    def create_dict():
        return {'tb_rca_id':'NULL', 'tb_rca_id_acess_os':'NULL', 'tb_rca_id_carga':'NULL', 'tb_rca_id_gav_destino':'NULL'}
    
class TbSinais(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_sinais_id'
        self.unique_keys = ['tb_sinais_desc', 'tb_sinais_nome', 'tb_sinais_tesao']
        self.table = 'tb_sinais'
        self.default_keys = ['tb_sinais','tb_sinais_desc', 'tb_sinais_nome', 'tb_sinais_tesao']
        self.data = self.check_keys(data)
        self.table_son = {'tb_sinais_os':'tb_sos_id_sinais'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_sinais'    
    
    @staticmethod
    def create_dict():
        return {'tb_sinais_desc':'NULL', 'tb_sinais_nome':'NULL', 'tb_sinais_tesao':'NULL'}

class TbSinaisOs(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_sos_id'
        self.unique_keys = ['tb_sos_id_sinais', 'tb_sos_id_os_p']
        self.table = 'tb_sinais_os'
        self.default_keys = ['tb_sos_id', 'tb_sos_id_sinais', 'tb_sos_id_os_p']
        self.data = self.check_keys(data)
        self.table_son = {'tb_rel_carga_sinais': 'tb_rcs_id_sos'}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_sinais_os INNER JOIN tb_sinais ON tb_sinais.tb_sinais_id = tb_sinais_os.tb_sos_id_sinais'\
                                         'INNER JOIN tb_os_projeto ON tb_os_projeto.tb_os_p_id = tb_sinais_os.tb_sos_id_os_p'

    @staticmethod
    def create_dict():
        return {'tb_sos_id':'NULL', 'tb_sos_id_sinais':'NULL', 'tb_sos_id_os_p':'NULL'}

class TbRelCargaSinais(Query):
    def __init__(self, data, conn):
        self.connector = conn
        self.primary_key = 'tb_rcs_id'
        self.unique_keys = ['tb_rcs_id', 'tb_rcs_id_sos', 'tb_rcs_id_carga', 'tb_rcs_id_gav_destino']
        self.table = 'tb_rel_carga_sinais'
        self.default_keys = ['tb_rcs_id_sos', 'tb_rcs_id_carga', 'tb_rcs_id_gav_destino']
        self.data = self.check_keys(data)
        self.table_son = {}
        self.id = self.get_element_id()
        self.inner_tables = 'tb_rel_carga_sinais INNER JOIN tb_carga ON tb_carga.tb_carga_id = tb_rel_carga_sinais.tb_rcs_id_sos'\
                                                'INNER JOIN tb_sinais_os ON tb_sinais_os.tb_sos_id = tb_rel_carga_sinais.tb_rcs_id_acess_os'\
                                                'LEFT  JOIN tb_gav ON tb_gav.tb_gav_id = tb_rel_carga_sinais.tb_rcs_id_gav_destino'   
    
    @staticmethod
    def create_dict():
        return {'tb_rcs_id_sos':'NULL', 'tb_rcs_id_carga':'NULL', 'tb_rcs_id_gav_destino':'NULL'}
    