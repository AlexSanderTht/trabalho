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
    tb_tc_nome VARCHAR(5),
    tb_tc_desc VARCHAR(200),
    PRIMARY KEY (tb_tc_id ),
    UNIQUE KEY(tb_tc_nome)
);

CREATE TABLE IF NOT EXISTS tb_funcao_geral(
    tb_fg_id INT NOT NULL AUTO_INCREMENT,
    tb_fg_desc VARCHAR(100) NOT NULL,
    tb_fg_nome VARCHAR(10) NOT NULL,
    tb_fg_is_tc INT,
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

CREATE TABLE IF NOT EXISTS tb_trafo(
    tb_trf_id INT NOT NULL AUTO_INCREMENT,
    tb_trf_id_sub_area INT NOT NULL,
    tb_trf_id_stt INT NOT NULL,
    tb_trf_tag VARCHAR(100) NOT NULL,
    tb_trf_desc_pt TEXT,
    tb_trf_desc_en TEXT,
    tb_trf_fabricante VARCHAR(30),
    tb_trf_local_planta VARCHAR(50),
    tb_trf_rev INT NOT NULL,
    tb_trf_potencia FLOAT,
    tb_trf_grau_protecao VARCHAR(5),
    tb_trf_fluxograma VARCHAR(50),
    tb_trf_tag_cliente VARCHAR(50),
    tb_trf_obs TEXT,
    tb_trf_forma_construtiva VARCHAR(50),
    PRIMARY KEY (tb_trf_id),
    UNIQUE KEY(tb_trf_id_sub_area, tb_trf_tag),
    FOREIGN KEY (tb_trf_id_stt) REFERENCES tb_status(tb_stt_id),
    FOREIGN KEY (tb_trf_id_sub_area) REFERENCES tb_sub_area(tb_sub_area_id)
);

CREATE TABLE IF NOT EXISTS tb_io_trafo(
    tb_io_trf_id INT NOT NULL AUTO_INCREMENT,
    tb_io_trf_id_trf INT NOT NULL,
    tb_io_trf_tensao FLOAT NOT NULL,
    tb_io_trf_tipo ENUM('IN', 'OUT') NOT NULL,
    PRIMARY KEY (tb_io_trf_id),
    UNIQUE KEY(tb_io_trf_id_trf, tb_io_trf_tensao, tb_io_trf_tensao),
    FOREIGN KEY(tb_io_trf_id_trf) REFERENCES tb_trafo(tb_trf_id)
);

CREATE TABLE IF NOT EXISTS tb_painel(
    tb_pnl_id INT NOT NULL AUTO_INCREMENT,
    tb_pnl_id_sub_area INT NOT NULL,
    tb_pnl_id_stt INT NOT NULL,
    tb_pnl_tag VARCHAR(100) NOT NULL,
    tb_pnl_desc_pt TEXT,
    tb_pnl_desc_en TEXT,
    tb_pnl_fabricante VARCHAR(30),
    tb_pnl_local_planta VARCHAR(50),
    tb_pnl_rev INT NOT NULL,
    tb_pnl_potencia FLOAT,
    tb_pnl_grau_protecao VARCHAR(5),
    tb_pnl_fluxograma VARCHAR(50),
    tb_pnl_tag_cliente VARCHAR(50),
    tb_pnl_obs TEXT,
    tb_pnl_forma_construtiva VARCHAR(50),
    PRIMARY KEY (tb_pnl_id),
    UNIQUE KEY(tb_pnl_id_sub_area, tb_pnl_tag),
    FOREIGN KEY (tb_pnl_id_stt) REFERENCES tb_status(tb_stt_id),
    FOREIGN KEY (tb_pnl_id_sub_area) REFERENCES tb_sub_area(tb_sub_area_id)
);


CREATE TABLE IF NOT EXISTS tb_cub(
    tb_cub_id INT NOT NULL AUTO_INCREMENT,
    tb_cub_id_pnl INT NOT NULL,
    tb_cub_nome VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_cub_id),
    UNIQUE KEY(tb_cub_id_pnl, tb_cub_nome),
    FOREIGN KEY (tb_cub_id_pnl) REFERENCES tb_painel(tb_pnl_id)
);

CREATE TABLE IF NOT EXISTS tb_gav(
    tb_gav_id INT NOT NULL AUTO_INCREMENT,
    tb_gav_id_cub INT NOT NULL,
    tb_gav_nome VARCHAR(10),
    PRIMARY KEY (tb_gav_id),
    UNIQUE KEY(tb_gav_id_cub, tb_gav_nome),
    FOREIGN KEY (tb_gav_id_cub) REFERENCES tb_cub(tb_cub_id)
);


