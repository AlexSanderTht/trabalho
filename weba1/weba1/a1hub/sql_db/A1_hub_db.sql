IF NOT EXISTS(SELECT * FROM sys.databases WHERE name = 'db_a1hub2')
  BEGIN
    CREATE DATABASE [db_a1hub2]
  END
GO
  USE [db_a1hub2]
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_list_pipe' and xtype='U')
BEGIN
	CREATE TABLE tb_list_pipe (
	tb_lp_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_lp_id_os INT NOT NULL,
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
	CONSTRAINT ak_tb_list_pipe UNIQUE(tb_lp_pid_no,tb_lp_tag_pipe, tb_lp_id_os)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_status' and xtype='U')
BEGIN
	CREATE TABLE  tb_status(
	tb_st_id INT PRIMARY KEY IDENTITY(1, 1),
	tb_st_discipline VARCHAR (50) NOT NULL,
	tb_st_work_status VARCHAR(100) NOT NULL,
	tb_st_description VARCHAR(1024) NOT NULL,
	tb_st_percentual_advance VARCHAR(5) NOT NULL,
	tb_st_type_of_ctrl INT NOT NULL,
	tb_st_weitgh FLOAT NOT NULL,
	CONSTRAINT ak_tb_status UNIQUE(tb_st_type_of_ctrl, tb_st_discipline, tb_st_work_status)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pipe_main' and xtype='U')
BEGIN
	CREATE TABLE  tb_pipe_main (
	tb_pm_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_pm_id_lp INT,
	tb_pm_id_os INT NOT NULL,
	tb_pm_area CHAR (4) NOT NULL,
	tb_pm_fluid CHAR (3) NOT NULL,
	tb_pm_sequential CHAR (4) NOT NULL,
	tb_pm_type CHAR(1) NOT NULL,
	CONSTRAINT ak_tb_pipe_father UNIQUE(tb_pm_area,tb_pm_fluid,tb_pm_sequential,tb_pm_type, tb_pm_id_os),
	CONSTRAINT fk_lp_pm FOREIGN KEY (tb_pm_id_lp) REFERENCES tb_list_pipe (tb_lp_id)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pipe_part' and xtype='U')
BEGIN
	CREATE TABLE  tb_pipe_part(
	tb_pp_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_pp_id_pm INT NOT NULL,
	tb_pp_status INT NOT NULL,
	tb_pp_ref VARCHAR(40) NOT NULL,
	tb_pp_diameter VARCHAR(5) NOT NULL,
	tb_pp_spec VARCHAR(10) NOT NULL,
	tb_pp_suffix VARCHAR(10),
	tb_pp_doc_numb VARCHAR(40),
	CONSTRAINT fk_pf_pp FOREIGN KEY (tb_pp_id_pm) REFERENCES tb_pipe_main(tb_pm_id),
	CONSTRAINT ak_tb_pipe_part UNIQUE(tb_pp_id_pm,tb_pp_diameter,tb_pp_spec,tb_pp_suffix)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pipe_part_time' and xtype='U')
BEGIN
	CREATE TABLE  tb_pipe_part_time(
	tb_ppt_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_ppt_id_pp INT NOT NULL,
	tb_ppt_id_st INT NOT NULL,
	tb_ppt_time_update DATETIME  NOT NULL,
	tb_ppt_name VARCHAR(100) NOT NULL,
	CONSTRAINT fk_pp_ppt FOREIGN KEY (tb_ppt_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	CONSTRAINT fk_stt_ppt FOREIGN KEY (tb_ppt_id_st) REFERENCES tb_status(tb_st_id),
	CONSTRAINT ak_tb_pipe_son_time UNIQUE (tb_ppt_id_pp, tb_ppt_time_update)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_name_arc' and xtype='U')
BEGIN
	CREATE TABLE  tb_name_arc(
	tb_na_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_na_id_os INT NOT NULL,
	tb_na_name VARCHAR(100) NOT NULL,
	CONSTRAINT ak_tb_name_arc UNIQUE(tb_na_name, tb_na_id_os)
	);
END
GO

--########################################## flex #####################################

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_system_flex' and xtype='U')
BEGIN
	CREATE TABLE  tb_system_flex(
	tb_sf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_sf_name VARCHAR(10) NOT NULL,
	tb_sf_id_os INT NOT NULL,
	tb_sf_rev INT NOT NULL,
	CONSTRAINT ak_tb_system_flex UNIQUE(tb_sf_name, tb_sf_id_os, tb_sf_rev)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pipe_flex' and xtype='U')
BEGIN
	CREATE TABLE  tb_pipe_flex(
	tb_pf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_pf_id_sf INT NOT NULL,
	tb_pf_id_pp INT,
	tb_pf_tag_flex VARCHAR(50) NOT NULL,
	tb_pf_design_temperature VARCHAR(5),
	tb_pf_design_pressure VARCHAR(5),
	tb_pf_operation_temperature VARCHAR(5),
	tb_pf_operation_pressure VARCHAR(5),
	tb_pf_test_pressure VARCHAR(5),
	tb_pf_remark varchar(50),
	CONSTRAINT fk_pp_lf FOREIGN KEY (tb_pf_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	CONSTRAINT fk_sf_lf FOREIGN KEY (tb_pf_id_sf) REFERENCES tb_system_flex(tb_sf_id),
	CONSTRAINT ak_tb_pipe_flex UNIQUE(tb_pf_id_sf, tb_pf_tag_flex)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_work_system_flex' and xtype='U')
	BEGIN
	CREATE TABLE  tb_work_system_flex(
	tb_wsf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_wsf_id_sf INT NOT NULL,
	tb_wsf_conn_sf VARCHAR(10),
	tb_wsf_total_lines INT,
	tb_wsf_calc_lines INT,
	tb_wsf_project VARCHAR(15),
	tb_wsf_resp_analyze VARCHAR(15),
	tb_wsf_observ TEXT,
	tb_wsf_rework VARCHAR(50),
	tb_wsf_hyd VARCHAR(5),
	tb_wsf_sus VARCHAR(5),
	tb_wsf_exp VARCHAR(5),
	tb_wsf_freq_1 VARCHAR(5),
	tb_wsf_ope VARCHAR(5),
	tb_wsf_notes TEXT,
	tb_wsf_link VARCHAR(1024),
	CONSTRAINT fk_sf_wsf FOREIGN KEY (tb_wsf_id_sf) REFERENCES tb_system_flex(tb_sf_id),
	CONSTRAINT ak_tb_work_system_flex UNIQUE (tb_wsf_id_sf)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_system_flex_time' and xtype='U')
BEGIN
	CREATE TABLE  tb_system_flex_time(
	tb_sft_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_sft_id_st INT NOT NULL,
	tb_sft_id_sf INT NOT NULL,
	tb_sft_time_update DATETIME NOT NULL
	CONSTRAINT ak_tb_system_flex_time UNIQUE(tb_sft_id_st, tb_sft_id_sf, tb_sft_time_update)
	CONSTRAINT fk_sft_st FOREIGN KEY (tb_sft_id_st) REFERENCES tb_status(tb_st_id),
	CONSTRAINT fk_sft_sf FOREIGN KEY (tb_sft_id_sf) REFERENCES tb_system_flex(tb_sf_id)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_greendocs' and xtype='U')
BEGIN
	CREATE TABLE tb_greendocs(
	tb_gd_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_gd_id_pp INT,
	tb_gd_id_os INT NOT NULL,
	tb_gd_rev INT NOT NULL,
	tb_gd_doc_num VARCHAR(50) NOT NULL,
	tb_gd_tag VARCHAR(50),
	tb_gd_cod VARCHAR(30),
	tb_gd_status VARCHAR(30),
	tb_gd_acti VARCHAR(30),
	tb_gd_time DATETIME,
	CONSTRAINT fk_pp_gd FOREIGN KEY (tb_gd_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	CONSTRAINT ak_tb_greendocs UNIQUE(tb_gd_doc_num)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_lmt' and xtype='U')
BEGIN
	CREATE TABLE  tb_lmt(
	tb_lmt_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_lmt_id_pp INT NOT NULL,
	tb_lmt_code VARCHAR(30) NOT NULL,
	tb_lmt_description TEXT,
	tb_lmt_un VARCHAR(5),
	tb_lmt_dimension VARCHAR(20),
	tb_lmt_total_qty FLOAT,
	tb_lmt_total_weght FLOAT,
	CONSTRAINT fk_pp_lmt FOREIGN KEY (tb_lmt_id_pp) REFERENCES tb_pipe_part(tb_pp_id),
	CONSTRAINT ak_tb_lmt UNIQUE(tb_lmt_id_pp, tb_lmt_code)
	);
END
GO


IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_encode' and xtype='U')
BEGIN
	CREATE TABLE  tb_encode(
	tb_enc_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_enc_id_os INT NOT NULL,
	tb_enc_area_name VARCHAR(100) NOT NULL,
	tb_enc_encode CHAR(4) NOT NULL,
	tb_enc_area_num CHAR(4) NOT NULL,
	CONSTRAINT ak_tb_encode UNIQUE(tb_enc_id_os, tb_enc_area_name, tb_enc_encode, tb_enc_area_num)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_type_of_ctrl' and xtype='U')
BEGIN
	CREATE TABLE  tb_type_of_ctrl(
	tb_toc_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_toc_id_os INT NOT NULL,
	tb_toc_tub INT NOT NULL,
	tb_toc_flex INT NOT NULL,
	CONSTRAINT ak_tb_type_of_ctrl UNIQUE(tb_toc_id_os, tb_toc_tub, tb_toc_flex)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_period' and xtype='U')
BEGIN
	CREATE TABLE  tb_period(
	tb_per_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_per_year INT NOT NULL,
	tb_per_week INT NOT NULL,
	CONSTRAINT ak_tb_period UNIQUE(tb_per_week, tb_per_year)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_workload' and xtype='U')
BEGIN
	CREATE TABLE  tb_workload(
	tb_wl_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_wl_id_os INT NOT NULL,
	tb_wl_id_cg INT NOT NULL,
	tb_wl_id_per INT NOT NULL,
	tb_wl_percent FLOAT NOT NULL,
	CONSTRAINT ak_tb_workload UNIQUE(tb_wl_id_os, tb_wl_id_cg, tb_wl_id_per, tb_wl_percent),
	CONSTRAINT fk_wl_per FOREIGN KEY (tb_wl_id_per) REFERENCES tb_period(tb_per_id)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pendency' and xtype='U')
BEGIN
	CREATE TABLE  tb_pedency(
	tb_pd_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_pd_id_os INT NOT NULL,
	tb_pd_id_area INT NOT NULL,
	tb_pd_id_pp INT,
	tb_pd_id_sf INT,
	tb_pd_id_cg INT NOT NULL,
	tb_pd_time DATETIME NOT NULL,
	tb_pd_status VARCHAR(15) NOT NULL CHECK (tb_pd_status IN('NOVO', 'EM ANDAMENTO', 'CONCLUIDO', 'EM ESPERA', 'CANCELADO') )
	CONSTRAINT ak_tb_pendency UNIQUE(tb_pd_id_os, tb_pd_id_area, tb_pd_id_pp, tb_pd_id_sf, tb_pd_id_cg)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pendency_time' and xtype='U')
BEGIN
	CREATE TABLE  tb_pedency_time(
	tb_pdt_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_pdt_id_pd INT NOT NULL,
	tb_pdt_time DATETIME NOT NULL,
	tb_pdt_status VARCHAR(15) NOT NULL CHECK (tb_pdt_status IN('NOVO', 'EM ANDAMENTO', 'CONCLUIDO', 'EM ESPERA', 'CANCELADO') )
	CONSTRAINT ak_tb_pendency_time UNIQUE(tb_pdt_id_pd, tb_pdt_time, tb_pdt_status)
	);
END
GO


IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_tool' and xtype='U')
BEGIN
	CREATE TABLE  tb_tool(
	tb_tool_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_tool_name INT NOT NULL,
	CONSTRAINT ak_tb_tool UNIQUE(tb_tool_name)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_acess' and xtype='U')
BEGIN
	CREATE TABLE  tb_acess(
	tb_acc_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_acc_name VARCHAR(50) NOT NULL,
	tb_acc_desc VARCHAR(200) NOT NULL,
	CONSTRAINT ak_tb_acess UNIQUE(tb_acc_name)
	);
END
GO


IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_tool_access' and xtype='U')
BEGIN
	CREATE TABLE  tb_tool_access(
	tb_to_ac_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_to_ac_id_cg INT NOT NULL,
	tb_to_ac_id_tool INT NOT NULL,
	tb_to_ac_id_acc INT NOT NULL,
	CONSTRAINT ak_tb_toll_acess UNIQUE(tb_to_ac_id_cg, tb_to_ac_id_tool),
	CONSTRAINT fk_tool_acess_tool FOREIGN KEY (tb_to_ac_id_tool) REFERENCES tb_tool(tb_tool_id),
	CONSTRAINT fk_tool_acess_acess FOREIGN KEY (tb_to_ac_id_acc) REFERENCES tb_acess(tb_acc_id)
	);
END
GO