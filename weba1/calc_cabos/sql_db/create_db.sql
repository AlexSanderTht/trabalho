create DATABASE if NOT EXISTS  db_calc_cabos;
use db_calc_cabos;


CREATE TABLE IF NOT EXISTS tb_secao_nominal_cabos(
    tb_sec_nc_id INT NOT NULL AUTO_INCREMENT,
    tb_sec_nc_mm2 FLOAT NOT NULL,
    PRIMARY KEY(tb_sec_nc_id),
    unique key(tb_sec_nc_mm2)
);


CREATE TABLE IF NOT EXISTS tb_modo_instalacao_bt(
    tb_modo_inst_bt_id INT NOT NULL AUTO_INCREMENT,
    tb_modo_inst_bt_nome VARCHAR(255) not null,
    tb_modo_inst_bt_ref_isol ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G'),
    tb_modo_inst_bt_ref_unipol ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G'),
    tb_modo_inst_bt_ref_multipol ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G'),
    tb_modo_inst_bt_path_imagem VARCHAR(255) NOT NULL,
    tb_modo_inst_bt_path_desc_text TEXT NOT NULL,
    tb_modo_inst_bt_metodo_instalacao varchar(20) NOT NULL,
    tb_modo_inst_bt_enterrado TINYINT NOT NULL,
    PRIMARY KEY(tb_modo_inst_bt_id),
    unique key(tb_modo_inst_bt_nome)
);


create table if not exists tb_fator_correcao_temperatura(
    tb_fat_cort_id INT NOT NULL AUTO_INCREMENT,
    tb_fat_cort_material_isol VARCHAR(50) NOT NULL,
    tb_fat_cort_temperatura int NOT NULL,
    tb_fat_cort_fator float NOT NULL,
    tb_fat_cort_ambiente ENUM('SOLO', 'AMBIENTE'),
    PRIMARY KEY(tb_fat_cort_id),
    unique key(tb_fat_cort_material_isol, tb_fat_cort_temperatura, tb_fat_cort_ambiente)
);


CREATE TABLE IF NOT EXISTS tb_tipo_cabos_bt(
    tb_tpc_bt_id INT NOT NULL AUTO_INCREMENT,
    tb_tpc_bt_nome_cabo VARCHAR(100),
    tb_tpc_bt_isol_mim FLOAT NOT NULL,
    tb_tpc_bt_isol_max float not null,
    tb_tpc_bt_material_isol VARCHAR(50),
    tb_tpc_bt_material_externo VARCHAR(50),
    tb_tpc_bt_temp_max_continuo FLOAT,
    tb_tpc_bt_temp_max_sobrecarga FLOAT,
    tb_tpc_bt_temp_max_curto FLOAT,
    tb_tpc_bt_max_curto_espec FLOAT,
    tb_tpc_bt_numero_condutores INT,
    PRIMARY KEY(tb_tpc_bt_id),
    unique key(tb_tpc_bt_nome_cabo)
);


CREATE TABLE IF NOT EXISTS tb_tipo_cabos_bt_conjunto(
    tb_tpc_conj_id INT NOT NULL AUTO_INCREMENT,
    tb_tpc_conj_id_tpc INT NOT NULL,
    tb_tpc_conj_numero_conjunto INT NOT NULL,
    PRIMARY KEY(tb_tpc_conj_id),
    unique key(tb_tpc_conj_id_tpc, tb_tpc_conj_numero_conjunto),
    foreign key(tb_tpc_conj_id_tpc) references tb_tipo_cabos_bt(tb_tpc_bt_id)
);


CREATE TABLE IF NOT EXISTS tb_sistema_ligacao(
    tb_sis_lig_id INT NOT NULL AUTO_INCREMENT,
    tb_sis_lig_tipo VARCHAR(50) not null,
    tb_sis_lig_num_comdu_carreg INT not null,
    tb_sis_lig_modo ENUM('MONOFASICO', 'BIFASICO', 'TRIFASICO', 'CONTINUO') not null,
    tb_sis_lig_show_motor tinyint not null,
    tb_sis_lig_show_ali tinyint not null,
    PRIMARY KEY(tb_sis_lig_id),
    unique key(tb_sis_lig_tipo)
);

create table if not exists tb_espacamento_cabos(
    tb_espa_ca_id int not null auto_increment,
    tb_espa_ca_distancia varchar(100) NOT NULL,
    primary key (tb_espa_ca_id),
    unique key(tb_espa_ca_distancia)
);


create table if not exists tb_conformacao_cabos_unipolar(
    tb_con_ca_uni_id int not null auto_increment,
    tb_con_ca_uni_nome varchar(100) not null,
    tb_con_ca_uni_desc varchar(300) not null,
    primary key (tb_con_ca_uni_id),
    unique key(tb_con_ca_uni_nome)
);

