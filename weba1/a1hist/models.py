from django.db import models
from a1hub.models import TbServiceOrder, TbPerson
from intranet.models import TbAreas, TbFuncoes
from msys.models import Eap
from django.utils import timezone
from datetime import datetime
from dateutil.relativedelta import relativedelta

class TbCargoLevel(models.Model):
    tb_level_id = models.AutoField(primary_key=True)
    tb_level_desc = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_cargo_level'


class TbControlOsHist(models.Model):
    tb_control_id = models.AutoField(primary_key=True)
    tb_control_id_os = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_control_id_os')
    tb_control_id_tipo = models.IntegerField()
    tb_control_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_control_id_per')

    class Meta:
        managed = False
        db_table = 'tb_control_os_hist'
        unique_together = (('tb_control_id_os', 'tb_control_id_per'),)


class TbHistClassificacao(models.Model):
    tb_cl_id = models.AutoField(primary_key=True)
    tb_cl_desc = models.CharField(max_length=30)

    class Meta:
        managed = False
        db_table = 'tb_hist_classificacao'


class TbHistogramas(models.Model):
    tb_hist_id = models.AutoField(primary_key=True)
    tb_hist_rev = models.IntegerField()
    tb_hist_id_os = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_hist_id_os')
    tb_hist_status = models.CharField(max_length=15, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_histogramas'
        unique_together = (('tb_hist_rev', 'tb_hist_id_os'),)


class TbLoadPersonWeek(models.Model):
    tb_load_id = models.AutoField(primary_key=True)
    tb_load_id_hist = models.ForeignKey(TbHistogramas, models.DO_NOTHING, db_column='tb_load_id_hist')
    tb_load_id_cg = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_load_id_cg')
    tb_load_id_eap = models.ForeignKey(Eap, models.DO_NOTHING, db_column='tb_load_id_eap')
    tb_load_id_cl = models.ForeignKey(TbFuncoes, models.DO_NOTHING, db_column='tb_load_id_cl')
    tb_load_id_level = models.ForeignKey(TbCargoLevel, models.DO_NOTHING, db_column='tb_load_id_level')
    tb_load_id_disc = models.ForeignKey(TbAreas, models.DO_NOTHING, db_column='tb_load_id_disc')
    tb_load_id_tipo = models.ForeignKey('TbTipoCusto', models.DO_NOTHING, db_column='tb_load_id_tipo')
    tb_load_week = models.IntegerField()
    tb_load_year = models.IntegerField()
    tb_load_aloc = models.FloatField(blank=True, null=True)
    tb_load_obs = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_load_person_week'
        unique_together = (('tb_load_id_hist', 'tb_load_id_cg', 'tb_load_week'),)


class TbLoadTbdWeek(models.Model):
    tb_load_tbd_id = models.AutoField(primary_key=True)
    tb_load_tbd_hist = models.ForeignKey(TbHistogramas, models.DO_NOTHING, db_column='tb_load_tbd_hist')
    tb_load_tbd_name = models.CharField(max_length=200, blank=False, null=False)
    tb_load_tbd_id_eap = models.ForeignKey(Eap, models.DO_NOTHING, db_column='tb_load_tbd_id_eap')
    tb_load_tbd_id_cl = models.ForeignKey(TbHistClassificacao, models.DO_NOTHING, db_column='tb_load_tbd_id_cl')
    tb_load_tbd_id_level = models.ForeignKey(TbCargoLevel, models.DO_NOTHING, db_column='tb_load_tbd_id_level')
    tb_load_tbd_id_disc = models.ForeignKey(TbAreas, models.DO_NOTHING, db_column='tb_load_tbd_id_disc')
    tb_load_tbd_id_tipo = models.ForeignKey('TbTipoCusto', models.DO_NOTHING, db_column='tb_load_tbd_id_tipo')
    tb_load_tbd_week = models.IntegerField()
    tb_load_tbd_year = models.IntegerField()
    tb_load_tbd_aloc = models.FloatField(blank=True, null=True)
    tb_load_tbd_obs = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_load_tbd_week'
        unique_together = (('tb_load_tbd_hist', 'tb_load_tbd_name', 'tb_load_tbd_week'),)


class TbLogHistogramas(models.Model):
    tb_log_id = models.AutoField(primary_key=True)
    tb_log_id_hist = models.ForeignKey(TbHistogramas, models.DO_NOTHING, db_column='tb_log_id_hist')
    tb_log_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_log_id_per')
    tb_log_status = models.CharField(max_length=15, blank=True, null=True)
    tb_log_date = models.DateTimeField(datetime.utcnow()-relativedelta(hours=3))

    class Meta:
        managed = False
        db_table = 'tb_log_histogramas'


class TbTipoCusto(models.Model):
    tb_tipo_id = models.AutoField(primary_key=True)
    tb_tipo_desc = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_tipo_custo'


class TbExcelView(models.Model):
    tb_ex_vw_id = models.AutoField(primary_key=True)
    tb_ex_vw_path = models.CharField(max_length=1024)
    tb_ex_vw_rev = models.IntegerField()
    tb_ex_vw_id_hist = models.ForeignKey('TbHistogramas', models.DO_NOTHING, db_column='tb_ex_vw_id_hist')
    tb_ex_vw_type_excel = models.CharField(max_length=4)

    class Meta:
        managed = False
        db_table = 'tb_excel_view'
        unique_together = (('tb_ex_vw_id_hist', 'tb_ex_vw_rev', 'tb_ex_vw_type_excel'),)