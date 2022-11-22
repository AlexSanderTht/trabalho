from weba1.settings import BASE_DIR
import os

tipo_unipolar = 'UNIPOLAR'
tipo_bipolar = 'BIPOLAR'
tipo_tripolar = 'TRIPOLAR'
tipo_tetrapolar = 'TETRAPOLAR'
tipo_multipolar = 'MULTIPOLAR'
tipo_pentapolar = 'PENTAPOLAR'
tipo_tripolar_bl = 'TRIPOLAR+BL'

material_cobre = 'COBRE'
material_aluminio = 'ALUMINIO'

bit_isolado = 1
bit_unipolar = 2
bit_bipolar = 4
bit_tripolar = 8
bit_tetrapolar = 16
# fator para quando há 4 condutores carregados na norma 5410 em 6.2.5.6.1
fator_4_condutores_carregados = 0.86

max_quantidade_cabos_calculo = 10
maxima_secao_cabos = 1000.0
maxima_secao_cabos_sh = 240.0
minima_secao_cabos = 2.5
minima_secao_cabos_mt = 10.0
fator_ro_cobre = 0.018
fator_ro_aluminio = 0.027
delta_float = 0.0000001
first_elemet_queryset = 0
espacamento_trifolio = 'Trifólio'
espacamento_justaposto_sem = 'Justaposto (Sem espaçamento)'
espacamento_justaposto_horizontal = 'Justaposto espaçado Horizontal'
espacamento_justaposto_vertical = 'Justaposto espaçado Vertical'

monofasico_neutro = "F + N"
monofasico_neutro_terra = "F + N + T"
bifasico = "2F"
bifasico_terra = "2F + T"
bifasico_neutro = "2F + N"
bifasico_neutro_terra = "2F + N + T"
trifasico = "3F"
trifasico_terra = "3F + T"
trifasico_sh = "3F + SH"
trifasico_neutro = "3F + N"
trifasico_neutro_terra = "3F + N + T"
harmonico_15_porcento = 0.15
harmonico_33_porcento = 0.33
harmonico_35_porcento = 0.35
harmonico_36_porcento = 0.36
harmonico_40_porcento = 0.40
harmonico_41_porcento = 0.41
harmonico_45_porcento = 0.45
harmonico_46_porcento = 0.46
harmonico_50_porcento = 0.50
harmonico_51_porcento = 0.51
harmonico_55_porcento = 0.55
harmonico_56_porcento = 0.56
harmonico_60_porcento = 0.60
harmonico_61_porcento = 0.61
harmonico_65_porcento = 0.65
harmonico_66_porcento = 0.66
first_element = 0

ref_a1 = 'A1'
ref_a2 = 'A2'
ref_b1 = 'B1'
ref_b2 = 'B2'
ref_c = 'C'
ref_d = 'D'
ref_e = 'E'
ref_f = 'F'
ref_g = 'G'
lista_referencias_uni_polar = [ref_f, ref_g]

valor_automatico = 'Automático'
nao_se_aplica = 'Não se aplica'

corrente_continua = 'CONTINUO'
corrente_monofasico = 'MONOFASICO'
corrente_bifasico = 'BIFASICO'
corrente_trifasico = 'TRIFASICO'

material_isol_pvc = 'PVC'
material_isol_lshf = 'LSHF/A'
material_isol_hepr = 'HEPR'
material_isol_xlpe = 'XLPE'

dir_path_livre = r'C:\A1Fer\htdocs\calc_cabos\livre'


cabo_abrigado = 'ABRIGADO'
cabo_exposto = 'EXPOSTO'
cabo_enterrado = 'ENTERRADO'

##### tabela 42 da norma  14039
beta_cobre = 234.5
k_cobre = 226
beta_aluminio = 228
k_aluminio = 148
secao_blindagem_padronizada = 6.0

list_mt_enterrados = ['F1', 'F2', 'G1', 'G2', 'H', 'I']
list_mt_abrigado = ['A1', 'B1', 'C', 'D', 'E']
list_mt_exposto = ['A2', 'B2']

dir_template_import_calc = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'calc_cabos', 'import_calcs_bt.xlsx')
dir_template_import_calc_mt = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'calc_cabos', 'import_calcs_mt.xlsx')