CREATE TABLE IF NOT EXISTS tb_resistencias_cabos(
    tb_reca_id INT NOT NULL AUTO_INCREMENT,
    tb_reca_id_tpc_bt INT,
    tb_reca_id_sec_nc INT not null,
    tb_reca_resistencia FLOAT not null,
    tb_reca_reatancia FLOAT not null,
    tb_reca_tipo ENUM('UNIPOLAR', 'MULTIPOLAR') NOT NULL,
    tb_reca_num_condu_carregados INT NOT NULL,
    tb_reca_id_con_ca_uni INT,
    tb_reca_id_espa_ca int,
    tb_reca_tipo_condu ENUM('COBRE', 'ALUMINIO') not null ,
    PRIMARY KEY(tb_reca_id),
    unique key(tb_reca_id_tpc_bt, tb_reca_id_sec_nc,
               tb_reca_tipo, tb_reca_num_condu_carregados,
               tb_reca_tipo_condu, tb_reca_id_espa_ca, tb_reca_id_con_ca_uni),
    foreign key(tb_reca_id_sec_nc) references tb_secao_nominal_cabos(tb_sec_nc_id) on cascade delete,
    foreign key(tb_reca_id_tpc_bt) references tb_tipo_cabos_bt(tb_tpc_bt_id),
    foreign key(tb_reca_id_con_ca_uni) references tb_conformacao_cabos_unipolar(tb_con_ca_uni_id),
    foreign key (tb_reca_id_espa_ca) references tb_espacamento_cabos(tb_espa_ca_id)
);


CREATE TABLE IF NOT EXISTS tb_tipo_cabo_ligacao(
    tb_tcl_id INT NOT NULL AUTO_INCREMENT,
    tb_tcl_id_sis_lig INT NOT NULL,
    tb_tcl_tipo ENUM('UNIPOLAR', 'BIPOLAR', 'TRIPOLAR', 'TETRAPOLAR', 'PENTAPOLAR', 'TRIPOLAR+BL') NOT NULL,
    PRIMARY KEY(tb_tcl_id),
    unique key( tb_tcl_id_sis_lig, tb_tcl_tipo),
    FOREIGN KEY(tb_tcl_id_sis_lig) references tb_sistema_ligacao(tb_sis_lig_id)
);


create table if not exists tb_capacidade_condu_corrente(
    tb_cap_con_c_id int not null auto_increment,
    tb_cap_con_c_id_sec_nc int not null,
    tb_cap_con_c_corrente FLOAT not null,
    tb_cap_con_c_numero_conjunto INT not null,
    tb_cap_con_c_numero_condutores_carr INT not null,
    tb_cap_con_c_ref ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G') not null,
    tb_cap_con_c_tipo_condu ENUM('COBRE', 'ALUMINIO') NOT NULL,
    tb_cap_con_c_id_con_ca_uni INT,
    primary key (tb_cap_con_c_id),
    unique key(tb_cap_con_c_id_sec_nc, tb_cap_con_c_tipo_condu, tb_cap_con_c_numero_conjunto, tb_cap_con_c_numero_condutores_carr, tb_cap_con_c_ref, tb_cap_con_c_id_con_ca_uni),
    foreign key(tb_cap_con_c_id_sec_nc) references tb_secao_nominal_cabos(tb_sec_nc_id),
    foreign key (tb_cap_con_c_id_con_ca_uni) references tb_conformacao_cabos_unipolar(tb_con_ca_uni_id)
);

create table if not exists tb_fator_k(
  tb_fatk_id int not null auto_increment,
  tb_fatk_temp_ini float not null,
  tb_fatk_temp_fim float not null,
  tb_fatk_fator_maior_300_mm float not null,
  tb_fatk_fator_menor_300_mm float not null,
  tb_fatk_tipo_condutor ENUM('COBRE', 'ALUMINIO') NOT NULL,
  tb_fatk_isolacao enum('PVC', 'XLPE', 'LSHF/A', 'HEPR') not null,
  primary key(tb_fatk_id),
  unique key(tb_fatk_tipo_condutor, tb_fatk_isolacao)
);

create table if not exists tb_memorial_calculo(
    tb_mem_calc_id int not null auto_increment,
    tb_mem_calc_path_file varchar(1024),
    primary key(tb_mem_calc_id)
);

CREATE TABLE IF NOT EXISTS tb_numeros_circuitos(
    tb_num_circuitos_id INT AUTO_INCREMENT,
    tb_num_circuitos_start INT NOT NULL,
    tb_num_circuitos_fim INT,
    PRIMARY KEY(tb_num_circuitos_id),
    UNIQUE KEY(tb_num_circuitos_start, tb_num_circuitos_fim)
);

CREATE TABLE IF NOT EXISTS tb_fator_agrup_ref(
	tb_f_agrup_ref_id INT AUTO_INCREMENT,
	tb_f_agrup_ref_num INT NOT NULL,
	tb_f_agrup_ref_desc varchar(300) not null,
	PRIMARY KEY(tb_f_agrup_ref_id),
	UNIQUE KEY(tb_f_agrup_ref_num)
);

