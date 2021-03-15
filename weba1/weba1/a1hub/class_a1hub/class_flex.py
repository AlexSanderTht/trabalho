import pandas as pd
import string
from os import path as ospath
from django.utils import timezone


from ..tables import Table
from .class_tub import Pipe

"""
tb_system_flex = Planilha Sistemas
tb_sf_id
tb_sf_name = Atividade/Sistema (B)	
tb_sf_id_os	= OS (A) 
tb_sf_rev = Revisão (P)

"""

"""
tb_work_system_flex = Planilha Sistemas

tb_wsf_id 	
tb_wsf_id_sf = tb_system_flex.tb_sf_id
tb_wsf_conn_sf = Conexão (N)
tb_wsf_total_lines = Linhas totais (C)
tb_wsf_calc_lines = Linhas cálculo (D)
tb_wsf_project = Projeto (E)	
tb_wsf_resp_analyze = Resp. Análise (F)	
tb_wsf_observ = Oberservação (O)	
tb_wsf_rework = Retrab. (H) 	
tb_wsf_hyd = HYD (Q)	
tb_wsf_sus = SUS (R)	
tb_wsf_exp = EXP (S) 	
tb_wsf_freq_1 = F1 (U)	
tb_wsf_ope = OPE (T)	
tb_wsf_notes = Reações (V)	
tb_wsf_link = Link relatório (W)
"""

"""
tb_pipe_flex = Planilha Linhas

tb_pf_id	
tb_pf_id_sf	= tb_system_flex.tb_sf_id
tb_pf_id_pp	= tb_pipe_part.tb_pp_id(Linha (D))
tb_pf_tag_flex = Linha (D)	
tb_pf_design_temperature = Temperatura de projeto (E)	
tb_pf_design_pressure = Pressão de projeto (G)	
tb_pf_operation_temperature	= Temperatura de operação (F)
tb_pf_operation_pressure = Pressão de operação (H)	
tb_pf_test_pressure	= Pressão hidrostática (I)
tb_pf_remark = Remark (J)
"""

