create DATABASE if NOT EXISTS  db_calc_cabos;
use db_calc_cabos;


CREATE TABLE IF NOT EXISTS tb_secao_nominal_cabos(
    tb_sec_nc_id INT NOT NULL AUTO_INCREMENT,
    tb_sec_nc_mm2 FLOAT NOT NULL,
    PRIMARY KEY(tb_sec_nc_id),
    unique key(tb_sec_nc_mm2)
);


CREATE TABLE IF NOT EXISTS tb_modo_instalacao_bt(
    tb_modo_inst_bt_id INT NOT NULL AUTO_INCREMENT,
    tb_modo_inst_bt_nome VARCHAR(300) not null,
    tb_modo_inst_bt_ref_isol ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G'),
    tb_modo_inst_bt_ref_unipol ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G'),
    tb_modo_inst_bt_ref_multipol ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G'),
    PRIMARY KEY(tb_modo_inst_bt_id),
    unique key(tb_modo_inst_bt_nome)
);


create table if not exists tb_fator_correcao_temperatura(
    tb_fat_cort_id INT NOT NULL AUTO_INCREMENT,
    tb_fat_cort_material_isol VARCHAR(50) NOT NULL,
    tb_fat_cort_temperatura INT NOT NULL,
    tb_fat_cort_fator INT NOT NULL,
    tb_fat_cort_ambiente ENUM('SOLO', 'AMBIENTE'),
    PRIMARY KEY(tb_fat_cort_id),
    unique key(tb_fat_cort_material_isol, tb_fat_cort_temperatura, tb_fat_cort_ambiente)
);


CREATE TABLE IF NOT EXISTS tb_tipo_cabos_bt(
    tb_tpc_bt_id INT NOT NULL AUTO_INCREMENT,
    tb_tpc_bt_nome_cabo VARCHAR(100),
    tb_tpc_bt_isol_mim FLOAT NOT NULL,
    tb_tpc_bt_isol_max float not null,
    tb_tpc_bt_material_isol VARCHAR(50),
    tb_tpc_bt_material_externo VARCHAR(50),
    tb_tpc_bt_temp_max_continuo FLOAT,
    tb_tpc_bt_temp_max_sobrecarga FLOAT,
    tb_tpc_bt_temp_max_curto FLOAT,
    tb_tpc_bt_max_curto_espec FLOAT,
    tb_tpc_bt_numero_condutores INT,
    PRIMARY KEY(tb_tpc_bt_id),
    unique key(tb_tpc_bt_nome_cabo)
);


CREATE TABLE IF NOT EXISTS tb_tipo_cabos_bt_conjunto(
    tb_tpc_conj_id INT NOT NULL AUTO_INCREMENT,
    tb_tpc_conj_id_tpc INT NOT NULL,
    tb_tpc_conj_numero_conjunto INT NOT NULL,
    PRIMARY KEY(tb_tpc_conj_id),
    unique key(tb_tpc_conj_id_tpc, tb_tpc_conj_numero_conjunto),
    foreign key(tb_tpc_conj_id_tpc) references tb_tipo_cabos_bt(tb_tpc_bt_id)
);


CREATE TABLE IF NOT EXISTS tb_sistema_ligacao(
    tb_sis_lig_id INT NOT NULL AUTO_INCREMENT,
    tb_sis_lig_tipo VARCHAR(50) not null,
    tb_sis_lig_num_comdu_carreg INT not null,
    PRIMARY KEY(tb_sis_lig_id),
    unique key(tb_sis_lig_tipo)
);

create table if not exists tb_espacamento_cabos(
    tb_espa_ca_id int not null auto_increment,
    tb_espa_ca_distancia varchar(100) NOT NULL,
    primary key (tb_espa_ca_id),
    unique key(tb_espa_ca_distancia)
);


create table if not exists tb_conformacao_cabos_unipolar(
    tb_con_ca_uni_id int not null auto_increment,
    tb_con_ca_uni_nome varchar(100) not null,
    tb_con_ca_uni_desc varchar(300) not null,
    primary key (tb_con_ca_uni_id),
    unique key(tb_con_ca_uni_nome)
);

CREATE TABLE IF NOT EXISTS tb_resistencias_cabos(
    tb_reca_id INT NOT NULL AUTO_INCREMENT,
    tb_reca_id_tpc_bt INT,
    tb_reca_id_sec_nc INT not null,
    tb_reca_resistencia FLOAT not null,
    tb_reca_reatancia FLOAT not null,
    tb_reca_tipo ENUM('UNIPOLAR', 'MULTIPOLAR') NOT NULL,
    tb_reca_num_condu_carregados INT NOT NULL,
    tb_reca_id_con_ca_uni INT,
    tb_reca_id_espa_ca int,
    tb_reca_tipo_condu ENUM('COBRE', 'ALUMINIO') not null ,
    PRIMARY KEY(tb_reca_id),
    unique key(tb_reca_id_tpc_bt, tb_reca_id_sec_nc,
               tb_reca_tipo, tb_reca_num_condu_carregados,
               tb_reca_tipo_condu, tb_reca_id_espa_ca, tb_reca_id_con_ca_uni),
    foreign key(tb_reca_id_sec_nc) references tb_secao_nominal_cabos(tb_sec_nc_id),
    foreign key(tb_reca_id_tpc_bt) references tb_tipo_cabos_bt(tb_tpc_bt_id),
    foreign key(tb_reca_id_con_ca_uni) references tb_conformacao_cabos_unipolar(tb_con_ca_uni_id),
    foreign key (tb_reca_id_espa_ca) references tb_espacamento_cabos(tb_espa_ca_id)
);


