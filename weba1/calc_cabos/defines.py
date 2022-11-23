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
dir_template_export_calcs_bt = os.path.join('\\'.join(BASE_DIR.split('\\')[:-1]), 'templates', 'calc_cabos', 'teste_new_export.xlsx')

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

# unidades de medida utilizadas na exportação de BT e MT
unit_mm2 = 'mm²'
unit_volts = 'V'
unit_a = 'A'
unit_m = 'm'
unit_celsius = '°C'
unit_percent = '%'
unit_ka = 'kA'
unit_seconds = 's'
unit_ohm_per_km = 'Ω/km'
unit_sim_nao = 'S/N'
unit_kv = 'kV'

# Variaveis utilizadas na exportação de BT
desc_circuito_export_bt = 'Circuito'
desc_os_export_bt = 'OS'
desc_area_export_bt = 'Área'
desc_modo_instal_export_bt = 'Modo de instalação'
desc_sistema_export_bt = 'Sistema'
desc_cabo_export_bt = 'Cabo'
desc_conformacao_export_bt = 'Conformação dos cabos'
desc_comprimento_export_bt = 'Comprimento'
desc_tipo_cabo_export_bt = 'Tipo cabo'
desc_temperatura_export_bt = 'Temperatura'
desc_tensao_export_bt = 'Tensão Nominal'
desc_corrente_export_bt = 'Corrente'
desc_corrente_partida_export_bt = 'Corrente Partida'
desc_fator_agp_export_bt = 'Fator de agrupamento'
desc_cc_export_bt = 'Curto-Circuito'
desc_cc_limitada_export_bt = 'Corrente de curto limitada'
desc_tempo_disp_prot_export_bt = 'Tempo Atuação Disp.proteção'
desc_queda_tensao_export_bt = 'Queda de tensão em regime'
desc_queda_tensao_partida_export_bt = 'Queda de tensão na partida'
desc_dist_unipolar_export_bt = 'Distancia Unipolar'
desc_tipo_carga_export_bt = 'Tipo da carga'
desc_sec_min_export_bt = 'Seção mínima'
desc_sec_max_export_bt = 'Seção máxima'
desc_num_cond_export_bt = 'Número de condutores por fase'
desc_harmonicos_export_bt = 'Harmonicos'
desc_fp_nominal_export_bt = 'Fator Potência nominal'
desc_fp_partida_export_bt = 'Fator Potência partida'
desc_material_export_bt = 'Material do Condutor'
desc_dp_export_bt = 'Dispositivo de proteção'
desc_circuito_deseq_export_bt = 'Circuito Desequilibrado'
desc_corrente_dp_export_bt = 'Corrente Nominal Disp. Proteção'
desc_tipo_partida_export_bt = 'Tipo de Partida'
desc_corrente_regulada_export_bt = 'Corrente Regulada Disp.Proteção'
desc_not_sobrecarga_export_bt = 'Desconsiderar Sobrecarga'
desc_not_cc_export_bt = 'Desconsiderar Curto-Circuito'
desc_queda_tensao_pt_calc_export_bt = 'Queda de tensão na partida calculada'
desc_fp_calc_export_bt = 'Fator Potência nominal calculada'
desc_fp_pt_calc_export_bt = 'Fator Potência partida calculada'
desc_sec_calc_export_bt = 'Seção Calculada'
desc_criterio_export_bt = 'Critério'
desc_num_cond_calc_export_bt = 'Número de condutores por fase calculada'
desc_diam_min_export_bt = 'Seção calculada para suportabilidade ao C.C'
desc_f_correcao_agp_export_bt = 'Fator de correção de agrupamento'
desc_f_correcao_temp_export_bt = 'Fator de correção de temperatura'
desc_resistencia_export_bt = 'Resistência em CA de cada condutor'
desc_reatancia_export_bt = 'Reatância indutiva de cada condutor'
desc_queda_tensao_calc_export_bt = 'Queda de tensão em regime calculada'
desc_ikmin_export_bt = 'Ikmin'
desc_capacidade_corrente_export_bt = 'Capacidade de condução de corrente'
desc_sec_neutro_export_bt = 'Seção nominal do condutor neutro'
desc_sec_terra_export_bt = 'Seção nominal do condutor de proteção'
desc_preco_export_bt = 'Preço'

