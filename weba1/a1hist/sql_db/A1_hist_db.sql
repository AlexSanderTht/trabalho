############################# TABELAS HISTOGRAMAS #######################################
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

CREATE TABLE IF NOT EXISTS tb_aloc_histogramas(
  tb_aloc_id INT NOT NULL AUTO_INCREMENT,
  tb_aloc_desc FLOAT NOT NULL,
  PRIMARY KEY (tb_aloc_id),
  UNIQUE KEY (tb_aloc_id)
);

CREATE TABLE IF NOT EXISTS tb_histogramas(
	tb_hist_id INT NOT NULL AUTO_INCREMENT,
	tb_hist_id_rev INT NOT NULL,
	tb_hist_id_os INT NOT NULL,
	tb_hist_id_cg INT NOT NULL,
	tb_hist_id_cl INT NOT NULL,
	tb_hist_id_level INT NOT NULL,
	tb_hist_id_disc INT NOT NULL,
	tb_hist_id_tipo INT NOT NULL,
	tb_hist_id_campo_1 INT NOT NULL,
	tb_hist_id_campo_2 VARCHAR(200),
	tb_hist_obs VARCHAR(200),
	tb_hist_data_ini DATE,
	tb_hist_data_fim DATE,
	tb_hist_id_aloc INT NOT NULL,
	PRIMARY KEY(tb_hist_id),
	UNIQUE KEY(tb_hist_id),
	FOREIGN KEY(tb_hist_id_tipo) REFERENCES tb_tipo_custo(tb_tipo_id),
	FOREIGN KEY(tb_hist_id_level) REFERENCES tb_cargo_level(tb_level_id),
	FOREIGN KEY(tb_hist_id_cl) REFERENCES tb_hist_classificacao(tb_cl_id),
	FOREIGN KEY(tb_hist_id_aloc) REFERENCES tb_aloc_histogramas(tb_aloc_id),
);