from django.db import models


############################# models a1hub ########################################################
class TbAcess(models.Model):
    tb_acc_id = models.AutoField(primary_key=True)
    tb_acc_name = models.CharField(unique=True, max_length=100)
    tb_acc_desc = models.CharField(max_length=500)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_acess'


class TbDadosNormasGuiasCatalogos(models.Model):
    tb_dngc_id = models.AutoField(primary_key=True)
    tb_dngc_norma_dimensional = models.TextField(blank=True, null=True)
    tb_dngc_nps = models.TextField(blank=True, null=True)
    tb_dngc_dn = models.TextField(blank=True, null=True)
    tb_dngc_od = models.FloatField(blank=True, null=True)
    tb_dngc_sch = models.TextField(blank=True, null=True)
    tb_dngc_wall = models.FloatField(blank=True, null=True)
    tb_dngc_wpe = models.FloatField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_dados_normas_guias_catalogos'


class TbEncode(models.Model):
    tb_enc_id = models.AutoField(primary_key=True)
    tb_enc_id_os = models.IntegerField()
    tb_enc_area_name = models.CharField(max_length=100)
    tb_enc_encode = models.CharField(max_length=4)
    tb_enc_area_num = models.CharField(max_length=4)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_encode'
        unique_together = (('tb_enc_id_os', 'tb_enc_area_name', 'tb_enc_encode', 'tb_enc_area_num'),)


class TbListPipe(models.Model):
    tb_lp_id = models.AutoField(primary_key=True)
    tb_lp_id_os = models.IntegerField()
    tb_lp_pid_no = models.CharField(max_length=40)
    tb_lp_tag_pipe = models.CharField(max_length=40)
    tb_lp_material = models.CharField(max_length=50, blank=True, null=True)
    tb_lp_pressure_oper = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_temperature_oper = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_temperature_design = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_pressure_design = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_type = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_rev = models.IntegerField()
    tb_lp_pipe_hack = models.IntegerField(blank=True, null=True)
    tb_lp_sub_div_1 = models.CharField(max_length=100, blank=True, null=True)
    tb_lp_sub_div_2 = models.CharField(max_length=100, blank=True, null=True)
    tb_lp_sub_div_3 = models.CharField(max_length=100, blank=True, null=True)
    objects : models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_list_pipe'
        unique_together = (('tb_lp_pid_no', 'tb_lp_tag_pipe', 'tb_lp_id_os'),)


class TbLmt(models.Model):
    tb_lmt_id = models.AutoField(primary_key=True)
    tb_lmt_id_pp = models.ForeignKey('TbPipePart', models.DO_NOTHING, db_column='tb_lmt_id_pp')
    tb_lmt_code = models.CharField(max_length=30)
    tb_lmt_description = models.TextField(blank=True, null=True)
    tb_lmt_un = models.CharField(max_length=5, blank=True, null=True)
    tb_lmt_dimension = models.CharField(max_length=20, blank=True, null=True)
    tb_lmt_total_qty = models.FloatField(blank=True, null=True)
    tb_lmt_total_weght = models.FloatField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_lmt'
        unique_together = (('tb_lmt_id_pp', 'tb_lmt_code'),)


class TbNameArc(models.Model):
    tb_na_id = models.AutoField(primary_key=True)
    tb_na_id_os = models.IntegerField()
    tb_na_name = models.CharField(max_length=100)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_name_arc'
        unique_together = (('tb_na_name', 'tb_na_id_os'),)


class TbPendency(models.Model):
    tb_pd_id = models.AutoField(primary_key=True)
    tb_pd_id_os = models.IntegerField()
    tb_pd_id_area = models.IntegerField()
    tb_pd_id_pp = models.IntegerField(blank=True, null=True)
    tb_pd_id_sf = models.IntegerField(blank=True, null=True)
    tb_pd_id_cg = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pendency'
        unique_together = (('tb_pd_id_os', 'tb_pd_id_area', 'tb_pd_id_pp', 'tb_pd_id_sf', 'tb_pd_id_cg'),)


