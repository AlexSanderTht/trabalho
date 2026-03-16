from weba1.settings import BASE_DIR
import os

####################################### colunas dentro do arquivo de importação ####################################
column_id = 'id'
column_area = 'area'
column_sub_area = 'sub_area'
column_tag_projeto = key_tag_projeto = 'tag_projeto'
column_tag_cliente = key_tag_cliente = 'tag_cliente'
column_tipo_carga = key_tipo_carga = 'tipo_carga'
column_tipo_ligacao = key_tipo_ligacao = 'tipo_ligacao'
column_funcao = key_funcao = 'funcao'
column_desc_pt = key_desc_pt = 'desc_pt'
column_desc_en = key_desc_en = 'desc_en'
column_fluxograma = key_fluxograma = 'fluxograma'
column_detalhe_tipico = 'detalhe_tipico'
column_localizacao = key_localizacao = 'localizacao'
column_status = key_status = 'status'
column_pot_kw = key_pot_kw = 'pot_kw'
column_pot_kva = key_pot_kva = 'pot_kva'
column_pot_cv = key_pot_cv = 'pot_cv'
column_corrente = key_corrente = 'corrente'
column_tensao = key_tensao = 'tensao'
column_fator_potencia = key_fator_potencia = 'fp'
column_fator_potencia_partida = key_fator_potencia_partida = 'fp_partida'
column_rendimento = key_rendimento = 'n'
column_rpm = key_rpm = 'rpm'
column_n_polos = key_n_polos = 'n_polos'
column_ip_in = key_ip_in = 'ip_in'
column_t_rotor = key_tipo_rotor = 't_rotor'
column_carcaca = key_carcaca = 'carcaca'
column_tipo_partida = key_tipo_partida = 'tipo_partida'
column_tipo_motor = key_tipo_motor = 'tipo_motor'
column_forma_constru = key_forma_constru = 'forma_constru'
column_fabricante = key_fabricante = 'fabricante'
column_fornecedor = key_fornecedor = 'fornecedor'
column_grau_protecao = key_grau_protecao = 'grau_protecao'
column_tag_alimentador = key_tag_alimentador = 'tag_alimentador'
column_tipo_alimentador = key_tipo_alimentador = 'tipo_alimentador'
column_tensao_alimentador = 'tensao_alimentador_trf'
column_cub_gav_saida = 'cub_gav_saida'
column_cub_gav_ent = 'cub_gav_ent'
column_sinal = key_sinal = 'tipo_sinal'
column_acessorio = key_acessorio = 'acessorio'
column_obs = key_obs = 'obs'
column_ver = key_ver = 'ver'
column_tem_alimentacao = key_tem_alimentacao = 'alimentacao'
column_gerar_cabo = key_gerar_cabo = 'gerar_cabo'

key_rev = 'REV'
key_sta_ali = 'Status Ligacao'
key_duplicado = 'Duplicado'

key_desc = 'desc'
key_tipo_cabo = 'tipo_cabo'
key_projeto = 'projeto'
key_cliente = 'cliente'
key_path = 'path'
key_unidade_fabril = 'uni_fabril'
key_caracter_tag = 'caracter_tag'
key_cod_cliente = 'cod_cliente'
app_name = 'eletrica'

default_text = 'default'
key_area = 'Area'
key_sub_area = 'SubArea'
key_id_ligacao = 'IdLigacao'
key_cub = 'cub'
key_gav = 'gav'

######################################################################################################################

############################### colunas criadas para auxílio na importação ##########################################
column_aux_import_tipo_funcao = 'tipo_funcao'
column_aux_import_tipo_alimentacao = 'tipo_alimentacao'
column_aux_import_funcao_os = 'funcao_os'
column_aux_import_os = 'os'
column_aux_style = 'style'
column_aux_default_0 = 'Unnamed: 0'
column_aux_None = 'None'
column_aux_status_check = 'status_ali'
column_aux_duplicated = 'duplicated'
tipo_funcao_alimentacao = 'ALIMENTACAO'
tipo_funcao_sinal = 'SINAL'
tipo_funcao_acessorio = 'ACESSORIO'

#####################################################################################################################
invalid_index = [0, 1, 2]
first_element_queryset = 0
first_element_list = 0
axis_x = 0
axis_y = 1
index_row_header_plan_import = 6

header_import_equipamentos = [column_id, column_area, column_sub_area, column_tag_projeto, column_tag_cliente,
                              column_tipo_carga, column_funcao, column_tipo_ligacao, column_desc_pt, column_desc_en, column_fluxograma,
                              column_detalhe_tipico, column_localizacao, column_status, column_pot_kw, column_pot_kva,
                              column_pot_cv, column_corrente, column_tensao, column_fator_potencia, column_fator_potencia_partida, column_rendimento,
                              column_rpm, column_n_polos, column_ip_in, column_t_rotor, column_carcaca,
                              column_tipo_partida, column_tipo_motor, column_forma_constru, column_fabricante,
                              column_fornecedor, column_grau_protecao, column_tag_alimentador, column_tipo_alimentador,
                              column_tensao_alimentador, column_cub_gav_saida, column_cub_gav_ent, column_sinal,
                              column_acessorio, column_obs, column_ver]

header_import_equipamentos_eletrica = [column_id, column_area, column_sub_area, column_tag_projeto, column_tag_cliente,
                              column_tipo_carga, column_tem_alimentacao, column_tipo_ligacao, column_desc_pt, column_desc_en, column_fluxograma,
                              column_detalhe_tipico, column_localizacao,column_status, column_pot_kw, column_pot_kva,
                              column_pot_cv, column_corrente, column_tensao, column_fator_potencia, column_fator_potencia_partida, column_rendimento,
                              column_rpm, column_n_polos, column_ip_in, column_t_rotor, column_carcaca,
                              column_tipo_partida, column_tipo_motor, column_forma_constru, column_fabricante,
                              column_fornecedor, column_grau_protecao, column_tag_alimentador, column_tipo_alimentador,
                              column_tensao_alimentador, column_cub_gav_saida, column_cub_gav_ent, column_sinal,
                              column_acessorio, column_obs, column_ver]

