import pandas as pd
import string
from os import path as ospath
from django.utils import timezone
from datetime import datetime

from tubulacao.utils import Pipe
from a1hub.models import TbServiceOrder, TbTypeOfCtrl, TbDiscipline, TbCtrlPendency, TbPendency, TbPendencyTime
from a1hub.models import TbPerson
from a1hub.utils import status_ctrl
from .models import TbSystemFlex, TbWorkSystemFlex, TbSystemFlexTime
from tubulacao.models import TbStatus, TbPipePart
from intranet.models import TbOs
from intranet.utils import Person
from django.utils import timezone

class Table:
    pass

class Flexibilidade:
    """
    Cadastra os dados nas tabelas da flexibilidade.
    """

    def __init__(self, os_num):
        self.os_num = os_num
        self.os_id = Table.TbOsIntranet({'tb_os_num_os': os_num}).id
        if self.os_id == None:
            raise Exception(f'A os {self.os_num} não foi encontrada no banco de dados da intranet')

    def split_columns(self, string_columns):
        """
        Separa as colunas em uma lista.

        Parameters
        ----------
        string_columns : str
            String com as letras separadas por vírgula podendo ter slice com dois pontos. 'A,B,C:E'

        Returns
        -------
        columns_list : list
            Lista com as letras. ['A', 'B', 'C', 'D', 'E']

        """
        default_columns = string.ascii_uppercase
        columns_list = []
        first_list = string_columns.split(',')
        for column in first_list:
            columns = column.split(':')
            first_column = columns[0]
            last_column = columns[-1]
            first_idx = default_columns.index(first_column)
            last_idx = default_columns.index(last_column)
            columns_list += [default_columns[i] for i in range(first_idx, last_idx + 1)]
        return columns_list

    def get_pipe_part_id(self, tag_str):
        """
        Obtém o id de pipe part por meio da tag informada.

        Parameters
        ----------
        tag_str : str
            String com a tag do pipe.

        Returns
        -------
        pipe_part_id : int
            Id do pipe.

        """
        try:
            pipe = Pipe(tag_str, self.os_id)
            pipe_part_id = pipe.select_id_pipe()[1]
        except:
            pipe_part_id = 'NULL'
        return pipe_part_id

    def import_system_and_work(self, flex_data):
        """
        Insere no banco as inforações de system flex e work system flex.

        Parameters
        ----------
        flex_data : str
            Caminho do arquivo ou json com os dados.

        Returns
        -------
        None.

        """
        # DataFrame para system_flex e work_system_flex
        usecols = 'A:F,H,N:W'
        header = self.split_columns(usecols)
        if ospath.isfile(flex_data):
            df = pd.read_excel(flex_data, 0, header=None, names=header, usecols=usecols, skiprows=1)
        else:
            df = pd.read_json(flex_data)[header]
            df.drop(0, inplace=True)
        df['X'] = [x for x in range(len(df))]
        # Colunas para tb_system_flex
        dict_rename = {}
        system_flex_columns = ('B', 'A', 'P')
        system_flex_dict = Table.TbSystemFlex.create_dict(values=system_flex_columns)
        # Colunas para tb_work_system_flex
        work_system_flex_columns = ('X', 'N', 'C', 'D', 'E', 'F', 'O', 'H', 'Q', 'R', 'S', 'U', 'T', 'V', 'W')
        work_system_flex_dict = Table.TbWorkSystemFlex.create_dict(values=work_system_flex_columns)
        # Inverte a chave e o valor.
        dict_rename.update(system_flex_dict)
        dict_rename.update(work_system_flex_dict)
        dict_rename = {value: key for key, value in dict_rename.items()}
        # Renomeia as colunas
        df.rename(columns=dict_rename, inplace=True)
        df.rename(columns={'tb_wsf_id_sf': 'tb_sf_id'}, inplace=True)

        # Obtém o id das OSs.
        os_keys = {x for x in df['tb_sf_id_os']}
        os_ids = {os_num: Table.TbOsIntranet({'tb_os_num_os': os_num}).id for os_num in os_keys}

        # Atualiza o dataframe.
        df = df.round(3)
        df.replace("'", "`", inplace=True, regex=True)
        df.fillna('NULL', inplace=True)
        df['tb_sf_id_os'] = [os_ids[x] for x in df['tb_sf_id_os']]
        df['tb_sf_rev'] = [int(x.replace('R', '')) for x in df['tb_sf_rev']]

        # Cadastra system_flex
        df['tb_sf_id'] = [Table.TbSystemFlex(row.to_dict()).create_insert()[1]
                          for index, row in df[system_flex_dict.keys()].iterrows()]

        # Cadastra work system flex
        df.rename(columns={'tb_sf_id': 'tb_wsf_id_sf'}, inplace=True)
        df['tb_wsf_id '] = [Table.TbWorkSystemFlex(row.to_dict()).create_insert()[1]
                            for index, row in df[work_system_flex_dict.keys()].iterrows()]

        # Atualiza pipe flex da revisão anterior do sistema de flexibilidade
        df.rename(columns={'tb_wsf_id_sf': 'tb_sf_id'}, inplace=True)
        df_ids = df[['tb_sf_name', 'tb_sf_rev', 'tb_sf_id']].sort_values(['tb_sf_name', 'tb_sf_rev'])
        # Cria 2 dataframes, um com os ids recentes e outro com os ids antigos
        df_new_ids = df_ids.drop_duplicates(['tb_sf_name'], keep='last')
        new_index = df_new_ids.index
        df_old_ids = df_ids.drop(new_index)
        df_old_ids.reset_index(inplace=True, drop=True)
        # Busca todos os pipes que podem ter sido atualizados, atualiza o id do sistema
        pipe_update = 0
        for index, row in df_old_ids.iterrows():
            # Obtem o id da ultima revisão comparando o nome do sistema entre os 2 dataframes
            new_id = df_new_ids[df_new_ids['tb_sf_name'] == row['tb_sf_name']]['tb_sf_id'].values[0]
            # Obtém a lista de pipes com o id desatualizado
            pipe_flex_list = Table.TbPipeFlex({}).create_select(['tb_pipe_flex.tb_pf_tag_flex'],
                                                                {'tb_pipe_flex.tb_pf_id_sf': row['tb_sf_id']})
            if pipe_flex_list:
                # Atualiza o id de cada pipe
                pipe_flex_list = [{'tb_pf_tag_flex': x[0], 'tb_pf_id_sf': new_id} for x in pipe_flex_list]
                for pipe_flex_dict in pipe_flex_list:
                    Table.TbPipeFlex(pipe_flex_dict).create_insert()
                    pipe_update += 1

        status = (f'foram inseridos {len(df)} dados em system_flex e work_system_flex'
                  f', {pipe_update} pipes foram atualizados.')
        return status

    def import_time_and_pipe(self, flex_data):
        """
        Insere no banco as inforações de system flex time e pipe flex.

        Parameters
        ----------
        flex_data : str
            Caminho do arquivo ou json com os dados.

        Returns
        -------
        None.

        """
        # DataFrame para system_flex_time e pipe_flex
        usecols = 'C:K'
        header = self.split_columns(usecols)
        if ospath.isfile(flex_data):
            df2 = pd.read_excel(flex_data, 1, header=None, names=header, usecols=usecols, skiprows=1)
        else:
            df2 = pd.read_json(flex_data)[header]
            df2.drop(0, inplace=True)
        df2['D2'] = [x for x in df2['D']]
        df2['K2'] = [x for x in df2['K']]

        # Colunas para tb_pipe_flex
        dict_rename = {}
        pipe_flex_columns = ('C', 'D2', 'D', 'E', 'G', 'F', 'H', 'I', 'J')
        pipe_flex_dict = Table.TbPipeFlex.create_dict(values=pipe_flex_columns)
        # Colunas para tb_system_flex_time
        system_flex_time_columns = ('K', 'C', 'K2')
        system_flex_time_dict = Table.TbSystemFlexTime.create_dict(values=system_flex_time_columns)

        # Inverte a chave e o valor.
        dict_rename.update(pipe_flex_dict)
        dict_rename.update(system_flex_time_dict)
        dict_rename = {value: key for key, value in dict_rename.items()}

        # Renomeia as colunas
        df2.rename(columns=dict_rename, inplace=True)

        # Obtém o id dos status.
        status_keys = {x for x in df2['tb_sft_id_st']}
        status_ids = {status_key: Table.TbStatus(
            {'tb_st_type_of_ctrl': 2, 'tb_st_discipline': 'FLEXIBILIDADE', 'tb_st_work_status': status_key}).id
                      for status_key in status_keys}

        # Obtém o id da ultima revisão do sistema de flexibilidade
        system_flex_keys = {x for x in df2['tb_sft_id_sf']}
        columns = ['tb_system_flex.tb_sf_id', 'tb_system_flex.tb_sf_rev']
        system_flex_ids = {key: max(Table.TbSystemFlex({}).create_select(columns, {'tb_system_flex.tb_sf_name': key}),
                                    key=lambda x: x[1])[0] for key in system_flex_keys}
        # Atualiza o dataframe.
        df2 = df2.round(3)
        today = timezone.localtime(timezone.now()).strftime('%Y%m%d')
        df2.replace("'", "`", inplace=True, regex=True)
        df2.fillna('NULL', inplace=True)
        df2['tb_sft_id_st'] = [status_ids[x] for x in df2['tb_sft_id_st']]
        df2['tb_sft_id_sf'] = [system_flex_ids[x] for x in df2['tb_sft_id_sf']]
        df2['tb_sft_time_update'] = [today for x in range(len(df2))]
        df2['tb_pf_id_pp'] = [self.get_pipe_part_id(x) for x in df2['tb_pf_id_pp']]

        # Cadastra system_flex_time
        system_flex_time_ids = {row['tb_sft_id_st']: Table.TbSystemFlexTime(row.to_dict()).create_insert()[1]
                                for index, row in df2[system_flex_time_dict.keys()].drop_duplicates().iterrows()}
        df2['tb_sft_id'] = [system_flex_time_ids[x] for x in df2['tb_sft_id_st']]

        # Cadastra pipe_flex
        df2.rename(columns={'tb_sft_id_sf': 'tb_pf_id_sf'}, inplace=True)
        df2['tb_pf_id'] = [Table.TbPipeFlex(row.to_dict()).create_insert()[1]
                           for index, row in df2[pipe_flex_dict.keys()].iterrows()]

        status = f'foram inseridos {len(df2)} dados em system_flex_time e pipe_flex'
        return status

    def export_pipe_flex(self):
        """
        Extrai os dados do banco da tabela tb_pipe_flex.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbPipeFlex({}).create_select()
        return data

    def export_system_flex_time(self):
        """
        Extrai os dados do banco da tabela tb_system_flex_time.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbSystemFlexTime({}).create_select()
        return data

    def export_system_flex(self):
        """
        Extrai os dados do banco da tabela tb_system_flex.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbSystemFlex({}).create_select()
        return data

    def export_work_system_flex(self):
        """
        Extrai os dados do banco da tabela tb_work_system_flex.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbWorkSystemFlex({}).create_select()
        return data