CREATE TABLE IF NOT EXISTS tb_fator_agrup(
	tb_f_agrup_id INT AUTO_INCREMENT,
	tb_f_agrup_id_ref INT NOT NULL,
	tb_f_agrup_id_num_cir INT NOT NULL,
	tb_f_agrup_value FLOAT NOT NULL,
	PRIMARY KEY(tb_f_agrup_id),
	FOREIGN KEY(tb_f_agrup_id_ref) REFERENCES tb_fator_agrup_ref(tb_f_agrup_ref_id),
	FOREIGN KEY(tb_f_agrup_id_num_cir) REFERENCES tb_numeros_circuitos(tb_num_circuitos_id),
	UNIQUE KEY(tb_f_agrup_id_ref, tb_f_agrup_id_num_cir)
);

CREATE TABLE IF NOT EXISTS tb_fator_agrup_mi(
	tb_f_agrup_mi_id INT AUTO_INCREMENT,
	tb_f_agrup_mi_id_mi_bt INT NOT NULL,
	tb_f_agrup_mi_id_ref INT NOT NULL,
	PRIMARY KEY(tb_f_agrup_mi_id),
	FOREIGN KEY(tb_f_agrup_mi_id_mi_bt) REFERENCES tb_modo_instalacao_bt(tb_modo_inst_bt_id),
	FOREIGN KEY(tb_f_agrup_mi_id_ref) REFERENCES tb_fator_agrup_ref(tb_f_agrup_ref_id),
	UNIQUE KEY(tb_f_agrup_mi_id_mi_bt)
);

CREATE TABLE IF NOT EXISTS tb_calc_cabos_registro_entrada(
	tb_calc_re_id INT AUTO_INCREMENT,
	tb_calc_re_circuito varchar(255) not null,
	tb_calc_re_os VARCHAR(50),
	tb_calc_re_area VARCHAR(50),
	tb_calc_re_id_modo_inst INT NOT NULL,
	tb_calc_re_id_sistema INT NOT NULL,
	tb_calc_re_id_cabo INT NOT NULL,
	tb_calc_re_id_conformacao INT,
	tb_calc_re_comprimento FLOAT,
	tb_calc_re_id_tipo_cabo INT NOT NULL,
	tb_calc_re_id_temperatura INT NOT NULL,
	tb_calc_re_tensao FLOAT NOT NULL,
	tb_calc_re_corrente FLOAT NOT NULL,
	tb_calc_re_corrente_partida FLOAT,
	tb_calc_re_fator_agrup FLOAT NOT NULL,
	tb_calc_re_corrente_cc FLOAT,
	tb_calc_re_corrente_cc_limitada FLOAT,
	tb_calc_re_tempo_disp_protecao FLOAT,
	tb_calc_re_queda_tensao_origem FLOAT NOT NULL,
	tb_calc_re_queda_tensao_partida FLOAT,
	tb_calc_re_id_unipolar_espacamento INT,
	tb_calc_re_e_motor TINYINT NOT NULL,
	tb_calc_re_id_secao_minima int,
	tb_calc_re_id_secao_maxima int,
	tb_calc_re_numero_condutor FLOAT,
	tb_calc_re_harmonico FLOAT,
	tb_calc_re_fp FLOAT,
	tb_calc_re_fp_partida FLOAT,
	tb_calc_re_material_condutor VARCHAR(20) NOT NULL,
	tb_calc_re_disj VARCHAR(30),
	tb_calc_re_e_equilibrado TINYINT NOT NULL,
	tb_calc_re_corrente_disj FLOAT,
	tb_calc_re_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tb_calc_re_tipo_partida varchar(40),
    tb_calc_re_corrente_regulada_disp_prot float,
    tb_calc_re_tempo_livre tinyint,
    tb_calc_re_sobrecarga tinyint,
    tb_calc_re_check_cc tinyint,
	PRIMARY KEY(tb_calc_re_id),
	FOREIGN KEY(tb_calc_re_id_modo_inst) REFERENCES tb_modo_instalacao_bt(tb_modo_inst_bt_id),
	FOREIGN KEY(tb_calc_re_id_sistema) REFERENCES tb_sistema_ligacao(tb_sis_lig_id),
	FOREIGN KEY(tb_calc_re_id_cabo) REFERENCES tb_tipo_cabos_bt(tb_tpc_bt_id),
	FOREIGN KEY(tb_calc_re_id_conformacao) REFERENCES tb_conformacao_cabos_unipolar(tb_con_ca_uni_id),
	FOREIGN KEY(tb_calc_re_id_tipo_cabo) REFERENCES tb_tipo_cabo_ligacao(tb_tcl_id) on delete cascade ,
	FOREIGN KEY(tb_calc_re_id_temperatura) REFERENCES tb_fator_correcao_temperatura(tb_fat_cort_id),
	FOREIGN KEY(tb_calc_re_id_unipolar_espacamento) REFERENCES tb_espacamento_cabos(tb_espa_ca_id),
    FOREIGN KEY(tb_calc_re_id_secao_minima) REFERENCES tb_secao_nominal_cabos(tb_sec_nc_id),
    FOREIGN KEY(tb_calc_re_id_secao_maxima) REFERENCES tb_secao_nominal_cabos(tb_sec_nc_id)
);