header_lista_de_motores = []
list_column_numeric = [column_pot_kw, column_pot_kva, column_pot_cv,
                       column_corrente, column_tensao, column_fator_potencia,
                       column_rendimento, column_rpm, column_n_polos, column_ver, column_fator_potencia_partida]

########################################## Status Error Code ########################################################
#mudar o nome desses status para as descrições que estão no banco do a1pro
error_status_import = 'ERROR'
warning_status_import = 'WARNING'
code_status_id_dif = 'IDDIF'
code_status_dif_db = 'DIFDBPLAN'
code_status_equip_change = 'CHANGE'
code_status_equip_no_change = 'NOCHANGE'
code_status_no_equip_register = 'NOCAD'
code_status_no_link_register = 'NOLINK'
code_status_no_tag = 'NOTAG'
code_status_there_is_link = 'LINK'
code_status_no_link_in_db = 'NOLINKINDB'
code_status_invalid_type_equip = 'LOADPROBLEM'
code_status_invalid_type_connexion = 'TYPECONNECTION'
code_status_sinal_value_is_invalid = 'SINALPROBLEM'
code_status_acessorio_value_is_invalid = 'ACESSORIOPROBLEM'
code_status_no_funcao = 'NOFUNC'
code_status_invalid_value = 'INVALIDVALUE'
code_status_invalid_ip_in = 'INVALIDIPIN'
code_status_value_ok = 'VALIDVALUE'

code_status_gav_modify = 'GAVMODIFY'
code_status_gav_name_problem = 'GAVNAMEPROBLEM'
code_status_is_gav = 'ISGAV'
code_status_id_not_found = 'IDEQUIPPROBLEM'
code_status_tag_change = 'CHANGETAG'
code_status_duplicated = 'DUPLICATED'
code_status_tipo_alim = 'TIPOALIMINVALI'

####################################################################################################################

########################################## tipo de equipamento #####################################################
type_equip_motor = 'MO'
type_equip_painel = 'PN'
type_equip_painel_aux = 'PNA'
type_equip_carga_auxiliar = 'CA'
type_equip_trafo = 'TR'
type_equip_barramento = 'BR'
type_equip_motor_direct = 'MD'
type_equip_motor_invert = 'MI'
type_equip_motor_softstarter = 'MS'

list_type_equip = [type_equip_motor, type_equip_painel, type_equip_carga_auxiliar, type_equip_barramento, type_equip_trafo, type_equip_painel_aux]
list_type_equip_aliment = [type_equip_barramento, type_equip_painel, type_equip_trafo, type_equip_painel_aux]
type_ligacao_prin = 'PRIN'
type_ligacao_aux = 'AUX'
type_ligacao_com = 'COM'
#####################################################################################################################

DeParaEquip = {'tag_cliente': 'tb_eq_ele_tag_cliente', 'tipo_carga': 'tb_eq_ele_tipo',
               'desc_pt': "tb_eq_ele_desc_pt",
               'desc_en': 'tb_eq_ele_desc_en', 'fluxograma': 'tb_eq_ele_fluxograma',
               'localizacao': 'tb_eq_ele_local_planta',
               'status': 'tb_eq_ele_id_stt__tb_stt_nome', 'pot_kw': 'tb_eq_ele_potencia_kw',
               'pot_kva': 'tb_eq_ele_potencia_kva', 'pot_cv': 'tb_eq_ele_potencia_cv',
               'corrente': 'tb_eq_ele_corrente', 'tensao': 'tb_eq_ele_tensao',
               'fp': 'tb_eq_ele_fp', 'n': 'tb_eq_ele_rendimento', 'forma_constru': 'tb_eq_ele_forma_construtiva',
               'fabricante': 'tb_eq_ele_fabricante', 'fornecedor': 'tb_eq_ele_fornecedor',
               'grau_protecao': 'tb_eq_ele_grau_protecao', 'obs': 'tb_eq_ele_obs', 'ver': 'tb_eq_ele_rev'}
DeparaMotor = {'rpm', 'n_polos', 'grau_protecao', 't_rotor', "carcaca", 'tipo_partida', 'tipo_motor'}

trafo_input = 'IN'
trafo_output = 'OUT'
status_equip_preliminar = 'PR'

############################################ nome arquivos de importação #############################################
path_status_geracao_cabos = r"C:\A1Fer\htdocs\Templates_Eletricas\dados_geracao_lista_cabos\%s\%s"
path_geracao_cabos_consolidado = r"C:\A1Fer\htdocs\Templates_Eletricas\geracao_lista_cabos_consolidado\%s\%s\%s"
arq_import_equipamentos = 'import_carga.xlsx'
name_file_export_table_errors = 'export_table.xlsx'
arq_readme_importacao = 'readme_importacao.md'
arq_import_funcao = 'export_funcs.xlsx'
arq_lista_motores = 'lista_motores.xlsx'
arq_status_geracao = 'arquivo_status_geracao_cabos_%s.xlsx'
sheet_name_import_equipamentos = 'equip_ligacao'
row_plan_carga_os = 1
column_plan_carga_os = 2
row_plan_carga_projeto = 2
column_plan_carga_projeto = 2
row_plan_carga_clente = 4
column_plan_carga_cliente = 2
first_row_valid_plan_import = 11