class TbPendencyTime(models.Model):
    tb_pdt_id = models.AutoField(primary_key=True)
    tb_pdt_id_pd = models.ForeignKey(TbPendency, models.DO_NOTHING, db_column='tb_pdt_id_pd')
    tb_pdt_time = models.DateTimeField()
    tb_pdt_status = models.CharField(max_length=12, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pendency_time'
        unique_together = (('tb_pdt_id_pd', 'tb_pdt_time', 'tb_pdt_status'),)


class TbPeriod(models.Model):
    tb_per_id = models.AutoField(primary_key=True)
    tb_per_year = models.IntegerField()
    tb_per_week = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_period'
        unique_together = (('tb_per_week', 'tb_per_year'),)


class TbPipeFlex(models.Model):
    tb_pf_id = models.AutoField(primary_key=True)
    tb_pf_id_sf = models.ForeignKey('TbSystemFlex', models.DO_NOTHING, db_column='tb_pf_id_sf')
    tb_pf_id_pp = models.ForeignKey('TbPipePart', models.DO_NOTHING, db_column='tb_pf_id_pp', blank=True, null=True)
    tb_pf_tag_flex = models.CharField(max_length=50)
    tb_pf_design_temperature = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_design_pressure = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_operation_temperature = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_operation_pressure = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_test_pressure = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_remark = models.CharField(max_length=50, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_flex'
        unique_together = (('tb_pf_id_sf', 'tb_pf_tag_flex'),)


class TbPipeMain(models.Model):
    tb_pm_id = models.AutoField(primary_key=True)
    tb_pm_id_lp = models.ForeignKey(TbListPipe, models.DO_NOTHING, db_column='tb_pm_id_lp', blank=True, null=True)
    tb_pm_id_os = models.IntegerField()
    tb_pm_area = models.CharField(max_length=4)
    tb_pm_fluid = models.CharField(max_length=3)
    tb_pm_sequential = models.CharField(max_length=4)
    tb_pm_type = models.CharField(max_length=1, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_main'
        unique_together = (('tb_pm_area', 'tb_pm_fluid', 'tb_pm_sequential', 'tb_pm_type', 'tb_pm_id_os'),)


class TbPipePart(models.Model):
    tb_pp_id = models.AutoField(primary_key=True)
    tb_pp_id_pm = models.ForeignKey(TbPipeMain, models.DO_NOTHING, db_column='tb_pp_id_pm')
    tb_pp_status = models.IntegerField()
    tb_pp_ref = models.CharField(max_length=40)
    tb_pp_diameter = models.CharField(max_length=5)
    tb_pp_spec = models.CharField(max_length=10)
    tb_pp_suffix = models.CharField(max_length=10, blank=True, null=True)
    tb_pp_doc_numb = models.CharField(max_length=40, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_part'
        unique_together = (('tb_pp_id_pm', 'tb_pp_diameter', 'tb_pp_spec', 'tb_pp_suffix'),)


class TbPipePartTime(models.Model):
    tb_ppt_id = models.AutoField(primary_key=True)
    tb_ppt_id_pp = models.ForeignKey(TbPipePart, models.DO_NOTHING, db_column='tb_ppt_id_pp')
    tb_ppt_id_st = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_ppt_id_st')
    tb_ppt_time_update = models.DateTimeField()
    tb_ppt_id_cg = models.IntegerField(blank=True, null=True)
    tb_ppt_altern_name = models.CharField(max_length=100, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_part_time'
        unique_together = (('tb_ppt_id_pp', 'tb_ppt_time_update'),)


class TbPropriedadesAsmeB313(models.Model):
    tb_pr_asme_id = models.AutoField(primary_key=True)
    tb_pr_asme_spec_grade = models.TextField(blank=True, null=True)
    tb_pr_asme_temperatura = models.IntegerField(blank=True, null=True)
    tb_pr_asme_tensao_admissivel = models.FloatField(blank=True, null=True)
    tb_pr_asme_modulo_elasticidade = models.FloatField(blank=True, null=True)
    tb_pr_asme_tensao_ruptura = models.IntegerField(blank=True, null=True)
    tb_pr_asme_tensao_escoamento = models.IntegerField(blank=True, null=True)
    tb_pr_asme_densidade = models.IntegerField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_propriedades_asme_b31_3'


class TbPropriedadesFrp(models.Model):
    tb_pro_frp_id = models.AutoField(primary_key=True)
    tb_pro_frp_material = models.TextField(blank=True, null=True)
    tb_pro_frp_porcentagem_peso = models.FloatField(blank=True, null=True)
    tb_pro_frp_densidade = models.FloatField(blank=True, null=True)
    tb_pro_frp_modulo_elasticidade = models.FloatField(blank=True, null=True)
    tb_pro_frp_tensao_ruptura = models.FloatField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_propriedades_frp'


class TbStatus(models.Model):
    tb_st_id = models.AutoField(primary_key=True)
    tb_st_discipline = models.CharField(max_length=50)
    tb_st_work_status = models.CharField(max_length=100)
    tb_st_description = models.CharField(max_length=1024)
    tb_st_percentual_advance = models.CharField(max_length=5)
    tb_st_type_of_ctrl = models.IntegerField()
    tb_st_weitgh = models.FloatField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_status'
        unique_together = (('tb_st_type_of_ctrl', 'tb_st_discipline', 'tb_st_work_status'),)


class TbSystemFlex(models.Model):
    tb_sf_id = models.AutoField(primary_key=True)
    tb_sf_name = models.CharField(max_length=10)
    tb_sf_id_os = models.IntegerField()
    tb_sf_rev = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_system_flex'
        unique_together = (('tb_sf_name', 'tb_sf_id_os', 'tb_sf_rev'),)


class TbSystemFlexTime(models.Model):
    tb_sft_id = models.AutoField(primary_key=True)
    tb_sft_id_st = models.ForeignKey(TbStatus, models.DO_NOTHING, db_column='tb_sft_id_st')
    tb_sft_id_sf = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, db_column='tb_sft_id_sf')
    tb_sft_time_update = models.DateTimeField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_system_flex_time'
        unique_together = (('tb_sft_id_st', 'tb_sft_id_sf', 'tb_sft_time_update'),)


class TbTool(models.Model):
    tb_tool_id = models.AutoField(primary_key=True)
    tb_tool_name = models.CharField(unique=True, max_length=100)
    tb_tool_desc = models.CharField(max_length=500)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_tool'


class TbToolAccess(models.Model):
    tb_to_ac_id = models.AutoField(primary_key=True)
    tb_to_ac_id_cg = models.IntegerField()
    tb_to_ac_id_tool = models.ForeignKey(TbTool, models.DO_NOTHING, db_column='tb_to_ac_id_tool')
    tb_to_ac_id_acc = models.ForeignKey(TbAcess, models.DO_NOTHING, db_column='tb_to_ac_id_acc')
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_tool_access'
        unique_together = (('tb_to_ac_id_cg', 'tb_to_ac_id_tool'),)


class TbTypeOfCtrl(models.Model):
    tb_toc_id = models.AutoField(primary_key=True)
    tb_toc_id_os = models.IntegerField()
    tb_toc_tub = models.IntegerField()
    tb_toc_flex = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_type_of_ctrl'
        unique_together = (('tb_toc_id_os', 'tb_toc_tub', 'tb_toc_flex'),)


class TbVaoLira(models.Model):
    tb_vl_id = models.AutoField(primary_key=True)
    tb_vl_norma_dimensional = models.TextField(blank=True, null=True)
    tb_vl_material = models.TextField(blank=True, null=True)
    tb_vl_temperatura = models.FloatField(blank=True, null=True)
    tb_vl_densidade_fluido = models.FloatField(blank=True, null=True)
    tb_vl_nps = models.TextField(blank=True, null=True)
    tb_vl_dn = models.FloatField(blank=True, null=True)
    tb_vl_od = models.FloatField(blank=True, null=True)
    tb_vl_sch = models.TextField(blank=True, null=True)
    tb_vl_wall = models.FloatField(blank=True, null=True)
    tb_vl_wpe = models.FloatField(blank=True, null=True)
    tb_vl_espessura = models.FloatField(blank=True, null=True)
    tb_vl_area_vazia = models.FloatField(blank=True, null=True)
    tb_vl_area_metal = models.FloatField(blank=True, null=True)
    tb_vl_momento_de_inercia = models.FloatField(blank=True, null=True)
    tb_vl_momento_resistente = models.FloatField(blank=True, null=True)
    tb_vl_densidade = models.FloatField(blank=True, null=True)
    tb_vl_modulo_elasticidade = models.FloatField(blank=True, null=True)
    tb_vl_tensao_admissivel_basica = models.FloatField(blank=True, null=True)
    tb_vl_coeficiente_seguranca = models.FloatField(blank=True, null=True)
    tb_vl_tensao_admissivel_vao = models.FloatField(blank=True, null=True)
    tb_vl_area_secao_isolamento = models.FloatField(blank=True, null=True)
    tb_vl_peso_fluido = models.FloatField(blank=True, null=True)
    tb_vl_peso_tubo = models.FloatField(blank=True, null=True)
    tb_vl_peso_isolamento = models.FloatField(blank=True, null=True)
    tb_vl_peso_total_com_isolamento = models.FloatField(blank=True, null=True)
    tb_vl_od_wall = models.FloatField(blank=True, null=True)
    tb_vl_vao_maximo_criterio_de_tensao = models.FloatField(blank=True, null=True)
    tb_vl_vao_maximo_criterio_de_flecha = models.FloatField(blank=True, null=True)
    tb_vl_lcpeng = models.FloatField(blank=True, null=True)
    tb_vl_petrobras_n_57_silva_telles = models.FloatField(blank=True, null=True)
    tb_vl_jose_luiz_franca_filho = models.FloatField(blank=True, null=True)
    tb_vl_viga_apoiada = models.FloatField(blank=True, null=True)
    tb_vl_viga_ancorada = models.FloatField(blank=True, null=True)
    tb_vl_vao_maximo = models.FloatField(blank=True, null=True)
    tb_vl_flecha_meio_vao = models.FloatField(blank=True, null=True)
    tb_vl_carga_em_cada_apoio = models.FloatField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_vao_lira'


class TbWorkSystemFlex(models.Model):
    tb_wsf_id = models.AutoField(primary_key=True)
    tb_wsf_id_sf = models.OneToOneField(TbSystemFlex, models.DO_NOTHING, db_column='tb_wsf_id_sf')
    tb_wsf_conn_sf = models.CharField(max_length=10, blank=True, null=True)
    tb_wsf_total_lines = models.IntegerField(blank=True, null=True)
    tb_wsf_calc_lines = models.IntegerField(blank=True, null=True)
    tb_wsf_project = models.CharField(max_length=15, blank=True, null=True)
    tb_wsf_resp_analyze = models.CharField(max_length=15, blank=True, null=True)
    tb_wsf_observ = models.TextField(blank=True, null=True)
    tb_wsf_rework = models.CharField(max_length=50, blank=True, null=True)
    tb_wsf_hyd = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_sus = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_exp = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_freq_1 = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_ope = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_notes = models.TextField(blank=True, null=True)
    tb_wsf_link = models.CharField(max_length=1024, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_work_system_flex'


class TbWorkload(models.Model):
    tb_wl_id = models.AutoField(primary_key=True)
    tb_wl_id_os = models.IntegerField()
    tb_wl_id_cg = models.IntegerField()
    tb_wl_id_per = models.ForeignKey(TbPeriod, models.DO_NOTHING, db_column='tb_wl_id_per')
    tb_wl_percent = models.FloatField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_workload'
        unique_together = (('tb_wl_id_os', 'tb_wl_id_cg', 'tb_wl_id_per', 'tb_wl_percent'),)