CREATE TABLE IF NOT EXISTS tb_carga(
    tb_carga_id INT NOT NULL AUTO_INCREMENT,
    tb_carga_id_sub_area INT NOT NULL,
    tb_carga_id_stt INT NOT NULL,
    tb_carga_tipo ENUM('C-AUX', 'MOTOR') NOT NULL,
    tb_carga_tag VARCHAR(100) NOT NULL,
    tb_carga_desc_pt TEXT,
    tb_carga_desc_en TEXT,
    tb_carga_local_planta VARCHAR(50),
    tb_carga_rev INT NOT NULL,
    tb_carga_potencia FLOAT,
    tb_carga_tensao FLOAT,
    tb_carga_corrente FLOAT,
    tb_carga_fabricante VARCHAR(20),
    tb_carga_grau_protecao VARCHAR(20),
    tb_carga_fluxograma VARCHAR(50),
    tb_carga_tag_cliente VARCHAR(50),
    tb_carga_obs VARCHAR(50),
    tb_carga_forma_construtiva VARCHAR(50),
    PRIMARY KEY (tb_carga_id),
    UNIQUE KEY(tb_carga_id_sub_area, tb_carga_tipo, tb_carga_tag),
    FOREIGN KEY (tb_carga_id_sub_area) REFERENCES tb_sub_area(tb_sub_area_id),
    FOREIGN KEY (tb_carga_id_stt) REFERENCES tb_status(tb_stt_id)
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
    tb_tp_tipo VARCHAR(20),
    PRIMARY KEY (tb_tp_id),
    UNIQUE KEY(tb_tp_nome)
);

CREATE TABLE IF NOT EXISTS tb_motor(
    tb_motor_id INT NOT NULL AUTO_INCREMENT,
    tb_motor_id_carga INT NOT NULL,
    tb_motor_id_carcaca INT,
    tb_motor_id_tp INT,
    tb_motor_npolos INT,
    tb_motor_rotacao INT ,
    tb_motor_ip_in VARCHAR(10),
    tb_motor_tipo_rotor VARCHAR(10),
    tb_motor_tipo_motor VARCHAR(10),
    PRIMARY KEY (tb_motor_id),
    UNIQUE KEY(tb_motor_id_carga),
    FOREIGN KEY(tb_motor_id_carga) REFERENCES tb_carga(tb_carga_id),
    FOREIGN KEY (tb_motor_id_carcaca) REFERENCES tb_carcaca(tb_carcaca_id),
    FOREIGN KEY (tb_motor_id_tp) REFERENCES tb_tipo_partida(tb_tp_id)
);

CREATE TABLE IF NOT EXISTS tb_acessorios(
    tb_acess_id INT NOT NULL AUTO_INCREMENT,
    tb_acess_nome VARCHAR(20) NOT NULL,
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
    tb_ace_c_id_trf INT,
    tb_ace_c_id_carga INT,
    tb_ace_c_id_acess_os INT NOT NULL,
    tb_ace_c_tag VARCHAR(100) NOT NULL,
    PRIMARY KEY (tb_ace_c_id),
    UNIQUE KEY (tb_ace_c_id_trf, tb_ace_c_id_carga, tb_ace_c_id_acess_os, tb_ace_c_tag),
    FOREIGN KEY (tb_ace_c_id_trf) REFERENCES tb_trafo(tb_trf_id),
    FOREIGN KEY (tb_ace_c_id_carga) REFERENCES tb_carga(tb_carga_id),
    FOREIGN KEY (tb_ace_c_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id)

);

CREATE TABLE IF NOT EXISTS tb_netlist(
    tb_net_id INT NOT NULL AUTO_INCREMENT,
    tb_net_id_orig_io_trf INT,
    tb_net_id_orig_pnl INT,
    tb_net_id_orig_carga INT,
    tb_net_id_orig_ace_c INT,
    tb_net_id_dest_io_trf INT,
    tb_net_id_dest_pnl INT,
    tb_net_id_dest_carga INT,
    tb_net_id_dest_ace_c INT,
    tb_net_id_fos INT,
    PRIMARY KEY (tb_net_id),
    FOREIGN KEY (tb_net_id_orig_io_trf) REFERENCES tb_trafo(tb_trf_id),
    FOREIGN KEY (tb_net_id_dest_io_trf) REFERENCES tb_trafo(tb_trf_id),
    FOREIGN KEY (tb_net_id_orig_pnl) REFERENCES tb_painel(tb_pnl_id),
    FOREIGN KEY (tb_net_id_dest_pnl) REFERENCES tb_painel(tb_pnl_id),
    FOREIGN KEY (tb_net_id_orig_carga) REFERENCES tb_carga(tb_carga_id),
    FOREIGN KEY (tb_net_id_dest_carga) REFERENCES tb_carga(tb_carga_id),
    FOREIGN KEY (tb_net_id_dest_ace_c) REFERENCES tb_acessorio_carga(tb_ace_c_id),
    FOREIGN KEY (tb_net_id_fos) REFERENCES tb_funcao_os(tb_fos_id)

);