# IMPORTAÇÃO BT
line_start_export_cargas_bt = 6
import_bt_col_os = 'OS'
import_bt_col_area = 'AREA'
import_bt_col_circuito = 'CIRCUITO'
import_bt_col_tipo_carga = 'TIPO DA CARGA'
import_bt_col_maneira_instal = 'MANEIRA DE INSTALAR'
import_bt_col_sistema = 'SISTEMA'
import_bt_col_cabo = 'CABO'
import_bt_col_comprimento = 'COMPRIMENTO'
import_bt_col_tipo_cabo = 'TIPO CABO'
import_bt_col_conform_cabos = 'CONFORMAÇÃO CABOS'
import_bt_col_dist_uni = 'DISTANCIA UNIPOLAR'
import_bt_col_temperatura = 'TEMPERATURA'
import_bt_col_tipo_partida = 'TIPO DE PARTIDA'
import_bt_col_material = 'MATERIAL CONDUTOR'
import_bt_col_tensao = 'TENSÃO FASE-FASE'
import_bt_col_corrente_nominal = 'CORRENTE NOMINAL'
import_bt_col_corrente_partida = 'CORRENTE DE PARTIDA'
import_bt_col_fp_nominal = 'FATOR POTENCIA NOMINAL'
import_bt_col_fp_partida = 'FATOR POTENCIA PARTIDA'
import_bt_col_f_agrup = 'FATOR DE AGRUPAMENTO'
import_bt_col_cc = 'CURTO-CIRCUITO'
import_bt_col_harmonicos = 'HARMÔNICOS'
import_bt_col_sec_min = 'SEÇÃO MINIMA'
import_bt_col_sec_max = 'SEÇÃO MÁXIMA'
import_bt_col_cond_fase = 'N° CONDUTORES POR FASE'
import_bt_col_disp_prot = 'DISPOSITIVO DE PROTEÇÃO'
import_bt_col_corrente_disp_prot = 'CORRENTE NOMINAL DISP. PROT'
import_bt_col_tempo_disp_prot = 'TEMPO ATUAÇÃO DISP. PROT'
import_bt_col_corrente_c_limit = 'CORRENTE DE CURTO LIMITADA'
import_bt_col_corrente_reg_dp = 'CORRENTE REGULADA DISP. PROT'
import_bt_col_queda_tensao = 'QUEDA TENSÃO REGIME'
import_bt_col_queda_tensao_partida = 'QUEDA TENSÃO PARTIDA'
import_bt_col_not_cc = 'DESCONSIDERAR CURTO-CIRCUITO'
import_bt_col_not_sobrecarga = 'DESCONSIDERAR SOBRE-CARGA'
import_bt_col_circuito_desequilibrado = 'CIRCUITO DESEQUILIBRADO'

all_columns_df_import = [import_bt_col_os, import_bt_col_area, import_bt_col_circuito, import_bt_col_tipo_carga,
                         import_bt_col_maneira_instal, import_bt_col_sistema, import_bt_col_cabo,
                         import_bt_col_comprimento, import_bt_col_tipo_cabo, import_bt_col_conform_cabos,
                         import_bt_col_dist_uni, import_bt_col_temperatura, import_bt_col_tipo_partida,
                         import_bt_col_material, import_bt_col_tensao, import_bt_col_corrente_nominal,
                         import_bt_col_corrente_partida, import_bt_col_fp_nominal, import_bt_col_fp_partida,
                         import_bt_col_f_agrup, import_bt_col_cc, import_bt_col_harmonicos, import_bt_col_sec_min,
                         import_bt_col_sec_max, import_bt_col_cond_fase, import_bt_col_not_cc,
                         import_bt_col_not_sobrecarga, import_bt_col_disp_prot,
                         import_bt_col_corrente_disp_prot, import_bt_col_tempo_disp_prot,
                         import_bt_col_corrente_c_limit, import_bt_col_corrente_reg_dp, import_bt_col_queda_tensao,
                         import_bt_col_queda_tensao_partida, import_bt_col_circuito_desequilibrado]

