from django.db import models
from a1hub.models import TbServiceOrder


class TbTurbinas(models.Model):
    tb_turb_id = models.AutoField(primary_key=True)
    tb_turb_id_os = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_area_id_os_p')
    tb_turb_name = models.CharField(max_length=100)
    tb_turb_firmware = models.CharField(max_length=40)
    tb_turb_application = models.CharField(max_length=10)
    tb_turb_data = models.DateField(null=False)
    tb_turb_appver = models.CharField(max_length=10)
    tb_turb_sernum = models.CharField(max_length=10)
    tb_turb_filename = models.CharField(max_length=250)
    tb_turb_idCliente = models.IntegerField(null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'energia'
        managed = False
        db_table = 'tb_turbinas'  # Nome da tabela no banco de dados, alterar conforme o que for criado em devel
        unique_together = (('tb_turb_id_os', 'tb_turb_name', 'tb_turb_sernum'),)


class TbGeradorLog(models.Model):
    tb_ge_log_id = models.AutoField(primary_key=True)  # Chave estrangeira da tabela
    tb_ge_log_reason = models.CharField(max_length=100, null=False)  # Razão do log
    tb_ge_log_data = models.DateField(null=False)
    tb_ge_log_time = models.TimeField(null=False)
    tb_ge_log_pkw = models.CharField(max_length=100, null=False)
    tb_ge_log_qkvar = models.CharField(null=True)
    tb_ge_log_fp = models.IntegerField(null=True)
    tb_ge_log_preq = models.IntegerField(ull=True)
    tb_ge_log_carga = models.IntegerField(null=True)
    tb_ge_log_gfreq = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_vg1 = models.IntegerField(null=True)
    tb_ge_log_vg2 = models.IntegerField(null=True)
    tb_ge_log_vg3 = models.IntegerField(null=True)
    tb_ge_log_vg12 = models.IntegerField(null=True)
    tb_ge_log_vg23 = models.IntegerField(null=True)
    tb_ge_log_vg31 = models.IntegerField(null=True)
    tb_ge_log_ig1 = models.IntegerField(null=True)
    tb_ge_log_ig2 = models.IntegerField(null=True)
    tb_ge_log_ig3 = models.IntegerField(null=True)
    tb_ge_log_rfreq = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_vr1 = models.IntegerField(null=True)
    tb_ge_log_vr2 = models.IntegerField(null=True)
    tb_ge_log_vr3 = models.IntegerField(null=True)
    tb_ge_log_vr12 = models.IntegerField(null=True)
    tb_ge_log_vr23 = models.IntegerField(null=True)
    tb_ge_log_vr31 = models.IntegerField(null=True)
    tb_ge_log_SRO = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_VRO = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_BIN = models.BooleanField(null=True)
    tb_ge_log_BOUT = models.BooleanField(null=True)
    tb_ge_log_modo = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_str1 = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_str2 = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_str3 = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_str4 = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_sdla = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_faseR = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_faseS = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_faseT = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_stmdt = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_stmtt = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_sthea = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_sphea = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_stmdg = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_stmtg = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_vibrac = models.DecimalField(null=True, decimal_places=2, max_digits=4)
    tb_ge_log_hoper = models.IntegerField(null=True)
    tb_ge_log_kwh = models.IntegerField(null=True)
    tb_ge_log_part = models.IntegerField(null=True)
    tb_ge_log_serialturbina = models.CharField(max_length=50, null=False)
    objects: models.Manager()

    class Meta:
        app_label = 'energia'
        managed = False
        db_table = 'tb_gerador_log'  # Nome da tabela no banco de dados, alterar conforme o que for criado em devel
        unique_together = (('tb_ge_log_reason', 'tb_ge_log_data', 'tb_ge_log_time'),)
