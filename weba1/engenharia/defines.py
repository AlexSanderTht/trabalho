from weba1.settings import BASE_DIR
import os

col_tag_secundario = 'Tag do Secundario'
col_num_doc = 'Numero Doc'
col_tipo = 'Tipo'
col_dc = 'DC'
col_desc = 'Descricao'
col_l = 'L(mm)'
col_h = 'H(mm)'
col_desp = 'DESP(mm)'
col_diam_sup = 'Diam. Suporte'
col_tag_pipe = 'Tag Pipe'
col_isometrico = 'Isometrico'
col_x = 'X'
col_y = 'Y'
col_z = 'Z'
col_notas = '-'
col_status = 'Status'
col_unique = 'UNIQUE'

all_cols_in_df = [col_tag_secundario, col_num_doc, col_tipo, col_dc, col_desc, col_l, col_h, col_desp, col_diam_sup, col_tag_pipe,
                  col_isometrico, col_x, col_y, col_z, col_notas, col_status]

cols_verify_update = [col_tag_secundario, col_num_doc, col_tipo, col_dc, col_desc, col_l, col_h, col_desp, col_diam_sup, col_tag_pipe,
                      col_isometrico, col_x, col_y, col_z, col_notas]

cols_used_unique = [col_tag_secundario, col_tipo, col_dc, col_l, col_h, col_diam_sup, col_isometrico]

cols_number_values = [col_desp, col_x, col_y, col_z]

map_index_cols_lst_mont = {col_tag_secundario: 1, col_num_doc: 2, col_tipo: 3, col_dc: 4, col_desc: 5, col_l: 6, col_h: 7,
                           col_desp: 8, col_diam_sup: 9, col_tag_pipe: 10, col_isometrico: 11, col_x: 12, col_y: 13,
                           col_z: 14, col_notas: 15, col_status: 16}

key_status_comp_lst_mont = 'status'
key_value_comp_lst_mont = 'value'

key_value_create_query = key_value_comp_lst_mont
key_number_create_query = 'number'

status_same = 'same'
status_update = 'updated'
status_new = 'new'
status_cancel = 'cancel'
line_start_content_template_lst_mont = 11

dir_template_lst_xlsx = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'engenharia', 'template_lst_mont.xlsx')

dir_templates_eng = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'engenharia')

names_cols_correct = 'Tag do Secundario, Numero Doc, Tipo, DC, Descrição, L(mm), H(mm), DESP(mm), Diam. Suporte, ' \
                     'Tag Pipe, Isometrico, X, Y, Z e -'