measurement_units_bt = {desc_sec_min_export_bt: unit_mm2,
                        desc_sec_max_export_bt: unit_mm2,
                        desc_sec_neutro_export_bt: unit_mm2,
                        desc_sec_terra_export_bt: unit_mm2,
                        desc_diam_min_export_bt: unit_mm2,
                        desc_sec_calc_export_bt: unit_mm2,
                        desc_tensao_export_bt: unit_volts,
                        desc_corrente_export_bt: unit_a,
                        desc_corrente_partida_export_bt: unit_a,
                        desc_corrente_regulada_export_bt: unit_a,
                        desc_corrente_dp_export_bt: unit_a,
                        desc_capacidade_corrente_export_bt: unit_a,
                        desc_comprimento_export_bt: unit_m,
                        desc_temperatura_export_bt: unit_celsius,
                        desc_harmonicos_export_bt: unit_percent,
                        desc_queda_tensao_export_bt: unit_percent,
                        desc_queda_tensao_partida_export_bt: unit_percent,
                        desc_queda_tensao_pt_calc_export_bt: unit_percent,
                        desc_queda_tensao_calc_export_bt: unit_percent,
                        desc_cc_export_bt: unit_ka,
                        desc_cc_limitada_export_bt: unit_ka,
                        desc_tempo_disp_prot_export_bt: unit_seconds,
                        desc_resistencia_export_bt: unit_ohm_per_km,
                        desc_reatancia_export_bt: unit_ohm_per_km,
                        desc_not_sobrecarga_export_bt: unit_sim_nao,
                        desc_not_cc_export_bt: unit_sim_nao,
                        desc_circuito_deseq_export_bt: unit_sim_nao}