all_columns_not_null_alimentador = [import_bt_col_circuito, import_bt_col_maneira_instal, import_bt_col_sistema, import_bt_col_cabo,
                                    import_bt_col_comprimento, import_bt_col_tipo_cabo, import_bt_col_temperatura,
                                    import_bt_col_material, import_bt_col_tensao, import_bt_col_corrente_nominal, import_bt_col_fp_nominal,
                                    import_bt_col_f_agrup, import_bt_col_cc, import_bt_col_disp_prot, import_bt_col_corrente_disp_prot,
                                    import_bt_col_tempo_disp_prot, import_bt_col_queda_tensao]

all_columns_not_null_motor = [import_bt_col_circuito, import_bt_col_maneira_instal, import_bt_col_sistema, import_bt_col_cabo,
                              import_bt_col_comprimento, import_bt_col_tipo_cabo, import_bt_col_temperatura,
                              import_bt_col_material, import_bt_col_tensao, import_bt_col_corrente_nominal, import_bt_col_fp_nominal,
                              import_bt_col_f_agrup, import_bt_col_cc, import_bt_col_disp_prot, import_bt_col_corrente_disp_prot,
                              import_bt_col_tempo_disp_prot, import_bt_col_queda_tensao, import_bt_col_tipo_partida,
                              import_bt_col_corrente_partida, import_bt_col_fp_partida, import_bt_col_queda_tensao_partida]
name_file_txt_return = 'status_calcs.txt'

map_index_cols_export_cargas_bt = {import_bt_col_os: 1, import_bt_col_area: 2, import_bt_col_circuito: 3, import_bt_col_tipo_carga: 4,
                                   import_bt_col_maneira_instal: 5, import_bt_col_sistema: 6, import_bt_col_cabo: 7,
                                   import_bt_col_comprimento: 8, import_bt_col_tipo_cabo: 9, import_bt_col_conform_cabos: 10,
                                   import_bt_col_dist_uni: 11, import_bt_col_temperatura: 12, import_bt_col_tipo_partida: 13,
                                   import_bt_col_material: 14, import_bt_col_tensao: 15, import_bt_col_corrente_nominal: 16,
                                   import_bt_col_corrente_partida: 17, import_bt_col_fp_nominal: 18, import_bt_col_fp_partida: 19,
                                   import_bt_col_f_agrup: 20, import_bt_col_cc: 21, import_bt_col_harmonicos: 22,
                                   import_bt_col_sec_min: 23, import_bt_col_sec_max: 24, import_bt_col_cond_fase: 25,
                                   import_bt_col_not_cc: 26, import_bt_col_not_sobrecarga: 27, import_bt_col_disp_prot: 28,
                                   import_bt_col_corrente_disp_prot: 29, import_bt_col_tempo_disp_prot: 30, import_bt_col_corrente_c_limit: 31,
                                   import_bt_col_corrente_reg_dp: 32, import_bt_col_queda_tensao: 33, import_bt_col_queda_tensao_partida: 34,
                                   import_bt_col_circuito_desequilibrado: 35}
# FIM IMPORTAÇÃO BT

# IMPORTAÇÃO MT
import_mt_col_os = import_bt_col_os
import_mt_col_area = import_bt_col_area
import_mt_col_circuito = import_bt_col_circuito
import_mt_col_tipo_carga = import_bt_col_tipo_carga
import_mt_col_maneira_instal = import_bt_col_maneira_instal
import_mt_col_exp = 'EXPOSTO'
import_mt_col_classe_tensao = 'CLASSE DE TENSÃO'
import_mt_col_tensao_servico = 'TENSÃO DE SERVIÇO'
import_mt_col_cabo = import_bt_col_cabo
import_mt_col_material_cobertura = 'MATERIAL DA COBERTURA'
import_mt_col_tipo_cabo = import_bt_col_tipo_cabo
import_mt_col_temperatura = 'TEMPERATURA AMBIENTE'
import_mt_col_material = 'MATERIAL'
import_mt_col_comprimento = import_bt_col_comprimento
import_mt_col_tipo_partida = import_bt_col_tipo_partida
import_mt_col_queda_tensao_regime = 'QUEDA TENSÃO MAXIMA EM REGIME'
import_mt_col_corrente_proj = 'CORRENTE NO PROJETO'
import_mt_col_fator_potencia = 'FATOR DE POTENCIA EM REGIME'
import_mt_col_queda_tensao_partida = 'QUEDA TENSÃO MAXIMA NA PARTIDA'
import_mt_col_fator_potencia_partida = 'FATOR DE POTENCIA NA PARTIDA'
import_mt_col_corrente_partida = 'CORRENTE NA PARTIDA'
import_mt_col_fator_agrup = import_bt_col_f_agrup
import_mt_col_icc_cond = 'ICC NOS CONDUTORES'
import_mt_col_tempo_icc_cond = 'TEMPO DE ICC NOS CONDUTORES'
import_mt_col_sec_min = 'SEÇÃO MÍNIMA DO CONDUTOR'
import_mt_col_sec_max = 'SEÇÃO MÁXIMA DO CONDUTOR'
import_mt_col_blind_enterrada = 'BLINDAGEM ATERRADA NAS DUAS EXTREMIDADES'
import_mt_col_icc_terra = 'ICC FASE-TERRA'
import_mt_col_tempo_icc_terra = 'TEMPO ICC FASE-TERRA'
import_mt_col_fator_correcao_prof = 'FATOR DE CORREÇÃO DE PROFUNDIDADE'
import_mt_col_fator_resis_termica = 'FATOR RESIST. TERMICA'
import_mt_col_num_cond_fase = 'NÚMERO DE CONDUTORES POR FASE'

