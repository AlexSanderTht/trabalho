from django.db import models


class TbAction(models.Model):
    tb_act_id = models.AutoField(primary_key=True)
    tb_act_name = models.CharField(unique=True, max_length=200)

    class Meta:
        managed = False
        db_table = 'tb_action'


class TbCommand(models.Model):
    tb_cw_id = models.BigAutoField(primary_key=True)
    tb_cw_id_sec = models.ForeignKey('TbSecao', models.DO_NOTHING, db_column='tb_cw_id_sec')
    tb_cw_command = models.TextField(blank=True, null=True)
    tb_cw_datetime = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'tb_command'


class TbCommit(models.Model):
    tb_cm_id = models.BigAutoField(primary_key=True)
    tb_cm_id_sec = models.ForeignKey('TbSecao', models.DO_NOTHING, db_column='tb_cm_id_sec')
    tb_cm_datetime = models.DateTimeField()
    tb_cm_id_act = models.ForeignKey(TbAction, models.DO_NOTHING, db_column='tb_cm_id_act')

    class Meta:
        managed = False
        db_table = 'tb_commit'


class TbErrorLog(models.Model):
    tb_erlg_id = models.AutoField(primary_key=True)
    tb_erlg_hn = models.TextField(blank=True, null=True)
    tb_erlg_un = models.TextField(blank=True, null=True)
    tb_erlg_error = models.TextField(blank=True, null=True)
    tb_erlg_ins_error = models.TextField(blank=True, null=True)
    tb_erlg_datetime = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'tb_error_log'


class TbIddleTime(models.Model):
    tb_idtm_id = models.AutoField(primary_key=True)
    tb_idtm_id_sec = models.OneToOneField('TbSecao', models.DO_NOTHING, db_column='tb_idtm_id_sec')
    tb_idtm_delta_datetime = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_iddle_time'


class TbModElement(models.Model):
    tb_mdel_id = models.BigAutoField(primary_key=True)
    tb_mdel_id_sec = models.ForeignKey('TbSecao', models.DO_NOTHING, db_column='tb_mdel_id_sec')
    tb_mdel_id_act = models.ForeignKey(TbAction, models.DO_NOTHING, db_column='tb_mdel_id_act')
    tb_mdel_ref = models.CharField(max_length=50)
    tb_mdel_name = models.CharField(max_length=255, blank=True, null=True)
    tb_mdel_type = models.CharField(max_length=50)
    tb_mdel_att = models.CharField(max_length=50)
    tb_mdel_datetime = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'tb_mod_element'


class TbProject(models.Model):
    tb_prj_id = models.AutoField(primary_key=True)
    tb_prj_os = models.CharField(unique=True, max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_project'


class TbPriceE3d(models.Model):
    tb_p_e3d_id = models.AutoField(primary_key=True)
    tb_p_e3d_valor = models.FloatField(db_column='tb_p_e3d_valor')

    class Meta:
        managed = False
        db_table = 'tb_price_e3d'


class TbSecao(models.Model):
    tb_sec_id = models.AutoField(primary_key=True)
    tb_sec_id_uid = models.IntegerField()
    tb_sec_id_prj = models.ForeignKey(TbProject, models.DO_NOTHING, db_column='tb_sec_id_prj')
    tb_sec_num = models.CharField(max_length=200)
    tb_sec_modulo = models.CharField(max_length=200)
    tb_sec_hn = models.CharField(max_length=200)
    tb_sec_initial_datetime = models.DateTimeField()


    class Meta:
        managed = False
        db_table = 'tb_secao'
        unique_together = (('tb_sec_id_prj', 'tb_sec_num', 'tb_sec_id_uid'),)