map_fields_with_desc_export_bt = {desc_circuito_export_bt: 'tb_ce_resumo_circuito',
                                  desc_os_export_bt: 'tb_ce_resumo_os',
                                  desc_area_export_bt: 'tb_ce_resumo_area',
                                  desc_modo_instal_export_bt: 'tb_ce_resumo_modo_instal',
                                  desc_sistema_export_bt: 'tb_ce_resumo_sistema',
                                  desc_cabo_export_bt: 'tb_ce_resumo_cabo',
                                  desc_conformacao_export_bt: 'tb_ce_resumo_conformacao',
                                  desc_comprimento_export_bt: 'tb_ce_resumo_comprimento',
                                  desc_tipo_cabo_export_bt: 'tb_ce_resumo_tipo_cabo',
                                  desc_temperatura_export_bt: 'tb_ce_resumo_temperatura',
                                  desc_tensao_export_bt: 'tb_ce_resumo_tensao',
                                  desc_corrente_export_bt: 'tb_ce_resumo_corrente',
                                  desc_corrente_partida_export_bt: 'tb_ce_resumo_corrente_partida',
                                  desc_fator_agp_export_bt: 'tb_ce_resumo_fator_agp',
                                  desc_cc_export_bt: 'tb_ce_resumo_corrente_cc',
                                  desc_cc_limitada_export_bt: 'tb_ce_resumo_corrente_cc_limitada',
                                  desc_tempo_disp_prot_export_bt: 'tb_ce_resumo_tempo_disp_prot',
                                  desc_queda_tensao_export_bt: 'tb_ce_resumo_queda_tensao',
                                  desc_queda_tensao_partida_export_bt: 'tb_ce_resumo_queda_tensao_partida',
                                  desc_dist_unipolar_export_bt: 'tb_ce_resumo_espacamento',
                                  desc_tipo_carga_export_bt: 'tb_ce_resumo_tipo_carga',
                                  desc_sec_min_export_bt: 'tb_ce_resumo_secao_minima',
                                  desc_sec_max_export_bt: 'tb_ce_resumo_secao_maxima',
                                  desc_num_cond_export_bt: 'tb_ce_resumo_numero_condutores_imposto',
                                  desc_harmonicos_export_bt: 'tb_ce_resumo_harmonicos',
                                  desc_fp_nominal_export_bt: 'tb_ce_resumo_fator_potencia',
                                  desc_fp_partida_export_bt: 'tb_ce_resumo_fp_partida',
                                  desc_material_export_bt: 'tb_ce_resumo_material_condutor',
                                  desc_dp_export_bt: 'tb_ce_resumo_dispositivo_prot',
                                  desc_circuito_deseq_export_bt: 'tb_ce_resumo_circuito_deseq',
                                  desc_corrente_dp_export_bt: 'tb_ce_resumo_corrente_disp_prot',
                                  desc_tipo_partida_export_bt: 'tb_ce_resumo_tipo_partida',
                                  desc_corrente_regulada_export_bt: 'tb_ce_resumo_corrente_regulada',
                                  desc_not_sobrecarga_export_bt: 'tb_ce_resumo_sobrecarga',
                                  desc_not_cc_export_bt: 'tb_ce_resumo_desc_cc',
                                  desc_queda_tensao_pt_calc_export_bt: 'tb_ce_resumo_queda_tensao_partida_calc',
                                  desc_fp_calc_export_bt: 'tb_ce_resumo_fp_calc',
                                  desc_fp_pt_calc_export_bt: 'tb_ce_resumo_fp_partida_calc',
                                  desc_sec_calc_export_bt: 'tb_ce_resumo_secao_calc',
                                  desc_criterio_export_bt: 'tb_ce_resumo_criterio',
                                  desc_num_cond_calc_export_bt: 'tb_ce_resumo_numero_cond_calc',
                                  desc_diam_min_export_bt: 'tb_ce_resumo_diametro_min',
                                  desc_f_correcao_agp_export_bt: 'tb_ce_resumo_fator_corr_agp',
                                  desc_f_correcao_temp_export_bt: 'tb_ce_resumo_fafor_corr_temp',
                                  desc_resistencia_export_bt: 'tb_ce_resumo_resistencia',
                                  desc_reatancia_export_bt: 'tb_ce_resumo_reatancia',
                                  desc_queda_tensao_calc_export_bt: 'tb_ce_resumo_queda_tensao_calc',
                                  desc_ikmin_export_bt: 'tb_ce_resumo_ikmin',
                                  desc_capacidade_corrente_export_bt: 'tb_ce_resumo_capacidade_corrente',
                                  desc_sec_neutro_export_bt: 'tb_ce_resumo_sec_neutro',
                                  desc_sec_terra_export_bt: 'tb_ce_resumo_sec_terra',
                                  desc_preco_export_bt: 'tb_ce_resumo_preco'}

colums_dados_entrada_bt = [desc_circuito_export_bt, desc_os_export_bt, desc_area_export_bt, desc_modo_instal_export_bt,
                           desc_sistema_export_bt, desc_cabo_export_bt, desc_conformacao_export_bt, desc_comprimento_export_bt,
                           desc_tipo_cabo_export_bt, desc_temperatura_export_bt, desc_tensao_export_bt, desc_corrente_export_bt,
                           desc_corrente_partida_export_bt, desc_fator_agp_export_bt, desc_cc_export_bt, desc_cc_limitada_export_bt,
                           desc_tempo_disp_prot_export_bt, desc_queda_tensao_export_bt, desc_queda_tensao_partida_export_bt,
                           desc_dist_unipolar_export_bt, desc_tipo_carga_export_bt, desc_sec_min_export_bt, desc_sec_max_export_bt,
                           desc_num_cond_export_bt, desc_harmonicos_export_bt, desc_fp_nominal_export_bt, desc_fp_partida_export_bt,
                           desc_material_export_bt, desc_dp_export_bt, desc_corrente_dp_export_bt, desc_tipo_partida_export_bt,
                           desc_corrente_regulada_export_bt]