"""
mas_plan_import_equipamentos é um dicionário com as informações pertinentes para o preenchimento da planilha
cria-se um mapa para preencher via index a planilha. A idéia é fazer criar um dicionário que se tenha as posições
em x e em y de cada coluna que está no header para ser mais facil a importação
Ex.
{'coluna1': {'row': 1, 'column': 1}, 'column2': {'row': 2, 'column': 2}}
Posteriormente é necessário adicionar a coluna de 'value' a qual será uma lista com os válores daquela coluna 
essa lista de valores quando iterada terá o seu index somado com o valor de 'key_row' para se conseguir os válores de
x e y
"""
key_row = 'row'
key_column = 'column'
key_value = 'value'
map_plan_import_equipamentos = {key: {key_row: first_row_valid_plan_import, key_column: (index + 1)} for index, key in enumerate(header_import_equipamentos)}
map_to_fill_functions = {'desc': [], 'nome': [], 'tipo': [], 'tensao': [], 'tpc': []}
tuple_select_area = 0
tuple_select_sub_area = 1

index_cub = 0
index_gav = 1
len_gav_plus_cub = 2

class_bootstrap_success = 'table-success'
class_bootstrap_danger = 'table-danger'


opcao_adicionar = 'Adicionar'
opcao_mudar_unica_ligacao = 'MudarUnicaLigacao'
opcao_mudar_todas_licacoes = 'MudarTodasLigacao'

sheet_name_import_tbr = 'RESUMO'
column_pot_in_df_tbr = '(kW)'
column_corrente_in_df_tbr = '(A)'
column_cv_in_df_tbr = '(CV)'
fixed_columns_in_df_tbr = [column_cv_in_df_tbr, column_pot_in_df_tbr, column_corrente_in_df_tbr]

tipo_partida_direta = 'DIRETA'
tipo_partida_inversor = 'INVERSOR'

key_first_carac_ftag = 'first_carac'
key_tag_selected_ftag = 'tag_selected'

tipo_cabo_ali_ftag = 'ALIMENTAÇÃO'
tipo_cabo_sinal_ftag = tipo_funcao_sinal
tipo_cabo_acess_ftag = tipo_funcao_acessorio
tipo_cabo_neutro_ftag = 'NEUTRO'
tipo_cabo_terra_ftag = 'TERRA'
list_tipos_cabos_ftag = [tipo_cabo_ali_ftag, tipo_cabo_sinal_ftag, tipo_cabo_acess_ftag, tipo_cabo_neutro_ftag,
                         tipo_cabo_terra_ftag]
multipolar_ftag = 'MULTIPOLAR'
unipolar_ftag = 'UNIPOLAR'

key_selected_option_ftag_carac = 'selected_option'
key_sequencial_num_ftag_carac = 'seq_num'
key_apply_ftag_carac = 'apply'
key_letter_or_number_ftag_carac = 'l_or_n'
key_sinal_ftag_carac = 'sinal_ftag'
key_acess_ftag_carac = 'acess_ftag'
key_carac_ftag_tensao = 'carac_tensao'
key_tensao_ftag_tensao = 'tensao_ftag'
key_carac_ftag_fase = 'fase_ftag'
key_carac_ftag_alim = 'carac_alim'
key_alim_ftag_alim = 'tipo_alim_ftag'

key_pattern_send_request = 'DatasFront'

first_fase_ftag = 'A'
second_fase_ftag = 'B'
third_fase_ftag = 'C'
transform_fase_in_int_for_letter = {1: first_fase_ftag, 2: second_fase_ftag, 3: third_fase_ftag}

formacao_bifasica = [first_fase_ftag, second_fase_ftag]
formacao_trifasica = formacao_bifasica.append(third_fase_ftag)

key_status_status_gcabos = 'status_status_gcabos'
key_desc_status_gcabos = 'desc_status_gcabos'
status_sucess_gcabos = 'SUCESSO'
status_error_gcabos = 'ERRO'


# CHAVEAMENTO CAMPOS LISTA CABOS TAGS
key_tag_cabo = 'tag_cabo'
key_nivel_cabo = 'nivel_cabo'
key_class_isol_cabo = 'class_isol_cabo'
key_isol_cabo = 'isol_cabo'
key_rev_cabo = 'rev_cabo'
key_rota_cabo = 'rota_cabo'
key_formacao_cabo = 'form_lst_cabos_tag'
key_sec_lst_cabos_tags = 'sec_lst_cabos_tag'
# FIM CHAVEAMENTO CAMPOS LISTA CABOS TAGS


# CHAVEAMENTO CAMPOS LISTA CABOS

key_quant_sec_lista_cabos = 'quant_sec_lista_cabos'
key_formacao_lista_cabos = 'formacao_lista_cabos'
key_mc_lista_cabos = 'method_calc_lista_cabos'
# FIM CHAVEAMENTO CAMPOS LISTA CABOS


convert_dp_a1calc_to_configcc = {'CAIXA ABERTA': 'Caixa Aberta', 'CAIXA MOLDADA': 'Caixa Moldada',
                                 'LIMITADOR': 'Disjuntor Limitador', 'OUTRO': 'Outro'}

name_path_memoriais_config_cc = 'Memoriais Config CC'

# PARTE DE TIPICOS
ver_cad_2024 = 'AutoCAD.Application.24.3'
ver_cad_2023 = 'AutoCAD.Application.24'
ver_cad_2022 = 'AutoCAD.Application.24.1'
ver_cad_2021 = 'AutoCAD.Application.24.0'
ver_cad_2020 = 'AutoCAD.Application.23.1'
ver_cad_2016 = 'AutoCAD.Application.20.1'
ver_cad_2012 = 'AutoCAD.Application.18.2'
ver_cad_2008 = 'AutoCAD.Application.17.1'

file_cad_ver_15 = 'AC1015'  # AutoCAD 2000/2000i/2002
file_cad_ver_18 = 'AC1018'  # AutoCAD 2004/2005/2006
file_cad_ver_21 = 'AC1021'  # AutoCAD 2007/2008
file_cad_ver_24 = 'AC1024'  # AutoCAD 2010/2011/2012
file_cad_ver_27 = 'AC1027'  # AutoCAD 2013/2014/2015/2016
file_cad_ver_32 = 'AC1032'  # AutoCAD 2018/2019/2020