CREATE TABLE if NOT EXISTS tb_calc_cabos_registro_saida(
	tb_calc_rs_id INT AUTO_INCREMENT,
	tb_calc_rs_id_re INT NOT NULL,
	tb_calc_rs_sec_nom_cond FLOAT,
	tb_calc_rs_sec_min_cond FLOAT,
	tb_calc_rs_sobrecarga VARCHAR(20),
	tb_calc_rs_queda_ten_partida FLOAT NOT NULL,
	tb_calc_rs_fator_pot_reg FLOAT NOT NULL,
	tb_calc_rs_fator_pot_circ_partida FLOAT NOT NULL,
	tb_calc_rs_sec_nom_cond_fase FLOAT NOT NULL,
	tb_calc_rs_crit_dimen VARCHAR(50) NOT NULL,
	tb_calc_rs_numero_cond_calc FLOAT NOT NULL,
	tb_calc_rs_capacidade_corrente FLOAT NOT NULL,
	tb_calc_rs_fator_correcao_agrup FLOAT NOT NULL,
	tb_calc_rs_fator_correcao_temp FLOAT NOT NULL,
	tb_calc_rs_resistencia_ca_cond FLOAT NOT NULL,
	tb_calc_rs_reatancia FLOAT NOT NULL,
	tb_calc_rs_queda_tensao_efetiva FLOAT NOT NULL,
	tb_calc_rs_ikmin FLOAT NOT NULL,
	tb_calc_rs_diam_min FLOAT NOT NULL,
	tb_calc_rs_secao_neutro FLOAT,
	tb_calc_rs_secao_terra FLOAT,
    tb_calc_rs_id_memorial_calc INT,
	PRIMARY KEY(tb_calc_rs_id),
	FOREIGN KEY(tb_calc_rs_id_re) REFERENCES tb_calc_cabos_registro_entrada(tb_calc_re_id) on delete cascade,
    FOREIGN KEY(tb_calc_rs_id_memorial_calc) REFERENCES tb_memorial_calculo(tb_mem_calc_id),
	UNIQUE KEY(tb_calc_rs_id_re)
);


CREATE TABLE if NOT EXISTS tb_projeto(
	tb_proj_id INT AUTO_INCREMENT,
	tb_proj_nome VARCHAR(100) NOT NULL,
	tb_proj_status ENUM('ATIVO', 'OFF') NOT NULL,
	PRIMARY KEY(tb_proj_id),
	UNIQUE KEY(tb_proj_nome)
);

CREATE TABLE if NOT EXISTS tb_projeto_logs(
	tb_proj_logs_id INT AUTO_INCREMENT,
	tb_proj_logs_id_proj INT NOT NULL,
	tb_proj_logs_data DATETIME NOT NULL,
	tb_proj_logs_acao ENUM('CRIADO', 'DESATIVADO', 'COPIADO'),
	tb_proj_logs_id_person INT NOT NULL,
	PRIMARY KEY(tb_proj_logs_id),
	FOREIGN KEY(tb_proj_logs_id_proj) REFERENCES tb_projeto(tb_proj_id)
);

CREATE TABLE if NOT EXISTS tb_calculos
(
    tb_calculos_id      INT auto_increment,
    tb_calculos_id_rs   INT not null,
    tb_calculos_id_proj INT not null,
    primary key (tb_calculos_id),
    foreign key (tb_calculos_id_rs) references tb_calc_cabos_registro_saida (tb_calc_rs_id) on delete cascade,
    foreign key (tb_calculos_id_proj) references tb_projeto (tb_proj_id) on delete cascade,
    unique key (tb_calculos_id_rs, tb_calculos_id_proj)
);

####################################################################################
CREATE TABLE if NOT EXISTS tb_tipo_cabos_mt(
	tb_tpc_mt_id INT AUTO_INCREMENT NOT NULL,
	tb_tpc_mt_nome_cabo VARCHAR(100) NOT NULL,
	tb_tpc_mt_material_isolacao VARCHAR(50) NOT NULL,
	tb_tpc_mt_temp_max_continuo FLOAT NOT NULL,
    tb_tpc_mt_temp_max_sobrecarga FLOAT NOT NULL,
    tb_tpc_mt_temp_max_curto FLOAT NOT NULL,
	PRIMARY KEY(tb_tpc_mt_id),
	UNIQUE KEY(tb_tpc_mt_nome_cabo)
);


CREATE TABLE IF NOT EXISTS tb_capacidade_condu_corrente_mt(
    tb_cap_con_c_mt_id INT AUTO_INCREMENT NOT NULL,
    tb_cap_con_c_mt_id_sec_nc INT NOT NULL,
    tb_cap_con_c_mt_corrente FLOAT NOT NULL,
    tb_cap_con_c_mt_ref ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F1', 'F2', 'G1', 'G2', 'H', 'I') NOT NULL,
    tb_cap_con_c_mt_tipo_condu ENUM('COBRE', 'ALUMINIO') NOT NULL,
    tb_cap_con_c_mt_id_tpc_mt INT NOT NULL,
    PRIMARY KEY(tb_cap_con_c_mt_id),
    FOREIGN KEY(tb_cap_con_c_mt_id_sec_nc) REFERENCES tb_secao_nominal_cabos(tb_sec_nc_id),
    FOREIGN KEY(tb_cap_con_c_mt_id_tpc_mt) REFERENCES tb_tipo_cabos_mt(tb_tpc_mt_id),
    UNIQUE KEY(tb_cap_con_c_mt_id_sec_nc, tb_cap_con_c_mt_ref, tb_cap_con_c_mt_tipo_condu, tb_cap_con_c_mt_id_tpc_mt)
);