all_columns_df_import_mt = [import_mt_col_os, import_mt_col_area, import_mt_col_circuito, import_mt_col_tipo_carga,
                            import_mt_col_maneira_instal, import_mt_col_exp, import_mt_col_classe_tensao, import_mt_col_tensao_servico,
                            import_mt_col_cabo, import_mt_col_material_cobertura, import_mt_col_tipo_cabo,
                            import_mt_col_temperatura, import_mt_col_material, import_mt_col_comprimento,
                            import_mt_col_tipo_partida, import_mt_col_queda_tensao_regime, import_mt_col_corrente_proj,
                            import_mt_col_fator_potencia, import_mt_col_queda_tensao_partida, import_mt_col_corrente_partida,
                            import_mt_col_fator_potencia_partida, import_mt_col_fator_agrup, import_mt_col_icc_cond,
                            import_mt_col_tempo_icc_cond, import_mt_col_sec_min,
                            import_mt_col_sec_max, import_mt_col_blind_enterrada, import_mt_col_icc_terra,
                            import_mt_col_tempo_icc_terra, import_mt_col_fator_correcao_prof, import_mt_col_fator_resis_termica,
                            import_mt_col_num_cond_fase]

columns_mt_not_null_alimentador = [import_mt_col_circuito, import_mt_col_tipo_carga, import_mt_col_maneira_instal, import_mt_col_exp,
                                   import_mt_col_classe_tensao, import_mt_col_tensao_servico, import_mt_col_cabo,
                                   import_mt_col_material_cobertura, import_mt_col_tipo_cabo, import_mt_col_temperatura,
                                   import_mt_col_material, import_mt_col_comprimento, import_mt_col_queda_tensao_regime,
                                   import_mt_col_corrente_proj, import_mt_col_fator_potencia, import_mt_col_fator_agrup,
                                   import_mt_col_icc_cond, import_mt_col_tempo_icc_cond, import_mt_col_blind_enterrada]
columns_mt_not_null_motor = columns_mt_not_null_alimentador + [import_mt_col_tipo_partida,
                                                               import_mt_col_queda_tensao_partida,
                                                               import_mt_col_fator_potencia_partida,
                                                               import_mt_col_corrente_partida]


