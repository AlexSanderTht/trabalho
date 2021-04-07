from django.db import models
from a1hub.models import TbServiceOrder, TbDiscipline, TbPerson

# Create your models here.

class TbListPipe(models.Model):
    tb_lp_id = models.AutoField(primary_key=True)
    tb_lp_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_lp_id_so')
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
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_list_pipe'
        unique_together = (('tb_lp_pid_no', 'tb_lp_tag_pipe', 'tb_lp_id_so'),)

class TbPipeMain(models.Model):
    tb_pm_id = models.AutoField(primary_key=True)
    tb_pm_id_lp = models.ForeignKey(TbListPipe, models.DO_NOTHING, db_column='tb_pm_id_lp', blank=True, null=True)
    tb_pm_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_pm_id_so')
    tb_pm_area = models.CharField(max_length=4)
    tb_pm_fluid = models.CharField(max_length=3)
    tb_pm_sequential = models.CharField(max_length=4)
    tb_pm_type = models.CharField(max_length=1, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_main'
        unique_together = (('tb_pm_area', 'tb_pm_fluid', 'tb_pm_sequential', 'tb_pm_type', 'tb_pm_id_so'),)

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
    tb_ppt_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_ppt_id_per', blank=True, null=True)
    tb_ppt_altern_name = models.CharField(max_length=100, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_part_time'
        unique_together = (('tb_ppt_id_pp', 'tb_ppt_time_update'),)

class TbStatus(models.Model):
    tb_st_id = models.AutoField(primary_key=True)
    tb_st_id_disc = models.ForeignKey(TbDiscipline, models.DO_NOTHING, db_column='tb_st_id_disc')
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
        unique_together = (('tb_st_type_of_ctrl', 'tb_st_id_disc', 'tb_st_work_status'),)

