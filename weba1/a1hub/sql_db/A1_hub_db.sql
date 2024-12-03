CREATE SCHEMA IF NOT EXISTS db_a1hub;
use db_a1hub;

CREATE TABLE IF NOT EXISTS `tb_person` (
  `tb_per_id` int(11) NOT NULL AUTO_INCREMENT,
  `tb_per_id_cg` int(11) DEFAULT NULL,
  `tb_per_id_proth` int(11) DEFAULT NULL,
  `tb_per_status` int(11) DEFAULT NULL,
  `tb_per_id_ldap` varchar(50) DEFAULT NULL,
  `tb_per_name` varchar(100) NOT NULL,
  `tb_per_initials` varchar(10) DEFAULT NULL,
  `tb_per_gender` enum('M','F') DEFAULT NULL,
  `tb_per_birthday` datetime DEFAULT NULL,
  `tb_per_cpf` varchar(20) DEFAULT NULL,
  PRIMARY KEY (`tb_per_id`),
  UNIQUE KEY `tb_per_name` (`tb_per_name`,`tb_per_cpf`)
);

CREATE TABLE IF NOT EXISTS  `tb_service_order` (
  `tb_so_id` int(11) NOT NULL AUTO_INCREMENT,
  `tb_so_id_os` int(11) DEFAULT NULL,
  `tb_so_num` varchar(20) DEFAULT NULL,
  `tb_so_type` enum('OS','CC') DEFAULT NULL,
  `tb_so_open_date` datetime DEFAULT NULL,
  `tb_so_status` varchar(50) DEFAULT NULL,
  PRIMARY KEY (`tb_so_id`),
  UNIQUE KEY `tb_so_num` (`tb_so_num`,`tb_so_type`)
);

CREATE TABLE IF NOT EXISTS tb_discipline(
    tb_disc_id INT NOT NULL AUTO_INCREMENT,
    tb_disc_name VARCHAR(50) NOT NULL,
    tb_disc_desc VARCHAR(200) NOT NULL,
    PRIMARY KEY(tb_disc_id),
    UNIQUE KEY(tb_disc_name)
);

CREATE TABLE IF NOT EXISTS tb_list_pipe (
	tb_lp_id INT NOT NULL AUTO_INCREMENT,
	tb_lp_id_so INT NOT NULL,
	tb_lp_pid_no VARCHAR(40) NOT NULL,
	tb_lp_tag_pipe VARCHAR(40) NOT NULL,
	tb_lp_material VARCHAR(50),
	tb_lp_pressure_oper VARCHAR(5),
	tb_lp_temperature_oper VARCHAR(5),
	tb_lp_temperature_design VARCHAR(5),
	tb_lp_pressure_design VARCHAR(5),
	tb_lp_type VARCHAR(5),
	tb_lp_rev INT NOT NULL,
	tb_lp_pipe_hack INT,
	tb_lp_sub_div_1 VARCHAR(100),
	tb_lp_sub_div_2 VARCHAR(100),
	tb_lp_sub_div_3 VARCHAR(100),
	PRIMARY KEY(tb_lp_id),
	UNIQUE KEY(tb_lp_pid_no,tb_lp_tag_pipe, tb_lp_id_so),
	FOREIGN KEY (tb_lp_id_so) REFERENCES tb_service_order(tb_so_id)
);

CREATE TABLE IF NOT EXISTS tb_status(
	tb_st_id INT NOT NULL AUTO_INCREMENT,
	tb_st_id_disc INT NOT NULL,
	tb_st_work_status VARCHAR(100) NOT NULL,
	tb_st_description VARCHAR(1024) NOT NULL,
	tb_st_percentual_advance VARCHAR(5) NOT NULL,
	tb_st_type_of_ctrl INT NOT NULL,
	tb_st_weitgh FLOAT NOT NULL,
	PRIMARY KEY(tb_st_id),
	UNIQUE KEY(tb_st_type_of_ctrl, tb_st_id_disc, tb_st_work_status),
	FOREIGN KEY (tb_st_id_disc) REFERENCES tb_discipline(tb_disc_id)
);

CREATE TABLE IF NOT EXISTS  tb_pipe_main (
	tb_pm_id INT NOT NULL AUTO_INCREMENT,
	tb_pm_id_lp INT,
	tb_pm_id_so INT NOT NULL,
	tb_pm_area CHAR (4) NOT NULL,
	tb_pm_fluid CHAR (3) NOT NULL,
	tb_pm_sequential CHAR (4) NOT NULL,
	tb_pm_type CHAR(1),
	PRIMARY KEY(tb_pm_id),
	UNIQUE KEY(tb_pm_area,tb_pm_fluid,tb_pm_sequential,tb_pm_type, tb_pm_id_so),
	FOREIGN KEY (tb_pm_id_lp) REFERENCES tb_list_pipe (tb_lp_id),
	FOREIGN KEY (tb_pm_id_so) REFERENCES tb_service_order(tb_so_id)
);

CREATE TABLE IF NOT EXISTS tb_pipe_part(
	tb_pp_id INT NOT NULL AUTO_INCREMENT,
	tb_pp_id_pm INT NOT NULL,
	tb_pp_status INT NOT NULL,
	tb_pp_ref VARCHAR(40) NOT NULL,
	tb_pp_diameter VARCHAR(5) NOT NULL,
	tb_pp_spec VARCHAR(10) NOT NULL,
	tb_pp_suffix VARCHAR(10),
	tb_pp_doc_numb VARCHAR(40),
	PRIMARY KEY (tb_pp_id),
	UNIQUE KEY(tb_pp_id_pm,tb_pp_diameter,tb_pp_spec,tb_pp_suffix),
	FOREIGN KEY (tb_pp_id_pm) REFERENCES tb_pipe_main(tb_pm_id)
);