valid_cad_2008 = [file_cad_ver_15, file_cad_ver_18, file_cad_ver_21]
valid_cad_2012 = [file_cad_ver_15, file_cad_ver_18, file_cad_ver_21, file_cad_ver_24]
valid_cad_2016 = [file_cad_ver_15, file_cad_ver_18, file_cad_ver_21, file_cad_ver_24, file_cad_ver_27]

name_bloco_tipico_item = 'ITEM'
name_block_tipico_desc = 'DESCRICAO'
name_block_tipico_quant = 'QUANT'
name_block_tipico_unid = 'UNID'
name_block_tipico_coda1 = 'CODA1'
name_block_tipico_tipi = 'CODIGO'
name_block_tipico_tipico = 'TIPICO'
name_block_tipico_rev = 'REVISAO'
name_block_tipico_numdoc = 'NUMDOC'
name_block_numero_template = 'NUMERO_TEMPLATE'
name_block_tipico_tipa1 = 'TIPA1'

list_itens_block_tipico = [name_bloco_tipico_item, name_block_tipico_desc, name_block_tipico_quant,
                           name_block_tipico_unid, name_block_tipico_coda1]

list_itens_block_externo_tipico = [name_block_tipico_quant, name_block_tipico_tipa1, name_block_numero_template]
list_itens_block_externo_tipico_old = [name_block_tipico_quant, name_block_tipico_tipico, name_block_tipico_desc, name_block_tipico_rev]

num_client_dwg = 'NÚMERO_CLIENTE'
detalhes_tipicos_dwg = 'DETALHES_TIPICOS'
folha_dwg = 'FOLHA'
tipico_dwg = 'TÍPICO'
data_dwg = 'DATA'
projeto_dwg = 'PROJETO'
cliente_dwg = 'CLIENTE'
quant_dwg = 'QUANT'
tipico_2_dwg = 'TIPICO'
num_doc_dwg = 'NUMDOC'
rev_dwg = 'REVISAO'
desc_dwg = 'DESCRICAO'


tipo_doc_dwg = 'TIPO_DO_DOCUMENTO'
desc_doc_dwg = 'DESCRIÇÃO_DO_DOCUMENTO'
num_client_capa_a1_dwg = 'NUMERO_DO_CLIENTE'
rev_client_dwg = 'REVCLI'
num_doc_capa_a1_dwg = 'NUMERO_A1'
rev_a1_capa_a1_dwg = 'REVA1'
desenhista_dwg = 'DESENHISTA'
verificador_dwg = 'VERIFICADOR'
aprovador_dwg = 'APROVADOR'
data_desenho_dwg = 'DATA_DO_DESENHO'
area_dwg = 'PROJETO_AREA'

nivel_tensao_bt = 'BT'
nivel_tensao_mt = 'MT'


all_attribs_capa = [f'T{i}'for i in range(1, 20 + 1)]
all_attribs_capa_a1 = [area_dwg, tipo_doc_dwg, desc_doc_dwg, num_client_capa_a1_dwg, rev_client_dwg, num_doc_capa_a1_dwg, rev_a1_capa_a1_dwg, folha_dwg, desenhista_dwg, verificador_dwg, aprovador_dwg, data_desenho_dwg, 'ESCALA_DO_DESENHO']
all_attribs_bloco_baixo = [num_client_dwg, detalhes_tipicos_dwg, folha_dwg, tipico_dwg, data_dwg]
all_attribs_bloco_cima = [data_dwg, num_client_dwg, tipico_dwg, projeto_dwg, cliente_dwg, folha_dwg]
all_attribs_bloco_cima_2 = [quant_dwg, tipico_2_dwg, num_doc_dwg, rev_dwg, desc_dwg]


line_start_tipicos = 10
index_col_item_tipicos = 1
index_col_cod_a1_tipicos = 3
index_col_cod_client_tipicos = 2
index_col_desc_tipicos = 4
index_col_unid_tipicos = 5
index_col_rev0_tipicos = 6
index_col_total_tipicos = 11
key_item_estrutura_df = name_bloco_tipico_item
key_coda1_estrutura_df = name_block_tipico_coda1
key_desc_estrutura_df = name_block_tipico_desc
key_unid_estrutura_df = name_block_tipico_unid
key_quant_estrutura_df = name_block_tipico_quant
key_total_estrutura_df = 'TOTAL'
key_cod_cliente_estrutura_df = 'COD_CLIENTE'
num_cols_fix_rev0 = 9
map_index_cols_tipicos = {key_coda1_estrutura_df: [index_col_cod_a1_tipicos],
                          key_desc_estrutura_df: [index_col_desc_tipicos], key_unid_estrutura_df: [index_col_unid_tipicos],
                          key_total_estrutura_df: [index_col_total_tipicos, index_col_rev0_tipicos],
                          key_cod_cliente_estrutura_df: [index_col_cod_client_tipicos],
                          key_item_estrutura_df: [index_col_item_tipicos]}

col_total_in_df_comp_rev = key_total_estrutura_df
col_coda1_in_df_comp_rev = 'CÓDIGO A1'
col_cod_client_df_comp_rev = 'CÓDIGO CLIENTE'
col_desc_in_df_comp_rev = 'DESCRIÇÃO'
col_unid_in_df_comp_rev = 'UNIDADE'

name_tipico_position_with_X = [1, 8, 9]
cols_verify_update = [col_coda1_in_df_comp_rev, col_cod_client_df_comp_rev, col_desc_in_df_comp_rev,
                      col_unid_in_df_comp_rev, col_total_in_df_comp_rev]

all_index_not_verify_update = [0, 5, 6, 7, 8, 9]
all_index_cols_rev = [5, 6, 7, 8, 9]

key_status_cell_comp_rev = 'status_cell'
key_value_cell_comp_rev = 'value_cell'

line_start_fill_datas_capa = 9
index_col_num_rev_capa = 14
index_col_data_capa = 6

num_cols_until_rev0 = 6

