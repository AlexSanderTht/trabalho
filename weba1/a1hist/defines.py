from weba1.settings import BASE_DIR
import os
dir_path_htdocs = '\\'.join(BASE_DIR.split('\\')[:-2])
file_default_xlsx = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'hist_default.xlsx')
name_path_hist_in_htdocs = 'A1Hist'
status_hist_hold = 'HOLD'
status_hist_aprv = 'APROVADO'
status_hist_reprv = 'REPROVADO'
status_hist_liberado = 'LIBERADO'
sheet_name_hist = 'HISTOGRAMA'

tipo_usuario_PMO = 1
tipo_usuario_GESTOR = 2

index_column_first_date_header = 13
index_row_first_date_header = 4
index_row_last_date_header = 8
index_row_finish_header = 9


index_first_date_in_df_header = 12

second_element = 1
first_element = 0