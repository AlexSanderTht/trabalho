CREATE SCHEMA if NOT exists tb_a1pmo;
USE tb_a1pmo;

CREATE TABLE IF NOT EXISTS tb_area_project(
    tb_arpro_id INT NOT NULL NULL AUTO_INCREMENT,
    tb_arpro_id_disci INT NOT NULL , /* chave estrangeira da tb_discipline em  db_a1hub. */
    tb_arpro_id_so INT, /* chave estrangeira de tb_service_order  */
    tb_arpro_name VARCHAR(100) NOT NULL, /* nome da area ou ilha do projeto*/
    tb_arpro_desc TEXT, /*descrição desse nome ou area*/
    PRIMARY KEY(tb_arpro_id),
    UNIQUE KEY(tb_arpro_id_so, tb_arpro_name)
);

/*TABELA PARA REPRESENTAR UM TIME */
CREATE TABLE IF NOT EXISTS tb_team(
    tb_team_id INT NOT NULL AUTO_INCREMENT,
    tb_team_id_arpro INT, /* chave estrangeira do tb_area_project*/
    tb_team_id_per_lider INT, /*chave de tb_person do db_a1hub para referenciar o lider desse time*/
    tb_team_id_so INT NOT NULL, /* chave de tb_service_order*/
    tb_team_name VARCHAR(100) NOT NULL, /*nome do time*/
    tb_team_desc TEXT, /*descrição se pertinente*/
    PRIMARY KEY (tb_team_id),
    FOREIGN KEY (tb_team_id_arpro) REFERENCES tb_area_project(tb_arpro_id),
    UNIQUE KEY (tb_team_id_so, tb_team_name)
);
/*TABELA PARA REPRESENTAR AS PESSOAS DO TIME*/
CREATE TABLE IF NOT EXISTS tb_team_person(
    tb_tepe_id INT NOT NULL AUTO_INCREMENT,
    tb_tepe_id_person INT NOT NULL, /* chave estrangeira de tb_person */
    tb_tepe_id_team INT NOT NULL, /* chave estrangeira de tb_team */
    PRIMARY KEY(tb_tepe_id),
    FOREIGN KEY (tb_tepe_id_team) REFERENCES tb_team(tb_team_id)
);

/*TABELA PARA REPRESENTAR OS MILESTONES DO PROJECT NO BANCO DE DADOS*/
CREATE TABLE IF NOT EXISTS tb_pool_wave(
	tb_pow_id INT NOT NULL AUTO_INCREMENT, /* primary key*/
	tb_pow_id_pow INT, /*chave da propria tabela para conseguirmos fazer a estrutura */
	tb_pow_id_so INT NOT NULL, /* chave da tabela service order do a1hub */
	tb_pow_name TEXT, /*nome da macroatividade*/
	tb_pow_initial_date DATETIME NOT NULL, /*data inicial planejada ou replanejada, ficará sempre a ultima aqui, o hustórico ficará na tabela tb_pool_wave_logs */
	tb_pow_final_date DATETIME NOT NULL, /* data final planejada ou replanejada*/
	tb_pow_weigth FLOAT, /*peso da macro atividade*/
	tb_pow_status ENUM('ATIVO', 'DESATIVO'), /*status da atividade definido pelo PMO*/
	tb_pow_is_wave TINYINT, /*o programa atravez dessa variavel vai conseguir diferenciar aquilo que é onda daquilo que não é */
	tb_pow_id_team INT, /*id da tabela tb_team*/
	tb_pow_is_critical_path TINYINT, /* variavel booleana */
	tb_pow_hour FLOAT, /*quantidade de horas, pode vir da planilha ou pode ser calculado*/
	tb_pow_unique_id VARCHAR(200) NOT NULL , /*informação do id unico da planilha do project  vem da planilha*/
	tb_pow_hierarchy VARCHAR(200) NOT NULL , /*informação da hierarquia do project ex=> '1.2.3.1.2'  vem da planilha*/
	tb_pow_level INT, /*informação do nivel que o milestone está -:> vem da planilha*/
	tb_pow_rev INT,
	PRIMARY KEY(tb_pow_id),
	UNIQUE KEY(tb_pow_name, tb_pow_id_so, tb_pow_id_pow)
);
ALTER TABLE tb_pool_wave ADD CONSTRAINT fk_pool_wave FOREIGN KEY(tb_pow_id_pow) REFERENCES tb_pool_wave(tb_pow_id); /*CONSTRAINT PARA adicionar uma chave estrangeira da propria tabela*/

