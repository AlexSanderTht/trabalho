import string
from os import path as ospath
from difflib import SequenceMatcher
import pandas as pd
from a1hub.models import TbServiceOrder, TbDiscipline, TbCtrlPendency
from a1hub.utils import Query, return_regex, regex_to_area
from django.db import IntegrityError
from django.utils import timezone
from flexibilidade.models import TbHourPersonFlex, TbPipeFlex, TbSystemFlex,TbPipeFlexHistory, TbPipeFlexTime
from intranet.utils import Person
from tubulacao.models import TbStatus
from tubulacao.utils import Pipe
from a1hub.models import TbPerson, TbTool, TbToolAccess
from .models import TbSystemFlex, TbWorkSystemFlex, TbSystemFlexTime, TbPipeFlex, TbPendencyFlex, TbPendencyFlexLogs
from .models import TbStatusPendencyFlex
from a1hub.utils import env_mail
from datetime import timedelta, datetime
import celery
import pytz
import openpyxl
from celery_progress.backend import ProgressRecorder
from celery import Celery, Task
app = Celery()

class Table:
    pass


class Flexibilidade:
    """
    Cadastra os dados nas tabelas da flexibilidade.
    """

    def __init__(self, os_num):
        self.os_num = os_num
        try:
            self.os_id = TbServiceOrder.objects.get(tb_so_num=os_num)
        except:
            raise Exception(f'A os {self.os_num} não foi encontrada no banco de dados')

    def get_pipe_part_id(self, tag_str):
        """
        Obtém o id do pipe part
        """
        try:
            pipe = Pipe(tag_str, self.os_id)
            pipe_part_id = pipe.select_id_pipe()[1]
        except:
            pipe_part_id = None
        return pipe_part_id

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

    def import_system(self, flex_data):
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
        usecols = 'A:F,H,M:W'
        header = self.split_columns(usecols)
        if ospath.isfile(flex_data):
            df = pd.read_excel(flex_data, 0, header=None, names=header, usecols=usecols, skiprows=1)
        else:
            df = pd.read_json(flex_data)[header]
            df.drop(0, inplace=True)
        df[['X', 'Y', 'Z']] = [(None, None, None) for x in range(len(df))]

        # Colunas para tb_system_flex e tb_work_system_flex
        system_flex_dict = {'B': 'tb_sf_name', 'A': 'tb_sf_id_so', 'P': 'tb_sf_rev'}
        work_system_flex_dict = {'X': 'tb_wsf_id_sf', 'N': 'tb_wsf_conn_sf', 'C': 'tb_wsf_total_lines',
                                 'D': 'tb_wsf_calc_lines', 'E': 'tb_wsf_id_per_request', 'F': 'tb_wsf_id_per_resp_analyze',
                                 'O': 'tb_wsf_observ', 'H': 'tb_wsf_rework', 'Q': 'tb_wsf_hyd', 'R': 'tb_wsf_sus',
                                 'S': 'tb_wsf_exp', 'U': 'tb_wsf_freq_1', 'T': 'tb_wsf_ope', 'V': 'tb_wsf_notes',
                                 'W': 'tb_wsf_link'}
        system_flex_time_dict = {'M': 'tb_sft_id_st', 'Y': 'tb_sft_id_sf', 'Z': 'tb_sft_time_update'}
        dict_rename = {}
        dict_rename.update(system_flex_dict)
        dict_rename.update(work_system_flex_dict)
        dict_rename.update(system_flex_time_dict)

        # Renomeia as colunas
        df.rename(columns=dict_rename, inplace=True)

        # Atualiza o dataframe.
        today = timezone.localtime(timezone.now())
        df = df.round(3)
        df.replace("'", "`", inplace=True, regex=True)
        df = df.where(pd.notnull(df), None)
        df['tb_sf_id_so'] = [self.os_id for x in df['tb_sf_id_so']]
        df['tb_sf_rev'] = [int(x.replace('R', '')) for x in df['tb_sf_rev']]
        df['tb_sft_time_update'] = [today for x in range(len(df))]
        status_ids = {status: TbStatus.objects.get(tb_st_type_of_ctrl=2,
                                                   tb_st_id_disc__tb_disc_name='FLEXIBILIDADE',
                                                   tb_st_work_status=status)
                      for status in df['tb_sft_id_st'].unique()}
        df['tb_sft_id_st'] = [status_ids[status] for status in df['tb_sft_id_st']]

        # Cadastra system_flex
        unique_keys = ['tb_sf_name', 'tb_sf_id_so', 'tb_sf_rev']
        default_keys = [x for x in system_flex_dict.values() if x not in unique_keys]
        objs = [TbSystemFlex.objects.update_or_create(defaults=row[default_keys].to_dict(), **row[unique_keys])[0]
                for index, row in df[system_flex_dict.values()].iterrows()]
        df['tb_sf_id'] = objs
        df['tb_wsf_id_sf'] = df['tb_sf_id']
        df['tb_sft_id_sf'] = df['tb_sf_id']

        # Cadastra work_system_flex
        unique_keys = ['tb_wsf_id_sf']
        default_keys = [x for x in work_system_flex_dict.values() if x not in unique_keys]
        df['tb_wsf_id_per_request'] = [None for x in df['tb_wsf_id_per_request']]
        df['tb_wsf_id_per_resp_analyze'] = [None for x in df['tb_wsf_id_per_resp_analyze']]
        objs = [TbWorkSystemFlex.objects.update_or_create(defaults=row[default_keys].to_dict(), **row[unique_keys])[0]
                for index, row in df[work_system_flex_dict.values()].iterrows()]
        df['tb_wsf_id'] = objs

        # Cadastra system_flex_time
        unique_keys = ['tb_sft_id_st', 'tb_sft_id_sf']
        default_keys = [x for x in system_flex_time_dict.values() if x not in unique_keys]
        objs = [TbSystemFlexTime.objects.update_or_create(defaults=row[default_keys].to_dict(), **row[unique_keys])[0]
                for index, row in df[system_flex_time_dict.values()].iterrows()]
        df['tb_sft_id'] = objs

        # Atualiza pipe flex da revisão anterior do sistema de flexibilidade
        df_ids = df[['tb_sf_name', 'tb_sf_rev', 'tb_sf_id']].sort_values(['tb_sf_name', 'tb_sf_rev'])
        # Dataframe com os ids da revisão atual.
        df_new_ids = df_ids.drop_duplicates(['tb_sf_name'], keep='last')
        new_index = df_new_ids.index
        df_new_ids.reset_index(inplace=True, drop=True)
        # Dataframe com os ids da revisão anterior.
        df_old_ids = df_ids.drop(new_index)
        df_old_ids.drop_duplicates(['tb_sf_name'], keep='last', inplace=True)
        df_old_ids.reset_index(inplace=True, drop=True)

        # Busca todos os pipes que podem ter sido atualizados, atualiza o id do sistema
        pipe_update = 0
        for index, row in df_old_ids.iterrows():
            # Obtem o id da ultima revisão comparando o nome do sistema entre os 2 dataframes
            new_id = df_new_ids[df_new_ids['tb_sf_name'] == row['tb_sf_name']]['tb_sf_id'].values[0]
            # Obtém a lista de pipes com o id desatualizado
            pipe_flex_list = TbPipeFlex.objects.filter(tb_pf_id_sf=row['tb_sf_id'])
            if pipe_flex_list:
                for pipe_flex in pipe_flex_list:
                    pipe_flex.tb_pf_id_sf = new_id
                pipe_flex_list.bulk_update(['tb_pf_id_sf'])
                pipe_update += len(pipe_flex_list)

        status = (f'foram inseridos/atualizados {len(df)} dados em system_flex, work_system_flex e system_flex_time'
                  f', {pipe_update} pipes foram atualizados.')
        return status

    def import_lines(self, flex_data):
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
        usecols = 'C:J'
        header = self.split_columns(usecols)
        if ospath.isfile(flex_data):
            df2 = pd.read_excel(flex_data, 1, header=None, names=header, usecols=usecols, skiprows=1)
        else:
            df2 = pd.read_json(flex_data)[header]
            df2.drop(0, inplace=True)
        df2['M'] = [x for x in df2['D']]

        # Colunas para tb_pipe_flex
        dict_rename = {}
        pipe_flex_dict = {'C': 'tb_pf_id_sf', 'M': 'tb_pf_id_pp', 'D': 'tb_pf_tag_flex',
                          'E': 'tb_pf_design_temperature',
                          'G': 'tb_pf_design_pressure', 'F': 'tb_pf_operation_temperature',
                          'H': 'tb_pf_operation_pressure', 'I': 'tb_pf_test_pressure', 'J': 'tb_pf_remark'}

        # Renomeia as colunas
        dict_rename.update(pipe_flex_dict)
        df2.rename(columns=dict_rename, inplace=True)

        # Obtém o id da ultima revisão do sistema de flexibilidade
        system_flex_ids = {system: max(TbSystemFlex.objects.filter(tb_sf_name=system),
                                       key=lambda x: x.tb_sf_rev) for system in df2['tb_pf_id_sf'].unique()}
        # Atualiza o dataframe.
        df2 = df2.round(3)
        df2.replace("'", "`", inplace=True, regex=True)
        df2 = df2.where(pd.notnull(df2), None)
        df2['tb_pf_id_pp'] = [self.get_pipe_part_id(x) for x in df2['tb_pf_id_pp']]
        df2['tb_pf_id_sf'] = [system_flex_ids[x] for x in df2['tb_pf_id_sf']]

        # Cadastra pipe_flex
        unique_keys = ['tb_pf_id_sf', 'tb_pf_tag_flex']
        default_keys = [x for x in pipe_flex_dict.values() if x not in unique_keys]
        objs = [TbPipeFlex.objects.update_or_create(defaults=row[default_keys].to_dict(), **row[unique_keys])[0]
                for index, row in df2[pipe_flex_dict.values()].iterrows()]
        df2['tb_pf_id'] = objs

        status = f'foram inseridos/atualizados {len(df2)} dados em pipe_flex'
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

    def get_dataframe(self):
        """
        Função que recebe a partir do número de OS  devolve um dataframe dos dados de flexibilidade
        @return: Dataframe() columns=[atividade, total_linhas, linhas_calculadas, projeto, responsavel, retrabalho, conexao, nome,
        iniciais, horas, obs, rev, hyd, sus, ope, frequencia, notes, link, dataF4, dataF3, dataF2, dataF1, id_system_flex, status]
        """
        query = f"""
			SELECT sf.tb_sf_id AS id_sys_flex, sf.tb_sf_name as atividade_sistema,  wsf.tb_wsf_total_lines as linhas_totais, wsf.tb_wsf_calc_lines as linhas_calculo,
            per_req.tb_per_initials as projeto,
            per_resp.tb_per_initials as responsavel,
            wsf.tb_wsf_rework as retrabalho, F1.date_f1  as liberado_F1,
            F2.date_f2 as analise_F2, F3.date_f3 as calculado_F3, F4.date_f4 as tub_ajust_F4,
            wsf.tb_wsf_conn_sf as conexao, wsf.tb_wsf_observ as obs,
            per.tb_per_name as Nome, per.tb_per_initials as Iniciais, hpf.tb_hpf_hour as horas,
            sf.tb_sf_rev as rev, wsf.tb_wsf_hyd as hyd, wsf.tb_wsf_sus as sus,wsf.tb_wsf_exp AS exp_flx, wsf.tb_wsf_ope as ope, wsf.tb_wsf_freq_1 as freq,
            wsf.tb_wsf_notes as notes, wsf.tb_wsf_link as link
            FROM tb_system_flex as sf
            INNER JOIN tb_work_system_flex as wsf
            on wsf.tb_wsf_id_sf = sf.tb_sf_id
            INNER JOIN tb_service_order as so
            on so.tb_so_id = sf.tb_sf_id_so
            left JOIN tb_hour_person_flex as hpf ON sf.tb_sf_id = hpf.tb_hpf_id_sf
            left JOIN tb_person as per ON per.tb_per_id = hpf.tb_hpf_id_per
            LEFT JOIN tb_person as per_req on wsf.tb_wsf_id_per_request = per_req.tb_per_id
            LEFT JOIN tb_person as per_resp on wsf.tb_wsf_id_per_resp_analyze = per_resp.tb_per_id
            LEFT JOIN 
            (select sf.tb_sf_id as id_sf_f1, sft.tb_sft_time_update as date_f1 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'Liberado para cálculo (F1)' OR  st.tb_st_work_status = 'Para revisão (F1.1)') AS F1
            ON F1.id_sf_f1 = sf.tb_sf_id
            LEFT JOIN
            (select sf.tb_sf_id as id_sf_f2, sft.tb_sft_time_update as date_f2 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'Em análise (F2)') AS F2
            ON F2.id_sf_f2 = sf.tb_sf_id
            LEFT JOIN
            (select sf.tb_sf_id as id_sf_f3, sft.tb_sft_time_update as date_f3 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'Calculado (F3)') AS F3
            ON F3.id_sf_f3 = sf.tb_sf_id
            LEFT JOIN
            (select sf.tb_sf_id as id_sf_f4, sft.tb_sft_time_update as date_f4 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'Tubulação ajustada (F4)') AS F4
            ON F4.id_sf_f4 = sf.tb_sf_id
            WHERE so.tb_so_num = '{self.os_num}' order by sf.tb_sf_name;
        """
        q = Query()
        df = q.select_all(query, data_frame=True)
        if df.size:
            status_filter = TbSystemFlexTime.objects.filter(tb_sft_id_sf__tb_sf_id__in=df['id_sys_flex'])
            Q_status_filter = status_filter.values('tb_sft_id_sf__tb_sf_id','tb_sft_id_sf','tb_sft_id_sf__tb_sf_name', 'tb_sft_id_st__tb_st_work_status',
                                                   'tb_sft_time_update', 'tb_sft_id_sf__tb_sf_rev')

            dict_rename_2 = {'tb_sft_id_sf__tb_sf_id':'id_sys_flex','tb_sft_id_sf':'id_system_flex',
                             'tb_sft_id_sf__tb_sf_name':'sys_flex', 'tb_sft_id_st__tb_st_work_status': 'status',
                             'tb_sft_time_update': 'time_update', 'tb_sft_id_sf__tb_sf_rev': 'revis'}

            df2 = pd.DataFrame.from_records(Q_status_filter)
            df2 = df2.rename(columns=dict_rename_2)
            df2.sort_values(["sys_flex", 'revis', "time_update"])
            df2 = df2.drop_duplicates(subset=['sys_flex','revis'], keep='last')
            data_flex = df.set_index('id_sys_flex').join(df2.set_index('id_sys_flex'), how='left')
            data_flex.sort_values('atividade_sistema')
            data_flex = data_flex.drop(['sys_flex', 'time_update', 'revis'], axis=1)
            return data_flex
        else:
            h = ['atividade_sistema', 'linhas_totais', 'linhas_calculo', 'projeto', 'responsavel', 'retrabalho',
                 'liberado_F1', 'analise_F2', 'calculado_F3', 'tub_ajust_F4', 'status','conexao', 'obs', 'Nome',
                 'Iniciais', 'horas', 'rev', 'hyd', 'sus', 'exp_flx', 'ope', 'freq', 'notes', 'link', 'id_system_flex']
            return pd.DataFrame(columns=h)

    def get_list_pipe(self):
        """
        Seleciona as informações de list pipe na forma de um dataframe
        @return: dataframe() columns=[sistema_flex, Temperatura_design, tag_pipe, Pressao_design, Temperatura_operacao,
        Pressao_operacao, Pressao_teste, Remark,id_system_flex, status, time_update, area]
        """
        dict_encode = return_regex(self.os_id, 1)

        list_pipe_flex = TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=self.os_id)
        Q = list_pipe_flex.values("tb_pf_id_sf__tb_sf_id", "tb_pf_id_sf__tb_sf_name", "tb_pf_id_sf__tb_sf_rev", "tb_pf_tag_flex", "tb_pf_design_temperature",
                                  "tb_pf_area", "tb_pf_design_pressure", "tb_pf_operation_temperature",'tb_pf_operation_pressure',
                                  "tb_pf_test_pressure", "tb_pf_remark")

        dict_rename = {"tb_pf_id_sf__tb_sf_id":'id_sys_flex', "tb_pf_id_sf__tb_sf_name": "sistema_flex", "tb_pf_id_sf__tb_sf_rev": 'rev',
                       "tb_pf_tag_flex": "tag_flex", "tb_pf_design_temperature": "Temperatura_design",
                        "tb_pf_area": "Area",
                       "tb_pf_design_pressure": "Pressao_design", "tb_pf_operation_temperature": "Temperatura_operacao",
                       "tb_pf_operation_pressure": "Pressao_operacao", "tb_pf_test_pressure": "Pressao_teste",
                       "tb_pf_remark": "Remark"}

        df = pd.DataFrame.from_records(Q)
        df = df.rename(columns=dict_rename)
        status_filter = TbSystemFlexTime.objects.filter(tb_sft_id_sf__tb_sf_id__in=df['id_sys_flex'])
        Q_status_filter = status_filter.values('tb_sft_id_sf__tb_sf_id','tb_sft_id_sf','tb_sft_id_sf__tb_sf_name', 'tb_sft_id_st__tb_st_work_status',
                                               'tb_sft_time_update')
        dict_rename_2 = {'tb_sft_id_sf__tb_sf_id':'id_sys_flex','tb_sft_id_sf':'id_system_flex',
                         'tb_sft_id_sf__tb_sf_name':'sys_flex', 'tb_sft_id_st__tb_st_work_status': 'status',
                         'tb_sft_time_update': 'time_update'}

        df2 = pd.DataFrame.from_records(Q_status_filter)
        df2 = df2.rename(columns=dict_rename_2)
        df2.sort_values(["sys_flex", "time_update"])
        df2 = df2.drop_duplicates('sys_flex', keep='last')
        data_flex = df.set_index('id_sys_flex').join(df2.set_index('id_sys_flex'), how='right')
        data_flex.sort_values('sistema_flex')
        data_flex['area'] = [regex_to_area(dict_encode, i) for i in data_flex["tag_flex"]]

        return data_flex

    def get_list_status(self):
        """
        Função para retornar uma lista com todos os status da Flexibilidade
        @return: list() lista com status da flexibilidade
        """
        discipline = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
        list_status = TbStatus.objects.filter(tb_st_id_disc=discipline)
        list_a1 = list()
        for status in list_status:
            list_a1.append(status.tb_st_work_status)
        return list_a1

    def get_list_person_flex(self, all=False):
        """
        Função que retorna lista com todas as pessoas que possuem acesso a ferramenta
        @@param: all se all True retorna uma lista com todas as pessoas ativas que possuem login
        se all False então retorna todas as pessoas que podem acessar essa ferramenta da flexibilidade.
        @return: Dataframe columns[login, iniciais]
        """
        if not all:
            tool = TbTool.objects.get(tb_tool_name='A1FlexCtrl')
            list_access = TbToolAccess.objects.filter(tb_to_ac_id_tool=tool)
            list_person = list_access.values('tb_to_ac_id_per__tb_per_id_ldap', 'tb_to_ac_id_per__tb_per_initials', 'tb_to_ac_id_per__tb_per_name')
            dict_rename = {'tb_to_ac_id_per__tb_per_id_ldap': 'login', 'tb_to_ac_id_per__tb_per_initials': 'iniciais', 'tb_to_ac_id_per__tb_per_name': 'nome'}
            df = pd.DataFrame.from_records(list_person)
            df = df.rename(columns=dict_rename)

        else:
            df = pd.DataFrame([[per.tb_per_initials, per.tb_per_id_ldap, per.tb_per_name] for per in TbPerson.objects.all() if per.tb_per_id_ldap and per.tb_per_initials])
        return df

    def status_foward(self, id_sys_flex):
        """
        Função para avançar o status para a flexibilidade, a função serve apenas para avançar do status F1 para F2,
        de F2 para F3 e de estudo para estudo concluido pois são os status que a flexibilidade avança
        @param id_sys_flex: id do sistema de flexibilidade que se deseja avançar o status.
        @return: Caso o avanço foi bem sucedido a função retorna 'Avanço do status do sistema', caso o contrário
        retorna 'Não é possivel avançar o status'
        """
        sys_flex = TbSystemFlex.objects.get(tb_sf_id=id_sys_flex)
        pend_flex = TbPendencyFlex.objects.filter(tb_pdf_id_sf=sys_flex)
        is_valid = True
        if pend_flex:
            pend_flex = pend_flex[0]
            last_pend_log = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf=pend_flex).latest(
                'tb_pdf_log_obs_rev_log')
            status_pend_log = last_pend_log.tb_pdf_log_id_spf
            is_valid = not(status_pend_log.tb_spf_name == 'NOVO' or status_pend_log.tb_spf_name == 'REJEITADO')

        tb_sys_flex = TbSystemFlex.objects.get(tb_sf_id=id_sys_flex)

        ctrl_sys_flex = SysFlexCtrl(tb_sys_flex)
        last_status = ctrl_sys_flex.last_status()
        if is_valid:
            if last_status == 'Em análise (F2)' or last_status == 'Em estudo' or last_status == 'Liberado para cálculo (F1)' \
                    or last_status == 'Para revisão (F1.1)':
                ctrl_sys_flex.status_foward()
                return "Avanço do status do sistema"
            else:
                return "Não é possivel avançar o status"
        else:
            return "É necessário Aceitar a requisição primeiro antes de avaçar o status"

    def valid_value(self, key, dict_):
        if key in dict_:
            if dict_[key]:
                return dict_[key]
        else:
            return None

    def insert_data(self, dict_in: dict, status=None):
        """
        Função para inserir dados da flexibilidade
        @param dict_in:
        {'atividade_sistema', 'linhas_totais', 'linhas_calculo', 'responsavel',
        'conexao', 'obs', 'rev', 'hyd', 'sus', 'exp_flx', 'ope', 'freq', 'notes',
        'link', 'retrabalho', 'per_horas'}
        @param status: opcional() 'Em estudo' ou  'Aguardando Tubulação (F0)'
        @return:sem retorno
        """
        dict_info = dict_in.copy()
        if 'atividade_sistema' in dict_info and 'rev' in dict_info:
            if dict_info['atividade_sistema'] and (dict_info['rev'] or dict_info['rev'] == 0):
                sys_name = dict_info['atividade_sistema']
                rev = dict_info['rev']

                sys_flex = TbSystemFlex.objects.filter(tb_sf_name=sys_name, tb_sf_rev=rev, tb_sf_id_so=self.os_id)
                if sys_flex:
                    sys_flex = sys_flex[0]
                else:
                    sys_flex = TbSystemFlex(tb_sf_name=sys_name, tb_sf_rev=rev, tb_sf_id_so=self.os_id)
                sys_flex.save()
                dict_info.pop('atividade_sistema')
                dict_info.pop('rev')

                wsf = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=sys_flex)
                if wsf:
                    wsf = wsf[0]
                else:
                    wsf = TbWorkSystemFlex()
                    wsf.tb_wsf_id_sf = sys_flex

                dict_hour_per = None
                for key, value in dict_info.items():
                    if key == 'linhas_totais' and value:
                        wsf.tb_wsf_total_lines = value
                    elif key == 'linhas_calculo' and value:
                        wsf.tb_wsf_calc_lines = value
                    elif key == 'conexao' and value:
                        wsf.tb_wsf_conn_sf = value
                    elif key == 'obs' and value:
                        wsf.tb_wsf_observ = value
                    elif key == 'hyd' and value:
                        wsf.tb_wsf_hyd = value
                    elif key == 'sus' and value:
                        wsf.tb_wsf_sus = value
                    elif key == 'exp_flx' and value:
                        wsf.tb_wsf_exp = value
                    elif key == 'ope' and value:
                        wsf.tb_wsf_ope = value
                    elif key == 'freq' and value:
                        wsf.tb_wsf_freq_1 = value
                    elif key == 'notes' and value:
                        wsf.tb_wsf_notes = value
                    elif key == 'link' and value:
                        wsf.tb_wsf_link = value
                    elif key == 'retrabalho' and value:
                        wsf.tb_wsf_rework = value
                    elif key == 'responsavel' and value:
                        resp = TbPerson.objects.get(tb_per_id_ldap=value)
                        wsf.tb_wsf_id_per_resp_analyze = TbPerson.objects.get(tb_per_id_ldap=value)
                        pendency = PendFlex(self.os_num)
                        pendency.replace_solver(sys_flex, resp)
                    elif key == 'per_horas' and value:
                        dict_hour_per = value
                wsf.save()

                if dict_hour_per:
                    for person, hour in dict_hour_per.items():
                        self.insert_hour_per(sys_flex, person, hour)

                if not status:
                    tb_status = TbStatus.objects.get(tb_st_work_status='Aguardando Tubulação (F0)')
                    sys_flex_time = TbSystemFlexTime.objects.filter(tb_sft_id_sf=sys_flex)
                    if not sys_flex_time:
                        sys_flex_time = TbSystemFlexTime(tb_sft_id_sf=sys_flex, tb_sft_id_st=tb_status,
                                                         tb_sft_time_update=datetime.now())
                        sys_flex_time.save()
                elif status == 'Em estudo':
                    tb_status = TbStatus.objects.get(tb_st_work_status='Em estudo')
                    sys_flex_time = TbSystemFlexTime.objects.filter(tb_sft_id_sf=sys_flex)
                    if not sys_flex_time:
                        sys_flex_time = TbSystemFlexTime(tb_sft_id_sf=sys_flex, tb_sft_id_st=tb_status,
                                                         tb_sft_time_update=datetime.now())
                        sys_flex_time.save()

    def insert_hour_per(self, sys_flex: TbSystemFlex, login, hour):
        """
        Função para inserir a quantidade de horas por pessoa para um determinado sistema de flexibilidade
        @param sys_flex: instancia de TbSystemFlex
        @param login: id do ldap 'nome.sobrenome'
        @param hour: numero de horas.
        @return: sem retorno
        """
        per = TbPerson.objects.get(tb_per_id_ldap=login)
        hour_per = TbHourPersonFlex.objects.filter(tb_hpf_id_sf=sys_flex, tb_hpf_id_per=per)
        if hour_per:
            hour_per = hour_per[0]
            hour_per.tb_hpf_hour = float(hour)
        else:
            hour_per = TbHourPersonFlex(tb_hpf_id_sf=sys_flex, tb_hpf_id_per=per, tb_hpf_hour=hour)
        hour_per.save()

    def insert_first_hour(self):
        """
        Insere horas das pessoas que inicialmente poderão inserir horas no projeto.
        sem essa função após a primeira inserção dos sistemas no banco não haverá pessoas para se atribuirem hora
        @return: sem retorno
        """
        list_per_flex = TbToolAccess.objects.filter(tb_to_ac_id_tool__tb_tool_name='A1FlexSis', tb_to_ac_id_acc=2).values(
            'tb_to_ac_id_per__tb_per_id_ldap')
        first_sys_flex = TbSystemFlex.objects.filter(tb_sf_id_so=self.os_id)[0]

        for i in list_per_flex:
            self.insert_hour_per(first_sys_flex, i['tb_to_ac_id_per__tb_per_id_ldap'], 0.1)