CREATE TABLE IF NOT EXISTS tb_fator_correcao_temperatura_mt(
    tb_fat_cort_mt_id INT AUTO_INCREMENT NOT NULL,
    tb_fat_cort_mt_material_isol VARCHAR(50) NOT NULL,
    tb_fat_cort_mt_temperatura INT NOT NULL,
    tb_fat_cort_mt_fator FLOAT NOT NULL,
    tb_fat_cort_mt_ambiente ENUM('ABRIGADO', 'EXPOSTO', 'ENTERRADO') NOT NULL,
    PRIMARY KEY(tb_fat_cort_mt_id),
    UNIQUE KEY(tb_fat_cort_mt_material_isol, tb_fat_cort_mt_temperatura, tb_fat_cort_mt_ambiente)
);


CREATE TABLE IF NOT EXISTS tb_tensao_isol_mt(
    tb_ten_imt_id INT AUTO_INCREMENT NOT NULL,
    tb_ten_imt_tensao_max FLOAT NOT NULL,
    tb_ten_imt_tensao_min FLOAT NOT NULL,
    PRIMARY KEY(tb_ten_imt_id),
    UNIQUE KEY(tb_ten_imt_tensao_max, tb_ten_imt_tensao_min)
);


CREATE TABLE IF NOT EXISTS tb_conformacao_cabos_mt(
    tb_con_ca_mt_id INT AUTO_INCREMENT NOT NULL,
    tb_con_ca_mt_nome VARCHAR(100) NOT NULL,
    tb_con_ca_mt_desc VARCHAR(1024) NOT NULL,
    PRIMARY KEY(tb_con_ca_mt_id),
    UNIQUE KEY(tb_con_ca_mt_nome)
);


CREATE TABLE IF NOT EXISTS tb_metodo_ref_mt(
    tb_met_ref_mt_id INT AUTO_INCREMENT NOT NULL,
    tb_met_ref_mt_nome VARCHAR(10) NOT NULL,
    tb_met_ref_mt_unip_espacado INT,
    tb_met_ref_mt_unip_justaposto INT,
    tb_met_ref_mt_tripolar INT,
    tb_met_ref_mt_sol INT,
    tb_met_ref_mt_banco_dutos INT,
    tb_met_ref_mt_enterrado INT,
    PRIMARY KEY (tb_met_ref_mt_id),
    UNIQUE KEY(tb_met_ref_mt_nome)
);


CREATE TABLE IF NOT EXISTS tb_resistencias_cabos_mt(
    tb_reca_mt_id INT AUTO_INCREMENT NOT NULL,
    tb_reca_mt_id_sec_nc INT NOT NULL,
    tb_reca_mt_id_tpc_mt INT NOT NULL,
    tb_reca_mt_id_espa_ca INT,
    tb_reca_mt_conformacao_cabos enum('CONTINUO', 'ESPACADO', 'TRIFOLIO', 'BANCO_DUTOS','TRIPOLAR-JUSTAPOSTO'),
    tb_reca_mt_tipo_condu enum('COBRE', 'ALUMINIO'),
    tb_reca_mt_resistencia FLOAT NOT NULL,
    tb_reca_mt_reatancia FLOAT NOT NULL,
    tb_reca_mt_id_ten_imt INT NOT NULL,
    primary key (tb_reca_mt_id),
    FOREIGN KEY(tb_reca_mt_id_sec_nc) REFERENCES tb_secao_nominal_cabos(tb_sec_nc_id),
    FOREIGN KEY(tb_reca_mt_id_tpc_mt) REFERENCES tb_tipo_cabos_mt(tb_tpc_mt_id),
    FOREIGN KEY(tb_reca_mt_id_espa_ca) REFERENCES tb_espacamento_cabos(tb_espa_ca_id),
    FOREIGN KEY(tb_reca_mt_id_ten_imt) REFERENCES tb_tensao_isol_mt(tb_ten_imt_id),
    UNIQUE KEY(tb_reca_mt_tipo_condu, tb_reca_mt_id_sec_nc, tb_reca_mt_id_ten_imt, tb_reca_mt_conformacao_cabos, tb_reca_mt_id_espa_ca, tb_reca_mt_id_tpc_mt)
);

CREATE table IF NOT exists tb_modo_instalacao_mt(
    tb_mod_inst_mt_id INT auto_increment NOT NULL,
    tb_mod_inst_mt_nome VARCHAR(255) NOT NULL,
    tb_mod_inst_mt_desc TEXT,
    tb_mod_inst_mt_met_inst VARCHAR(100) NOT NULL,
    tb_mod_inst_mt_ref ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F1', 'F2', 'G1', 'G2', 'H', 'I') NOT NULL,
    tb_mod_inst_mt_ref_sol ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F1', 'F2', 'G1', 'G2', 'H', 'I'),
    tb_mod_inst_mt_path_image VARCHAR(255),
    primary key(tb_mod_inst_mt_id),
    unique KEY(tb_mod_inst_mt_nome)
);