"""
tb_system_flex_time = Planilha Linhas

tb_sft_id	
tb_sft_id_st = tb_status.tb_st_id(Status atual (K))
tb_sft_id_sf = tb_system_flex.tb_sf_id(Sistema (C))		
tb_sft_time_update = update_time(Status atual (K))
"""
class Flexibilidade:
    """
    Cadastra os dados nas tabelas da flexibilidade.
    """
    def __init__(self, os_num):
        self.os_num = os_num
        self.os_id = Table.TbOsIntranet({'tb_os_num_os':os_num}).id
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
            columns_list += [default_columns[i] for i in range(first_idx, last_idx+1)]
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
        dict_rename = {value:key for key, value in dict_rename.items()}
        # Renomeia as colunas
        df.rename(columns=dict_rename, inplace=True)
        df.rename(columns={'tb_wsf_id_sf':'tb_sf_id'}, inplace=True)
        
        # Obtém o id das OSs.
        os_keys = {x for x in df['tb_sf_id_os']}
        os_ids = {os_num:Table.TbOsIntranet({'tb_os_num_os':os_num}).id for os_num in os_keys}
        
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
        df.rename(columns={'tb_sf_id':'tb_wsf_id_sf'}, inplace=True)  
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
                                               {'tb_pipe_flex.tb_pf_id_sf':row['tb_sf_id']})
            if pipe_flex_list:
                # Atualiza o id de cada pipe
                pipe_flex_list = [{'tb_pf_tag_flex':x[0], 'tb_pf_id_sf':new_id} for x in pipe_flex_list]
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
        dict_rename = {value:key for key, value in dict_rename.items()}
        
        # Renomeia as colunas
        df2.rename(columns=dict_rename, inplace=True)      
        
        # Obtém o id dos status.
        status_keys = {x for x in df2['tb_sft_id_st']}
        status_ids = {status_key:Table.TbStatus({'tb_st_type_of_ctrl':2, 'tb_st_discipline':'FLEXIBILIDADE', 'tb_st_work_status':status_key}).id
                      for status_key in status_keys}
        
        # Obtém o id da ultima revisão do sistema de flexibilidade
        system_flex_keys = {x for x in df2['tb_sft_id_sf']}
        columns = ['tb_system_flex.tb_sf_id', 'tb_system_flex.tb_sf_rev']
        system_flex_ids = {key:max(Table.TbSystemFlex({}).create_select(columns, {'tb_system_flex.tb_sf_name': key}),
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
        df2.rename(columns={'tb_sft_id_sf':'tb_pf_id_sf'}, inplace=True)    
        df2['tb_pf_id'] = [Table.TbPipeFlex(row.to_dict()).create_insert()[1]
                          for index, row in df2[pipe_flex_dict.keys()].iterrows()]

        status = f'foram inseridos {len(df2)} dados em system_flex_time e pipe_flex'       
        return status

    def export_data(self):
        """
        Extrai os dados do banco da tabela tb_greendocs.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbGreenDocs({}).create_select()
        return data

    def export_data(self):
        """
        Extrai os dados do banco da tabela tb_greendocs.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbGreenDocs({}).create_select()
        return data

    def export_data(self):
        """
        Extrai os dados do banco da tabela tb_greendocs.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbGreenDocs({}).create_select()
        return data

    def export_data(self):
        """
        Extrai os dados do banco da tabela tb_greendocs.

        Returns
        -------
        data : list
            Lista de tuplas com os dados extraidos.

        """
        data = Table.TbGreenDocs({}).create_select()
        return data

'''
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
        self.pg1_f4_d = 19
        self.pg1_actual_state = 20
        self.pg1_cii_o = 21
        self.pg1_hyd_o = 22
        self.pg1_sus_o = 23
        self.pg1_exp_o = 24
        self.pg1_f1_o = 25
        self.pg1_coment_o = 26

        df = pd.ExcelFile(path)
        date = datetime.today().strftime('%Y-%m-%dT%H:%M:%S')
        self.df_1 = df.parse(0, None, skiprows=12)
        self.df_2 = df.parse(1, None, skiprows=14)
        self.df_1.fillna('NULL', inplace=True)
        self.df_2.fillna('NULL', inplace=True)
        self.df_1.replace("'", "`", inplace=True, regex=True)
        self.os_id = Table.create_table({'tb_os_num_os': num_os}, 'TbOsIntranet').id

    def import_sys_flex(self):
        for index, row in self.df_1.iterrows():
            try:
                sys_flex_data = Table.create_table({},'TbSystemFlex').create_dict(row[self.pg1_system], self.os_id, row[self.pg1_cii_o][1] )
                print(row[self.pg1_system],self.os_id, row[self.pg1_cii_o][1], sep='--')

                sys_flex = Table.create_table(sys_flex_data,'TbSystemFlex')
            except :
                continue

            if not sys_flex.id:
                try:
                    sys_flex.create_insert()
                except:
                    continue

            work_sys_data = Table.create_table({},'TbWorkSystemFlex').create_dict(sys_flex.id, 'NULL', row[self.pg1_total_lines],
                            row[self.pg1_calc_lines], row[self.pg1_project], row[self.pg1_resp_analise], row[self.pg1_obs],
                            row[self.pg1_rework], row[self.pg1_hyd_o], row[self.pg1_sus_o], row[self.pg1_exp_o], row[self.pg1_f1_o],
                            'NULL', row[self.pg1_coment_o], 'NULL')
            work_sys = Table.create_table(work_sys_data, 'TbWorkSystemFlex')
            try:
                work_sys.create_insert()
            except:
                continue
            try:
                f1 = Table.create_table({'tb_st_type_of_ctrl':2, 'tb_st_work_status': 'Liberado para cálculo (F1)', 'tb_st_discipline': 'FLEXIBILIDADE'}, 'TbStatus')
                f2 = Table.create_table({'tb_st_type_of_ctrl':2, 'tb_st_work_status': 'Em análise (F2)', 'tb_st_discipline': 'FLEXIBILIDADE'}, 'TbStatus')
                f3 = Table.create_table({'tb_st_type_of_ctrl':2, 'tb_st_work_status': 'Calculado (F3)', 'tb_st_discipline': 'FLEXIBILIDADE'}, 'TbStatus')
                f4 = Table.create_table({'tb_st_type_of_ctrl':2, 'tb_st_work_status': 'Tubulação ajustada (F4)', 'tb_st_discipline': 'FLEXIBILIDADE'}, 'TbStatus')

                d1 = (row[self.pg1_f1_d]).strftime("%Y%m%d")
                d2 = (row[self.pg1_f2_d]).strftime("%Y%m%d")
                d3 = (row[self.pg1_f3_d]).strftime("%Y%m%d")
                d4 = (row[self.pg1_f4_d]).strftime("%Y%m%d")

                ft1 = Table.create_table({'tb_sft_id_st':f1.id, 'tb_sft_id_sf':sys_flex.id, 'tb_sft_time_update':d1}, "TbSystemFlexTime")
                ft2 = Table.create_table({'tb_sft_id_st': f2.id, 'tb_sft_id_sf': sys_flex.id, 'tb_sft_time_update': d2},
                                         "TbSystemFlexTime")
                ft3 = Table.create_table({'tb_sft_id_st': f3.id, 'tb_sft_id_sf': sys_flex.id, 'tb_sft_time_update': d3},
                                         "TbSystemFlexTime")
                ft4 = Table.create_table({'tb_sft_id_st': f4.id, 'tb_sft_id_sf': sys_flex.id, 'tb_sft_time_update': d4},
                                         "TbSystemFlexTime")
                ft1.create_insert()
                ft2.create_insert()
                ft3.create_insert()
                ft4.create_insert()

            except:
                continue

    def Round_value(self,value):
        try:
            return round(value, 2)
        except:
            return 0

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


if __name__ == '__main__':
    f = PigFlex(r"Q:\PRJ\OS\OS 2121 ABL Bracell  Star LF\5_Mecanica\5_4_Calculos\Flexibilidade\00.controle\A1_OS2121_flexibilidade_R2.xlsm", 2121)
    #f.import_sys_flex()
    f.insert_pipe_flex()
>>>>>>> Stashed changes'''