class SysFlexCtrl:
    def __init__(self, sys_flex):
        """
        Essa classe serve para controlar o avanço de status e para controlar as tabelas tb_system_flex,
        tb_work_system_flex e tb_system_flex_time
        @param sys_flex: obj(TbSystemFlex) função vai controlar esse sistema de flexibilidade
        """
        self.email_sender = 'a1hub@a1.ind.br'
        self.sys_flex = sys_flex
        self.wsf = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=self.sys_flex)
        self.discipline = TbDiscipline.objects.get(tb_disc_name='FLEXIBILIDADE')

    def last_status(self):
        """
        Função para retornar o ultimo status do sistema de flexibilidade
        @return: se caso haja um sistema associado a função retorna o ultimo status da flexibilidade
        """
        sys_flex_time = TbSystemFlexTime.objects.filter(tb_sft_id_sf=self.sys_flex).latest('tb_sft_time_update')
        if sys_flex_time:
            return sys_flex_time.tb_sft_id_st.tb_st_work_status
        else:
            return None

    def status_foward(self, login_req=None):
        """
        Função para avançar o status de flexibilidade de forma geral, a regra utilizada é:
        Aguardando Tubulação (F0) => Liberado para cálculo (F1)
        Liberado para cálculo (F1) ou Para revisão (F1.1) => Em análise (F2)
        Em análise (F2) => Calculado (F3)
        Calculado (F3) => Tubulação ajustada (F4)
        Tubulação ajustada (F4) => Liberado para cálculo (F1)
        Em estudo => Em estudo, ok

        @return: True para uma mudança de status bem sucedida ou False para uma mudana de status que não está compreendida
        nessa regra.
        """
        SistemaR0SubirComR1 = None;
        SistemaAtual = self.sys_flex;
        if(SistemaAtual.tb_sf_rev == 1):
            SistemaR0Teste = TbSystemFlex.objects.filter(tb_sf_name=SistemaAtual.tb_sf_name, tb_sf_id_so=SistemaAtual.tb_sf_id_so, tb_sf_rev=0).first()
            if(SistemaR0Teste):
                StatusF4 = TbStatus.objects.filter(tb_st_work_status='Tubulação ajustada (F4)', tb_st_id_disc=3).first()
                TesteF4 = TbSystemFlexTime.objects.filter(tb_sft_id_st=StatusF4, tb_sft_id_sf=SistemaR0Teste)
                if(len(TesteF4) == 0):
                    SistemaR0SubirComR1 = SistemaR0Teste;



        timenow = datetime.now()
        last_status = self.last_status()

        if login_req:
            req = TbPerson.objects.get(tb_per_id_ldap=login_req)
        else:
            req = None
        br_tz = pytz.timezone('America/Sao_Paulo')
        PipesFlex = TbPipeFlex.objects.filter(tb_pf_id_sf=self.sys_flex) #Atualizar status das linhas
        for pipe in PipesFlex:
            if(pipe.tb_pf_id_st.tb_st_work_status=="Aguardando Tubulação (F0)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Liberado para cálculo (F1)', tb_st_id_disc=3).first()
                if(StatusNovo):
                    pipe.tb_pf_id_st=StatusNovo
                    pipe.save()
                    PPFlxTime = TbPipeFlexTime(tb_pft_id_st=StatusNovo, tb_pft_id_pf=pipe,
                                               tb_pft_time_update=datetime.now(br_tz),
                                               tb_pft_id_so=self.sys_flex.tb_sf_id_so)
                    PPFlxTime.save()
            elif(pipe.tb_pf_id_st.tb_st_work_status=="Liberado para cálculo (F1)" or pipe.tb_pf_id_st.tb_st_work_status=="Para revisão (F1.1)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Em análise (F2)', tb_st_id_disc=3).first()
                if(StatusNovo):
                    pipe.tb_pf_id_st=StatusNovo
                    pipe.save()
                    PPFlxTime = TbPipeFlexTime(tb_pft_id_st=StatusNovo, tb_pft_id_pf=pipe,
                                               tb_pft_time_update=datetime.now(br_tz),
                                               tb_pft_id_so=self.sys_flex.tb_sf_id_so)
                    PPFlxTime.save()
            elif (pipe.tb_pf_id_st.tb_st_work_status == "Em análise (F2)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Calculado (F3)', tb_st_id_disc=3).first()
                if (StatusNovo):
                    pipe.tb_pf_id_st = StatusNovo
                    pipe.save()
                    PPFlxTime = TbPipeFlexTime(tb_pft_id_st=StatusNovo, tb_pft_id_pf=pipe,
                                               tb_pft_time_update=datetime.now(br_tz),
                                               tb_pft_id_so=self.sys_flex.tb_sf_id_so)
                    PPFlxTime.save()
            elif (pipe.tb_pf_id_st.tb_st_work_status == "Calculado (F3)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Tubulação ajustada (F4)', tb_st_id_disc=3).first()
                if (StatusNovo):
                    pipe.tb_pf_id_st = StatusNovo
                    pipe.save()
                    PPFlxTime = TbPipeFlexTime(tb_pft_id_st=StatusNovo, tb_pft_id_pf=pipe,
                                               tb_pft_time_update=datetime.now(br_tz),
                                               tb_pft_id_so=self.sys_flex.tb_sf_id_so)
                    PPFlxTime.save()


        PipesFlex = TbPipeFlex.objects.filter(tb_pf_id_sf=self.sys_flex) #Atualizar status das linhas
        for pipe in PipesFlex:
            if(pipe.tb_pf_id_st.tb_st_work_status=="Aguardando Tubulação (F0)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Liberado para cálculo (F1)', tb_st_id_disc=3).first()
                if(StatusNovo):
                    pipe.tb_pf_id_st=StatusNovo
                    pipe.save()
            elif(pipe.tb_pf_id_st.tb_st_work_status=="Liberado para cálculo (F1)" or pipe.tb_pf_id_st.tb_st_work_status=="Para revisão (F1)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Em análise (F2)', tb_st_id_disc=3).first()
                if(StatusNovo):
                    pipe.tb_pf_id_st=StatusNovo
                    pipe.save()
            elif (pipe.tb_pf_id_st.tb_st_work_status == "Em análise (F2)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Calculado (F3)', tb_st_id_disc=3).first()
                if (StatusNovo):
                    pipe.tb_pf_id_st = StatusNovo
                    pipe.save()
            elif (pipe.tb_pf_id_st.tb_st_work_status == "Calculado (F3)"):
                StatusNovo = TbStatus.objects.filter(tb_st_work_status='Tubulação ajustada (F4)', tb_st_id_disc=3).first()
                if (StatusNovo):
                    pipe.tb_pf_id_st = StatusNovo
                    pipe.save()


        if last_status == 'Aguardando Tubulação (F0)':
            list_pipe_flex = TbPipeFlex.objects.filter(tb_pf_id_sf=self.sys_flex)
            self.sys_flex = TbSystemFlex(tb_sf_name=self.sys_flex.tb_sf_name, tb_sf_id_so=self.sys_flex.tb_sf_id_so,
                                        tb_sf_rev=1)
            self.sys_flex.save()

            for pipe_flex in list_pipe_flex:
                pipe_flex.tb_pf_id_sf = self.sys_flex
                pipe_flex.save()

            self.wsf = TbWorkSystemFlex(tb_wsf_id_sf=self.sys_flex, tb_wsf_conn_sf=self.wsf.tb_wsf_conn_sf,
                                        tb_wsf_total_lines=self.wsf.tb_wsf_total_lines,
                                        tb_wsf_calc_lines=self.wsf.tb_wsf_calc_lines,
                                        tb_wsf_id_per_request=req)
            self.wsf.save()
            status = TbStatus.objects.get(tb_st_work_status='Liberado para cálculo (F1)',tb_st_id_disc=self.discipline)
            sys_flex_time = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=self.sys_flex, tb_sft_time_update=timenow)
            sys_flex_time.save()
            self.env_email("Avanço do Sistema de flexibilidade para o Status " +status.tb_st_work_status)
            return True
        elif last_status == 'Para revisão (F1.1)' or last_status == 'Liberado para cálculo (F1)':
            status = TbStatus.objects.get(tb_st_work_status='Em análise (F2)',tb_st_id_disc=self.discipline)
            sys_flex_time = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=self.sys_flex, tb_sft_time_update=timenow)
            sys_flex_time.save()
            if(SistemaR0SubirComR1 and len(TbSystemFlexTime.objects.filter(tb_sft_id_st=status,tb_sft_id_sf=SistemaR0SubirComR1))==0):
                sys_flex_timeR0 = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=SistemaR0SubirComR1, tb_sft_time_update=timenow)
                sys_flex_timeR0.save()
            self.env_email("Avanço do Sistema de flexibilidade para o Status " + status.tb_st_work_status)
            return True
        elif last_status == 'Em análise (F2)':
            status = TbStatus.objects.get(tb_st_work_status='Calculado (F3)',tb_st_id_disc=self.discipline)
            sys_flex_time = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=self.sys_flex, tb_sft_time_update=timenow)
            sys_flex_time.save()
            if(SistemaR0SubirComR1 and len(TbSystemFlexTime.objects.filter(tb_sft_id_st=status,tb_sft_id_sf=SistemaR0SubirComR1))==0):
                sys_flex_timeR0 = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=SistemaR0SubirComR1, tb_sft_time_update=timenow)
                sys_flex_timeR0.save()
            self.env_email("Avanço do Sistema de flexibilidade para o Status " + status.tb_st_work_status)

            return True
        elif last_status == 'Calculado (F3)':
            status = TbStatus.objects.get(tb_st_work_status='Tubulação ajustada (F4)',tb_st_id_disc=self.discipline)
            sys_flex_time = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=self.sys_flex, tb_sft_time_update=timenow)
            sys_flex_time.save()
            if(SistemaR0SubirComR1 and len(TbSystemFlexTime.objects.filter(tb_sft_id_st=status,tb_sft_id_sf=SistemaR0SubirComR1))==0):
                sys_flex_timeR0 = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=SistemaR0SubirComR1, tb_sft_time_update=timenow)
                sys_flex_timeR0.save()
            self.env_email("Avanço do Sistema de flexibilidade para o Status " + status.tb_st_work_status)

            return True
        elif last_status == 'Tubulação ajustada (F4)':
            rev_sys = self.sys_flex.tb_sf_rev + 1

            list_pipe_flex = TbPipeFlex.objects.filter(tb_pf_id_sf=self.sys_flex)


            self.sys_flex = TbSystemFlex(tb_sf_name=self.sys_flex.tb_sf_name, tb_sf_id_so=self.sys_flex.tb_sf_id_so,
                                         tb_sf_rev=rev_sys)
            self.sys_flex.save()

            for pipe_flex in list_pipe_flex:
                pipe_flex.tb_pf_id_sf = self.sys_flex
                pipe_flex.save()

            self.wsf = TbWorkSystemFlex(tb_wsf_id_sf=self.sys_flex, tb_wsf_conn_sf=self.wsf.tb_wsf_conn_sf,
                                        tb_wsf_total_lines=self.wsf.tb_wsf_total_lines,
                                        tb_wsf_calc_lines=self.wsf.tb_wsf_calc_lines,
                                        tb_wsf_id_per_request=self.wsf.tb_wsf_id_per_request,
                                        tb_wsf_id_per_resp_analyze=req)
            self.wsf.save()

            status = TbStatus.objects.get(tb_st_work_status='Para revisão (F1.1)', tb_st_id_disc=self.discipline)
            sys_flex_time = TbSystemFlexTime(tb_sft_id_st=status, tb_sft_id_sf=self.sys_flex,
                                             tb_sft_time_update=timenow)
            sys_flex_time.save()
            self.env_email("Avanço do Sistema de flexibilidade para o Status " + status.tb_st_work_status)

            return True
        elif last_status == 'Em estudo':
            status = TbStatus.objects.get(tb_st_work_status='OK, estudo concluído',tb_st_id_disc=self.discipline)
            sys_flex_time = TbSystemFlexTime(tb_sft_id_st=status,tb_sft_id_sf=self.sys_flex, tb_sft_time_update=timenow)
            sys_flex_time.save()
            self.env_email("Avanço do Sistema de flexibilidade para o Status " + status.tb_st_work_status)
            return True
        return False

    def select_last_sys_flex(self):
        """
        Função que a partir do systema de flexibilidade, retorna o objeto do ultimo systema de flexibilidade
        atualizando no processo tb_sys_flex e tb_work_sys_flex
        @return: obj() de tb_sys_flex ou None para o caso de não encontrar nenhum objeto
        """
        name_sys = self.sys_flex.tb_sf_name
        last_sys = TbSystemFlex.objects.filter(tb_sf_name=name_sys, tb_sf_id_so=self.sys_flex.tb_sf_id_so).latest('tb_sf_rev')
        self.sys_flex = last_sys

        try:
            self.wsf = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=self.sys_flex)
        except:
            self.wsf = None

        return last_sys

    def add_per_request(self, per_request: TbPerson):
        """
        Função para adicionar um adicionar uma pessoa que será o request no sistema de flexibilidade
        @param per_request: obj() de Tbperson
        @return: sem retorno
        """
        self.wsf.tb_wsf_id_per_request = per_request
        self.wsf.save()

    def add_per_resp_analyze(self, resp_analyze: TbPerson):
        """
        Função para adicionar um adicionar uma pessoa que será o solver no sistema de flexibilidade
        @param per_request: obj() de Tbperson
        @return: sem retorno
        """
        self.wsf.tb_wsf_id_per_resp_analyze = resp_analyze
        self.wsf.save()

    def env_email(self, string, time_now=None, obs=None):
        """
        função para enviar um email para o request e para o solver informando o status do sistema de flexibilidade
        @param string: str() mensagem que será enviada para a pessoa
        @param time_now: datetime() data e hora da inserção do status
        @param obs: str() a observação que o solver colocou na resposta da pendência
        @return: sem retorno
        """
        list_email = list()
        request = self.wsf.tb_wsf_id_per_request
        solver = self.wsf.tb_wsf_id_per_resp_analyze
        string_mail = str()
        subject = "Report Flexibilidade"
        name_solver = ''
        name_request = ''
        if request:
            if request.tb_per_id_ldap:
                list_email.append(request.tb_per_id_ldap+'@a1.ind.br')
                name_request = request.tb_per_name

        if solver:
            if solver.tb_per_id_ldap:
                list_email.append(solver.tb_per_id_ldap+'@a1.ind.br')
                name_solver = solver.tb_per_name

        if not time_now:
            time_now = datetime.now().strftime("%d-%m-%Y %H:%M")
        else:
            time_now = time_now.strftime("%d-%m-%Y %H:%M")

        string_mail += 'Nome do sistema: '+ self.sys_flex.tb_sf_name + "\n\nRevisão do sistema: " + str(self.sys_flex.tb_sf_rev) + '\n\n'
        if name_solver:
            string_mail += 'Responsável flexibilidade: ' + name_solver+"\n\n"
        string_mail += 'Responsável Tubulação: ' + name_request+"\n\n"
        string_mail += string + "\nFoi enviado em " + time_now + "\n\n"
        if obs:
            string_mail +='Motivo:' + obs
        #if string_mail:
        #    env_mail(list_email, subject, string_mail, fer_mail=self.email_sender)