num_line_numero_a1 = 2
num_column_numero_a1 = 7
num_line_rev_a1 = 2
num_column_rev_a1 = 10
num_line_numero_client = 4
num_column_numero_client = 7
num_line_rev_client = 4
num_column_rev_client = 10
num_col_titulo = 3
num_line_titulo = 7

key_rota_id = 'ID:'
key_rota_zona = 'Zona'
key_rota_sinal = 'ID SINAL:'
key_rota_acess = 'ID ACESS:'
key_rota_tipo_cabo = 'Tipo:'
key_rota_tipo_isol_a1pro = 'Tipo Isol:'
key_rota_isolacao = 'Isol.:'
key_rota_class_isolacao_a1pro = 'Class Isol.:'
key_rota_origem = 'Origem:'
key_rota_destino = 'Destino:'
key_rota_nome = 'Nome:'
key_rota_folga = 'Folga:'
key_rota_formacao = 'Forma:'
key_rota_secao = 'Seção:'
key_rota_comprimeito_eletroduto_a1pro = 'Comp.Elet.:'
key_rota_comprimeito_eletroduto = 'Comp.Destino:'
key_rota_nome_cabo = 'Nome do Cabo:'
key_rota_comp_total = 'Comprimento Total c/ Folga:'
key_rota_rota = 'Rota'
key_diam_cabo = 'Diam.Cabo:'
key_diam_area = 'Area Cabo'

col_rotas_padrao_a1pro = [key_rota_id, key_rota_nome_cabo, key_rota_tipo_isol_a1pro, key_rota_class_isolacao_a1pro,
                          key_rota_formacao, key_rota_secao, key_rota_origem, key_rota_destino,
                          key_rota_comprimeito_eletroduto_a1pro, key_rota_folga, key_rota_comp_total, key_rota_rota]

col_rotas_padrao_e3d = [key_rota_zona, key_rota_id, key_rota_sinal, key_rota_acess, key_rota_tipo_cabo, key_rota_nome,
                        key_rota_tipo_cabo, key_rota_isolacao, key_rota_formacao, key_rota_secao,
                        key_diam_cabo, key_diam_area, '', key_rota_origem,
                        'Status Origem', key_rota_destino, 'Status Destino', 'Status do Cabo:',
                        'Comp.Destino:', 'Comp.Origem:', 'Comp.Gates', 'Comp.Total', 'Folga:',
                        key_rota_comp_total, key_rota_rota, 'Comp.Extra']

index_cols_with_width = {1: 8, 2: 19, 3: 18, 4: 121, 5: 11}  # tamanho da coluna no excel por indexação
dir_template_tipicos = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'template_lista_materiais.xlsx')
dir_template_rotas_padrao_a1pro = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'rotas_padrao_a1pro.xlsx')
dir_template_rotas_padrao_e3d = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'rotas_padrao_e3d.xlsx')
dir_template_tipicos_abas = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'template_lista_materiais_abas.xlsx')
dir_template_lista_cabos_abas = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'novo_template_lc_abas.xlsx')
dir_template_capa = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'capa.xlsx')
dir_template_plano_de_corte = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'template_plano_de_corte.xlsx')
key_cod_a1_in_sheet_status = key_coda1_estrutura_df
ket_status_in_sheet_status = 'STATUS'

index_col_insert_codea1_in_status = 1
index_col_insert_status_in_status = 2

map_cols_in_sheet_status = {key_cod_a1_in_sheet_status: index_col_insert_codea1_in_status, ket_status_in_sheet_status: index_col_insert_status_in_status}
# FIM PARTE DE TIPICOS


# LISTA DE CABOS
key_id_ligacao_lc = 'id_ligacao'
key_id_equip_orig_lc = 'id_equip_orig'
key_id_equip_dest_lc = 'id_equip_dest'
key_circuito_export_lc = 'circuito'
key_circuito_alt_export_lc = 'circuito_alt'
key_tipo_export_lc = 'tipo'
key_class_isol_export_lc = 'class_isol'
key_formacao_export_lc = 'formacao'
key_sec_export_lc = 'secao'
key_origem_export_lc = 'origem'
key_destino_export_lc = 'destino'
key_dist_export_lc = 'dist'
key_percurso_export_lc = 'percurso'
key_notas_export_lc = 'notas'
key_rev_export_lc = 'rev'
key_rev_consol_export_lc = 'rev_consol'
key_funcao_export_lc = 'funcao'
key_gav_origem_export_lc = 'gav_orig'
key_gav_dest_export_lc = 'gav_dest'
key_tensao_export_lc = 'tensao'
key_potencia_export_lc = 'potencia'
key_bobina_export_lc = 'bobina'
key_veia_export_lc = 'veia'
key_nome_aba = 'aba'

########### variavei que estão desocupadas e foram pensadas para quando tiver ativo a questão dos tipicos de força e controle
key_regua_orig = 'regua_orig'
key_regua_dest = 'regua_dest'
key_borne_orig = 'borne_orig'
key_borne_dest = 'borne_dest'
##############################################################################################################################

keys_not_use_in_cabo_not_generate = [key_circuito_export_lc, key_circuito_alt_export_lc, key_tipo_export_lc, key_class_isol_export_lc,
                                     key_formacao_export_lc, key_sec_export_lc, key_dist_export_lc, key_percurso_export_lc,
                                     key_rev_export_lc, key_bobina_export_lc, key_veia_export_lc]

cols_lc_verify = [key_tensao_export_lc, key_potencia_export_lc, key_veia_export_lc]

max_col_excel_export_lc = 14
line_start_fill_excel_export_lc = 10
line_start_fill_excel_export_lc_pdms = 13
line_start_fill_excel_export_material = 10

