from django.db import models

class TbActivity(models.Model):
    tb_act_id = models.AutoField(primary_key=True)
    tb_act_id_wv = models.ForeignKey('TbWave', models.DO_NOTHING, db_column='tb_act_id_wv')
    tb_act_id_per_resp = models.IntegerField(blank=True, null=True)
    tb_act_id_item = models.IntegerField(blank=True, null=True)
    tb_act_name = models.CharField(max_length=200, blank=True, null=True)
    tb_act_desc = models.TextField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_activity'
        unique_together = (('tb_act_id_wv', 'tb_act_name'),)


class TbActivityReprogram(models.Model):
    tb_actre_id = models.AutoField(primary_key=True)
    tb_actre_id_act = models.ForeignKey(TbActivity, models.DO_NOTHING, db_column='tb_actre_id_act')
    tb_actre_new_time = models.DateTimeField()
    tb_actre_rev = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_activity_reprogram'
        unique_together = (('tb_actre_id_act', 'tb_actre_rev'),)


class TbActivityTime(models.Model):
    tb_act_ti_id = models.AutoField(primary_key=True)
    tb_act_ti_id_act = models.ForeignKey(TbActivity, models.DO_NOTHING, db_column='tb_act_ti_id_act')
    tb_act_ti_time_update = models.DateTimeField(blank=True, null=True)
    tb_act_ti_id_peact = models.ForeignKey('TbPendActivity', models.DO_NOTHING, db_column='tb_act_ti_id_peact', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_activity_time'
        unique_together = (('tb_act_ti_id_act', 'tb_act_ti_time_update'),)


class TbAreaProject(models.Model):
    tb_arpro_id = models.AutoField(primary_key=True)
    tb_arpro_id_disci = models.IntegerField()
    tb_arpro_id_so = models.IntegerField(blank=True, null=True)
    tb_arpro_name = models.CharField(max_length=100)
    tb_arpro_desc = models.TextField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_area_project'
        unique_together = (('tb_arpro_id_so', 'tb_arpro_name'),)


class TbItemActivityPerson(models.Model):
    tb_iap_id = models.AutoField(primary_key=True)
    tb_iap_id_act = models.ForeignKey(TbActivity, models.DO_NOTHING, db_column='tb_iap_id_act')
    tb_iap_name = models.CharField(max_length=100)
    tb_iap_date = models.DateTimeField(blank=True, null=True)
    tb_iap_check = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_item_activity_person'
        unique_together = (('tb_iap_id_act', 'tb_iap_name'),)


class TbLider(models.Model):
    tb_lider_id = models.AutoField(primary_key=True)
    tb_lider_id_per = models.IntegerField()
    tb_lider_id_team = models.ForeignKey('TbTeam', models.DO_NOTHING, db_column='tb_lider_id_team', blank=True, null=True)
    tb_lider_id_so = models.IntegerField()
    tb_lider_is_gda = models.IntegerField(blank=True, null=True)
    tb_lider_is_integra = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_lider'
        unique_together = (('tb_lider_id_per', 'tb_lider_id_so', 'tb_lider_id_team'),)


class TbPendActivity(models.Model):
    tb_peact_id = models.AutoField(primary_key=True)
    tb_peact_name = models.CharField(max_length=100, blank=True, null=True)
    tb_peact_desc = models.TextField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_pend_activity'


class TbPoolWave(models.Model):
    tb_pow_id = models.AutoField(primary_key=True)
    tb_pow_id_pow = models.ForeignKey('self', models.DO_NOTHING, db_column='tb_pow_id_pow', blank=True, null=True)
    tb_pow_id_so = models.IntegerField()
    tb_pow_name = models.TextField(blank=True, null=True)
    tb_pow_initial_date = models.DateTimeField()
    tb_pow_final_date = models.DateTimeField()
    tb_pow_weigth = models.FloatField(blank=True, null=True)
    tb_pow_status = models.CharField(max_length=8, blank=True, null=True)
    tb_pow_is_wave = models.IntegerField(blank=True, null=True)
    tb_pow_id_team = models.IntegerField(blank=True, null=True)
    tb_pow_is_critical_path = models.IntegerField(blank=True, null=True)
    tb_pow_hour = models.FloatField(blank=True, null=True)
    tb_pow_unique_id = models.CharField(max_length=200)
    tb_pow_hierarchy = models.CharField(max_length=200)
    tb_pow_level = models.IntegerField(blank=True, null=True)
    tb_pow_rev = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_pool_wave'
        unique_together = (('tb_pow_name', 'tb_pow_id_so'),)


class TbPoolWaveDependency(models.Model):
    tb_powdep_id = models.AutoField(primary_key=True)
    tb_powdep_id_pow = models.ForeignKey(TbPoolWave, models.DO_NOTHING, db_column='tb_powdep_id_pow')
    tb_powdep_id_pow_depend = models.ForeignKey(TbPoolWave, models.DO_NOTHING, db_column='tb_powdep_id_pow_depend')
    tb_powdep_id_stde = models.ForeignKey('TbStatusDependency', models.DO_NOTHING, db_column='tb_powdep_id_stde', blank=True, null=True)
    tb_powdep_day = models.IntegerField(blank=True, null=True)
    tb_powdep_signal = models.IntegerField(blank=True, null=True)
    tb_powdep_type = models.CharField(max_length=6, blank=True, null=True)
    tb_powdep_rev = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_pool_wave_dependency'
        unique_together = (('tb_powdep_id_pow', 'tb_powdep_id_pow_depend', 'tb_powdep_id_stde', 'tb_powdep_day', 'tb_powdep_signal'),)


class TbPoolWaveDependencyLogs(models.Model):
    tb_pwdl_id = models.AutoField(primary_key=True)
    tb_pwdl_powdep_id = models.IntegerField(blank=True, null=True)
    tb_pwdl_powdep_pow_id = models.IntegerField()
    tb_pwdl_powdep_pow_depend_id = models.IntegerField()
    tb_pwdl_powdep_stde_id = models.IntegerField(blank=True, null=True)
    tb_pwdl_powdep_day = models.IntegerField(blank=True, null=True)
    tb_pwdl_powdep_signal = models.IntegerField(blank=True, null=True)
    tb_pwdl_powdep_type = models.CharField(max_length=6, blank=True, null=True)
    tb_pwdl_rev = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_pool_wave_dependency_logs'
        unique_together = (('tb_pwdl_powdep_id', 'tb_pwdl_powdep_pow_id', 'tb_pwdl_powdep_pow_depend_id', 'tb_pwdl_powdep_stde_id', 'tb_pwdl_powdep_day', 'tb_pwdl_powdep_signal'),)


class TbPoolWaveLogs(models.Model):
    tb_powl_id = models.AutoField(primary_key=True)
    tb_powl_pow_id = models.IntegerField(blank=True, null=True)
    tb_powl_pow_id_pow_id = models.IntegerField(blank=True, null=True)
    tb_powl_pow_id_so = models.IntegerField(blank=True, null=True)
    tb_powl_pow_name = models.TextField(blank=True, null=True)
    tb_powl_pow_initial_date = models.DateTimeField(blank=True, null=True)
    tb_powl_pow_final_date = models.DateTimeField(blank=True, null=True)
    tb_powl_pow_weigth = models.FloatField(blank=True, null=True)
    tb_powl_pow_status = models.CharField(max_length=8, blank=True, null=True)
    tb_powl_pow_is_wave = models.IntegerField(blank=True, null=True)
    tb_powl_pow_id_team = models.IntegerField(blank=True, null=True)
    tb_powl_pow_is_critical_path = models.IntegerField(blank=True, null=True)
    tb_powl_pow_hour = models.FloatField(blank=True, null=True)
    tb_powl_pow_unique_id = models.CharField(max_length=200, blank=True, null=True)
    tb_powl_pow_hierarchy = models.CharField(max_length=200, blank=True, null=True)
    tb_powl_pow_level = models.IntegerField(blank=True, null=True)
    tb_powl_rev = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_pool_wave_logs'


class TbStatusAtv(models.Model):
    tb_st_atv_id = models.AutoField(primary_key=True)
    tb_st_atv_name = models.CharField(unique=True, max_length=50, blank=True, null=True)
    tb_st_atv_desc = models.CharField(max_length=200, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_status_atv'


class TbStatusDependency(models.Model):
    tb_stde_id = models.AutoField(primary_key=True)
    tb_stde_name_pt = models.CharField(max_length=10, blank=True, null=True)
    tb_stde_desc_pt = models.TextField(blank=True, null=True)
    tb_stde_name_en = models.CharField(max_length=10, blank=True, null=True)
    tb_stde_desc_en = models.TextField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_status_dependency'
        unique_together = (('tb_stde_name_pt', 'tb_stde_name_en'),)


class TbTeam(models.Model):
    tb_team_id = models.AutoField(primary_key=True)
    tb_team_id_arpro = models.ForeignKey(TbAreaProject, models.DO_NOTHING, db_column='tb_team_id_arpro', blank=True, null=True)
    tb_team_id_per_lider = models.IntegerField(blank=True, null=True)
    tb_team_id_so = models.IntegerField()
    tb_team_name = models.CharField(max_length=100)
    tb_team_desc = models.TextField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_team'
        unique_together = (('tb_team_id_so', 'tb_team_name'),)


class TbTeamPerson(models.Model):
    tb_tepe_id = models.AutoField(primary_key=True)
    tb_tepe_id_person = models.IntegerField()
    tb_tepe_id_team = models.ForeignKey(TbTeam, models.DO_NOTHING, db_column='tb_tepe_id_team')
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_team_person'


class TbWave(models.Model):
    tb_wv_id = models.AutoField(primary_key=True)
    tb_act_id_pow = models.OneToOneField(TbPoolWave, models.DO_NOTHING, db_column='tb_act_id_pow')
    tb_act_id_team = models.ForeignKey(TbTeam, models.DO_NOTHING, db_column='tb_act_id_team', blank=True, null=True)
    tb_act_real_initial_date = models.DateTimeField(blank=True, null=True)
    tb_act_real_final_date = models.DateTimeField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_wave'


class TbWaveProgressLog(models.Model):
    tb_wati_id = models.AutoField(primary_key=True)
    tb_wati_id_wv = models.ForeignKey(TbWave, models.DO_NOTHING, db_column='tb_wati_id_wv')
    tb_wati_porcent = models.FloatField(blank=True, null=True)
    tb_wati_day = models.DateTimeField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_wave_progress_log'
        unique_together = (('tb_wati_id_wv', 'tb_wati_day'),)


class TbWaveTimeInsert(models.Model):
    tb_wati_id = models.AutoField(primary_key=True)
    tb_wati_id_wv = models.ForeignKey(TbWave, models.DO_NOTHING, db_column='tb_wati_id_wv')
    tb_wati_date_initial = models.DateTimeField(blank=True, null=True)
    tb_wati_date_final = models.DateTimeField(blank=True, null=True)
    tb_wati_date_real = models.DateTimeField(blank=True, null=True)
    tb_wati_rev = models.IntegerField()
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_wave_time_insert'
        unique_together = (('tb_wati_id_wv', 'tb_wati_rev'),)


class TbPoolWaveProject(models.Model):
    tb_powp_id = models.AutoField(primary_key=True)
    tb_powp_id_so = models.IntegerField()
    tb_powp_name = models.TextField(blank=True, null=True)
    tb_powp_initial_date = models.DateTimeField()
    tb_powp_final_date = models.DateTimeField()
    tb_powp_weigth = models.FloatField(blank=True, null=True)
    tb_powp_is_wave = models.IntegerField(blank=True, null=True)
    tb_powp_is_critical_path = models.IntegerField(blank=True, null=True)
    tb_powp_hour = models.FloatField(blank=True, null=True)
    tb_powp_uid = models.CharField(max_length=200)
    tb_powp_uid_father = models.CharField(max_length=200)
    tb_powp_hierarchy = models.CharField(max_length=200)
    tb_powp_level = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_pool_wave_project'
        unique_together = (('tb_powp_name', 'tb_powp_id_so', 'tb_powp_uid_father', 'tb_powp_uid'),)


class TbPoolWaveDependencyProject(models.Model):
    tb_powdpr_id = models.AutoField(primary_key=True)
    tb_powdpr_uid = models.CharField(max_length=200)
    tb_powdpr_uid_depend = models.CharField(max_length=200)
    tb_powdpr_id_stde = models.ForeignKey('TbStatusDependency', models.DO_NOTHING, db_column='tb_powdpr_id_stde', blank=True, null=True)
    tb_powdpr_day = models.IntegerField(blank=True, null=True)
    tb_powdpr_signal = models.IntegerField(blank=True, null=True)
    tb_powdpr_type = models.CharField(max_length=6, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'pmo'
        managed = False
        db_table = 'tb_pool_wave_dependency_project'