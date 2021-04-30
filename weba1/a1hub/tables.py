from .query import Query
from weba1.settings import host_intra, password_intra, user_intra
class Table:

    conn = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1hub2;USER=sa;PASSWORD=Tecnomm3"
    conn_intra = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_intranet;USER="+user_intra+";PASSWORD="+password_intra+""

    class TbListPipe(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_lp_id'
            self.unique_keys = ['tb_lp_pid_no','tb_lp_tag_pipe', 'tb_lp_id_os']
            self.table = 'tb_list_pipe'
            self.default_keys = ['tb_lp_id_os', 'tb_lp_pid_no', 'tb_lp_tag_pipe', 'tb_lp_material', 'tb_lp_temperature_oper',
                                'tb_lp_pressure_oper', 'tb_lp_temperature_design', 'tb_lp_pressure_design', 'tb_lp_type',
                                'tb_lp_rev', 'tb_lp_pipe_hack', 'tb_lp_sub_div_1', 'tb_lp_sub_div_2', 'tb_lp_sub_div_3']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_list_pipe'

        @staticmethod
        def create_dict(tb_lp_id_os='NULL', tb_lp_pid_no='NULL', tb_lp_tag_pipe='NULL', tb_lp_material='NULL',
                        tb_lp_temperature_oper='NULL', tb_lp_pressure_oper='NULL', tb_lp_temperature_design='NULL',
                        tb_lp_pressure_design='NULL', tb_lp_type='NULL', tb_lp_rev='NULL', tb_lp_pipe_hack='NULL',
                        tb_lp_sub_div_1='NULL', tb_lp_sub_div_2='NULL', tb_lp_sub_div_3='NULL', **kwargs):

            keys = ('tb_lp_id_os', 'tb_lp_pid_no', 'tb_lp_tag_pipe', 'tb_lp_material', 'tb_lp_temperature_oper',
                    'tb_lp_pressure_oper', 'tb_lp_temperature_design', 'tb_lp_pressure_design', 'tb_lp_type',
                    'tb_lp_rev', 'tb_lp_pipe_hack', 'tb_lp_sub_div_1', 'tb_lp_sub_div_2', 'tb_lp_sub_div_3')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (tb_lp_id_os, tb_lp_pid_no, tb_lp_tag_pipe, tb_lp_material, tb_lp_temperature_oper,
                          tb_lp_pressure_oper, tb_lp_temperature_design, tb_lp_pressure_design, tb_lp_type,
                          tb_lp_rev, tb_lp_pipe_hack, tb_lp_sub_div_1, tb_lp_sub_div_2, tb_lp_sub_div_3)
            return dict(zip(keys, values))

        @staticmethod
        def select_id(area, fluid, sequential, os_id):
            conn = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1hub2;USER=sa;PASSWORD=Tecnomm3"
            query = f"SELECT tb_lp_id FROM dbo.tb_list_pipe WHERE tb_lp_id_os = {os_id} AND tb_lp_tag_pipe LIKE '%{area}-{fluid}-{sequential}%'"
            q = Query(conn)
            return q.select_one(query)

    class TbPipeMain(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_pm_id'
            self.unique_keys = ['tb_pm_area','tb_pm_fluid','tb_pm_sequential','tb_pm_type', 'tb_pm_id_os']
            self.table = 'tb_pipe_main'
            self.default_keys = ['tb_pm_area','tb_pm_fluid','tb_pm_sequential','tb_pm_type', 'tb_pm_id_lp', 'tb_pm_id_os']
            self.table_son = {'tb_pipe_part':'tb_pp_id_pm'}
            self.data = data #self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_pipe_main LEFT JOIN tb_list_pipe ON tb_pipe_main.tb_pm_id_lp = tb_list_pipe.tb_lp_id'

        @staticmethod
        def create_dict(area='NULL', fluid='NULL', sequential='NULL', type='NULL', list_pipe_id='NULL', os_id='NULL', **kwargs):
            keys = ('tb_pm_area', 'tb_pm_fluid', 'tb_pm_id_os', 'tb_pm_sequential', 'tb_pm_type', 'tb_pm_id_lp')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (area, fluid, os_id, sequential, type, list_pipe_id)
            return dict(zip(keys, values))

    class TbPipePart(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_pp_id'
            self.unique_keys = ['tb_pp_id_pm','tb_pp_diameter','tb_pp_spec','tb_pp_suffix']
            self.table = 'tb_pipe_part'
            self.default_keys = ['tb_pp_id_pm','tb_pp_diameter','tb_pp_spec','tb_pp_suffix','tb_pp_ref', 'tb_pp_status', 'tb_pp_doc_numb']
            self.table_son = {'tb_pipe_part_time': 'tb_ppt_id_pp', 'tb_pipe_flex':'tb_pf_id_pp', 'tb_lmt': 'tb_lmt_id_pp', 'tb_greendocs':'tb_gd_id_pp'}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_pipe_part INNER JOIN tb_pipe_main ON tb_pipe_main.tb_pm_id = tb_pipe_part.tb_pp_id_pm'

        @staticmethod
        def create_dict(ip_pipe_main='NULL', diameter='NULL', spec='NULL', suffix='NULL', ref='NULL', num_doc='NULL', **kwargs):
            keys = ('tb_pp_id_pm', 'tb_pp_diameter', 'tb_pp_spec', 'tb_pp_suffix', 'tb_pp_ref', 'tb_pp_status',
                    'tb_pp_doc_numb')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (ip_pipe_main, diameter, spec, suffix, ref, 1, num_doc)
            return dict(zip(keys, values))


        def update_status_pipe_zero(self,os_id):
            query_1 = self.inner_tables+f' WHERE tb_pipe_main.tb_pm_id_os = {os_id}'
            query = f"UPDATE tb_pipe_part SET tb_pipe_part.tb_pp_status= 0 FROM {query_1}"
            self.execute(query)

        def update_status_pipe_one(self):
            query = f"UPDATE tb_pipe_part SET tb_pipe_part.tb_pp_status= 1 WHERE tb_pp_id = {self.id}"
            self.execute(query)

    class TbPipePartTime(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_ppt_id'
            self.unique_keys = ['tb_ppt_id_pp', 'tb_ppt_time_update']
            self.table = 'tb_pipe_part_time'
            self.default_keys = ['tb_ppt_id_pp', 'tb_ppt_time_update', 'tb_ppt_id_st', 'tb_ppt_altern_name', 'tb_ppt_id_cg']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_pipe_part_time INNER JOIN tb_pipe_part ON tb_pipe_part.tb_pp_id = tb_pipe_part_time.tb_ppt_id_pp'\
                                                  'INNER JOIN tb_status ON tb_status.tb_st_id = tb_pipe_part_time.tb_ppt_id_st'

        @staticmethod
        def create_dict(pipe_part_id='NULL', time_update='NULL', status_id='NULL', id_cadastro_geral='NULL', altern_name='NULL', **kwargs):
            keys = ('tb_ppt_id_pp', 'tb_ppt_time_update', 'tb_ppt_id_st', 'tb_ppt_altern_name', 'tb_ppt_id_cg')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (pipe_part_id, time_update, status_id, altern_name, id_cadastro_geral)
            return dict(zip(keys, values))

        @staticmethod
        def select_last_status(pipe_part_id):
            conn = "DRIVER={SQL Server};SERVER=MIC-246\SQLEXPRESS;DATABASE=db_a1hub2;USER=sa;PASSWORD=Tecnomm3"
            query = f"SELECT top(1) tb_ppt_id_st FROM tb_pipe_part_time WHERE tb_ppt_id_pp = {pipe_part_id}" \
                    f" order by tb_ppt_time_update desc"
            q = Query(conn)
            return q.select_one(query)

    class TbStatus(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_st_id'
            self.unique_keys = ['tb_st_type_of_ctrl', 'tb_st_work_status', 'tb_st_discipline']

            self.table = 'tb_status'
            self.default_keys = ['tb_st_type_of_ctrl', 'tb_st_discipline', 'tb_st_work_status', 'tb_st_description', 'tb_st_percentual_advance', 'tb_st_weitgh']
            self.table_son = {'tb_pipe_part_time':'tb_ppt_id_st'}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_status'

        @staticmethod
        def create_dict(tipe_of_ctrl='NULL', discipline='NULL', work_status='NULL', description='NULL', percentual_advance='NULL',
                        weitgh='NULL', **kwargs):
            keys = ('tb_st_tipe_of_ctrl', 'tb_st_discipline', 'tb_st_work_status', 'tb_st_description',
                    'tb_st_percentual_advance', 'tb_st_weitgh')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (tipe_of_ctrl, discipline, work_status, description, percentual_advance, weitgh)
            return dict(zip(keys, values))

    class TbNameArc(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_na_id'
            self.unique_keys = ['tb_na_id_os', 'tb_na_name']
            self.table = 'tb_name_arc'
            self.default_keys = ['tb_na_id_os', 'tb_na_name']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_name_arc'

        @staticmethod
        def create_dict(tb_na_id_os='NULL', tb_na_name='NULL', **kwargs):
            keys = ('tb_na_id_os', 'tb_na_name')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (tb_na_id_os, tb_na_name)
            return dict(zip(keys, values))

    class TbEncode(Query):
        pass

    class TbTypeOfCtrl(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_toc_id'
            self.unique_keys = ['tb_toc_id_os']
            self.table = 'tb_type_of_ctrl'
            self.default_keys = ['tb_toc_id_os']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_type_of_ctrl'

    class TbGreenDocs(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_gd_id'
            self.unique_keys = ['tb_gd_id_os', 'tb_gd_doc_num']
            self.table = 'tb_greendocs'
            self.default_keys = ['tb_gd_id_pp', 'tb_gd_id_os', 'tb_gd_rev', 'tb_gd_doc_num',
                                 'tb_gd_tag', 'tb_gd_cod', 'tb_gd_status', 'tb_gd_acti', 'tb_gd_time']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_greendocs'

        @staticmethod
        def create_dict(id_pp='NULL', id_os='NULL', rev='NULL', doc_num='NULL', tag='NULL', cod='NULL', status='NULL', acti='NULL', time='NULL', **kwargs):
            keys = ('tb_gd_id_pp', 'tb_gd_id_os', 'tb_gd_rev', 'tb_gd_doc_num', 'tb_gd_tag', 'tb_gd_cod',
                    'tb_gd_status', 'tb_gd_acti', 'tb_gd_time')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (id_pp, id_os, rev, doc_num, tag, cod, status, acti, time)
            return dict(zip(keys,values))

    class TbLmt(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_lmt_id'
            self.unique_keys = ['tb_lmt_id_pp' , 'tb_lmt_code']
            self.table = 'tb_lmt'
            self.default_keys = ['tb_lmt_id', 'tb_lmt_id_pp', 'tb_lmt_code', 'tb_lmt_description', 'tb_lmt_un',
                                 'tb_lmt_dimension', 'tb_lmt_total_qty', 'tb_lmt_total_weght']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_lmt INNER JOIN tb_pipe_part ON tb_lmt.tb_lmt_id_pp = tb_pipe_part.tb_pp_id '

        @staticmethod
        def create_dict(pipe_id='NULL', code='NULL', description='NULL', un='NULL', dimension='NULL', total_qty='NULL',
                        total_weght='NULL', **kwargs):
            keys = ('tb_lmt_id_pp', 'tb_lmt_code', 'tb_lmt_description', 'tb_lmt_un', 'tb_lmt_dimension',
                    'tb_lmt_total_qty', 'tb_lmt_total_weght')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (pipe_id, code, description, un, dimension, total_qty, total_weght)
            return dict(zip(keys,values))

    class TbPipeFlex(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_pf_id'
            self.unique_keys = ['tb_pf_tag_flex']
            self.table = 'tb_pipe_flex'
            self.default_keys = ['tb_pf_id_sf', 'tb_pf_id_pp', 'tb_pf_tag_flex', 'tb_pf_design_temperature', 'tb_pf_design_pressure',
                                 'tb_pf_operation_temperature', 'tb_pf_operation_pressure', 'tb_pf_test_pressure', 'tb_pf_remark']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_pipe_flex'

        @staticmethod
        def create_dict(pf_id_sf='NULL', pf_id_pp='NULL', pf_tag_flex='NULL', pf_design_temperature='NULL', pf_design_pressure='NULL',
                        pf_operation_temperature='NULL', pf_operation_pressure='NULL', pf_test_pressure='NULL', pf_remark='NULL', **kwargs):
            keys = ('tb_pf_id_sf', 'tb_pf_id_pp', 'tb_pf_tag_flex', 'tb_pf_design_temperature', 'tb_pf_design_pressure',
                    'tb_pf_operation_temperature', 'tb_pf_operation_pressure', 'tb_pf_test_pressure', 'tb_pf_remark')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (pf_id_sf, pf_id_pp, pf_tag_flex, pf_design_temperature, pf_design_pressure, pf_operation_temperature,
                          pf_operation_pressure, pf_test_pressure, pf_remark)
            return dict(zip(keys, values))

    class TbSystemFlex(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_sf_id'
            self.unique_keys = ['tb_sf_name', 'tb_sf_rev']
            self.table = 'tb_system_flex'
            self.default_keys = ['tb_sf_name', 'tb_sf_id_os', 'tb_sf_rev']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_system_flex'

        @staticmethod
        def create_dict(sf_name='NULL', sf_id_os='NULL', sf_rev='NULL', **kwargs):
            keys = ('tb_sf_name', 'tb_sf_id_os', 'tb_sf_rev')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (sf_name, sf_id_os, sf_rev)
            return dict(zip(keys, values))

    class TbSystemFlexTime(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_sft_id'
            self.unique_keys = ['tb_sft_id_st', 'tb_sft_id_sf', 'tb_sft_time_update']
            self.table = 'tb_system_flex_time'
            self.default_keys = ['tb_sft_id_st', 'tb_sft_id_sf', 'tb_sft_time_update']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_system_flex_time'

        @staticmethod
        def create_dict(sft_id_st='NULL', sft_id_sf='NULL', sft_time_update='NULL', **kwargs):
            keys = ('tb_sft_id_st', 'tb_sft_id_sf', 'tb_sft_time_update')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (sft_id_st, sft_id_sf, sft_time_update)
            return dict(zip(keys, values))

    class TbWorkSystemFlex(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_wsf_id'
            self.unique_keys = ['tb_wsf_id_sf']
            self.table = 'tb_work_system_flex'
            self.default_keys = ['tb_wsf_id_sf' ,'tb_wsf_conn_sf', 'tb_wsf_total_lines',
                                 'tb_wsf_calc_lines', 'tb_wsf_project', 'tb_wsf_resp_analyze',
                                 'tb_wsf_observ', 'tb_wsf_rework', 'tb_wsf_hyd', 'tb_wsf_sus',
                                 'tb_wsf_exp', 'tb_wsf_freq_1', 'tb_wsf_ope', 'tb_wsf_notes',
                                 'tb_wsf_link']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_work_system_flex'

        @staticmethod
        def create_dict(wsf_id_sf='NULL', wsf_conn_sf='NULL', wsf_total_lines='NULL', wsf_calc_lines='NULL',
                        wsf_project='NULL', wsf_resp_analyze='NULL', wsf_observ='NULL', wsf_rework='NULL', wsf_hyd='NULL',
                        wsf_sus='NULL', wsf_exp='NULL', wsf_freq_1='NULL', wsf_ope='NULL', wsf_notes='NULL',
                        wsf_link='NULL', **kwargs):
            keys = ('tb_wsf_id_sf', 'tb_wsf_conn_sf', 'tb_wsf_total_lines',
                    'tb_wsf_calc_lines', 'tb_wsf_project', 'tb_wsf_resp_analyze',
                    'tb_wsf_observ', 'tb_wsf_rework', 'tb_wsf_hyd', 'tb_wsf_sus',
                    'tb_wsf_exp', 'tb_wsf_freq_1', 'tb_wsf_ope', 'tb_wsf_notes',
                    'tb_wsf_link')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (wsf_id_sf, wsf_conn_sf, wsf_total_lines, wsf_calc_lines, wsf_project,
                        wsf_resp_analyze, wsf_observ, wsf_rework, wsf_hyd, wsf_sus, wsf_exp,
                        wsf_freq_1, wsf_ope, wsf_notes, wsf_link)
            return dict(zip(keys, values))

    class TbPendency(Query):
        pass

    class TbAccess(Query):
        pass

    class TbPeriod(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_per_id'
            self.unique_keys = ['tb_per_week', 'tb_per_year']
            self.table = 'tb_period'
            self.default_keys = ['tb_per_week', 'tb_per_year']
            self.table_son = {'tb_workload': 'tb_wl_id_per'}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_period'

        @staticmethod
        def create_dict(tb_per_week='NULL', tb_per_year='NULL', **kwargs):
            keys = ('tb_per_week', 'tb_per_year')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (tb_per_week, tb_per_year)
            return dict(zip(keys, values))

    class TbWorkload(Query):
        def __init__(self, data):
            self.connector = Table.conn
            self.primary_key = 'tb_wl_id'
            self.unique_keys = ['tb_wl_id_os', 'tb_wl_id_cg', 'tb_wl_id_per']
            self.table = 'tb_workload'
            self.default_keys = ['tb_wl_id_os', 'tb_wl_id_cg', 'tb_wl_id_per', 'tb_wl_percent']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_workload INNER JOIN tb_period ON tb_period.tb_per_id = tb_workload.tb_wl_id_per'

        @staticmethod
        def create_dict(tb_wl_id_os='NULL', tb_wl_id_cg='NULL', tb_wl_id_per='NULL', tb_wl_hour='NULL', **kwargs):
            keys = ('tb_wl_id_os', 'tb_wl_id_cg', 'tb_wl_id_per', 'tb_wl_percent')
            if kwargs.get('values'):
                values = kwargs['values']
            else:
                values = (tb_wl_id_os, tb_wl_id_cg, tb_wl_id_per, tb_wl_hour)
            return dict(zip(keys, values))

    class TbOsIntranet(Query):
        def __init__(self, data):
            self.connector = Table.conn_intra
            self.primary_key = 'tb_os_id'
            self.unique_keys = ['tb_os_num_os']
            self.table = 'tb_os'
            self.default_keys = ['tb_os_num_os']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_os'

    class TbCadastroGeral(Query):
        def __init__(self, data):
            self.connector = Table.conn_intra
            self.primary_key = 'tb_cg_id'
            self.unique_keys = ['tb_cg_cpf']
            self.table = 'tb_cadastro_geral'
            self.default_keys = ['tb_cg_cpf', 'tb_cg_nome', 'tb_cg_iniciais', 'tb_cg_id_login']
            self.table_son = {}
            self.data = self.check_keys(data)
            self.id = self.get_element_id()
            self.inner_tables = 'tb_cadastro_geral INNER JOIN tb_cg_contrato ON tb_cadastro_geral.tb_cg_id = tb_cg_contrato.tb_cg_c_id_cg'

    class TbView(Query):
        def __init__(self):
            self.connector = Table.conn
            self.table = 'view'
            self.inner_tables = ('tb_system_flex inner join tb_pipe_flex on tb_system_flex.tb_sf_id = tb_pipe_flex.tb_pf_id_sf ' 
                                 'inner join tb_pipe_part on tb_pipe_flex.tb_pf_id_pp = tb_pipe_part.tb_pp_id')

class Person:
    def __init__(self, cpf):
        self.__data = {'tb_cg_cpf': cpf, 'tb_cg_nome':'NULL', 'tb_cg_iniciais':'NULL', 'tb_cg_id_login':'NULL'}
        self.__cg = Table.TbCadastroGeral(self.__data)
        self.id = self.__cg.id
        self.__list = self.__cg.create_select(['tb_cadastro_geral.tb_cg_nome', 'tb_cadastro_geral.tb_cg_iniciais',
                                               'tb_cadastro_geral.tb_cg_id_login'], {'tb_cadastro_geral.tb_cg_cpf': cpf})
        self.cpf = cpf
        self.__list = self.__list[0]
        self.name = self.__list[0]
        self.initials = self.__list[1]
        self.uid = self.__list[2]

        #print(self.__list)

    def __str__(self):
        return self.name + '-' + self.initials + '-' + str(self.uid)

    def __eq__(self, Other_person):
        return self.cpf == Other_person.cpf

    @staticmethod
    def initials_to_cpf(initials, login):
        #print(initials,login, sep='----')
        conn_intranet = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=devel.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei"
        con_q = Query(conn_intranet)

        query = f"SELECT tb_cg_cpf FROM tb_cadastro_geral " \
                f"INNER JOIN tb_cg_contrato ON tb_cadastro_geral.tb_cg_id = tb_cg_contrato.tb_cg_c_id_cg " \
                f" WHERE tb_cg_iniciais = '{initials}'"
        cpf = con_q.select_one(query)
        if not cpf:
            if '.' in login:
                login_split = login.split('.')

                query = f"SELECT tb_cg_cpf FROM tb_cadastro_geral WHERE tb_cg_nome LIKE '%{login_split[0]}%' AND tb_cg_nome LIKE '%{login_split[1]}%' "
                cpf = con_q.select_one(query)
                if not cpf:
                    return (login_split[0].capitalize() + ' ' + login_split[1].capitalize(),False)
                else:
                    return (cpf[0],True)
            else:
                return (None ,False)
        else:
            return (cpf[0], True)