CREATE TABLE IF NOT EXISTS  tb_pipe_part_time(
	tb_ppt_id INT NOT NULL AUTO_INCREMENT,
	tb_ppt_id_pp INT NOT NULL,
	tb_ppt_id_st INT NOT NULL,
	tb_ppt_time_update DATETIME  NOT NULL,
	tb_ppt_id_per INT,
	tb_ppt_altern_name VARCHAR(100),
	PRIMARY KEY(tb_ppt_id),
	UNIQUE KEY(tb_ppt_id_pp, tb_ppt_time_update),
	FOREIGN KEY (tb_ppt_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	FOREIGN KEY (tb_ppt_id_st) REFERENCES tb_status(tb_st_id),
	FOREIGN KEY (tb_ppt_id_per) REFERENCES tb_person(tb_per_id)
);

CREATE TABLE IF NOT EXISTS  tb_name_arc(
	tb_na_id INT NOT NULL AUTO_INCREMENT,
	tb_na_id_so INT NOT NULL,
	tb_na_name VARCHAR(100) NOT NULL,
	PRIMARY KEY(tb_na_id),
	UNIQUE KEY(tb_na_name, tb_na_id_so),
	FOREIGN KEY (tb_na_id_so) REFERENCES tb_service_order(tb_so_id)

);

#--########################################## flex #####################################

CREATE TABLE IF NOT EXISTS  tb_system_flex(
	tb_sf_id INT NOT NULL AUTO_INCREMENT,
	tb_sf_name VARCHAR(10) NOT NULL,
	tb_sf_id_so INT NOT NULL,
	tb_sf_rev INT NOT NULL,
	PRIMARY KEY(tb_sf_id),
	UNIQUE KEY(tb_sf_name, tb_sf_id_so, tb_sf_rev),
	FOREIGN KEY (tb_sf_id_so) REFERENCES tb_service_order(tb_so_id)
);

CREATE TABLE IF NOT EXISTS  tb_pipe_flex(
	tb_pf_id INT NOT NULL AUTO_INCREMENT,
	tb_pf_id_sf INT NOT NULL,
	tb_pf_id_pp INT,
	tb_pf_tag_flex VARCHAR(50) NOT NULL,
	tb_pf_design_temperature VARCHAR(5),
	tb_pf_design_pressure VARCHAR(5),
	tb_pf_operation_temperature VARCHAR(5),
	tb_pf_operation_pressure VARCHAR(5),
	tb_pf_test_pressure VARCHAR(5),
	tb_pf_remark varchar(50),
	PRIMARY KEY(tb_pf_id),
	FOREIGN KEY (tb_pf_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	FOREIGN KEY (tb_pf_id_sf) REFERENCES tb_system_flex(tb_sf_id),
	UNIQUE key(tb_pf_id_sf, tb_pf_tag_flex)
);

CREATE TABLE IF NOT EXISTS  tb_work_system_flex(
	tb_wsf_id INT NOT NULL AUTO_INCREMENT,
	tb_wsf_id_sf INT NOT NULL,
	tb_wsf_conn_sf VARCHAR(10),
	tb_wsf_total_lines INT,
	tb_wsf_calc_lines INT,
	tb_wsf_id_per_request INT,
	tb_wsf_id_per_resp_analyze INT,
	tb_wsf_observ TEXT,
	tb_wsf_rework VARCHAR(50),
	tb_wsf_hyd VARCHAR(5),
	tb_wsf_sus VARCHAR(5),
	tb_wsf_exp VARCHAR(5),
	tb_wsf_freq_1 VARCHAR(5),
	tb_wsf_ope VARCHAR(5),
	tb_wsf_notes TEXT,
	tb_wsf_link VARCHAR(1024),
	tb_wsf_path_iso VARCHAR(2048),
	tb_wsf_path_pd2 VARCHAR(2048),
	PRIMARY KEY(tb_wsf_id),
	FOREIGN KEY (tb_wsf_id_sf) REFERENCES tb_system_flex(tb_sf_id),
	FOREIGN KEY (tb_wsf_id_per_request) REFERENCES tb_person(tb_per_id),
	FOREIGN KEY (tb_wsf_id_per_resp_analyze) REFERENCES tb_person(tb_per_id),
	UNIQUE KEY(tb_wsf_id_sf)
);

CREATE TABLE IF NOT EXISTS  tb_system_flex_time(
	tb_sft_id INT NOT NULL AUTO_INCREMENT,
	tb_sft_id_st INT NOT NULL,
	tb_sft_id_sf INT NOT NULL,
	tb_sft_time_update DATETIME NOT NULL,
	PRIMARY KEY(tb_sft_id),
	UNIQUE KEY(tb_sft_id_st, tb_sft_id_sf),
	FOREIGN KEY (tb_sft_id_st) REFERENCES tb_status(tb_st_id),
	FOREIGN KEY (tb_sft_id_sf) REFERENCES tb_system_flex(tb_sf_id)
);

CREATE TABLE IF NOT EXISTS tb_status_pendency_flex(
    tb_spf_id INT NOT NULL AUTO_INCREMENT,
    tb_spf_name VARCHAR(50),
    tb_spf_desc VARCHAR(500),
    PRIMARY KEY(tb_spf_id),
    UNIQUE KEY(tb_spf_name)
);

CREATE TABLE IF NOT EXISTS tb_pendency_flex(
    tb_pdf_id INT NOT NULL AUTO_INCREMENT,
    tb_pdf_id_sf INT NOT NULL,
    tb_pdf_path_iso VARCHAR(1024) NOT NULL,
    tb_pdf_path_pd2 VARCHAR(1024) NOT NULL,
    tb_pdf_demand ENUM('TUBULAÇÃO', 'FLEXIBILIDADE', 'SUPORTAÇÃO', 'EQUIPAMENTOS', 'CLIENTE') NOT NULL,
    PRIMARY KEY (tb_pdf_id),
    FOREIGN KEY (tb_pdf_id_sf) REFERENCES tb_system_flex(tb_sf_id),
    UNIQUE KEY (tb_pdf_id_sf)
);

CREATE TABLE IF NOT EXISTS tb_pendency_flex_logs(
    tb_pdf_log_id INT NOT NULL AUTO_INCREMENT,
    tb_pdf_log_id_spf INT NOT NULL,
    tb_pdf_log_id_pdf INT NOT NULL,
    tb_pdf_log_id_per_request INT NOT NULL,
    tb_pdf_log_time_request DATETIME NOT NULL,
    tb_pdf_log_obs_request TEXT,
    tb_pdf_log_id_per_solver INT ,
    tb_pdf_log_time_solver DATETIME ,
    tb_pdf_log_obs_solver TEXT,
    tb_pdf_log_obs_rev_log INT,
    PRIMARY KEY (tb_pdf_log_id),
    FOREIGN KEY (tb_pdf_log_id_pdf) REFERENCES tb_pendency_flex(tb_pdf_id),
    FOREIGN KEY (tb_pdf_log_id_per_request) REFERENCES tb_person(tb_per_id),
    FOREIGN KEY (tb_pdf_log_id_per_solver) REFERENCES tb_person(tb_per_id),
    FOREIGN KEY (tb_pdf_log_id_spf) REFERENCES tb_status_pendency_flex(tb_spf_id),
    UNIQUE KEY (tb_pdf_log_id_pdf, tb_pdf_log_obs_rev_log)
);

CREATE TABLE IF NOT EXISTS tb_greendocs(
	tb_gd_id INT NOT NULL AUTO_INCREMENT,
	tb_gd_id_pp INT,
	tb_gd_id_so INT NOT NULL,
	tb_gd_rev INT NOT NULL,
	tb_gd_doc_num VARCHAR(50) NOT NULL,
	tb_gd_tag VARCHAR(50),
	tb_gd_cod VARCHAR(30),
	tb_gd_status VARCHAR(30),
	tb_gd_acti VARCHAR(30),
	tb_gd_time DATETIME,
	PRIMARY KEY(tb_gd_id),
	FOREIGN KEY (tb_gd_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	UNIQUE KEY(tb_gd_doc_num),
	FOREIGN KEY (tb_gd_id_so) REFERENCES tb_service_order(tb_so_id)
);

CREATE TABLE IF NOT EXISTS tb_lmt(
	tb_lmt_id INT NOT NULL AUTO_INCREMENT,
	tb_lmt_id_pp INT NOT NULL,
	tb_lmt_code VARCHAR(30) NOT NULL,
	tb_lmt_description TEXT,
	tb_lmt_un VARCHAR(5),
	tb_lmt_dimension VARCHAR(20),
	tb_lmt_total_qty FLOAT,
	tb_lmt_total_weght FLOAT,
	PRIMARY KEY(tb_lmt_id),
	FOREIGN KEY (tb_lmt_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	UNIQUE(tb_lmt_id_pp, tb_lmt_code)
);

CREATE TABLE IF NOT EXISTS  tb_encode(
	tb_enc_id INT NOT NULL AUTO_INCREMENT,
	tb_enc_id_so INT NOT NULL,
	tb_enc_area_name VARCHAR(100) NOT NULL,
	tb_enc_encode VARCHAR(500) NOT NULL,
	tb_enc_type INT NOT NULL,
	PRIMARY KEY(tb_enc_id),
	UNIQUE KEY(tb_enc_id_so, tb_enc_area_name, tb_enc_encode, tb_enc_type),
	FOREIGN KEY (tb_enc_id_so) REFERENCES tb_service_order(tb_so_id)
);


CREATE TABLE IF NOT EXISTS  tb_type_of_ctrl(
	tb_toc_id INT NOT NULL AUTO_INCREMENT,
	tb_toc_id_so INT NOT NULL,
	tb_toc_tub INT NOT NULL,
	tb_toc_flex INT NOT NULL,
	PRIMARY KEY(tb_toc_id),
	UNIQUE KEY(tb_toc_id_so, tb_toc_tub, tb_toc_flex),
	FOREIGN KEY (tb_toc_id_so) REFERENCES tb_service_order(tb_so_id)
);

CREATE TABLE IF NOT EXISTS  tb_period(
	tb_per_id INT NOT NULL AUTO_INCREMENT,
	tb_per_year INT NOT NULL,
	tb_per_week INT NOT NULL,
	PRIMARY KEY(tb_per_id),
	UNIQUE KEY(tb_per_week, tb_per_year)
);

CREATE TABLE IF NOT EXISTS  tb_workload(
	tb_wl_id INT NOT NULL AUTO_INCREMENT,
	tb_wl_id_so INT NOT NULL,
	tb_wl_id_person INT NOT NULL,
	tb_wl_id_per INT NOT NULL,
	tb_wl_percent FLOAT NOT NULL,
	PRIMARY KEY(tb_wl_id),
	UNIQUE KEY(tb_wl_id_so, tb_wl_id_person, tb_wl_id_per, tb_wl_percent),
	FOREIGN KEY (tb_wl_id_per) REFERENCES tb_period(tb_per_id),
	FOREIGN KEY (tb_wl_id_so) REFERENCES tb_service_order(tb_so_id),
	FOREIGN KEY(tb_wl_id_person) REFERENCES tb_person(tb_per_id)
);

CREATE TABLE IF NOT EXISTS  tb_ctrl_pendency(
    tb_ctrl_pd_id INT NOT NULL AUTO_INCREMENT,
    tb_ctrl_pd_id_pp INT,
    tb_ctrl_pd_id_sf INT,
    PRIMARY KEY(tb_ctrl_pd_id),
    FOREIGN KEY (tb_ctrl_pd_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
    FOREIGN KEY (tb_ctrl_pd_id_sf) REFERENCES tb_system_flex(tb_sf_id)

);
CREATE TABLE IF NOT EXISTS  tb_pendency(
	tb_pd_id INT NOT NULL AUTO_INCREMENT,
	tb_pd_id_so INT NOT NULL,
	tb_pd_id_disc_orig INT,
	tb_pd_id_disc_dest INT,
	tb_pd_desc TEXT,
	tb_pd_id_ctrl_pd INT NOT NULL,
	PRIMARY KEY(tb_pd_id),
	UNIQUE KEY(tb_pd_id_so, tb_pd_id_disc_orig, tb_pd_id_disc_dest, tb_pd_id_ctrl_pd),
	FOREIGN KEY (tb_pd_id_so) REFERENCES tb_service_order(tb_so_id),
	FOREIGN KEY (tb_pd_id_disc_orig) REFERENCES tb_discipline(tb_disc_id),
	FOREIGN KEY (tb_pd_id_disc_dest) REFERENCES tb_discipline(tb_disc_id),
	FOREIGN KEY (tb_pd_id_ctrl_pd) REFERENCES tb_ctrl_pendency(tb_ctrl_pd_id)

);

CREATE TABLE IF NOT EXISTS  tb_pendency_time(
	tb_pdt_id INT NOT NULL AUTO_INCREMENT,
	tb_pdt_id_pd INT NOT NULL,
	tb_pdt_time DATETIME NOT NULL,
	tb_pdt_status ENUM('NOVO', 'EM ANDAMENTO', 'CONCLUIDO', 'EM ESPERA', 'CANCELADO'),
	tb_pdt_id_person INT NOT NULL,
	tb_pdt_work_load FLOAT,
	PRIMARY KEY(tb_pdt_id),
	UNIQUE KEY(tb_pdt_id_pd, tb_pdt_time, tb_pdt_status),
	FOREIGN KEY(tb_pdt_id_pd) REFERENCES tb_pendency(tb_pd_id),
	FOREIGN KEY (tb_pdt_id_person) REFERENCES tb_person(tb_per_id)
);

CREATE TABLE IF NOT EXISTS  tb_tool(
	tb_tool_id INT NOT NULL AUTO_INCREMENT,
	tb_tool_name VARCHAR(100) NOT NULL,
	tb_tool_desc VARCHAR(500) NOT NULL,
	PRIMARY KEY(tb_tool_id),
	UNIQUE KEY(tb_tool_name)
);

CREATE TABLE IF NOT EXISTS  tb_access(
	tb_acc_id INT NOT NULL AUTO_INCREMENT,
	tb_acc_name VARCHAR(100) NOT NULL,
	tb_acc_desc VARCHAR(500) NOT NULL,
	PRIMARY KEY(tb_acc_id),
	UNIQUE(tb_acc_name)
);

CREATE TABLE IF NOT EXISTS  tb_tool_access(
	tb_to_ac_id INT NOT NULL AUTO_INCREMENT,
	tb_to_ac_id_per INT NOT NULL,
	tb_to_ac_id_tool INT NOT NULL,
	tb_to_ac_id_acc INT NOT NULL,
	PRIMARY KEY(tb_to_ac_id),
	UNIQUE KEY(tb_to_ac_id_per, tb_to_ac_id_tool),
	FOREIGN KEY (tb_to_ac_id_tool) REFERENCES tb_tool(tb_tool_id),
	FOREIGN KEY (tb_to_ac_id_acc) REFERENCES tb_acess(tb_acc_id),
	FOREIGN KEY (tb_to_ac_id_per) REFERENCES tb_person(tb_per_id)
);

#-- Flexibilidade tabelas de calculo-----------------------------------------
CREATE TABLE IF NOT EXISTS tb_dados_normas_guias_catalogos (
    tb_dngc_id INT NOT NULL AUTO_INCREMENT,
    tb_dngc_norma_dimensional TEXT,
    tb_dngc_nps TEXT,
    tb_dngc_dn TEXT,
    tb_dngc_od DOUBLE,
    tb_dngc_sch TEXT,
    tb_dngc_wall DOUBLE,
    tb_dngc_wpe DOUBLE,
    PRIMARY KEY(tb_dngc_id)
) ;

CREATE TABLE IF NOT EXISTS tb_propriedades_asme_b31_3(
    tb_pr_asme_id INT NOT NULL AUTO_INCREMENT,
    tb_pr_asme_spec_grade TEXT,
    tb_pr_asme_temperatura INT ,
    tb_pr_asme_tensao_admissivel DOUBLE,
    tb_pr_asme_modulo_elasticidade float(53),
    tb_pr_asme_tensao_ruptura INT,
    tb_pr_asme_tensao_escoamento INT ,
    tb_pr_asme_densidade INT,
    PRIMARY KEY(tb_pr_asme_id)
);

CREATE TABLE IF NOT EXISTS tb_propriedades_frp (
    tb_pro_frp_id INT NOT NULL AUTO_INCREMENT,
    tb_pro_frp_material TEXT,
    tb_pro_frp_porcentagem_peso DOUBLE,
    tb_pro_frp_densidade DOUBLE,
    tb_pro_frp_modulo_elasticidade DOUBLE,
    tb_pro_frp_tensao_ruptura DOUBLE,
    PRIMARY KEY(tb_pro_frp_id)
);

CREATE TABLE IF NOT EXISTS tb_vao_lira(
    tb_vl_id INT NOT NULL AUTO_INCREMENT,
    tb_vl_norma_dimensional TEXT,
    tb_vl_material TEXT,
    tb_vl_temperatura DOUBLE,
    tb_vl_densidade_fluido DOUBLE,
    tb_vl_nps TEXT,
    tb_vl_dn DOUBLE,
    tb_vl_od DOUBLE,
    tb_vl_sch TEXT,
    tb_vl_wall DOUBLE,
    tb_vl_wpe DOUBLE,
    tb_vl_espessura DOUBLE,
    tb_vl_area_vazia DOUBLE,
    tb_vl_area_metal DOUBLE,
    tb_vl_momento_de_inercia DOUBLE,
    tb_vl_momento_resistente DOUBLE,
    tb_vl_densidade DOUBLE,
    tb_vl_modulo_elasticidade DOUBLE,
    tb_vl_tensao_admissivel_basica DOUBLE,
    tb_vl_coeficiente_seguranca DOUBLE,
    tb_vl_tensao_admissivel_vao DOUBLE,
    tb_vl_area_secao_isolamento DOUBLE,
    tb_vl_peso_fluido DOUBLE,
    tb_vl_peso_tubo DOUBLE,
    tb_vl_peso_isolamento DOUBLE,
    tb_vl_peso_total_com_isolamento DOUBLE,
    tb_vl_od_wall DOUBLE,
    tb_vl_vao_maximo_criterio_de_tensao DOUBLE,
    tb_vl_vao_maximo_criterio_de_flecha DOUBLE,
    tb_vl_lcpeng DOUBLE,
    tb_vl_petrobras_n_57_silva_telles DOUBLE,
    tb_vl_jose_luiz_franca_filho DOUBLE,
    tb_vl_viga_apoiada DOUBLE,
    tb_vl_viga_ancorada DOUBLE,
    tb_vl_vao_maximo DOUBLE,
    tb_vl_flecha_meio_vao DOUBLE,
    tb_vl_carga_em_cada_apoio DOUBLE,
    PRIMARY KEY(tb_vl_id)
);

CREATE TABLE IF NOT EXISTS tb_hour_person_flex(
    tb_hpf_id INT NOT NULL AUTO_INCREMENT,
    tb_hpf_id_sf INT NOT NULL,
    tb_hpf_id_per INT NOT NULL,
    tb_hpf_hour FLOAT NOT NULL,
    PRIMARY KEY (tb_hpf_id),
    FOREIGN KEY (tb_hpf_id_sf) REFERENCES tb_system_flex(tb_sf_id),
    FOREIGN KEY (tb_hpf_id_per) REFERENCES tb_person(tb_per_id),
    UNIQUE KEY (tb_hpf_id_sf, tb_hpf_id_per, tb_hpf_hour)
);

CREATE TABLE IF NOT EXISTS tb_vpe(
    tb_vpe_id INT NOT  NULL AUTO_INCREMENT,
    tb_vpe_t INT NOT NULL,
    tb_vpe_a  FLOAT NOT NULL,
    tb_vpe_b  FLOAT NOT NULL,
    tb_vpe_type VARCHAR(10) NOT NULL,
    PRIMARY KEY (tb_vpe_id),
    UNIQUE KEY ( tb_vpe_t, tb_vpe_a, tb_vpe_b, tb_vpe_type)
);
CREATE TABLE IF NOT EXISTS tb_vpe_s(
    tb_vpe_s_id INT NOT  NULL AUTO_INCREMENT,
    tb_vpe_s_t INT NOT NULL,
    tb_vpe_s_s  FLOAT NOT NULL,
    tb_vpe_s_material VARCHAR(30) NOT NULL,
    PRIMARY KEY (tb_vpe_s_id),
    UNIQUE KEY ( tb_vpe_s_t, tb_vpe_s_s , tb_vpe_s_material)
);

CREATE TABLE IF NOT EXISTS `tb_pdms_project` (
  `tb_pdms_project_id` int NOT NULL AUTO_INCREMENT,
  `tb_pdms_project_id_so` int,
  `tb_pdms_project_nome` varchar(30),
  `tb_pdms_project_initials` varchar(10) NOT NULL,
  `tb_pdms_project_show` TINYINT,
  PRIMARY KEY (`tb_pdms_project_id`),
  FOREIGN KEY (`tb_pdms_project_id_so`) REFERENCES `tb_service_order` (`tb_so_id`),
  UNIQUE KEY (`tb_pdms_project_id_so`, `tb_pdms_project_nome`, `tb_pdms_project_initials`)
);

CREATE TABLE IF NOT EXISTS `tb_pdms_status` (
  `tb_pdms_status_id` int NOT NULL AUTO_INCREMENT,
  `tb_pdms_status_desc` text,
  `tb_pdms_status_nome` varchar(20),
  PRIMARY KEY (`tb_pdms_status_id`),
  UNIQUE KEY (`tb_pdms_status_nome`)
);

CREATE TABLE IF NOT EXISTS `tb_pdms_person` (
  `tb_pdms_person_id` int NOT NULL AUTO_INCREMENT,
  `tb_pdms_person_id_status` int NOT NULL,
  `tb_pdms_person_id_project` int NOT NULL,
  `tb_pdms_person_data` datetime NOT NULL,
  `tb_pdms_person_id_person` int NOT NULL,
  PRIMARY KEY (`tb_pdms_person_id`),
  FOREIGN KEY (`tb_pdms_person_id_status`) REFERENCES `tb_pdms_status` (`tb_pdms_status_id`),
  FOREIGN KEY (`tb_pdms_person_id_project`) REFERENCES `tb_pdms_project` (`tb_pdms_project_id`),
  FOREIGN KEY (`tb_pdms_person_id_person`) REFERENCES `tb_person` (`tb_per_id`),
  UNIQUE KEY (`tb_pdms_person_id_status`, `tb_pdms_person_data`, `tb_pdms_person_id_project`, `tb_pdms_person_id_person`)
);

CREATE TABLE IF NOT EXISTS tb_pdms_rev(
	tb_pdms_rev_id INT AUTO_INCREMENT,
	tb_pdms_rev_id_project INT NOT NULL,
	tb_pdms_rev_id_person INT NOT NULL,
	tb_pdms_rev_hour_start DATETIME NOT NULL,
	tb_pdms_rev_hour_finish DATETIME NOT NULL,
	tb_pdms_rev_reg INT,
	PRIMARY KEY (tb_pdms_rev_id),
	FOREIGN KEY (tb_pdms_rev_id_project) REFERENCES tb_pdms_project (tb_pdms_project_id),
	FOREIGN KEY (tb_pdms_rev_id_person) REFERENCES tb_person (tb_per_id),
	UNIQUE KEY (tb_pdms_rev_id_project, tb_pdms_rev_id_person, tb_pdms_rev_hour_start, tb_pdms_rev_hour_finish, tb_pdms_rev_reg)
);

CREATE TABLE if NOT EXISTS tb_logs(
	tb_log_id INT NOT NULL AUTO_INCREMENT,
	tb_log_id_person INT NOT NULL,
	tb_log_id_tool INT NOT NULL,
	tb_log_dt_acess DATETIME,
	PRIMARY KEY(tb_log_id),
	UNIQUE KEY(tb_log_id_person, tb_log_id_tool, tb_log_dt_acess),
	FOREIGN KEY(tb_log_id_person) REFERENCES tb_person(tb_per_id),
	FOREIGN KEY(tb_log_id_tool) REFERENCES tb_tool(tb_tool_id)
);

CREATE TABLE IF NOT EXISTS tb_tool_disc(
    tb_td_id INT NOT NULL AUTO_INCREMENT,
    tb_td_id_disc INT NOT NULL,
    tb_td_id_tool INT NOT NULL,
    tb_td_level INT NOT NULL,
    PRIMARY KEY (tb_td_id),
    UNIQUE KEY (tb_td_id_disc, tb_td_id_tool, tb_td_level),
    FOREIGN KEY (tb_td_id_disc) REFERENCES tb_discipline(tb_disc_id),
    FOREIGN KEY (tb_td_id_tool) REFERENCES tb_tool(tb_tool_id)
);

############################# TABELA DA DOCUMENTACAO #######################################
CREATE TABLE IF NOT EXISTS `documentacao_tbostipoItem` (
  `tb_os_listdoc_id` int(11) NOT NULL AUTO_INCREMENT,
  `tb_os_listdoc_id_so` int DEFAULT NULL,
  `tb_os_listdoc_num_os` int NOT NULL,
  `tb_os_listdoc_activate` tinyint DEFAULT TRUE,
  `tb_os_email_envio` varchar(200) DEFAULT NULL,
  PRIMARY KEY (`tb_os_listdoc_id`),
  UNIQUE KEY (`tb_os_listdoc_num_os`)
);

CREATE TABLE IF NOT EXISTS `documentacao_tbidgreendocs` (
  tb_idgreen_id int NOT NULL AUTO_INCREMENT,
  tb_idgreen_id_projeto BIGINT NOT NULL ,
  tb_idgreen_nome_campo VARCHAR(200) NOT NULL ,
  tb_idgreen_number_id INT NOT NULL ,
  PRIMARY KEY (tb_idgreen_id),
  FOREIGN KEY (tb_idgreen_id_projeto) REFERENCES documentacao_tbprojects(id),
  UNIQUE KEY (tb_idgreen_nome_campo, tb_idgreen_id_projeto)
);

CREATE TABLE IF NOT EXISTS `documentacao_logs_requests`(
    tb_log_req_id INT NOT NULL AUTO_INCREMENT,
    tb_log_req_url_request TEXT NOT NULL,
    tb_log_req_method VARCHAR (10) NOT NULL,
    tb_log_req_time_now TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    tb_log_req_type VARCHAR(20) NOT NULL,
    PRIMARY KEY(tb_log_req_id)
);

CREATE TABLE IF NOT EXISTS documentacao_tbosprojects(
    tb_osp_id INT NOT NULL AUTO_INCREMENT,
    tb_osp_id_projeto bigint not null,
    tb_osp_id_service_order INT NOT NULL,
    tb_osp_status ENUM('ATIVO', 'INATIVO') NOT NULL,
    tb_osp_status_validador ENUM('ATIVO', 'INATIVO') NOT NULL,
    primary key(tb_osp_id),
    FOREIGN KEY(tb_osp_id_projeto) REFERENCES documentacao_tbprojects(id),
    unique key(tb_osp_id_projeto, tb_osp_id_service_order)''
);

CREATE TABLE IF NOT EXISTS documentacao_tb_templates_sheet(
    id int not null AUTO_INCREMENT,
    tmp_sheet_name VARCHAR(100) NOT NULL,
    tmp_sheet_land_prot INT NOT NULL, -- 1 para retrato, 0 para paisagem
    tmp_sheet_name_printer VARCHAR(200) INT NOT NULL,
    tmp_sheet_x_pdf_len float not null,
    tmp_sheet_y_pdf_len float not null,
    tmp_sheet_x_img_len float not null,
    tmp_sheet_y_img_len float not null,
    primary key (id),
    unique key (tmp_sheet_name)
);

CREATE TABLE if NOT EXISTS documentacao_tb_templates(
	id INT NOT NULL AUTO_INCREMENT,
	template_os INT NOT NULL,
	template_id_sheet INT NOT NULL,
	template_path VARCHAR(1000) NOT null,
	template_path_highlighted_crops VARCHAR(1000) NOT null,
	template_nome VARCHAR(50) NOT null,
	template_data DATETIME NOT NULL,
    template_status ENUM('ATIVO', 'INATIVO') NOT NULL,
	PRIMARY KEY(id),
	UNIQUE KEY(template_os, template_nome),
    foreign key (template_id_sheet) REFERENCES documentacao_tb_templates_sheet(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS documentacao_tb_campos_mapeados_template(
    tb_cmt_id INT NOT NULL AUTO_INCREMENT,
    tb_cmt_alias VARCHAR(100) not null,
    tb_cmt_nome_green VARCHAR(100) not null,
    PRIMARY KEY(tb_cmt_id),
    unique key(tb_cmt_alias)
);

CREATE TABLE IF NOT EXISTS documentacao_tb_crops(
    id INT NOT NULL AUTO_INCREMENT,
    id_template INT NOT NULL,
    id_campos_gren INT NOT NULL,
    crop_x1 INT NOT NULL,
    crop_Y1 INT NOT NULL,
    crop_x2 INT NOT NULL,
    crop_Y2 INT NOT NULL,
    primary key(id),
    FOREIGN KEY (id_template) REFERENCES documentacao_tb_templates(id) ON CASCADE DELETE,
    FOREIGN KEY (id_campos_gren) REFERENCES documentacao_tb_campos_mapeados_template(tb_cmt_id) ON CASCADE DELETE,
    UNIQUE KEY(id_template, id_campos_gren)
);

CREATE TABLE IF NOT EXISTS documentacao_tb_request_doc(
    tb_req_d_id INT NOT NULL AUTO_INCREMENT,
    tb_req_d_id_person INT NOT NULL,
    tb_req_d_datetime_send TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    tb_req_d_status enum('NÃO VERIFICADO', 'APROVADO', 'REPROVADO') NOT NULL DEFAULT 'NÃO VERIFICADO',
    tb_req_d_projeto INT NOT NULL,
    tb_req_d_tipo_item INT NOT NULL,
    tb_req_d_tipo_obs TEXT,
    PRIMARY KEY(tb_req_d_id)
);

CREATE TABLE IF NOT EXISTS documentacao_tb_docs_in_request(
    tb_docs_in_req_id INT NOT NULL AUTO_INCREMENT,
    tb_docs_in_req_id_req_d INT NOT NULL,
    tb_docs_in_req_name_file varchar(255) NOT NULL ,
    tb_docs_in_req_path_to_file text NOT NULL,
    tb_docs_in_req_obs text,
    tb_docs_in_req_format varchar(50),
    tb_docs_in_req_path_to_file_pdf text,
    tb_docs_in_req_status ENUM('NÃO VERIFICADO', 'APROVADO', 'REPROVADO') not null DEFAULT 'NÃO VERIFICADO',
    tb_docs_in_req_datetime_update TIMESTAMP NOT NULL ON UPDATE CURRENT_TIMESTAMP,
    tb_docs_in_req_last_modified_id_person INT NOT NULL,
    PRIMARY KEY(tb_docs_in_req_id),
    foreign key (tb_docs_in_req_id_req_d) references documentacao_tb_request_doc(tb_req_d_id)  ON DELETE CASCADE,
    UNIQUE KEY(tb_docs_in_req_id_req_d, tb_docs_in_req_name_file)
);

CREATE TABLE if not exists documentacao_tb_docs_in_request_fields(
    tb_docs_in_req_fd_id INT NOT NULL AUTO_INCREMENT,
    tb_docs_in_req_fd_id_docs_in_req INT NOT NULL ,
    tb_docs_in_req_fd_body TEXT NOT NULL,
    tb_docs_in_req_fd_path_to_image TEXT NOT NULL,
    tb_docs_in_req_fd_obs TEXT,
    tb_docs_in_req_fd_field_name varchar(255) NOT NULL,
    tb_docs_in_req_fd_status ENUM('APROVADO', 'REPROVADO', 'NÃO VERIFICADO') not null DEFAULT 'NÃO VERIFICADO',
    PRIMARY KEY(tb_docs_in_req_fd_id),
    FOREIGN KEY(tb_docs_in_req_fd_id_docs_in_req) references documentacao_tb_docs_in_request(tb_docs_in_req_id) ON DELETE CASCADE

);

CREATE TABLE IF NOT EXISTS tb_gerente_unidades_glpi(
    tb_und_id INT NOT NULL AUTO_INCREMENT,
    tb_und_is_manager BOOLEAN,
    tb_und_manager INT NOT NULL,
    tb_und_desc ENUM('ENG','ENE','FAB','GERAL'),
    PRIMARY KEY (tb_und_id),
    FOREIGN KEY (tb_und_manager) REFERENCES tb_person(tb_per_id)
);

CREATE TABLE IF NOT EXISTS tb_header_table_a1mat(
    tb_hea_a1mat_id INT NOT NULL AUTO_INCREMENT,
    tb_hea_a1mat_desc VARCHAR(30) NOT NULL,
    tb_hea_a1mat_db_col VARCHAR(30) NOT NULL,
    PRIMARY KEY (tb_hea_a1mat_id),
    UNIQUE KEY (tb_hea_a1mat_desc)
);

CREATE TABLE IF NOT EXISTS tb_aniver_schedule(
    tb_an_sc_id INT NOT NULL AUTO_INCREMENT,
    tb_an_sc_id_person int not null,
    tb_an_sc_send_aniv BOOLEAN NOT NULL,
    tb_an_sc_send_aniv_work BOOLEAN NOT NULL,
    tb_an_sc_send_consider_aniv BOOLEAN NOT NULL,
    tb_an_sc_send_consider_time datetime,
    tb_an_sc_send_consider_aniv_work BOOLEAN NOT NULL,
    tb_an_sc_send_consider_time_work datetime,
    PRIMARY KEY (tb_an_sc_id),
    FOREIGN KEY (tb_an_sc_id_person) REFERENCES tb_person (tb_per_id),
    UNIQUE KEY (tb_an_sc_id_person)
);

CREATE TABLE IF NOT EXISTS tb_historic_task(
    tb_hist_task_id INT NOT NULL AUTO_INCREMENT,
    tb_hist_task_id_person int NOT null,
    tb_hist_task_id_task VARCHAR(255) NOT NULL,
    tb_hist_task_task_name VARCHAR(255) NOT NULL,
    PRIMARY KEY (tb_hist_task_id)
);

CREATE TABLE IF NOT EXISTS tb_logs_vpn (
  tb_log_vpn_id int(11) NOT NULL AUTO_INCREMENT,
  tb_log_vpn_id_per int(11) NOT NULL,
  tb_log_vpn_action enum('connected','disconnected','authenticated','statistics') NOT NULL,
  tb_log_vpn_ip varchar(100) DEFAULT NULL,
  tb_log_vpn_time datetime DEFAULT NULL,
  tb_log_vpn_receive int(100) DEFAULT NULL,
  tb_log_vpn_sent int(100) DEFAULT NULL,
  PRIMARY KEY (tb_log_vpn_id),
  UNIQUE KEY tb_log_pf_id_per (tb_log_vpn_id_per,tb_log_vpn_action,tb_log_vpn_time) USING BTREE,
  CONSTRAINT FK_tb_logs_vpn_tb_person FOREIGN KEY (tb_log_vpn_id_per) REFERENCES tb_person (tb_per_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tb_logs_blocked (
  tb_logs_blocked_id int(11) NOT NULL AUTO_INCREMENT,
  tb_logs_blocked_policyname varchar(100) DEFAULT NULL,
  tb_logs_blocked_country varchar(100) DEFAULT NULL,
  tb_logs_blocked_ip varchar(100) DEFAULT NULL,
  tb_logs_blocked_time datetime DEFAULT NULL,
  tb_logs_blocked_receive int(100) DEFAULT NULL,
  tb_logs_blocked_sent int(100) DEFAULT NULL,
  PRIMARY KEY (tb_logs_blocked_id) USING BTREE,
  UNIQUE KEY (tb_logs_blocked_policyname,tb_logs_blocked_country,tb_logs_blocked_ip,tb_logs_blocked_time) USING BTREE
)


CREATE TABLE IF NOT EXISTS tb_local_map (
  tb_local_map_id int(11) NOT NULL AUTO_INCREMENT,
  tb_local_map_level ENUM('N1', 'N2') DEFAULT NULL,
  tb_local_map_count int(100) DEFAULT NULL,
  tb_local_map_pos_x int(100) DEFAULT NULL,
  tb_local_map_pos_y int(100) DEFAULT NULL,
  tb_local_map_width int(100) DEFAULT NULL,
  tb_local_map_height int(100) DEFAULT NULL,
  tb_local_map_main_width int(100) DEFAULT NULL,
  tb_local_map_main_height int(100) DEFAULT NULL,
  PRIMARY KEY (tb_local_map_id)
);

CREATE TABLE IF NOT EXISTS tb_local_user (
  tb_local_user_id INT(11) NOT NULL AUTO_INCREMENT,
  tb_local_user_id_per INT(11) DEFAULT NULL,
  tb_local_user_computer VARCHAR(100) DEFAULT NULL,
  tb_local_user_status ENUM('PRESENTE', 'HOME-OFFICE') DEFAULT NULL,
  tb_local_user_id_map INT(11) DEFAULT NULL,
  tb_local_user_image VARCHAR(50) DEFAULT NULL,
  PRIMARY KEY (tb_local_user_id),
  FOREIGN KEY (tb_local_user_id_per) REFERENCES tb_person(tb_per_id),
  FOREIGN KEY (tb_local_user_id_map) REFERENCES tb_local_map(tb_local_map_id)
);

CREATE TABLE IF NOT EXISTS tb_task_name (
  tb_task_name_id INT(11) NOT NULL AUTO_INCREMENT,
  tb_task_name_desc VARCHAR(100) NOT NULL,
  tb_task_name_desc_fantasy VARCHAR(100) NOT NULL,
  PRIMARY KEY (tb_task_name_id),
  UNIQUE KEY (tb_task_name_desc)
)

CREATE TABLE IF NOT EXISTS tb_task_tool_related (
  tb_task_tool_r_id INT(11) NOT NULL AUTO_INCREMENT,
  tb_task_tool_r_id_task_name INT(100) NOT NULL,
  tb_task_tool_r_id_tool INT(100) NOT NULL,
  PRIMARY KEY (tb_task_tool_r_id),
  FOREIGN KEY (tb_task_tool_r_id_task_name) REFERENCES tb_task_name(tb_task_name_id),
  FOREIGN KEY (tb_task_tool_r_id_tool) REFERENCES tb_tool(tb_tool_id)
)

