CREATE DATABASE IF NOT EXISTS db_energia;

USE db_energia;

CREATE TABLE IF NOT EXISTS tb_turbinas (
    tb_turb_id INT NOT NULL AUTO_INCREMENT,
    tb_turb_name VARCHAR(100) NOT NULL,
    tb_turb_firmware VARCHAR(40) NOT NULL,
    tb_turb_application VARCHAR(10) NOT NULL,
    tb_turb_data DATE NOT NULL,
    tb_turb_appver VARCHAR(10) NOT NULL,
    tb_turb_sernum VARCHAR(10) NOT NULL,
    tb_turb_filename VARCHAR(250),
    PRIMARY KEY (tb_turb_id),
    UNIQUE KEY(tb_turb_sernum)
);

CREATE TABLE IF NOT EXISTS tb_gerador_log (
    tb_ge_log_id INT NOT NULL AUTO_INCREMENT,
    tb_ge_log_reason VARCHAR(100) NOT NULL,
    tb_ge_log_data DATE NOT NULL,
    tb_ge_log_time TIME NOT NULL,
    tb_ge_log_pkw VARCHAR(100) NOT NULL,
    tb_ge_log_str1 DECIMAL(2, 4),
    tb_ge_log_str2 DECIMAL(2, 4),
    tb_ge_log_str3 DECIMAL(2, 4),
    tb_ge_log_str4 DECIMAL(2, 4),
    tb_ge_log_sdla DECIMAL(2, 4),
    tb_ge_log_faseR DECIMAL(2, 4),
    tb_ge_log_faseS DECIMAL(2, 4),
    tb_ge_log_faseT DECIMAL(2, 4),
    tb_ge_log_stmdt DECIMAL(2, 4),
    tb_ge_log_stmtt DECIMAL(2, 4),
    tb_ge_log_sthea DECIMAL(2, 4),
    tb_ge_log_sphea DECIMAL(2, 4),
    tb_ge_log_stmdg DECIMAL(2, 4),
    tb_ge_log_stmtg DECIMAL(2, 4),
    tb_ge_log_vibrac DECIMAL(2, 4),
    tb_ge_log_hoper INT ,
    tb_ge_log_serialturbina VARCHAR(50),
    PRIMARY KEY (tb_area_id),
    FOREIGN KEY (tb_turb_id) REFERENCES tb_turbinas(tb_turb_id),
    UNIQUE KEY (tb_area_id_os_p, tb_area_nome)
);