columns_consideracoes_bt = [desc_circuito_deseq_export_bt, desc_not_sobrecarga_export_bt, desc_not_cc_export_bt]

columns_dados_saida_bt = [desc_queda_tensao_pt_calc_export_bt, desc_fp_calc_export_bt, desc_fp_pt_calc_export_bt,
                          desc_sec_calc_export_bt, desc_criterio_export_bt, desc_num_cond_calc_export_bt, desc_diam_min_export_bt,
                          desc_f_correcao_agp_export_bt, desc_f_correcao_temp_export_bt, desc_resistencia_export_bt,
                          desc_reatancia_export_bt, desc_queda_tensao_calc_export_bt, desc_ikmin_export_bt, desc_capacidade_corrente_export_bt,
                          desc_sec_neutro_export_bt, desc_sec_terra_export_bt, desc_preco_export_bt]

# Fim variaveis utilizadas na exportação de BT

row_header_categories_bt = 4
row_header_columns_bt = 5
row_start_datas_bt = 7

# Variaveis utilizadas na exportação de MT
desc_circuito_export_mt = desc_circuito_export_bt
desc_os_export_mt = desc_os_export_bt
desc_area_export_mt = desc_area_export_bt
desc_tipo_carga_export_mt = desc_tipo_carga_export_bt
desc_modo_instal_export_mt = desc_modo_instal_export_bt
desc_tensao_service_export_mt = 'Tensão de serviço'
desc_class_tensao_export_mt = 'Classe de tensão'
desc_cabo_export_mt = desc_cabo_export_bt
desc_temperatura_export_mt = desc_temperatura_export_bt
desc_material_export_mt = 'Material Cabo'
desc_comprimento_export_mt = desc_comprimento_export_bt
desc_queda_tensao_export_mt = 'Queda tensão máxima em regime'
desc_corrente_export_mt = 'Corrente de projeto'
desc_fp_nominal_export_mt = 'Fator de potencia em regime'
desc_queda_tensao_partida_export_mt = 'Queda tensão máxima na partida'
desc_corrente_partida_export_mt = desc_corrente_partida_export_bt
desc_fp_partida_export_mt = 'Fator de potencia de partida'
desc_icc_export_mt = 'Icc nos condutores'
desc_tempo_icc_export_mt = 'Tempo de Icc nos condutores'
desc_blind_aterrada_export_mt = 'Blindagem aterrada nas duas extremidades'
desc_icc_terra_export_mt = 'Icc Fase-Terra'
desc_tempo_icc_terra_export_mt = 'Tempo Icc Fase-Terra'
desc_sec_min_export_mt = 'Seção mínima do condutor'
desc_sec_max_export_mt = 'Seção máxima do condutor'
desc_fator_agp_export_mt = desc_fator_agp_export_bt
desc_fator_profund_export_mt = 'Fator de correção de profundidade'
desc_fator_term_export_mt = 'Fator Resist. Termica'
desc_blindagem_export_mt = 'Material da cobertura'
desc_ref_export_mt = 'Ref'
desc_tipo_cabo_export_mt = desc_tipo_cabo_export_bt
desc_tipo_partida_export_mt = desc_tipo_partida_export_bt
desc_exp_cabo_export_mt = 'Exposição do cabo'
desc_num_cond_export_mt = desc_num_cond_export_bt
desc_sec_calc_export_mt = desc_sec_calc_export_bt
desc_num_cond_calc_export_mt = desc_num_cond_calc_export_bt
desc_queda_tensao_calc_export_mt = 'Queda tensão máxima em regime calculada'
desc_queda_tensao_partida_calc_export_mt = 'Queda tensão máxima na partida calculada'
desc_corrente_calc_export_mt = 'Corrente calculada'
desc_criterio_export_mt = desc_criterio_export_bt
desc_resistencia_export_mt = 'Resistência Máxima em Corrente Alternada'
desc_reatancia_export_mt = 'Reatância Máxima em Corrente Alternada'
desc_sec_blind_export_mt = 'Seção da blindagem do cabo'
desc_preco_export_mt = desc_preco_export_bt

