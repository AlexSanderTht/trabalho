from django.db import models


############################# models a1hub ########################################################
class TbServiceOrder(models.Model):
    tb_so_id = models.AutoField(primary_key=True)
    tb_so_id_os = models.IntegerField(blank=True, null=True)
    tb_so_num = models.CharField(max_length=20, blank=True, null=True)
    tb_so_type = models.CharField(max_length=2, blank=True, null=True)
    tb_so_open_date = models.DateTimeField(blank=True, null=True)
    tb_so_status = models.CharField(max_length=50, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_service_order'
        unique_together = (('tb_so_num', 'tb_so_type'),)

    def __str__(self):
        return self.tb_so_num


class TbPerson(models.Model):
    tb_per_id = models.AutoField(primary_key=True)
    tb_per_id_cg = models.IntegerField(blank=True, null=True)
    tb_per_id_proth = models.IntegerField(blank=True, null=True)
    tb_per_status = models.IntegerField(blank=True, null=True)
    tb_per_id_ldap = models.CharField(max_length=50, blank=True, null=True)
    tb_per_name = models.CharField(max_length=100)
    tb_per_initials = models.CharField(max_length=10, blank=True, null=True)
    tb_per_gender = models.CharField(max_length=1, blank=True, null=True)
    tb_per_birthday = models.DateTimeField(blank=True, null=True)
    tb_per_cpf = models.CharField(max_length=20, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_person'
        unique_together = (('tb_per_name', 'tb_per_cpf'),)

    def __str__(self):
        return f"id_per: {self.tb_per_id}, nome: {self.tb_per_name}\n"


class TbDiscipline(models.Model):
    tb_disc_id = models.AutoField(primary_key=True)
    tb_disc_name = models.CharField(unique=True, max_length=50)
    tb_disc_desc = models.CharField(max_length=200)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_discipline'


class TbToolDisc(models.Model):
    tb_td_id = models.AutoField(primary_key=True)
    tb_td_id_disc = models.ForeignKey(TbDiscipline, models.DO_NOTHING, db_column='tb_td_id_disc')
    tb_td_id_tool = models.ForeignKey('TbTool', models.DO_NOTHING, db_column='tb_td_id_tool')
    tb_td_level = models.IntegerField()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_tool_disc'
        unique_together = (('tb_td_id_disc', 'tb_td_id_tool', 'tb_td_level'),)


class TbAccess(models.Model):
    tb_acc_id = models.AutoField(primary_key=True)
    tb_acc_name = models.CharField(unique=True, max_length=100)
    tb_acc_desc = models.CharField(max_length=500)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_access'


class TbEncode(models.Model):
    tb_enc_id = models.AutoField(primary_key=True)
    tb_enc_id_so = models.ForeignKey('TbServiceOrder', models.DO_NOTHING, db_column='tb_enc_id_so')
    tb_enc_area_name = models.CharField(max_length=100)
    tb_enc_encode = models.CharField(max_length=500)
    tb_enc_type = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_encode'
        unique_together = (('tb_enc_id_so', 'tb_enc_area_name', 'tb_enc_encode', 'tb_enc_type'),)


class TbNameArc(models.Model):
    tb_na_id = models.AutoField(primary_key=True)
    tb_na_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_na_id_so')
    tb_na_name = models.CharField(max_length=100)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_name_arc'
        unique_together = (('tb_na_name', 'tb_na_id_so'),)


class TbCtrlPendency(models.Model):
    tb_ctrl_pd_id = models.AutoField(primary_key=True)
    tb_ctrl_pd_id_pp = models.ForeignKey('TbPipePart', models.DO_NOTHING, db_column='tb_ctrl_pd_id_pp', blank=True, null=True)
    tb_ctrl_pd_id_sf = models.ForeignKey('TbSystemFlex', models.DO_NOTHING, db_column='tb_ctrl_pd_id_sf', blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_ctrl_pendency'


class TbPendency(models.Model):
    tb_pd_id = models.AutoField(primary_key=True)
    tb_pd_id_so = models.ForeignKey('TbServiceOrder', models.DO_NOTHING, db_column='tb_pd_id_so')
    tb_pd_id_disc_orig = models.ForeignKey(TbDiscipline, models.DO_NOTHING, db_column='tb_pd_id_disc_orig', blank=True, null=True, related_name='tb_disc_orig_id')
    tb_pd_id_disc_dest = models.ForeignKey(TbDiscipline, models.DO_NOTHING, db_column='tb_pd_id_disc_dest', blank=True, null=True, related_name='tb_disc_dest_id')
    tb_pd_desc = models.TextField(blank=True, null=True)
    tb_pd_id_ctrl_pd = models.ForeignKey(TbCtrlPendency, models.DO_NOTHING, db_column='tb_pd_id_ctrl_pd')
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pendency'
        unique_together = (('tb_pd_id_so', 'tb_pd_id_disc_orig', 'tb_pd_id_disc_dest', 'tb_pd_id_ctrl_pd'),)


class TbPendencyTime(models.Model):
    tb_pdt_id = models.AutoField(primary_key=True)
    tb_pdt_id_pd = models.ForeignKey(TbPendency, models.DO_NOTHING, db_column='tb_pdt_id_pd')
    tb_pdt_time = models.DateTimeField()
    tb_pdt_status = models.CharField(max_length=12, blank=True, null=True)
    tb_pdt_id_person = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_pdt_id_person')
    tb_pdt_work_load = models.FloatField(blank=True, null=True)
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


class TbTaskName(models.Model):
    tb_task_name_id = models.AutoField(primary_key=True)
    tb_task_name_desc = models.CharField(unique=True, max_length=100)
    tb_task_name_desc_fantasy = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'tb_task_name'


class TbTaskToolRelated(models.Model):
    tb_task_tool_r_id = models.AutoField(primary_key=True)
    tb_task_tool_r_id_task_name = models.ForeignKey(TbTaskName, models.DO_NOTHING, db_column='tb_task_tool_r_id_task_name')
    tb_task_tool_r_id_tool = models.ForeignKey('TbTool', models.DO_NOTHING, db_column='tb_task_tool_r_id_tool')

    class Meta:
        managed = False
        db_table = 'tb_task_tool_related'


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
    tb_to_ac_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_to_ac_id_per')
    tb_to_ac_id_tool = models.ForeignKey(TbTool, models.DO_NOTHING, db_column='tb_to_ac_id_tool')
    tb_to_ac_id_acc = models.ForeignKey(TbAccess, models.DO_NOTHING, db_column='tb_to_ac_id_acc')
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_tool_access'
        unique_together = (('tb_to_ac_id_per', 'tb_to_ac_id_tool'),)


class TbTypeOfCtrl(models.Model):
    tb_toc_id = models.AutoField(primary_key=True)
    tb_toc_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_toc_id_so')
    tb_toc_tub = models.IntegerField()
    tb_toc_flex = models.IntegerField()
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_type_of_ctrl'
        unique_together = (('tb_toc_id_so', 'tb_toc_tub', 'tb_toc_flex'),)


class TbWorkload(models.Model):
    tb_wl_id = models.AutoField(primary_key=True)
    tb_wl_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_wl_id_so')
    tb_wl_id_person = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_wl_id_person')
    tb_wl_id_per = models.ForeignKey(TbPeriod, models.DO_NOTHING, db_column='tb_wl_id_per')
    tb_wl_percent = models.FloatField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_workload'
        unique_together = (('tb_wl_id_so', 'tb_wl_id_person', 'tb_wl_id_per', 'tb_wl_percent'),)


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


class TbPdmsPerson(models.Model):
    tb_pdms_person_id = models.AutoField(primary_key=True)
    tb_pdms_person_id_status = models.ForeignKey('TbPdmsStatus', models.DO_NOTHING, db_column='tb_pdms_person_id_status')
    tb_pdms_person_id_project = models.ForeignKey('TbPdmsProject', models.DO_NOTHING, db_column='tb_pdms_person_id_project')
    tb_pdms_person_data = models.DateTimeField()
    tb_pdms_person_id_person = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_pdms_person_id_person')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pdms_person'
        unique_together = (('tb_pdms_person_id_status', 'tb_pdms_person_data', 'tb_pdms_person_id_project', 'tb_pdms_person_id_person'),)


class TbPdmsProject(models.Model):
    tb_pdms_project_id = models.AutoField(primary_key=True)
    tb_pdms_project_id_so = models.ForeignKey('TbServiceOrder', models.DO_NOTHING, db_column='tb_pdms_project_id_so', blank=True, null=True)
    tb_pdms_project_nome = models.CharField(max_length=30, blank=True, null=True)
    tb_pdms_project_initials = models.CharField(max_length=10)
    tb_pdms_project_show = models.BooleanField(blank=True, null=True)

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pdms_project'
        unique_together = (('tb_pdms_project_id_so', 'tb_pdms_project_nome', 'tb_pdms_project_initials'),)


class TbPdmsStatus(models.Model):
    tb_pdms_status_id = models.AutoField(primary_key=True)
    tb_pdms_status_desc = models.TextField(blank=True, null=True)
    tb_pdms_status_nome = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pdms_status'
        unique_together = (('tb_pdms_status_desc', 'tb_pdms_status_nome'),)


class TbPdmsRev(models.Model):
    tb_pdms_rev_id = models.AutoField(primary_key=True)
    tb_pdms_rev_id_project = models.ForeignKey(TbPdmsProject, models.DO_NOTHING, db_column='tb_pdms_rev_id_project')
    tb_pdms_rev_id_person = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_pdms_rev_id_person')
    tb_pdms_rev_hour_start = models.DateTimeField()
    tb_pdms_rev_hour_finish = models.DateTimeField()
    tb_pdms_rev_reg = models.IntegerField(blank=True, null=True)

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pdms_rev'
        unique_together = (('tb_pdms_rev_id_project', 'tb_pdms_rev_id_person', 'tb_pdms_rev_hour_start', 'tb_pdms_rev_hour_finish', 'tb_pdms_rev_reg'),)


class TbLogs(models.Model):
    tb_log_id = models.AutoField(primary_key=True)
    tb_log_id_person = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_log_id_person')
    tb_log_id_tool = models.ForeignKey('TbTool', models.DO_NOTHING, db_column='tb_log_id_tool')
    tb_log_dt_acess = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_logs'
        unique_together = (('tb_log_id_person', 'tb_log_id_tool', 'tb_log_dt_acess'),)


class TbLogsVpn(models.Model):
    tb_log_vpn_id = models.AutoField(primary_key=True)
    tb_log_vpn_id_per = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_log_vpn_id_per')
    tb_log_vpn_action = models.CharField(max_length=13)
    tb_log_vpn_ip = models.CharField(max_length=100, blank=True, null=True)
    tb_log_vpn_time = models.DateTimeField(blank=True, null=True)
    tb_log_vpn_receive = models.IntegerField(blank=True, null=True)
    tb_log_vpn_sent = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_logs_vpn'
        unique_together = (('tb_log_vpn_id_per', 'tb_log_vpn_action', 'tb_log_vpn_time'),)


class TbLogsBlocked(models.Model):
    tb_logs_blocked_id = models.AutoField(primary_key=True)
    tb_logs_blocked_policyname = models.CharField(max_length=100, blank=True, null=True)
    tb_logs_blocked_country = models.CharField(max_length=100, blank=True, null=True)
    tb_logs_blocked_ip = models.CharField(max_length=100, blank=True, null=True)
    tb_logs_blocked_time = models.DateTimeField(blank=True, null=True)
    tb_logs_blocked_receive = models.IntegerField(blank=True, null=True)
    tb_logs_blocked_sent = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_logs_blocked'
        unique_together = (('tb_logs_blocked_policyname', 'tb_logs_blocked_country', 'tb_logs_blocked_ip', 'tb_logs_blocked_time'),)



class TbGerenteUnidadesGlpi(models.Model):
    tb_und_id = models.AutoField(primary_key=True)
    tb_und_is_manager = models.IntegerField(blank=True, null=True)
    tb_und_manager = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_und_manager')
    tb_und_desc = models.CharField(max_length=5, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_gerente_unidades_glpi'


class TbHeaderTableA1Mat(models.Model):
    tb_hea_a1mat_id = models.AutoField(primary_key=True)
    tb_hea_a1mat_desc = models.CharField(unique=True, max_length=30)
    tb_hea_a1mat_db_col = models.CharField(max_length=30)

    class Meta:
        managed = False
        db_table = 'tb_header_table_a1mat'


class TbAniverSchedule(models.Model):
    tb_an_sc_id = models.AutoField(primary_key=True)
    tb_an_sc_id_person = models.OneToOneField(TbPerson, models.DO_NOTHING, db_column='tb_an_sc_id_person')
    tb_an_sc_send_aniv = models.IntegerField()
    tb_an_sc_send_aniv_work = models.IntegerField()
    tb_an_sc_send_consider_aniv = models.IntegerField()
    tb_an_sc_send_consider_time = models.DateTimeField(blank=True, null=True)
    tb_an_sc_send_consider_aniv_work = models.IntegerField()
    tb_an_sc_send_consider_time_work = models.DateTimeField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        managed = False
        db_table = 'tb_aniver_schedule'


class TbHistoricTask(models.Model):
    tb_hist_task_id = models.AutoField(primary_key=True)
    tb_hist_task_id_person = models.IntegerField()
    tb_hist_task_id_task = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_historic_task'


class TbLocalMap(models.Model):
    tb_local_map_id = models.AutoField(primary_key=True)
    tb_local_map_level = models.CharField(max_length=2, blank=True, null=True)
    tb_local_map_count = models.IntegerField(blank=True, null=True)
    tb_local_map_pos_x = models.IntegerField(blank=True, null=True)
    tb_local_map_pos_y = models.IntegerField(blank=True, null=True)
    tb_local_map_width = models.IntegerField(blank=True, null=True)
    tb_local_map_height = models.IntegerField(blank=True, null=True)
    tb_local_map_main_width = models.IntegerField(blank=True, null=True)
    tb_local_map_main_height = models.IntegerField(blank=True, null=True)
    tb_local_map_reservado = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_local_map'


class TbLocalUser(models.Model):
    tb_local_user_id = models.AutoField(primary_key=True)
    tb_local_user_id_per = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_local_user_id_per', blank=True, null=True)
    tb_local_user_computer = models.CharField(max_length=100, blank=True, null=True)
    tb_local_user_status = models.CharField(max_length=11, blank=True, null=True)
    tb_local_user_id_map = models.ForeignKey(TbLocalMap, models.DO_NOTHING, db_column='tb_local_user_id_map', blank=True, null=True)
    tb_local_user_image = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_local_user'