CREATE TABLE IF NOT EXISTS tb_modo_tipo_cabo_mt(
    tb_mod_tc_id int auto_increment not null,
    tb_mod_tc_id_mod_inst_mt int not null,
    tb_mod_tc_hex int not null,
    primary key (tb_mod_tc_id),
    foreign key (tb_mod_tc_id_mod_inst_mt) references tb_modo_instalacao_mt(tb_mod_inst_mt_id),
    unique key (tb_mod_tc_id_mod_inst_mt)
);

create table if not exists tb_fator_correcao_terra_mt(
    tb_fat_cor_te_mt_id int auto_increment not null,
    tb_fat_cor_te_mt_resistividade_termica float not null,
    tb_fat_cor_te_mt_ref ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F1', 'F2', 'G1', 'G2', 'H', 'I') NOT NULL,
    tb_fat_cor_te_mt_fator float not null,
    primary key (tb_fat_cor_te_mt_id),
    unique key (tb_fat_cor_te_mt_resistividade_termica, tb_fat_cor_te_mt_ref)

);


create table if not exists tb_fator_correcao_terra_distancia_mt(
    tb_fat_cor_te_dist_mt_id int auto_increment not null,
    tb_fat_cor_te_dist_mt_distancia float not null,
    tb_fat_cor_te_dist_mt_ref ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F1', 'F2', 'G1', 'G2', 'H', 'I') NOT NULL,
    tb_fat_cor_te_dist_mt_fator float not null,
    primary key (tb_fat_cor_te_dist_mt_id),
    unique key (tb_fat_cor_te_dist_mt_distancia, tb_fat_cor_te_dist_mt_ref)

);

create table if not exists tb_blindagem(
    tb_blin_id INT auto_increment not null,
    tb_blin_material VARCHAR(100),
    tb_blin_temperatura_maxima float,
    primary key (tb_blin_id),
    unique key (tb_blin_material)
);

create table if not exists tb_calc_cabos_mt_registro_entrada(
    tb_calc_re_mt_id int auto_increment not null,
    tb_calc_re_mt_circuito varchar(255),
    tb_calc_re_mt_os VARCHAR(50),
	tb_calc_re_mt_area VARCHAR(50),
    tb_calc_re_mt_tipo_carga enum('ALIMENTADOR', 'MOTOR') NOT NULL,
    tb_calc_re_mt_id_mod_inst_mt INT not null,
    tb_calc_re_mt_tensao_nominal FLOAT,
    tb_calc_re_mt_id_ten_imt INT,
    tb_calc_re_mt_id_tpc_mt INT,
    tb_calc_re_mt_id_fat_cort_mt INT,
    tb_calc_re_mt_material ENUM('COBRE', 'ALUMINIO'),
    tb_calc_re_mt_comprimento float,
    tb_calc_re_mt_queda_tensao_nominal float,
    tb_calc_re_mt_corrente_nominal float,
    tb_calc_re_mt_fp_nominal float,
    tb_calc_re_mt_queda_tensao_partida float,
    tb_calc_re_mt_corrente_partida float,
    tb_calc_re_mt_fp_partida float,
    tb_calc_re_mt_corrente_curto_circuito float,
    tb_calc_re_mt_tempo_atuacao_cc float,
    tb_calc_re_mt_check_blind tinyint,
    tb_calc_re_mt_icc_terra float,
    tb_calc_re_mt_tempo_icc_terra float,
    tb_calc_re_mt_id_sec_nc_min int,
    tb_calc_re_mt_id_sec_nc_max int,
    tb_calc_re_mt_fator_agrupamento float,
    tb_calc_re_mt_fator_terra_resis float,
    tb_calc_re_mt_fator_terra_dist float,
    tb_calc_re_mt_id_blin int,
    tb_calc_re_mt_ref ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F1', 'F2', 'G1', 'G2', 'H', 'I'),
    tb_calc_re_mt_tipo_cabo_uni_multi VARCHAR(100),
    tb_calc_re_mt_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    tb_calc_re_mt_tipo_partida ENUM('DIRETA', 'VFD'),
    tb_calc_re_mt_check_exposto tinyint not null,
    tb_calc_re_mt_num_cond_fase INT,
    primary key (tb_calc_re_mt_id),
    foreign key (tb_calc_re_mt_id_mod_inst_mt) references tb_modo_instalacao_mt(tb_mod_inst_mt_id),
    foreign key (tb_calc_re_mt_id_ten_imt) references tb_tensao_isol_mt(tb_ten_imt_id),
    foreign key (tb_calc_re_mt_id_tpc_mt) references tb_tipo_cabos_mt(tb_tpc_mt_id),
    foreign key (tb_calc_re_mt_id_fat_cort_mt) references tb_fator_correcao_temperatura_mt(tb_fat_cort_mt_id),
    foreign key (tb_calc_re_mt_id_sec_nc_min) references tb_secao_nominal_cabos(tb_sec_nc_id),
    foreign key (tb_calc_re_mt_id_sec_nc_max) references tb_secao_nominal_cabos(tb_sec_nc_id),
    foreign key (tb_calc_re_mt_id_blin) references tb_blindagem(tb_blin_id)
);


