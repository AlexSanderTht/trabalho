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
    PRIMARY KEY (tb_os_p_id),
    UNIQUE KEY(tb_os_p_num)
);

CREATE TABLE IF NOT EXISTS tb_area(
    tb_area_id INT	NOT NULL AUTO_INCREMENT,
    tb_area_id_os_p INT NOT NULL,
    tb_area_desc VARCHAR(100) NOT NULL,
    tb_area_nome VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_area_id),
    FOREIGN KEY (tb_area_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id),
    UNIQUE KEY (tb_area_id_os_p, tb_area_nome)
);

CREATE TABLE IF NOT EXISTS tb_sub_area(
    tb_sub_area_id INT NOT NULL AUTO_INCREMENT,
    tb_sub_area_id_area INT NOT NULL,
    tb_sub_area_desc VARCHAR(100) NOT NULL,
    tb_sub_area_nome VARCHAR(10) NOT NULL,
    PRIMARY KEY ( tb_sub_area_id ),
    FOREIGN KEY (tb_sub_area_id_area) REFERENCES tb_area(tb_area_id),
    UNIQUE(tb_sub_area_id_area, tb_sub_area_nome)
);

CREATE TABLE IF NOT EXISTS tb_status(
    tb_stt_id INT NOT NULL AUTO_INCREMENT,
    tb_stt_desc VARCHAR(100) NOT NULL,
    tb_stt_nome VARCHAR(100) NOT NULL,
    PRIMARY KEY (tb_stt_id),
    UNIQUE KEY(tb_stt_nome)
);

CREATE TABLE IF NOT EXISTS tb_tipo_cabo(
    tb_tc_id INT NOT NULL AUTO_INCREMENT,
    tb_tc_nome VARCHAR(5) NOT NULL,
    tb_tc_desc VARCHAR(200),
    PRIMARY KEY (tb_tc_id ),
    UNIQUE KEY(tb_tc_nome)
);


CREATE TABLE IF NOT EXISTS tb_funcao_geral(
    tb_fg_id INT NOT NULL AUTO_INCREMENT,
    tb_fg_is_tc INT,
    tb_fg_desc VARCHAR(100),
    tb_fg_nome VARCHAR(30) NOT NULL,
    tb_fg_tipo ENUM('ALIMENTACAO', 'SINAL', 'ACESSORIO') NOT NULL,
    PRIMARY KEY (tb_fg_id),
    UNIQUE KEY(tb_fg_nome),
    FOREIGN KEY (tb_fg_is_tc) REFERENCES tb_tipo_cabo(tb_tc_id)
);


CREATE TABLE IF NOT EXISTS tb_funcao_os(
    tb_fos_id INT NOT NULL AUTO_INCREMENT,
    tb_fos_id_fg INT NOT NULL,
    tb_fos_id_os INT NOT NULL,
    PRIMARY KEY (tb_fos_id),
    UNIQUE KEY (tb_fos_id_os, tb_fos_id_fg),
    FOREIGN KEY (tb_fos_id_os) REFERENCES tb_os_projeto(tb_os_p_id),
    FOREIGN KEY (tb_fos_id_fg) REFERENCES tb_funcao_geral(tb_fg_id)
);

CREATE TABLE IF NOT EXISTS tb_equip_eletric(
    tb_eq_ele_id INT NOT NULL AUTO_INCREMENT,
    tb_eq_ele_id_sub_area INT NOT NULL,
    tb_eq_ele_id_stt INT NOT NULL,
    tb_eq_ele_tag VARCHAR(100) NOT NULL,
    tb_eq_ele_tag_cliente VARCHAR(100),
    tb_eq_ele_tipo ENUM('MO', 'PN', 'CA', 'TR') NOT NULL,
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
    UNIQUE KEY(tb_eq_ele_id_sub_area, tb_eq_ele_tag),
    FOREIGN KEY (tb_eq_ele_id_sub_area) REFERENCES tb_sub_area(tb_sub_area_id),
    FOREIGN KEY (tb_eq_ele_id_stt) REFERENCES tb_status(tb_stt_id)
);


CREATE TABLE IF NOT EXISTS tb_cub(
    tb_cub_id INT NOT NULL AUTO_INCREMENT,
    tb_cub_id_eq_ele INT NOT NULL,
    tb_cub_nome VARCHAR(30) NOT NULL,
    PRIMARY KEY (tb_cub_id),
    UNIQUE KEY(tb_cub_id_eq_ele, tb_cub_nome),
    FOREIGN KEY (tb_cub_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id)

);

