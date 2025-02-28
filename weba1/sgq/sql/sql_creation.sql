CREATE DATABASE IF NOT EXISTS db_a1sgq;

USE db_a1sgq;

CREATE TABLE IF NOT EXISTS tb_rnc (
    tb_rnc_id INT NOT NULL AUTO_INCREMENT,
    tb_rnc_id_rnc_orig INT,
    tb_rnc_num INT NOT NULL,
    tb_rnc_num_ano INT NOT NULL,
    tb_rnc_data_criacao DATETIME NOT NULL,
    tb_rnc_status ENUM ('ABERTO', 'FECHADO') NOT NULL,
    tb_rnc_data_encerramento DATETIME,
    PRIMARY KEY (tb_rnc_id),
    UNIQUE KEY (tb_rnc_num, tb_rnc_num_ano)
);

CREATE TABLE IF NOT EXISTS tb_requisitos (
    tb_req_id INT NOT NULL auto_increment,
    tb_req_nome VARCHAR(256) UNIQUE NOT NULL,
    tb_req_outros TEXT,
    PRIMARY KEY (tb_req_id)
);

CREATE TABLE IF NOT EXISTS tb_evidencias (
    tb_evid_id INT NOT NULL auto_increment,
    tb_evid_text TEXT,
    tb_evid_arq TEXT,
    PRIMARY KEY (tb_evid_id)
);

CREATE TABLE IF NOT EXISTS tb_desc_rnc (
    tb_desc_rnc_id  INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    tb_desc_rnc_id_rnc INT,
    tb_desc_rnc_id_evid INT,
    tb_desc_rnc_id_req INT,
    tb_dsec_rnc_fato TEXT,
    UNIQUE KEY (tb_desc_rnc_id_rnc, tb_desc_rnc_id_desc),
    FOREIGN KEY(tb_desc_rnc_id_rnc) REFERENCES tb_rnc(tb_rnc_id),
    FOREIGN KEY (tb_desc_rnc_id_evid) REFERENCES tb_evidencias(tb_evid_id),
    FOREIGN KEY (tb_desc_rnc_id_req) REFERENCES tb_requisitos(tb_req_id)
);

CREATE TABLE IF NOT EXISTS tb_origem (
    tb_ori_id INT NOT NULL auto_increment PRIMARY KEY,
    tb_ori_nome VARCHAR(200) UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS tb_unidade_negocio (
    tb_uni_neg_id INT NOT NULL auto_increment PRIMARY KEY,
    tb_uni_neg_cod VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS tb_area (
    tb_area_id INT NOT NULL auto_increment PRIMARY KEY,
    tb_area_id_un_neg INT NOT NULL,
    tb_area_cod VARCHAR(20) NOT NULL,
    tb_area_cod_nome VARCHAR(100) UNIQUE NOT NULL,
    FOREIGN KEY (tb_area_id_un_neg) REFERENCES tb_unidade_negocio(tb_uni_neg_id) ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS tb_sub_area (
    tb_sub_ar_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    tb_sub_ar_id_area INT NOT NULL,
    tb_sub_ar_nome VARCHAR(100) NOT NULL,
    UNIQUE KEY (tb_sub_ar_nome),
    FOREIGN KEY (tb_sub_ar_id_area) REFERENCES tb_area(tb_area_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_caracterizacao_problema (
    tb_car_pro_id INT NOT NULL auto_increment,
    tb_car_pro_id_rnc INT NOT NULL UNIQUE,
    tb_car_pro_id_ori INT NOT NULL,
    tb_car_pro_solicitante_id_per INT NOT NULL,
    tb_car_pro_responsavel_id_per INT NOT NULL,
    tb_car_pro_id_sub_ar INT NOT NULL,
    PRIMARY KEY (tb_car_pro_id),
    FOREIGN KEY (tb_car_pro_id_rnc) REFERENCES tb_rnc(tb_rnc_id) ON DELETE CASCADE,
    FOREIGN KEY (tb_car_pro_id_ori) REFERENCES tb_origem(tb_ori_id) ON DELETE CASCADE,
    #FOREIGN KEY (tb_car_pro_solicitante_id_per) REFERENCES tb_rnc(tb_rnc_id) ON DELETE CASCADE,
    #FOREIGN KEY (tb_car_pro_responsavel_id_per) REFERENCES tb_rnc(tb_rnc_id) ON DELETE CASCADE,
    FOREIGN KEY (tb_car_pro_id_sub_ar) REFERENCES tb_sub_area(tb_sub_ar_id) ON DELETE CASCADE

);


CREATE TABLE IF NOT EXISTS tb_analise_causa (
    tb_an_ca_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    tb_an_ca_id_rnc INT NOT NULL,
    tb_an_ca_id_per INT NOT NULL,
    tb_an_ca_pergunta TEXT NOT NULL,
    tb_an_ca_resposta TEXT NOT NULL,
    FOREIGN KEY (tb_an_ca_id_rnc) REFERENCES tb_rnc(tb_rnc_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_acoes_corretivas (
    tb_ac_co_id INT PRIMARY KEY auto_increment,
    tb_ac_co_id_rnc INT NOT NULL,
    tb_ac_co_acao TEXT NOT NULL,
    tb_ac_co_responsavel_id_per INT NOT NULL,
    tb_ac_co_prazo DATETIME NOT NULL,
    tb_ac_co_evidencia_path TEXT,
    FOREIGN KEY (tb_ac_co_id_rnc) REFERENCES tb_rnc(tb_rnc_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_acoes_imediatas (
    tb_ac_im_id INT PRIMARY KEY auto_increment,
    tb_ac_im_id_rnc INT NOT NULL,
    tb_ac_im_acao TEXT NOT NULL,
    tb_ac_im_responsavel_id_per INT NOT NULL,
    tb_ac_im_prazo DATETIME NOT NULL,
    tb_ac_im_evidencia_path TEXT,
    FOREIGN KEY (tb_ac_im_id_rnc) REFERENCES tb_rnc(tb_rnc_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_rnc_ouvintes (
    tb_rnc_ouv_id INT PRIMARY KEY auto_increment,
    tb_rnc_ouv_id_rnc INT NOT NULL UNIQUE,
    tb_rnc_ouv_id_rnc_per INT NOT NULL UNIQUE,
    FOREIGN KEY (tb_rnc_ouv_id_rnc) REFERENCES tb_rnc(tb_rnc_id) ON DELETE CASCADE
);