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
    tb_stt_desc_pt VARCHAR(100) NOT NULL,
    tb_stt_desc_en VARCHAR(100) NOT NULL,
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
    tb_fos_nome VARCHAR(10),
    tb_fos_desc VARCHAR(100),
    PRIMARY KEY (tb_fos_id),
    UNIQUE KEY(tb_fos_nome,tb_fos_id_os, tb_fos_id_fg),
    FOREIGN KEY (tb_fos_id_os) REFERENCES tb_os_projeto(tb_os_p_id),
    FOREIGN KEY (tb_fos_id_fg) REFERENCES tb_funcao_geral(tb_fg_id)
);

CREATE TABLE IF NOT EXISTS tb_alimentador(
    tb_ali_id INT NOT NULL AUTO_INCREMENT,
    tb_ali_id_sub_area INT NOT NULL,
    tb_ali_id_fos INT,
    tb_ali_id_stt INT,
    tb_ali_tipo ENUM ('trafo', 'painel'),
    tb_ali_nome VARCHAR(10) NOT NULL,
    tb_ali_desc VARCHAR(100) NOT NULL,
    tb_ali_fabricante VARCHAR(30) NOT NULL,
    tb_ali_local_planta VARCHAR(50),
    tb_ali_rev VARCHAR(5) NOT NULL,
    tb_ali_potencia FLOAT NOT NULL,
    tb_ali_corrente FLOAT NOT NULL,
    tb_ali_tensao FLOAT NOT NULL,
    tb_ali_grau_protecao VARCHAR(5) NOT NULL,
    PRIMARY KEY (tb_ali_id),
    UNIQUE KEY(tb_ali_id_sub_area, tb_ali_nome, tb_ali_tipo, tb_ali_potencia, tb_ali_corrente, tb_ali_tensao),
    FOREIGN KEY (tb_ali_id_fos) REFERENCES tb_funcao_os(tb_fos_id),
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

CREATE TABLE IF NOT EXISTS tb_rel_alimentador(
    tb_rela_id INT NOT NULL AUTO_INCREMENT,
    tb_rela_id_ali INT NOT NULL,
    tb_rela_id_gav INT NOT NULL,
    PRIMARY KEY (tb_rela_id),
    UNIQUE KEY(tb_rela_id_ali,tb_rela_id_gav),
    CONSTRAINT fk_ali_rela FOREIGN KEY (tb_rela_id_ali) REFERENCES tb_alimentador(tb_ali_id),
    CONSTRAINT fk_gav_rela FOREIGN KEY (tb_rela_id_gav) REFERENCES tb_gav(tb_gav_id)
);

CREATE TABLE IF NOT EXISTS tb_carga(
    tb_carga_id INT NOT NULL AUTO_INCREMENT,
    tb_carga_id_fos INT ,
    tb_carga_id_sub_area INT NOT NULL,
    tb_carga_id_stt INT,
    tb_carga_potencia FLOAT NOT NULL,
    tb_carga_tensao FLOAT NOT NULL,
    tb_carga_corrente FLOAT NOT NULL,
    tb_carga_nome VARCHAR(10) NOT NULL,
    tb_carga_fabricante VARCHAR(20) NOT NULL,
    tb_carga_rev VARCHAR(5) NOT NULL,
    PRIMARY KEY (tb_carga_id),
    UNIQUE KEY(tb_carga_id_sub_area, tb_carga_nome, tb_carga_potencia, tb_carga_tensao, tb_carga_corrente),
    FOREIGN KEY (tb_carga_id_fos) REFERENCES tb_funcao_os(tb_fos_id),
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
    tb_motor_id_carcaca INT NOT NULL,
    tb_motor_id_stt INT,
    tb_motor_id_tp INT,
    tb_motor_npolos INT NOT NULL,
    tb_motor_rotacao INT NOT NULL,
    tb_motor_partida VARCHAR(20),
    tb_motor_ip VARCHAR(10) NOT NULL,
    tb_motor_tipo_rotor VARCHAR(10) NOT NULL,
    tb_motor_construcao VARCHAR(10)NOT NULL,
    tb_motor_obs VARCHAR(100),
    tb_motor_numero VARCHAR(20),
    tb_motor_desc_pt VARCHAR(100),
    tb_motor_desc_en VARCHAR(100),
    tb_motor_flux_n VARCHAR(50),
    PRIMARY KEY (tb_motor_id),
    UNIQUE KEY(tb_motor_id_carga),
    FOREIGN KEY(tb_motor_id_carga) REFERENCES tb_carga(tb_carga_id),
    FOREIGN KEY (tb_motor_id_carcaca) REFERENCES tb_carcaca(tb_carcaca_id),
    FOREIGN KEY (tb_motor_id_stt) REFERENCES tb_status(tb_stt_id),
    FOREIGN KEY (tb_motor_id_tp) REFERENCES tb_tipo_partida(tb_tp_id)
);

CREATE TABLE IF NOT EXISTS tb_acessorios(
    tb_acess_id INT NOT NULL AUTO_INCREMENT,
    tb_acess_nome VARCHAR(20),
    tb_acess_desc VARCHAR(100),
    tb_acess_tensao VARCHAR(5),
    PRIMARY KEY (tb_acess_id ),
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

CREATE TABLE IF NOT EXISTS tb_rel_carga_acess(
    tb_rca_id INT NOT NULL AUTO_INCREMENT,
    tb_rca_id_acess_os INT NOT NULL,
    tb_rca_id_motor INT NOT NULL,
    tb_rca_id_gav_destino INT NOT NULL,
    PRIMARY KEY (tb_rca_id),
    UNIQUE KEY(tb_rca_id_motor, tb_rca_id_acess_os, tb_rca_id_gav_destino),
    FOREIGN KEY (tb_rca_id_acess_os) REFERENCES tb_acessorios_os(tb_acess_os_id),
    FOREIGN KEY (tb_rca_id_motor) REFERENCES tb_motor(tb_motor_id),
    FOREIGN KEY (tb_rca_id_gav_destino) REFERENCES tb_gav(tb_gav_id)
);

CREATE TABLE IF NOT EXISTS tb_carga_auxiliar(
    tb_ca_id INT NOT NULL AUTO_INCREMENT,
    tb_ca_id_carga INT NOT NULL,
    tb_ca_desc VARCHAR(100) NOT NULL,
    PRIMARY KEY (tb_ca_id),
    UNIQUE KEY(tb_ca_id_carga, tb_ca_desc),
    FOREIGN KEY (tb_ca_id_carga) REFERENCES tb_carga(tb_carga_id)
);

CREATE TABLE IF NOT EXISTS tb_sinais(
    tb_sinais_id INT NOT NULL AUTO_INCREMENT,
    tb_sinais_desc VARCHAR(100) NOT NULL,
    tb_sinais_nome VARCHAR(10) NOT NULL,
    tb_sinais_tensao VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_sinais_id),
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

CREATE TABLE IF NOT EXISTS tb_rel_carga_sinais(
    tb_rcs_id INT NOT NULL AUTO_INCREMENT,
    tb_rcs_id_sos INT NOT NULL,
    tb_rcs_id_ca INT NOT NULL,
    tb_rcs_id_gav_destino INT NOT NULL,
    PRIMARY KEY (tb_rcs_id),
    UNIQUE KEY(tb_rcs_id_sos, tb_rcs_id_ca, tb_rcs_id_gav_destino),
    FOREIGN KEY (tb_rcs_id_sos) REFERENCES tb_sinais_os (tb_sos_id),
    FOREIGN KEY (tb_rcs_id_ca) REFERENCES tb_carga_auxiliar (tb_ca_id),
    FOREIGN KEY (tb_rcs_id_gav_destino) REFERENCES tb_gav(tb_gav_id)
);

CREATE TABLE IF NOT EXISTS tb_rel_carga(
    tb_relc_id INT NOT NULL AUTO_INCREMENT,
    tb_relc_id_carga INT NOT NULL,
    tb_relc_id_gav INT NOT NULL,
    PRIMARY KEY (tb_relc_id),
    UNIQUE KEY(tb_relc_id_carga, tb_relc_id_gav),
    FOREIGN KEY (tb_relc_id_carga) REFERENCES tb_carga (tb_carga_id),
    FOREIGN KEY (tb_relc_id_gav) REFERENCES tb_gav (tb_gav_id)
);