create table if not exists tb_calc_cabos_mt_registro_saida(
    tb_calc_rs_mt_id int auto_increment not null,
    tb_calc_rs_mt_id_calc_re_mt int not null,
    tb_calc_rs_mt_sec_nom INT NOT NULL,
    tb_calc_rs_mt_num_condutores INT NOT NULL,
    tb_calc_rs_mt_bool_secao_blind INT NOT NULL,
    tb_calc_rs_mt_queda_ten_nominal float NOT NULL,
    tb_calc_rs_mt_queda_ten_partida float,
    tb_calc_rs_mt_corrente_calculada float NOT NULL,
    tb_calc_rs_mt_criterio VARCHAR(100) NOT NULL,
    tb_calc_rs_mt_resistencia float NOT NULL,
    tb_calc_rs_mt_reatancia float NOT NULL,
    tb_calc_rs_mt_criterio_curto float NOT NULL,
    tb_calc_rs_mt_criterio_curto_blind float NOT NULL,
    tb_calc_rs_mt_id_memorial INT,
    primary key (tb_calc_rs_mt_id),
    foreign key (tb_calc_rs_mt_id_calc_re_mt) references tb_calc_cabos_mt_registro_entrada(tb_calc_re_mt_id) on delete cascade,
    foreign key (tb_calc_rs_mt_sec_nom) references tb_secao_nominal_cabos(tb_sec_nc_id),
    foreign key (tb_calc_rs_mt_id_memorial) references tb_memorial_calculo(tb_mem_calc_id),
    unique key (tb_calc_rs_mt_id_calc_re_mt)
);

CREATE TABLE if NOT EXISTS tb_calculos_mt(
	tb_calculos_mt_id INT AUTO_INCREMENT,
	tb_calculos_mt_id_rs_mt INT NOT NULL,
	tb_calculos_mt_id_proj INT NOT NULL,
	tb_proj_data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
	tb_proj_ocultar enum('SIM', 'NÃO'),
	PRIMARY KEY(tb_calculos_mt_id),
	FOREIGN KEY(tb_calculos_mt_id_rs_mt) REFERENCES tb_calc_cabos_mt_registro_saida(tb_calc_rs_mt_id),
	FOREIGN KEY(tb_calculos_mt_id_proj) REFERENCES tb_projeto(tb_proj_id) on delete cascade,
	UNIQUE KEY(tb_calculos_mt_id_rs_mt, tb_calculos_mt_id_proj)
);


CREATE TABLE if NOT EXISTS tb_calc_cabos_price
(
    tb_calc_cabos_price_id             INT auto_increment,
    tb_calc_cabos_price_rev            INT         not null,
    tb_calc_cabos_price_data           DATETIME,
    tb_calc_cabos_price_id_per         INT         not null,
    tb_calc_cabos_price_secao          FLOAT       not null,
    tb_calc_cabos_price_tipo_cabo      VARCHAR(15) not null,
    tb_calc_cabos_price_cl_isol        VARCHAR(15) not null,
    tb_calc_cabos_price_mat_cond       VARCHAR(15) not null,
    tb_calc_cabos_price_tipo_isol_cond VARCHAR(30) not null,
    tb_calc_cabos_price_custo_metro    FLOAT       not null,
    primary key (tb_calc_cabos_price_id),
    unique key (tb_calc_cabos_price_id)
);