class PendFlex:

    def __init__(self, num_os):
        """
        classe para controlar o numero da os
        @param num_os: numero da os Ex. 2121
        """
        self.t_os = TbServiceOrder.objects.get(tb_so_num=num_os)

    def request_flex_request(self, req_flex):
        """
        Função para criar uma nova pendencia para a flexibilidade
        @param req_flex: tuple() (id_sys_flex, isometrico, arquivo_pd2c, observacao, demanda, login)
        id_sys_flex = id do sistema de flexibilidade
        isomentro = str() path para o isometrico
        arquivo_pd2c = str() path para o arquivo
        observacao = str() comentário feito para liberar o sistema de flexibilidade
        demanda = 'TUBULAÇÃO' ou 'FLEXIBILIDADE' ou 'SUPORTAÇÃO' ou 'EQUIPAMENTOS' ou 'CLIENTE'
        logint = id do ldap -> nome.sobrenome
        @param login: str() login do usuário => 'nome.sobrenome'
        @return: retorna uma string com a informação da inserção.
        """
        id_sys_flex, isometrico, arquivo_pd2c, observacao, demanda, login = req_flex
        timenow = datetime.now()
        # criação da pessoa
        person = TbPerson.objects.filter(tb_per_id_ldap=login)
        # verifica se existe uma pessoa e caso exista pega o objeto dessa pessoa
        if not person:
            raise ValueError("Login incorreto")
        else:
            person = person[0]
        # verifica se existe um sistema de flexibilidade com o id recebido na função
        tb_sys_flex = TbSystemFlex.objects.filter(tb_sf_id=id_sys_flex).first()
        # pega o objeto caso exista, caso não exista gera um rise
        if not tb_sys_flex:
            raise ValueError("Id do system flex não foi encontrado")
        ObjSFCtrl = SysFlexCtrl(tb_sys_flex)
        tb_sys_flex = ObjSFCtrl.select_last_sys_flex()
        last_status_pend_flex = ObjSFCtrl.last_status()
        if last_status_pend_flex == 'Aguardando Tubulação (F0)' or last_status_pend_flex == 'Tubulação ajustada (F4)'\
                or last_status_pend_flex == 'Liberado para cálculo (F1)' or last_status_pend_flex == 'Para revisão (F1.1)':
            # Verifica se ha alguma pendencia no banco, caso não haja nenhuma cadastrada, insere um valor em TbPendencyFlex
            if last_status_pend_flex == 'Tubulação ajustada (F4)' or last_status_pend_flex == 'Aguardando Tubulação (F0)':
                ObjSFCtrl.status_foward(login_req=login)
                tb_sys_flex = ObjSFCtrl.sys_flex
            ObjSFCtrl.add_per_request(person)

            pend_flex_bank = TbPendencyFlex.objects.filter(tb_pdf_id_sf=tb_sys_flex)

            if not pend_flex_bank:
                status_pend_flex = TbStatusPendencyFlex.objects.get(tb_spf_name='NOVO')
                pend_flex_bank = TbPendencyFlex(tb_pdf_id_sf=tb_sys_flex, tb_pdf_path_iso=isometrico,
                                                tb_pdf_path_pd2=arquivo_pd2c, tb_pdf_demand=demanda)
                pend_flex_bank.save()

                pend_log = TbPendencyFlexLogs(tb_pdf_log_id_pdf=pend_flex_bank, tb_pdf_log_id_per_request=person,
                                              tb_pdf_log_time_request=timenow, tb_pdf_log_obs_request=observacao,
                                              tb_pdf_log_obs_rev_log=0, tb_pdf_log_id_spf=status_pend_flex)
                pend_log.save()
                ObjSFCtrl.env_email('\nNova pendência criada\n', time_now=timenow, obs=observacao)
                return 'Pendencia inserida com sucesso!'
            else:
                pend_flex_bank = pend_flex_bank[0]
            # Verirfica se ha algum se o status  que é igual a 'novo', o que siginifica que a pendencia já foi inserida e
            # está esperando uma pessoa da flexibilidade aceitar ou rejeitar.
            last_pend_log = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf=pend_flex_bank).latest(
                'tb_pdf_log_obs_rev_log')

            if not last_pend_log:
                status_pend_flex = TbStatusPendencyFlex.objects.get(tb_spf_name='NOVO')
                pend_log = TbPendencyFlexLogs(tb_pdf_log_id_pdf=pend_flex_bank, tb_pdf_log_id_per_request=person,
                                              tb_pdf_log_time_request=timenow, tb_pdf_log_obs_request=observacao,
                                              tb_pdf_log_obs_rev_log=0, tb_pdf_log_id_spf=status_pend_flex)
                pend_log.save()
                return 'Houve um erro na inserção da pendência anterior, foi criado uma nova pendência!'
            else:
                status_pend = last_pend_log.tb_pdf_log_id_spf

            if status_pend.tb_spf_name == 'NOVO':# status de Pendencia ja inserida anteriormente
                return 'Não foi possivel inserir, pendência já foi criada e está aguardando resposta da flexibilidade'

            elif status_pend.tb_spf_name == 'REJEITADO':# status de pendencia fechada e rejeitada.
                actual_rev = last_pend_log.tb_pdf_log_obs_rev_log + 1
                status_pend_flex = TbStatusPendencyFlex.objects.get(tb_spf_name='NOVO')

                pend_log = TbPendencyFlexLogs(tb_pdf_log_id_pdf=pend_flex_bank, tb_pdf_log_id_per_request=person,
                                              tb_pdf_log_time_request=timenow, tb_pdf_log_obs_request=observacao,
                                              tb_pdf_log_obs_rev_log=actual_rev, tb_pdf_log_id_spf=status_pend_flex)
                pend_log.save()

                ObjSFCtrl.env_email('Nova pendência criada\n', time_now=timenow, obs=observacao)
                return 'Pendência Aceita!'
            else:# caso a pendencia já foi aceita ou já foi atendida os comentários
                return "Não foi possivel inserir mais pendências para essa revisão"
        else:
            return "Necessário finalizar a revisão anterior"

    def solver_flex(self, solv_flex):
        """
        Função para solucionar a pendencia da flexibilidade
        @param solv_flex:tuple() = (id_sys_flex, observacao, status, login)
        observacao = str() comentário feito para aceitar ou não a requisição da flexibilidade
        status = 'ACEITO' OU 'REJEITADO'
        login= id do ldap -> nome.sobrenome
        @return: retorna uma string com a informação da inserção.
        """
        id_sys_flex, observacao, status, login = solv_flex
        timenow = datetime.now()
        # criação um objeto da pessoa
        person = TbPerson.objects.get(tb_per_id_ldap=login)

        # cria um objeto do sistema de flexibilidade com o id recebido na função
        tb_sys_flex = TbSystemFlex.objects.get(tb_sf_id=id_sys_flex)
        work_sys_flex = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=tb_sys_flex)

        pend_flex = TbPendencyFlex.objects.filter(tb_pdf_id_sf=tb_sys_flex)

        if pend_flex:
            pend_flex = pend_flex[0]
        else:
            return "Não há pendencias para esse sistema de flexibilidade"

        last_pend_log = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf=pend_flex).latest(
            'tb_pdf_log_obs_rev_log')

        if not last_pend_log:
            return 'houve um problema, é necessário a criação de uma nova pendência!'

        status_pend_flex = last_pend_log.tb_pdf_log_id_spf
        status_pend_flex_novo = TbStatusPendencyFlex.objects.get(tb_spf_name='NOVO')
        ObjSFCtrl = SysFlexCtrl(tb_sys_flex)
        last_status_flex = ObjSFCtrl.last_status()
        if last_status_flex == 'Para revisão (F1.1)' or last_status_flex == 'Liberado para cálculo (F1)':

            if status_pend_flex == status_pend_flex_novo:
                if status == 'ACEITO':
                    last_pend_log.tb_pdf_log_id_spf = TbStatusPendencyFlex.objects.get(tb_spf_name='ACEITO')
                    last_pend_log.save()

                    if not work_sys_flex.tb_wsf_id_per_resp_analyze:
                        work_sys_flex.tb_wsf_id_per_resp_analyze = person
                    work_sys_flex.tb_wsf_id_per_request = last_pend_log.tb_pdf_log_id_per_request
                    work_sys_flex.save()
                    ObjSFCtrl.env_email(f"Pendência Aceita por {person.tb_per_name}")

                else:  #status == 'REJEITADO'
                    last_pend_log.tb_pdf_log_id_spf = TbStatusPendencyFlex.objects.get(tb_spf_name='REJEITADO')
                    last_pend_log.save()
                    ObjSFCtrl.env_email(f"Pendência rejeitada por {person.tb_per_name}")
                last_pend_log.tb_pdf_log_obs_solver = observacao
                last_pend_log.tb_pdf_log_time_solver = timenow
                last_pend_log.tb_pdf_log_id_per_solver = person
                last_pend_log.save()

                return "Inserção bem sucedida!"
            else:
                return "Status não permite esse tipo de ajuste"
        else:
            return "Status não permite esse tipo de ajuste"

    def request_flex_final(self, req_flex):
        """
        Função para o projetista dizer que atendeu todos os comentários
        @param req_flex: tuple() (id_sys_flex, login)
        @return: retorna string com informação da inserção
        """
        id_sys_flex, login = req_flex
        tb_sys_flex = TbSystemFlex.objects.get(tb_sf_id=id_sys_flex)

        ObjSFCtrl = SysFlexCtrl(tb_sys_flex)
        last_status_flex = ObjSFCtrl.last_status()

        pend_flex = TbPendencyFlex.objects.get(tb_pdf_id_sf=tb_sys_flex)
        last_pend_log = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf=pend_flex).latest(
            'tb_pdf_log_obs_rev_log')

        if not last_pend_log:
            return 'Houve um erro, é necessário criar uma nova pendência para esse sistema'

        if last_status_flex == 'Calculado (F3)':
            last_pend_log.tb_pdf_log_id_spf = TbStatusPendencyFlex.objects.get(tb_spf_name='ATENDIDO')
            last_pend_log.save()
            ObjSFCtrl.status_foward()
            return "Comentários atendidos"
        return "Não foi possivel atender os comentários."

    def list_pend_flex_to_flex(self, Person=None):
        """
        Função para listar todas as pendencias para a flexibilidade
        @return: retorna um dataframe
        columns = ['id_sys_flex', 'nome_sys_flex', 'rev_sys_flex','nome_solver', 'resultado_requisicao',
        'data_resposta', 'obs_solver']
        """
        if Person is None:
            list_pend_flex = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_id_so=self.t_os)
        else:
            person = TbPerson.objects.get(tb_per_id_ldap=Person)

            list_pend_flex = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_id_so=self.t_os,
                                                               tb_pdf_log_id_per_request=person)

        Q = list_pend_flex.values('tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_id', 'tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_name',
                                  'tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_rev','tb_pdf_log_id_pdf__tb_pdf_path_iso',
                                  'tb_pdf_log_id_pdf__tb_pdf_path_pd2', 'tb_pdf_log_id_spf',
                                  'tb_pdf_log_id_pdf__tb_pdf_demand', 'tb_pdf_log_id_per_request__tb_per_name',
                                  'tb_pdf_log_time_request', 'tb_pdf_log_obs_request', 'tb_pdf_log_id_per_solver__tb_per_name',
                                  'tb_pdf_log_time_solver', 'tb_pdf_log_obs_solver', 'tb_pdf_log_obs_rev_log',
                                  'tb_pdf_log_id_spf__tb_spf_name')

        dict_rename = {'tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_id':'id_sys_flex','tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_name':'nome_sys_flex',
                       'tb_pdf_log_id_pdf__tb_pdf_id_sf__tb_sf_rev':'rev_sys_flex','tb_pdf_log_id_pdf__tb_pdf_path_iso':'path_iso',
                       'tb_pdf_log_id_pdf__tb_pdf_path_pd2':'path_pd2', 'tb_pdf_log_id_spf':'id_pend_log',
                       'tb_pdf_log_id_pdf__tb_pdf_demand':'demanda', 'tb_pdf_log_id_per_request__tb_per_name':'nome_requerente',
                       'tb_pdf_log_time_request':'data_requerimento', 'tb_pdf_log_obs_request':'obs_requerimento',
                       'tb_pdf_log_id_per_solver__tb_per_name':'nome_solver',
                       'tb_pdf_log_time_solver':'data_solver', 'tb_pdf_log_obs_solver':'obs_solver', 'tb_pdf_log_obs_rev_log':'rev_log',
                       'tb_pdf_log_id_spf__tb_spf_name': 'resultado_requisicao'}

        if Q:  # Se a query existe
            df = pd.DataFrame.from_records(Q)
            df = df.rename(columns=dict_rename)
        else:  # Se não existe retorna o dataframe apenas com a header para não dar erro em OS sem registros
            df = pd.DataFrame(columns=[dict_rename[k] for k in dict_rename.keys()])
        #df['area'] = [regex_to_area(dict_encode, i) for i in df["TAG_FLEX"]]
        return df

    def replace_solver(self, sys_flex: TbSystemFlex, person: TbPerson):
        pend = TbPendencyFlex.objects.filter(tb_pdf_id_sf=sys_flex)
        if pend:
            pend = pend[0]
            pend_log = TbPendencyFlexLogs.objects.filter(tb_pdf_log_id_pdf=pend)
            if pend_log:
                for plf in pend_log:
                    plf.tb_pdf_log_id_per_solver = person
                    plf.save()


