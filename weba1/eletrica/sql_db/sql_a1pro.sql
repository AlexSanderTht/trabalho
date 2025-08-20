CREATE DATABASE IF NOT EXISTS db_a1pro;

USE db_a1pro;

CREATE TABLE IF NOT EXISTS tb_os_projeto (
    tb_os_p_id INT NOT NULL AUTO_INCREMENT,
    tb_os_p_id_os INT,
    tb_os_p_num INT NOT NULL,
    tb_os_p_desc VARCHAR(100) NOT NULL,
    tb_os_p_projeto VARCHAR(100) NOT NULL,
    tb_os_p_cliente VARCHAR(100) NOT NULL,
    tb_os_p_uni_fabril VARCHAR(100),
    tb_os_p_path VARCHAR(1024) NOT NULL,
    tb_os_p_caracter_tag VARCHAR(5),
    tb_os_p_cod_cliente VARCHAR(5),
    tb_os_p_finish_proj TINYINT NOT NULL,
    PRIMARY KEY (tb_os_p_id),
    UNIQUE KEY(tb_os_p_num)
);


CREATE TABLE IF NOT EXISTS tb_tipo_alimentacao(
    tb_tali_id INT NOT NULL AUTO_INCREMENT,
    tb_tali_nome VARCHAR(50) NOT NULL,
    tb_tali_desc VARCHAR(400),
    PRIMARY KEY (tb_tali_id),
    UNIQUE KEY (tb_tali_nome)
);


CREATE TABLE IF NOT EXISTS tb_area(
    tb_area_id INT	NOT NULL AUTO_INCREMENT,
    tb_area_id_os_p INT NOT NULL,
    tb_area_desc VARCHAR(100) NOT NULL,
    tb_area_nome VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_area_id),
    FOREIGN KEY (tb_area_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE ,
    UNIQUE KEY (tb_area_id_os_p, tb_area_nome)
);

CREATE TABLE IF NOT EXISTS tb_sub_area(
    tb_sub_area_id INT NOT NULL AUTO_INCREMENT,
    tb_sub_area_id_area INT NOT NULL,
    tb_sub_area_desc VARCHAR(100) NOT NULL,
    tb_sub_area_nome VARCHAR(10) NOT NULL,
    PRIMARY KEY ( tb_sub_area_id ),
    FOREIGN KEY (tb_sub_area_id_area) REFERENCES tb_area(tb_area_id) ON DELETE CASCADE ,
    UNIQUE(tb_sub_area_id_area, tb_sub_area_nome)
);

CREATE TABLE IF NOT EXISTS tb_status(
    tb_stt_id INT NOT NULL AUTO_INCREMENT,
    tb_stt_desc VARCHAR(100) NOT NULL,
    tb_stt_nome VARCHAR(100) NOT NULL,
    PRIMARY KEY (tb_stt_id),
    UNIQUE KEY(tb_stt_nome)
);

CREATE TABLE IF NOT EXISTS tb_tipo_cabo_funcao(
    tb_tc_f_id int auto_increment,
    tb_tc_f_nome varchar(200) not null,
    tb_tc_f_sigla varchar(5) not null,
    primary key(tb_tc_f_id),
    unique key(tb_tc_f_sigla)
);

CREATE TABLE IF NOT EXISTS tb_funcao_geral(
    tb_fg_id INT NOT NULL AUTO_INCREMENT,
    tb_fg_desc VARCHAR(100),
    tb_fg_nome VARCHAR(30) NOT NULL,
    tb_fg_tipo ENUM('ALIMENTACAO', 'SINAL', 'ACESSORIO') NOT NULL,
    tb_fg_tensao FLOAT NOT NULL,
    tb_fg_id_tc int not null,
    PRIMARY KEY (tb_fg_id),
    foreign key(tb_fg_id_tc) references tb_tipo_cabo_funcao(tb_tc_f_id),
    UNIQUE KEY(tb_fg_nome)
);


