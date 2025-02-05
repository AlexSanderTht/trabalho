from django.db import models

# Create your models here.

class TbAtributosComos(models.Model):
    tb_atr_id = models.AutoField(primary_key=True)
    tb_atr_projeto = models.CharField(max_length=100, blank=True, null=True)
    tb_atr_area = models.CharField(max_length=100, blank=True, null=True)
    tb_atr_owner_device = models.CharField(max_length=100)
    tb_atr_id_owner = models.CharField(max_length=100, blank=True, null=True)
    tb_atr_id_comos = models.CharField(unique=True, max_length=100, blank=True, null=True)
    tb_atr_id_a1pro = models.CharField(max_length=100, blank=True, null=True)
    tb_atr_id_name = models.CharField(max_length=100)
    tb_atr_id_descricao = models.CharField(max_length=200, blank=True, null=True)
    tb_atr_id_valor_min = models.CharField(max_length=100, blank=True, null=True)
    tb_atr_id_valor_nominal = models.CharField(max_length=100, blank=True, null=True)
    tb_atr_id_valor_max = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_atributos_comos'



class TbDevicesComos(models.Model):
    tb_dvc_id = models.AutoField(primary_key=True)
    tb_dvc_projeto = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_area = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_owner = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_comos = models.CharField(unique=True, max_length=100)
    tb_dvc_id_a1pro = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_name = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_tag = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_descricao = models.CharField(max_length=200, blank=True, null=True)
    tb_dvc_id_basesystem_fullname = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_valor_min = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_valor_nominal = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_valor_max = models.CharField(max_length=100, blank=True, null=True)
    tb_dvc_id_valor_classe = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_devices_comos'


class TbDevicesA1Pro(models.Model):
    tb_dva_id = models.AutoField(primary_key=True)
    tb_dva_projeto = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_area = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_owner = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_comos = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_a1pro = models.IntegerField(blank=True, null=True)
    tb_dva_id_name = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_tag = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_descricao = models.CharField(max_length=200, blank=True, null=True)
    tb_dva_id_basesystem_fullname = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_valor_min = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_valor_nominal = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_valor_max = models.CharField(max_length=100, blank=True, null=True)
    tb_dva_id_valor_classe = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_devices_a1pro'


class TbAtributosA1Pro(models.Model):
    tb_atra_id = models.AutoField(primary_key=True)
    tb_atra_projeto = models.CharField(max_length=100, blank=True, null=True)
    tb_atra_area = models.CharField(max_length=100, blank=True, null=True)
    tb_atra_owner_device = models.CharField(max_length=100)
    tb_atra_id_owner = models.CharField(max_length=100, blank=True, null=True)
    tb_atra_id_comos = models.CharField(unique=True, max_length=100, blank=True, null=True)
    tb_atra_id_a1pro = models.ForeignKey('TbDevicesA1Pro', models.DO_NOTHING, db_column='tb_atra_id_a1pro', blank=True, null=True)
    tb_atra_id_name = models.CharField(max_length=100, blank=True, null=True)
    tb_atra_id_descricao = models.CharField(max_length=200, blank=True, null=True)
    tb_atra_id_valor_min = models.CharField(max_length=10, blank=True, null=True)
    tb_atra_id_valor_nominal = models.CharField(max_length=10, blank=True, null=True)
    tb_atra_id_valor_max = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_atributos_a1pro'