class DashBoardsFlex:
    """
    Essa classe contém métodos que retornam os dados necessários para gerar os dashboards de flexibilidade
    """

    def __init__(self, num_os):
        """
        A classe se inicia com o número da OS enviado pelo usuário no front-end
        """
        self.num_os = num_os
        self.flex = Flexibilidade(self.num_os)  # Inicia a classe de flexibilidade como variável da classe dashboards
        self.t_os = TbServiceOrder.objects.get(tb_so_num=num_os)
        self.df_sis = self.flex.get_dataframe()
        self.df_pipe = self.flex.get_list_pipe()

    def flex_dash_table_sis(self):
        """
        Função responsável por criar a tabela dos sistemas de flexibilidade que será lida pelo front-end
        returns: tuple
            plan, header
            plan é a planilha em forma de lista [[linha1], [linha2], [...], [linhaN]]
            header é uma lista com o cabeçalho da planilha
        """

        df = self.df_sis
        if not (df.empty):  # Se o dataframe não estiver vazio
            # Cria a lista da equipe de flexibilidade, para controle das colunas
            flex = [name for name in df['Iniciais'].drop_duplicates().to_list() if not (name in (None, 'NULL'))]
            ix = df.columns.to_list().index('horas')  # ìndice da coluna de horas que será expandida
            df_aux = df  # Cria dataframe auxiliar
            dff = df_aux.drop(['Nome', 'Iniciais', 'horas'], axis=1).drop_duplicates()  # Remove colunas e duplicados

            # Calcula o total de horas por sistema de flexibilidade
            h = {f'{sis[4]}_{sis[3]}': sum([sum([sys[1] if sys[3] == ps else 0 for ps in flex]) for i, sys in df[['rev', 'horas', 'atividade_sistema', 'Iniciais']][df['atividade_sistema'] == sis[4]].iterrows()
                 if (sys[2] == sis[4] and sys[0] == sis[3])]) for i, sis in df[['Nome', 'Iniciais', 'horas', 'rev', 'atividade_sistema']].iterrows()}

            dff.insert(ix, 'horas', h.values())  # Insere a coluna de horas totais por linha
            dff = dff.drop(['obs', 'hyd', 'sus', 'ope', 'exp_flx', 'freq', 'notes', 'id_system_flex'], axis=1)
            dff = dff.reindex(['atividade_sistema', 'rev', 'linhas_totais', 'linhas_calculo', 'projeto', 'responsavel',
                               'retrabalho', 'liberado_F1', 'analise_F2', 'calculado_F3', 'tub_ajust_F4', 'status', 'horas',
                               'conexao', 'link'], axis='columns')

            # Trata colunas em timestamp
            for c in dff.columns.to_list()[7:11]:
                dff[c] = [f'{d.day}/{d.month}/{d.year}' if not (pd.isnull(d) and d != 0) else '' for d in dff[c]]

            plan = [[r if not (pd.isnull(r)) and r != 'NULL' else '' for r in row.to_list()] for i, row in
                    dff.drop_duplicates().iterrows()]
            plan.append(['TOTAL', '-', dff['linhas_totais'].sum(), dff['linhas_calculo'].sum, '-', '-', '-', '-', '-',
                         '-', '-', '-', dff['horas'].sum(), '-', '-'])
            header = dff.columns.to_list()

        else:  # Senão retorna uma lista vazia
            plan, header = [], []

        return plan, header

    def flex_dash_table_pipe(self):
        """
        Função responsável por criar a tabela dos pipes da flexibilidade que será lida pelo front-end
        returns: tuple
            plan, header
            plan_pipe é a planilha em forma de lista [[linha1], [linha2], [...], [linhaN]]
            header é uma lista com o cabeçalho da planilha
        """

        if not(self.df_pipe.empty):
            # Cria tabela de pipes para envio de requisições da flexibilidade
            header = ['sistema_flex', 'tag_flex', 'Remark', 'status', 'Area']
            df_pipe = self.df_pipe[header]
            plan_pipe = [[r for r in rw] for i, rw in df_pipe.iterrows()]
        else:
            plan_pipe, header = [], []

        return plan_pipe, header

    def flex_dash_linhas(self):
        """
        Função que retorna os status por linha
        returns: dict
            dict_prog: {status: progresso}, onde o status varia de F0 a F4 e o progresso de 0 a 100%
        """
        df = self.df_sis
        # Trata erros, inserindo chaves faltantes e zerando o valor caso não existam
        keys = ['Tubulação ajustada (F4)', 'Calculado (F3)', 'Aguardando Tubulação (F0)', 'Para revisão (F1.1)',
                'Em análise (F2)', 'Liberado para cálculo (F1)']
        dict_keys = {'F1_rev': 'Para revisão (F1.1)', 'F2': 'Em análise (F2)', 'F3': 'Calculado (F3)', 'F4':
                     'Tubulação ajustada (F4)', 'F1': 'Liberado para cálculo (F1)', 'F0': 'Aguardando Tubulação (F0)'}

        # Redimensiona os dicionários e calcula o progresso
        # dict_total = {k: sum([val for d, val in dict_prog.items() if d == key]) for k, key in dict_keys.items()}
        total = {key: sum([k[0] for k, val in df[['linhas_totais', 'status']].value_counts().to_dict().items()
                          if key in k]) for key in keys}
        dict_total = {k: sum([val for d, val in total.items() if d == key]) for k, key in dict_keys.items()}
        calculados = {key: sum([k[0] for k, val in df[['linhas_calculo', 'status']].value_counts().to_dict().items()
                                if key in k]) for key in keys}
        dict_calc = {k: sum([val for d, val in calculados.items() if d == key]) for k, key in dict_keys.items()}
        # Calcula o progresso para cada status
        dict_prog = {k: (str(round(100*dict_calc[k]/ln, 2)) if (ln and round(100*dict_calc[k]/ln, 2) <= 100) else 0
                     if (round(100*dict_calc[k]/ln, 2) <= 100) else 100) if (ln != 0) else 0 for k, ln in dict_total.items()}

        return dict_prog

    def flex_dash_revs(self):
        """
        Função que retorna a quantidade de horas por linha por revisão
        returns: dict

        """
        df = self.df_sis
        list_revs = list(df.rev.value_counts(dropna=True, ascending=True).to_dict().keys())
        list_revs.sort()  # Coloca em ordem crescente as revisões
        h_ln_rev = [round(df[df.rev == r]['horas'].mean(), 2) for r in list_revs]
        # Formata para apresentar no front end
        list_revs = [f'R{r}: {round(df[df.rev == r]["horas"].mean(), 2)}h' for r in list_revs]

        return {'mean': h_ln_rev, 'rev': list_revs}

    def flex_dash_status(self):
        """
        Função que computa o status de flexibilidade e retorna para as views
        """
        # Cria grupos semanais com o status F1
        df = self.df_sis
        list_status = ['liberado_F1', 'analise_F2', 'calculado_F3', 'tub_ajust_F4']
        dff = df.drop(['Nome', 'Iniciais', 'horas'], axis=1).drop_duplicates()  # Remove colunas e duplicados
        first_date = dff[list_status[0]].min()  # Primeira data de inserção dos pipes
        last_date = dff[list_status[3]].max()  # Última data da inserção dos dados
        num_weeks = int((last_date - first_date).days/7)  # Número de semanas entre as duas datas
        weeks = [first_date + timedelta(7*wk) for wk in range(num_weeks)]

        all_linhas = dff['linhas_totais'].sum(axis=0, skipna=True)  # Total de linhas que é o valor inicial
        st_f0, st_f1, st_f2, st_f3, st_f4 = [all_linhas], [0], [0], [0], [0]  # Inicializa as quantidades de cada semana
        tt_f1, tt_f2, tt_f3, tt_f4 = 0, 0, 0, 0  # Inicia as quantidades totais de linhas nos status
        for wk in weeks:  # Para cada semana na lista de semanas
            ln_wk = [dff.loc[(dff[stat] > wk) & (dff[stat] <= first_date + timedelta(7*(weeks.index(wk)) + 1))]['linhas_calculo'].sum() for stat in list_status]
            st_f4.append(tt_f4); tt_f4 += ln_wk[3]  # Incrementa a quantidade em status F4
            st_f3.append(tt_f3); tt_f3 += ln_wk[2]  # Incrementa a quantidade em status F3
            st_f2.append(tt_f2); tt_f2 += ln_wk[1]  # Incrementa a quantidade em status F2, subtraido dos F3
            st_f1.append(tt_f1); tt_f1 += ln_wk[0]  # Incrementa a quantidade em status F1, subtraido dos F2
            st_f0.append(all_linhas)  # Incrementa ao status F0 a quantidade de linhas
            all_linhas -= sum(ln_wk)  # Decrementa da quantidade total de linhas as que mudaram de status naquela semana

        str_weeks = [datetime.strftime(wk, '%d/%m/%y') for wk in weeks]  # Converte as semanas de data para str

        return {'F0': st_f0, 'F1': st_f1, 'F2': st_f2, 'F3': st_f3, 'F4': st_f4}, str_weeks

    def flex_dash_prog(self):
        """
        Método que calcula o progresso de avanço da flexibilidade
        returns: list
            [total calculado (int), restante(int)]
        """
        df = self.df_sis.drop(['Nome', 'Iniciais', 'horas'], axis=1).drop_duplicates()  # Remove colunas e duplicados
        df_prog = df[['linhas_totais', 'linhas_calculo']]
        calc = df_prog.sum(axis=0, skipna=True)  # Total de linhas

        return [calc['linhas_calculo'], calc['linhas_totais'] - calc['linhas_calculo']]

    def flex_dash_dados(self):
        """
        Método responsável por retornar as métricas (dados) do dashboard, tais como:
        returns: dict
            linhas calculadas, Total de Linhas, Horas/Linha (geral), Horas / Linha (R0 + R1) e Horas/Linha (Revisões)
        """
        df = self.df_sis
        flex = [name for name in df['Iniciais'].drop_duplicates().to_list() if not (name in (None, 'NULL'))]
        h = {f'{sis[4]}_{sis[3]}': sum([sum([sys[1] if sys[3] == ps else 0 for ps in flex]) for i, sys in
             df[['rev', 'horas', 'atividade_sistema', 'Iniciais']][df['atividade_sistema'] == sis[4]].iterrows()
             if (sys[2] == sis[4] and sys[0] == sis[3])]) for i, sis in df[['Nome', 'Iniciais', 'horas', 'rev', 'atividade_sistema']].iterrows()}

        dff = df.drop(['Nome', 'Iniciais', 'horas'], axis=1).drop_duplicates()  # Remove colunas e duplicados
        dff.insert(df.columns.to_list().index('horas'), 'horas', h.values())  # Insere a coluna de horas totais

        horas_g = round(dff.horas.mean(), 2)
        horas_ln = round(dff[dff.rev < 1]['horas'].mean(), 2)
        horas_rev = round(dff[dff.rev > 1]['horas'].mean(), 2)

        return {'ln_calc': dff['linhas_calculo'].sum(), 'ln_total': dff['linhas_totais'].sum(), 'h_geral': horas_g,
                'h_linha': horas_ln, 'h_rev': horas_rev}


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

        self.df_1 = df.parse(0, None, skiprows=12)
        self.df_2 = df.parse(1, None, skiprows=14)
        self.df_1.replace("'", "`", inplace=True, regex=True)
        self.df_1 = self.df_1.where(pd.notnull(self.df_1), None)
        self.df_2 = self.df_2.where(pd.notnull(self.df_2), None)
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
                sys_flex_data = TbSystemFlex.objects.filter(tb_sf_name=row[self.pg1_system], tb_sf_id_so=self.t_os,
                                                            tb_sf_rev=row[self.pg1_cii_o][1])
            except:
                continue

            if not sys_flex_data:
                sys_flex_data = TbSystemFlex(tb_sf_name=row[self.pg1_system], tb_sf_id_so=self.t_os,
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
            resp_analise = None
            if row[self.pg1_resp_analise] == 'TDSO':
                resp_analise = self.TDSO
            elif row[self.pg1_resp_analise] == 'JB':
                resp_analise = self.JB
            elif row[self.pg1_resp_analise] == 'LAC':
                resp_analise = self.LAC
            elif row[self.pg1_resp_analise] == 'VSO':
                resp_analise = self.VSO
            elif row[self.pg1_resp_analise] == 'FHT':
                resp_analise = self.FHT
            elif row[self.pg1_resp_analise] == 'BCH':
                resp_analise = self.BCH
            elif row[self.pg1_resp_analise] == 'RSI':
                resp_analise = self.RSI
            elif row[self.pg1_resp_analise] == 'GB':
                resp_analise = self.GB

            request = Person.initials_to_person(row[self.pg1_project], '')[0]

            work_sys_data = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=sys_flex_data,
                                                            tb_wsf_total_lines=row[self.pg1_total_lines],
                                                            tb_wsf_calc_lines=row[self.pg1_calc_lines],
                                                            tb_wsf_id_per_request=request,
                                                            tb_wsf_id_per_resp_analyze=resp_analise,
                                                            tb_wsf_observ=row[self.pg1_obs],
                                                            tb_wsf_rework=row[self.pg1_rework],
                                                            tb_wsf_hyd=row[self.pg1_hyd_o],
                                                            tb_wsf_sus=row[self.pg1_sus_o],
                                                            tb_wsf_exp=row[self.pg1_exp_o],
                                                            tb_wsf_freq_1=row[self.pg1_f1_o],
                                                            tb_wsf_notes=row[self.pg1_coment_o])

            if not work_sys_data:
                work_sys_data = TbWorkSystemFlex(tb_wsf_id_sf=sys_flex_data,
                                                 tb_wsf_total_lines=row[self.pg1_total_lines],
                                                 tb_wsf_calc_lines=row[self.pg1_calc_lines],
                                                 tb_wsf_id_per_request=request, tb_wsf_id_per_resp_analyze=resp_analise,
                                                 tb_wsf_observ=row[self.pg1_obs],
                                                 tb_wsf_rework=row[self.pg1_rework], tb_wsf_hyd=row[self.pg1_hyd_o],
                                                 tb_wsf_sus=row[self.pg1_sus_o], tb_wsf_exp=row[self.pg1_exp_o],
                                                 tb_wsf_freq_1=row[self.pg1_f1_o],
                                                 tb_wsf_notes=row[self.pg1_coment_o])
                try:
                    work_sys_data.save()
                except:
                    continue

            try:
                d1 = (row[self.pg1_f1_d])  # .strftime("%Y%m%d")
                ft1 = TbSystemFlexTime(tb_sft_id_st=f1_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d1)
                ft1.save()
            except:
                d1 = None
            try:
                d2 = (row[self.pg1_f2_d])  # .strftime("%Y%m%d")
                ft2 = TbSystemFlexTime(tb_sft_id_st=f2_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d2)
                ft2.save()
            except:
                d2 = None
            try:
                d3 = (row[self.pg1_f3_d])  # .strftime("%Y%m%d")
                ft3 = TbSystemFlexTime(tb_sft_id_st=f3_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d3)
                ft3.save()
            except:
                d3 = None
            try:
                d4 = (row[self.pg1_f4_d])  # .strftime("%Y%m%d")
                ft4 = TbSystemFlexTime(tb_sft_id_st=f4_st, tb_sft_id_sf=sys_flex_data, tb_sft_time_update=d4)
                ft4.save()
            except:
                d4 = None

            list_person = [(self.TDSO, row[self.pg1_TDSO]), (self.JB, row[self.pg1_JB]),
                           (self.LAC, row[self.pg1_LAC]), (self.VSO, row[self.pg1_VSO]),
                           (self.FHT, row[self.pg1_FHT]), (self.BCH, row[self.pg1_BCH]),
                           (self.RSI, row[self.pg1_RSI]), (self.GB, row[self.pg1_GB])]

            self.insert_hour_person(sys_flex_data, list_person)

    def Round_value(self, value):
        try:
            return round(value, 2)
        except:
            return 0

    def insert_hour_person(self, sys_flex: TbSystemFlex, list_person):
        for obj_person, num_hour in list_person:
            if num_hour:
                if num_hour != 'NULL':
                    try:
                        tb_hpf = TbHourPersonFlex(tb_hpf_id_sf=sys_flex, tb_hpf_id_per=obj_person, tb_hpf_hour=num_hour)
                        tb_hpf.save()
                    except:
                        return False

    def insert_pipe_flex(self):
        sys_flex = TbSystemFlex.objects.filter(tb_sf_id_so=self.t_os)
        for index, row in self.df_2.iterrows():

            system = row[self.pg2_system]
            design_temp = self.Round_value(row[self.pg2_design_temp])
            oper_temp = self.Round_value(row[self.pg2_oper_temp])
            design_press = self.Round_value(row[self.pg2_design_press])
            oper_press = self.Round_value(row[self.pg2_oper_press])
            test_press = self.Round_value(row[self.pg2_test_press])
            remark = row[self.pg2_remark]
            line = row[self.pg2_line]
            try:
                obj_sys = sys_flex.filter(tb_sf_name=system).latest('tb_sf_rev')
            except:
                continue

            try:
                pipe = Pipe(line, self.t_os).select_id_pipe()[1]
                if not pipe:
                    pipe = None
            except:
                pipe = None

            try:
                pipe_flex = TbPipeFlex(tb_pf_id_sf=obj_sys, tb_pf_id_pp=pipe, tb_pf_tag_flex=line,
                                       tb_pf_design_temperature=design_temp, tb_pf_design_pressure=design_press,
                                       tb_pf_operation_temperature=oper_temp, tb_pf_operation_pressure=oper_press,
                                       tb_pf_test_pressure=test_press, tb_pf_remark=remark)
                pipe_flex.save()
            except:
                continue

    '''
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
    '''

