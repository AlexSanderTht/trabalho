-- TABELAS CRIADAS EXCLUSIVAMENTE PARA EIA1FERRAMENTAS.
-- python manage.py inspectdb --database="a1pro_db" > models (TODAS AS TABELAS)
-- python manage.py inspectdb nome_tabela > model_novo.py (APENAS A TABELA DESEJADA)

------------------------------------------------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tb_info_sistema
(
    tb_inf_sis_id INT NOT NULL AUTO_INCREMENT,
    tb_inf_sis_sistema ENUM('F + N', 'F + N + T', '2F', '2F + T', '2F + N', '2F + N + T', '3F', '3F + T', '3F + N', '3F + N + T', '3F + SH', '2P') NOT NULL,
    tb_inf_sis_formacao ENUM('UNIPOLAR', 'BIPOLAR', 'TRIPOLAR', 'TETRAPOLAR', 'PENTAPOLAR'),
	 tb_inf_sis_quant_vias ENUM('2', '3', '4', '5') NOT NULL,
    tb_inf_sis_nivel_tensao ENUM('BT', 'MT') NOT NULL,
    tb_inf_sis_fase_tipo ENUM('MONOFASICO', 'BIFASICO', 'TRIFASICO', 'N/A') NOT NULL,
    tb_inf_sis_corrente_tipo ENUM('CA', 'CC') NOT NULL,
    tb_inf_sis_terra BOOLEAN NOT NULL,
    tb_inf_sis_neutro BOOLEAN NOT NULL,
    PRIMARY KEY (tb_inf_sis_id)
);

--class TbInfoSistema(models.Model):
--    tb_inf_sis_id = models.AutoField(primary_key=True)
--    tb_inf_sis_sistema = models.CharField(max_length=10)
--    tb_inf_sis_formacao = models.CharField(max_length=10, blank=True, null=True)
--    tb_inf_sis_quant_vias = models.CharField(max_length=1)
--    tb_inf_sis_nivel_tensao = models.CharField(max_length=2)
--    tb_inf_sis_fase_tipo = models.CharField(max_length=10)
--    tb_inf_sis_corrente_tipo = models.CharField(max_length=2)
--    tb_inf_sis_terra = models.IntegerField()
--    tb_inf_sis_neutro = models.IntegerField()
--
--    class Meta:
--        managed = False
--        db_table = 'tb_info_sistema'
------------------------------------------------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tb_cadastro_reguas_os
(
    tb_cadas_reg_id INT NOT NULL AUTO_INCREMENT,
    tb_cadas_reg_id_fg INT NOT NULL,
    tb_cadas_reg_a1_mat_code VARCHAR(100) NOT NULL,
    tb_cadas_reg_cod_orig VARCHAR(100) NOT NULL,
    tb_cadas_reg_cod_dest VARCHAR(100) NOT NULL,
    tb_cadas_reg_tipo_form_categoria ENUM('UNIPOLAR', 'BIPOLAR', 'TRIPOLAR', 'TETRAPOLAR', 'PENTAPOLAR', 'SHIELD') NOT NULL,
    tb_cadas_reg_utilidade_cabo ENUM('FASE', 'TERRA', 'NEUTRO') NOT NULL,

    PRIMARY KEY (tb_cadas_reg_id),
    UNIQUE KEY (tb_cadas_reg_id_fg, tb_cadas_reg_a1_mat_code, tb_cadas_reg_utilidade_cabo),
    FOREIGN KEY (tb_cadas_reg_id_fg) REFERENCES tb_funcao_geral (tb_fg_id) ON DELETE CASCADE
);