CREATE TABLE IF NOT EXISTS tb_gav(
    tb_gav_id INT NOT NULL AUTO_INCREMENT,
    tb_gav_id_cub INT NOT NULL,
    tb_gav_nome VARCHAR(30),
    PRIMARY KEY (tb_gav_id),
    UNIQUE KEY(tb_gav_id_cub, tb_gav_nome),
    FOREIGN KEY (tb_gav_id_cub) REFERENCES tb_cub(tb_cub_id)
);

CREATE TABLE IF NOT EXISTS tb_carcaca(
    tb_carcaca_id INT NOT NULL AUTO_INCREMENT,
    tb_carcaca_desc_bsp VARCHAR(100) NOT NULL,
    tb_carcaca_desc_metrica VARCHAR(100) NOT NULL,
    PRIMARY KEY (tb_carcaca_id ),
    UNIQUE KEY (tb_carcaca_desc_bsp, tb_carcaca_desc_metrica)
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
    tb_info_motor_id_carcaca INT,
    tb_info_motor_id_tp INT,
    tb_info_motor_npolos INT,
    tb_info_motor_rotacao INT ,
    tb_info_motor_ip_in VARCHAR(30),
    tb_info_motor_tipo_rotor VARCHAR(30),
    tb_info_motor_tipo_motor VARCHAR(30),
    PRIMARY KEY (tb_info_motor_id),
    UNIQUE KEY(tb_info_motor_id_eq_ele),
    FOREIGN KEY(tb_info_motor_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id),
    FOREIGN KEY (tb_info_motor_id_carcaca) REFERENCES tb_carcaca(tb_carcaca_id),
    FOREIGN KEY (tb_info_motor_id_tp) REFERENCES tb_tipo_partida(tb_tp_id)
);

CREATE TABLE IF NOT EXISTS tb_acessorios(
    tb_acess_id INT NOT NULL AUTO_INCREMENT,
    tb_acess_nome VARCHAR(30) NOT NULL,
    tb_acess_desc VARCHAR(100),
    tb_acess_id_tc INT,
    PRIMARY KEY (tb_acess_id ),
    FOREIGN KEY (tb_acess_id_tc) REFERENCES tb_tipo_cabo(tb_tc_id),
    UNIQUE KEY(tb_acess_nome)
);

CREATE TABLE IF NOT EXISTS tb_acessorios_os(
    tb_acess_os_id INT NOT NULL AUTO_INCREMENT,
    tb_acess_os_id_os_p INT NOT NULL,
    tb_acess_os_id_acess INT NOT NULL,
    PRIMARY KEY (tb_acess_os_id ),
    UNIQUE KEY(tb_acess_os_id_os_p, tb_acess_os_id_acess),
    FOREIGN KEY (tb_acess_os_id_os_p) REFERENCES tb_os_projeto (tb_os_p_id),
    FOREIGN KEY (tb_acess_os_id_acess) REFERENCES tb_acessorios (tb_acess_id)
);


CREATE TABLE IF NOT EXISTS tb_sinais(
    tb_sinais_id INT NOT NULL AUTO_INCREMENT,
    tb_sinais_desc VARCHAR(100) NOT NULL,
    tb_sinais_nome VARCHAR(10) NOT NULL,
    tb_sinais_id_tc INT,
    PRIMARY KEY (tb_sinais_id),
    FOREIGN KEY (tb_sinais_id_tc) REFERENCES tb_tipo_cabo(tb_tc_id),
    UNIQUE KEY(tb_sinais_nome)
);


CREATE TABLE IF NOT EXISTS tb_sinais_os(
    tb_sos_id INT NOT NULL AUTO_INCREMENT,
    tb_sos_id_sinais INT NOT NULL,
    tb_sos_id_os_p INT NOT NULL,
    PRIMARY KEY (tb_sos_id),
    UNIQUE KEY(tb_sos_id_sinais, tb_sos_id_os_p ),
    FOREIGN KEY (tb_sos_id_sinais) REFERENCES tb_sinais (tb_sinais_id),
    FOREIGN KEY (tb_sos_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id)
);