# exportação calculos mt
dir_template_export_calcs_mt = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'calc_cabos', 'template_export_mt.xlsx')
col_df_circuito = 'circuito'
col_df_icc_cond = 'icc_cond'
col_df_icc_fase_terra = 'icc_fase_terra'
col_df_tempo_icc_terra = 'tempo_icc_terra'
col_df_tempo_icc_cond = 'tempo_icc_cond'
col_df_sec_blind = 'sec_blind'
col_df_ref = 'ref'
col_df_f_temp = 'f_temp'
col_df_f_agp = 'f_agrup'
col_df_f_pot = 'f_pot'
col_df_fp_partida = 'fp_partida'
col_df_resist_termica = 'resist_termica'
col_df_f_profund = 'fator_profundidade'
col_df_resistencia = 'resistencia'
col_df_reatancia = 'reatancia'
col_df_sec_cabo = 'sec_cabo'
col_df_quant = 'quant'
col_df_temperatura = 'temperatura'
col_df_corrente_cabo = 'corrente_cabo'
col_df_material_cabo = 'material_cabo'
col_df_material_cobertura = 'material_cobertura'
col_df_queda_tensao = 'queda_tensao'
col_df_queda_tensao_partida = 'queda_tensao_partida'
col_df_queda_tensao_calc = 'queda_tensao_calc'
col_df_queda_tensao_partida_calc = 'queda_tensao_partida_calc'
col_df_tensao_carga = 'tensao_carga'
col_df_potencia_carga = 'potencia_carga'
col_df_corrente_nominal = 'corrente_nominal'
col_df_motor = 'motor?'
col_df_tipo_partida = 'tipo_partida'
col_df_tipo_cabo = 'tipo_cabo'
col_df_blind_enterrada = 'blind_enterrada'

list_all_cols_export_mt = [col_df_circuito, col_df_icc_cond, col_df_icc_fase_terra, col_df_tempo_icc_terra, col_df_tempo_icc_cond,
                           col_df_sec_blind, col_df_ref, col_df_f_temp, col_df_f_agp, col_df_f_pot, col_df_fp_partida,
                           col_df_resist_termica, col_df_f_profund, col_df_resistencia, col_df_reatancia, col_df_sec_cabo, col_df_quant,
                           col_df_temperatura, col_df_corrente_cabo, col_df_material_cabo, col_df_material_cobertura,
                           col_df_queda_tensao, col_df_queda_tensao_partida, col_df_queda_tensao_calc, col_df_queda_tensao_partida_calc,
                           col_df_tensao_carga, col_df_potencia_carga, col_df_corrente_nominal, col_df_motor, col_df_tipo_partida,
                           col_df_tipo_cabo, col_df_blind_enterrada]
convert_format_str_tipo_cabo_mt = {'2D': 'UNIPOLAR 2D', '13cm': 'UNIPOLAR 13cm', '20cm': 'UNIPOLAR 20cm', 'Just': 'UNIPOLAR JUST', 'Trif': 'UNIPOLAR TRIP', 'Trip': 'TRIPOLAR'}

col_for_index_df_export_mt = {col_df_circuito: 1, col_df_icc_cond: 2, col_df_icc_fase_terra: 3, col_df_tempo_icc_terra: 4,
                              col_df_tempo_icc_cond: 5, col_df_sec_blind: 6, col_df_ref: 7, col_df_f_temp: 8, col_df_f_agp: 9,
                              col_df_f_pot: 10, col_df_fp_partida: 11, col_df_resist_termica: 12, col_df_f_profund: 13,
                              col_df_resistencia: 14, col_df_reatancia: 15, col_df_sec_cabo: 16, col_df_quant: 17,
                              col_df_temperatura: 18, col_df_corrente_cabo: 19, col_df_material_cabo: 20, col_df_material_cobertura: 21,
                              col_df_queda_tensao: 22, col_df_queda_tensao_partida: 23, col_df_queda_tensao_calc: 24,
                              col_df_queda_tensao_partida_calc: 25, col_df_tensao_carga: 26, col_df_potencia_carga: 27,
                              col_df_corrente_nominal: 28, col_df_motor: 29, col_df_tipo_partida: 30, col_df_tipo_cabo: 31,
                              col_df_blind_enterrada: 32}
line_start_export_mt = 8
# fim exportação calculos mt

# exportação calculos bt
dir_template_export_calcs_bt = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'calc_cabos', 'template_export_bt.xlsx')