--class TbCadastroReguasOs(models.Model):
--    tb_cadas_reg_id = models.AutoField(primary_key=True)
--    tb_cadas_reg_id_fg = models.ForeignKey('TbFuncaoGeral', models.DO_NOTHING, db_column='tb_cadas_reg_id_fg')
--    tb_cadas_reg_a1_mat_code = models.CharField(max_length=100)
--    tb_cadas_reg_cod_orig = models.CharField(max_length=100)
--    tb_cadas_reg_cod_dest = models.CharField(max_length=100)
--    tb_cadas_reg_tipo_form_categoria = models.CharField(max_length=10)
--    tb_cadas_reg_utilidade_cabo = models.CharField(max_length=6)
--
--    class Meta:
--        managed = False
--        db_table = 'tb_cadastro_reguas_os'
--        unique_together = (('tb_cadas_reg_id_fg', 'tb_cadas_reg_a1_mat_code', 'tb_cadas_reg_utilidade_cabo'),)
------------------------------------------------------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tb_cadastro_bornes_os
(
    tb_cadas_bor_os_id INT NOT NULL AUTO_INCREMENT,
    tb_cadas_bor_os_id_cadas_reg INT NOT NULL,
    tb_cadas_bor_os_code_orig VARCHAR(100) NOT NULL,
    tb_cadas_bor_os_code_dest VARCHAR(100) NOT NULL,
    tb_cadas_bor_os_cor_via VARCHAR(100) NOT NULL,

    PRIMARY KEY (tb_cadas_bor_os_id),
    FOREIGN KEY (tb_cadas_bor_os_id_cadas_reg) REFERENCES tb_cadastro_reguas_os (tb_cadas_reg_id) ON DELETE CASCADE
);

--class TbCadastroBornesOs(models.Model):
--    tb_cadas_bor_os_id = models.AutoField(primary_key=True)
--    tb_cadas_bor_os_id_cadas_reg = models.ForeignKey('TbCadastroReguasOs', models.DO_NOTHING, db_column='tb_cadas_bor_os_id_cadas_reg')
--    tb_cadas_bor_os_code_orig = models.CharField(max_length=100)
--    tb_cadas_bor_os_code_dest = models.CharField(max_length=100)
--    tb_cadas_bor_os_cor_via = models.CharField(max_length=100)
--
--    class Meta:
--        managed = False
--        db_table = 'tb_cadastro_bornes_os'
------------------------------------------------------------------------------------------------------------------------
CREATE TABLE `tb_queue_task_celery` (
	`tb_que_tas_cel_id` BIGINT(20) UNSIGNED NOT NULL AUTO_INCREMENT,
	`tb_que_tas_cel_task_id` VARCHAR(255) NOT NULL COLLATE 'utf8mb4_general_ci',
	`tb_que_tas_cel_name` VARCHAR(255) NOT NULL COLLATE 'utf8mb4_general_ci',
	`tb_que_tas_cel_id_user` INT(11) NOT NULL COMMENT 'ID do usuário que solicitou',
	`tb_que_tas_cel_user_name` VARCHAR(255) NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
	`tb_que_tas_cel_os_num` VARCHAR(50) NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
	`tb_que_tas_cel_area` VARCHAR(50) NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
	`tb_que_tas_cel_status` VARCHAR(20) NOT NULL DEFAULT 'PENDING' COLLATE 'utf8mb4_general_ci',
	`tb_que_tas_cel_worker_queue` VARCHAR(50) NULL DEFAULT NULL COMMENT 'Para saber se foi dwg ou default' COLLATE 'utf8mb4_general_ci',
	`tb_que_tas_cel_type` ENUM('HEAVY', 'LIGHT'),
	`tb_que_tas_cel_created_at` DATETIME(6) NOT NULL,
	`tb_que_tas_cel_started_at` DATETIME(6) NULL DEFAULT NULL,
	`tb_que_tas_cel_finished_at` DATETIME(6) NULL DEFAULT NULL,
	`tb_que_tas_cel_result` LONGTEXT NULL DEFAULT NULL COLLATE 'utf8mb4_general_ci',
	PRIMARY KEY (`tb_que_tas_cel_id`) USING BTREE,
	UNIQUE INDEX `tb_que_tas_cel_task_id` (`tb_que_tas_cel_task_id`) USING BTREE
);