CREATE TABLE IF NOT EXISTS tb_acessorio_carga(
    tb_ace_c_id INT NOT NULL AUTO_INCREMENT,
    tb_ace_c_id_eq_ele INT NOT NULL,
    tb_ace_c_rev INT,
    tb_ace_c_id_acess_os INT NOT NULL,
    tb_ace_c_tensao FLOAT,
    tb_ace_c_corrente FLOAT,
    tb_ace_c_porencia_kw FLOAT,
    tb_ace_c_porencia_kva FLOAT,
    tb_ace_c_porencia_cv FLOAT,
    PRIMARY KEY (tb_ace_c_id),
    UNIQUE KEY (tb_ace_c_id_eq_ele, tb_ace_c_id_acess_os),
    FOREIGN KEY (tb_ace_c_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id),
    FOREIGN KEY (tb_ace_c_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id)
);

CREATE TABLE IF NOT EXISTS tb_sinal_carga(
    tb_sinal_c_id INT NOT NULL AUTO_INCREMENT,
    tb_sinal_c_id_eq_ele INT NOT NULL,
    tb_sinal_c_rev INT,
    tb_sinal_c_id_sos INT NOT NULL,
    PRIMARY KEY (tb_sinal_c_id),
    UNIQUE KEY (tb_sinal_c_id_eq_ele, tb_sinal_c_id_sos),
    FOREIGN KEY (tb_sinal_c_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id),
    FOREIGN KEY (tb_sinal_c_id_sos) REFERENCES tb_sinais_os(tb_sos_id)
);

CREATE TABLE IF NOT EXISTS tb_io_trafo(
    tb_io_trf_id INT NOT NULL AUTO_INCREMENT,
    tb_io_trf_id_eq_ele INT NOT NULL,
    tb_io_trf_tensao FLOAT NOT NULL,
    tb_io_trf_tipo ENUM ('IN', 'OUT') NOT NULL,
    PRIMARY KEY (tb_io_trf_id),
    UNIQUE KEY (tb_io_trf_id_eq_ele, tb_io_trf_tensao, tb_io_trf_tipo),
    FOREIGN KEY (tb_io_trf_id_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id)
);

CREATE TABLE IF NOT EXISTS tb_netlist(
    tb_net_id INT NOT NULL AUTO_INCREMENT,
    tb_net_id_orig_io_trf INT,
    tb_net_id_orig_eq_ele INT NOT NULL,
    tb_net_id_orig_gav INT,
    tb_net_id_orig_ace_c INT,
    tb_net_id_orig_sinal_c INT,
    tb_net_id_dest_io_trf INT,
    tb_net_id_dest_eq_ele INT NOT NULL,
    tb_net_id_dest_gav INT,
    tb_net_id_fos INT NOT NULL,
    tb_net_tensao FLOAT,
    tb_net_corrente FLOAT,
    tb_net_porencia_kw FLOAT,
    tb_net_porencia_kva FLOAT,
    tb_net_porencia_cv FLOAT,
    tb_net_desc_pt TEXT,
    tb_net_desc_en TEXT,
    tb_net_tipo ENUM('MO', 'PN', 'CA', 'TR') NOT NULL,
    tb_net_fp FLOAT,
    PRIMARY KEY (tb_net_id),
    UNIQUE KEY (tb_net_id_orig_eq_ele, tb_net_id_dest_eq_ele, tb_net_id_fos),
    FOREIGN KEY (tb_net_id_orig_io_trf) REFERENCES tb_io_trafo(tb_io_trf_id),
    FOREIGN KEY (tb_net_id_orig_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id),
    FOREIGN KEY (tb_net_id_orig_gav) REFERENCES tb_gav(tb_gav_id),
    FOREIGN KEY (tb_net_id_orig_ace_c) REFERENCES tb_acessorio_carga(tb_ace_c_id),
    FOREIGN KEY (tb_net_id_orig_sinal_c) REFERENCES tb_sinal_carga(tb_sinal_c_id),
    FOREIGN KEY (tb_net_id_dest_io_trf) REFERENCES tb_io_trafo(tb_io_trf_id),
    FOREIGN KEY (tb_net_id_dest_eq_ele) REFERENCES tb_equip_eletric(tb_eq_ele_id),
    FOREIGN KEY (tb_net_id_dest_gav) REFERENCES tb_gav(tb_gav_id),
    FOREIGN KEY (tb_net_id_fos) REFERENCES tb_funcao_os(tb_fos_id)
);

CREATE TABLE IF NOT EXISTS tb_problem_status_pro(
    tb_psttp_id INT NOT NULL AUTO_INCREMENT,
    tb_psttp_cod VARCHAR(100) NOT NULL,
    tb_psttp_desc TEXT NOT NULL,
    tb_psttp_status ENUM('WARNING', 'ERROR'),
    PRIMARY KEY (tb_psttp_id),
    UNIQUE KEY(tb_psttp_cod)
);
