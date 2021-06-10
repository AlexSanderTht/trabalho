from django.db import models
from a1hub.models import TbServiceOrder
# Create your models here.

class TbAcessorios(models.Model):
    tb_acess_id = models.AutoField(primary_key=True)
    tb_acess_nome = models.CharField(unique=True, max_length=20, blank=True, null=True)
    tb_acess_desc = models.CharField(max_length=100, blank=True, null=True)
    tb_acess_tensao = models.CharField(max_length=5, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_acessorios'


class TbAcessoriosOs(models.Model):
    tb_acess_os_id = models.AutoField(primary_key=True)
    tb_acess_os_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_acess_os_id_os_p')
    tb_acess_os_id_acess = models.ForeignKey(TbAcessorios, models.DO_NOTHING, db_column='tb_acess_os_id_acess')
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_acessorios_os'
        unique_together = (('tb_acess_os_id_os_p', 'tb_acess_os_id_acess'),)


class TbAlimentador(models.Model):
    tb_ali_id = models.AutoField(primary_key=True)
    tb_ali_id_sub_area = models.ForeignKey('TbSubArea', models.DO_NOTHING, db_column='tb_ali_id_sub_area')
    tb_ali_id_fos = models.ForeignKey('TbFuncaoOs', models.DO_NOTHING, db_column='tb_ali_id_fos', blank=True, null=True)
    tb_ali_id_stt = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_ali_id_stt', blank=True, null=True)
    tb_ali_tipo = models.CharField(max_length=6, blank=True, null=True)
    tb_ali_nome = models.CharField(max_length=10)
    tb_ali_desc = models.CharField(max_length=100)
    tb_ali_fabricante = models.CharField(max_length=30)
    tb_ali_local_planta = models.CharField(max_length=50, blank=True, null=True)
    tb_ali_rev = models.CharField(max_length=5)
    tb_ali_potencia = models.FloatField()
    tb_ali_corrente = models.FloatField()
    tb_ali_tensao = models.FloatField()
    tb_ali_grau_protecao = models.CharField(max_length=5)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_alimentador'
        unique_together = (('tb_ali_id_sub_area', 'tb_ali_nome', 'tb_ali_tipo', 'tb_ali_potencia', 'tb_ali_corrente', 'tb_ali_tensao'),)


class TbArea(models.Model):
    tb_area_id = models.AutoField(primary_key=True)
    tb_area_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_area_id_os_p')
    tb_area_desc = models.CharField(max_length=100)
    tb_area_nome = models.CharField(max_length=10)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_area'
        unique_together = (('tb_area_id_os_p', 'tb_area_nome'),)


class TbCarcaca(models.Model):
    tb_carcaca_id = models.AutoField(primary_key=True)
    tb_carcaca_desc_bsp = models.CharField(max_length=100)
    tb_carcaca_desc_metrica = models.CharField(max_length=100)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_carcaca'
        unique_together = (('tb_carcaca_desc_bsp', 'tb_carcaca_desc_metrica'),)


class TbCarga(models.Model):
    tb_carga_id = models.AutoField(primary_key=True)
    tb_carga_id_fos = models.ForeignKey('TbFuncaoOs', models.DO_NOTHING, db_column='tb_carga_id_fos', blank=True, null=True)
    tb_carga_id_sub_area = models.ForeignKey('TbSubArea', models.DO_NOTHING, db_column='tb_carga_id_sub_area')
    tb_carga_id_stt = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_carga_id_stt', blank=True, null=True)
    tb_carga_potencia = models.FloatField()
    tb_carga_tensao = models.FloatField()
    tb_carga_corrente = models.FloatField()
    tb_carga_nome = models.CharField(max_length=10)
    tb_carga_fabricante = models.CharField(max_length=20)
    tb_carga_rev = models.CharField(max_length=5)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_carga'
        unique_together = (('tb_carga_id_sub_area', 'tb_carga_nome', 'tb_carga_potencia', 'tb_carga_tensao', 'tb_carga_corrente'),)


class TbCargaAuxiliar(models.Model):
    tb_ca_id = models.AutoField(primary_key=True)
    tb_ca_id_carga = models.ForeignKey(TbCarga, models.DO_NOTHING, db_column='tb_ca_id_carga')
    tb_ca_desc = models.CharField(max_length=100)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_carga_auxiliar'
        unique_together = (('tb_ca_id_carga', 'tb_ca_desc'),)


class TbCub(models.Model):
    tb_cub_id = models.AutoField(primary_key=True)
    tb_cub_id_ali = models.ForeignKey(TbAlimentador, models.DO_NOTHING, db_column='tb_cub_id_ali')
    tb_cub_nome = models.CharField(max_length=10)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_cub'
        unique_together = (('tb_cub_id_ali', 'tb_cub_nome'),)


class TbFuncaoGeral(models.Model):
    tb_fg_id = models.AutoField(primary_key=True)
    tb_fg_desc = models.CharField(max_length=100)
    tb_fg_nome = models.CharField(unique=True, max_length=10)
    tb_fg_is_tc = models.ForeignKey('TbTipoCabo', models.DO_NOTHING, db_column='tb_fg_is_tc', blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_funcao_geral'


class TbFuncaoOs(models.Model):
    tb_fos_id = models.AutoField(primary_key=True)
    tb_fos_id_fg = models.ForeignKey(TbFuncaoGeral, models.DO_NOTHING, db_column='tb_fos_id_fg')
    tb_fos_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_fos_id_os')
    tb_fos_nome = models.CharField(max_length=10, blank=True, null=True)
    tb_fos_desc = models.CharField(max_length=100, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_funcao_os'
        unique_together = (('tb_fos_nome', 'tb_fos_id_os', 'tb_fos_id_fg'),)


class TbGav(models.Model):
    tb_gav_id = models.AutoField(primary_key=True)
    tb_gav_id_cub = models.ForeignKey(TbCub, models.DO_NOTHING, db_column='tb_gav_id_cub')
    tb_gav_nome = models.CharField(max_length=10, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_gav'
        unique_together = (('tb_gav_id_cub', 'tb_gav_nome'),)


class TbMotor(models.Model):
    tb_motor_id = models.AutoField(primary_key=True)
    tb_motor_id_carga = models.OneToOneField(TbCarga, models.DO_NOTHING, db_column='tb_motor_id_carga')
    tb_motor_id_carcaca = models.ForeignKey(TbCarcaca, models.DO_NOTHING, db_column='tb_motor_id_carcaca')
    tb_motor_id_stt = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_motor_id_stt', blank=True, null=True)
    tb_motor_id_tp = models.ForeignKey('TbTipoPartida', models.DO_NOTHING, db_column='tb_motor_id_tp', blank=True, null=True)
    tb_motor_npolos = models.IntegerField()
    tb_motor_rotacao = models.IntegerField()
    tb_motor_partida = models.CharField(max_length=20, blank=True, null=True)
    tb_motor_ip = models.CharField(max_length=10)
    tb_motor_tipo_rotor = models.CharField(max_length=10)
    tb_motor_construcao = models.CharField(max_length=10)
    tb_motor_obs = models.CharField(max_length=100, blank=True, null=True)
    tb_motor_numero = models.CharField(max_length=20, blank=True, null=True)
    tb_motor_desc_pt = models.CharField(max_length=100, blank=True, null=True)
    tb_motor_desc_en = models.CharField(max_length=100, blank=True, null=True)
    tb_motor_flux_n = models.CharField(max_length=50, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_motor'


class TbOsProjeto(models.Model):
    tb_os_p_id = models.AutoField(primary_key=True)
    tb_os_p_id_os = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, blank=True, null=True, db_column='tb_os_p_id_os')
    tb_os_p_num = models.IntegerField(unique=True)
    tb_os_p_desc = models.CharField(max_length=100)
    tb_os_p_projeto = models.CharField(max_length=100)
    tb_os_p_cliente = models.CharField(max_length=100)
    tb_os_p_uni_fabril = models.CharField(max_length=100, blank=True, null=True)
    tb_os_p_path = models.CharField(max_length=1024)
    tb_os_p_caracter_tag = models.CharField(max_length=5, blank=True, null=True)
    tb_os_p_cod_cliente = models.CharField(max_length=5, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_os_projeto'


class TbRelAlimentador(models.Model):
    tb_rela_id = models.AutoField(primary_key=True)
    tb_rela_id_ali = models.ForeignKey(TbAlimentador, models.DO_NOTHING, db_column='tb_rela_id_ali')
    tb_rela_id_gav = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_rela_id_gav')
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_rel_alimentador'
        unique_together = (('tb_rela_id_ali', 'tb_rela_id_gav'),)


class TbRelCarga(models.Model):
    tb_relc_id = models.AutoField(primary_key=True)
    tb_relc_id_carga = models.ForeignKey(TbCarga, models.DO_NOTHING, db_column='tb_relc_id_carga')
    tb_relc_id_gav = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_relc_id_gav')
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_rel_carga'
        unique_together = (('tb_relc_id_carga', 'tb_relc_id_gav'),)


class TbRelCargaAcess(models.Model):
    tb_rca_id = models.AutoField(primary_key=True)
    tb_rca_id_acess_os = models.ForeignKey(TbAcessoriosOs, models.DO_NOTHING, db_column='tb_rca_id_acess_os')
    tb_rca_id_motor = models.ForeignKey(TbMotor, models.DO_NOTHING, db_column='tb_rca_id_motor')
    tb_rca_id_gav_destino = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_rca_id_gav_destino')
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_rel_carga_acess'
        unique_together = (('tb_rca_id_motor', 'tb_rca_id_acess_os', 'tb_rca_id_gav_destino'),)


class TbRelCargaSinais(models.Model):
    tb_rcs_id = models.AutoField(primary_key=True)
    tb_rcs_id_sos = models.ForeignKey('TbSinaisOs', models.DO_NOTHING, db_column='tb_rcs_id_sos')
    tb_rcs_id_ca = models.ForeignKey(TbCargaAuxiliar, models.DO_NOTHING, db_column='tb_rcs_id_ca')
    tb_rcs_id_gav_destino = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_rcs_id_gav_destino')
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_rel_carga_sinais'
        unique_together = (('tb_rcs_id_sos', 'tb_rcs_id_ca', 'tb_rcs_id_gav_destino'),)


class TbSinais(models.Model):
    tb_sinais_id = models.AutoField(primary_key=True)
    tb_sinais_desc = models.CharField(max_length=100)
    tb_sinais_nome = models.CharField(unique=True, max_length=10)
    tb_sinais_tensao = models.CharField(max_length=10)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_sinais'


class TbSinaisOs(models.Model):
    tb_sos_id = models.AutoField(primary_key=True)
    tb_sos_id_sinais = models.ForeignKey(TbSinais, models.DO_NOTHING, db_column='tb_sos_id_sinais')
    tb_sos_id_os_p = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_sos_id_os_p')
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_sinais_os'
        unique_together = (('tb_sos_id_sinais', 'tb_sos_id_os_p'),)


class TbStatus(models.Model):
    tb_stt_id = models.AutoField(primary_key=True)
    tb_stt_desc_pt = models.CharField(max_length=100)
    tb_stt_desc_en = models.CharField(max_length=100)
    tb_stt_nome = models.CharField(unique=True, max_length=100)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_status'


class TbSubArea(models.Model):
    tb_sub_area_id = models.AutoField(primary_key=True)
    tb_sub_area_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_sub_area_id_area')
    tb_sub_area_desc = models.CharField(max_length=100)
    tb_sub_area_nome = models.CharField(max_length=10)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_sub_area'
        unique_together = (('tb_sub_area_id_area', 'tb_sub_area_nome'),)


class TbTipoCabo(models.Model):
    tb_tc_id = models.AutoField(primary_key=True)
    tb_tc_nome = models.CharField(unique=True, max_length=5, blank=True, null=True)
    tb_tc_desc = models.CharField(max_length=200, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_tipo_cabo'


class TbTipoPartida(models.Model):
    tb_tp_id = models.AutoField(primary_key=True)
    tb_tp_nome = models.CharField(unique=True, max_length=50)
    tb_tp_desc = models.CharField(max_length=200)
    objects: models.Manager()
    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_tipo_partida'