map_fields_with_desc_export_mt = {desc_circuito_export_mt: 'tb_ce_resumo_mt_circuito',
                                  desc_os_export_mt: 'tb_ce_resumo_mt_os',
                                  desc_area_export_mt: 'tb_ce_resumo_mt_area',
                                  desc_tipo_carga_export_mt: 'tb_ce_resumo_mt_tipo_carga',
                                  desc_modo_instal_export_mt: 'tb_ce_resumo_mt_modo_instal',
                                  desc_tensao_service_export_mt: 'tb_ce_resumo_mt_tensao',
                                  desc_class_tensao_export_mt: 'tb_ce_resumo_mt_class_isol',
                                  desc_cabo_export_mt: 'tb_ce_resumo_mt_cabo',
                                  desc_temperatura_export_mt: 'tb_ce_resumo_mt_temperatura',
                                  desc_material_export_mt: 'tb_ce_resumo_mt_material',
                                  desc_comprimento_export_mt: 'tb_ce_resumo_mt_comprimento',
                                  desc_queda_tensao_export_mt: 'tb_ce_resumo_mt_queda_tensao',
                                  desc_corrente_export_mt: 'tb_ce_resumo_mt_corrente',
                                  desc_fp_nominal_export_mt: 'tb_ce_resumo_mt_fp',
                                  desc_queda_tensao_partida_export_mt: 'tb_ce_resumo_mt_queda_tensao_partida',
                                  desc_corrente_partida_export_mt: 'tb_ce_resumo_mt_corrente_partida',
                                  desc_fp_partida_export_mt: 'tb_ce_resumo_mt_fp_partida',
                                  desc_icc_export_mt: 'tb_ce_resumo_mt_corrente_cc',
                                  desc_tempo_icc_export_mt: 'tb_ce_resumo_mt_tempo_atuacao',
                                  desc_blind_aterrada_export_mt: 'tb_ce_resumo_mt_blind_aterrada',
                                  desc_icc_terra_export_mt: 'tb_ce_resumo_mt_icc_terra',
                                  desc_tempo_icc_terra_export_mt: 'tb_ce_resumo_mt_tempo_icc_terra',
                                  desc_sec_min_export_mt: 'tb_ce_resume_mt_sec_min',
                                  desc_sec_max_export_mt: 'tb_ce_resumo_mt_sec_max',
                                  desc_fator_agp_export_mt: 'tb_ce_resumo_mt_fator_agp',
                                  desc_fator_profund_export_mt: 'tb_ce_resumo_mt_fator_terra_profund',
                                  desc_fator_term_export_mt: 'tb_ce_resumo_mt_fator_terra_resist',
                                  desc_blindagem_export_mt: 'tb_ce_resumo_mt_blindagem',
                                  desc_ref_export_mt: 'tb_ce_resumo_mt_ref',
                                  desc_tipo_cabo_export_mt: 'tb_ce_resumo_mt_tipo_cabo',
                                  desc_tipo_partida_export_mt: 'tb_ce_resumo_mt_tipo_partida',
                                  desc_exp_cabo_export_mt: 'tb_ce_resumo_mt_ambiente_cabo',
                                  desc_num_cond_export_mt: 'tb_ce_resumo_mt_num_cond_imposto',
                                  desc_sec_calc_export_mt: 'tb_ce_resumo_mt_secao_calc',
                                  desc_num_cond_calc_export_mt: 'tb_ce_resumo_mt_nume_cond_calc',
                                  desc_queda_tensao_calc_export_mt: 'tb_ce_resumo_mt_queda_tensao_calc',
                                  desc_queda_tensao_partida_calc_export_mt: 'tb_ce_resumo_mt_queda_tensao_partida_calc',
                                  desc_corrente_calc_export_mt: 'tb_ce_resumo_mt_corrente_calc',
                                  desc_criterio_export_mt: 'tb_ce_resumo_mt_criterio',
                                  desc_resistencia_export_mt: 'tb_ce_resumo_mt_resistencia',
                                  desc_reatancia_export_mt: 'tb_ce_resumo_mt_reatancia',
                                  desc_sec_blind_export_mt: 'tb_ce_resumo_mt_secao_blindagem',
                                  desc_preco_export_mt: 'tb_ce_resumo_mt_preco'}

