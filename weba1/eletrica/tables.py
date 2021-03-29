# -*- coding: utf-8 -*-
"""
Created on Wed Feb 10 08:59:58 2021

@author: doglas.anjos
"""
from a1hub.query import Query
from pyodbc import connect

class Table:
    conn = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3"
    def __init__(self, table_name):
        if table_name == 'TbArea':
            self.create = self.TbArea
        elif table_name == 'TbOsProjeto':
            self.create = self.TbOsProjeto

    class TbArea(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_area_id'
            self.unique_keys = ['tb_area_id_os_p','tb_area_nome']
            self.table = 'tb_area'
            self.default_keys = ['tb_area_id_os_p', 'tb_area_desc', 'tb_area_nome']
            self.table_son = {'tb_sub_area':'tb_sub_area_id_area'}
            self.default_keys = ['tb_area_id_os_p', 'tb_area_desc', 'tb_area_nome']
            self.inner_tables = 'tb_area INNER JOIN tb_os_projeto ON tb_area.tb_area_id_os_p = tb_os_projeto.tb_os_p_id'

        @staticmethod
        def create_dict(id_os_p='NULL', desc='NULL', nome='NULL', **kwargs):
            keys = ('tb_area_id_os_p', 'tb_area_desc', 'tb_area_nome')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (id_os_p, desc, nome)
            return dict(zip(keys, values))

    class TbSubArea(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_sub_area_id'
            self.unique_keys = ['tb_sub_area_id_area', 'tb_sub_area_nome']
            self.table = 'tb_sub_area'
            self.default_keys = ['tb_sub_area_id', 'tb_sub_area_id_area', 'tb_sub_area_desc', 'tb_sub_area_nome']
            self.table_son = {'tb_alimentador':'tb_ali_id_sub_area','tb_carga':'tb_carga_id_sub_area'}
            self.inner_tables = 'tb_sub_area INNER JOIN tb_area ON tb_area.tb_area_id = tb_sub_area.tb_sub_area_id_area'

        @staticmethod
        def create_dict(id_area='NULL', desc='NULL', nome='NULL', **kwargs):
            keys = ('tb_sub_area_id_area', 'tb_sub_area_desc', 'tb_sub_area_nome')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (id_area, desc, nome)
            return dict(zip(keys, values))

    class TbOsProjeto(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_os_p_id'
            self.unique_keys = ['tb_os_p_num']
            self.table = 'tb_os_projeto'
            self.default_keys = ['tb_os_p_num', 'tb_os_p_id_os', 'tb_os_p_num_proj', 'tb_os_p_projeto', 'tb_os_p_cliente', 'tb_os_p_desc_proj',
                                 'tb_os_p_uni_fabril', 'tb_os_p_path', 'tb_os_p_caracter_tag', 'tb_os_p_cod_cliente']
            self.table_son = {'tb_area':'tb_area_id_os_p'}
            self.inner_tables = 'tb_os_projeto'

        @staticmethod
        def create_dict(p_num='NULL', id_os='NULL', num_proj='NULL', desc_proj='NULL', cliente='NULL', uni_fabril='NULL',
                        path='NULL', caracter_tag='NULL', cod_cliente='NULL', **kwargs):
            keys = ('tb_os_p_num', 'tb_os_p_id_os', 'tb_os_p_num_proj', 'tb_os_p_desc_proj', 'tb_os_p_cliente',
                    'tb_os_p_uni_fabril', 'tb_os_p_path', 'tb_os_p_caracter_tag', 'tb_os_p_cod_cliente')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (p_num, id_os, num_proj, desc_proj, cliente, uni_fabril, path, caracter_tag, cod_cliente)
            return dict(zip(keys, values))

    class TbStatus(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_stt_id'
            self.unique_keys = ['tb_stt_nome']
            self.table = 'tb_status'
            self.default_keys = ['tb_stt_id','tb_stt_desc', 'tb_stt_nome']
            self.table_son = {'tb_alimentador':'tb_ali_id_stt'}
            self.inner_tables = 'tb_status'

        @staticmethod
        def create_dict():
            return {'tb_stt_id':'NULL','tb_stt_desc':'NULL', 'tb_stt_nome':'NULL'}

    class TbTipoCabo(Query):
        def __init__(self, data, conn, con):
            super().__init__(con, data)
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_tc_id'
            self.unique_keys = ['tb_tc_nome']
            self.table = 'tb_status'
            self.default_keys = ['tb_tc_id', 'tb_tc_nome', 'tb_tc_desc']
            self.table_son = {'tb_funcao_geral':'tb_fg_id_tc'}
            self.inner_tables = 'tb_tipo_cabo'

        @staticmethod
        def create_dict():
            return {'tb_tc_id':'NULL', 'tb_tc_nome':'NULL', 'tb_tc_desc':'NULL'}

    class TbFuncaoGeral(Query):

        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_fg_id'
            self.unique_keys = ['tb_fg_id_tc', 'tb_fg_nome']
            self.table = 'tb_funcao_geral'
            self.default_keys = ['tb_fg_id', 'tb_fg_id_tc', 'tb_fg_desc', 'tb_fg_nome']
            self.table_son = {'tb_funcao_os':'tb_fos_id_fg'}
            self.inner_tables = 'tb_funcao_geral INNER JOIN tb_tipo_cabo ON tb_funcao_geral.tb_fg_id_tc = tb_tipo_cabo.tb_tc_id'

        @staticmethod
        def create_dict():
            return  {'tb_fg_id':'NULL', 'tb_fg_id_tc':'NULL', 'tb_fg_desc':'NULL', 'tb_fg_nome':'NULL'}

    class TbFuncaoOs(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_fos_id'
            self.unique_keys = ['tb_fos_id_fg', 'tb_fos_id_os_p', 'tb_fos_nome']
            self.table = 'tb_funcao_geral'
            self.default_keys = ['tb_fos_id_fg', 'tb_fos_id_os_p', 'tb_fos_nome','tb_fos_id', 'tb_fos_desc']
            self.table_son = {'tb_alimentador':'tb_ali_id_fos', 'tb_carga':'tb_carga_id_fos'}
            self.inner_tables = 'tb_funcao_os INNER JOIN tb_funcao_geral ON tb_funcao_geral.tb_fg_id = tb_fos_id_fg'\
                                             'INNER JOIN tb_os_projeto ON tb_fos_id_os_p = tb_os_p_id'
        @staticmethod
        def create_dict():
            return {'tb_fos_id_fg':'NULL', 'tb_fos_id_os_p':'NULL', 'tb_fos_nome':'NULL','tb_fos_id':'NULL', 'tb_fos_desc':'NULL'}

    class TbAlimentador(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_ali_id'
            self.unique_keys = ['tb_ali_id_sub_area', 'tb_ali_tipo', 'tb_ali_nome']
            self.table = 'tb_alimentador'
            self.default_keys = ['tb_ali_id',' tb_ali_id_sub_area ', 'tb_ali_id_fos',' tb_ali_id_stt', 'tb_ali_tipo' , 'tb_ali_nome' , 'tb_ali_desc' , 'tb_ali_fabricante',
                                'tb_ali_local_planta' , 'tb_ali_rev' ,' tb_ali_potencia' , 'tb_ali_corrente' ,' tb_ali_tensao' , 'tb_ali_grau_protecao']
            self.table_son = {'tb_rel_alimentador':'tb_rela_id_ali', 'tb_cub':'tb_cub_id_ali'}
            self.inner_tables = 'tb_alimentador INNER JOIN tb_funcao_os ON tb_funcao_os.tb_fos_id = tb_alimentador.tb_ali_id_fos '\
                                               'INNER JOIN tb_sub_area ON tb_alimentador.tb_ali_id_sub_area = tb_sub_area.tb_sub_area_id'\
                                               'INNER JOIN tb_status on tb_status.tb_stt_id = tb_alimentador.tb_ali_id_stt'
        @staticmethod
        def create_dict():
            return {'tb_ali_id':'NULL',' tb_ali_id_sub_area':'NULL', 'tb_ali_id_fos':'NULL',' tb_ali_id_stt':'NULL', 'tb_ali_tipo':'NULL',
                    'tb_ali_nome':'NULL' , 'tb_ali_desc':'NULL' , 'tb_ali_fabricante':'NULL', 'tb_ali_local_planta':'NULL' , 'tb_ali_rev':'NULL' ,
                    ' tb_ali_potencia':'NULL' , 'tb_ali_corrente':'NULL' ,' tb_ali_tensao':'NULL' , 'tb_ali_grau_protecao':'NULL'}

    class TbRelAlimentador(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_rela_id'
            self.unique_keys = ['tb_rela_id_ali', 'tb_rela_id_gav']
            self.table = 'tb_rel_alimentador'
            self.default_keys = ['tb_rela_id_ali', 'tb_rela_id_gav', 'tb_rela_id']
            self.table_son = {}
            self.inner_tables = 'tb_rel_alimentador INNER JOIN tb_rel_alimentador.tb_rela_id_ali = tb_alimentador.tb_ali_id '\
                                                   'INNER JOIN tb_rel_alimentador.tb_rela_id_gav = tb_gav.tb_gav_id'

        @staticmethod
        def create_dict():
            return {'tb_rela_id_ali':'NULL', 'tb_rela_id_gav':'NULL', 'tb_rela_id':'NULL'}

    class TbCub(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_cub_id'
            self.unique_keys = ['tb_cub_id_ali', 'tb_cub_nome']
            self.table = 'tb_cub'
            self.default_keys = ['tb_cub_id', 'tb_cub_id_ali', 'tb_cub_nome']
            self.table_son = {'tb_alimentador':'tb_ali_id_cub'}
            self.inner_tables = 'tb_cub INNER JOIN tb_gav ON tb_gav.tb_gav_id_cub = tb_cub.tb_cub_id'

        @staticmethod
        def create_dict():
            return {'tb_cub_id':'NULL', 'tb_cub_id_ali':'NULL', 'tb_cub_nome':'NULL'}

    class TbGav(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_gav_id'
            self.unique_keys = ['tb_gav_id_cub', 'tb_gav_nome']
            self.table = 'tb_gav'
            self.default_keys = ['tb_gav_id', 'tb_gav_id_cub', 'tb_gav_nome']
            self.table_son = {'tb_rel_alimentador': 'tb_rela_id_gav', 'tb_rel_motor_acess':'tb_rca_id_gav_destino', 'tb_rel_carga_acess': 'tb_rca_os_id_gav_destino', 'tb_rel_carga_sinais':'tb_rcs_id_gav_destino'}
            self.inner_tables = 'tb_gav INNER JOIN tb_cub ON tb_cub.tb_cub_id = tb_gav.tb_gav_id_cub'

        @staticmethod
        def create_dict():
            return {'tb_gav_id':'NULL', 'tb_gav_id_cub':'NULL', 'tb_gav_nome':'NULL'}

    class TbRelCarga(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_relc_id'
            self.unique_keys = ['tb_relc_id_carga', 'tb_relc_id_gav']
            self.table = 'tb_rel_carga'
            self.default_keys = ['tb_relc_id', 'tb_relc_id_carga', 'tb_relc_id_gav']
            self.table_son = {}
            self.inner_tables = 'tb_rel_carga INNER JOIN tb_carga ON tb_rel_carga.tb_relc_id_carga = tb_carga.tb_carga_id'\
                                             'INNER JOIN tb_gav ON tb_rel_carga.tb_relc_id_gav = tb_gav.tb_gav_id'

        @staticmethod
        def create_dict():
            return {'tb_relc_id':'NULL', 'tb_relc_id_carga':'NULL', 'tb_relc_id_gav':'NULL'}

    class TbCarga(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_carga_id'
            self.unique_keys = ['tb_carga_nome', 'tb_carga_id_sub_area']
            self.table = 'tb_carga'
            self.default_keys = ['tb_carga_id', 'tb_carga_id_fos', 'tb_carga_id_sub_area', 'tb_carga_id_stt', 'tb_carga_id_stt',
                                 'tb_carga_potencia', 'tb_carga_tensao','tb_carga_corrente', 'tb_carga_nome', 'tb_carga_fabricante'
                                 'tb_carga_rev']
            self.table_son = {'tb_motor':'tb_motor_id_carga', 'tb_carga_auxiliar':'tb_ca_id_carga', 'tb_rel_carga_sinais':'tb_rcs_id_carga', 'tb_rel_carga_acess':'tb_rca_id_carga'}
            self.inner_tables = 'tb_carga INNER JOIN tb_funcao_os ON tb_funcao_os.tb_fos_id = tb_carga.tb_carga_id_fos '\
                                               'INNER JOIN tb_sub_area ON tb_carga.tb_carga_id_sub_area = tb_sub_area.tb_sub_area_id'\
                                               'INNER JOIN tb_status ON tb_status.tb_stt_id = tb_carga.tb_carga_id_stt'

        @staticmethod
        def create_dict():
            return {'tb_carga_id':'NULL', 'tb_carga_id_fos':'NULL', 'tb_carga_id_sub_area':'NULL', 'tb_carga_id_stt':'NULL',
                    'tb_carga_id_stt':'NULL', 'tb_carga_potencia':'NULL', 'tb_carga_tensao':'NULL','tb_carga_corrente':'NULL',
                    'tb_carga_nome':'NULL', 'tb_carga_fabricante':'NULL', 'tb_carga_rev':'NULL'}

    class TbCargaAuxiliar(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_ca_id'
            self.unique_keys = ['tb_ca_id_carga']
            self.table = 'tb_carga_auxiliar'
            self.default_keys = ['tb_ca_id', 'tb_ca_id_carga', 'tb_ca_desc']
            self.table_son = {'tb_carga':'tb_ca_id_carga'}
            self.inner_tables = 'tb_carga_auxiliar INNER JOIN tb_carga_auxiliar ON tb_carga_auxiliar.tb_ca_id_carga = tb_carga.tb_carga_id'

        @staticmethod
        def create_dict():
            return {'tb_ca_id':'NULL', 'tb_ca_id_carga':'NULL', 'tb_ca_desc':'NULL'}

    class TbMotor(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_motor_id'
            self.unique_keys = ['tb_motor_is_carga']
            self.table = 'tb_motor'
            self.default_keys = ['tb_motor_id', 'tb_motor_id_carga', 'tb_motor_id_carcaca', 'tb_motor_npolos', 'tb_motor_rotacao',
                                 'tb_motor_id_tp', 'tb_motor_partida', 'tb_motor_ip', 'tb_motor_tipo_rotor', 'tb_motor_construcao',
                                 'tb_motor_obs', 'tb_motor_numero', 'tb_motor_desc_pt', 'tb_motor_desc_en', 'tb_motor_flux_n']
            self.table_son = {'tb_tipo_partida':'tb_tp_id', 'tb_carcaca':'tb_carcaca_id'}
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
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_tp_id'
            self.unique_keys = ["tb_tp_nome"]
            self.table = 'tb_tipo_partida'
            self.default_keys = ['tb_tp_id', 'tb_tp_nome', 'tb_tp_desc', 'tb_tp_tipo']
            self.table_son = {'tb_motor':'tb_motor_id_tp'}
            self.inner_tables = 'tb_tipo_partida'

        @staticmethod
        def create_dict():
            return {'tb_tp_id':'NULL', 'tb_tp_nome':'NULL', 'tb_tp_desc':'NULL'}

    class TbCarcaca(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_carcaca'
            self.unique_keys = ['tb_carcaca_desc_bsp', 'tb_carcaca_desc_metrica']
            self.table = 'tb_carcaca'
            self.default_keys = ['tb_carcaca_id','tb_carcaca_desc_bsp', 'tb_carcaca_desc_metrica']
            self.table_son = {'tb_motor':'tb_motor_id_carcaca'}
            self.inner_tables = 'tb_carcaca'

        @staticmethod
        def create_dict():
            return {'tb_carcaca_id':'NULL','tb_carcaca_desc_bsp':'NULL', 'tb_carcaca_desc_metrica':'NULL'}

    class TbAcessorios(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_acess_id'
            self.unique_keys = ['tb_acess_nome', 'tb_acess_tensao']
            self.table = 'tb_acessorios'
            self.default_keys = ['tb_acess_id', 'tb_acess_nome', 'tb_acess_desc', 'tb_acess_tensao']
            self.table_son = {'tb_acessorios_os':'tb_acess_os_id_acess'}
            self.inner_tables = 'tb_acessorios'

        @staticmethod
        def create_dict():
            return {'tb_acess_id':'NULL', 'tb_acess_nome':'NULL', 'tb_acess_desc':'NULL', 'tb_acess_tensao':'NULL'}

    class TbAcessoriosOs(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_acess_os_id'
            self.unique_keys = ['tb_acess_os_id_os_p', 'tb_acess_os_id_acess']
            self.table = 'tb_acessorios_os'
            self.default_keys = ['tb_acess_os_id_os_p', 'tb_acess_os_id_acess', 'tb_acess_os_id']
            self.table_son = {'tb_rel_carga_acess':'tb_rca_id_acess_os'}
            self.inner_tables = 'tb_acessorios_os INNER JOIN tb_acessorios ON tb_acessorios.tb_acess_id = tb_acessorios_os.tb_acess_os_id_acess'\
                                                 'INNER JOIN tb_os_projeto ON tb_os_projeto.tb_os_p_id = tb_acessorio_os.tb_acess_os_id_os_p'
        @staticmethod
        def create_dict():
            return {'tb_acess_os_id_os_p':'NULL', 'tb_acess_os_id_acess':'NULL', 'tb_acess_os_id':'NULL'}

    class TbRelCargaAcess(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_rca_id'
            self.unique_keys = ['tb_rca_id_acess_os', 'tb_rca_id_carga', 'tb_rca_id_gav_destino']
            self.table = 'tb_rel_carga_acess'
            self.default_keys = ['tb_rca_id', 'tb_rca_id_acess_os', 'tb_rca_id_carga', 'tb_rca_id_gav_destino']
            self.table_son = {}
            self.inner_tables = 'tb_rel_carga_acess INNER JOIN tb_carga ON tb_carga.tb_carga_id = tb_rel_carga_acess.tb_rca_id_carga'\
                                                   'INNER JOIN tb_acessorios_os ON tb_acessorios_os.tb_acess_os_id = tb_rel_carga_acess.tb_rca_id_acess_os'\
                                                   'LEFT  JOIN tb_gav ON tb_gav.tb_gav_id = tb_rel_carga_acess.tb_rca_id_gav_destino'

        @staticmethod
        def create_dict():
            return {'tb_rca_id':'NULL', 'tb_rca_id_acess_os':'NULL', 'tb_rca_id_carga':'NULL', 'tb_rca_id_gav_destino':'NULL'}

    class TbSinais(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_sinais_id'
            self.unique_keys = ['tb_sinais_desc', 'tb_sinais_nome', 'tb_sinais_tesao']
            self.table = 'tb_sinais'
            self.default_keys = ['tb_sinais','tb_sinais_desc', 'tb_sinais_nome', 'tb_sinais_tesao']
            self.table_son = {'tb_sinais_os':'tb_sos_id_sinais'}
            self.inner_tables = 'tb_sinais'

        @staticmethod
        def create_dict():
            return {'tb_sinais_desc':'NULL', 'tb_sinais_nome':'NULL', 'tb_sinais_tesao':'NULL'}

    class TbSinaisOs(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_sos_id'
            self.unique_keys = ['tb_sos_id_sinais', 'tb_sos_id_os_p']
            self.table = 'tb_sinais_os'
            self.default_keys = ['tb_sos_id', 'tb_sos_id_sinais', 'tb_sos_id_os_p']
            self.table_son = {'tb_rel_carga_sinais': 'tb_rcs_id_sos'}
            self.inner_tables = 'tb_sinais_os INNER JOIN tb_sinais ON tb_sinais.tb_sinais_id = tb_sinais_os.tb_sos_id_sinais'\
                                             'INNER JOIN tb_os_projeto ON tb_os_projeto.tb_os_p_id = tb_sinais_os.tb_sos_id_os_p'

        @staticmethod
        def create_dict():
            return {'tb_sos_id':'NULL', 'tb_sos_id_sinais':'NULL', 'tb_sos_id_os_p':'NULL'}

    class TbRelCargaSinais(Query):
        def __init__(self):
            self.connector = Table.conn
            self.con = None
            self.cursor = None
            self.connect()
            self.primary_key = 'tb_rcs_id'
            self.unique_keys = ['tb_rcs_id', 'tb_rcs_id_sos', 'tb_rcs_id_carga', 'tb_rcs_id_gav_destino']
            self.table = 'tb_rel_carga_sinais'
            self.default_keys = ['tb_rcs_id_sos', 'tb_rcs_id_carga', 'tb_rcs_id_gav_destino']
            self.table_son = {}
            self.inner_tables = 'tb_rel_carga_sinais INNER JOIN tb_carga ON tb_carga.tb_carga_id = tb_rel_carga_sinais.tb_rcs_id_sos'\
                                                    'INNER JOIN tb_sinais_os ON tb_sinais_os.tb_sos_id = tb_rel_carga_sinais.tb_rcs_id_acess_os'\
                                                    'LEFT  JOIN tb_gav ON tb_gav.tb_gav_id = tb_rel_carga_sinais.tb_rcs_id_gav_destino'

        @staticmethod
        def create_dict():
            return {'tb_rcs_id_sos':'NULL', 'tb_rcs_id_carga':'NULL', 'tb_rcs_id_gav_destino':'NULL'}

#file = r'C:/Users/luiz.rocha/Documents/Temp/tmpmt6i1lzb/query-editada.xlsx'
#tb_os = Table('TbOsProjeto').create()
#tb_os.create_insert(file)
    