map_index_cols_export_lc = {key_circuito_export_lc: 1, key_tensao_export_lc: 2, key_bobina_export_lc: 3,
                            key_tipo_export_lc: 4, key_class_isol_export_lc: 5, key_formacao_export_lc: 6, key_sec_export_lc: 7,
                            key_veia_export_lc: 8, key_origem_export_lc: 9, key_gav_origem_export_lc: 10, key_regua_orig: 11, key_borne_orig: 12,
                            key_destino_export_lc: 13, key_gav_dest_export_lc: 14, key_regua_dest: 15, key_borne_dest: 16,
                            key_dist_export_lc: 17, key_percurso_export_lc: 18, key_notas_export_lc: 19,
                            key_rev_export_lc: 20}

dir_template_export_lc = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'novo_template_lc.xlsx')
dir_template_export_lc_abas = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica', 'novo_template_lc_abas.xlsx')
dir_template_empty_file = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'empty_file.xlsx')
# FIM LISTA DE CABOS

dir_template_eletrica = r'C:\A1Fer\htdocs\Templates_Eletricas'
dir_dados_documentos_lista_cabos = dir_template_eletrica + r'\dados_documentos_lista_cabos'
dir_dados_documentos_lista_material = dir_template_eletrica + r'\dados_documentos_lista_material'
dir_dados_documentos_plano_de_corte = dir_template_eletrica + r'\dados_documentos_plano_de_cortes'
# LISTA CABOS PDMS
key_circuito_export_lc_pdms = key_circuito_export_lc
key_tipo_export_lc_pdms = key_tipo_export_lc
key_class_isol_export_lc_pdms = key_class_isol_export_lc
key_formacao_export_lc_pdms = key_formacao_export_lc
key_sec_export_lc_pdms = key_sec_export_lc
key_origem_export_lc_pdms = key_origem_export_lc
key_destino_export_lc_pdms = key_destino_export_lc
key_dist_export_lc_pdms = key_dist_export_lc
key_percurso_export_lc_pdms = key_percurso_export_lc
key_notas_export_lc_pdms = key_notas_export_lc
key_rev_export_lc_pdms = key_rev_export_lc

key_id_sinal_export_lc_pdms = 'id_sinal'
key_id_motor_export_lc_pdms = 'id_motor'
key_id_acess_export_lc_pdms = 'id_acess'
key_tensao_func_export_lc_pdms = 'tensão'

key_col_min_map_export_lc_pdms = 'col_min'
key_col_max_map_export_lc_pdms = 'col_max'

map_index_cols_export_lc_pdms = {key_circuito_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'A',
                                                               key_col_max_map_export_lc_pdms: 'A'},
                                 key_tipo_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'B',
                                                           key_col_max_map_export_lc_pdms: 'C'},
                                 key_class_isol_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'D',
                                                                 key_col_max_map_export_lc_pdms: 'E'},
                                 key_formacao_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'F',
                                                               key_col_max_map_export_lc_pdms: 'G'},
                                 key_sec_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'H',
                                                          key_col_max_map_export_lc_pdms: 'I'},
                                 key_origem_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'J',
                                                             key_col_max_map_export_lc_pdms: 'J'},
                                 key_destino_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'K',
                                                              key_col_max_map_export_lc_pdms: 'K'},
                                 key_dist_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'L',
                                                           key_col_max_map_export_lc_pdms: 'L'},
                                 key_percurso_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'M',
                                                               key_col_max_map_export_lc_pdms: 'R'},
                                 key_notas_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'S',
                                                            key_col_max_map_export_lc_pdms: 'V'},
                                 key_rev_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'W',
                                                          key_col_max_map_export_lc_pdms: 'W'},
                                 key_id_sinal_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'X',
                                                               key_col_max_map_export_lc_pdms: 'X'},
                                 key_id_motor_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'Y',
                                                               key_col_max_map_export_lc_pdms: 'Y'},
                                 key_id_acess_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'Z',
                                                               key_col_max_map_export_lc_pdms: 'Z'},
                                 key_tensao_func_export_lc_pdms: {key_col_min_map_export_lc_pdms: 'AA',
                                                                  key_col_max_map_export_lc_pdms: 'AA'}}

keys_not_use_in_cabo_not_generate_pdms = [key_circuito_export_lc_pdms, key_tipo_export_lc_pdms, key_class_isol_export_lc_pdms,
                                          key_formacao_export_lc_pdms, key_sec_export_lc_pdms, key_dist_export_lc_pdms,
                                          key_percurso_export_lc_pdms, key_notas_export_lc_pdms, key_rev_export_lc_pdms,
                                          key_id_sinal_export_lc_pdms, key_id_acess_export_lc_pdms]

dir_template_export_lc_pdms = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica',
                                           'template_export_lc_pdms.xlsx')
# FIM LISTA CABOS PDMS
dir_template_debug_a1pro = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica',
                                        'template_debug_a1pro.xlsx')

name_sheet_eqps_debug = 'EQUIPAMENTOS'
name_sheet_func_debug = 'FUNÇÃO'
name_sheet_sinal_acess_debug = 'SINAIS ACESSORIOS'

line_start_export_debug = 7
index_col_eqp_export_debug = 1
index_col_status_eqp_export_debug = 3

key_nome_sinal_acess_export_debug = 'NOME'
key_status_sinal_acess_export_debug = 'STATUS'
key_option_sinal_acess_export_debug = 'SINAL/ACESSORIO'

map_cols_sheet_s_a_export_debug = {key_nome_sinal_acess_export_debug: 1, key_option_sinal_acess_export_debug: 2,
                                   key_status_sinal_acess_export_debug: 3}

line_insert_os_export_debug = 2
line_insert_area_export_debug = 4
index_col_insert_datas_header_export_debug = 3
bloco_eletrocalha = 'ELETROCALHA'
bloco_bandeja = 'BANDEJA'
first_block = True
not_first_block = False

block_indicador = 'INDICADOR'
block_cabecalho = 'CABECALHO'
block_celula = 'CELULA'
block_logo = 'LOGO'
block_linha = 'LINHA'
block_tag = 'TAG'
block_chumb_cabecalho = 'CHUMB_CABECALHO'
block_chumb_linha = 'CHUMB_LINHA'
block_indice_linha = 'INDICE_LINHA'
block_ameba = 'AMEBA'
block_ameba_linha = 'AMEBA_LINHA'
block_linha_cancelado = 'LINHA_CANCELADO'