class CtrlPendency:

    def __init__(self, obj_os, obj_pend, obj_discipline_dest, obj_person, num_hour=None,
                 date_time=None, pend_descrip=None, status=None):
        """
        Objeto para criar inserções de pendencias e também para retirar informações de pendencias do banco

        @param obj_os: obj() deve ser uma instancia de TbServiceOrder, gera um raise caso não for
        @param obj_pend: obj() deve ser uma instancia de TbPipePart ou TbSystemFlexTime, gera um raise se não for
        @param obj_discipline_dest: obj() deve ser uma instancia de TbDiscipline, gera um raise se não for
        @param obj_person: obj() deve ser uma instancia de TbPerson, gera um raise se não for
        @param num_hour: float() (opcional), quantidade de horas que a pessoa inseriu
        @param date_time: datetime() (opcional), caso não for passado o date_time é inserido o datetime.now() no lugar
        @param pend_descrip: str() (opicional) , descrição da pendencia
        @param status: str(), (opicional) deve ser um dos valores de status_ctrl em a1hub.utils, se caso não for passado
        será considerado status = status_ctrl[0], aconselha-se passar esse parametro.
        """
        if not isinstance(obj_os, TbServiceOrder):
            raise TypeError("num_os não é um objeto de TbServiceOrder")
        if (not isinstance(obj_discipline_dest, TbDiscipline)):
            raise TypeError("obj_discipline_dest não é objeto de TbDiscipline")
        if not isinstance(obj_person, TbPerson):
            raise TypeError("obj_person não é um objeto de TbPerson")
        if not isinstance(obj_pend, (TbPipePart, TbSystemFlex)):
            raise TypeError("obj_pend não é um objeto válido")

        self.tb_os = obj_os
        self.obj_pend = obj_pend
        self.tb_discipline_orig = self.select_obj_orig()
        self.tb_discipline_dest = obj_discipline_dest
        self.tb_person = obj_person
        self.num_hour = num_hour
        self.date_time = date_time
        self.pend_desc = pend_descrip
        self.status = status
        self.__tb_ctrl_pend = self.select_ctrl_pend()
        self.__tb_pend = self.select_pend()

    def select_obj_orig(self):
        """
        Função para selecionar o objeto de origem
        @return: retrone uma instancia de TbDiscipline
        """
        if(isinstance(self.obj_pend, TbPipePart)):
            return TbDiscipline.objects.filter(tb_disc_name='TUBULAÇÃO')[0]
        if (isinstance(self.obj_pend, TbSystemFlex)):
            return TbDiscipline.objects.filter(tb_disc_name='FLEXIBILIDADE')[0]

    def select_ctrl_pend(self):
        """
        Função para criar uma instancia de TbCtrlPendency, se caso não existir no banco um dado referente aos
        valores passados na instancia de CtrlPendency é feito uma inserção no banco
        @return: retorna uma instancia de TbCtrlPendency
        """
        tb_ctrl_pend = None
        if isinstance(self.obj_pend, TbPipePart):
            tb_ctrl_pend = TbCtrlPendency.objects.filter(tb_ctrl_pd_id_pp=self.obj_pend.tb_pp_id)

            if not tb_ctrl_pend:
                tb_ctrl_pend = TbCtrlPendency(tb_ctrl_pd_id_pp=self.obj_pend.tb_pp_id)
                tb_ctrl_pend.save()
            else:
                tb_ctrl_pend = tb_ctrl_pend[0]

        if isinstance(self.obj_pend, TbSystemFlex):
            tb_ctrl_pend = TbCtrlPendency.objects.filter(tb_ctrl_pd_id_sf=self.obj_pend)

            if not tb_ctrl_pend:
                tb_ctrl_pend = TbCtrlPendency(tb_ctrl_pd_id_sf=self.obj_pend)
                tb_ctrl_pend.save()
            else:
                tb_ctrl_pend = tb_ctrl_pend[0]

        return tb_ctrl_pend

    def select_pend(self):
        """
        Função para criar uma instancia de TbPendency, se caso não existir no banco um dado referente aos
        valores passados na instancia de CtrlPendency é feito uma inserção no banco
        @return: retorna uma instancia de TbPendency
        """
        tb_pend = TbPendency.objects.filter(tb_pd_id_so=self.tb_os, tb_pd_id_disc_orig= self.tb_discipline_orig,
                                            tb_pd_id_disc_dest=self.tb_discipline_dest, tb_pd_id_ctrl_pd=self.__tb_ctrl_pend,
                                            tb_pd_desc=self.pend_desc)
        if not tb_pend:
            tb_pend = TbPendency(tb_pd_id_so=self.tb_os, tb_pd_id_disc_orig= self.tb_discipline_orig,
                                            tb_pd_id_disc_dest=self.tb_discipline_dest, tb_pd_id_ctrl_pd=self.__tb_ctrl_pend,
                                            tb_pd_desc=self.pend_desc)
            tb_pend.save()
        else:
            tb_pend = tb_pend[0]
        return tb_pend

    def selec_last_pend_time(self):
        """
        Função para criar ouma instancia de TbPendencyTime a partir do banco de dados
        @return: retorna uma instancia de TbPendencyTime ou None caso não haja dados referentes no banco
        """

        pend_time = TbPendencyTime.objects.filter(tb_pdt_id_pd=self.__tb_pend)
        if not pend_time:
            last_pend_time = None
        else:
            last_pend_time = pend_time.latest('tb_pdt_work_load')

        return last_pend_time

    def insert_pend_time(self):
        """
        Função para inserir dados em TbPendencyTime
        @return: (1) caso a inserção seja bem sucedida, (0) caso seja feita um update no banco
        """
        last_pend_time = self.selec_last_pend_time()
        time_now = timezone.localtime(timezone.now())

        if not self.date_time:
            self.date_time = time_now

        if (not self.status) | (not (self.status in status_ctrl.values())):
            self.status = status_ctrl[1]

        if not self.num_hour:
            self.num_hour = 0

        if not last_pend_time:
            tb_pend_time = TbPendencyTime(tb_pdt_id_pd=self.__tb_pend, tb_pdt_time=self.date_time, tb_pdt_status=self.status,
                                            tb_pdt_id_person=self.tb_person, tb_pdt_work_load=self.num_hour)
            tb_pend_time.save()
            return 1
        else:
            if self.status != last_pend_time.tb_pdt_status:
                tb_pend_time = TbPendencyTime(tb_pdt_id_pd=self.__tb_pend, tb_pdt_time=self.date_time,
                                              tb_pdt_status=self.status, tb_pdt_id_person=self.tb_person,
                                              tb_pdt_work_load=self.num_hour)
                tb_pend_time.save()
                return 1
            else:
                tb_pend_time = TbPendencyTime(tb_pdt_id=last_pend_time.tb_pdt_id, tb_pdt_id_pd=self.__tb_pend,
                                              tb_pdt_time=self.date_time, tb_pdt_status=self.status,
                                              tb_pdt_id_person=self.tb_person, tb_pdt_work_load=self.num_hour)
                tb_pend_time.save()
                return 0