--class TbQueueTaskCelery(models.Model):
--
--    STATUS_CHOICES = (('PENDING', 'Na Fila'),
--                      ('STARTED', 'Executando'),
--                      ('SUCCESS', 'Concluído'),
--                      ('FAILURE', 'Falha'),
--                      ('REVOKED', 'Cancelado'),)
--
--    TYPE_CHOICES = (
--    ('HEAVY', 'Pesado (DWG)'),
--    ('LIGHT', 'Leve (Padrão)'),)
--
--    id = models.AutoField(primary_key=True, db_column='tb_que_tas_cel_id')
--    task_id = models.CharField(unique=True, max_length=255, db_column='tb_que_tas_cel_task_id')
--    name = models.CharField(max_length=255, db_column='tb_que_tas_cel_name')
--    user_id = models.IntegerField(db_column='tb_que_tas_cel_id_user')
--    user_name = models.CharField(max_length=255, blank=True, null=True, db_column='tb_que_tas_cel_user_name')
--    os_num = models.CharField(max_length=50, blank=True, null=True, db_column='tb_que_tas_cel_os_num')
--    area = models.CharField(max_length=50, blank=True, null=True, db_column='tb_que_tas_cel_area')
--    status = models.CharField(max_length=20, db_column='tb_que_tas_cel_status', choices=STATUS_CHOICES, default='PENDING')
--    worker_queue = models.CharField(max_length=50, blank=True, null=True, db_column='tb_que_tas_cel_worker_queue')
--    type = models.CharField(max_length=5, blank=True, null=True, choices=TYPE_CHOICES, default='LIGHT', db_column='tb_que_tas_cel_type')
--    created_at = models.DateTimeField(db_column='tb_que_tas_cel_created_at', auto_now_add=True)
--    started_at = models.DateTimeField(blank=True, null=True, db_column='tb_que_tas_cel_started_at')
--    finished_at = models.DateTimeField(blank=True, null=True, db_column='tb_que_tas_cel_finished_at')
--    result = models.TextField(blank=True, null=True, db_column='tb_que_tas_cel_result')
--
--    class Meta:
--        managed = False
--        db_table = 'tb_queue_task_celery'
--
--    def __str__(self):
--        return f"{self.name} - {self.status}"
------------------------------------------------------------------------------------------------------------------------


CREATE TABLE IF NOT EXISTS `tb_cadastro_regua_bornes_dwg` (
	`tb_cadas_reg_bor_id` BIGINT(20) UNSIGNED NOT NULL AUTO_INCREMENT,
	`tb_cadas_reg_bor_id_os_p` INT not NULL,
	`tb_cadas_reg_bor_type` ENUM('BORNE', 'REGUA'),
	`tb_cadas_reg_bor_altura` FLOAT NOT NULL,
	`tb_cadas_reg_borg_comprimento` FLOAT NOT NULL,
	`tb_cadas_reg_bor_path` VARCHAR(255) NOT NULL COLLATE 'utf8mb4_general_ci',
	PRIMARY KEY (`tb_cadas_reg_bor_id`) USING BTREE,
	FOREIGN KEY(tb_cadas_reg_bor_id_os_p) REFERENCES tb_os_projeto(tb_os_p_id) ON DELETE CASCADE,
	UNIQUE KEY (tb_cadas_reg_bor_id_os_p, tb_cadas_reg_bor_type)
);

-- class TbCadastroReguaBornesDwg(models.Model):
--    tb_cadas_reg_bor_id = models.BigAutoField(primary_key=True)
--    tb_cadas_reg_bor_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_cadas_reg_bor_id_os_p')
--    tb_cadas_reg_bor_type = models.CharField(max_length=5, blank=True, null=True)
--    tb_cadas_reg_bor_altura = models.FloatField()
--    tb_cadas_reg_borg_comprimento = models.FloatField()
--    tb_cadas_reg_bor_path = models.CharField(max_length=255)
--
--    class Meta:
--        managed = False
--        db_table = 'tb_cadastro_regua_bornes_dwg'
--        unique_together = (('tb_cadas_reg_bor_id_os_p', 'tb_cadas_reg_bor_type'),)
 
----------------------------------------------------