block_indicador_value = 'NUM'

block_cabecalhor = 'CABECALHO'
block_indicador_cab_1 = 'CAB_1'
block_indicador_cab_2 = 'CAB_2'

block_celula_cel = 'CEL'


empty_img = 'iVBORw0KGgoAAAANSUhEUgAAABkAAAAZCAYAAADE6YVjAAAAAXNSR0IArs4c6QAAAARnQU1BAACxjwv8YQUAAAAJcEhZcwAADsMAAA7DAcdvqGQAAAB3SURBVEhL7dWxEQAREIXhq2BzREaPm+oNNRgVaGON0LjAMi642eALvT9bDwDQbT+OKKUIEY9orYfNKWKtpRAC5Zy39LfOuWHzNRJjpFrrlpSSRNZJhEUiLBJhWY70S1pK2bJ0hftf4L0/YowZNqfIDRJh+SAC1ACalVQOv4109AAAAABJRU5ErkJggg=='

dir_template_converte_a1pro = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'eletrica',
                                        'import_carga_eletrica.xlsx')

dir_blocks = 'BLOCKS'
dir_path_gerenciar_tipicos = os.path.join('\\'.join(BASE_DIR.split('\\')[:-2]), 'GERENCIAR_TIPICOS')
name_path_block_gerenciar_tipicos = dir_blocks + '\\' + 'GERAL'
name_path_block_gerenciar_tipicos_band_elet = dir_blocks + '\\' + 'BAND_ELETRO'
name_path_templates_gerenciar_tipicos = 'TEMPLATES'

key_qtde = 'QTDE'
key_tipico_area = 'TIPO'
key_tipico_nome = 'TIPICO'
key_tipico_mapa = 'MAPA'
key_tipico_L1 = 'L1'
key_tipico_L2 = 'L2'
key_tipico_H1 = 'H1'
key_tipico_H2 = 'H2'
key_tipico_D = 'D'
key_tipico_quant = 'QUANT'

key_tipico_status_L1 = 'S_L1'
key_tipico_status_L2 = 'S_L2'
key_tipico_status_H1 = 'S_H1'
key_tipico_status_H2 = 'S_H2'
key_tipico_status_D = 'S_D'
key_tipico_status_quant = 'S_QUANT'

key_tipico_gate = 'GATE'
key_band_eletro = 'BANDEJA_ELETRO'
key_table_tipicos = 'TABLE'
key_tag = 'TAG'
key_tag_sup = 'TAG_SUP'
key_qtd = 'QTD'

column_excel_tipico_dist_l = 'DIST. L'
column_excel_tipico_dist_h = 'DIST. H'
column_excel_tipico_dim_entr_niveis = 'DIM ENTRE NÍVEL'
column_excel_tipico_h2 = 'H 2'
column_excel_tipico_l2 = 'L 2'
column_excel_tipico_quant = 'QTD TOTAL'
column_excel_tipico_band_eletro = 'Band./Eletr.'
column_excel_tipico_tipico = 'TÍPICO'
column_excel_tipico_tipo = 'TIPO'
column_excel_tipico_gate = 'GATE'

columns_excel_tipicos_usable = [0, 1, 2, 4, 6, 8, 9, 10, 11, 16] # essa é uma lista com os indices das colunas que são usaveis no excel de tipicos gerado pelo E3D

list_table_tipico = [key_tipico_gate, key_tipico_L1, key_tipico_L2, key_tipico_H1, key_tipico_H2, key_tipico_D,
                     key_tipico_quant]
layer_of_circles = 'SIMBOLOGIA COMUM'
sustentacao_perfis_fix = 'PERFIS DE FIXAÇÃO'
sustentacao_perfis_sus = 'PERFIS DE SUSTENTAÇÃO'
sustentacao_fix_band = 'FIXAÇÃO DE BANDEJA'
sustentacao_fix_band = 'FIXAÇÃO DE ELETROCALHA'
sustentacao_fix_sup = 'FIXAÇÃO DO SUPORTE'
sustentacao_fix_perf = 'FIXAÇÃO ENTRE PERFILADOS'
sustentacoes_tipos_sus_fix_ct = [sustentacao_perfis_fix, sustentacao_perfis_sus, sustentacao_fix_band, sustentacao_fix_sup, sustentacao_fix_perf]

fixacoes_tipos_mat_fc = ['MATERIAL DE FIXAÇÃO', 'BUCHA DE FIXAÇÃO', 'FIXAÇÃO PEDESTAL', 'MATERIAL ELETROCALHA', 'ELETRODUTO', 'MATERIAL PERFILADO FIXAÇÃO']

tala_reta = 'RETA'
tala_articulada = 'ARTICULADA'
tala_simples = 'SIMPLES'

df_lista_materiais = {key_item_estrutura_df: [], key_coda1_estrutura_df: [], key_desc_estrutura_df: [],
                                key_unid_estrutura_df: [], key_quant_estrutura_df: [], key_total_estrutura_df: [],
                                key_cod_cliente_estrutura_df: []}


tampa = 'TAMPA'
sem_tampa = 'SEM_TAMPA'
perfis = 'PERFIS'
dwgs = 'DWGS'
arquivos_com_ou_sem_tampa_log_txt = 'arquivos_com_ou_sem_tampa_log.txt'
perfis_log_txt = 'perfis_log.txt'
dwgs_log_txt = 'dwg_log.txt'
dict_calc_materiais_pc = 'PC'
dict_calc_materiais_quant = 'QUANT'
dict_calc_materiais_len_band_eletro = 'LEN_BAN_ELET'
column_material_qtd = 'QTD'
column_material_compr = 'COMPR.'
column_material_compr_total = 'COMPR.TOTAL'
column_material_matcode = 'MATCODE'
dict_revision_lista_materiais = {0: 'F9', 1: 'G9', 2: 'H9', 3: 'I9', 4: 'J9'}
fixacao_perfil = 'PERFIL'
fixacao_perfilado = 'PERFILADO'