create table if not exists tb_config_export_resumo_bt(
    tb_ce_resumo_id int auto_increment,
    tb_ce_resumo_id_proj int not null,
    tb_ce_resumo_circuito tinyint,
    tb_ce_resumo_os tinyint,
    tb_ce_resumo_area tinyint,
    tb_ce_resumo_modo_instal tinyint,
    tb_ce_resumo_sistema tinyint,
    tb_ce_resumo_cabo tinyint,
    tb_ce_resumo_conformacao tinyint,
    tb_ce_resumo_comprimento tinyint,
    tb_ce_resumo_tipo_cabo tinyint,
    tb_ce_resumo_temperatura tinyint,
    tb_ce_resumo_tensao tinyint,
    tb_ce_resumo_corrente tinyint,
    tb_ce_resumo_corrente_partida tinyint,
    tb_ce_resumo_fator_agp tinyint,
    tb_ce_resumo_corrente_cc tinyint,
    tb_ce_resumo_corrente_cc_limitada tinyint,
    tb_ce_resumo_tempo_disp_prot tinyint,
    tb_ce_resumo_queda_tensao tinyint,
    tb_ce_resumo_queda_tensao_partida tinyint,
    tb_ce_resumo_espacamento tinyint,
    tb_ce_resumo_tipo_carga tinyint,
    tb_ce_resumo_secao_minima tinyint,
    tb_ce_resumo_secao_maxima tinyint,
    tb_ce_resumo_numero_condutores_imposto tinyint,
    tb_ce_resumo_harmonicos tinyint,
    tb_ce_resumo_fator_potencia tinyint,
    tb_ce_resumo_fp_partida tinyint,
    tb_ce_resumo_material_condutor tinyint,
    tb_ce_resumo_dispositivo_prot tinyint,
    tb_ce_resumo_circuito_deseq tinyint,
    tb_ce_resumo_corrente_disp_prot tinyint,
    tb_ce_resumo_tipo_partida tinyint,
    tb_ce_resumo_corrente_regulada tinyint,
    tb_ce_resumo_sobrecarga tinyint,
    tb_ce_resumo_desc_cc tinyint,
    tb_ce_resumo_queda_tensao_partida_calc tinyint,
    tb_ce_resumo_fp_calc tinyint,
    tb_ce_resumo_fp_partida_calc tinyint,
    tb_ce_resumo_secao_calc tinyint,
    tb_ce_resumo_criterio tinyint,
    tb_ce_resumo_numero_cond_calc tinyint,
    tb_ce_resumo_capacidade_corrente tinyint,
    tb_ce_resumo_fator_corr_agp tinyint,
    tb_ce_resumo_fafor_corr_temp tinyint,
    tb_ce_resumo_resistencia tinyint,
    tb_ce_resumo_reatancia tinyint,
    tb_ce_resumo_queda_tensao_calc tinyint,
    tb_ce_resumo_ikmin tinyint,
    tb_ce_resumo_diametro_min tinyint,
    tb_ce_resumo_sec_neutro tinyint,
    tb_ce_resumo_sec_terra tinyint,
    tb_ce_resumo_preco tinyint,
    tb_ce_resumo_metod_ref tinyint,
    tb_ce_resumo_checkbox enum('default', 'minimo', 'livre'),
    primary key(tb_ce_resumo_id),
    foreign key(tb_ce_resumo_id_proj) references tb_projeto(tb_proj_id) on delete cascade,
    unique key(tb_ce_resumo_id_proj)
);

create table if not exists tb_config_export_resumo_mt(
    tb_ce_resumo_mt_id int auto_increment,
    tb_ce_resumo_mt_id_proj int not null,
    tb_ce_resumo_mt_circuito tinyint,
    tb_ce_resumo_mt_os tinyint,
    tb_ce_resumo_mt_area tinyint,
    tb_ce_resumo_mt_tipo_carga tinyint,
    tb_ce_resumo_mt_modo_instal tinyint,
    tb_ce_resumo_mt_tensao tinyint,
    tb_ce_resumo_mt_class_isol tinyint,
    tb_ce_resumo_mt_cabo tinyint,
    tb_ce_resumo_mt_temperatura tinyint,
    tb_ce_resumo_mt_material tinyint,
    tb_ce_resumo_mt_comprimento tinyint,
    tb_ce_resumo_mt_queda_tensao tinyint,
    tb_ce_resumo_mt_corrente tinyint,
    tb_ce_resumo_mt_fp tinyint,
    tb_ce_resumo_mt_queda_tensao_partida tinyint,
    tb_ce_resumo_mt_corrente_partida tinyint,
    tb_ce_resumo_mt_fp_partida tinyint,
    tb_ce_resumo_mt_corrente_cc tinyint,
    tb_ce_resumo_mt_tempo_atuacao tinyint,
    tb_ce_resumo_mt_blind_aterrada tinyint,
    tb_ce_resumo_mt_icc_terra tinyint,
    tb_ce_resumo_mt_tempo_icc_terra tinyint,
    tb_ce_resumo_mt_sec_min tinyint,
    tb_ce_resumo_mt_sec_max tinyint,
    tb_ce_resumo_mt_fator_agp tinyint,
    tb_ce_resumo_mt_fator_terra_resist tinyint,
    tb_ce_resumo_mt_fator_terra_profund tinyint,
    tb_ce_resumo_mt_blindagem tinyint,
    tb_ce_resumo_mt_ref tinyint,
    tb_ce_resumo_mt_tipo_cabo tinyint,
    tb_ce_resumo_mt_tipo_partida tinyint,
    tb_ce_resumo_mt_ambiente_cabo tinyint,
    tb_ce_resumo_mt_num_cond_imposto tinyint,
    tb_ce_resumo_mt_secao_calc tinyint,
    tb_ce_resumo_mt_nume_cond_calc tinyint,
    tb_ce_resumo_mt_queda_tensao_calc tinyint,
    tb_ce_resumo_mt_queda_tensao_partida_calc tinyint,
    tb_ce_resumo_mt_corrente_calc tinyint,
    tb_ce_resumo_mt_criterio tinyint,
    tb_ce_resumo_mt_resistencia tinyint,
    tb_ce_resumo_mt_reatancia tinyint,
    tb_ce_resumo_mt_secao_blindagem tinyint,
    tb_ce_resumo_mt_preco tinyint,
    tb_ce_resumo_mt_checkbox enum('default', 'minimo', 'livre'),
    primary key(tb_ce_resumo_mt_id),
    foreign key(tb_ce_resumo_mt_id_proj) references tb_projeto(tb_proj_id) on delete cascade,
    unique key(tb_ce_resumo_mt_id_proj)

);