CREATE TABLE IF NOT EXISTS tb_funcao_os(
    tb_fos_id INT NOT NULL AUTO_INCREMENT,
    tb_fos_id_fg INT NOT NULL,
    tb_fos_id_os INT NOT NULL,
    PRIMARY KEY (tb_fos_id),
    UNIQUE KEY (tb_fos_id_os, tb_fos_id_fg),
    FOREIGN KEY (tb_fos_id_os) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_fos_id_fg) REFERENCES tb_funcao_geral(tb_fg_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_equip_eletric(
    tb_eq_ele_id INT NOT NULL AUTO_INCREMENT,
    tb_eq_ele_id_os_p INT NOT NULL,
    tb_eq_ele_id_stt INT ,
    tb_eq_ele_tag VARCHAR(100) NOT NULL,
    tb_eq_ele_tag_cliente VARCHAR(100),
    tb_eq_ele_tipo ENUM('MO', 'PN', 'CA', 'TR', 'BR') NOT NULL,
    tb_eq_ele_gerar_cabo tinyint not null,
    tb_eq_ele_desc_pt TEXT,
    tb_eq_ele_desc_en TEXT,
    tb_eq_ele_fluxograma VARCHAR(50),
    tb_eq_ele_local_planta VARCHAR(50),
    tb_eq_ele_potencia_kw FLOAT,
    tb_eq_ele_potencia_kva FLOAT,
    tb_eq_ele_potencia_cv FLOAT,
    tb_eq_ele_tensao FLOAT,
    tb_eq_ele_corrente FLOAT,
    tb_eq_ele_fp FLOAT,
    tb_eq_ele_rendimento FLOAT,
    tb_eq_ele_forma_construtiva VARCHAR(50),
    tb_eq_ele_fabricante VARCHAR(50),
    tb_eq_ele_fornecedor VARCHAR(100),
    tb_eq_ele_grau_protecao VARCHAR(50),
    tb_eq_ele_obs VARCHAR(50),
    tb_eq_ele_rev INT,
    PRIMARY KEY (tb_eq_ele_id),
    UNIQUE KEY (tb_eq_ele_id_os_p, tb_eq_ele_tag),
    FOREIGN KEY (tb_eq_ele_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
    FOREIGN KEY (tb_eq_ele_id_stt) REFERENCES tb_status(tb_stt_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS tb_alimentacao_aux(
    tb_ali_aux_id INT NOT NULL AUTO_INCREMENT,
    tb_ali_aux_id_eq_ele INT NOT NULL,
    tb_ali_aux_id_tali INT NOT NULL ,
    tb_ali_aux_potencia_kw FLOAT,
    tb_ali_aux_potencia_kva FLOAT,
    tb_ali_aux_potencia_cv FLOAT,
    tb_ali_aux_tensao FLOAT,
    tb_ali_aux_corrente FLOAT,
    tb_ali_aux_fp FLOAT,
    tb_ali_aux_desc TEXT,
    PRIMARY KEY (tb_ali_aux_id),
    UNIQUE KEY (tb_ali_aux_id_eq_ele, tb_ali_aux_id_tali),
    FOREIGN KEY (tb_ali_aux_id_tali) REFERENCES tb_tipo_alimentacao(tb_tali_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_ali_aux_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_equip_sub_area(
    tb_eq_sub_area_id INT NOT NULL AUTO_INCREMENT,
    tb_eq_sub_area_tag VARCHAR(100) NOT NULL,
    tb_eq_sub_area_id_sub_area INT NOT NULL,
    PRIMARY KEY (tb_eq_sub_area_id),
    UNIQUE KEY (tb_eq_sub_area_tag, tb_eq_sub_area_id_sub_area),
    FOREIGN KEY (tb_eq_sub_area_id_sub_area) REFERENCES tb_sub_area(tb_sub_area_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_cub(
    tb_cub_id INT NOT NULL AUTO_INCREMENT,
    tb_cub_id_eq_ele INT NOT NULL,
    tb_cub_nome VARCHAR(30) NOT NULL,
    PRIMARY KEY (tb_cub_id),
    UNIQUE KEY(tb_cub_id_eq_ele, tb_cub_nome),
    FOREIGN KEY (tb_cub_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_gav(
    tb_gav_id INT NOT NULL AUTO_INCREMENT,
    tb_gav_id_cub INT NOT NULL,
    tb_gav_nome VARCHAR(30),
    tb_gav_reserve TINYINT,
    PRIMARY KEY (tb_gav_id),
    UNIQUE KEY(tb_gav_id_cub, tb_gav_nome),
    FOREIGN KEY (tb_gav_id_cub) REFERENCES tb_cub(tb_cub_id) ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS tb_tipo_partida(
    tb_tp_id INT NOT NULL AUTO_INCREMENT,
    tb_tp_nome VARCHAR(50) NOT NULL,
    tb_tp_desc VARCHAR(200) NOT NULL,
    tb_tp_tipo ENUM('DIRETA', 'INVERSOR', 'SOFT STARTER'),
    PRIMARY KEY (tb_tp_id),
    UNIQUE KEY(tb_tp_nome)
);

CREATE TABLE IF NOT EXISTS tb_info_motor(
    tb_info_motor_id INT NOT NULL AUTO_INCREMENT,
    tb_info_motor_id_eq_ele INT NOT NULL,
    tb_info_motor_id_tp INT,
    tb_info_motor_npolos INT,
    tb_info_motor_rotacao INT,
    tb_info_motor_fp_partida FLOAT,
    tb_info_motor_ip_in VARCHAR(30),
    tb_info_motor_tipo_rotor VARCHAR(30),
    tb_info_motor_tipo_motor VARCHAR(30),
    tb_info_motor_carcaca VARCHAR(100),
    PRIMARY KEY (tb_info_motor_id),
    UNIQUE KEY(tb_info_motor_id_eq_ele),
    FOREIGN KEY(tb_info_motor_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_info_motor_id_tp) REFERENCES tb_tipo_partida(tb_tp_id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS tb_acessorios(
    tb_acess_id INT NOT NULL AUTO_INCREMENT,
    tb_acess_nome VARCHAR(30) NOT NULL,
    tb_acess_desc VARCHAR(100),
    PRIMARY KEY (tb_acess_id),
    UNIQUE KEY(tb_acess_nome)
);


CREATE TABLE IF NOT EXISTS tb_acessorios_os(
    tb_acess_os_id INT NOT NULL AUTO_INCREMENT,
    tb_acess_os_id_os_p INT NOT NULL,
    tb_acess_os_id_acess INT NOT NULL,
    PRIMARY KEY (tb_acess_os_id ),
    UNIQUE KEY(tb_acess_os_id_os_p, tb_acess_os_id_acess),
    FOREIGN KEY (tb_acess_os_id_os_p) REFERENCES tb_os_projeto (tb_os_p_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_acess_os_id_acess) REFERENCES tb_acessorios (tb_acess_id) ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS tb_sinais(
    tb_sinais_id INT NOT NULL AUTO_INCREMENT,
    tb_sinais_desc VARCHAR(100) NOT NULL,
    tb_sinais_nome VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_sinais_id),
    UNIQUE KEY(tb_sinais_nome)
);


CREATE TABLE IF NOT EXISTS tb_sinais_os(
    tb_sos_id INT NOT NULL AUTO_INCREMENT,
    tb_sos_id_sinais INT NOT NULL,
    tb_sos_id_os_p INT NOT NULL,
    PRIMARY KEY (tb_sos_id),
    UNIQUE KEY(tb_sos_id_sinais, tb_sos_id_os_p ),
    FOREIGN KEY (tb_sos_id_sinais) REFERENCES tb_sinais (tb_sinais_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_sos_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_io_trafo(
    tb_io_trf_id INT NOT NULL AUTO_INCREMENT,
    tb_io_trf_id_eq_ele INT NOT NULL,
    tb_io_trf_tensao FLOAT NOT NULL,
    tb_io_trf_tipo ENUM ('IN', 'OUT') NOT NULL,
    PRIMARY KEY (tb_io_trf_id),
    UNIQUE KEY (tb_io_trf_id_eq_ele, tb_io_trf_tensao, tb_io_trf_tipo),
    FOREIGN KEY (tb_io_trf_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_ligacao(
    tb_lig_id INT NOT NULL AUTO_INCREMENT,
    tb_lig_id_orig_eq_ele INT NOT NULL,
    tb_lig_id_dest_eq_ele INT NOT NULL,
    tb_lig_id_orig_gav INT,
    tb_lig_id_dest_gav INT,
    tb_lig_id_acess_os INT,
    tb_lig_id_sos INT,
    tb_lig_id_fos INT NOT NULL,
    tb_lig_id_tali INT NOT NULL,
    tb_lig_gera_cabos int NOT NULL default 1,
    PRIMARY KEY (tb_lig_id),
    UNIQUE KEY (tb_lig_id_orig_eq_ele, tb_lig_id_dest_eq_ele, tb_lig_id_fos),
    FOREIGN KEY (tb_lig_id_tali) REFERENCES  tb_tipo_alimentacao(tb_tali_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_lig_id_orig_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_lig_id_dest_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_lig_id_orig_gav) REFERENCES tb_gav(tb_gav_id) ON DELETE SET NULL ,
    FOREIGN KEY (tb_lig_id_dest_gav) REFERENCES tb_gav(tb_gav_id) ON DELETE SET NULL ,
    FOREIGN KEY (tb_lig_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id) ON DELETE CASCADE ,
    FOREIGN KEY (tb_lig_id_sos) REFERENCES tb_sinais_os(tb_sos_id) ON DELETE CASCADE,
    FOREIGN KEY (tb_lig_id_fos) REFERENCES tb_funcao_os(tb_fos_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_problem_status_pro(
    tb_psttp_id INT NOT NULL AUTO_INCREMENT,
    tb_psttp_cod VARCHAR(100) NOT NULL,
    tb_psttp_desc TEXT NOT NULL,
    tb_psttp_status ENUM('WARNING', 'ERROR'),
    PRIMARY KEY (tb_psttp_id),
    UNIQUE KEY(tb_psttp_cod)
);

CREATE TABLE IF NOT EXISTS tb_problem_status_pro(
    tb_psttp_id INT NOT NULL AUTO_INCREMENT,
    tb_psttp_cod VARCHAR(100) NOT NULL,
    tb_psttp_desc TEXT NOT NULL,
    tb_psttp_status ENUM('WARNING', 'ERROR'),
    PRIMARY KEY (tb_psttp_id),
    UNIQUE KEY(tb_psttp_cod)
);

CREATE TABLE IF NOT EXISTS tb_secao(
    tb_sec_id INT NOT NULL AUTO_INCREMENT,
    tb_sec_desc VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_sec_id),
    UNIQUE KEY(tb_sec_desc)
);

CREATE TABLE IF NOT EXISTS tb_formacao(
    tb_form_id INT NOT NULL AUTO_INCREMENT,
    tb_form_tipo VARCHAR(20) NOT NULL,
    tb_form_desc VARCHAR(15) NOT NULL,
    PRIMARY KEY (tb_form_id),
    UNIQUE KEY (tb_form_tipo, tb_form_desc)
);


CREATE TABLE IF NOT EXISTS tb_level_hierarchy(
	tb_lh_id INT AUTO_INCREMENT,
	tb_lh_type_user VARCHAR(70) NOT NULL,
	tb_lh_func_hierarchy VARCHAR(80) NOT NULL,
	PRIMARY KEY(tb_lh_id),
	UNIQUE KEY(tb_lh_type_user)
);

CREATE TABLE if NOT EXISTS tb_control_users(
	tb_control_id INT AUTO_INCREMENT,
	tb_control_id_person INT NOT NULL,
	tb_control_id_hierarchy INT NOT NULL,
	tb_control_id_os int,
	PRIMARY KEY(tb_control_id),
	UNIQUE KEY(tb_control_id_person, tb_control_id_os),
	FOREIGN KEY(tb_control_id_hierarchy) REFERENCES tb_level_hierarchy(tb_lh_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_control_id_os) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE
);


CREATE TABLE if NOT EXISTS tb_isol(
	tb_isol_id INT NOT NULL AUTO_INCREMENT,
	tb_isol_material VARCHAR(30) NOT NULL,
	PRIMARY KEY (tb_isol_id),
    UNIQUE KEY (tb_isol_material)
);

CREATE TABLE if NOT EXISTS tb_list_classe_isol(
	tb_list_ci_id INT NOT NULL AUTO_INCREMENT,
	tb_list_ci_desc VARCHAR(30) NOT NULL,
	PRIMARY KEY (tb_list_ci_id),
	UNIQUE KEY (tb_list_ci_desc)
);

CREATE TABLE if NOT EXISTS tb_classe_isol(
	tb_ci_id INT NOT NULL AUTO_INCREMENT,
	tb_ci_type ENUM('BT','MT','TERRA','NEUTRO') NOT NULL,
	tb_ci_id_list INT NOT NULL,
	PRIMARY KEY(tb_ci_id),
	UNIQUE KEY(tb_ci_type, tb_ci_id_list),
	FOREIGN KEY(tb_ci_id_list) REFERENCES tb_list_classe_isol(tb_list_ci_id)
);

CREATE TABLE if NOT EXISTS tb_classe_isol_isol(
	tb_ci_iso_id INT NOT NULL AUTO_INCREMENT,
	tb_ci_iso_id_ci INT NOT NULL,
	tb_ci_iso_id_iso INT NOT NULL,
	tb_ci_iso_id_fos INT NOT NULL,
	PRIMARY KEY(tb_ci_iso_id),
	FOREIGN KEY(tb_ci_iso_id_ci) REFERENCES tb_classe_isol(tb_ci_id),
	FOREIGN KEY(tb_ci_iso_id_iso) REFERENCES tb_isol(tb_isol_id),
	FOREIGN KEY(tb_ci_iso_id_fos) REFERENCES tb_funcao_os(tb_fos_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_ci_iso_id_ci, tb_ci_iso_id_iso, tb_ci_iso_id_fos)
);

CREATE TABLE if NOT EXISTS tb_formacao_cabo(
	tb_formacao_id INT NOT NULL AUTO_INCREMENT,
	tb_formacao_id_fos INT NOT NULL,
	tb_formacao_n_or_t ENUM('3F + T', '3F + N', '3F + T + N', '3F', 'F + N + T', 'F + F + T') NOT NULL,
	tb_formacao_selected_bt ENUM('potencia', 'secao'),
	tb_formacao_pot_bt FLOAT,
	tb_formacao_sec_bt FLOAT,
	tb_formacao_selected_mt ENUM('potencia', 'secao'),
	tb_formacao_pot_mt FLOAT,
	tb_formacao_sec_mt FLOAT,
	tb_formacao_cab_impares ENUM('1X3', '1X4') NOT NULL,
	tb_formacao_cab_pares ENUM('1X3', '1X4') NOT NULL,
	PRIMARY KEY(tb_formacao_id),
	FOREIGN KEY(tb_formacao_id_fos) REFERENCES tb_funcao_os(tb_fos_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_formacao_id_fos)
);

CREATE TABLE if NOT EXISTS tb_list_tools(
	tb_list_tools_id INT NOT NULL AUTO_INCREMENT,
	tb_list_tools_name VARCHAR(70) NOT NULL,
	PRIMARY KEY(tb_list_tools_id),
	UNIQUE KEY(tb_list_tools_name)
);

CREATE TABLE if NOT EXISTS tb_tools_hierarchy(
	tb_th_id INT NOT NULL AUTO_INCREMENT,
	tb_th_id_hierarchy INT NOT NULL,
	tb_th_id_tool INT NOT NULL,
	PRIMARY KEY(tb_th_id),
	FOREIGN KEY(tb_th_id_hierarchy) REFERENCES tb_level_hierarchy(tb_lh_id),
	FOREIGN KEY(tb_th_id_tool) REFERENCES tb_list_tools(tb_list_tools_id),
	UNIQUE KEY(tb_th_id_hierarchy, tb_th_id_tool)
);

CREATE TABLE IF NOT EXISTS tb_setup_acessorios(
    tb_setup_acess_id INT NOT NULL AUTO_INCREMENT,
    tb_setup_acess_id_acess_os INT NOT NULL,
    tb_setup_acess_id_form INT NOT NULL,
    tb_setup_acess_id_sec INT NOT NULL,
    tb_setup_acess_id_isol INT NOT NULL,
    tb_setup_acess_ci_id_iso INT NOT NULL,
    PRIMARY KEY (tb_setup_acess_id),
    UNIQUE KEY(tb_setup_acess_id_acess_os),
    FOREIGN KEY (tb_setup_acess_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id) ON DELETE CASCADE,
    FOREIGN KEY (tb_setup_acess_id_form) REFERENCES tb_formacao(tb_form_id),
    FOREIGN KEY (tb_setup_acess_id_sec) REFERENCES tb_secao(tb_sec_id),
    FOREIGN KEY (tb_setup_acess_id_isol) REFERENCES tb_isol(tb_isol_id),
    FOREIGN KEY (tb_setup_acess_ci_id_iso) REFERENCES tb_list_classe_isol(tb_list_ci_id)
);

CREATE TABLE IF NOT EXISTS tb_setup_sinais(
    tb_setup_sin_id INT NOT NULL AUTO_INCREMENT,
    tb_setup_sin_id_sinais_os INT NOT NULL,
    tb_setup_sin_id_form INT NOT NULL,
    tb_setup_sin_id_sec INT NOT NULL,
    tb_setup_sin_id_isol INT NOT NULL,
    tb_setup_sin_ci_id_iso INT NOT NULL,
    PRIMARY KEY (tb_setup_sin_id),
    UNIQUE KEY(tb_setup_sin_id_sinais_os),
    FOREIGN KEY (tb_setup_sin_id_sinais_os) REFERENCES tb_sinais_os(tb_sos_id) ON DELETE CASCADE,
    FOREIGN KEY (tb_setup_sin_id_form) REFERENCES tb_formacao(tb_form_id),
    FOREIGN KEY (tb_setup_sin_id_sec) REFERENCES tb_secao(tb_sec_id),
    FOREIGN KEY (tb_setup_sin_id_isol) REFERENCES tb_isol(tb_isol_id),
    FOREIGN KEY (tb_setup_sin_ci_id_iso) REFERENCES tb_list_classe_isol(tb_list_ci_id)
);

CREATE TABLE if NOT EXISTS tb_acessorio_eqp(
	tb_ace_eqp_id INT AUTO_INCREMENT,
	tb_ace_eqp_id_eqp INT NOT NULL,
	tb_ace_eqp_id_acess_os INT NOT NULL,
	PRIMARY KEY (tb_ace_eqp_id),
	UNIQUE KEY (tb_ace_eqp_id_eqp, tb_ace_eqp_id_acess_os),
	FOREIGN KEY (tb_ace_eqp_id_eqp) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE,
	FOREIGN KEY (tb_ace_eqp_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id) ON DELETE CASCADE
);

CREATE TABLE if NOT EXISTS tb_potencias_os(
	tb_pot_id INT AUTO_INCREMENT,
	tb_pot_value FLOAT NOT NULL,
	tb_pot_id_os INT NOT NULL,
	PRIMARY KEY(tb_pot_id),
	FOREIGN KEY(tb_pot_id_os) REFERENCES tb_os_projeto(tb_os_p_id) on delete cascade,
	UNIQUE KEY(tb_pot_value, tb_pot_id_os)
);

CREATE TABLE IF NOT EXISTS tb_secao_nominal_cabos(
    tb_sec_nc_id INT NOT NULL AUTO_INCREMENT,
    tb_sec_nc_mm2 FLOAT NOT NULL,
    PRIMARY KEY(tb_sec_nc_id),
    unique key(tb_sec_nc_mm2)
);

CREATE TABLE IF NOT EXISTS tb_tbr_info (
    tb_tbr_info_id INT NOT NULL AUTO_INCREMENT,
    tb_tbr_info_tensao FLOAT NOT NULL ,
    tb_tbr_info_fator_agrupa FLOAT NOT NULL,
    tb_tbr_info_tipo_equipamento ENUM('CA', 'TR', 'PN', 'MD', 'MI', 'MS') NOT NULL,
    tb_tbr_info_corrente_circuito FLOAT NOT NULL,
    tb_tbr_info_path_arquivo VARCHAR(100) NOT NULL,
    tb_tbr_info_id_os int NOT NULL,
    PRIMARY KEY (tb_tbr_info_id),
    FOREIGN KEY (tb_tbr_info_id_os) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
    UNIQUE KEY (tb_tbr_info_tensao, tb_tbr_info_id_os, tb_tbr_info_tipo_equipamento)

);

CREATE TABLE IF NOT EXISTS tb_tbr_load(
    tb_tbr_load_id INT AUTO_INCREMENT,
    tb_tbr_load_id_pot INT NOT NULL,
    tb_tbr_load_id_sec INT NOT NULL,
    tb_tbr_load_id_tbr_info INT NOT NULL,
    tb_tbr_load_quant_sec INT NOT NULL,
    tb_tbr_load_corrente FLOAT NOT NULL,
    tb_tbr_load_distancia FLOAT NOT NULL,
    tb_tbr_load_cavalos FLOAT,
    PRIMARY KEY(tb_tbr_load_id),
    FOREIGN KEY(tb_tbr_load_id_pot) REFERENCES tb_potencias_os(tb_pot_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_tbr_load_id_sec) REFERENCES tb_secao_nominal_cabos(tb_sec_nc_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_tbr_load_id_tbr_info) REFERENCES tb_tbr_info(tb_tbr_info_id) ON DELETE CASCADE,
    UNIQUE KEY(tb_tbr_load_id_sec, tb_tbr_load_quant_sec, tb_tbr_load_id_pot, tb_tbr_load_id_tbr_info)
);

CREATE TABLE IF NOT EXISTS tb_dist_media(
	tb_dm_id INT AUTO_INCREMENT,
	tb_dm_id_os INT NOT NULL,
	tb_dm_id_area int not null,
    tb_mc_dist float not null,
	PRIMARY KEY(tb_dm_id),
	FOREIGN KEY(tb_dm_id_os) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_dm_id_area) REFERENCES tb_area(tb_area_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_dm_id_os, tb_dm_id_area)
);

-- CREATE TABLE IF NOT EXISTS tb_method_calc (
-- 	tb_mc_id INT AUTO_INCREMENT,
-- 	tb_mc_id_os INT NOT NULL,
-- 	tb_mc_method ENUM('TBR', 'CALCCABOS'),
--     tb_mc_dist float not null,
-- 	PRIMARY KEY(tb_mc_id),
-- 	FOREIGN KEY(tb_mc_id_os) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
-- 	UNIQUE KEY(tb_mc_id_os)
-- );


CREATE TABLE IF NOT EXISTS tb_formacao_tag (
	tb_ft_id INT AUTO_INCREMENT,
	tb_ft_tipo_cabo ENUM('ALIMENTAÇÃO', 'SINAL', 'ACESSORIO', 'NEUTRO', 'TERRA') NOT NULL,
	tb_ft_tag_selected ENUM('CARGA', 'ALIMENTADOR'),
	tb_ft_first_caractere VARCHAR(1),
	tb_ft_id_os INT NOT NULL,
	PRIMARY KEY(tb_ft_id),
	FOREIGN KEY(tb_ft_id_os) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_ft_tipo_cabo, tb_ft_id_os)
);

CREATE TABLE IF NOT EXISTS tb_formacao_tag_caractere (
	tb_c_ft_id INT AUTO_INCREMENT,
	tb_c_ft_id_ft INT NOT NULL,
	tb_c_ft_caractere_num int NOT NULL,
	tb_c_ft_selected_option ENUM('TENSAO', 'FASE', 'SEQ', 'L|N', 'ALIMENTACAO', 'CUB','GAV'),
	tb_c_ft_apply TINYINT,
	tb_c_ft_l_or_n VARCHAR(5),
	tb_c_ft_multi_or_uni ENUM('MULTIPOLAR', 'UNIPOLAR'),
	PRIMARY KEY(tb_c_ft_id),
	FOREIGN KEY(tb_c_ft_id_ft) REFERENCES tb_formacao_tag(tb_ft_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_c_ft_id_ft, tb_c_ft_caractere_num, tb_c_ft_multi_or_uni)
);

CREATE TABLE IF NOT EXISTS tb_formacao_tag_caractere_sinal (
	tb_c_ft_sin_id INT AUTO_INCREMENT,
	tb_c_ft_sin_id_ft INT NOT NULL,
	tb_c_ft_sin_caractere_num int NOT NULL,
	tb_c_ft_sin_selected_option ENUM('TENSAO', 'FASE', 'SEQ', 'L|N', 'ALIMENTACAO', 'CUB','GAV'),
	tb_c_ft_sin_apply TINYINT,
	tb_c_ft_sin_l_or_n VARCHAR(5),
	tb_c_ft_sin_id_sinal_os INT,
	PRIMARY KEY(tb_c_ft_sin_id),
	FOREIGN KEY(tb_c_ft_sin_id_ft) REFERENCES tb_formacao_tag(tb_ft_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_c_ft_sin_id_sinal_os) REFERENCES tb_sinais_os(tb_sos_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_c_ft_sin_id_ft, tb_c_ft_sin_caractere_num, tb_c_ft_sin_id_sinal_os)
);

CREATE TABLE IF NOT EXISTS tb_formacao_tag_caractere_acess (
	tb_c_ft_acess_id INT AUTO_INCREMENT,
	tb_c_ft_acess_id_ft INT NOT NULL,
	tb_c_ft_acess_caractere_num int NOT NULL,
	tb_c_ft_acess_selected_option ENUM('TENSAO', 'FASE', 'SEQ', 'L|N', 'ALIMENTACAO', 'CUB','GAV'),
	tb_c_ft_acess_apply TINYINT,
	tb_c_ft_acess_l_or_n VARCHAR(5),
	tb_c_ft_acess_id_acess_os INT,
	PRIMARY KEY(tb_c_ft_acess_id),
	FOREIGN KEY(tb_c_ft_acess_id_ft) REFERENCES tb_formacao_tag(tb_ft_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_c_ft_acess_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_c_ft_acess_id_ft, tb_c_ft_acess_caractere_num, tb_c_ft_acess_id_acess_os)
);

CREATE TABLE if NOT EXISTS tb_formacao_tag_tipo_alim(
	tb_t_ft_id INT AUTO_INCREMENT,
	tb_t_ft_tipo_alim VARCHAR(10) NOT NULL,
	tb_t_ft_caractere VARCHAR(1) NOT NULL,
	tb_t_ft_id_c_ft INT,
	tb_t_ft_id_c_ft_sin INT,
	tb_t_ft_id_c_ft_acess INT,
	PRIMARY KEY(tb_t_ft_id),
	FOREIGN KEY(tb_t_ft_id_c_ft) REFERENCES tb_formacao_tag_caractere(tb_c_ft_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_t_ft_id_c_ft_sin) REFERENCES tb_formacao_tag_caractere_sinal(tb_c_ft_sin_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_t_ft_id_c_ft_acess) REFERENCES tb_formacao_tag_caractere_acess(tb_c_ft_acess_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_t_ft_id_c_ft, tb_t_ft_id_c_ft_sin, tb_t_ft_id_c_ft_acess, tb_t_ft_tipo_alim)
);

CREATE TABLE if NOT EXISTS tb_formacao_tag_tensao(
	tb_t_ft_id INT AUTO_INCREMENT,
	tb_t_ft_tensao FLOAT NOT NULL,
	tb_t_ft_caractere VARCHAR(1) NOT NULL,
	tb_t_ft_id_c_ft INT,
	tb_t_ft_id_c_ft_sin INT,
	tb_t_ft_id_c_ft_acess INT,
	PRIMARY KEY(tb_t_ft_id),
	FOREIGN KEY(tb_t_ft_id_c_ft) REFERENCES tb_formacao_tag_caractere(tb_c_ft_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_t_ft_id_c_ft_sin) REFERENCES tb_formacao_tag_caractere_sinal(tb_c_ft_sin_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_t_ft_id_c_ft_acess) REFERENCES tb_formacao_tag_caractere_acess(tb_c_ft_acess_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_t_ft_id_c_ft, tb_t_ft_id_c_ft_sin, tb_t_ft_id_c_ft_acess, tb_t_ft_tensao)
);


CREATE TABLE if NOT EXISTS tb_formacao_tag_fases(
	tb_f_ft_id INT AUTO_INCREMENT,
	tb_f_ft_fase ENUM('A', 'B', 'C') NOT NULL,
    tb_f_ft_caractere varchar(1),
	tb_f_ft_id_c_ft INT,
	tb_f_ft_id_c_ft_sin INT,
	tb_f_ft_id_c_ft_acess INT,
	PRIMARY KEY(tb_f_ft_id),
	FOREIGN KEY(tb_f_ft_id_c_ft) REFERENCES tb_formacao_tag_caractere(tb_c_ft_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_f_ft_id_c_ft_sin) REFERENCES tb_formacao_tag_caractere_sinal(tb_c_ft_sin_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_f_ft_id_c_ft_acess) REFERENCES tb_formacao_tag_caractere_acess(tb_c_ft_acess_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_f_ft_id_c_ft, tb_f_ft_id_c_ft_sin, tb_f_ft_id_c_ft_acess, tb_f_ft_fase)
);

CREATE TABLE if NOT EXISTS tb_lista_cabos(
	tb_lista_cabos_id INT AUTO_INCREMENT,
	tb_lista_cabos_id_lig INT NOT NULL,
	tb_lista_cabos_quant_sec INT NOT NULL,
	tb_lista_cabos_polaridade VARCHAR(50) NOT NULL,
	tb_lista_cabos_method_calc ENUM('TBR', 'CALCCABOS') NOT NULL,
	PRIMARY KEY(tb_lista_cabos_id),
	FOREIGN KEY(tb_lista_cabos_id_lig) REFERENCES tb_ligacao(tb_lig_id) ON DELETE CASCADE,
	FOREIGN KEY(tb_lista_cabos_id_sec) REFERENCES tb_secao_nominal_cabos(tb_sec_nc_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_lista_cabos_id_lig)
);

CREATE TABLE if NOT EXISTS tb_lista_cabos_tags(
	tb_lc_tags_id INT AUTO_INCREMENT,
	tb_lc_tags_id_lc INT NOT NULL,
	tb_lc_tags_tag_cabo VARCHAR(256) NOT NULL,
	tb_lc_tags_class_isol VARCHAR(70) NOT NULL,
    tb_lc_tags_sec_calc float NOT NULL,
	tb_lc_tags_isol VARCHAR(70) NOT NULL,
	tb_lc_tags_nivel_tensao ENUM('BT', 'MT', 'TERRA', 'NEUTRO'),
    tb_lc_tags_form_cabo varchar(30),
	PRIMARY KEY(tb_lc_tags_id),
	FOREIGN KEY(tb_lc_tags_id_lc) REFERENCES tb_lista_cabos(tb_lista_cabos_id) ON DELETE CASCADE
);

CREATE TABLE if NOT EXISTS tb_status_geracao_cabo(
	tb_st_gc_id INT AUTO_INCREMENT,
	tb_st_gc_id_lig INT NOT NULL,
	tb_st_gc_status ENUM('SUCESSO', 'ERRO') NOT NULL,
	tb_st_gc_desc VARCHAR(256) NOT NULL,
	PRIMARY KEY(tb_st_gc_id),
	FOREIGN KEY(tb_st_gc_id_lig) REFERENCES tb_ligacao(tb_lig_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_st_gc_id_lig)
);


CREATE TABLE if NOT EXISTS tb_rota(
    tb_rota_id int not null AUTO_INCREMENT,
	tb_rota_id_lig INT NOT NULL,
    tb_rota_circuito VARCHAR(200) NOT NULL,
    tb_rota_comp_elet VARCHAR(50),
    tb_rota_rota text DEFAULT NULL,
    tb_rota_bandeja text DEFAULT NULL,
    tb_rota_dist_manual FLOAT DEFAULT NULL,
    tb_rota_dist_rota FLOAT DEFAULT NULL,
    tb_rota_dist_manual_checked tinyint(4) NOT NULL,
	PRIMARY KEY(tb_rota_id),
	FOREIGN KEY(tb_rota_id_lig) REFERENCES tb_ligacao(tb_lig_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_rota_id_lig, tb_rota_circuito)
);

CREATE TABLE IF NOT EXISTS tb_rota_distancia_ligacao(
    tb_rota_dl_id INT NOT NULL AUTO_INCREMENT,
    tb_rota_dl_id_lig INT NOT NULL,
    tb_rota_dl_dist_rota FLOAT DEFAULT NULL,
    PRIMARY KEY(tb_rota_dl_id),
	FOREIGN KEY(tb_rota_dl_id_lig) REFERENCES tb_ligacao(tb_lig_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_rota_dl_id_lig)

);

CREATE TABLE IF NOT EXISTS tb_config_calc_cabos_bt(
    tb_c_cc_bt_id INT AUTO_INCREMENT,
    tb_c_cc_bt_id_modo_instal INT NOT NULL,
    tb_c_cc_bt_id_sistema INT NOT NULL,
    tb_c_cc_bt_id_cabo INT NOT NULL,
    tb_c_cc_bt_id_func_os INT NOT NULL,
    tb_c_cc_bt_id_conform INT,
    tb_c_cc_bt_id_dist_uni INT,
    tb_c_cc_bt_id_temp_ambiente INT NOT NULL,
    tb_c_cc_bt_material_cond ENUM('COBRE', 'ALUMINIO') NOT NULL,
    tb_c_cc_bt_f_agrup FLOAT NOT NULL,
    tb_c_cc_bt_corrent_curto FLOAT,
    tb_c_cc_bt_harmonicos FLOAT,
    tb_c_cc_bt_id_sec_min INT,
    tb_c_cc_bt_id_sec_max INT,
    tb_c_cc_bt_cond_por_fase FLOAT,
    tb_c_cc_bt_dp ENUM('Caixa Aberta', 'Caixa Moldada', 'Disjuntor Limitador', 'Outro'),
    tb_c_cc_bt_dp_tempo_atuacao FLOAT,
    tb_c_cc_bt_corrente_nom_disj FLOAT,
    tb_c_cc_bt_corrente_curto_limitada FLOAT,
    tb_c_cc_bt_corrente_regulada FLOAT,
    tb_c_cc_bt_queda_tensao_circuito FLOAT NOT NULL,
    tb_c_cc_bt_queda_tensao_circuito_partida FLOAT,
    tb_c_cc_bt_circuito_desiquilibrado TINYINT NOT NULL,
    tb_c_cc_bt_tempo_livre TINYINT not null,
    tb_c_cc_bt_sobrecarga TINYINT not null,
    tb_c_cc_bt_curto_circuito TINYINT not null,
    tb_c_cc_bt_check_corrente_regulada TINYINT not null,
    tb_c_cc_bt_unipolar_checked enum('POT', 'SEC'),
    tb_c_cc_bt_uni_pot_value float,
    tb_c_cc_bt_uni_sec_value float,
    tb_c_cc_bt_uni_impares enum('1X3', '1X4'),
    tb_c_cc_bt_uni_pares enum('1X3', '1X4'),
    PRIMARY KEY(tb_c_cc_bt_id),
    FOREIGN KEY(tb_c_cc_bt_id_func_os) REFERENCES tb_funcao_os(tb_fos_id) ON DELETE CASCADE,
    UNIQUE KEY(tb_c_cc_bt_id_func_os)
);

CREATE TABLE IF NOT EXISTS tb_area_rev_control(
	tb_area_rc_id INT AUTO_INCREMENT,
	tb_area_rc_id_area INT NOT NULL,
	tb_area_rc_rev INT NOT NULL,
	PRIMARY KEY(tb_area_rc_id),
	FOREIGN KEY(tb_area_rc_id_area) REFERENCES tb_area(tb_area_id) on delete cascade,
	UNIQUE KEY(tb_area_rc_id_area)
);

CREATE TABLE if NOT EXISTS tb_lig_registros_saida(
	tb_lig_rs_id INT AUTO_INCREMENT,
	tb_lig_rs_id_lig INT NOT NULL,
	tb_lig_rs_id_rs INT NOT NULL,
	tb_lig_rs_nivel_tensao enum('BT', 'MT') not null,
	PRIMARY KEY(tb_lig_rs_id),
	FOREIGN KEY(tb_lig_rs_id_lig) REFERENCES tb_ligacao(tb_lig_id) ON DELETE CASCADE,
	UNIQUE KEY(tb_lig_rs_id_lig)
);

CREATE TABLE IF NOT EXISTS tb_importacao_acessorios(
    tb_imp_acess_id INT NOT NULL AUTO_INCREMENT,
    tb_imp_acess_id_os INT NOT NULL ,
    tb_imp_cod_acess VARCHAR(20) NOT NULL,
    PRIMARY KEY (tb_imp_acess_id),
    FOREIGN KEY (tb_imp_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id) on delete cascade
);

CREATE TABLE IF NOT EXISTS tb_importacao_sinais(
    tb_imp_sin_id INT NOT NULL AUTO_INCREMENT,
    tb_imp_sin_id_os INT NOT NULL ,
    tb_imp_cod_sinais VARCHAR(20) NOT NULL,
    PRIMARY KEY (tb_imp_sin_id),
    FOREIGN KEY (tb_imp_sin_id_os) REFERENCES tb_sinais_os(tb_sos_id) on delete cascade
);

CREATE TABLE IF NOT EXISTS tb_importacao_cabo_codigo(
    tb_imp_cod_id INT NOT NULL AUTO_INCREMENT,
    tb_imp_cod_id_fos INT NOT NULL,
    tb_imp_cod_unipolar VARCHAR(20) NOT NULL,
    tb_imp_cod_bipolar VARCHAR(20) NOT NULL,
    tb_imp_cod_tripolar VARCHAR(20) NOT NULL,
    tb_imp_cod_tetrapolar VARCHAR(20) NOT NULL,
    tb_imp_cod_pentapolar VARCHAR(20) NOT NULL,
    tb_imp_cod_shield VARCHAR(20) NOT NULL,
    PRIMARY KEY (tb_imp_cod_id),
    FOREIGN KEY (tb_imp_cod_id_fos) REFERENCES tb_funcao_os(tb_fos_id) on delete cascade
);

CREATE TABLE IF NOT EXISTS tb_importacao_cabos(
    tb_imp_cabos_id INT NOT NULL AUTO_INCREMENT,
    tb_imp_cabos_id_os INT NOT NULL,
    tb_imp_cabos_cod_terra VARCHAR(20) NOT NULL,
    tb_imp_cabos_cod_neutro VARCHAR(20) NOT NULL,
    PRIMARY KEY (tb_imp_cabos_id)
);

CREATE TABLE IF NOT EXISTS tb_importacao_terminais(
    tb_imp_term_id INT NOT NULL AUTO_INCREMENT,
    tb_imp_term_id_os INT NOT NULL,
    tb_imp_term_sec VARCHAR(20) NOT NULL,
    tb_imp_term_tipo_curto FLOAT NOT NULL,
    tb_imp_term_tipo_longo FLOAT NOT NULL,
    PRIMARY KEY (tb_imp_term_id),
    FOREIGN KEY (tb_imp_term_id_os) REFERENCES tb_os_projeto(tb_os_p_id),
    unique key(tb_imp_term_id_os)
);

CREATE TABLE IF NOT EXISTS tb_config_calc_cabos_mt(
    tb_config_cc_mt_id int auto_increment,
    tb_config_cc_mt_id_func int not null,
    tb_config_cc_mt_id_maneira_intall int not null,
    tb_config_cc_mt_id_class_tensao int not null,
    tb_config_cc_mt_id_cabo int not null,
    tb_config_cc_mt_id_blindagem int not null,
    tb_config_cc_mt_tipo_cabo varchar(30) not null,
    tb_config_cc_mt_id_temperatura int not null,
    tb_config_cc_mt_material enum('COBRE', 'ALUMINIO') not null,
    tb_config_cc_queda_tensao_max float not null,
    tb_config_cc_queda_tensao_max_partida float,
    tb_config_cc_mt_fator_agrupamento float not null,
    tb_config_cc_mt_icc float not null,
    tb_config_cc_mt_tempo_icc float not null,
    tb_config_cc_mt_id_sec_min int,
    tb_config_cc_mt_id_sec_max int,
    tb_config_cc_mt_numero_condutores int,
    tb_config_cc_mt_fator_profund float,
    tb_config_cc_mt_fator_resist float,
    tb_config_cc_mt_check_blind tinyint not null,
    tb_config_cc_mt_icc_terra float,
    tb_config_cc_mt_tempo_icc_terra float,
    primary key(tb_config_cc_mt_id),
    foreign key(tb_config_cc_mt_id_func) references tb_funcao_os(tb_fos_id) on delete cascade,
    unique key(tb_config_cc_mt_id_func)
);


CREATE TABLE IF NOT EXISTS tb_log_funcoes(
    tb_log_func_id INT NOT NULL AUTO_INCREMENT,
    tb_log_func_id_per INT NOT NULL,
    tb_log_func_id_func INT NOT NULL,
    tb_log_func_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
    tb_log_func_desc VARCHAR(250) NOT NULL,
    PRIMARY KEY (tb_log_func_id),
    FOREIGN KEY (tb_log_func_id_func) REFERENCES tb_funcao_geral(tb_fg_id) on delete cascade
);

CREATE TABLE IF NOT EXISTS tb_fabricantes_geral(
    tb_fabg_id int auto_increment,
    tb_fabg_nome varchar(80) not null,
    tb_fabg_desc varchar(200),
    primary key(tb_fabg_id),
    unique key(tb_fabg_nome)
);

create table if not exists tb_fabricantes_os(
    tb_fab_os_id int auto_increment,
    tb_fab_os_id_fabg int not null,
    tb_fab_os_id_os int not null,
    primary key(tb_fab_os_id),
    foreign key(tb_fab_os_id_fabg) references tb_fabricantes_geral(tb_fabg_id) on delete cascade,
    foreign key(tb_fab_os_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    unique key(tb_fab_os_id_fabg, tb_fab_os_id_os)
);

create table if not exists tb_tipo_cabo_folga(
    tb_tc_f_id int auto_increment,
    tb_tc_f_id_tc int not null,
    tb_tc_f_folga float not null,
    tb_tc_f_id_os int not null,
    primary key(tb_tc_f_id),
    foreign key(tb_tc_f_id_tc) references tb_tipo_cabo_funcao(tb_tc_f_id) on delete cascade,
    foreign key(tb_tc_f_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    unique key(tb_tc_f_id_tc, tb_tc_f_id_os)
);

create table if not exists tb_bobinas(
    tb_bobinas_id int auto_increment,
    tb_bobinas_id_class_isol int not null,
    tb_bobinas_id_isol int not null,
    tb_bobinas_id_sec int not null,
    tb_bobinas_coda1 varchar(80) not null,
    tb_bobinas_id_fabg int not null,
    tb_bobinas_comprimento float not null,
    tb_bobinas_formacao varchar(30) not null,
    tb_bobinas_tipo_formacao enum('SINAL/ACESSORIO', 'ALIMENTAÇÃO') not null,
    primary key(tb_bobinas_id),
    unique key (tb_bobinas_id_fabg, tb_bobinas_coda1, tb_bobinas_tipo_formacao),
    foreign key(tb_bobinas_id_class_isol) references tb_list_classe_isol(tb_list_ci_id) on delete cascade,
    foreign key(tb_bobinas_id_isol) references tb_isol(tb_isol_id) on delete cascade,
    foreign key(tb_bobinas_id_sec) references tb_secao_nominal_cabos(tb_sec_nc_id) on delete cascade,
    foreign key(tb_bobinas_id_fabg) references tb_fabricantes_geral(tb_fabg_id) on delete cascade
);


create table if not exists tb_tipo_doc_detalhes_tipicos(
    tb_td_dt_id int auto_increment,
    tb_td_dt_nome varchar(70) not null,
    primary key(tb_td_dt_id)
);

create table if not exists tb_documentos_detalhes_tipicos(
    tb_doc_dt_id int auto_increment,
    tb_doc_dt_id_os int not null,
    tb_doc_dt_id_tipo_doc int not null,
    tb_doc_dt_desc_doc varchar(200),
    tb_doc_dt_num_doc varchar(100) not null,
    tb_doc_dt_num_cliente varchar(100),
    tb_doc_dt_rev_a1 int not null,
    tb_doc_dt_rev_cliente int not null,
    tb_doc_dt_data datetime not null,
    tb_doc_dt_desc_rev varchar(200),
    tb_doc_dt_id_status int not null,
    tb_doc_dt_id_person_elab int not null,
    tb_doc_dt_id_person_verif int not null,
    tb_doc_dt_id_person_aprov int not null,
    primary key(tb_doc_dt_id),
    foreign key(tb_doc_dt_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_doc_dt_id_tipo_doc) references tb_tipo_doc_detalhes_tipicos(tb_td_dt_id) on delete cascade,
    foreign key(tb_doc_dt_id_status) references tb_status(tb_stt_id) on delete cascade,
    unique key(tb_doc_dt_id_os, tb_doc_dt_num_doc)
);

create table if not exists tb_documentos_detalhes_tipicos_sub_band(
    tb_doc_dt_sb_id int auto_increment not null,
    tb_doc_dt_sb_id_doc_dt int not null,
    tb_doc_dt_sb_nome_tipico varchar(100) not null,
    tb_doc_dt_sb_num_order int not null,
    tb_doc_dt_sb_rev varchar(100) not null,
    tb_doc_dt_sb_status enum('LIVRE', 'CONSOLIDADO') not null,
    tb_doc_dt_sb_tipo_suporte enum('SUP_BAND', 'BAND_ELET', 'TALAS', 'CHUMBADORES'),
    tb_doc_dt_sb_path_file text not null,
    tb_doc_dt_sb_descricao text,
    tb_doc_dt_sb_quant_total int not null,
    primary key (tb_doc_dt_sb_id),
    foreign key(tb_doc_dt_sb_id_doc_dt) references tb_documentos_detalhes_tipicos(tb_doc_dt_id) on delete cascade,
    unique key(tb_doc_dt_sb_id_doc_dt, tb_doc_dt_sb_nome_tipico)
);

create table if not exists tb_documentos_detalhes_tipicos_materiais(
    tb_doc_dt_mt_id int auto_increment not null,
    tb_doc_dt_mt_id_doc_sb int not null,
    tb_doc_dt_mt_matcode varchar(100) not null,
    tb_doc_dt_mt_quant float not null,
    primary key(tb_doc_dt_mt_id),
    foreign key (tb_doc_dt_mt_id_doc_sb) references tb_documentos_detalhes_tipicos_sub_band(tb_doc_dt_sb_id) on delete cascade,
    unique key (tb_doc_dt_mt_id_doc_sb, tb_doc_dt_mt_matcode)
);

create table if not exists tb_documentos_detalhes_tipicos_tabela_chumbs(
    tb_doc_dt_tc_id int auto_increment not null,
    tb_doc_dt_tc_id_doc_sb int not null,
    tb_doc_dt_tc_nome_tipicos varchar(100) not null,
    tb_doc_dt_tc_quant int not null,
    primary key(tb_doc_dt_tc_id),
    foreign key(tb_doc_dt_tc_id_doc_sb) references tb_documentos_detalhes_tipicos_sub_band(tb_doc_dt_sb_id) on delete cascade,
    unique key (tb_doc_dt_tc_id_doc_sb, tb_doc_dt_tc_nome_tipicos)
);

create table if not exists tb_documentos_detalhes_tipicos_map_table(
    tb_doc_dt_mt_id int auto_increment not null,
    tb_doc_dt_mt_id_doc_dt_sb int not null,
    tb_doc_dt_me_num_order int,
    tb_doc_dt_mt_gate varchar(100),
    tb_doc_dt_mt_l1 varchar(100),
    tb_doc_dt_mt_l2 varchar(100),
    tb_doc_dt_mt_h1 varchar(100),
    tb_doc_dt_mt_h2 varchar(100),
    tb_doc_dt_mt_d varchar(100),
    tb_doc_dt_mt_quant varchar(100),
    tb_doc_dt_mt_status enum('CONSOLIDADO', 'NOVO'),
    primary key(tb_doc_dt_mt_id),
    foreign key(tb_doc_dt_mt_id_doc_dt_sb) references tb_documentos_detalhes_tipicos_sub_band(tb_doc_dt_sb_id) on delete cascade,
    unique key(tb_doc_dt_mt_id_doc_dt_sb, tb_doc_dt_mt_gate)
);


create table if not exists tb_notas_doc_detalhes_tipicos(
    tb_notas_doc_dt_id int auto_increment,
    tb_notas_doc_dt_id_doc int not null,
    tb_notas_doc_dt_nota varchar(250) not null,
    primary key(tb_notas_doc_dt_id),
    foreign key(tb_notas_doc_dt_id_doc) references tb_documentos_detalhes_tipicos(tb_doc_dt_id) on delete cascade,
    unique key(tb_notas_doc_dt_id_doc, tb_notas_doc_dt_nota)
);


create table if not exists tb_blocks_tipicos_insercao(
    tb_blocks_in_id int auto_increment,
    tb_blocks_in_bloco ENUM('CABEÇALHO', 'CELULA', 'TAG', 'LINHA', 'CORPO', 'INDICADOR','CHUMB_CABECALHO','CHUMB_LINHA','INDICE_LINHA','AMEBA', 'AMEBA_LINHA', 'LINHA_CANCELADO') not null,
    tb_blocks_in_file varchar(255),
    tb_blocks_in_img varchar(255),
    tb_blocks_in_altura float,
    tb_blocks_in_largura float,
    primary key(tb_blocks_in_id),
    unique key(tb_blocks_in_bloco)
);

create table if not exists tb_gerenciar_tipicos_areas(
    tb_gt_areas_id int auto_increment,
    tb_gt_areas_nome varchar(100) not null,
    tb_gt_areas_desc varchar(50),
    primary key(tb_gt_areas_id),
    unique key(tb_gt_areas_nome)
);

create table if not exists tb_gerenciar_tipicos_materiais(
    tb_gt_mat_id int auto_increment,
    tb_gt_mat_nome varchar(100) not null,
    tb_gt_mat_desc varchar(240) not null,
    primary key(tb_gt_mat_id),
    unique key(tb_gt_mat_nome)
);

create table if not exists tb_gerenciar_tipicos_grupos(
    tb_gt_gp_id int auto_increment,
    tb_gt_gp_nome varchar(240) not null,
    tb_gt_gp_tipo_grupo ENUM('NORMAL','FIXACAO','NIVEIS','UNITARIO', 'TALAS') not null,
    primary key(tb_gt_gp_id),
    unique key(tb_gt_gp_nome)
);

create table if not exists tb_gerenciar_tipicos_gps_bandejas(
    tb_gt_gp_band_id int auto_increment,
    tb_gt_gp_band_tipo enum('BANDEJA', 'ELETROCALHA') not null,
    tb_gt_gp_band_vista_planta tinyint not null,
    tb_gt_gp_band_nome varchar(80) not null,
    tb_gt_gp_fixacao enum('PERFIL', 'PERFILADO') not null,
    primary key(tb_gt_gp_band_id),
    unique key(tb_gt_gp_band_nome)
);

create table if not exists tb_gerenciar_tipicos_mats_gp(
    tb_gt_mt_gp_id int auto_increment,
    tb_gt_mt_gp_id_mat int not null,
    tb_gt_mt_gp_id_gp int,
    tb_gt_mt_gp_id_gp_band int,
    tb_gt_mt_gp_quant float,
    primary key(tb_gt_mt_gp_id),
    foreign key(tb_gt_mt_gp_id_mat) references tb_gerenciar_tipicos_materiais(tb_gt_mat_id) on delete cascade,
    foreign key(tb_gt_mt_gp_id_gp) references tb_gerenciar_tipicos_grupos(tb_gt_gp_id) on delete cascade,
    foreign key(tb_gt_mt_gp_id_gp_band) references tb_gerenciar_tipicos_gps_bandejas(tb_gt_gp_band_id) on delete cascade,
    unique key(tb_gt_mt_gp_id_mat, tb_gt_mt_gp_id_gp, tb_gt_mt_gp_id_gp_band)
);

create table if not exists tb_gerenciar_tipicos_mats_codes(
    tb_gt_mt_cd_id int auto_increment,
    tb_gt_mt_cd_id_area int not null,
    tb_gt_mt_cd_id_os int not null,
    tb_gt_mt_cd_id_mat int not null,
    tb_gt_mt_cd_cod_mat varchar(60) not null,
    primary key(tb_gt_mt_cd_id),
    foreign key(tb_gt_mt_cd_id_area) references tb_gerenciar_tipicos_areas(tb_gt_areas_id) on delete cascade,
    foreign key(tb_gt_mt_cd_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_gt_mt_cd_id_mat) references tb_gerenciar_tipicos_materiais(tb_gt_mat_id) on delete cascade,
    unique key(tb_gt_mt_cd_id_area, tb_gt_mt_cd_id_os, tb_gt_mt_cd_id_mat)
);

CREATE TABLE IF NOT EXISTS tb_blocks_tipicos_band_elet(
    tb_block_tip_be_id INT NOT NULL AUTO_INCREMENT,
    tb_block_tip_be_hight FLOAT NOT NULL,
    tb_block_tip_be_width FLOAT NOT NULL,
    tb_block_tip_be_name VARCHAR(255) NOT NULL,
    tb_block_tip_be_x_ini_blk float not null,
    tb_block_tip_be_y_ini_blk float not null,
    tb_block_tip_be_type enum('BANDEJA', 'ELETROCALHA') NOT NULL,
    tb_block_tip_be_first_blk int NOT NULL,
    tb_block_tip_be_first_blk_x FLOAT NOT NULL,
    tb_block_tip_be_first_blk_y FLOAT NOT NULL,
    tb_block_tip_be_path_dwg text not null,
    tb_block_tip_be_path_img text not null,
    PRIMARY KEY (tb_block_tip_be_id),
    UNIQUE KEY (tb_block_tip_be_name)
);

create table if not exists tb_gt_templates(
    tb_gt_tem_id int auto_increment,
    tb_gt_tem_file varchar(255) not null,
    tb_gt_tem_tipico varchar(80) not null,
    tb_gt_tem_img_template varchar(255) not null,
    tb_gt_tem_x_footer float not null,
    tb_gt_tem_y_footer float not null,
    tb_gt_tem_x_table float not null,
    tb_gt_tem_y_table float not null,
    tb_gt_tem_x_logo float not null,
    tb_gt_tem_y_logo float not null,
    tb_gt_tem_chumbs VARCHAR(100),
    tb_gt_tem_quant_chumbs int not null,
    tb_gt_tem_vista_planta int,
    tb_gt_tem_fixacao enum('PERFIL', 'PERFILADO') null,
    primary key(tb_gt_tem_id),
    unique key(tb_gt_tem_tipico)
);

create table if not exists tb_gt_templates_mats(
    tb_gt_tem_mt_id int auto_increment,
    tb_gt_tem_mt_id_file int not null,
    tb_gt_tem_mt_id_mat int not null,
    tb_gt_tem_mt_mat_num int not null,
    tb_gt_tem_mt_id_gp int not null,
    tb_gt_tem_mt_qnt_gp int,
    primary key(tb_gt_tem_mt_id),
    foreign key(tb_gt_tem_mt_id_file) references tb_gt_templates(tb_gt_tem_id) on delete cascade,
    foreign key(tb_gt_tem_mt_id_gp) references tb_gerenciar_tipicos_grupos(tb_gt_gp_id) on delete cascade,
    foreign key(tb_gt_tem_mt_id_mat) references tb_gerenciar_tipicos_materiais(tb_gt_mat_id) on delete cascade,
    unique key(tb_gt_tem_mt_id_file, tb_gt_tem_mt_mat_num, tb_gt_tem_mt_id_gp)
);

create table if not exists tb_gt_manage_tags_templates(
    tb_gt_manage_tag_tem_id int auto_increment,
    tb_gt_manage_tag_tem_codigo int not null,
    tb_gt_manage_tag_tem_bloco int not null,
    primary key(tb_gt_manage_tag_tem_id),
    unique key(tb_gt_manage_tag_tem_codigo, tb_gt_manage_tag_tem_bloco)
);

create table if not exists tb_controle_tipicos_os(
    tb_ct_os_id int auto_increment,
    tb_ct_os_id_os int not null,
    tb_ct_os_sus enum('PERFIS DE FIXAÇÃO', 'PERFIS DE SUSTENTAÇÃO', 'FIXAÇÃO DE BANDEJA', 'FIXAÇÃO DO SUPORTE', 'FIXAÇÃO ENTRE PERFILADOS') not null,
    tb_ct_os_id_item int,
    tb_ct_os_id_tipo int not null,
    primary key(tb_ct_os_id),
    foreign key(tb_ct_os_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_ct_os_id_item) references tb_gerenciar_tipicos_items_sus_fix(tb_gt_items_sus_fix_id) on delete cascade,
    foreign key(tb_ct_os_id_tipo) references tb_gerenciar_tipicos_tipos_sus_fix(tb_gt_sus_fix_id) on delete cascade,
    unique key(tb_ct_os_id_os, tb_ct_os_sus)
);

CREATE TABLE if NOT EXISTS tb_area_tipicos_forca (
    tb_area_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_area_tip_identify varchar(5)  NOT NULL ,
    tb_area_tip_desc varchar(50)  NOT NULL ,
    tb_area_tip_motora boolean  NOT NULL ,
    PRIMARY KEY (tb_area_tip_id)
);

CREATE TABLE if NOT EXISTS tb_tipos_materiais_forca(
    tb_tm_fc_id int auto_increment,
    tb_tm_fc_nome varchar(150) not null,
    tb_tm_fc_fix enum('MATERIAL DE FIXAÇÃO', 'BUCHA DE FIXAÇÃO', 'FIXAÇÃO PEDESTAL', 'MATERIAL ELETROCALHA', 'ELETRODUTO', 'MATERIAL PERFILADO FIXAÇÃO') not null,
    primary key(tb_tm_fc_id),
    unique key(tb_tm_fc_nome)
);

CREATE TABLE if NOT EXISTS tb_materiais_forca(
    tb_mat_fc_id int auto_increment,
    tb_mat_fc_id_os int not null,
    tb_mat_fc_id_area int not null,
    tb_mat_fc_id_tipo_mat int not null,
    tb_mat_fc_code varchar(80) not null,
    tb_mat_fc_quant int not null,
    primary key(tb_mat_fc_id),
    foreign key(tb_mat_fc_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_mat_fc_id_area) references tb_area_tipicos_forca(tb_area_tip_id) on delete cascade,
    foreign key(tb_mat_fc_id_tipo_mat) references tb_tipos_materiais_forca(tb_tm_fc_id) on delete cascade,
    unique key(tb_mat_fc_id_os, tb_mat_fc_id_area, tb_mat_fc_id_tipo_mat)
);

CREATE TABLE if NOT EXISTS tb_acessorios_tipicos_forca (
    tb_acess_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_acess_tip_identify varchar(5)  NOT NULL ,
    tb_acess_tip_desc varchar(255)  NOT NULL ,
    tb_acess_tip_motora boolean  NOT NULL ,
    PRIMARY KEY (tb_acess_tip_id)
);

CREATE TABLE if NOT EXISTS tb_alim_tipicos_forca (
    tb_alim_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_alim_tip_identify varchar(5)  NOT NULL ,
    tb_alim_tip_desc varchar(50)  NOT NULL ,
    tb_alim_tip_dependency int  NOT NULL ,
    PRIMARY KEY (tb_alim_tip_id),
    FOREIGN KEY (tb_alim_tip_dependency) REFERENCES tb_acessorios_tipicos_forca(tb_acess_tip_id) on delete cascade
);

CREATE TABLE if NOT EXISTS tb_diameter_eletroduct_tipicos_forca (
    tb_diameter_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_diameter_tip_identify varchar(5)  NOT NULL ,
    tb_diameter_tip_desc varchar(50)  NOT NULL ,
    PRIMARY KEY (tb_diameter_tip_id)
);

CREATE TABLE if NOT EXISTS tb_materiat_acessorio_tipicos_forca (
    tb_mat_acess_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_mat_acess_tip_identify varchar(5)  NOT NULL ,
    tb_mat_acess_tip_desc varchar(50)  NOT NULL ,
    tb_mat_acess_tip_dependency int  NOT NULL ,
    PRIMARY KEY (tb_mat_acess_tip_id),
    FOREIGN KEY (tb_mat_acess_tip_dependency) REFERENCES tb_acessorios_tipicos_forca(tb_acess_tip_id) on delete cascade
);

CREATE TABLE if NOT EXISTS tb_bitola_caixa_ligacao_tipicos_forca (
    tb_bit_fix_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_bit_caixa_tip_identify varchar(5)  NOT NULL ,
    tb_bit_caixa_tip_desc varchar(50)  NOT NULL ,
    tb_bit_caixa_tip_rosca varchar(10)  NOT NULL ,
    PRIMARY KEY (tb_bit_caixa_tip_id)
);

CREATE TABLE if NOT EXISTS tb_tipo_rosca_tipicos_forca (
    tb_tipo_rosca_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_tipo_rosca_tip_identify varchar(5)  NOT NULL ,
    tb_tipo_rosca_tip_desc varchar(100)  NOT NULL ,
    tb_tipo_rosca_tip_motora varchar(10)  NOT NULL ,
    PRIMARY KEY (tb_tipo_rosca_tip_id)
);

CREATE TABLE if NOT EXISTS tb_rosca_eletroduto_tipicos_forca (
    tb_rosca_elet_tip_id int AUTO_INCREMENT NOT NULL ,
    tb_rosca_elet_tip_indentify varchar(5)  NOT NULL ,
    tb_rosca_elet_tip_desc varchar(100)  NOT NULL ,
    tb_rosca_elet_tip_dependency int  NOT NULL ,
    PRIMARY KEY (tb_rosca_elet_tip_id)
);

CREATE TABLE if NOT EXISTS tb_info_cabos_secao_mm_diam_externo (
    tb_info_cabo_sec_diam_ext_id INT AUTO_INCREMENT NOT NULL ,
    tb_info_cabo_sec_diam_ext_secao INT NOT NULL,
    tb_info_cabo_sec_diam_ext_valor FLOAT NOT NULL ,
    tb_info_cabo_sec_diam_ext_formacao ENUM('1 x 1', '1 x 2', '1 x 3', '1 x 4', '1 x 3 + sh', '1 x 5') NOT NULL,
    PRIMARY KEY (tb_info_cabo_sec_diam_ext_id),
    FOREIGN KEY (tb_info_cabo_sec_diam_ext_secao) REFERENCES tb_info_cabos_secao_mm2(tb_info_cabo_sec_id) on delete cascade
)

CREATE TABLE if NOT EXISTS tb_info_cabos_diam_nominal (
    tb_info_cabo_diam_nom_id INT AUTO_INCREMENT NOT NULL ,
    tb_info_cabo_diam_nom_desc ENUM('20 (3/4")', '25 (1")', '40 (1.1/2")', '50 (2")','65 (2.1/2")','80 (3")', '100 (4")') NOT NULL,
    PRIMARY KEY (tb_info_cabo_diam_nom_id)
);

CREATE TABLE if NOT EXISTS tb_info_cabos_eletroduto_aco_carbono_galv (
    tb_info_cabo_elet_aco_carb_id INT AUTO_INCREMENT NOT NULL ,
    tb_info_cabo_elet_aco_carb_interno FLOAT NOT NULL,
    tb_info_cabo_elet_aco_carb_externo FLOAT NOT NULL ,
    tb_info_cabo_elet_aco_carb_diam_nominal INT NOT NULL,
    PRIMARY KEY (tb_info_cabo_elet_aco_carb_id),
    FOREIGN KEY (tb_info_cabo_elet_aco_carb_diam_nominal) REFERENCES tb_info_cabos_diam_nominal(tb_info_cabo_diam_nom_id) on delete cascade
);


CREATE TABLE IF NOT EXISTS tb_lst_mat_tipo_materiais(
    tb_lst_mat_tipo_mater_id int auto_increment,
    tb_lst_mat_tipo_mater_nome varchar(50) not null unique,
    tb_lst_mat_tipo_mater_desc varchar(300),
    primary key(tb_lst_mat_tipo_mater_id)
);

CREATE TABLE IF NOT EXISTS tb_lst_mat_tipo_tampas(
    tb_lst_mat_tipo_tamp_id int auto_increment,
    tb_lst_mat_tipo_tamp_nome varchar(50) not null unique,
    tb_lst_mat_tipo_tamp_desc varchar(300),
    primary key(tb_lst_mat_tipo_tamp_id)
);


CREATE TABLE if NOT EXISTS tb_lst_mat_talas(
    tb_lst_mat_t_id int auto_increment,
    tb_lst_mat_t_id_os int not null,
    tb_lst_mat_t_id_tipo_material int not null,
    tb_lst_mat_t_tala ENUM('RETA', 'ARTICULADA', 'SIMPLES') not null,
    tb_lst_mat_t_band_ele ENUM('BANDEJA','ELETROCALHA') not null,
    primary key(tb_lst_mat_t_id),
    foreign key(tb_lst_mat_t_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_lst_mat_t_id_tipo_material) references tb_lst_mat_tipo_materiais(tb_lst_mat_tipo_mater_id) on delete cascade,
    unique key(tb_lst_mat_t_id_os, tb_lst_mat_t_tala, tb_lst_mat_t_band_ele)
);


CREATE TABLE if NOT EXISTS tb_lst_mat_talas_mats_adc(
    tb_lst_mat_talas_mats_adc_id int auto_increment,
    tb_lst_mat_talas_mats_adc_id_tala int not null,
    tb_lst_mat_talas_mats_adc_code varchar(80) not null,
    tb_lst_mat_talas_mats_adc_quant int not null,
    primary key(tb_lst_mat_talas_mats_adc_id),
    foreign key(tb_lst_mat_talas_mats_adc_id_tala) references tb_lst_mat_talas(tb_lst_mat_t_id) on delete cascade,
    unique key(tb_lst_mat_talas_mats_adc_id_tala, tb_lst_mat_talas_mats_adc_code)
);

CREATE TABLE if NOT EXISTS tb_lst_mat_talas_filtros(
    tb_lst_mat_tf_id int auto_increment,
    tb_lst_mat_tf_id_tala int not null,
    tb_lst_mat_tf_code varchar(80) not null,
    primary key(tb_lst_mat_tf_id),
    foreign key(tb_lst_mat_tf_id_tala) references tb_lst_mat_talas(tb_lst_mat_t_id) on delete cascade,
    unique key(tb_lst_mat_tf_id_tala, tb_lst_mat_tf_code)
);

CREATE TABLE if NOT EXISTS tb_info_cabos_conectores(
    tb_info_cabo_conect_id INT auto_increment,
    tb_info_cabo_conect_desc VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_info_cabo_conect_id)
);

CREATE TABLE if NOT EXISTS tb_info_cabos_buchas(
    tb_info_cabo_buchas_id INT auto_increment,
    tb_info_cabo_buchas_desc VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_info_cabo_buchas_id)
);

CREATE TABLE if NOT EXISTS tb_info_cabos_grampo_u(
    tb_info_cabo_grampo_id INT auto_increment,
    tb_info_cabo_grampo_desc VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_info_cabo_grampo_id)
);

CREATE TABLE if NOT EXISTS tb_info_cabos_flexiveis(
    tb_info_cabo_flex_id INT auto_increment,
    tb_info_cabo_flex_desc VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_info_cabo_flex_id)
);

CREATE TABLE if NOT EXISTS tb_lst_mat_g_mat_filtros(
    tb_lst_mat_g_mat_ft_id int auto_increment,
    tb_lst_mat_g_mat_ft_id_tala int not null,
    tb_lst_mat_g_mat_ft_filter_name varchar(80) not null,
    tb_lst_mat_g_mat_ft_qnt_talas int not null,
    primary key(tb_lst_mat_g_mat_ft_id),
    foreign key(tb_lst_mat_g_mat_ft_id_tala) references tb_lst_mat_talas(tb_lst_mat_t_id) on delete cascade,
    unique key(tb_lst_mat_g_mat_ft_id_tala, tb_lst_mat_g_mat_ft_filter_name)
);

CREATE TABLE if NOT EXISTS tb_lst_mat_g_mat_filhos_filtros(
    tb_lst_mat_g_mat_ff_id int auto_increment,
    tb_lst_mat_g_mat_ff_id_ft int not null,
    tb_lst_mat_g_mat_ff_nome varchar(80) not null,
    primary key(tb_lst_mat_g_mat_ff_id),
    foreign key(tb_lst_mat_g_mat_ff_id_ft) references tb_lst_mat_g_mat_filtros(tb_lst_mat_g_mat_ft_id) on delete cascade
);

CREATE TABLE if NOT EXISTS tb_lst_mat_de_para_tampas(
    tb_lst_mat_dpt_id int auto_increment,
    tb_lst_mat_dpt_id_tipo_tamp int not null,
    tb_lst_mat_dpt_band_ele enum('BANDEJA','ELETROCALHA') not null,
    tb_lst_mat_dpt_cod varchar(80) not null,
    tb_lst_mat_dpt_cod_tampa varchar(80) not null,
    tb_lst_mat_dpt_presilha varchar(80) not null,
    tb_lst_mat_dpt_quant float not null,
    primary key(tb_lst_mat_dpt_id),
    foreign key(tb_lst_mat_dpt_id_tipo_tamp) references tb_lst_mat_tipo_tampas(tb_lst_mat_tipo_tamp_id) on delete cascade
);



CREATE TABLE IF NOT EXISTS tb_plano_de_corte_cabos_lixeira (
  tb_plano_corte_cabos_id int NOT NULL AUTO_INCREMENT,
  tb_plano_corte_cabos_id_bobina int NOT NULL,
  tb_plano_corte_cabos_desc varchar(100) NOT NULL,
  PRIMARY KEY (tb_plano_corte_cabos_id),
  FOREIGN KEY (tb_plano_corte_cabos_id_bobina) REFERENCES tb_plano_de_corte_area(tb_plano_corte_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_gt_files_talas_chumb(
    tb_gt_ftc_id int auto_increment,
    tb_gt_ftc_tipo enum('TALAS', 'CHUMBADORES', 'BAND_ELET') not null,
    tb_gt_ftc_dir_dwg varchar(255) not null,
    tb_gt_ftc_img_dwg varchar(255) not null,
    tb_gt_ftc_rodape_x float not null,
    tb_gt_ftc_rodape_y float not null,
    tb_gt_ftc_tabela_x float not null,
    tb_gt_ftc_tabela_y float not null,
    tb_gt_ftc_logo_x float not null,
    tb_gt_ftc_logo_y float not null,
    primary key(tb_gt_ftc_id)
);

create table if not exists tb_gt_talas_group(
    tb_gt_ta_gr_id int auto_increment,
    tb_gt_ta_gr_id_gt_ftc int not null,
    tb_gt_ta_gr_id_gt_gp int not null,
    primary key(tb_gt_ta_gr_id),
    foreign key (tb_gt_ta_gr_id_gt_ftc) references tb_gt_files_talas_chumb(tb_gt_ftc_id) on delete cascade,
    foreign key (tb_gt_ta_gr_id_gt_gp) references tb_gerenciar_tipicos_grupos(tb_gt_gp_id) on delete cascade,
    unique key(tb_gt_ta_gr_id_gt_ftc)
);

CREATE TABLE IF NOT EXISTS tb_gt_talas_os(
    tb_gt_t_os_id int auto_increment,
    tb_gt_t_os_id_os int not null,
    tb_gt_t_os_id_tala int not null,
    primary key(tb_gt_t_os_id),
    foreign key(tb_gt_t_os_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_gt_t_os_id_tala) references tb_gt_files_talas_chumb(tb_gt_ftc_id) on delete cascade
);


CREATE TABLE IF NOT EXISTS tb_gt_chumbs_os(
    tb_gt_c_os_id int auto_increment,
    tb_gt_c_os_id_os int not null,
    tb_gt_c_os_id_chumb int not null,
    tb_gt_c_os_type enum('CHUMBADORES', 'BAND_ELET'),
    primary key(tb_gt_c_os_id),
    foreign key(tb_gt_c_os_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_gt_t_os_id_chumb) references tb_gt_files_talas_chumb(tb_gt_ftc_id) on delete cascade
);

CREATE TABLE IF NOT EXISTS tb_gt_chumbs_os(
    tb_gt_c_os_id int auto_increment,
    tb_gt_c_os_id_os int not null,
    tb_gt_c_os_id_chumb int not null,
    tb_gt_c_os_type enum('CHUMBADORES', 'BAND_ELET'),
    primary key(tb_gt_c_os_id),
    foreign key(tb_gt_c_os_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_gt_t_os_id_chumb) references tb_gt_files_talas_chumb(tb_gt_ftc_id) on delete cascade
);

create table if not exists tb_gp_band_elet(
    tb_gp_be_id int auto_increment NOT NULL,
    tb_gp_be_id_gt_ftc INT NOT NULL,
    tb_gp_be_id_gps_band INT NOT NULL,
    PRIMARY KEY(tb_gp_be_id),
    UNIQUE KEY (tb_gp_be_id_gt_ftc),
    foreign key(tb_gp_be_id_gt_ftc) references tb_gt_files_talas_chumb(tb_gt_ftc_id) on delete cascade,
    foreign key(tb_gp_be_id_gps_band) references tb_gerenciar_tipicos_gps_bandejas(tb_gt_gp_band_id) on delete cascade
);

create table if not exists tb_gp_mat_band_elet(
    tb_gp_mbe_id INT auto_increment NOT NULL,
    tb_gp_mbe_id_gt_be INT NOT NULL,
    tb_gp_mbe_item_number INT,
    tb_gp_mbe_id_gt_mat INT NOT NULL,
    PRIMARY KEY(tb_gp_mbe_id),
    foreign key(tb_gp_mbe_id_gt_be) references tb_gp_band_elet(tb_gp_be_id) on delete cascade,
    foreign key(tb_gp_mbe_id_gt_mat) references tb_gerenciar_tipicos_materiais(tb_gt_mat_id) on delete cascade
);

CREATE TABLE IF NOT EXISTS tb_revisao_lista_cabos(
    tb_rev_lc_id int auto_increment,
    tb_rev_lc_circuito varchar(100) NOT NULL,
    tb_rev_lc_potencia varchar(100),
    tb_rev_lc_tensao varchar(100),
    tb_rev_lc_bobina varchar(100),
    tb_rev_lc_classe_isolacao = varchar(100),
    tb_rev_lc_tipo_isolacao_cabo varchar(100),
    tb_rev_lc_formacao varchar(100),
    tb_rev_lc_secao varchar(100),
    tb_rev_lc_veia varchar(100),
    tb_rev_lc_origem varchar(100) NOT NULL,
    tb_rev_lc_destino varchar(100) NOT NULL,
    tb_rev_lc_cub_gav_orig varchar(100),
    tb_rev_lc_cub_gav_dest varchar(100),
    tb_rev_lc_cub_distancia varchar(100),
    tb_rev_lc_cub_rota text,
    tb_rev_lc_notas varchar(100),
    tb_rev_lc_nome_aba varchar(100),
    tb_rev_lc_rev int NOT NULL,
    tb_rev_lc_datetime datetime NOT NULL,
    tb_rev_lc_id_area int NOT NULL,
    tb_rev_lc_id_os int NOT NULL
    primary key(tb_rev_lc_id),
    foreign key(tb_rev_lc_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_rev_lc_id_area) references tb_area(tb_area_id) on delete cascade,
    unique key(tb_rev_lc_id_area, tb_rev_lc_id_os, tb_rev_lc_circuito, tb_rev_lc_origem, tb_rev_lc_destino, tb_rev_lc_rev)

);


CREATE TABLE IF NOT EXISTS tb_arquivos_ponto_consolidacao_lista_cabos(
    tb_arq_con_lc_id INT NOT NULL AUTO_INCREMENT,
    tb_arq_con_lc_id_os INT NOT NULL,
    tb_arq_con_lc_id_area INT NOT NULL,
    tb_arq_con_lc_rev_consolidacao INT NOT NULL,
    tb_arq_con_lc_path_file text,
    primary key(tb_arq_con_lc_id),
    foreign key(tb_arq_con_lc_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_arq_con_lc_id_area) references tb_area(tb_area_id) on delete cascade,
    unique key(tb_arq_con_lc_rev_consolidacao, tb_arq_con_lc_id_area)
);


CREATE TABLE IF NOT EXISTS tb_rev_lista_cabos(
    tb_rev_lc_id int auto_increment,
    tb_rev_lc_id_lig INT NOT NULL,
    tb_rev_lc_circuito varchar(100) NOT NULL,
    tb_rev_lc_circuito_alt varchar(100) NOT NULL,
    tb_rev_lc_potencia varchar(100),
    tb_rev_lc_tensao varchar(100),
    tb_rev_lc_bobina varchar(100),
    tb_rev_lc_classe_isolacao varchar(100),
    tb_rev_lc_tipo_isolacao_cabo varchar(100),
    tb_rev_lc_formacao varchar(100),
    tb_rev_lc_secao varchar(100),
    tb_rev_lc_veia varchar(100),
    tb_rev_lc_origem varchar(100) NOT NULL,
    tb_rev_lc_destino varchar(100) NOT NULL,
    tb_rev_lc_cub_gav_orig varchar(100),
    tb_rev_lc_cub_gav_dest varchar(100),
    tb_rev_lc_distancia varchar(100),
    tb_rev_lc_regua_origem varchar(100),
    tb_rev_lc_regua_destino varchar(100),
    tb_rev_lc_borne_origem varchar(100),
    tb_rev_lc_borne_destino varchar(100),
    tb_rev_lc_rota text,
    tb_rev_lc_notas varchar(100),
    tb_rev_lc_nome_aba varchar(100),
    tb_rev_lc_rev_lista int,
    tb_rev_lc_rev_consolidado int NOT NULL,
    tb_rev_lc_datetime datetime NOT NULL,
    tb_rev_lc_id_area int NOT NULL,
    tb_rev_lc_id_os int NOT NULL,
    primary key(tb_rev_lc_id),
    foreign key(tb_rev_lc_id_os) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_rev_lc_id_area) references tb_area(tb_area_id) on delete cascade,
    unique key(tb_rev_lc_id_area, tb_rev_lc_id_lig, tb_rev_lc_circuito_alt, tb_rev_lc_rev_consolidado)
);

create table if not exists tb_dados_documentos_lista_cabos(
    tb_ddlc_id int not null auto_increment,
    tb_ddlc_id_area INT NOT NULL,
    tb_ddlc_n_doc_a1 VARCHAR(200) NOT NULL,
    tb_ddlc_n_doc_cliente VARCHAR(200),
    tb_ddlc_n_rev_a1 varchar(10),
    tb_ddlc_n_rev_cliente varchar(10),
    tb_ddlc_path_capa text,
    tb_ddlc_path_templates text,
    primary key(tb_ddlc_id),
    foreign key(tb_ddlc_id_area) references tb_area(tb_area_id),
    unique key(tb_ddlc_id_area)
);

create table if not exists tb_dados_documentos_lista_material(
    tb_ddlm_id int not null auto_increment,
    tb_ddlm_id_area INT NOT NULL,
    tb_ddlm_n_doc_a1 VARCHAR(200) NOT NULL,
    tb_ddlm_n_doc_cliente VARCHAR(200),
    tb_ddlm_n_rev_a1 varchar(10),
    tb_ddlm_n_rev_cliente varchar(10),
    tb_ddlm_path_capa text,
    tb_ddlm_path_templates text,
    primary key(tb_ddlm_id),
    foreign key(tb_ddlm_id_area) references tb_area(tb_area_id),
    unique key(tb_ddlm_id_area, tb_ddlm_n_doc_a1)
);

CREATE TABLE IF NOT EXISTS tb_acessorios_names_standard(
    tb_ac_name_id INT not null auto_increment,
    tb_ac_name_std VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_ac_name_id),
    UNIQUE KEY(tb_ac_name_std)
);

CREATE TABLE IF NOT EXISTS tb_acessorios_names_os(
    tb_ac_name_os_id INT not null auto_increment,
    tb_ac_name_os_id_ac_name INT NOT NULL,
    tb_ac_name_os_id_acess INT NOT NULL,
    tb_ac_name_os_id_os_p INT NOT NULL,
    tb_ac_name_os_altura FLOAT NOT NULL,
    tb_ac_name_os_largura FLOAT NOT NULL,
    tb_ac_name_os_img VARCHAR(255) NOT NULL,
    tb_ac_name_os_path VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_ac_name_os_id),
    FOREIGN KEY(tb_ac_name_os_id_ac_name) REFERENCES tb_acessorios_names_standard(tb_ac_name_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_ac_name_os_id_acess) REFERENCES tb_acessorios(tb_acess_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_ac_name_os_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS tb_equipamentos_names_os(
    tb_equip_name_os_id INT not null auto_increment,
    tb_equip_name_os_id_os_p  INT not NULL,
    tb_equip_name_os_id_fg INT not NULL,
	 tb_equip_name_fg_name_resul VARCHAR(255) NOT NULL,
	 tb_equip_name_img  TEXT NOT NULL,
    tb_equip_name_os_path TEXT NOT NULL,

    PRIMARY KEY(tb_equip_name_os_id),
    UNIQUE KEY(tb_equip_name_os_id_os_p, tb_equip_name_os_id_fg, tb_equip_name_fg_name_resul),
    FOREIGN KEY(tb_equip_name_os_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_equip_name_os_id_fg) REFERENCES tb_funcao_geral(tb_fg_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_sinais_names_os(
    tb_sig_name_os_id INT not null auto_increment,
    tb_sig_name_os_id_os_p  INT not NULL,
    tb_sig_name_os_id_fg INT not NULL,
    tb_sig_name_img TEXT NOT NULL,
    tb_sig_name_os_path TEXT NOT NULL,

    PRIMARY KEY(tb_sig_name_os_id),
    UNIQUE KEY(tb_sig_name_os_id_os_p, tb_sig_name_os_id_fg),
    FOREIGN KEY(tb_sig_name_os_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_sig_name_os_id_fg) REFERENCES tb_funcao_geral(tb_fg_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_templetes_di_names_os(
    tb_templete_name_os_id INT not null auto_increment,
    tb_templete_name_id_os_p  INT not NULL,
    tb_template_name_id_templates_di_names_os INT NOT NULL,
    tb_templete_name_os_path VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_templete_name_os_id),
    UNIQUE KEY(tb_templete_name_id_os_p, tb_template_name_id_templates_di_names_os),
    FOREIGN KEY(tb_templete_name_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_template_name_id_templates_di_names_os) REFERENCES tb_templates_names_di_standard(tb_template_name_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_templates_names_di_standard(
    tb_template_name_id INT not null auto_increment,
    tb_template_name_std VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_template_name_id),
    UNIQUE KEY(tb_template_name_std)
);


CREATE TABLE IF NOT EXISTS tb_templetes_geral_di_os(

    tb_temp_geral_di_os_id INT not null auto_increment,
    tb_temp_geral_di_os_id_os_p  INT not NULL,
    tb_temp_geral_di_tipo ENUM('CAPA', 'ÍNDICE', 'LOGO A1', 'LOGO CLIENTE') NOT NULL,
    tb_temp_geral_di_os_path VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_temp_geral_di_os_id),
    UNIQUE KEY(tb_temp_geral_di_os_id_os_p, tb_temp_geral_di_tipo),
    FOREIGN KEY(tb_temp_geral_di_os_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_status_geracao_cabo_file(
    tb_sgcf_id int not null auto_increment,
    tb_sgcf_id_os_p INT NOT NULL,
    tb_sgcf_id_area INT NOT NULL,
    tb_sgcf_path_file text,
    primary key(tb_sgcf_id),
    foreign key(tb_sgcf_id_os_p) references tb_os_projeto(tb_os_p_id) on delete cascade,
    foreign key(tb_sgcf_id_area) references tb_area(tb_area_id) on delete cascade,
    unique key(tb_sgcf_id_os_p, tb_sgcf_id_area)

);


CREATE TABLE IF NOT EXISTS tb_cabecalho_din(

    tb_cabe_din_id INT not null auto_increment,
    tb_cabe_din_id_os_p INT not NULL,
    tb_cabe_din_id_eq_ele INT not NULL,
	 tb_cabe_din_num_a1 VARCHAR(255) NOT NULL,
	 tb_cabe_din_rev_a1 VARCHAR(255) NOT NULL,
	 tb_cabe_din_num_cliente VARCHAR(255) NOT NULL,
    tb_cabe_din_rev_cliente VARCHAR(255) NOT NULL,
    tb_cabe_din_desc_doc VARCHAR(255) NOT NULL,
    tb_cabe_din_desc_area VARCHAR(255) NOT NULL,
    tb_cabe_din_diag_func VARCHAR(255) NOT NULL,

    PRIMARY KEY(tb_cabe_din_id),
    UNIQUE KEY(tb_cabe_din_id_os_p, tb_cabe_din_id_eq_ele),
    FOREIGN KEY(tb_cabe_din_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_cabe_din_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_templetes_geral_di_os_coordenadas(

    tb_temp_geral_di_os_coord_id INT not null auto_increment,
    tb_temp_geral_di_os_coord_di_temp_geral_di_os INT not NULL,
    tb_temp_geral_di_os_coord_id_x FLOAT NOT NULL,
    tb_temp_geral_di_os_coord_id_y FLOAT NOT NULL,
    PRIMARY KEY(tb_temp_geral_di_os_coord_id),
    UNIQUE KEY(tb_temp_geral_di_os_coord_di_temp_geral_di_os),
    FOREIGN KEY(tb_temp_geral_di_os_coord_di_temp_geral_di_os) REFERENCES tb_templetes_geral_di_os(tb_temp_geral_di_os_id) ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS tb_din_notes_cards(

    tb_din_notes_cards_id INT not null auto_increment,
    tb_din_notes_cards_id_os_p  INT NULL,
    tb_din_notes_cards_text  LONGTEXT,
    tb_din_notes_cards_general TINYINT(1) DEFAULT 0,
    PRIMARY KEY(tb_din_notes_cards_id),
    FOREIGN KEY(tb_din_notes_cards_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_din_info_bornes(

    tb_din_inf_bor_id INT not null auto_increment,
    tb_din_inf_bor_id_funcao_os INT not NULL,
    tb_din_inf_bor_orig_dest  ENUM('DESTINO', 'ORIGEM') NOT NULL,
    tb_din_inf_bor_veia_cor VARCHAR(255) NOT NULL,
    tb_din_inf_bor_indice_borne VARCHAR(255) NOT NULL,
    PRIMARY KEY(tb_din_inf_bor_id),
    FOREIGN KEY(tb_din_inf_bor_id_funcao_os) REFERENCES tb_funcao_os(tb_fos_id) ON DELETE CASCADE

);

-------------------------------- TABELAS PLANO DE CORTE --------------------------------


CREATE TABLE IF NOT EXISTS tb_dados_documentos_plano_de_corte(

    tb_ddpc_id int not null auto_increment,
    tb_ddpc_id_area INT NOT NULL,
    tb_ddpc_n_doc_a1 VARCHAR(200) NOT NULL,
    tb_ddpc_n_doc_cliente VARCHAR(200),
    tb_ddpc_n_rev_a1 varchar(10),
    tb_ddpc_n_rev_cliente varchar(10),
    tb_ddpc_path_capa text,
    tb_ddpc_path_templates text,
    primary key(tb_ddpc_id),
    foreign key(tb_ddpc_id_area) references tb_area(tb_area_id),
    unique key(tb_ddpc_id_area)
);


CREATE TABLE if NOT EXISTS tb_plano_de_corte_area(
    tb_plano_corte_id INT auto_increment,
    tb_plano_corte_id_area INT NOT NULL,
    tb_plano_corte_disponibilidade ENUM('DISPONIVEL', 'INDISPONIVEL') NOT NULL,
    tb_plano_corte_bobina_name varchar(50) NOT NULL,
    tb_plano_corte_id_bobina INT NOT NULL,
    tb_plano_corte_id_class_isol INT NOT NULL,
    tb_plano_corte_id_isol INT NOT NULL,
    tb_plano_corte_id_sec INT NOT NULL,
    tb_plano_corte_formacao VARCHAR(30) NOT NULL,
    tb_plano_corte_comprimento FLOAT NOT NULL,
    tb_plano_corte_rev INT NOT NULL,
    tb_plano_corte_rev_consolidado INT NULL,
    tb_plano_corte_rev_consolidado_cliente INT NULL,
    tb_plano_corte_status ENUM('LIVRE', 'CONSOLIDADO') NOT NULL,
    PRIMARY KEY(tb_plano_corte_id),
    FOREIGN KEY(tb_plano_corte_id_area) REFERENCES tb_area(tb_area_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_plano_corte_id_class_isol) REFERENCES tb_list_classe_isol(tb_list_ci_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_plano_corte_id_isol) REFERENCES tb_isol(tb_isol_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_plano_corte_id_sec) REFERENCES tb_secao_nominal_cabos(tb_sec_nc_id) ON DELETE CASCADE,
    FOREIGN KEY(tb_plano_corte_id_bobina) REFERENCES tb_bobinas(tb_bobinas_id) ON DELETE CASCADE,
    UNIQUE KEY(tb_plano_corte_bobina_name,
    				tb_plano_corte_id_bobina,
	 				tb_plano_corte_id_class_isol,
	  				tb_plano_corte_id_isol,
					tb_plano_corte_id_sec,
	                tb_plano_corte_formacao,
					tb_plano_corte_rev,
					tb_plano_corte_rev_consolidado)
);

CREATE TABLE IF NOT EXISTS tb_plano_de_corte_cabos (
  tb_plano_corte_cabos_id int NOT NULL AUTO_INCREMENT,
  tb_plano_corte_cabos_id_bobina int NOT NULL,
  tb_plano_corte_cabos_desc varchar(100) NOT NULL,
  tb_plano_corte_cabos_desc_modif varchar(100) NOT NULL,
  tb_plano_corte_cabos_comp FLOAT NOT NULL,
  tb_plano_corte_cabos_rev INT NOT NULL,
  tb_plano_corte_cabos_rev_consolidado INT NULL,
  tb_plano_corte_cabos_rev_consolidado_cliente INT NULL,
  tb_plano_corte_cabos_tc_f_folga INT NOT NULL,
  tb_plano_corte_cabos_id_lig INT NOT NULL,
  tb_plano_corte_cabos_status ENUM('LIVRE', 'CONSOLIDADO') NOT NULL,
  PRIMARY KEY (tb_plano_corte_cabos_id),
  FOREIGN KEY (tb_plano_corte_cabos_id_bobina) REFERENCES tb_plano_de_corte_area(tb_plano_corte_id) ON DELETE CASCADE,
  UNIQUE KEY(tb_plano_corte_cabos_id_bobina,
   			 tb_plano_corte_cabos_desc,
				 tb_plano_corte_cabos_desc_modif,
				 tb_plano_corte_cabos_rev,
				 tb_plano_corte_cabos_rev_consolidado)
);

CREATE TABLE IF NOT EXISTS tb_map_sistem_amount_borne (
  tb_map_sis_amo_bor_id int NOT NULL AUTO_INCREMENT,
  tb_map_sis_amo_bor_sistem ENUM('F + N', 'F + N + T', '2F', '2F + T', '2F + N', '2F + N + T', '3F', '3F + T', '3F + N', '3F + N + T', '3F + SH', '2P') NOT NULL,
  tb_map_sis_amo_bor_amount ENUM('2', '3', '4', '5') NOT NULL,
  tb_map_sis_amo_bor_voltage_level ENUM('BT', 'MT') NOT NULL,
  tb_map_sis_amo_bor_phase_type ENUM('MONOFASICO', 'BIFASICO', 'TRIFASICO', 'N/A') NOT NULL,
  tb_map_sis_amo_bor_type_current ENUM('CA', 'CC'),
  PRIMARY KEY (tb_map_sis_amo_bor_id)
);






------------------------------------------------------------------------------------------------

