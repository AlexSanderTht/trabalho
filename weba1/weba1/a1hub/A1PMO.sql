IF NOT EXISTS(SELECT * FROM sys.databases WHERE name = 'db_a1hub')
  BEGIN
    CREATE DATABASE [db_a1hub]
  END
GO
  USE [db_a1hub]
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_list_pipe' and xtype='U')
BEGIN
	CREATE TABLE tb_list_pipe (
	tb_lp_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_os_num_os INT NOT NULL,
	tb_lp_pid_no VARCHAR(40) NOT NULL,
	tb_lp_tag_pipe VARCHAR(40) NOT NULL,
	tb_lp_material VARCHAR(50),
	tb_lp_pressure_oper VARCHAR(5),
	tb_lp_temperature_oper VARCHAR(5),
	tb_lp_type VARCHAR(5),
	CONSTRAINT ak_tb_list_pipe UNIQUE(tb_lp_pid_no,tb_lp_tag_pipe)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_status' and xtype='U')
BEGIN
	CREATE TABLE  tb_status(
	tb_st_id INT PRIMARY KEY IDENTITY(1, 1),
	tb_cl_id INT,
	tb_st_discipline VARCHAR (20) NOT NULL,
	tb_st_work_status VARCHAR(20) NOT NULL,
	tb_st_description VARCHAR(1024) NOT NULL,
	tb_st_percential_advance VARCHAR(5) NOT NULL,
	CONSTRAINT ak_tb_status UNIQUE(tb_cl_id, tb_st_discipline, tb_st_work_status)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pipe_father' and xtype='U')
BEGIN
	CREATE TABLE  tb_pipe_father (
	tb_pf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_lp_id INT,
	tb_pf_area CHAR (4) NOT NULL,
	tb_pf_fluid CHAR (3) NOT NULL,
	tb_pf_sequential CHAR (4) NOT NULL,
	tb_pf_type CHAR(1) NOT NULL,
	CONSTRAINT ak_tb_pipe_father UNIQUE(tb_pf_area,tb_pf_fluid,tb_pf_sequential,tb_pf_type),
	CONSTRAINT fk_lp_pf FOREIGN KEY (tb_lp_id) REFERENCES tb_list_pipe (tb_lp_id)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pipe_son' and xtype='U')
BEGIN
	CREATE TABLE  tb_pipe_son(
	tb_ps_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_pf_id INT NOT NULL,
	tb_ps_status INT NOT NULL,
	tb_ps_ref VARCHAR(40) NOT NULL,
	tb_ps_diameter VARCHAR(5) NOT NULL,
	tb_ps_spec VARCHAR(10) NOT NULL,
	tb_ps_suffix VARCHAR(10),
	tb_ps_doc_numb VARCHAR(40),
	CONSTRAINT fk_pf_ps FOREIGN KEY (tb_pf_id) REFERENCES tb_pipe_father(tb_pf_id),
	CONSTRAINT ak_tb_pipe_son UNIQUE(tb_pf_id,tb_ps_diameter,tb_ps_spec,tb_ps_suffix)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_pipe_son_time' and xtype='U')
BEGIN
	CREATE TABLE  tb_pipe_son_time(
	tb_pst_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_ps_id INT NOT NULL,
	tb_st_id INT NOT NULL,
	tb_pst_time_update DATETIME  NOT NULL,
	tb_pst_name VARCHAR(100) NOT NULL,
	CONSTRAINT fk_ps_pst FOREIGN KEY (tb_ps_id) REFERENCES tb_pipe_son(tb_ps_id),
	CONSTRAINT fk_stt_pst FOREIGN KEY (tb_st_id) REFERENCES tb_status(tb_st_id),
	CONSTRAINT ak_tb_pipe_son_time UNIQUE (tb_ps_id,tb_pst_time_update)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_client' and xtype='U')
BEGIN
	CREATE TABLE  tb_client(
	tb_cl_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_cl_name VARCHAR(20) NOT NULL,
	CONSTRAINT ak_tb_client UNIQUE (tb_cl_name)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_name_arc' and xtype='U')
BEGIN
	CREATE TABLE  tb_name_arc(
	tb_na_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_na_name VARCHAR(100) NOT NULL,
	CONSTRAINT ak_tb_name_arc UNIQUE(tb_na_name)
	);
END
GO

--########################################## flex #####################################
IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_status_system_flex' and xtype='U')
BEGIN
	CREATE TABLE  tb_status_system_flex(
	tb_ssf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_ssf_advance VARCHAR(40) NOT NULL,
	tb_ssf_weight FLOAT
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_system_flex' and xtype='U')
BEGIN
	CREATE TABLE  tb_system_flex(
	tb_sf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_sf_name VARCHAR(10) NOT NULL,
	tb_sf_design_temperature VARCHAR(8) NOT NULL,
	tb_sf_operation_temperature VARCHAR(8) NOT NULL,
	tb_sf_design_pressure VARCHAR(8) NOT NULL,
	tb_sf_operation_pressure VARCHAR(8) NOT NULL,
	tb_sf_test_pressure VARCHAR(8) NOT NULL,
	tb_sf_remark VARCHAR(50),
	CONSTRAINT ak_tb_system_flex UNIQUE(tb_sf_name)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_line_flex' and xtype='U')
BEGIN
	CREATE TABLE  tb_line_flex(
	tb_lf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_sf_id INT NOT NULL,
	tb_ps_id INT,
	tb_lf_line_name VARCHAR(50) NOT NULL,
	CONSTRAINT fk_ps_lf FOREIGN KEY (tb_ps_id) REFERENCES tb_pipe_son(tb_ps_id),
	CONSTRAINT fk_sf_lf FOREIGN KEY (tb_sf_id) REFERENCES tb_system_flex(tb_sf_id)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_work_system_flex' and xtype='U')
	BEGIN
	CREATE TABLE  tb_work_system_flex(
	tb_wsf_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_sf_id INT,
	tb_wsf_total_lines INT,
	tb_wsf_calc_lines INT,
	tb_wsf_project VARCHAR(15),
	tb_wsf_resp_model VARCHAR(15),
	tb_wsf_resp_analyze VARCHAR(15),
	tb_wsf_observ TEXT,
	tb_wsf_release_F1 VARCHAR(30),
	tb_wsf_analyzing_F2 VARCHAR(30),
	tb_wsf_calculating_F3 VARCHAR(30),
	tb_wsf_adjusting_F4 VARCHAR(30),
	tb_wsf_rework VARCHAR(50),
	CONSTRAINT fk_sf_wsf FOREIGN KEY (tb_sf_id) REFERENCES tb_system_flex(tb_sf_id)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_arrangement_flex' and xtype='U')
BEGIN
	CREATE TABLE tb_arrangement_flex(
	tb_af_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_sf_id INT NOT NULL,
	tb_af_type VARCHAR(15) NOT NULL,
	tb_af_cii VARCHAR(5),
	tb_af_hyd VARCHAR(5),
	tb_af_sus VARCHAR(5),
	tb_af_exp VARCHAR(5),
	tb_af_f1 VARCHAR(5),
	tb_af_notes TEXT,
	CONSTRAINT fk_sf_af FOREIGN KEY (tb_sf_id) REFERENCES tb_system_flex(tb_sf_id)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_system_flex_time' and xtype='U')
BEGIN
	CREATE TABLE  tb_system_flex_time(
	tb_sft_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_ssf_id INT NOT NULL,
	tb_sf_id INT NOT NULL,
	tb_sft_time_update DATETIME NOT NULL
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_lmt' and xtype='U')
BEGIN
	CREATE TABLE  tb_lmt(
	tb_lmt_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_ps_id INT NOT NULL,
	tb_lmt_andritz_code VARCHAR(30) NOT NULL,
	tb_lmt_description TEXT,
	tb_lmt_un VARCHAR(5),
	tb_lmt_dimension VARCHAR(20),
	tb_lmt_total_qty FLOAT,
	tb_lmt_total_weght FLOAT,
	CONSTRAINT fk_ps_lmt FOREIGN KEY (tb_ps_id) REFERENCES tb_pipe_son(tb_ps_id),
	CONSTRAINT ak_tb_lmt UNIQUE(tb_ps_id,tb_lmt_andritz_code)
	);
END
GO

IF NOT EXISTS(SELECT * FROM sysobjects WHERE name='tb_greendocs' and xtype='U')
BEGIN
	CREATE TABLE tb_greendocs(
	tb_gd_id INT PRIMARY KEY IDENTITY (1, 1),
	tb_ps_id INT,
	tb_gd_rev INT NOT NULL,
	tb_gd_doc_num VARCHAR(50),
	tb_gd_tag VARCHAR(50),
	tb_gd_cod VARCHAR(30),
	tb_gd_status VARCHAR(30),
	tb_gd_acti VARCHAR(30),
	CONSTRAINT fk_ps_gd FOREIGN KEY (tb_ps_id) REFERENCES tb_pipe_son(tb_ps_id),
	CONSTRAINT ak_tb_greendocs UNIQUE(tb_gd_doc_num)
	);
END
GO


INSERT INTO dbo.tb_client VALUES('Andritz');
INSERT INTO dbo.tb_client VALUES('A1 Engenharia');

INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','P0','Linha criada vazia','5%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','P1','Modelagem preliminar','20%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','P2','Suportação básica. Liberada para Imt preliminar','40%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','P3','Modelagem certificada. Liberada para flexibilidade e review','70%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','P4','Suportação certificada. Liverada para Imt para compra','95%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','P5','Linha concluida','100%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','P7','Linha existente','100%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','NOT CONTROLLED','Não controlado','0%');
INSERT INTO dbo.tb_status VALUES((SELECT tb_cl_id FROM dbo.tb_client WHERE tb_cl_name = 'Andritz'),'TUBULAÇÃO','EXISTING PIPE','Linha existente','100%');

INSERT INTO dbo.tb_status_system_flex VALUES ('OK, estudo concluído',0.6);
INSERT INTO dbo.tb_status_system_flex VALUES ('Em estudo',0.6);
INSERT INTO dbo.tb_status_system_flex VALUES ( 'Aguardando Tubulação (F0)',0.05);
INSERT INTO dbo.tb_status_system_flex VALUES ('Liberado para cálculo (F1)',0.25);
INSERT INTO dbo.tb_status_system_flex VALUES ('Para revisão (F1)',0.5);
INSERT INTO dbo.tb_status_system_flex VALUES ('Em análise (F2)',0.6);
INSERT INTO dbo.tb_status_system_flex VALUES ( 'Calculado (F3)',0.95);
INSERT INTO dbo.tb_status_system_flex VALUES ('Tubulação ajustada (F4)',1);
