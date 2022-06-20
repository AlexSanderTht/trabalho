from weba1.settings import BASE_DIR
import os

dir_path_htdocs = '\\'.join(BASE_DIR.split('\\')[:-2])
file_default_xlsx = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'hist_default.xlsx')

name_path_hist_in_htdocs = 'A1Hist'
name_path_comparing_rev = 'Comparing_Revs'

status_hist_hold = 'HOLD'
status_hist_aprv = 'APROVADO'
status_hist_reprv = 'REPROVADO'
status_hist_liberado = 'LIBERADO'
sheet_name_hist = 'Histograma %'

tipo_usuario_PMO = 1
tipo_usuario_GESTOR = 2

index_column_first_date_header = 13
index_row_first_date_header = 4
index_row_last_date_header = 8
index_row_finish_header = 9
index_line_start_fix_header = 4

index_first_date_in_df_header = 12
index_column_init_xlsx = 1
second_element = 1
first_element = 0
row_name = 'row'
column_name = 'column'

column_item_df = 'ITEM'
column_name_df = 'NOME'
column_cargo_df = 'CARGO'
column_nivel_df = 'NÍVEL'
column_id_disc_df = 'ID_DISCIPLINA'
column_disc_df = 'DISCIPLINA'
column_tipo_df = 'TIPO'
column_os_df = 'OS'
column_eap_df = 'EAP'
column_obs_df = 'OBS'
column_data_inicio_df = 'DATA_INICIO'
column_data_fim_df = 'DATA_FIM'

key_date_max_in_dfs = 'date_max'
key_date_min_in_dfs = 'date_min'

fixed_columns_df = [column_item_df, column_name_df, column_cargo_df, column_nivel_df, column_id_disc_df, column_disc_df,
                    column_tipo_df, column_os_df, column_eap_df, column_obs_df, column_data_inicio_df,
                    column_data_fim_df]

index_date_inicio_in_columns_fixed = 10

patern_columns_file_import = [column_item_df, column_name_df, 'CLASSIFICAÇÃO', 'NÍVEL DO CARGO', 'ID DISCIPLINA A1SYS',
                              column_disc_df, 'RH / OCV', 'PROJETO(OS)', column_eap_df, 'OBSERVAÇÃO', 'DATA INÍCIO',
                              'DATA TÉRMINO']