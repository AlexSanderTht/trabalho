-- TABELAS CRIADAS EXCLUSIVAMENTE PARA EIA1FERRAMENTAS.
-- python manage.py inspectdb --database="a1pro_db" > models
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