/*TABELA PARA GUARDAR AS MODIFICAÇÕES */
CREATE TABLE IF NOT EXISTS tb_pool_wave_logs(
	tb_powl_id INT NOT NULL AUTO_INCREMENT, /* primary key*/
	tb_powl_pow_id INT, /*copia da tabela tb_pow_wave do campo ->  tb_pow_id*/
	tb_powl_pow_id_pow_id INT, /*copia da tabela tb_pow_wave do campo -> tb_pow_id_pow */
	tb_powl_pow_id_so INT, /*copia da tabela tb_pow_wave do campo ->  tb_pow_id_so */
	tb_powl_pow_name TEXT, /*copia da tabela tb_pow_wave do campo -> tb_pow_name */
	tb_powl_pow_initial_date DATETIME, /*copia da tabela tb_pow_wave do campo -> tb_pow_initial_date */
	tb_powl_pow_final_date DATETIME, /*copia da tabela tb_pow_wave do campo ->  tb_pow_final_date*/
	tb_powl_pow_weigth FLOAT, /*copia da tabela tb_pow_wave do campo ->  tb_pow_weigth*/
	tb_powl_pow_status ENUM('ATIVO', 'INATIVO'), /*copia da tabela tb_pow_wave do campo ->  tb_pow_status*/
	tb_powl_pow_is_wave TINYINT, /*copia da tabela tb_pow_wave do campo ->  tb_pow_is_wave*/
	tb_powl_pow_id_team INT, /*copia da tabela tb_pow_wave do campo ->  tb_pow_id_team*/
	tb_powl_pow_is_critical_path TINYINT, /*copia da tabela tb_pow_wave do campo -> tb_pow_is_critical_path */
	tb_powl_pow_hour FLOAT, /*copia da tabela tb_pow_wave do campo -> tb_pow_hour */
	tb_powl_pow_unique_id VARCHAR(200), /*copia da tabela tb_pow_wave do campo ->  tb_pow_unique_id*/
	tb_powl_pow_hierarchy VARCHAR(200), /*copia da tabela tb_pow_wave do campo -> tb_pow_hierarchy */
	tb_powl_pow_level INT, /*copia da tabela tb_pow_wave do campo -> tb_pow_level */
	tb_powl_rev INT, /*numero da revisão, vai servir para dizer quantas alterações tiveram nessa tabela*/
	PRIMARY KEY(tb_powl_id)
);

/*TABELA PARA REPRESENTAR OS STATUS ENTRE AS ATIVIDADES POSTERIORES E ANTERIORES*/
CREATE TABLE IF NOT EXISTS tb_status_dependency(
    tb_stde_id INT NOT NULL AUTO_INCREMENT,
    tb_stde_name_pt VARCHAR(10), /* nome em portugues das siglas do project  TT, TI, IT e II*/
    tb_stde_desc_pt TEXT, /*descrição das siglas*/
    tb_stde_name_en VARCHAR(10), /*nome em ingles das siglas do project FS, FF, SF e SS*/
    tb_stde_desc_en TEXT, /*descrição das siglas*/
    PRIMARY KEY (tb_stde_id),
    UNIQUE KEY(tb_stde_name_pt, tb_stde_name_en)
);

/*TABELA PARA REPRESENTAR AS DEPENDENCIAS ENTRE OS MILESTONES*/
CREATE TABLE IF NOT EXISTS tb_pool_wave_dependency(
    tb_powdep_id INT NOT NULL AUTO_INCREMENT,
    tb_powdep_id_pow INT NOT NULL, /*milestone principal na tb_pool_wave*/
    tb_powdep_id_pow_depend INT NOT NULL, /*milestone o qual o principal é dependente*/
    tb_powdep_id_stde INT, /*status das dependencias*/
    tb_powdep_day INT, /*numero de dias em que as dependencias ocorrem*/
    tb_powdep_signal TINYINT, /* tipo de status associado com a dependencia*/
    tb_powdep_type ENUM('AFTER', 'BEFORE'), /* tipo do dependencia se é anterior ou posterior*/
    tb_powdep_rev INT,
    PRIMARY KEY (tb_powdep_id),
    FOREIGN KEY (tb_powdep_id_pow) REFERENCES tb_pool_wave(tb_pow_id),
    FOREIGN KEY (tb_powdep_id_pow_depend) REFERENCES tb_pool_wave(tb_pow_id),
    FOREIGN KEY (tb_powdep_id_stde) REFERENCES tb_status_dependency(tb_stde_id),
    UNIQUE KEY(tb_powdep_id_pow, tb_powdep_id_pow_depend, tb_powdep_id_stde, tb_powdep_day, tb_powdep_signal)
);