col_df_bt_circuito = col_df_circuito
col_df_bt_nome_disp_prot = 'name_disp_prot'
col_df_bt_in = 'in'
col_df_bt_temp_disp_prot = 'temp_disp_prot'
col_df_bt_icc_limitada = 'icc_limitada'
col_df_bt_i_regulada = 'i_regulada'
col_df_bt_ref = col_df_ref
col_df_bt_f_temp = col_df_f_temp
col_df_bt_f_agp = col_df_f_agp
col_df_bt_fp = col_df_f_pot
col_df_bt_fp_partida = col_df_fp_partida
col_df_bt_resistencia = col_df_resistencia
col_df_bt_reatancia = col_df_reatancia
col_df_bt_sec_cabo = col_df_sec_cabo
col_df_bt_quant = col_df_quant
col_df_bt_temperatura = col_df_temperatura
col_df_bt_corrente_cabo = col_df_corrente_cabo
col_df_bt_material = col_df_material_cabo
col_df_bt_corrente_curto = 'corrente_curto'
col_df_bt_queda_tensao = col_df_queda_tensao
col_df_bt_queda_tensao_partida = col_df_queda_tensao_partida
col_df_bt_queda_tensao_calc = col_df_queda_tensao_calc
col_df_bt_queda_tensao_partida_calc = col_df_queda_tensao_partida_calc
col_df_bt_tensao_carga = col_df_tensao_carga
col_df_bt_corrente_nominal = col_df_corrente_nominal
col_df_bt_motor = col_df_motor
col_df_bt_tipo_partida = col_df_tipo_partida
col_df_bt_sistema = 'sistema'
col_df_bt_tipo_cabo = col_df_tipo_cabo
col_df_bt_distancia_unipolar = 'dist_unipolar'
col_df_bt_circuito_deseq = 'circuito_deseq'
col_df_bt_sobrecarga = 'sobrecarga'
col_df_bt_cc = 'cc'

list_all_cols_export_bt = [col_df_bt_circuito, col_df_bt_nome_disp_prot, col_df_bt_in, col_df_bt_temp_disp_prot, col_df_bt_icc_limitada,
                           col_df_bt_i_regulada, col_df_bt_ref, col_df_bt_f_temp, col_df_bt_f_agp, col_df_bt_fp, col_df_bt_fp_partida,
                           col_df_bt_resistencia, col_df_bt_reatancia, col_df_bt_sec_cabo, col_df_bt_quant, col_df_bt_temperatura,
                           col_df_bt_corrente_cabo, col_df_bt_material, col_df_bt_corrente_curto, col_df_bt_queda_tensao,
                           col_df_bt_queda_tensao_partida, col_df_bt_queda_tensao_calc, col_df_bt_queda_tensao_partida_calc,
                           col_df_bt_tensao_carga, col_df_bt_corrente_nominal, col_df_bt_motor, col_df_bt_tipo_partida,
                           col_df_bt_sistema, col_df_bt_tipo_cabo, col_df_bt_distancia_unipolar, col_df_bt_circuito_deseq,
                           col_df_bt_sobrecarga, col_df_bt_cc]

col_for_index_df_export_bt = {col_df_bt_circuito: 1, col_df_bt_nome_disp_prot: 2, col_df_bt_in: 3, col_df_bt_temp_disp_prot: 4,
                              col_df_bt_icc_limitada: 5, col_df_bt_i_regulada: 6, col_df_bt_ref: 7, col_df_bt_f_temp: 8,
                              col_df_bt_f_agp: 9, col_df_bt_fp: 10, col_df_bt_fp_partida: 11, col_df_bt_resistencia: 12,
                              col_df_bt_reatancia: 13, col_df_bt_sec_cabo: 14, col_df_bt_quant: 15, col_df_bt_temperatura: 16,
                              col_df_bt_corrente_cabo: 17, col_df_bt_material: 18, col_df_bt_corrente_curto: 19, col_df_bt_queda_tensao: 20,
                              col_df_bt_queda_tensao_partida: 21, col_df_bt_queda_tensao_calc: 22, col_df_bt_queda_tensao_partida_calc: 23,
                              col_df_bt_tensao_carga: 24, col_df_bt_corrente_nominal: 25, col_df_bt_motor: 26,
                              col_df_bt_tipo_partida: 27, col_df_bt_sistema: 28, col_df_bt_tipo_cabo: 29, col_df_bt_distancia_unipolar: 30,
                              col_df_bt_circuito_deseq: 31, col_df_bt_sobrecarga: 32, col_df_bt_cc: 33}

criterio_conducao_corrente = 'Condução de Corrente'
criterio_queda_tensao = 'Queda de Tensão'
criterio_sobre_carga = 'Sobrecarga'
criterio_queda_tensao_partida = 'Queda de Tensão na partida'
criterio_curto_circuito = 'Curto Circuito'
criterio_curto_circuito_blindagem = 'Curto Circuito blindagem'