<<<<<<< HEAD
class ValidacaoCadastroSistemas(celery.Task):
    def __init__(self, Arquivo, OS):
        self.Arquivo = Arquivo
        self.DadosConfirmacao = []
        self.LinhasOS = []
        self.LinhasPesquisar = list()
        self.Sistemas = list()
        self.contador = 0;
        self.OSLinha = TbServiceOrder.objects.get(tb_so_id=OS);
        self.StatusF0 = TbStatus.objects.get(tb_st_work_status="Aguardando Tubulação (F0)")
        self.InfoLinhas = []
        self.DadosLinhas = self.DadosArquivo()
        self.CheckLinhas()
    def run(self):
        self.DadosLinhas = self.DadosArquivo()
        self.CheckLinhas()

    def DadosArquivo(self):
        wb = openpyxl.load_workbook(self.Arquivo, data_only=True)
        Dados = []
        LinhasUnicas = []
        worksheet = wb[wb.sheetnames[0]]
        NumeroLinha = 2
        Cell = worksheet.cell(row=NumeroLinha, column=4)
        while (Cell.value != None):
            if (worksheet.cell(row=NumeroLinha, column=11).value != "Preenchimento Exemplo"):
                DadosLinha = {}
                DadosLinha["Sistema"] = worksheet.cell(row=NumeroLinha, column=2).value
                DadosLinha["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
                DadosLinha["TemperaturaProjeto"] = worksheet.cell(row=NumeroLinha, column=4).value
                DadosLinha["TemperaturaOperacao"] = worksheet.cell(row=NumeroLinha, column=5).value
                DadosLinha["PressaoProjeto"] = worksheet.cell(row=NumeroLinha, column=6).value
                DadosLinha["PressaoOperacao"] = worksheet.cell(row=NumeroLinha, column=7).value
                DadosLinha["PressaoHidrostatica"] = worksheet.cell(row=NumeroLinha, column=8).value
                DadosLinha["Area"] = worksheet.cell(row=NumeroLinha, column=9).value
                DadosLinha["Remark"] = worksheet.cell(row=NumeroLinha, column=10).value
                DadosUnicos = {}
                DadosUnicos["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
                if DadosLinha["Linha"] not in LinhasUnicas:
                    LinhasUnicas.append(DadosLinha["Linha"])
                    Dados.append(DadosLinha)
            NumeroLinha += 1
            Cell = worksheet.cell(row=NumeroLinha, column=4)
        return Dados

    def CheckLinhas(self):
        progress_recorder = ProgressRecorder(self)
        cont = 0;
        progress_recorder.set_progress(cont, len(self.DadosLinhas), "Processando..")
        for DadosLinha in self.DadosLinhas:
            cont+=1
            progress_recorder.set_progress(cont, len(self.DadosLinhas), "Processando..")
            SistemaLinhaArq = DadosLinha['Sistema']
            NomeLinhaArq = DadosLinha['Linha']
            if(len(self.LinhasOS) == 0):
                for LinhaFlex in TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=self.OSLinha):
                        self.LinhasPesquisar.append(LinhaFlex)
                #self.LinhasPesquisar = list(TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OSLinha.tb_so_id).order_by('-tb_pf_id_sf__tb_sf_rev'))
                self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
            TempProjArq = DadosLinha['TemperaturaProjeto']
            TempOperacaoArq = DadosLinha['TemperaturaOperacao']
            PressaoProjArq = DadosLinha['PressaoProjeto']
            PressaoOperacaoArq = DadosLinha['PressaoOperacao']
            PressaoHidroArq = DadosLinha['PressaoHidrostatica']
            AreaArq = DadosLinha['Area']
            RemarkArq = DadosLinha['Remark']
            InfoLinha = {"NomeLinha": NomeLinhaArq, "ID": None, "IDOS": self.OSLinha.tb_so_id, "Erros": {}}
            #Início Verificacoes
            #LinhaPipeFlex = TbPipeFlex.objects.filter(tb_pf_tag_flex=NomeLinhaArq, tb_pf_id_sf__tb_sf_id_so=OSLinha).order_by('-tb_pf_id_sf__tb_sf_rev').first()
            LinhaPipeFlex = None;
            if len(self.LinhasPesquisar) > 0:
                for x in self.LinhasPesquisar:
                    if x.tb_pf_tag_flex == NomeLinhaArq:
                        LinhaPipeFlex = x;
                        break;
            if(LinhaPipeFlex):
                InfoLinha["ID"]=LinhaPipeFlex.tb_pf_id
                #SistemaLinhaArquivo = TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha, tb_sf_name=SistemaLinhaArq).order_by('tb_sf_rev').last()
                SistemaLinhaArquivo = next(x for x in self.Sistemas if x.tb_sf_name == SistemaLinhaArq)
                if (SistemaLinhaArquivo is None or SistemaLinhaArquivo.tb_sf_name != LinhaPipeFlex.tb_pf_id_sf.tb_sf_name): #Checagem Sistema
                    InfoLinha["Erros"]["Sistema"] = {"ValorAntigo":LinhaPipeFlex.tb_pf_id_sf.tb_sf_name, "ValorNovo":SistemaLinhaArq, "Status": "Aguardando Aprovação"}
                if (LinhaPipeFlex.tb_pf_design_temperature != TempProjArq): #Checagem Temperatura Design
                    InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo":LinhaPipeFlex.tb_pf_design_temperature, "ValorNovo":TempProjArq, "Status": "Aguardando Aprovação"}
                if (LinhaPipeFlex.tb_pf_operation_temperature != TempOperacaoArq): #Checagem Temperatura Operação
                    InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_temperature, "ValorNovo": TempOperacaoArq, "Status": "Aguardando Aprovação"}
                if (LinhaPipeFlex.tb_pf_design_pressure != PressaoProjArq): #Checagem Pressão Projeto
                    InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_design_pressure, "ValorNovo": PressaoProjArq, "Status": "Aguardando Aprovação"}
                if (LinhaPipeFlex.tb_pf_operation_pressure != PressaoOperacaoArq): #Checagem Pressão Operação
                    InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_pressure, "ValorNovo": PressaoOperacaoArq, "Status": "Aguardando Aprovação"}
                if (LinhaPipeFlex.tb_pf_test_pressure != PressaoHidroArq): #Checagem Pressão Hidrostática
                    InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_test_pressure, "ValorNovo": PressaoHidroArq, "Status": "Aguardando Aprovação"}
                if (LinhaPipeFlex.tb_pf_area != AreaArq): #Checagem Área
                    InfoLinha["Erros"]["Area"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_area, "ValorNovo": AreaArq, "Status": "Aguardando Aprovação"}
                if (LinhaPipeFlex.tb_pf_remark != RemarkArq): #Checagem Remark
                    InfoLinha["Erros"]["Remark"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_remark, "ValorNovo": RemarkArq, "Status": "Aguardando Aprovação"}
            else:
                LinhasParecidas = self.ProcuraLinhaSimilar(NomeLinhaArq, 0.85, self.OSLinha)
                if(LinhasParecidas is True):
                    InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Aguardando Aprovação","ExisteLinhaParecida":True, "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
                else:
                    InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Linha Nova","ExisteLinhaParecida":False, "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
                InfoLinha["Erros"]["Sistema"] = {"ValorAntigo": "", "ValorNovo": SistemaLinhaArq, "Status": "VerifLinhaNova"}
                InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo": "", "ValorNovo": TempProjArq, "Status": "VerifLinhaNova"}
                InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": "", "ValorNovo": TempOperacaoArq, "Status": "VerifLinhaNova"}
                InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": "", "ValorNovo": PressaoProjArq, "Status": "VerifLinhaNova"}
                InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": "", "ValorNovo": PressaoOperacaoArq, "Status": "VerifLinhaNova"}
                InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": "", "ValorNovo": PressaoHidroArq, "Status": "VerifLinhaNova"}
                InfoLinha["Erros"]["Area"] = {"ValorAntigo": "", "ValorNovo": AreaArq,"Status": "VerifLinhaNova"}
                InfoLinha["Erros"]["Remark"] = {"ValorAntigo": "", "ValorNovo": RemarkArq,"Status": "VerifLinhaNova"}
                #aguardar comentários Fernando
            self.InfoLinhas.append(InfoLinha)

    def CheckLinha(self, DadosLinha):
        OS = DadosLinha['OS']
        if(self.OSLinha is None):
            self.OSLinha = TbServiceOrder.objects.get(tb_so_id=OS)
        SistemaLinhaArq = DadosLinha['Sistema']
        NomeLinhaArq = DadosLinha['Linha']
        if(len(self.LinhasOS) == 0):
            for LinhaFlex in TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=self.OSLinha):
                    self.LinhasPesquisar.append(LinhaFlex)
            #self.LinhasPesquisar = list(TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OSLinha.tb_so_id).order_by('-tb_pf_id_sf__tb_sf_rev'))
            self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
        TempProjArq = DadosLinha['TemperaturaProjeto']
        TempOperacaoArq = DadosLinha['TemperaturaOperacao']
        PressaoProjArq = DadosLinha['PressaoProjeto']
        PressaoOperacaoArq = DadosLinha['PressaoOperacao']
        PressaoHidroArq = DadosLinha['PressaoHidrostatica']
        AreaArq = DadosLinha['Area']
        RemarkArq = DadosLinha['Remark']
        InfoLinha = {"NomeLinha": NomeLinhaArq, "ID": None, "IDOS": self.OSLinha.tb_so_id, "Erros": {}}
        #Início Verificacoes
        #LinhaPipeFlex = TbPipeFlex.objects.filter(tb_pf_tag_flex=NomeLinhaArq, tb_pf_id_sf__tb_sf_id_so=OSLinha).order_by('-tb_pf_id_sf__tb_sf_rev').first()
        LinhaPipeFlex = None;
        if len(self.LinhasPesquisar) > 0:
            for x in self.LinhasPesquisar:
                if x.tb_pf_tag_flex == NomeLinhaArq:
                    LinhaPipeFlex = x;
                    break;
        if(LinhaPipeFlex):
            InfoLinha["ID"]=LinhaPipeFlex.tb_pf_id
            #SistemaLinhaArquivo = TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha, tb_sf_name=SistemaLinhaArq).order_by('tb_sf_rev').last()
            SistemaLinhaArquivo = next(x for x in self.Sistemas if x.tb_sf_name == SistemaLinhaArq)
            if (SistemaLinhaArquivo is None or SistemaLinhaArquivo.tb_sf_name != LinhaPipeFlex.tb_pf_id_sf.tb_sf_name): #Checagem Sistema
                InfoLinha["Erros"]["Sistema"] = {"ValorAntigo":LinhaPipeFlex.tb_pf_id_sf.tb_sf_name, "ValorNovo":SistemaLinhaArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_design_temperature != TempProjArq): #Checagem Temperatura Design
                InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo":LinhaPipeFlex.tb_pf_design_temperature, "ValorNovo":TempProjArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_operation_temperature != TempOperacaoArq): #Checagem Temperatura Operação
                InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_temperature, "ValorNovo": TempOperacaoArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_design_pressure != PressaoProjArq): #Checagem Pressão Projeto
                InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_design_pressure, "ValorNovo": PressaoProjArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_operation_pressure != PressaoOperacaoArq): #Checagem Pressão Operação
                InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_pressure, "ValorNovo": PressaoOperacaoArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_test_pressure != PressaoHidroArq): #Checagem Pressão Hidrostática
                InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_test_pressure, "ValorNovo": PressaoHidroArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_area != AreaArq): #Checagem Área
                InfoLinha["Erros"]["Area"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_area, "ValorNovo": AreaArq, "Status": "Aguardando Aprovação"}
            if (LinhaPipeFlex.tb_pf_remark != RemarkArq): #Checagem Remark
                InfoLinha["Erros"]["Remark"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_remark, "ValorNovo": RemarkArq, "Status": "Aguardando Aprovação"}
        else:
            LinhasParecidas = self.ProcuraLinhaSimilar(NomeLinhaArq, 0.85, self.OSLinha)
            if(LinhasParecidas is True):
                InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Aguardando Aprovação","ExisteLinhaParecida":True, "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
            else:
                InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Linha Nova","ExisteLinhaParecida":False, "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
            InfoLinha["Erros"]["Sistema"] = {"ValorAntigo": "", "ValorNovo": SistemaLinhaArq, "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo": "", "ValorNovo": TempProjArq, "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": "", "ValorNovo": TempOperacaoArq, "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": "", "ValorNovo": PressaoProjArq, "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": "", "ValorNovo": PressaoOperacaoArq, "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": "", "ValorNovo": PressaoHidroArq, "Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["Area"] = {"ValorAntigo": "", "ValorNovo": AreaArq,"Status": "VerifLinhaNova"}
            InfoLinha["Erros"]["Remark"] = {"ValorAntigo": "", "ValorNovo": RemarkArq,"Status": "VerifLinhaNova"}
            #aguardar comentários Fernando
        return InfoLinha

    def ProcuraLinhaSimilar(self, NomeLinha, Porcentagem, OS):
        PossuiLinhaParecida = False;
        for Linha in self.LinhasPesquisar:
            ratio = SequenceMatcher(None, NomeLinha, Linha.tb_pf_tag_flex).ratio()
            if(ratio > Porcentagem):
                PossuiLinhaParecida = True
                break;
        return PossuiLinhaParecida

    def AjustarLinha(self, DadosLinha, Person):
        if (self.OSLinha is None):
            self.OSLinha = TbServiceOrder.objects.get(tb_so_id=DadosLinha["IDOS"])
        self.contador += 1;
        if(len(self.Sistemas) == 0):
            self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
        #Criar histórico com versão, dados da linha, data e responsável alteração
        LinhasCriarHistorico = []
        br_tz = pytz.timezone('America/Sao_Paulo')
        try:
            if (DadosLinha['ID'] != None):
                Linha = TbPipeFlex.objects.get(tb_pf_id=DadosLinha['ID'])
            if (DadosLinha['IDOS'] != None):
                OS = self.OSLinha
            for Erro in DadosLinha['Erros']:
                if Erro == "NomeLinha":
                    if (DadosLinha['Erros'][Erro]['Status'] == "Linha Nova"):
                        Linha = TbPipeFlex()
                        Linha.tb_pf_id_st = self.StatusF0
                        Linha.tb_pf_tag_flex = DadosLinha['Erros'][Erro]['ValorNovo'];
                        try:
                            pp = Pipe(DadosLinha['Erros'][Erro]['ValorNovo'], OS.tb_so_id);
                            PipeMain, PipePart = pp.select_id_pipe()
                        except:
                            PipePart = None
                        if PipePart:
                            Linha.tb_pf_id_pp = PipePart
                        Linha.tb_pf_design_temperature = DadosLinha['Erros']['TemperaturaProjeto']['ValorNovo']
                        Linha.tb_pf_operation_temperature = DadosLinha['Erros']['TemperaturaOperacao']['ValorNovo']
                        Linha.tb_pf_design_pressure = DadosLinha['Erros']['PressaoProjeto']['ValorNovo']
                        Linha.tb_pf_operation_pressure = DadosLinha['Erros']['PressaoOperacao']['ValorNovo']
                        Linha.tb_pf_test_pressure = DadosLinha['Erros']['PressaoHidro']['ValorNovo']
                        Linha.tb_pf_remark = DadosLinha['Erros']['Remark']['ValorNovo']
                        Linha.tb_pf_area = DadosLinha['Erros']['Area']['ValorNovo']
                        IDSIS = None
                        for sis in self.Sistemas:
                            if(sis.tb_sf_name==DadosLinha['Erros']['Sistema']['ValorNovo']):
                                IDSIS = sis.tb_sf_id;
                                break;
                        #Sist = TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_so_id, tb_sf_name=DadosLinha['Erros']['Sistema']['ValorNovo']).order_by('-tb_sf_rev').first()
                        #if Sist:
                        if IDSIS:
                            Linha.tb_pf_id_sf = TbSystemFlex.objects.get(tb_sf_id=IDSIS)
                            WorkSystemFlexNovo = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=Linha.tb_pf_id_sf).first()
                            if(WorkSystemFlexNovo):
                                WorkSystemFlexNovo.tb_wsf_total_lines += 1
                                WorkSystemFlexNovo.save()
                            else:
                                TotalLinhas = len(TbPipeFlex.objects.filter(tb_pf_id_sf=Sist))
                                WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=Sist, tb_wsf_total_lines=TotalLinhas, tb_wsf_calc_lines=TotalLinhas)
                                WSFNV.save()
                        else:
                            SistNovo = TbSystemFlex(tb_sf_name=DadosLinha['Erros']['Sistema']['ValorNovo'], tb_sf_id_so=OS,tb_sf_rev=0)
                            SistNovo.save()
                            StatusZero = self.StatusF0
                            FlexTime = TbSystemFlexTime()
                            FlexTime.tb_sft_id_st = StatusZero
                            FlexTime.tb_sft_id_sf = SistNovo
                            FlexTime.tb_sft_time_update = datetime.now(br_tz)
                            FlexTime.save()
                            Linha.tb_pf_id_sf = SistNovo
                            WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistNovo, tb_wsf_total_lines=1,tb_wsf_calc_lines=1)
                            WSFNV.save()
                        Linha.save()
                        if Linha.tb_pf_id not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(Linha.tb_pf_id)
                    else:
                        Linha = TbPipeFlex.objects.get(tb_pf_id=DadosLinha['Erros'][Erro]['IDLinhaAnterior'])
                        Linha.tb_pf_tag_flex = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                        if Linha.tb_pf_id not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(Linha.tb_pf_id)
                elif DadosLinha['Erros'][Erro]['Status']=="Aprovado":
                    if (Erro == "Remark" and len(DadosLinha['Erros']) == 1) :
                        Linha.tb_pf_remark += ", " + DadosLinha['Erros']['Remark']['ValorNovo']
                        #Quando mudar somente o remark, concatenar sem criar histórico
                    elif Erro == "Sistema":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Sist = TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_so_id, tb_sf_name=DadosLinha['Erros'][Erro]['ValorNovo']).order_by('-tb_sf_rev').first()
                        if Sist:
                            SistAntigo = Linha.tb_pf_id_sf
                            WorkSystemFlexAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistAntigo)
                            WorkSystemFlexAntigo.tb_wsf_total_lines -= 1
                            WorkSystemFlexAntigo.tb_wsf_calc_lines -= 1
                            WorkSystemFlexAntigo.save();
                            Linha.tb_pf_id_sf = Sist
                            Linha.save()
                            WorkSystemFlexNovo = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=Sist).first()
                            if (WorkSystemFlexNovo):
                                WorkSystemFlexNovo.tb_wsf_total_lines += 1
                                WorkSystemFlexAntigo.tb_wsf_calc_lines += 1
                                WorkSystemFlexNovo.save()
                            else:
                                TotalLinhas = len(TbPipeFlex.objects.filter(tb_pf_id_sf=Sist))
                                WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=Sist, tb_wsf_total_lines=TotalLinhas,
                                                         tb_wsf_calc_lines=TotalLinhas)
                                WSFNV.save()
                        else:
                            SistNovo = TbSystemFlex(tb_sf_name=DadosLinha['Erros'][Erro]['ValorNovo'], tb_sf_id_so=OS.tb_so_id, tb_sf_rev=0)
                            SistNovo.save()
                            StatusZero = self.StatusF0
                            FlexTime = TbSystemFlexTime()
                            FlexTime.tb_sft_id_st = StatusZero
                            FlexTime.tb_sft_id_sf = SistNovo
                            FlexTime.tb_sft_time_update = datetime.now(br_tz)
                            FlexTime.save()
                            Linha.tb_pf_id_sf = SistNovo
                            Linha.save()
                            WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistNovo, tb_wsf_total_lines=1, tb_wsf_calc_lines=1)
                            WSFNV.save()
                    elif Erro == "TemperaturaProjeto":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_design_temperature = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "TemperaturaOperacao":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_operation_temperature = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "PressaoProjeto":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_design_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "PressaoOperacao":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_operation_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "PressaoHidro":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_test_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "Remark":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_remark = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
                    elif Erro == "Area":
                        if DadosLinha['ID'] not in LinhasCriarHistorico:
                            LinhasCriarHistorico.append(DadosLinha['ID'])
                        Linha.tb_pf_area = DadosLinha['Erros'][Erro]['ValorNovo']
                        Linha.save()
            for ID in LinhasCriarHistorico:
                Linha = TbPipeFlex.objects.get(tb_pf_id=ID)
                Historico = TbPipeFlexHistory()
                Historico.PipeFlex = Linha
                Historico.NomeLinha = Linha.tb_pf_tag_flex
                Historico.Sistema = Linha.tb_pf_id_sf.tb_sf_name
                Historico.TemperaturaProjeto = Linha.tb_pf_design_temperature
                Historico.TemperaturaOperacao = Linha.tb_pf_operation_temperature
                Historico.PressaoProjeto = Linha.tb_pf_design_pressure
                Historico.PressaoOperacao = Linha.tb_pf_operation_pressure
                Historico.PressaoHidrostatica = Linha.tb_pf_test_pressure
                Historico.Remark = Linha.tb_pf_remark
                Historico.Area = Linha.tb_pf_area
                Historico.Responsavel = Person
                Historico.DataAlteracao = datetime.now(br_tz)
                Historico.save()
        except IntegrityError as e:
            return str(e)

