from django.db import models


class TbCapacidadeConduCorrente(models.Model):
    tb_cap_con_c_id = models.AutoField(primary_key=True)
    tb_cap_con_c_id_sec_nc = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_cap_con_c_id_sec_nc')
    tb_cap_con_c_corrente = models.FloatField()
    tb_cap_con_c_numero_conjunto = models.IntegerField()
    tb_cap_con_c_numero_condutores_carr = models.IntegerField()
    tb_cap_con_c_ref = models.CharField(max_length=2)
    tb_cap_con_c_tipo_condu = models.CharField(max_length=8)
    tb_cap_con_c_id_con_ca_uni = models.ForeignKey('TbConformacaoCabosUnipolar', models.DO_NOTHING, db_column='tb_cap_con_c_id_con_ca_uni', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_capacidade_condu_corrente'
        unique_together = (('tb_cap_con_c_id_sec_nc', 'tb_cap_con_c_tipo_condu', 'tb_cap_con_c_numero_conjunto', 'tb_cap_con_c_numero_condutores_carr', 'tb_cap_con_c_ref', 'tb_cap_con_c_id_con_ca_uni'),)


class TbConformacaoCabosUnipolar(models.Model):
    tb_con_ca_uni_id = models.AutoField(primary_key=True)
    tb_con_ca_uni_nome = models.CharField(unique=True, max_length=100)
    tb_con_ca_uni_desc = models.CharField(max_length=300)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_conformacao_cabos_unipolar'


class TbEspacamentoCabos(models.Model):
    tb_espa_ca_id = models.AutoField(primary_key=True)
    tb_espa_ca_distancia = models.CharField(unique=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_espacamento_cabos'


class TbFatorCorrecaoTemperatura(models.Model):
    tb_fat_cort_id = models.AutoField(primary_key=True)
    tb_fat_cort_material_isol = models.CharField(max_length=50)
    tb_fat_cort_temperatura = models.FloatField()
    tb_fat_cort_fator = models.IntegerField()
    tb_fat_cort_ambiente = models.CharField(max_length=8, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_fator_correcao_temperatura'
        unique_together = (('tb_fat_cort_material_isol', 'tb_fat_cort_temperatura', 'tb_fat_cort_ambiente'),)


class TbModoInstalacaoBt(models.Model):
    tb_modo_inst_bt_id = models.AutoField(primary_key=True)
    tb_modo_inst_bt_nome = models.CharField(unique=True, max_length=255)
    tb_modo_inst_bt_ref_isol = models.CharField(max_length=2, blank=True, null=True)
    tb_modo_inst_bt_ref_unipol = models.CharField(max_length=2, blank=True, null=True)
    tb_modo_inst_bt_ref_multipol = models.CharField(max_length=2, blank=True, null=True)
    tb_modo_inst_bt_path_imagem = models.CharField(max_length=255)
    tb_modo_inst_bt_path_desc_text = models.TextField()
    tb_modo_inst_bt_metodo_instalacao = models.CharField(max_length=20)
    tb_modo_inst_bt_enterrado = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_modo_instalacao_bt'

    def __str__(self):
        return self.tb_modo_inst_bt_nome


class TbResistenciasCabos(models.Model):
    tb_reca_id = models.AutoField(primary_key=True)
    tb_reca_id_tpc_bt = models.ForeignKey('TbTipoCabosBt', models.DO_NOTHING, db_column='tb_reca_id_tpc_bt', blank=True, null=True)
    tb_reca_id_sec_nc = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_reca_id_sec_nc')
    tb_reca_resistencia = models.FloatField()
    tb_reca_reatancia = models.FloatField()
    tb_reca_tipo = models.CharField(max_length=10)
    tb_reca_num_condu_carregados = models.IntegerField()
    tb_reca_id_con_ca_uni = models.ForeignKey(TbConformacaoCabosUnipolar, models.DO_NOTHING, db_column='tb_reca_id_con_ca_uni', blank=True, null=True)
    tb_reca_id_espa_ca = models.ForeignKey(TbEspacamentoCabos, models.DO_NOTHING, db_column='tb_reca_id_espa_ca', blank=True, null=True)
    tb_reca_tipo_condu = models.CharField(max_length=8)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_resistencias_cabos'
        unique_together = (('tb_reca_id_tpc_bt', 'tb_reca_id_sec_nc', 'tb_reca_tipo', 'tb_reca_num_condu_carregados', 'tb_reca_tipo_condu', 'tb_reca_id_espa_ca', 'tb_reca_id_con_ca_uni'),)


class TbSecaoNominalCabos(models.Model):
    tb_sec_nc_id = models.AutoField(primary_key=True)
    tb_sec_nc_mm2 = models.FloatField(unique=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_secao_nominal_cabos'


class TbSistemaLigacao(models.Model):
    tb_sis_lig_id = models.AutoField(primary_key=True)
    tb_sis_lig_tipo = models.CharField(unique=True, max_length=50)
    tb_sis_lig_num_comdu_carreg = models.IntegerField()
    tb_sis_lig_modo = models.CharField(max_length=10)
    tb_sis_lig_show_motor = models.IntegerField()
    tb_sis_lig_show_ali = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_sistema_ligacao'


class TbTipoCaboLigacao(models.Model):
    tb_tcl_id = models.AutoField(primary_key=True)
    tb_tcl_id_sis_lig = models.ForeignKey(TbSistemaLigacao, models.DO_NOTHING, db_column='tb_tcl_id_sis_lig')
    tb_tcl_tipo = models.CharField(max_length=10)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_tipo_cabo_ligacao'
        unique_together = (('tb_tcl_id_sis_lig', 'tb_tcl_tipo'),)


class TbTipoCabosBt(models.Model):
    tb_tpc_bt_id = models.AutoField(primary_key=True)
    tb_tpc_bt_nome_cabo = models.CharField(unique=True, max_length=100, blank=True, null=True)
    tb_tpc_bt_isol_mim = models.FloatField()
    tb_tpc_bt_isol_max = models.FloatField()
    tb_tpc_bt_material_isol = models.CharField(max_length=50, blank=True, null=True)
    tb_tpc_bt_material_externo = models.CharField(max_length=50, blank=True, null=True)
    tb_tpc_bt_temp_max_continuo = models.FloatField(blank=True, null=True)
    tb_tpc_bt_temp_max_sobrecarga = models.FloatField(blank=True, null=True)
    tb_tpc_bt_temp_max_curto = models.FloatField(blank=True, null=True)
    tb_tpc_bt_max_curto_espec = models.FloatField(blank=True, null=True)
    tb_tpc_bt_numero_condutores = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_tipo_cabos_bt'


class TbTipoCabosBtConjunto(models.Model):
    tb_tpc_conj_id = models.AutoField(primary_key=True)
    tb_tpc_conj_id_tpc = models.ForeignKey(TbTipoCabosBt, models.DO_NOTHING, db_column='tb_tpc_conj_id_tpc')
    tb_tpc_conj_numero_conjunto = models.IntegerField()
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_tipo_cabos_bt_conjunto'
        unique_together = (('tb_tpc_conj_id_tpc', 'tb_tpc_conj_numero_conjunto'),)


class TbFatorK(models.Model):
    tb_fatk_id = models.AutoField(primary_key=True)
    tb_fatk_temp_ini = models.FloatField()
    tb_fatk_temp_fim = models.FloatField()
    tb_fatk_fator_maior_300_mm = models.FloatField()
    tb_fatk_fator_menor_300_mm = models.FloatField()
    tb_fatk_tipo_condutor = models.CharField(max_length=8)
    tb_fatk_isolacao = models.CharField(max_length=6)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_fator_k'
        unique_together = (('tb_fatk_tipo_condutor', 'tb_fatk_isolacao'),)


class TbMemorialCalculo(models.Model):
    tb_mem_calc_id = models.AutoField(primary_key=True)
    tb_mem_calc_path_file = models.CharField(max_length=1024, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_memorial_calculo'


class TbNumerosCircuitos(models.Model):
    tb_num_circuitos_id = models.AutoField(primary_key=True)
    tb_num_circuitos_start = models.IntegerField()
    tb_num_circuitos_fim = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_numeros_circuitos'
        unique_together = (('tb_num_circuitos_start', 'tb_num_circuitos_fim'),)


class TbFatorAgrup(models.Model):
    tb_f_agrup_id = models.AutoField(primary_key=True)
    tb_f_agrup_id_ref = models.ForeignKey('TbFatorAgrupRef', models.DO_NOTHING, db_column='tb_f_agrup_id_ref')
    tb_f_agrup_id_num_cir = models.ForeignKey('TbNumerosCircuitos', models.DO_NOTHING, db_column='tb_f_agrup_id_num_cir')
    tb_f_agrup_value = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_fator_agrup'
        unique_together = (('tb_f_agrup_id_ref', 'tb_f_agrup_id_num_cir'),)


class TbFatorAgrupMi(models.Model):
    tb_f_agrup_mi_id = models.AutoField(primary_key=True)
    tb_f_agrup_mi_id_mi_bt = models.OneToOneField('TbModoInstalacaoBt', models.DO_NOTHING, db_column='tb_f_agrup_mi_id_mi_bt')
    tb_f_agrup_mi_id_ref = models.ForeignKey('TbFatorAgrupRef', models.DO_NOTHING, db_column='tb_f_agrup_mi_id_ref')

    class Meta:
        managed = False
        db_table = 'tb_fator_agrup_mi'


class TbFatorAgrupRef(models.Model):
    tb_f_agrup_ref_id = models.AutoField(primary_key=True)
    tb_f_agrup_ref_num = models.IntegerField(unique=True)
    tb_f_agrup_ref_desc = models.CharField(max_length=300)

    class Meta:
        managed = False
        db_table = 'tb_fator_agrup_ref'


class TbCalcCabosRegistroEntrada(models.Model):
    tb_calc_re_id = models.AutoField(primary_key=True)
    tb_calc_re_circuito = models.CharField(max_length=255)
    tb_calc_re_os = models.CharField(max_length=50, blank=True, null=True)
    tb_calc_re_area = models.CharField(max_length=50, blank=True, null=True)
    tb_calc_re_id_modo_inst = models.ForeignKey('TbModoInstalacaoBt', models.DO_NOTHING, db_column='tb_calc_re_id_modo_inst')
    tb_calc_re_id_sistema = models.ForeignKey('TbSistemaLigacao', models.DO_NOTHING, db_column='tb_calc_re_id_sistema')
    tb_calc_re_id_cabo = models.ForeignKey('TbTipoCabosBt', models.DO_NOTHING, db_column='tb_calc_re_id_cabo')
    tb_calc_re_id_conformacao = models.ForeignKey('TbConformacaoCabosUnipolar', models.DO_NOTHING, db_column='tb_calc_re_id_conformacao', blank=True, null=True)
    tb_calc_re_comprimento = models.FloatField(blank=True, null=True)
    tb_calc_re_id_tipo_cabo = models.ForeignKey('TbTipoCaboLigacao', models.DO_NOTHING, db_column='tb_calc_re_id_tipo_cabo')
    tb_calc_re_id_temperatura = models.ForeignKey('TbFatorCorrecaoTemperatura', models.DO_NOTHING, db_column='tb_calc_re_id_temperatura')
    tb_calc_re_tensao = models.FloatField()
    tb_calc_re_corrente = models.FloatField()
    tb_calc_re_corrente_partida = models.FloatField(blank=True, null=True)
    tb_calc_re_fator_agrup = models.FloatField()
    tb_calc_re_corrente_cc = models.FloatField(blank=True, null=True)
    tb_calc_re_corrente_cc_limitada = models.FloatField(blank=True, null=True)
    tb_calc_re_tempo_disp_protecao = models.FloatField(blank=True, null=True)
    tb_calc_re_queda_tensao_origem = models.FloatField()
    tb_calc_re_queda_tensao_partida = models.FloatField(blank=True, null=True)
    tb_calc_re_id_unipolar_espacamento = models.ForeignKey('TbEspacamentoCabos', models.DO_NOTHING, db_column='tb_calc_re_id_unipolar_espacamento', blank=True, null=True)
    tb_calc_re_e_motor = models.IntegerField()
    tb_calc_re_id_secao_minima = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_calc_re_id_secao_minima', blank=True, null=True, related_name='sec_min_bt')
    tb_calc_re_id_secao_maxima = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_calc_re_id_secao_maxima', blank=True, null=True, related_name='sec_max_bt')
    tb_calc_re_numero_condutor = models.FloatField(blank=True, null=True)
    tb_calc_re_harmonico = models.FloatField(blank=True, null=True)
    tb_calc_re_fp = models.FloatField(blank=True, null=True)
    tb_calc_re_fp_partida = models.FloatField(blank=True, null=True)
    tb_calc_re_material_condutor = models.CharField(max_length=20)
    tb_calc_re_disj = models.CharField(max_length=30, blank=True, null=True)
    tb_calc_re_e_equilibrado = models.IntegerField()
    tb_calc_re_corrente_disj = models.FloatField(blank=True, null=True)
    tb_calc_re_timestamp = models.DateTimeField()
    tb_calc_re_tipo_partida = models.CharField(max_length=40, blank=True, null=True)
    tb_calc_re_corrente_regulada_disp_prot = models.FloatField(blank=True, null=True)
    tb_calc_re_tempo_livre = models.IntegerField(blank=True, null=True)
    tb_calc_re_sobrecarga = models.IntegerField(blank=True, null=True)
    tb_calc_re_check_cc = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_calc_cabos_registro_entrada'


class TbCalcCabosRegistroSaida(models.Model):
    tb_calc_rs_id = models.AutoField(primary_key=True)
    tb_calc_rs_id_re = models.OneToOneField(TbCalcCabosRegistroEntrada, models.DO_NOTHING, db_column='tb_calc_rs_id_re')
    tb_calc_rs_sec_nom_cond = models.FloatField(blank=True, null=True)
    tb_calc_rs_sec_min_cond = models.FloatField(blank=True, null=True)
    tb_calc_rs_sobrecarga = models.CharField(max_length=20, blank=True, null=True)
    tb_calc_rs_queda_ten_partida = models.FloatField()
    tb_calc_rs_fator_pot_reg = models.FloatField()
    tb_calc_rs_fator_pot_circ_partida = models.FloatField()
    tb_calc_rs_sec_nom_cond_fase = models.FloatField()
    tb_calc_rs_crit_dimen = models.CharField(max_length=50)
    tb_calc_rs_numero_cond_calc = models.FloatField()
    tb_calc_rs_capacidade_corrente = models.FloatField()
    tb_calc_rs_fator_correcao_agrup = models.FloatField()
    tb_calc_rs_fator_correcao_temp = models.FloatField()
    tb_calc_rs_resistencia_ca_cond = models.FloatField()
    tb_calc_rs_reatancia = models.FloatField()
    tb_calc_rs_queda_tensao_efetiva = models.FloatField()
    tb_calc_rs_ikmin = models.FloatField()
    tb_calc_rs_diam_min = models.FloatField()
    tb_calc_rs_secao_neutro = models.FloatField(blank=True, null=True)
    tb_calc_rs_secao_terra = models.FloatField(blank=True, null=True)
    tb_calc_rs_id_memorial_calc = models.ForeignKey('TbMemorialCalculo', models.DO_NOTHING, db_column='tb_calc_rs_id_memorial_calc', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_calc_cabos_registro_saida'


class TbProjeto(models.Model):
    tb_proj_id = models.AutoField(primary_key=True)
    tb_proj_nome = models.CharField(unique=True, max_length=100)
    tb_proj_status = models.CharField(max_length=5)
    tb_proj_data_criacao = models.DateTimeField()
    tb_proj_ocultar = models.CharField(max_length=5)

    class Meta:
        managed = False
        db_table = 'tb_projeto'


class TbProjetoLogs(models.Model):
    tb_proj_logs_id = models.AutoField(primary_key=True)
    tb_proj_logs_id_proj = models.ForeignKey(TbProjeto, models.DO_NOTHING, db_column='tb_proj_logs_id_proj')
    tb_proj_logs_data = models.DateTimeField()
    tb_proj_logs_acao = models.CharField(max_length=10, blank=True, null=True)
    tb_proj_logs_id_person = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_projeto_logs'


class TbCalculos(models.Model):
    tb_calculos_id = models.AutoField(primary_key=True)
    tb_calculos_id_rs = models.ForeignKey(TbCalcCabosRegistroSaida, models.DO_NOTHING, db_column='tb_calculos_id_rs')
    tb_calculos_id_proj = models.ForeignKey('TbProjeto', models.DO_NOTHING, db_column='tb_calculos_id_proj')

    class Meta:
        managed = False
        db_table = 'tb_calculos'
        unique_together = (('tb_calculos_id_rs', 'tb_calculos_id_proj'),)


class TbTipoCabosMt(models.Model):
    tb_tpc_mt_id = models.AutoField(primary_key=True)
    tb_tpc_mt_nome_cabo = models.CharField(unique=True, max_length=100)
    tb_tpc_mt_material_isolacao = models.CharField(max_length=50)
    tb_tpc_mt_temp_max_continuo = models.FloatField()
    tb_tpc_mt_temp_max_sobrecarga = models.FloatField()
    tb_tpc_mt_temp_max_curto = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_tipo_cabos_mt'


class TbTensaoIsolMt(models.Model):
    tb_ten_imt_id = models.AutoField(primary_key=True)
    tb_ten_imt_tensao_max = models.FloatField()
    tb_ten_imt_tensao_min = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_tensao_isol_mt'
        unique_together = (('tb_ten_imt_tensao_max', 'tb_ten_imt_tensao_min'),)


class TbModoInstalacaoMt(models.Model):
    tb_mod_inst_mt_id = models.AutoField(primary_key=True)
    tb_mod_inst_mt_nome = models.CharField(unique=True, max_length=255)
    tb_mod_inst_mt_desc = models.TextField(blank=True, null=True)
    tb_mod_inst_mt_met_inst = models.CharField(max_length=100)
    tb_mod_inst_mt_ref = models.CharField(max_length=2)
    tb_mod_inst_mt_ref_sol = models.CharField(max_length=2, blank=True, null=True)
    tb_mod_inst_mt_path_image = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_modo_instalacao_mt'


class TbMetodoRefMt(models.Model):
    tb_met_ref_mt_id = models.AutoField(primary_key=True)
    tb_met_ref_mt_nome = models.CharField(unique=True, max_length=10)
    tb_met_ref_mt_unip_espacado = models.IntegerField(blank=True, null=True)
    tb_met_ref_mt_unip_justaposto = models.IntegerField(blank=True, null=True)
    tb_met_ref_mt_tripolar = models.IntegerField(blank=True, null=True)
    tb_met_ref_mt_sol = models.IntegerField(blank=True, null=True)
    tb_met_ref_mt_banco_dutos = models.IntegerField(blank=True, null=True)
    tb_met_ref_mt_enterrado = models.IntegerField(blank=True, null=True)
    tb_met_ref_mt_eletroduto = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_metodo_ref_mt'


class TbModoTipoCaboMt(models.Model):
    tb_mod_tc_id = models.AutoField(primary_key=True)
    tb_mod_tc_id_mod_inst_mt = models.ForeignKey('TbModoInstalacaoMt', models.DO_NOTHING, db_column='tb_mod_tc_id_mod_inst_mt')
    tb_mod_tc_hex = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_modo_tipo_cabo_mt'


class TbFatorCorrecaoTemperaturaMt(models.Model):
    tb_fat_cort_mt_id = models.AutoField(primary_key=True)
    tb_fat_cort_mt_material_isol = models.CharField(max_length=50)
    tb_fat_cort_mt_temperatura = models.IntegerField()
    tb_fat_cort_mt_fator = models.FloatField()
    tb_fat_cort_mt_ambiente = models.CharField(max_length=9)

    class Meta:
        managed = False
        db_table = 'tb_fator_correcao_temperatura_mt'
        unique_together = (('tb_fat_cort_mt_material_isol', 'tb_fat_cort_mt_temperatura', 'tb_fat_cort_mt_ambiente'),)


class TbCapacidadeConduCorrenteMt(models.Model):
    tb_cap_con_c_mt_id = models.AutoField(primary_key=True)
    tb_cap_con_c_mt_id_sec_nc = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_cap_con_c_mt_id_sec_nc')
    tb_cap_con_c_mt_corrente = models.FloatField()
    tb_cap_con_c_mt_ref = models.CharField(max_length=2)
    tb_cap_con_c_mt_tipo_condu = models.CharField(max_length=8)
    tb_cap_con_c_mt_id_tpc_mt = models.ForeignKey('TbTipoCabosMt', models.DO_NOTHING, db_column='tb_cap_con_c_mt_id_tpc_mt')

    class Meta:
        managed = False
        db_table = 'tb_capacidade_condu_corrente_mt'
        unique_together = (('tb_cap_con_c_mt_id_sec_nc', 'tb_cap_con_c_mt_ref', 'tb_cap_con_c_mt_tipo_condu', 'tb_cap_con_c_mt_id_tpc_mt'),)


class TbResistenciasCabosMt(models.Model):
    tb_reca_mt_id = models.AutoField(primary_key=True)
    tb_reca_mt_id_sec_nc = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_reca_mt_id_sec_nc')
    tb_reca_mt_id_tpc_mt = models.ForeignKey('TbTipoCabosMt', models.DO_NOTHING, db_column='tb_reca_mt_id_tpc_mt')
    tb_reca_mt_id_espa_ca = models.ForeignKey(TbEspacamentoCabos, models.DO_NOTHING, db_column='tb_reca_mt_id_espa_ca', blank=True, null=True)
    tb_reca_mt_conformacao_cabos = models.CharField(max_length=19, blank=True, null=True)
    tb_reca_mt_tipo_condu = models.CharField(max_length=8, blank=True, null=True)
    tb_reca_mt_resistencia = models.FloatField()
    tb_reca_mt_reatancia = models.FloatField()
    tb_reca_mt_id_ten_imt = models.ForeignKey('TbTensaoIsolMt', models.DO_NOTHING, db_column='tb_reca_mt_id_ten_imt')

    class Meta:
        managed = False
        db_table = 'tb_resistencias_cabos_mt'
        unique_together = (('tb_reca_mt_tipo_condu', 'tb_reca_mt_id_sec_nc', 'tb_reca_mt_id_ten_imt', 'tb_reca_mt_conformacao_cabos', 'tb_reca_mt_id_espa_ca', 'tb_reca_mt_id_tpc_mt'),)


class TbBlindagem(models.Model):
    tb_blin_id = models.AutoField(primary_key=True)
    tb_blin_material = models.CharField(unique=True, max_length=100, blank=True, null=True)
    tb_blin_temperatura_maxima = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_blindagem'


class TbCalcCabosMtRegistroEntrada(models.Model):
    tb_calc_re_mt_id = models.AutoField(primary_key=True)
    tb_calc_re_mt_circuito = models.CharField(max_length=255, blank=True, null=True)
    tb_calc_re_mt_os = models.CharField(max_length=50, blank=True, null=True)
    tb_calc_re_mt_area = models.CharField(max_length=50, blank=True, null=True)
    tb_calc_re_mt_tipo_carga = models.CharField(max_length=11)
    tb_calc_re_mt_id_mod_inst_mt = models.ForeignKey('TbModoInstalacaoMt', models.DO_NOTHING, db_column='tb_calc_re_mt_id_mod_inst_mt')
    tb_calc_re_mt_tensao_nominal = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_id_ten_imt = models.ForeignKey('TbTensaoIsolMt', models.DO_NOTHING, db_column='tb_calc_re_mt_id_ten_imt', blank=True, null=True)
    tb_calc_re_mt_id_tpc_mt = models.ForeignKey('TbTipoCabosMt', models.DO_NOTHING, db_column='tb_calc_re_mt_id_tpc_mt', blank=True, null=True)
    tb_calc_re_mt_id_fat_cort_mt = models.ForeignKey('TbFatorCorrecaoTemperaturaMt', models.DO_NOTHING, db_column='tb_calc_re_mt_id_fat_cort_mt', blank=True, null=True)
    tb_calc_re_mt_material = models.CharField(max_length=8, blank=True, null=True)
    tb_calc_re_mt_comprimento = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_queda_tensao_nominal = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_corrente_nominal = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_fp_nominal = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_queda_tensao_partida = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_corrente_partida = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_fp_partida = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_corrente_curto_circuito = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_tempo_atuacao_cc = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_check_blind = models.IntegerField(blank=True, null=True)
    tb_calc_re_mt_icc_terra = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_tempo_icc_terra = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_id_sec_nc_min = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_calc_re_mt_id_sec_nc_min', blank=True, null=True, related_name='sec_min_mt')
    tb_calc_re_mt_id_sec_nc_max = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_calc_re_mt_id_sec_nc_max', blank=True, null=True, related_name='sec_max_mt')
    tb_calc_re_mt_fator_agrupamento = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_fator_terra_resis = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_fator_terra_dist = models.FloatField(blank=True, null=True)
    tb_calc_re_mt_id_blin = models.ForeignKey(TbBlindagem, models.DO_NOTHING, db_column='tb_calc_re_mt_id_blin', blank=True, null=True)
    tb_calc_re_mt_ref = models.CharField(max_length=2, blank=True, null=True)
    tb_calc_re_mt_tipo_cabo_uni_multi = models.CharField(max_length=100, blank=True, null=True)
    tb_calc_re_mt_timestamp = models.DateTimeField()
    tb_calc_re_mt_tipo_partida = models.CharField(max_length=6, blank=True, null=True)
    tb_calc_re_mt_check_exposto = models.IntegerField()
    tb_calc_re_mt_num_cond_fase = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_calc_cabos_mt_registro_entrada'


class TbCalcCabosMtRegistroSaida(models.Model):
    tb_calc_rs_mt_id = models.AutoField(primary_key=True)
    tb_calc_rs_mt_id_calc_re_mt = models.OneToOneField(TbCalcCabosMtRegistroEntrada, models.DO_NOTHING, db_column='tb_calc_rs_mt_id_calc_re_mt')
    tb_calc_rs_mt_sec_nom = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_calc_rs_mt_sec_nom')
    tb_calc_rs_mt_num_condutores = models.IntegerField()
    tb_calc_rs_mt_bool_secao_blind = models.IntegerField()
    tb_calc_rs_mt_queda_ten_nominal = models.FloatField()
    tb_calc_rs_mt_queda_ten_partida = models.FloatField(blank=True, null=True)
    tb_calc_rs_mt_corrente_calculada = models.FloatField()
    tb_calc_rs_mt_criterio = models.CharField(max_length=100)
    tb_calc_rs_mt_resistencia = models.FloatField()
    tb_calc_rs_mt_reatancia = models.FloatField()
    tb_calc_rs_mt_criterio_curto = models.FloatField()
    tb_calc_rs_mt_criterio_curto_blind = models.FloatField()
    tb_calc_rs_mt_id_memorial = models.ForeignKey('TbMemorialCalculo', models.DO_NOTHING, db_column='tb_calc_rs_mt_id_memorial', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_calc_cabos_mt_registro_saida'


class TbCalcCabosPrice(models.Model):
    tb_calc_cabos_price_id = models.AutoField(primary_key=True)
    tb_calc_cabos_price_rev = models.IntegerField()
    tb_calc_cabos_price_data = models.DateTimeField()
    tb_calc_cabos_price_id_per = models.IntegerField()
    tb_calc_cabos_price_secao = models.CharField(max_length=15)
    tb_calc_cabos_price_tipo_cabo = models.CharField(max_length=15)
    tb_calc_cabos_price_cl_isol = models.IntegerField()
    tb_calc_cabos_price_mat_cond = models.CharField(max_length=15)
    tb_calc_cabos_price_tipo_isol_cond = models.CharField(max_length=30)
    tb_calc_cabos_price_custo_metro = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_calc_cabos_price'


class TbCalculosMt(models.Model):
    tb_calculos_mt_id = models.AutoField(primary_key=True)
    tb_calculos_mt_id_rs_mt = models.ForeignKey(TbCalcCabosMtRegistroSaida, models.DO_NOTHING, db_column='tb_calculos_mt_id_rs_mt')
    tb_calculos_mt_id_proj = models.ForeignKey('TbProjeto', models.DO_NOTHING, db_column='tb_calculos_mt_id_proj')

    class Meta:
        managed = False
        db_table = 'tb_calculos_mt'
        unique_together = (('tb_calculos_mt_id_rs_mt', 'tb_calculos_mt_id_proj'),)


class TbFatorCorrecaoTerraDistanciaMt(models.Model):
    tb_fat_cor_te_dist_mt_id = models.AutoField(primary_key=True)
    tb_fat_cor_te_dist_mt_distancia = models.FloatField()
    tb_fat_cor_te_dist_mt_ref = models.CharField(max_length=2)
    tb_fat_cor_te_dist_mt_fator = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_fator_correcao_terra_distancia_mt'
        unique_together = (('tb_fat_cor_te_dist_mt_distancia', 'tb_fat_cor_te_dist_mt_ref'),)


class TbFatorCorrecaoTerraMt(models.Model):
    tb_fat_cor_te_mt_id = models.AutoField(primary_key=True)
    tb_fat_cor_te_mt_resistividade_termica = models.FloatField()
    tb_fat_cor_te_mt_ref = models.CharField(max_length=2)
    tb_fat_cor_te_mt_fator = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_fator_correcao_terra_mt'
        unique_together = (('tb_fat_cor_te_mt_resistividade_termica', 'tb_fat_cor_te_mt_ref'),)


class TbConfigExportResumoBt(models.Model):
    tb_ce_resumo_id = models.AutoField(primary_key=True)
    tb_ce_resumo_id_proj = models.OneToOneField('TbProjeto', models.DO_NOTHING, db_column='tb_ce_resumo_id_proj')
    tb_ce_resumo_circuito = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_os = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_area = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_modo_instal = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_sistema = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_cabo = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_conformacao = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_comprimento = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_tipo_cabo = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_temperatura = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_tensao = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_corrente = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_corrente_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_fator_agp = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_corrente_cc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_corrente_cc_limitada = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_tempo_disp_prot = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_queda_tensao = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_queda_tensao_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_espacamento = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_tipo_carga = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_secao_minima = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_secao_maxima = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_numero_condutores_imposto = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_harmonicos = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_fator_potencia = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_fp_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_material_condutor = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_dispositivo_prot = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_circuito_deseq = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_corrente_disp_prot = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_tipo_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_corrente_regulada = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_sobrecarga = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_desc_cc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_queda_tensao_partida_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_fp_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_fp_partida_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_secao_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_criterio = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_numero_cond_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_capacidade_corrente = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_fator_corr_agp = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_fafor_corr_temp = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_resistencia = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_reatancia = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_queda_tensao_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_ikmin = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_diametro_min = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_sec_neutro = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_sec_terra = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_preco = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_metod_ref = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_checkbox = models.CharField(max_length=7, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_config_export_resumo_bt'


class TbConfigExportResumoMt(models.Model):
    tb_ce_resumo_mt_id = models.AutoField(primary_key=True)
    tb_ce_resumo_mt_id_proj = models.OneToOneField('TbProjeto', models.DO_NOTHING, db_column='tb_ce_resumo_mt_id_proj')
    tb_ce_resumo_mt_circuito = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_os = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_area = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_tipo_carga = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_modo_instal = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_tensao = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_class_isol = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_cabo = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_temperatura = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_material = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_comprimento = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_queda_tensao = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_corrente = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_fp = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_queda_tensao_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_corrente_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_fp_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_corrente_cc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_tempo_atuacao = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_blind_aterrada = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_icc_terra = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_tempo_icc_terra = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_sec_min = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_sec_max = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_fator_agp = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_fator_terra_resist = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_fator_terra_profund = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_blindagem = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_ref = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_tipo_cabo = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_tipo_partida = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_ambiente_cabo = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_num_cond_imposto = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_secao_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_nume_cond_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_queda_tensao_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_queda_tensao_partida_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_corrente_calc = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_criterio = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_resistencia = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_reatancia = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_secao_blindagem = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_preco = models.IntegerField(blank=True, null=True)
    tb_ce_resumo_mt_checkbox = models.CharField(max_length=7, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_config_export_resumo_mt'


class TbBlocksTipicos(models.Model):
    tb_block_tip_id = models.AutoField(primary_key=True)
    tb_block_tip_height = models.FloatField()
    tb_block_tip_width = models.FloatField()
    tb_block_tip_desc = models.CharField(unique=True, max_length=30)
    tb_block_tip_x = models.FloatField()
    tb_block_tip_y = models.FloatField()
    tb_block_tip_ref = models.CharField(max_length=1)

    class Meta:
        app_label = 'calc_cabos'
        managed = False
        db_table = 'tb_blocks_tipicos'