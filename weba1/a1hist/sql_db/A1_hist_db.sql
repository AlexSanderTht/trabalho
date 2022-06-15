############################# TABELAS HISTOGRAMAS #######################################
create database if not exists db_a1hist;

USE db_a1hist;

CREATE TABLE IF NOT EXISTS tb_tipo_custo(
  tb_tipo_id INT NOT NULL AUTO_INCREMENT,
  tb_tipo_desc VARCHAR(10) NOT NULL,
  PRIMARY KEY (tb_tipo_id),
  UNIQUE KEY (tb_tipo_id)
);

CREATE TABLE IF NOT EXISTS tb_cargo_level(
  tb_level_id INT NOT NULL AUTO_INCREMENT,
  tb_level_desc VARCHAR(20) NOT NULL,
  PRIMARY KEY (tb_level_id),
  UNIQUE KEY (tb_level_id)
);

CREATE TABLE IF NOT EXISTS tb_hist_classificacao(
  tb_cl_id INT NOT NULL AUTO_INCREMENT,
  tb_cl_desc VARCHAR(30) NOT NULL,
  PRIMARY KEY (tb_cl_id),
  UNIQUE KEY (tb_cl_id)
);

CREATE TABLE IF NOT EXISTS tb_histogramas(
	tb_hist_id INT NOT NULL AUTO_INCREMENT,
	tb_hist_rev INT NOT NULL,
	tb_hist_id_os INT NOT NULL,
	tb_hist_status VARCHAR(15),
	PRIMARY KEY(tb_hist_id),
	UNIQUE KEY(tb_hist_rev,tb_hist_id_os)
);

CREATE TABLE IF NOT EXISTS tb_load_person_week(
	tb_load_id INT NOT NULL AUTO_INCREMENT,
	tb_load_id_hist INT NOT NULL,
	tb_load_id_cg INT NOT NULL,
	tb_load_id_eap INT NOT NULL,
	tb_load_id_cl INT NOT NULL,
	tb_load_id_level INT NOT NULL,
	tb_load_id_disc INT NOT NULL,
	tb_load_id_tipo INT NOT NULL,
	tb_load_week INT NOT NULL,
	tb_load_year INT NOT NULL,
	tb_load_aloc FLOAT,
	tb_load_obs VARCHAR(200),
	PRIMARY KEY(tb_load_id),
	UNIQUE KEY(tb_load_id_hist,tb_load_id_cg,tb_load_week),
	FOREIGN KEY(tb_load_id_hist) REFERENCES tb_histogramas(tb_hist_id),
	FOREIGN KEY(tb_load_id_tipo) REFERENCES tb_tipo_custo(tb_tipo_id),
	FOREIGN KEY(tb_load_id_level) REFERENCES tb_cargo_level(tb_level_id)
);

CREATE TABLE IF NOT EXISTS tb_load_tbd_week(
	tb_load_tbd_id INT NOT NULL AUTO_INCREMENT,
	tb_load_tbd_hist INT NOT NULL,
	tb_load_tbd_name VARCHAR(200),
	tb_load_tbd_id_eap INT NOT NULL,
	tb_load_tbd_id_cl INT NOT NULL,
	tb_load_tbd_id_level INT NOT NULL,
	tb_load_tbd_id_disc INT NOT NULL,
	tb_load_tbd_id_tipo INT NOT NULL,
	tb_load_tbd_week INT NOT NULL,
	tb_load_tbd_year INT NOT NULL,
	tb_load_tbd_aloc FLOAT,
	tb_load_tbd_obs VARCHAR(200),
	PRIMARY KEY(tb_load_tbd_id),
	UNIQUE KEY(tb_load_tbd_hist,tb_load_tbd_name,tb_load_tbd_week),
	FOREIGN KEY(tb_load_tbd_hist) REFERENCES tb_histogramas(tb_hist_id),
	FOREIGN KEY(tb_load_tbd_id_tipo) REFERENCES tb_tipo_custo(tb_tipo_id),
	FOREIGN KEY(tb_load_tbd_id_level) REFERENCES tb_cargo_level(tb_level_id),
	FOREIGN KEY(tb_load_tbd_id_cl) REFERENCES tb_hist_classificacao(tb_cl_id)
);

CREATE TABLE IF NOT EXISTS tb_log_histogramas(
	tb_log_id INT NOT NULL AUTO_INCREMENT,
	tb_log_id_hist INT NOT NULL,
	tb_log_id_per INT NOT NULL,
	tb_log_status VARCHAR(15),
	tb_log_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
	PRIMARY KEY(tb_log_id),
	FOREIGN KEY(tb_log_id_hist) REFERENCES tb_histogramas(tb_hist_id)
);


CREATE TABLE IF NOT EXISTS tb_control_os_hist(
	tb_control_id INT NOT NULL AUTO_INCREMENT,
	tb_control_id_os INT NOT NULL,
	tb_control_id_tipo INT NOT NULL,
	tb_control_id_per INT NOT NULL,
	PRIMARY KEY(tb_control_id),
    UNIQUE KEY(tb_control_id_os,tb_control_id_per)
);

CREATE TABLE IF NOT EXISTS tb_excel_view(
	tb_ex_vw_id INT AUTO_INCREMENT,
	tb_ex_vw_path VARCHAR(1024) NOT NULL,
	tb_ex_vw_rev INT NOT NULL,
	tb_ex_vw_id_hist INT NOT NULL,
    tb_ex_vw_type_excel ENUM('COMP', 'HIST') NOT NULL,
	PRIMARY KEY(tb_ex_vw_id),
	FOREIGN KEY(tb_ex_vw_id_hist) REFERENCES tb_histogramas(tb_hist_id),
	UNIQUE KEY(tb_ex_vw_id_hist, tb_ex_vw_rev, tb_ex_vw_type_excel)
);