measurement_units_mt = {desc_sec_min_export_mt: unit_mm2,
                        desc_sec_max_export_mt: unit_mm2,
                        desc_sec_calc_export_mt: unit_mm2,
                        desc_tensao_service_export_mt: unit_kv,
                        desc_temperatura_export_mt: unit_celsius,
                        desc_comprimento_export_mt: unit_m,
                        desc_queda_tensao_export_mt: unit_percent,
                        desc_corrente_export_mt: unit_a,
                        desc_queda_tensao_partida_export_mt: unit_percent,
                        desc_corrente_partida_export_mt: unit_a,
                        desc_icc_export_mt: unit_ka,
                        desc_tempo_icc_export_mt: unit_seconds,
                        desc_blind_aterrada_export_mt: unit_sim_nao,
                        desc_icc_terra_export_mt: unit_ka,
                        desc_tempo_icc_terra_export_mt: unit_seconds,
                        desc_queda_tensao_calc_export_mt: unit_percent,
                        desc_queda_tensao_partida_calc_export_mt: unit_percent,
                        desc_corrente_calc_export_mt: unit_a,
                        desc_resistencia_export_mt: unit_ohm_per_km,
                        desc_reatancia_export_mt: unit_ohm_per_km,
                        desc_sec_blind_export_mt: unit_mm2}

colums_dados_entrada_mt = [desc_circuito_export_mt, desc_os_export_mt, desc_area_export_mt, desc_tipo_carga_export_mt,
                           desc_modo_instal_export_mt, desc_tensao_service_export_mt, desc_class_tensao_export_mt,
                           desc_cabo_export_mt, desc_temperatura_export_mt, desc_material_export_mt, desc_comprimento_export_mt,
                           desc_queda_tensao_export_mt, desc_corrente_export_mt, desc_fp_nominal_export_mt, desc_queda_tensao_partida_export_mt,
                           desc_corrente_partida_export_mt, desc_fp_partida_export_mt, desc_icc_export_mt, desc_tempo_icc_export_mt,
                           desc_icc_terra_export_mt, desc_tempo_icc_terra_export_mt, desc_sec_min_export_mt, desc_sec_max_export_mt,
                           desc_fator_agp_export_mt, desc_fator_profund_export_mt, desc_fator_term_export_mt, desc_blindagem_export_mt,
                           desc_ref_export_mt, desc_tipo_cabo_export_mt, desc_tipo_partida_export_mt, desc_exp_cabo_export_mt,
                           desc_num_cond_export_mt]

columns_consideracoes_mt = [desc_blind_aterrada_export_mt]

columns_dados_saida_mt = [desc_sec_calc_export_mt, desc_num_cond_calc_export_mt, desc_queda_tensao_calc_export_mt, desc_queda_tensao_partida_calc_export_mt,
                          desc_corrente_calc_export_mt, desc_criterio_export_mt, desc_resistencia_export_mt, desc_reatancia_export_mt,
                          desc_sec_blind_export_mt, desc_preco_export_mt]