/*TABELA PARA REPRESENTAR AS DEPENDENCIAS ENTRE OS MILESTONES*/
CREATE TABLE IF NOT EXISTS tb_pool_wave_dependency_logs(
    tb_pwdl_id INT NOT NULL AUTO_INCREMENT,
    tb_pwdl_powdep_id INT, /*copia da tabela tb_pow_wave_dependency do campo ->  tb_powdep_id*/
    tb_pwdl_powdep_pow_id INT NOT NULL, /*copia da tabela tb_pow_wave_dependency do campo ->  tb_powdep_id_pow*/
    tb_pwdl_powdep_pow_depend_id INT NOT NULL, /*copia da tabela tb_pow_wave_dependency do campo ->  tb_powdep_id_pow_depend*/
    tb_pwdl_powdep_stde_id INT, /*copia da tabela tb_pow_wave_dependency do campo ->  tb_powdep_id_stde*/
    tb_pwdl_powdep_day INT, /*copia da tabela tb_pow_wave_dependency do campo ->  tb_powdep_day*/
    tb_pwdl_powdep_signal TINYINT, /*copia da tabela tb_pow_wave_dependency do campo ->  tb_powdep_signal*/
    tb_pwdl_powdep_type ENUM('AFTER', 'BEFORE'),/*copia da tabela tb_pow_wave_dependency do campo ->  tb_powdep_type*/
    tb_pwdl_rev INT,/*numero da alteração dentro de tb_pow_wave_dependency*/
    PRIMARY KEY (tb_pwdl_id),
    UNIQUE KEY(tb_pwdl_powdep_id, tb_pwdl_powdep_pow_id, tb_pwdl_powdep_pow_depend_id, tb_pwdl_powdep_stde_id, tb_pwdl_powdep_day, tb_pwdl_powdep_signal)
);

/*TABELA PARA REPRESENTAR AS ONDAS*/
CREATE TABLE IF NOT EXISTS tb_wave(
    tb_wv_id INT NOT NULL AUTO_INCREMENT,
    tb_act_id_pow INT NOT NULL, /* ligação com o milestone que esta no pool wave */
    tb_act_id_team INT, /* ligação com o time que irá trabalhar com a onda*/
    tb_act_real_initial_date DATETIME, /*data real de inicio */
    tb_act_real_final_date DATETIME, /*data real final*/
    PRIMARY KEY (tb_wv_id),
    FOREIGN KEY (tb_act_id_pow) REFERENCES tb_pool_wave(tb_pow_id),
    FOREIGN KEY (tb_act_id_team) REFERENCES tb_team(tb_team_id),
    UNIQUE KEY (tb_act_id_pow)

);

/*TABELA PARA COLOCAR UMA DARA PARA O PREENCHIMENTO DAS ONDAS*/
CREATE TABLE IF NOT EXISTS tb_wave_time_insert(
    tb_wati_id INT NOT NULL AUTO_INCREMENT,
    tb_wati_id_wv INT NOT NULL, /* ligação com a onda */
    tb_wati_date_initial DATETIME, /*data inicial estipulada para o preenchimento da onda*/
    tb_wati_date_final DATETIME,/*data final estipulada para o preenchimento da onda*/
    tb_wati_date_real DATETIME,/*data real do preenchimento da onda*/
    tb_wati_rev INT NOT NULL, /* revisões caso seja necessário replanejamentos de preenchimento*/
    PRIMARY KEY (tb_wati_id),
    FOREIGN KEY (tb_wati_id_wv) REFERENCES tb_wave(tb_wv_id),
    UNIQUE KEY (tb_wati_id_wv, tb_wati_rev)
);

