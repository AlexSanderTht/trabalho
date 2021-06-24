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
    UNIQUE KEY(tb_fos_id_os, tb_fos_id_fg),
    FOREIGN KEY (tb_fos_id_os) REFERENCES tb_os_projeto(tb_os_p_id),
    FOREIGN KEY (tb_fos_id_fg) REFERENCES tb_funcao_geral(tb_fg_id)
);

CREATE TABLE IF NOT EXISTS tb_alimentador(
    tb_ali_id INT NOT NULL AUTO_INCREMENT,
    tb_ali_id_sub_area INT NOT NULL,
    tb_ali_id_stt INT,
    tb_ali_tipo ENUM ('TRAFO', 'PAINEL') NOT NULL,
    tb_ali_tag VARCHAR(100) NOT NULL,
    tb_ali_desc_pt TEXT,
    tb_ali_desc_en TEXT,
    tb_ali_fabricante VARCHAR(30),
    tb_ali_local_planta VARCHAR(50),
    tb_ali_rev VARCHAR(5),
    tb_ali_potencia FLOAT,
    tb_ali_corrente FLOAT,
    tb_ali_tensao FLOAT,
    tb_ali_grau_protecao VARCHAR(5),
    tb_ali_fluxograma VARCHAR(50),
    tb_ali_tag_cliente VARCHAR(50),
    tb_ali_obs TEXT,
    tb_ali_forma_construtiva VARCHAR(50),
    PRIMARY KEY (tb_ali_id),
    UNIQUE KEY(tb_ali_id_sub_area, tb_ali_tag, tb_ali_tipo),
    FOREIGN KEY (tb_ali_id_stt) REFERENCES tb_status(tb_stt_id),
    FOREIGN KEY (tb_ali_id_sub_area) REFERENCES tb_sub_area(tb_sub_area_id)
);

CREATE TABLE IF NOT EXISTS tb_cub(
    tb_cub_id INT NOT NULL AUTO_INCREMENT,
    tb_cub_id_ali INT NOT NULL,
    tb_cub_nome VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_cub_id),
    UNIQUE KEY(tb_cub_id_ali, tb_cub_nome),
    FOREIGN KEY (tb_cub_id_ali) REFERENCES tb_alimentador(tb_ali_id)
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
    tb_carga_id_stt INT,
    tb_carga_tipo ENUM('C-AUX', 'MOTOR') NOT NULL,
    tb_carga_tag VARCHAR(100) NOT NULL,
    tb_carga_desc_pt TEXT,
    tb_carga_desc_en TEXT,
    tb_carga_local_planta VARCHAR(50),
    tb_carga_rev VARCHAR(5),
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

CREATE TABLE IF NOT EXISTS tb_rel_ali_carga(
    tb_rac_id INT NOT NULL AUTO_INCREMENT,
    tb_rac_id_orig_ali INT,
    tb_rac_id_orig_carga INT,
    tb_rac_id_orig_gav INT,
    tb_rac_id_dest_ali INT,
    tb_rac_id_dest_carga INT,
    tb_rac_id_dest_gav INT,
    tb_rac_id_ali_fos INT,
    tb_rac_id_acess_os INT,
    tb_rac_id_sos INT,
    PRIMARY KEY (tb_rac_id),
    FOREIGN KEY (tb_rac_id_orig_ali) REFERENCES tb_alimentador(tb_ali_id),
    FOREIGN KEY (tb_rac_id_orig_carga) REFERENCES tb_carga(tb_carga_id),
    FOREIGN KEY (tb_rac_id_orig_gav) REFERENCES tb_gav(tb_gav_id),
    FOREIGN KEY (tb_rac_id_dest_ali) REFERENCES tb_alimentador(tb_ali_id),
    FOREIGN KEY (tb_rac_id_dest_carga) REFERENCES tb_carga(tb_carga_id),
    FOREIGN KEY (tb_rac_id_dest_gav) REFERENCES tb_gav(tb_gav_id),
    FOREIGN KEY (tb_rac_id_ali_fos) REFERENCES tb_funcao_os(tb_fos_id),
    FOREIGN KEY (tb_rac_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id),
    FOREIGN KEY (tb_rac_id_sos) REFERENCES tb_sinais_os(tb_sos_id),
    UNIQUE KEY(tb_rac_id_acess_os, tb_rac_id_ali_fos, tb_rac_id_dest_ali, tb_rac_id_dest_carga,
           tb_rac_id_dest_gav, tb_rac_id_orig_ali, tb_rac_id_orig_carga, tb_rac_id_orig_gav, tb_rac_id_sos)
);