CREATE TABLE IF NOT EXISTS tb_tipo_cabo_ligacao(
    tb_tcl_id INT NOT NULL AUTO_INCREMENT,
    tb_tcl_id_tpc_bt INT NOT NULL,
    tb_tcl_id_sis_lig INT NOT NULL,
    tb_tcl_tipo ENUM('UNIPOLAR', 'BIPOLAR', 'TRIPOLAR', 'TETRAPOLAR') NOT NULL,
    PRIMARY KEY(tb_tcl_id),
    unique key(tb_tcl_id_tpc_bt, tb_tcl_id_sis_lig, tb_tcl_tipo),
    FOREIGN KEY(tb_tcl_id_tpc_bt) references tb_tipo_cabos_bt(tb_tpc_bt_id),
    FOREIGN KEY(tb_tcl_id_sis_lig) references tb_sistema_ligacao(tb_sis_lig_id)
);


create table if not exists tb_capacidade_condu_corrente(
    tb_cap_con_c_id int not null auto_increment,
    tb_cap_con_c_id_sec_nc int not null,
    tb_cap_con_c_corrente FLOAT not null,
    tb_cap_con_c_numero_conjunto INT not null,
    tb_cap_con_c_numero_condutores_carr INT not null,
    tb_cap_con_c_ref ENUM('A1', 'A2', 'B1', 'B2', 'C', 'D', 'E', 'F', 'G') not null,
    tb_cap_con_c_tipo_condu ENUM('COBRE', 'ALUMINIO') NOT NULL,
    tb_cap_con_c_id_con_ca_uni INT,
    primary key (tb_cap_con_c_id),
    unique key(tb_cap_con_c_id_sec_nc, tb_cap_con_c_tipo_condu, tb_cap_con_c_numero_conjunto, tb_cap_con_c_numero_condutores_carr, tb_cap_con_c_ref, tb_cap_con_c_id_con_ca_uni),
    foreign key(tb_cap_con_c_id_sec_nc) references tb_secao_nominal_cabos(tb_sec_nc_id),
    foreign key (tb_cap_con_c_id_con_ca_uni) references tb_conformacao_cabos_unipolar(tb_con_ca_uni_id)
);

# insert into tb_resistencias_cabos(tb_reca_id_tpc_bt, tb_reca_tipo_condu, tb_reca_id_sec_nc, tb_reca_resistencia, tb_reca_reatancia, tb_reca_tipo, tb_reca_num_condu_carregados, tb_reca_id_con_ca_uni, tb_reca_id_espa_ca)
# values
#
#
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 2, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto (Sem espaçamento)'),NULL ),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'MULTIPOLAR', 2, NULL,NULL ),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 2, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto espaçado Horizontal'), (select tb_espa_ca_id from tb_espacamento_cabos where tb_espa_ca_distancia='2D')),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 2, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto espaçado Horizontal'), (select tb_espa_ca_id from tb_espacamento_cabos where tb_espa_ca_distancia='13cm')),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 2, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto espaçado Horizontal'), (select tb_espa_ca_id from tb_espacamento_cabos where tb_espa_ca_distancia='20cm')),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 3, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto (Sem espaçamento)'), NULL ),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 3, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto espaçado Horizontal'), (select tb_espa_ca_id from tb_espacamento_cabos where tb_espa_ca_distancia='2D')),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 3, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto espaçado Horizontal'), (select tb_espa_ca_id from tb_espacamento_cabos where tb_espa_ca_distancia='13cm')),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 3, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Justaposto espaçado Horizontal'), (select tb_espa_ca_id from tb_espacamento_cabos where tb_espa_ca_distancia='20cm')),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'UNIPOLAR', 3, (select tb_con_ca_uni_id from tb_conformacao_cabos_unipolar where tb_con_ca_uni_nome='Trifólio'), NULL),
# ((select tb_tpc_bt_id from tb_tipo_cabos_bt where tb_tpc_bt_nome_cabo = 'Voltenax'), 'COBRE', (select tb_sec_nc_id from tb_secao_nominal_cabos where tb_sec_nc_mm2 = 1.5), 0, 0, 'MULTIPOLAR', 3, NULL, NULL),
#
# ;