# class ValidacaoCadastroSistemas(celery.Task):
#     def __init__(self, Arquivo):
#         self.Arquivo = Arquivo
#         self.DadosConfirmacao = []
#         self.LinhasOS = []
#         self.LinhasPesquisar = list()
#         self.Sistemas = list()
#         self.contador = 0;
#         self.OSLinha = None;
#         self.StatusF0 = TbStatus.objects.get(tb_st_work_status="Aguardando Tubulação (F0)")
#     def DadosArquivo(self, OS):
#         wb = openpyxl.load_workbook(self.Arquivo, data_only=True)
#         Dados = []
#         LinhasUnicas = []
#         worksheet = wb[wb.sheetnames[0]]
#         NumeroLinha = 2
#         Cell = worksheet.cell(row=NumeroLinha, column=4)
#         while (Cell.value != None):
#             if (worksheet.cell(row=NumeroLinha, column=11).value != "Preenchimento Exemplo"):
#                 DadosLinha = {}
#                 DadosLinha["Sistema"] = worksheet.cell(row=NumeroLinha, column=2).value
#                 DadosLinha["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
#                 DadosLinha["TemperaturaProjeto"] = worksheet.cell(row=NumeroLinha, column=4).value
#                 DadosLinha["TemperaturaOperacao"] = worksheet.cell(row=NumeroLinha, column=5).value
#                 DadosLinha["PressaoProjeto"] = worksheet.cell(row=NumeroLinha, column=6).value
#                 DadosLinha["PressaoOperacao"] = worksheet.cell(row=NumeroLinha, column=7).value
#                 DadosLinha["PressaoHidrostatica"] = worksheet.cell(row=NumeroLinha, column=8).value
#                 DadosLinha["Area"] = worksheet.cell(row=NumeroLinha, column=9).value
#                 DadosLinha["Remark"] = worksheet.cell(row=NumeroLinha, column=10).value
#                 DadosLinha["OS"] = OS
#                 DadosUnicos = {}
#                 DadosUnicos["OS"] = OS
#                 DadosUnicos["Linha"] = worksheet.cell(row=NumeroLinha, column=3).value
#                 if DadosLinha["Linha"] not in LinhasUnicas:
#                     LinhasUnicas.append(DadosLinha["Linha"])
#                     Dados.append(DadosLinha)
#             NumeroLinha += 1
#             Cell = worksheet.cell(row=NumeroLinha, column=4)
#         return Dados
#
#     def CheckLinha(self, DadosLinha):
#         OS = DadosLinha['OS']
#         if(self.OSLinha is None):
#             self.OSLinha = TbServiceOrder.objects.get(tb_so_id=OS)
#         SistemaLinhaArq = DadosLinha['Sistema']
#         NomeLinhaArq = DadosLinha['Linha']
#         if(len(self.LinhasOS) == 0):
#             for LinhaFlex in TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=self.OSLinha):
#                     self.LinhasPesquisar.append(LinhaFlex)
#             #self.LinhasPesquisar = list(TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OSLinha.tb_so_id).order_by('-tb_pf_id_sf__tb_sf_rev'))
#             self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
#         TempProjArq = DadosLinha['TemperaturaProjeto']
#         TempOperacaoArq = DadosLinha['TemperaturaOperacao']
#         PressaoProjArq = DadosLinha['PressaoProjeto']
#         PressaoOperacaoArq = DadosLinha['PressaoOperacao']
#         PressaoHidroArq = DadosLinha['PressaoHidrostatica']
#         AreaArq = DadosLinha['Area']
#         RemarkArq = DadosLinha['Remark']
#         InfoLinha = {"NomeLinha": NomeLinhaArq, "ID": None, "IDOS": self.OSLinha.tb_so_id, "Erros": {}}
#         #Início Verificacoes
#         #LinhaPipeFlex = TbPipeFlex.objects.filter(tb_pf_tag_flex=NomeLinhaArq, tb_pf_id_sf__tb_sf_id_so=OSLinha).order_by('-tb_pf_id_sf__tb_sf_rev').first()
#         LinhaPipeFlex = None;
#         if len(self.LinhasPesquisar) > 0:
#             for x in self.LinhasPesquisar:
#                 if x.tb_pf_tag_flex == NomeLinhaArq:
#                     LinhaPipeFlex = x;
#                     break;
#         if(LinhaPipeFlex):
#             InfoLinha["ID"]=LinhaPipeFlex.tb_pf_id
#             #SistemaLinhaArquivo = TbSystemFlex.objects.filter(tb_sf_id_so=OSLinha, tb_sf_name=SistemaLinhaArq).order_by('tb_sf_rev').last()
#             SistemaLinhaArquivo = next(x for x in self.Sistemas if x.tb_sf_name == SistemaLinhaArq)
#             if (SistemaLinhaArquivo is None or SistemaLinhaArquivo.tb_sf_name != LinhaPipeFlex.tb_pf_id_sf.tb_sf_name): #Checagem Sistema
#                 InfoLinha["Erros"]["Sistema"] = {"ValorAntigo":LinhaPipeFlex.tb_pf_id_sf.tb_sf_name, "ValorNovo":SistemaLinhaArq, "Status": "Aguardando Aprovação"}
#             if (LinhaPipeFlex.tb_pf_design_temperature != TempProjArq): #Checagem Temperatura Design
#                 InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo":LinhaPipeFlex.tb_pf_design_temperature, "ValorNovo":TempProjArq, "Status": "Aguardando Aprovação"}
#             if (LinhaPipeFlex.tb_pf_operation_temperature != TempOperacaoArq): #Checagem Temperatura Operação
#                 InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_temperature, "ValorNovo": TempOperacaoArq, "Status": "Aguardando Aprovação"}
#             if (LinhaPipeFlex.tb_pf_design_pressure != PressaoProjArq): #Checagem Pressão Projeto
#                 InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_design_pressure, "ValorNovo": PressaoProjArq, "Status": "Aguardando Aprovação"}
#             if (LinhaPipeFlex.tb_pf_operation_pressure != PressaoOperacaoArq): #Checagem Pressão Operação
#                 InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_operation_pressure, "ValorNovo": PressaoOperacaoArq, "Status": "Aguardando Aprovação"}
#             if (LinhaPipeFlex.tb_pf_test_pressure != PressaoHidroArq): #Checagem Pressão Hidrostática
#                 InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_test_pressure, "ValorNovo": PressaoHidroArq, "Status": "Aguardando Aprovação"}
#             if (LinhaPipeFlex.tb_pf_area != AreaArq): #Checagem Área
#                 InfoLinha["Erros"]["Area"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_area, "ValorNovo": AreaArq, "Status": "Aguardando Aprovação"}
#             if (LinhaPipeFlex.tb_pf_remark != RemarkArq): #Checagem Remark
#                 InfoLinha["Erros"]["Remark"] = {"ValorAntigo": LinhaPipeFlex.tb_pf_remark, "ValorNovo": RemarkArq, "Status": "Aguardando Aprovação"}
#         else:
#             LinhasParecidas = self.ProcuraLinhaSimilar(NomeLinhaArq, 0.85, self.OSLinha)
#             if(LinhasParecidas is True):
#                 InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Aguardando Aprovação","ExisteLinhaParecida":True, "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
#             else:
#                 InfoLinha["Erros"]["NomeLinha"] = {"ValorAntigo": "", "ValorNovo": NomeLinhaArq, "Status": "Linha Nova","ExisteLinhaParecida":False, "IDLinhaAnterior": "", "TagLinhaAnterior": "", "IDOS": ""}
#             InfoLinha["Erros"]["Sistema"] = {"ValorAntigo": "", "ValorNovo": SistemaLinhaArq, "Status": "VerifLinhaNova"}
#             InfoLinha["Erros"]["TemperaturaProjeto"] = {"ValorAntigo": "", "ValorNovo": TempProjArq, "Status": "VerifLinhaNova"}
#             InfoLinha["Erros"]["TemperaturaOperacao"] = {"ValorAntigo": "", "ValorNovo": TempOperacaoArq, "Status": "VerifLinhaNova"}
#             InfoLinha["Erros"]["PressaoProjeto"] = {"ValorAntigo": "", "ValorNovo": PressaoProjArq, "Status": "VerifLinhaNova"}
#             InfoLinha["Erros"]["PressaoOperacao"] = {"ValorAntigo": "", "ValorNovo": PressaoOperacaoArq, "Status": "VerifLinhaNova"}
#             InfoLinha["Erros"]["PressaoHidro"] = {"ValorAntigo": "", "ValorNovo": PressaoHidroArq, "Status": "VerifLinhaNova"}
#             InfoLinha["Erros"]["Area"] = {"ValorAntigo": "", "ValorNovo": AreaArq,"Status": "VerifLinhaNova"}
#             InfoLinha["Erros"]["Remark"] = {"ValorAntigo": "", "ValorNovo": RemarkArq,"Status": "VerifLinhaNova"}
#             #aguardar comentários Fernando
#         return InfoLinha
#
#     def ProcuraLinhaSimilar(self, NomeLinha, Porcentagem, OS):
#         PossuiLinhaParecida = False;
#         for Linha in self.LinhasPesquisar:
#             ratio = SequenceMatcher(None, NomeLinha, Linha.tb_pf_tag_flex).ratio()
#             if(ratio > Porcentagem):
#                 PossuiLinhaParecida = True
#                 break;
#         return PossuiLinhaParecida
#
#     def AjustarLinha(self, DadosLinha, Person):
#         if (self.OSLinha is None):
#             self.OSLinha = TbServiceOrder.objects.get(tb_so_id=DadosLinha["IDOS"])
#         self.contador += 1;
#         if(len(self.Sistemas) == 0):
#             self.Sistemas = list(TbSystemFlex.objects.filter(tb_sf_id_so=self.OSLinha.tb_so_id).order_by('-tb_sf_rev'))
#         #Criar histórico com versão, dados da linha, data e responsável alteração
#         LinhasCriarHistorico = []
#         br_tz = pytz.timezone('America/Sao_Paulo')
#         try:
#             if (DadosLinha['ID'] != None):
#                 Linha = TbPipeFlex.objects.get(tb_pf_id=DadosLinha['ID'])
#             if (DadosLinha['IDOS'] != None):
#                 OS = self.OSLinha
#             for Erro in DadosLinha['Erros']:
#                 if Erro == "NomeLinha":
#                     if (DadosLinha['Erros'][Erro]['Status'] == "Linha Nova"):
#                         Linha = TbPipeFlex()
#                         Linha.tb_pf_id_st = self.StatusF0
#                         Linha.tb_pf_tag_flex = DadosLinha['Erros'][Erro]['ValorNovo'];
#                         try:
#                             pp = Pipe(DadosLinha['Erros'][Erro]['ValorNovo'], OS.tb_so_id);
#                             PipeMain, PipePart = pp.select_id_pipe()
#                         except:
#                             PipePart = None
#                         if PipePart:
#                             Linha.tb_pf_id_pp = PipePart
#                         Linha.tb_pf_design_temperature = DadosLinha['Erros']['TemperaturaProjeto']['ValorNovo']
#                         Linha.tb_pf_operation_temperature = DadosLinha['Erros']['TemperaturaOperacao']['ValorNovo']
#                         Linha.tb_pf_design_pressure = DadosLinha['Erros']['PressaoProjeto']['ValorNovo']
#                         Linha.tb_pf_operation_pressure = DadosLinha['Erros']['PressaoOperacao']['ValorNovo']
#                         Linha.tb_pf_test_pressure = DadosLinha['Erros']['PressaoHidro']['ValorNovo']
#                         Linha.tb_pf_remark = DadosLinha['Erros']['Remark']['ValorNovo']
#                         Linha.tb_pf_area = DadosLinha['Erros']['Area']['ValorNovo']
#                         IDSIS = None
#                         for sis in self.Sistemas:
#                             if(sis.tb_sf_name==DadosLinha['Erros']['Sistema']['ValorNovo']):
#                                 IDSIS = sis.tb_sf_id;
#                                 break;
#                         #Sist = TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_so_id, tb_sf_name=DadosLinha['Erros']['Sistema']['ValorNovo']).order_by('-tb_sf_rev').first()
#                         #if Sist:
#                         if IDSIS:
#                             Linha.tb_pf_id_sf = TbSystemFlex.objects.get(tb_sf_id=IDSIS)
#                             WorkSystemFlexNovo = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=Linha.tb_pf_id_sf).first()
#                             if(WorkSystemFlexNovo):
#                                 WorkSystemFlexNovo.tb_wsf_total_lines += 1
#                                 WorkSystemFlexNovo.save()
#                             else:
#                                 TotalLinhas = len(TbPipeFlex.objects.filter(tb_pf_id_sf=Sist))
#                                 WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=Sist, tb_wsf_total_lines=TotalLinhas, tb_wsf_calc_lines=TotalLinhas)
#                                 WSFNV.save()
#                         else:
#                             SistNovo = TbSystemFlex(tb_sf_name=DadosLinha['Erros']['Sistema']['ValorNovo'], tb_sf_id_so=OS,tb_sf_rev=0)
#                             SistNovo.save()
#                             StatusZero = self.StatusF0
#                             FlexTime = TbSystemFlexTime()
#                             FlexTime.tb_sft_id_st = StatusZero
#                             FlexTime.tb_sft_id_sf = SistNovo
#                             FlexTime.tb_sft_time_update = datetime.now(br_tz)
#                             FlexTime.save()
#                             Linha.tb_pf_id_sf = SistNovo
#                             WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistNovo, tb_wsf_total_lines=1,tb_wsf_calc_lines=1)
#                             WSFNV.save()
#                         Linha.save()
#                         if Linha.tb_pf_id not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(Linha.tb_pf_id)
#                     else:
#                         Linha = TbPipeFlex.objects.get(tb_pf_id=DadosLinha['Erros'][Erro]['IDLinhaAnterior'])
#                         Linha.tb_pf_tag_flex = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#                         if Linha.tb_pf_id not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(Linha.tb_pf_id)
#                 elif DadosLinha['Erros'][Erro]['Status']=="Aprovado":
#                     if (Erro == "Remark" and len(DadosLinha['Erros']) == 1) :
#                         Linha.tb_pf_remark += ", " + DadosLinha['Erros']['Remark']['ValorNovo']
#                         #Quando mudar somente o remark, concatenar sem criar histórico
#                     elif Erro == "Sistema":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Sist = TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_so_id, tb_sf_name=DadosLinha['Erros'][Erro]['ValorNovo']).order_by('-tb_sf_rev').first()
#                         if Sist:
#                             SistAntigo = Linha.tb_pf_id_sf
#                             WorkSystemFlexAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistAntigo)
#                             WorkSystemFlexAntigo.tb_wsf_total_lines -= 1
#                             WorkSystemFlexAntigo.tb_wsf_calc_lines -= 1
#                             WorkSystemFlexAntigo.save();
#                             Linha.tb_pf_id_sf = Sist
#                             Linha.save()
#                             WorkSystemFlexNovo = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=Sist).first()
#                             if (WorkSystemFlexNovo):
#                                 WorkSystemFlexNovo.tb_wsf_total_lines += 1
#                                 WorkSystemFlexAntigo.tb_wsf_calc_lines += 1
#                                 WorkSystemFlexNovo.save()
#                             else:
#                                 TotalLinhas = len(TbPipeFlex.objects.filter(tb_pf_id_sf=Sist))
#                                 WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=Sist, tb_wsf_total_lines=TotalLinhas,
#                                                          tb_wsf_calc_lines=TotalLinhas)
#                                 WSFNV.save()
#                         else:
#                             SistNovo = TbSystemFlex(tb_sf_name=DadosLinha['Erros'][Erro]['ValorNovo'], tb_sf_id_so=OS.tb_so_id, tb_sf_rev=0)
#                             SistNovo.save()
#                             StatusZero = self.StatusF0
#                             FlexTime = TbSystemFlexTime()
#                             FlexTime.tb_sft_id_st = StatusZero
#                             FlexTime.tb_sft_id_sf = SistNovo
#                             FlexTime.tb_sft_time_update = datetime.now(br_tz)
#                             FlexTime.save()
#                             Linha.tb_pf_id_sf = SistNovo
#                             Linha.save()
#                             WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistNovo, tb_wsf_total_lines=1, tb_wsf_calc_lines=1)
#                             WSFNV.save()
#                     elif Erro == "TemperaturaProjeto":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Linha.tb_pf_design_temperature = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#                     elif Erro == "TemperaturaOperacao":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Linha.tb_pf_operation_temperature = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#                     elif Erro == "PressaoProjeto":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Linha.tb_pf_design_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#                     elif Erro == "PressaoOperacao":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Linha.tb_pf_operation_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#                     elif Erro == "PressaoHidro":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Linha.tb_pf_test_pressure = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#                     elif Erro == "Remark":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Linha.tb_pf_remark = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#                     elif Erro == "Area":
#                         if DadosLinha['ID'] not in LinhasCriarHistorico:
#                             LinhasCriarHistorico.append(DadosLinha['ID'])
#                         Linha.tb_pf_area = DadosLinha['Erros'][Erro]['ValorNovo']
#                         Linha.save()
#             for ID in LinhasCriarHistorico:
#                 Linha = TbPipeFlex.objects.get(tb_pf_id=ID)
#                 Historico = TbPipeFlexHistory()
#                 Historico.PipeFlex = Linha
#                 Historico.NomeLinha = Linha.tb_pf_tag_flex
#                 Historico.Sistema = Linha.tb_pf_id_sf.tb_sf_name
#                 Historico.TemperaturaProjeto = Linha.tb_pf_design_temperature
#                 Historico.TemperaturaOperacao = Linha.tb_pf_operation_temperature
#                 Historico.PressaoProjeto = Linha.tb_pf_design_pressure
#                 Historico.PressaoOperacao = Linha.tb_pf_operation_pressure
#                 Historico.PressaoHidrostatica = Linha.tb_pf_test_pressure
#                 Historico.Remark = Linha.tb_pf_remark
#                 Historico.Area = Linha.tb_pf_area
#                 Historico.Responsavel = Person
#                 Historico.DataAlteracao = datetime.now(br_tz)
#                 Historico.save()
#         except IntegrityError as e:
#             return str(e)
=======

>>>>>>> devel