column_perfil_coda1 = 'Código do A1MAT'
column_perfil_comprimento_total = 'COMP. TOTAL(Metros)'
column_perfil_quantidade_total = ' Quant. de barras(6 metros)'

delta_float = 0.000001

##################################### Importação Plano de Corte #####################################
dict_secao_cod_a1mat = {"A": 0.5, "B": 0.75, "C": 1.0, "D": 1.5, "E": 2.5, "F": 4.0, "G": 6.0, "H": 10.0, "I": 16.0, "J": 25.0, "K": 35.0,
                       "L": 50.0, "M": 70.0, "N": 95.0, "O": 120.0, "P": 150.0, "Q": 185.0, "R": 240.0, 'S': 300.0, 'T': 400.0, 'U': 500.0}

dict_color_plan_corte = {'PRETA': 'Pt', 'BRANCA': 'Br', 'VERMELHA': 'Vm', 'AZUL-CLARO': 'Ac', 'AZUL': 'Az',
              'VERDE': 'Vd', 'AMARELA': 'Am', 'LARANJA': 'Lr', 'MARROM': 'Mr', 'CINZA': 'Cz'}

row_initial_lista_motores = 20



column_lista_motores_tag_equip = 1
column_lista_motores_tag_client = 2
column_lista_motores_descricao = 3
column_lista_motores_potencia_kw = 4
column_lista_motores_potencia_cv = 5
column_lista_motores_rotacao = 6
column_lista_motores_num_polos = 7
column_lista_motores_tensao = 8
column_lista_motores_corrente = 9
column_lista_motores_tipo_acionamento = 10
column_lista_motores_tipo_ip_in = 11
column_lista_motores_carcaca = 12
column_lista_motores_forma_construtiva = 13
column_lista_motores_forma_acessorio = 14
column_lista_motores_fabricante = 15
column_lista_motores_fornecedor = 16
column_lista_motores_status = 17
column_lista_motores_alimentador = 18
column_lista_motores_gaveta = 19
column_lista_motores_observacao = 20
column_lista_motores_rev = 21


dir_template_cods_a1_mat = 'C:\\A1fer\\htdocs\\a1ferramentas\weba1\\templates\\eletrica\\Importacao codigos a1mat.xlsx'

line_start_export_template_cods_a1_mat = 6
col_func_export_template_cods_a1_mat = 'A'
col_sinal_export_template_cods_a1_mat = 'H'
col_acess_export_template_cods_a1_mat = 'J'

base_height_for_excel = 20

status_consolidado = 'CONSOLIDADO'
status_livre = 'LIVRE'

# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~ Plano de Corte ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

STRING_PC_NAME_COIL = 'NOME BOBINA'
STRING_PC_COIL_FABRICANTE = 'BOBINA FABRICANTE'
STRING_PC_AREA = 'ÁREA'
STRING_PC_ISOLACAO = 'ISOLAÇÃO'
STRING_PC_CLASSE_ISOLACAO = 'CLASSE ISOLAÇÃO'
STRING_PC_FORMACAO = 'FORMAÇÃO'
STRING_PC_TIPO_FORMACAO = 'TIPO FORMAÇÃO'
STRING_PC_SECAO = 'SEÇÃO'
STRING_PC_MATERIAL = 'CÓDIGO MATERIAL'
STRING_PC_FABRICANTE = 'FABRICANTE'
STRING_PC_EQUIPAMENTO = 'EQUIPAMENTO'
STRING_PC_CODA1 = 'CODA1'
STRING_PC_DESCRICAO = 'DESCRIÇÃO'



info_erro_miss_bob = 'NENHUM FABRICANTE POSSUI BOBINAS NESSAS ESPECIFICAÇÕES.'

index_pc_espec = 0 # Neste contexto, pouco importa qual a linha do dataframe porque as especificações são iguais.

INT_ID_LIGACAO = 'ID_LIGACAO'

index_tuple_id_bob = index_tuple_id_cabo = 1
index_tuple_name_bob = index_tuple_name_cabo = 0

index_pc_name_bob = 3
index_pc_tag_cabo = 1

# CHAVES PADRÃO DAS BOBINAS
STRING_TAMANHO_TOTAL = 'TAMANHO_TOTAL'
STRING_CORTE_TOTAL = 'CORTE_TOTAL'
STRING_SPEC_COIL = 'SPEC_COIL'
STRING_LISTA_CABOS = 'LISTA_CABOS'
STRING_CHANGE_IN_CABOS = 'CHANGES_IN_CABOS'
STRING_CHANGES_BOBINA = 'CHANGES_BOBINA'
STRING_FOLGA = 'FOLGA'

dict_key_spec_isol = 0
dict_key_spec_class_isol = 1
dict_key_spec_form = 2
dict_key_tip_form = 3
dict_key_sec = 4
dict_key_coda1 = 5


# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
# BORNES

sistema_3F = '3F'

cabo_uni = 'unipolar'
cabo_uni_form = '1 x 1'

cabo_bi = 'bipolar'
cabo_bi_form = '1 x 2'

cabo_tri = 'tripolar'
cabo_tri_form =  '1 x 3'

cabo_tetra = 'tetrapolar'
cabo_tetra_form = '1 x 4'

cabo_penta = 'pentapolar'
cabo_penta_form = '1 x 5'

cabo_shield = 'shield'
cabo_shield_form =  '1 x 3 + sh'

list_form = [cabo_uni, cabo_bi, cabo_tri, cabo_tetra, cabo_penta, cabo_shield]

STRING_FASE, STRING_NEUTRO, STRING_TERRA = 'FASE', 'NEUTRO', 'TERRA'
LIST_STRING_UTILIDADE_CABO = [STRING_FASE, STRING_NEUTRO, STRING_TERRA]