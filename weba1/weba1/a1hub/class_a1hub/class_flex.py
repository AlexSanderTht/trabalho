import pandas as pd
import string

from weba1.weba1.a1hub.tables import Table
from datetime import datetime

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
    def split_columns(string_columns):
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
    
    
    def insert_data(data, table):
        table_data = Table.create_table(data, table)
        if table_data.id:
            return table_data.id
        table_data.create_insert()
        return table_data.id
    
    def search_data(table, columns, search):
        table_data = Table.create_table({}, table)
        data = table_data.create_select(columns, search)
        return data
    
    
    # Carrega o arquivo.
    flex_file = r'U:\Programas\A1hub\flexibilidade\novo.xlsm'
    
    # DataFrame para system_flex e work_system_flex
    usecols = 'A:F,H,N:W'
    header = split_columns(usecols)
    df = pd.read_excel(flex_file, 0, header=None, names=header, usecols=usecols, skiprows=1)
    df['X'] = [x for x in range(len(df))]
    # Colunas para tb_system_flex
    dict_rename = {}
    system_flex_columns = ('B', 'A', 'P')
    system_flex_dict = Table.create_table({}, 'TbSystemFlex').create_dict(columns=system_flex_columns)
    # Colunas para tb_work_system_flex
    work_system_flex_columns = ('X', 'N', 'C', 'D', 'E', 'F', 'O', 'H', 'Q', 'R', 'S', 'U', 'T', 'V', 'W')
    work_system_flex_dict = Table.create_table({}, 'TbWorkSystemFlex').create_dict(columns=work_system_flex_columns)
    # Inverte a chave e o valor.   
    dict_rename.update(system_flex_dict) 
    dict_rename.update(work_system_flex_dict) 
    dict_rename = {value:key for key, value in dict_rename.items()}
    # Renomeia as colunas
    df.rename(columns=dict_rename, inplace=True)
    df.rename(columns={'tb_wsf_id_sf':'tb_sf_id'}, inplace=True)
    
    # Obtém o id das OSs.
    os_keys = {x for x in df['tb_sf_id_os']}
    os_ids = {os_num:Table.create_table({'tb_os_num_os':os_num}, 'TbOsIntranet').id for os_num in os_keys}                
    
    # Atualiza o dataframe.       
    df = df.round(3)
    df.replace("'", "`", inplace=True, regex=True)         
    df.fillna('NULL', inplace=True)
    df['tb_sf_id_os'] = [os_ids[x] for x in df['tb_sf_id_os']]
    df['tb_sf_rev'] = [int(x.replace('R', '')) for x in df['tb_sf_rev']]
    
    # Cadastra system_flex
    df['tb_sf_id'] = [insert_data(row.to_dict(), 'TbSystemFlex') 
                      for index, row in df[system_flex_dict.keys()].iterrows()]
    
    # Cadastra work system flex
    df.rename(columns={'tb_sf_id':'tb_wsf_id_sf'}, inplace=True)  
    df['tb_wsf_id '] = [insert_data(row.to_dict(), 'TbWorkSystemFlex') 
                      for index, row in df[work_system_flex_dict.keys()].iterrows()]
    df.rename(columns={'tb_wsf_id_sf':'tb_sf_id'}, inplace=True)
    
    
    
    # DataFrame para system_flex_time e pipe_flex
    usecols = 'C:K'
    header = split_columns(usecols)
    df2 = pd.read_excel(flex_file, 1, header=None, names=header, usecols=usecols, skiprows=1)
    df2['D2'] = [x for x in df2['D']]
    df2['K2'] = [x for x in df2['K']]
    
    # Colunas para tb_pipe_flex
    dict_rename = {}
    pipe_flex_columns = ('C', 'D2', 'D', 'E', 'G', 'F', 'H', 'I', 'J')
    pipe_flex_dict = Table.create_table({}, 'TbPipeFlex').create_dict(columns=pipe_flex_columns)
    # Colunas para tb_system_flex_time
    system_flex_time_columns = ('K', 'C', 'K2')
    system_flex_time_dict = Table.create_table({}, 'TbSystemFlexTime').create_dict(columns=system_flex_time_columns)
    
    
    # Inverte a chave e o valor.   
    dict_rename.update(pipe_flex_dict) 
    dict_rename.update(system_flex_time_dict) 
    dict_rename = {value:key for key, value in dict_rename.items()}
    
    # Renomeia as colunas
    df2.rename(columns=dict_rename, inplace=True)      
    
    # Obtém o id dos status.
    status_keys = {x for x in df2['tb_sft_id_st']}
    status_ids = {status_key:Table.create_table({'tb_st_type_of_ctrl':2, 'tb_st_discipline':'FLEXIBILIDADE', 'tb_st_work_status':status_key}, 'TbStatus').id for status_key in status_keys}                
    
    # Obtém o id da ultima revisão do sistema de flexibilidade
    system_flex_keys = {x for x in df2['tb_sft_id_sf']}
    columns = ['tb_system_flex.tb_sf_id', 'tb_system_flex.tb_sf_rev']
    system_flex_ids = {key:max(search_data('TbSystemFlex', columns, {'tb_system_flex.tb_sf_name':key}), key=lambda x: x[1])[0] for key in system_flex_keys}
    
    # Atualiza o dataframe.  
    df2 = df2.round(3)
    today = datetime.now().strftime('%Y%m%d')
    df2.replace("'", "`", inplace=True, regex=True)              
    df2.fillna('NULL', inplace=True)
    df2['tb_sft_id_st'] = [status_ids[x] for x in df2['tb_sft_id_st']]
    df2['tb_sft_id_sf'] = [system_flex_ids[x] for x in df2['tb_sft_id_sf']]
    df2['tb_sft_time_update'] = [today for x in range(len(df2))]
    df2['tb_pf_id_pp'] = ['NULL' for x in df2['tb_pf_id_pp']] # corrigir o id_pp
    
    # Cadastra system_flex_time
    system_flex_time_ids = {row['tb_sft_id_st']:insert_data(row.to_dict(), 'TbSystemFlexTime')
                        for index, row in df2[system_flex_time_dict.keys()].drop_duplicates().iterrows()}
    df2['tb_sft_id'] = [system_flex_time_ids[x] for x in df2['tb_sft_id_st']]
    
    # Cadastra pipe_flex
    df2.rename(columns={'tb_sft_id_sf':'tb_pf_id_sf'}, inplace=True)    
    df2['tb_pf_id'] = [insert_data(row.to_dict(), 'TbPipeFlex') 
                      for index, row in df2[pipe_flex_dict.keys()].iterrows()]