class PigFlex:

    def __init__(self, path, num_os):
        # indices da planilha de flexibilidade, pagina 2
        self.pg2_system = 1
        self.pg2_line = 2
        self.pg2_design_temp = 3
        self.pg2_oper_temp = 4
        self.pg2_design_press = 5
        self.pg2_oper_press = 6
        self.pg2_test_press = 7
        self.pg2_remark = 8
        self.pg2_actual_status = 10
        #########################################
        # indices da planilha de flexibilidade, pagina 1
        self.pg1_system = 0
        self.pg1_total_lines = 1
        self.pg1_calc_lines = 2
        self.pg1_project = 3
        self.pg1_resp_model = 4
        self.pg1_resp_analise = 5
        self.pg1_obs = 6
        self.pg1_f1_d = 7
        self.pg1_rework = 8
        self.pg1_f2_d = 9
        self.pg1_f3_d = 10

        self.pg1_TDSO = 11
        self.pg1_JB = 12
        self.pg1_LAC = 13
        self.pg1_VSO = 14
        self.pg1_FHT = 15
        self.pg1_BCH = 16
        self.pg1_RSI = 17
        self.pg1_GB = 18

        self.pg1_f4_d = 19
        self.pg1_actual_state = 20
        self.pg1_cii_o = 21
        self.pg1_hyd_o = 22
        self.pg1_sus_o = 23
        self.pg1_exp_o = 24
        self.pg1_f1_o = 25
        self.pg1_coment_o = 26

        self.TDSO = Person.initials_to_person('TDASO', 'thiago.oliveira')[0]
        self.JB = Person.initials_to_person('JB', 'jean.balbinoti')[0]
        self.LAC = Person.initials_to_person('VSO', 'vinicius.oliveira')[0]
        self.VSO = Person.initials_to_person('LAC', 'lucas.carvalho')[0]
        self.FHT = Person.initials_to_person('FHT', 'fernando.teixeira')[0]
        self.BCH = Person.initials_to_person('BCH', 'bernardo.henn')[0]
        self.RSI = Person.initials_to_person('RSI', 'rafael.inacio')[0]
        self.GB = Person.initials_to_person('GB', 'gelson.bieber')[0]

        df = pd.ExcelFile(path)
        date = datetime.today().strftime('%Y-%m-%dT%H:%M:%S')
        self.df_1 = df.parse(0, None, skiprows=12)
        self.df_2 = df.parse(1, None, skiprows=14)
        self.df_1.fillna('NULL', inplace=True)
        self.df_2.fillna('NULL', inplace=True)
        self.df_1.replace("'", "`", inplace=True, regex=True)
        self.t_os = TbServiceOrder.objects.get(tb_so_num=num_os)
        self.discipline = TbDiscipline.objects.get(tb_disc_name='FLEXIBILIDADE')



    def import_sys_flex(self):
        f1_st = TbStatus.objects.filter(tb_st_type_of_ctrl=2, tb_st_work_status='Liberado para cálculo (F1)',
                                        tb_st_id_disc=self.discipline)
        f2_st = TbStatus.objects.filter(tb_st_type_of_ctrl=2, tb_st_work_status='Em análise (F2)',
                                        tb_st_id_disc=self.discipline)
        f3_st = TbStatus.objects.filter(tb_st_type_of_ctrl=2, tb_st_work_status='Calculado (F3)',
                                        tb_st_id_disc=self.discipline)
        f4_st = TbStatus.objects.filter(tb_st_type_of_ctrl=2, tb_st_work_status='Tubulação ajustada (F4)',
                                        tb_st_id_disc=self.discipline)
        f1_st = f1_st[0]
        f2_st = f2_st[0]
        f3_st = f3_st[0]
        f4_st = f4_st[0]

        for index, row in self.df_1.iterrows():
            try:
                sys_flex_data = TbSystemFlex.objects.filter(tb_sf_name=row[self.pg1_system],  tb_sf_id_so=self.t_os,
                                                            tb_sf_rev=row[self.pg1_cii_o][1])
            except:
                continue

            if not sys_flex_data:
                sys_flex_data = TbSystemFlex(tb_sf_name=row[self.pg1_system],  tb_sf_id_so=self.t_os,
                                                            tb_sf_rev=row[self.pg1_cii_o][1])

                try:
                    sys_flex_data.save()
                except:
                    continue
            else:
                sys_flex_data = sys_flex_data[0]

            tb_ctrl_control = TbCtrlPendency.objects.filter(tb_ctrl_pd_id_sf=sys_flex_data)

            if not tb_ctrl_control:
                tb_ctrl_control = TbCtrlPendency(tb_ctrl_pd_id_sf=sys_flex_data)
                tb_ctrl_control.save()

            work_sys_data = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=sys_flex_data, tb_wsf_total_lines=row[self.pg1_total_lines],
                            tb_wsf_calc_lines=row[self.pg1_calc_lines], tb_wsf_project=row[self.pg1_project], tb_wsf_resp_analyze=row[self.pg1_resp_analise], tb_wsf_observ=row[self.pg1_obs],
                            tb_wsf_rework=row[self.pg1_rework], tb_wsf_hyd=row[self.pg1_hyd_o], tb_wsf_sus=row[self.pg1_sus_o], tb_wsf_exp=row[self.pg1_exp_o], tb_wsf_freq_1=row[self.pg1_f1_o],
                            tb_wsf_notes=row[self.pg1_coment_o])

            if not work_sys_data:
                work_sys_data = TbWorkSystemFlex(tb_wsf_id_sf=sys_flex_data, tb_wsf_total_lines=row[self.pg1_total_lines],
                            tb_wsf_calc_lines=row[self.pg1_calc_lines], tb_wsf_project=row[self.pg1_project], tb_wsf_resp_analyze=row[self.pg1_resp_analise], tb_wsf_observ=row[self.pg1_obs],
                            tb_wsf_rework=row[self.pg1_rework], tb_wsf_hyd=row[self.pg1_hyd_o], tb_wsf_sus=row[self.pg1_sus_o], tb_wsf_exp=row[self.pg1_exp_o], tb_wsf_freq_1=row[self.pg1_f1_o],
                            tb_wsf_notes=row[self.pg1_coment_o])
                try:
                    work_sys_data.save()
                except:
                    continue

            try:
                d1 = (row[self.pg1_f1_d])#.strftime("%Y%m%d")
                ft1 = TbSystemFlexTime(tb_sft_id_st=f1_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d1)
                ft1.save()
            except:
                d1=None
            try:
                d2 = (row[self.pg1_f2_d])#.strftime("%Y%m%d")
                ft2 = TbSystemFlexTime(tb_sft_id_st=f2_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d2)
                ft2.save()
            except:
                d2=None
            try:
                d3 = (row[self.pg1_f3_d])#.strftime("%Y%m%d")
                ft3 = TbSystemFlexTime(tb_sft_id_st=f3_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d3)
                ft3.save()
            except:
                d3=None
            try:
                d4 = (row[self.pg1_f4_d])#.strftime("%Y%m%d")
                ft4 = TbSystemFlexTime(tb_sft_id_st=f4_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d4)
                ft4.save()
            except:
                d4=None

            list_person = [(self.TDSO, row[self.pg1_TDSO]), (self.JB, row[self.pg1_JB]),
                           (self.LAC, row[self.pg1_LAC]), (self.VSO, row[self.pg1_VSO]),
                           (self.FHT, row[self.pg1_FHT]), (self.BCH, row[self.pg1_BCH]),
                           (self.RSI, row[self.pg1_RSI]), (self.GB, row[self.pg1_GB])]

            self.create_pendency(list_person, sys_flex_data)

    def Round_value(self, value):
        try:
            return round(value, 2)
        except:
            return 0

    def create_pendency(self, list_person, system_flex):

        for obj_person, num_hour in list_person:
            if num_hour:
                if num_hour != 'NULL':
                    try:
                        c = CtrlPendency(self.t_os, system_flex, self.discipline, obj_person,num_hour=num_hour, status= status_ctrl[1])
                        c.insert_pend_time()
                        d = CtrlPendency(self.t_os, system_flex, self.discipline, obj_person,num_hour=num_hour, status= status_ctrl[3])
                        d.insert_pend_time()
                    except:
                        continue

    def insert_pipe_flex(self):
        for index, row in self.df_2.iterrows():

            system = row[self.pg2_system]
            design_temp = self.Round_value(row[self.pg2_design_temp])
            oper_temp = self.Round_value(row[self.pg2_oper_temp])
            design_press = self.Round_value(row[self.pg2_design_press])
            oper_press = self.Round_value(row[self.pg2_oper_press])
            test_press = self.Round_value(row[self.pg2_test_press])
            remark = row[self.pg2_remark]
            line = row[self.pg2_line]
            print(system, line, sep='--')
            sys_id = Table.create_table({}, 'TbSystemFlex').select_last(system)
            if not sys_id or sys_id == 'NULL':
                continue
            try:
                pipe = Pipe(line,self.os_id).select_id_pipe()[1]
                if not pipe:
                    pipe = 'NULL'
            except:
                pipe = 'NULL'
            pipe_flex_data = Table.create_table({}, 'TbPipeFlex').create_dict(sys_id, pipe, line, design_temp, design_press, oper_temp, oper_press, test_press, remark)
            pipe_flex = Table.create_table(pipe_flex_data, 'TbPipeFlex')
            pipe_flex.create_insert()