/*TABELA PARA SE CALCULAR O PROGRESSO GERAL DA ONDA*/
CREATE TABLE IF NOT EXISTS tb_wave_progress_log(
    tb_wati_id INT NOT NULL AUTO_INCREMENT,
    tb_wati_id_wv INT NOT NULL, /* ligação com a onda*/
    tb_wati_porcent FLOAT, /* porcentagem calculada a partir das atividades*/
    tb_wati_day DATETIME, /*dia do calculo*/
    PRIMARY KEY (tb_wati_id),
    FOREIGN KEY (tb_wati_id_wv) REFERENCES tb_wave(tb_wv_id),
    UNIQUE KEY (tb_wati_id_wv, tb_wati_day)
);

/*TABELA PARA O DETALHAMENTO DA ONDA*/
CREATE TABLE IF NOT EXISTS tb_activity(
    tb_act_id INT NOT NULL AUTO_INCREMENT,
    tb_act_id_wv INT NOT NULL, /*ligação com a onda*/
    tb_act_id_per_resp INT, /* ligação com tb_person para adcionar um resposável na atividade */
    tb_act_id_item INT, /* ligação com item -> por hora ficará vazia mas posteriormente haverá essa tabela item*/
    tb_act_name VARCHAR(200), /*nome da atividade*/
    tb_act_desc TEXT, /*descrição da atividade*/
    PRIMARY KEY (tb_act_id),
    FOREIGN KEY (tb_act_id_wv) REFERENCES tb_wave(tb_wv_id),
    UNIQUE KEY (tb_act_id_wv, tb_act_name)
);

/*TABELA PARA REPROGRAMAÇÃO DE ATIVIDADES ATRASADAS*/
CREATE TABLE IF NOT EXISTS tb_activity_reprogram(
    tb_actre_id INT NOT NULL NULL AUTO_INCREMENT,
    tb_actre_id_act INT NOT NULL, /* ligação com a atividade*/
    tb_actre_new_time DATETIME NOT NULL, /* data de reprogramação das atividades atrasadas */
    tb_actre_rev INT, /* revisões caso precise de mais de uma reprogramação.*/
    PRIMARY KEY (tb_actre_id),
    FOREIGN KEY (tb_actre_id_act) REFERENCES tb_activity(tb_act_id),
    UNIQUE KEY(tb_actre_id_act, tb_actre_rev)
);

/*TABELA PARA O USUÁRIO PARA UMA DETERMINADA ATIVIDADE CONSEGUIR COLOCAR TOPICOS*/
CREATE TABLE IF NOT EXISTS tb_item_activity_person(
    tb_iap_id INT NOT NULL AUTO_INCREMENT,
    tb_iap_id_act INT NOT NULL,
    tb_iap_name VARCHAR(100) NOT NULL,
    tb_iap_date DATETIME,
    tb_iap_check TINYINT,
    PRIMARY KEY (tb_iap_id),
    FOREIGN KEY (tb_iap_id_act) REFERENCES tb_activity(tb_act_id),
    UNIQUE KEY(tb_iap_id_act, tb_iap_name)
);

/*TABELA PARA CRIAR STATUS PARA AS ATIVIDADES*/
CREATE TABLE IF NOT EXISTS tb_status_atv(
    tb_st_atv_id INT NOT NULL AUTO_INCREMENT,
    tb_st_atv_name VARCHAR(50), /*nome do status*/
    tb_st_atv_desc VARCHAR(200), /*breve descrição*/
    PRIMARY KEY (tb_st_atv_id),
    UNIQUE KEY (tb_st_atv_name)
);

/*TABELA PARA CRIAR PENDENCIAS NA ATIVIDADE */
CREATE TABLE IF NOT EXISTS tb_pend_activity(
    tb_peact_id INT NOT NULL AUTO_INCREMENT,
    tb_peact_name VARCHAR(100), /* nome da pendencia  */
    tb_peact_desc TEXT, /*descrição da pendecia*/
    PRIMARY KEY (tb_peact_id)
);

