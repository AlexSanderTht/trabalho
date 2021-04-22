import string
from os import path as ospath

import pandas as pd
from a1hub.models import TbServiceOrder, TbDiscipline, TbCtrlPendency
from a1hub.utils import Query, return_regex, regex_to_area
from django.utils import timezone
from flexibilidade.models import TbHourPersonFlex
from intranet.utils import Person
from tubulacao.models import TbStatus
from tubulacao.utils import Pipe

from .models import TbSystemFlex, TbWorkSystemFlex, TbSystemFlexTime, TbPipeFlex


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
        system_flex_dict = {'B':'tb_sf_name', 'A':'tb_sf_id_so', 'P':'tb_sf_rev'}
        work_system_flex_dict = {'X':'tb_wsf_id_sf', 'N':'tb_wsf_conn_sf', 'C':'tb_wsf_total_lines',
                                 'D':'tb_wsf_calc_lines', 'E':'tb_wsf_project', 'F':'tb_wsf_resp_analyze',
                                 'O':'tb_wsf_observ', 'H':'tb_wsf_rework', 'Q':'tb_wsf_hyd', 'R':'tb_wsf_sus',
                                 'S':'tb_wsf_exp', 'U':'tb_wsf_freq_1', 'T':'tb_wsf_ope', 'V':'tb_wsf_notes',
                                 'W':'tb_wsf_link'}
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
        pipe_flex_dict = {'C':'tb_pf_id_sf', 'M':'tb_pf_id_pp', 'D':'tb_pf_tag_flex', 'E':'tb_pf_design_temperature',
                          'G':'tb_pf_design_pressure', 'F':'tb_pf_operation_temperature',
                          'H':'tb_pf_operation_pressure', 'I':'tb_pf_test_pressure', 'J':'tb_pf_remark'}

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
        iniciais, horas, obs, rev, hyd, sus, ope, frequencia, notes, link, data_estudo, data_estudo_ok, data_f1_revisao,
         dataF4, dataF3, dataF2, dataF1]
        """
        query = f"""
            SELECT sf.tb_sf_name as atividade_sistema,  wsf.tb_wsf_total_lines as linhas_totais, wsf.tb_wsf_calc_lines as linhas_calculo,
            per_req.tb_per_initials as projeto,
            per_resp.tb_per_initials as responsavel,
            wsf.tb_wsf_rework as retrabalho, wsf.tb_wsf_conn_sf as conexao,
            per.tb_per_name as Nome, per.tb_per_initials as Iniciais, hpf.tb_hpf_hour as horas,
            wsf.tb_wsf_observ as obs, sf.tb_sf_rev as rev, wsf.tb_wsf_hyd as hyd, wsf.tb_wsf_sus as sus, wsf.tb_wsf_ope as ope, wsf.tb_wsf_freq_1 as freq,
            wsf.tb_wsf_notes as notes, wsf.tb_wsf_link as link, F7. date_f0_1 as estudo, F6.date_f0 as estudo_ok, F5.date_f1_2 as revisao_F1, F4.date_f4 as tub_ajust_F4,
            F3.date_f3 as calculado_F3, F2.date_f2 as analise_F2, F1.date_f1  as liberado_F1
            FROM tb_system_flex as sf
            INNER JOIN tb_work_system_flex as wsf
            on wsf.tb_wsf_id_sf = sf.tb_sf_id
            INNER JOIN tb_service_order as so
            on so.tb_so_id = sf.tb_sf_id_so
            left JOIN tb_hour_person_flex as hpf ON sf.tb_sf_id = hpf.tb_hpf_id 
            left JOIN tb_person as per ON per.tb_per_id = hpf.tb_hpf_id_per
            LEFT JOIN tb_person as per_req on wsf.tb_wsf_id_per_request = per_req.tb_per_id
            LEFT JOIN tb_person as per_resp on wsf.tb_wsf_id_per_resp_analyze = per_resp.tb_per_id
            LEFT JOIN 
            (select sf.tb_sf_id as id_sf_f1, sft.tb_sft_time_update as date_f1 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'Liberado para cálculo (F1)') AS F1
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
            LEFT JOIN
            (select sf.tb_sf_id as id_sf_f1_2, sft.tb_sft_time_update as date_f1_2 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'Para revisão (F1)') AS F5
            ON F5.id_sf_f1_2 = sf.tb_sf_id
            LEFT JOIN
            (select sf.tb_sf_id as id_sf_f0, sft.tb_sft_time_update as date_f0 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'OK, estudo concluído') AS F6
            ON F6.id_sf_f0 = sf.tb_sf_id
            LEFT JOIN
            (select sf.tb_sf_id as id_sf_f0_1, sft.tb_sft_time_update as date_f0_1 from tb_system_flex as sf LEFT JOIN tb_system_flex_time as sft
            on sft.tb_sft_id_sf = sf.tb_sf_id left join tb_status as st on st.tb_st_id = sft.tb_sft_id_st
            where st.tb_st_work_status = 'Em estudo') AS F7
            ON F7.id_sf_f0_1 = sf.tb_sf_id
            WHERE so.tb_so_num = 2121 order by sf.tb_sf_name;

        """
        q = Query()
        list = q.select_all(query, data_frame=True)
        return list


    def get_list_pipe(self):
        """
        Seleciona as informações de list pipe na forma de um dataframe
        @return: dataframe() columns=[TAG_FLEX, Temperatura_design, Sistema_flex, TAG_PIPE, Pressao_design, Temperatura_operacao,
        Pressao_operacao, Pressao_teste, Remark, area]
        """
        dict_encode = return_regex(self.os_id, 1)

        list_pipe_flex = TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=self.os_id)
        Q = list_pipe_flex.values("tb_pf_tag_flex", "tb_pf_design_temperature", "tb_pf_id_sf__tb_sf_name",
                                  "tb_pf_id_pp__tb_pp_ref", "tb_pf_design_pressure",
                                  "tb_pf_operation_temperature",
                                  "tb_pf_test_pressure", "tb_pf_remark")

        dict_rename={"tb_pf_tag_flex":"TAG_FLEX", "tb_pf_design_temperature":"Temperatura_design",
                    "tb_pf_id_sf__tb_sf_name":"Sistema_flex", "tb_pf_id_pp__tb_pp_ref":"TAG_PIPE",
                     "tb_pf_design_pressure":"Pressao_design", "tb_pf_operation_temperature":"Temperatura_operacao",
                    "tb_pf_operation_pressure":"Pressao_operacao", "tb_pf_test_pressure":"Pressao_teste",
                     "tb_pf_remark": "Remark"}

        df = pd.DataFrame.from_records(Q)
        df = df.rename(columns=dict_rename)
        df['area'] = [regex_to_area(dict_encode, i) for i in df["TAG_FLEX"]]
        return df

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



            work_sys_data = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=sys_flex_data, tb_wsf_total_lines=row[self.pg1_total_lines],
                            tb_wsf_calc_lines=row[self.pg1_calc_lines], tb_wsf_id_per_request=request, tb_wsf_id_per_resp_analyze=resp_analise, tb_wsf_observ=row[self.pg1_obs],
                            tb_wsf_rework=row[self.pg1_rework], tb_wsf_hyd=row[self.pg1_hyd_o], tb_wsf_sus=row[self.pg1_sus_o], tb_wsf_exp=row[self.pg1_exp_o], tb_wsf_freq_1=row[self.pg1_f1_o],
                            tb_wsf_notes=row[self.pg1_coment_o])

            if not work_sys_data:
                work_sys_data = TbWorkSystemFlex(tb_wsf_id_sf=sys_flex_data, tb_wsf_total_lines=row[self.pg1_total_lines],
                            tb_wsf_calc_lines=row[self.pg1_calc_lines], tb_wsf_id_per_request=request, tb_wsf_id_per_resp_analyze=resp_analise, tb_wsf_observ=row[self.pg1_obs],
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
                        tb_hpf = TbHourPersonFlex(tb_hpf_id_sf=sys_flex, tb_hpf_id_per=obj_person,tb_hpf_hour=num_hour)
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
                pipe = Pipe(line,self.t_os).select_id_pipe()[1]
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

class PendFlex():

    def __init__(self, num_os):
        self.t_os = TbServiceOrder.objects.get(tb_so_num=num_os)

    def request_flex(self, req_flex):
        """

        @param req_flex: list() [id_sys_flex, isometrico, arquivo_pd2c, observacao]
        @return:
        """
    pass
