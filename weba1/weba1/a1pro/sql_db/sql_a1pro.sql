IF NOT EXISTS(SELECT * FROM sys.databases WHERE name = 'db_a1pro')
  BEGIN
    CREATE DATABASE [db_a1pro]
  END
GO
  USE [db_a1pro]
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_os_projeto' and xtype='U')
BEGIN
    CREATE TABLE tb_os_projeto (
        tb_os_id INT PRIMARY KEY IDENTITY (1, 1),
		tb_os_num INT NOT NULL,
		tb_os_cliente VARCHAR(100) NOT NULL,
		tb_os_num_proj VARCHAR(10) NOT NULL,
		tb_os_uni_fabril VARCHAR(100),
		tb_os_path VARCHAR(100) NOT NULL, 
		tb_os_caracter_tag VARCHAR(5),
		tb_os_cod_cliente VARCHAR(5),
		tb_os_projeto VARCHAR(100) NOT NULL,
		CONSTRAINT ak_tb_os_num UNIQUE(tb_os_num)
    )
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_area' and xtype='U')
BEGIN
	CREATE TABLE tb_area(
		tb_area_id INT	PRIMARY KEY IDENTITY(1,1),
		tb_os_id INT NOT NULL,
		tb_area_desc VARCHAR(100) NOT NULL,
		tb_area_nome VARCHAR(10) NOT NULL,
		CONSTRAINT fk_os_area FOREIGN KEY (tb_os_id) REFERENCES tb_os_projeto(tb_os_id),
		CONSTRAINT ak_tb_area UNIQUE(tb_os_id, tb_area_nome)   
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_sub_area' and xtype='U')
BEGIN
	CREATE TABLE tb_sub_area(
		tb_sub_area_id INT PRIMARY KEY IDENTITY(1,1),
		tb_area_id INT NOT NULL,
		tb_sub_area_desc VARCHAR(100) NOT NULL,
		tb_sub_area_nome VARCHAR(10) NOT NULL,
		CONSTRAINT fk_area_subarea FOREIGN KEY (tb_area_id) REFERENCES tb_area(tb_area_id),
		CONSTRAINT ak_sub_area UNIQUE(tb_area_id, tb_sub_area_nome)   
	)
END
GO



IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_status' and xtype='U')
BEGIN
	CREATE TABLE tb_status(
		tb_stt_id INT PRIMARY KEY IDENTITY(1,1),
		tb_stt_desc_pt VARCHAR(100) NOT NULL,
		tb_stt_desc_en VARCHAR(100) NOT NULL,
		tb_stt_nome VARCHAR(100) NOT NULL,
		CONSTRAINT ak_tb_status UNIQUE(tb_stt_nome)   
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_funcao_geral' and xtype='U')
BEGIN
	CREATE TABLE tb_funcao_geral(
		tb_fg_id INT PRIMARY KEY IDENTITY (1,1),
		tb_fg_desc VARCHAR(100) NOT NULL,
		tb_fg_nome VARCHAR(10) NOT NULL,
		CONSTRAINT ak_tb_funcao_geral UNIQUE(tb_fg_nome)   
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_funcao_os' and xtype='U')
BEGIN
	CREATE TABLE tb_funcao_os(
		tb_fos_id INT PRIMARY KEY IDENTITY(1,1),
		tb_fg_id INT NOT NULL,
		tb_os_id INT NOT NULL,
		tb_fos_nome VARCHAR(10),
		tb_fos_desc VARCHAR(100),
		CONSTRAINT fk_os_fos FOREIGN KEY (tb_os_id) REFERENCES tb_os_projeto(tb_os_id),
		CONSTRAINT fk_fg_fos FOREIGN KEY (tb_fg_id) REFERENCES tb_funcao_geral(tb_fg_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_alimentador' and xtype='U')
BEGIN
	CREATE TABLE tb_alimentador(
		tb_ali_id INT PRIMARY KEY IDENTITY(1,1),
		tb_sub_area_id INT NOT NULL,
		tb_fos_id INT NOT NULL,
		tb_stt_id INT NOT NULL,
		tb_ali_tipo VARCHAR(10) CHECK(tb_ali_tipo IN('trafo', 'painel')),
		tb_ali_nome VARCHAR(10) NOT NULL,
		tb_ali_desc VARCHAR(100) NOT NULL,
		tb_ali_fabricante VARCHAR(30) NOT NULL,
		tb_ali_local_planta VARCHAR(50),
		tb_ali_rev VARCHAR(5) NOT NULL,
		tb_ali_potencia FLOAT NOT NULL,
		tb_ali_corrente FLOAT NOT NULL, 
		tb_ali_tensao FLOAT NOT NULL, 
		tb_ali_grau_protecao VARCHAR(5) NOT NULL,
		CONSTRAINT fk_fos_ali FOREIGN KEY (tb_fos_id) REFERENCES tb_funcao_os(tb_fos_id),
		CONSTRAINT fk_stt_ali FOREIGN KEY (tb_stt_id) REFERENCES tb_status(tb_stt_id),
		CONSTRAINT fk_sub_area_ali FOREIGN KEY (tb_sub_area_id) REFERENCES tb_sub_area(tb_sub_area_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_cub' and xtype='U')
BEGIN
	CREATE TABLE tb_cub(
		tb_cub_id INT PRIMARY KEY IDENTITY(1,1),
		tb_ali_id INT NOT NULL,
		tb_cub_nome VARCHAR(10) NOT NULL,
		CONSTRAINT fk_ali_cub FOREIGN KEY (tb_ali_id) REFERENCES tb_alimentador(tb_ali_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_gav' and xtype='U')
BEGIN
	CREATE TABLE tb_gav(
		tb_gav_id INT PRIMARY KEY IDENTITY(1,1),
		tb_cub_id INT NOT NULL,
		tb_gav_nome VARCHAR(10),
		CONSTRAINT fk_cub_gav FOREIGN KEY (tb_cub_id) REFERENCES tb_cub(tb_cub_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_rel_alimentador' and xtype='U')
BEGIN
	CREATE TABLE tb_rel_alimentador(
		tb_rela_id INT PRIMARY KEY IDENTITY(1,1), 
		tb_ali_id INT NOT NULL,
		tb_gav_id INT NOT NULL,
		CONSTRAINT fk_ali_rela FOREIGN KEY (tb_ali_id) REFERENCES tb_alimentador(tb_ali_id),
		CONSTRAINT fk_gav_rela FOREIGN KEY (tb_gav_id) REFERENCES tb_gav(tb_gav_id)
	)
END
GO


IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_carga' and xtype='U')
BEGIN
	CREATE TABLE tb_carga(
		tb_carga_id INT PRIMARY KEY IDENTITY(1,1),
		tb_fos_id INT NOT NULL,
		tb_carga_potencia FLOAT NOT NULL,
		tb_carga_tensao FLOAT NOT NULL,
		tb_carga_corrente FLOAT NOT NULL,
		tb_carga_nome VARCHAR(10) NOT NULL,
		tb_carga_fabricante VARCHAR(20) NOT NULL,
		tb_carga_rev VARCHAR(5) NOT NULL,
		CONSTRAINT fk_fos_carga FOREIGN KEY (tb_fos_id) REFERENCES tb_funcao_os(tb_fos_id)

	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_carcaca' and xtype='U')
BEGIN
	CREATE TABLE tb_carcaca(
		tb_carcaca_id INT PRIMARY KEY IDENTITY(1,1),
		tb_carcaca_desc_bsp VARCHAR(100) NOT NULL,
		tb_carcaca_desc_metrica VARCHAR(100) NOT NULL
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_motor' and xtype='U')
BEGIN
	CREATE TABLE tb_motor(
		tb_motor_id INT PRIMARY KEY IDENTITY(1,1),
		tb_carga_id INT NOT NULL,
		tb_carcaca_id INT NOT NULL,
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
		CONSTRAINT fk_carga_motor FOREIGN KEY (tb_carga_id) REFERENCES tb_carga(tb_carga_id),
		CONSTRAINT fk_carcaca_motor FOREIGN KEY (tb_carcaca_id) REFERENCES tb_carcaca(tb_carcaca_id)

	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_acessorios' and xtype='U')
BEGIN
	CREATE TABLE tb_acessorios(
		tb_acess_id INT PRIMARY KEY IDENTITY(1,1),
		tb_acess_nome VARCHAR(20),
		tb_acess_desc VARCHAR(100),
		tb_acess_tensao VARCHAR(5),
		CONSTRAINT ak_acessorios UNIQUE(tb_acess_nome)   
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_acessorios_os' and xtype='U')
BEGIN
	CREATE TABLE tb_acessorios_os(
		tb_acess_os_id INT PRIMARY KEY IDENTITY(1,1),
		tb_os_id INT NOT NULL,
		tb_acess_id INT NOT NULL,
		CONSTRAINT fk_os_acess_os FOREIGN KEY (tb_os_id) REFERENCES tb_os_projeto (tb_os_id),
		CONSTRAINT fk_acess_acess_os FOREIGN KEY (tb_acess_id) REFERENCES tb_acessorios (tb_acess_id),
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_rel_motor_acess' and xtype='U')
BEGIN
	CREATE TABLE tb_rel_motor_acess(
		tb_rma_id INT PRIMARY KEY IDENTITY(1,1),
		tb_acess_os_id INT NOT NULL,
		tb_motor_id INT NOT NULL,
		CONSTRAINT fk_acess_os_rma FOREIGN KEY (tb_acess_os_id) REFERENCES tb_acessorios_os (tb_acess_os_id),
		CONSTRAINT fk_motor_rma FOREIGN KEY (tb_motor_id) REFERENCES tb_motor (tb_motor_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_carga_auxiliar' and xtype='U')
BEGIN
	CREATE TABLE tb_carga_auxiliar(
		tb_ca_id INT PRIMARY KEY IDENTITY(1,1),
		tb_carga_id INT NOT NULL,
		tb_ca_desc VARCHAR(100) NOT NULL,
		CONSTRAINT fk_ca_carga FOREIGN KEY (tb_carga_id) REFERENCES tb_carga(tb_carga_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_sinais' and xtype='U')
BEGIN
	CREATE TABLE tb_sinais(
		tb_sinais_id INT PRIMARY KEY IDENTITY(1,1),
		tb_sinais_desc VARCHAR(100) NOT NULL,
		tb_sinais_nome VARCHAR(10) NOT NULL,
		tb_sinais_tensao VARCHAR(10) NOT NULL,
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_sinais_os' and xtype='U')
BEGIN
	CREATE TABLE tb_sinais_os(
		tb_sos_id INT PRIMARY KEY IDENTITY(1,1),
		tb_sinais_id INT NOT NULL,
		tb_os_id INT NOT NULL,
		CONSTRAINT fk_sinais_sos FOREIGN KEY (tb_sinais_id) REFERENCES tb_sinais (tb_sinais_id),
		CONSTRAINT fk_os_sos FOREIGN KEY (tb_os_id) REFERENCES tb_os_projeto(tb_os_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_rel_ca_sinais' and xtype='U')
BEGIN
	CREATE TABLE tb_rel_ca_sinais(
		tb_rcs_id INT PRIMARY KEY IDENTITY(1,1),
		tb_sos_id INT NOT NULL,
		tb_ca_id INT NOT NULL,
		CONSTRAINT fk_sos_rcs FOREIGN KEY (tb_sos_id) REFERENCES tb_sinais_os (tb_sos_id),
		CONSTRAINT fk_ca_rcs FOREIGN KEY (tb_ca_id) REFERENCES tb_carga_auxiliar (tb_ca_id)
	)
END
GO

IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_rel_carga' and xtype='U')
BEGIN
	CREATE TABLE tb_rel_carga(
		tb_relc_carga INT PRIMARY KEY IDENTITY(1,1),
		tb_carga_id INT NOT NULL,
		tb_gav_id INT NOT NULL,
		CONSTRAINT fk_carga_relc FOREIGN KEY (tb_carga_id) REFERENCES tb_carga (tb_carga_id),
		CONSTRAINT fk_gav_relc FOREIGN KEY (tb_gav_id) REFERENCES tb_gav (tb_gav_id)
	)
END
GO

/*
IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='tb_os_projeto' and xtype='U')
BEGIN
	CREATE TABLE(
	
	)
END
GO
*/