/*TABELA CRIADA PARA  GUARDAR OS STATUS DAS ATIVIDADES AO LONGO DO TEMPO*/
CREATE TABLE IF NOT EXISTS tb_activity_time(
    tb_act_ti_id INT NOT NULL AUTO_INCREMENT,
    tb_act_ti_id_act INT NOT NULL, /*referencia da atividade*/
    tb_act_ti_time_update DATETIME, /*data de atualização do status*/
    tb_act_ti_id_peact INT, /*referencia do status*/
    PRIMARY KEY(tb_act_ti_id),
    FOREIGN KEY (tb_act_ti_id_act) REFERENCES tb_activity(tb_act_id),
    FOREIGN KEY(tb_act_ti_id_peact) REFERENCES tb_pend_activity(tb_peact_id),
    UNIQUE KEY(tb_act_ti_id_act, tb_act_ti_time_update)
);

/*TABELA PARA REPRESENTAR OS GESTORES DE OS/INTEGRADORE*/
CREATE TABLE IF NOT EXISTS tb_lider(
    tb_lider_id INT NOT NULL AUTO_INCREMENT,
    tb_lider_id_per INT NOT NULL, /*referencia para pessoa -> tb_person*/
    tb_lider_id_team INT, /*referencia para o time desejado*/
    tb_lider_id_so INT NOT NULL, /*referencia para a OS*/
    tb_lider_is_gda TINYINT, /* booleano para dizer se a pessoa é GDA*/
    tb_lider_is_integra TINYINT,/* booleano para dizer se a pessoa é Integrador*/
    PRIMARY KEY (tb_lider_id),
    FOREIGN KEY (tb_lider_id_team) REFERENCES tb_team(tb_team_id),
    UNIQUE KEY (tb_lider_id_per, tb_lider_id_so, tb_lider_id_team)
);

/*TABELA PARA INSERIR O PROJECT PARA QUE SEJA MAIS FÁCIL A COMPARAÇÃO*/
CREATE TABLE IF NOT EXISTS tb_pool_wave_project(
	tb_powp_id INT NOT NULL AUTO_INCREMENT, /* primary key*/
	tb_powp_id_so INT NOT NULL, /* chave da tabela service order do a1hub */
	tb_powp_name TEXT, /*nome da macroatividade*/
	tb_powp_initial_date DATETIME NOT NULL, /*data inicial planejada ou replanejada, ficará sempre a ultima aqui, o hustórico ficará na tabela tb_pool_wave_logs */
	tb_powp_final_date DATETIME NOT NULL, /* data final planejada ou replanejada*/
	tb_powp_weigth FLOAT, /*peso da macro atividade*/
	tb_powp_is_wave TINYINT, /*o programa atravez dessa variavel vai conseguir diferenciar aquilo que é onda daquilo que não é */
	tb_powp_is_critical_path TINYINT, /* variavel booleana */
	tb_powp_hour FLOAT, /*quantidade de horas, pode vir da planilha ou pode ser calculado*/
	tb_powp_uid VARCHAR(200) NOT NULL , /*informação do id unico da planilha do project  vem da planilha*/
	tb_powp_uid_father VARCHAR(200) NOT NULL , /*informação do id unico da planilha do project  vem da planilha*/
	tb_powp_hierarchy VARCHAR(200) NOT NULL , /*informação da hierarquia do project ex=> '1.2.3.1.2'  vem da planilha*/
	tb_powp_level INT, /*informação do nivel que o milestone está -:> vem da planilha*/
	PRIMARY KEY(tb_powp_id),
	UNIQUE KEY(tb_powp_name, tb_powp_id_so, tb_powp_uid_father, tb_powp_uid)
);

/*TABELA PARA REPRESENTAR AS DEPENDENCIAS ENTRE OS MILESTONES*/
CREATE TABLE IF NOT EXISTS tb_pool_wave_dependency_project(
    tb_powdpr_id INT NOT NULL AUTO_INCREMENT,
    tb_powdpr_uid VARCHAR(200) NOT NULL, /*milestone principal na tb_pool_wave*/
    tb_powdpr_uid_depend VARCHAR(200) NOT NULL, /*milestone o qual o principal é dependente*/
    tb_powdpr_id_stde INT, /*status das dependencias*/
    tb_powdpr_day INT, /*numero de dias em que as dependencias ocorrem*/
    tb_powdpr_signal TINYINT, /* tipo de status associado com a dependencia*/
    tb_powdpr_type ENUM('AFTER', 'BEFORE'), /* tipo do dependencia se é anterior ou posterior*/
    PRIMARY KEY (tb_powdpr_id),
    FOREIGN KEY (tb_powdpr_id_stde) REFERENCES tb_status_dependency(tb_stde_id)
);