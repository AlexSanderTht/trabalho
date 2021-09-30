from django.db import models
from a1hub.models import TbServiceOrder
# Create your models here.


############################################################################################
# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models



class TbAcessorioCarga(models.Model):
    tb_ace_c_id = models.AutoField(primary_key=True)
    tb_ace_c_id_eq_ele = models.ForeignKey('TbEquipEletric', models.DO_NOTHING, db_column='tb_ace_c_id_eq_ele')
    tb_ace_c_rev = models.IntegerField(blank=True, null=True)
    tb_ace_c_id_acess_os = models.ForeignKey('TbAcessoriosOs', models.DO_NOTHING, db_column='tb_ace_c_id_acess_os')
    tb_ace_c_tensao = models.FloatField(blank=True, null=True)
    tb_ace_c_corrente = models.FloatField(blank=True, null=True)
    tb_ace_c_porencia_kw = models.FloatField(blank=True, null=True)
    tb_ace_c_porencia_kva = models.FloatField(blank=True, null=True)
    tb_ace_c_porencia_cv = models.FloatField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_acessorio_carga'
        unique_together = (('tb_ace_c_id_eq_ele', 'tb_ace_c_id_acess_os'),)

class TbAcessorios(models.Model):
    tb_acess_id = models.AutoField(primary_key=True)
    tb_acess_nome = models.CharField(unique=True, max_length=30)
    tb_acess_desc = models.CharField(max_length=100, blank=True, null=True)
    tb_acess_id_tc = models.ForeignKey('TbTipoCabo', models.DO_NOTHING, db_column='tb_acess_id_tc', blank=True, null=True)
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
    tb_carga_id_sub_area = models.ForeignKey('TbSubArea', models.DO_NOTHING, db_column='tb_carga_id_sub_area')
    tb_carga_id_stt = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_carga_id_stt')
    tb_carga_tipo = models.CharField(max_length=5)
    tb_carga_tag = models.CharField(max_length=100)
    tb_carga_desc_pt = models.TextField(blank=True, null=True)
    tb_carga_desc_en = models.TextField(blank=True, null=True)
    tb_carga_local_planta = models.CharField(max_length=50, blank=True, null=True)
    tb_carga_rev = models.IntegerField()
    tb_carga_potencia = models.FloatField(blank=True, null=True)
    tb_carga_tensao = models.FloatField(blank=True, null=True)
    tb_carga_corrente = models.FloatField(blank=True, null=True)
    tb_carga_fabricante = models.CharField(max_length=20, blank=True, null=True)
    tb_carga_grau_protecao = models.CharField(max_length=20, blank=True, null=True)
    tb_carga_fluxograma = models.CharField(max_length=50, blank=True, null=True)
    tb_carga_tag_cliente = models.CharField(max_length=50, blank=True, null=True)
    tb_carga_obs = models.CharField(max_length=50, blank=True, null=True)
    tb_carga_forma_construtiva = models.CharField(max_length=50, blank=True, null=True)


class TbCub(models.Model):
    tb_cub_id = models.AutoField(primary_key=True)
    tb_cub_id_eq_ele = models.ForeignKey('TbEquipEletric', models.DO_NOTHING, db_column='tb_cub_id_eq_ele')
    tb_cub_nome = models.CharField(max_length=30)
    objects: models.Manager()


    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_cub'
        unique_together = (('tb_cub_id_eq_ele', 'tb_cub_nome'),)


class TbEquipEletric(models.Model):
    tb_eq_ele_id = models.AutoField(primary_key=True)
    tb_eq_ele_id_sub_area = models.ForeignKey('TbSubArea', models.DO_NOTHING, db_column='tb_eq_ele_id_sub_area')
    tb_eq_ele_id_stt = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_eq_ele_id_stt')
    tb_eq_ele_tag = models.CharField(max_length=100)
    tb_eq_ele_tag_cliente = models.CharField(max_length=100, blank=True, null=True)
    tb_eq_ele_tipo = models.CharField(max_length=2)
    tb_eq_ele_desc_pt = models.TextField(blank=True, null=True)
    tb_eq_ele_desc_en = models.TextField(blank=True, null=True)
    tb_eq_ele_fluxograma = models.CharField(max_length=50, blank=True, null=True)
    tb_eq_ele_local_planta = models.CharField(max_length=50, blank=True, null=True)
    tb_eq_ele_potencia_kw = models.FloatField(blank=True, null=True)
    tb_eq_ele_potencia_kva = models.FloatField(blank=True, null=True)
    tb_eq_ele_potencia_cv = models.FloatField(blank=True, null=True)
    tb_eq_ele_tensao = models.FloatField(blank=True, null=True)
    tb_eq_ele_corrente = models.FloatField(blank=True, null=True)
    tb_eq_ele_fp = models.FloatField(blank=True, null=True)
    tb_eq_ele_rendimento = models.FloatField(blank=True, null=True)
    tb_eq_ele_forma_construtiva = models.CharField(max_length=50, blank=True, null=True)
    tb_eq_ele_fabricante = models.CharField(max_length=50, blank=True, null=True)
    tb_eq_ele_fornecedor = models.CharField(max_length=100, blank=True, null=True)
    tb_eq_ele_grau_protecao = models.CharField(max_length=50, blank=True, null=True)
    tb_eq_ele_obs = models.CharField(max_length=50, blank=True, null=True)
    tb_eq_ele_rev = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_equip_eletric'
        unique_together = (('tb_eq_ele_id_sub_area', 'tb_eq_ele_tag'),)

    def change_tipo(self, tipo):
        if tipo == self.tb_eq_ele_tipo:
            return False
        else:
            return True


class TbFuncaoGeral(models.Model):
    tb_fg_id = models.AutoField(primary_key=True)
    tb_fg_is_tc = models.ForeignKey('TbTipoCabo', models.DO_NOTHING, db_column='tb_fg_is_tc', blank=True, null=True)
    tb_fg_desc = models.CharField(max_length=100, blank=True, null=True)
    tb_fg_nome = models.CharField(unique=True, max_length=30)
    tb_fg_tipo = models.CharField(max_length=11)

    objects: models.Manager()

    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_funcao_geral'


class TbFuncaoOs(models.Model):
    tb_fos_id = models.AutoField(primary_key=True)
    tb_fos_id_fg = models.ForeignKey(TbFuncaoGeral, models.DO_NOTHING, db_column='tb_fos_id_fg')
    tb_fos_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_fos_id_os')

    objects: models.Manager()

    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_funcao_os'
        unique_together = (('tb_fos_id_os', 'tb_fos_id_fg'),)


class TbGav(models.Model):
    tb_gav_id = models.AutoField(primary_key=True)
    tb_gav_id_cub = models.ForeignKey(TbCub, models.DO_NOTHING, db_column='tb_gav_id_cub')
    tb_gav_nome = models.CharField(max_length=30, blank=True, null=True)

    objects: models.Manager()

    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_gav'
        unique_together = (('tb_gav_id_cub', 'tb_gav_nome'),)


class TbInfoMotor(models.Model):
    tb_info_motor_id = models.AutoField(primary_key=True)
    tb_info_motor_id_eq_ele = models.OneToOneField(TbEquipEletric, models.DO_NOTHING, db_column='tb_info_motor_id_eq_ele')
    tb_info_motor_id_carcaca = models.ForeignKey(TbCarcaca, models.DO_NOTHING, db_column='tb_info_motor_id_carcaca', blank=True, null=True)
    tb_info_motor_id_tp = models.ForeignKey('TbTipoPartida', models.DO_NOTHING, db_column='tb_info_motor_id_tp', blank=True, null=True)
    tb_info_motor_npolos = models.IntegerField(blank=True, null=True)
    tb_info_motor_rotacao = models.IntegerField(blank=True, null=True)
    tb_info_motor_ip_in = models.CharField(max_length=30, blank=True, null=True)
    tb_info_motor_tipo_rotor = models.CharField(max_length=30, blank=True, null=True)
    tb_info_motor_tipo_motor = models.CharField(max_length=30, blank=True, null=True)
    objects: models.Manager()

    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_info_motor'


class TbIoTrafo(models.Model):
    tb_io_trf_id = models.AutoField(primary_key=True)
    tb_io_trf_id_eq_ele = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_io_trf_id_eq_ele')
    tb_io_trf_tensao = models.FloatField()
    tb_io_trf_tipo = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_io_trafo'
        unique_together = (('tb_io_trf_id_eq_ele', 'tb_io_trf_tensao', 'tb_io_trf_tipo'),)



class TbNetlist(models.Model):
    tb_net_id = models.AutoField(primary_key=True)
    tb_net_id_orig_io_trf = models.ForeignKey(TbIoTrafo, models.DO_NOTHING, db_column='tb_net_id_orig_io_trf', blank=True, null=True, related_name='trafo_orig')
    tb_net_id_orig_eq_ele = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_net_id_orig_eq_ele', related_name='equip_orig')
    tb_net_id_orig_gav = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_net_id_orig_gav', blank=True, null=True, related_name='gav_orig')
    tb_net_id_orig_ace_c = models.ForeignKey(TbAcessorioCarga, models.DO_NOTHING, db_column='tb_net_id_orig_ace_c', blank=True, null=True)
    tb_net_id_orig_sinal_c = models.ForeignKey('TbSinalCarga', models.DO_NOTHING, db_column='tb_net_id_orig_sinal_c', blank=True, null=True)
    tb_net_id_dest_io_trf = models.ForeignKey(TbIoTrafo, models.DO_NOTHING, db_column='tb_net_id_dest_io_trf', blank=True, null=True, related_name='trafo_dest')
    tb_net_id_dest_eq_ele = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_net_id_dest_eq_ele', related_name='equip_dest')
    tb_net_id_dest_gav = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_net_id_dest_gav', blank=True, null=True, related_name='gav_dest')
    tb_net_id_fos = models.ForeignKey(TbFuncaoOs, models.DO_NOTHING, db_column='tb_net_id_fos')
    tb_net_tensao = models.FloatField(blank=True, null=True)
    tb_net_corrente = models.FloatField(blank=True, null=True)
    tb_net_porencia_kw = models.FloatField(blank=True, null=True)
    tb_net_porencia_kva = models.FloatField(blank=True, null=True)
    tb_net_porencia_cv = models.FloatField(blank=True, null=True)
    tb_net_desc_pt = models.TextField(blank=True, null=True)
    tb_net_desc_en = models.TextField(blank=True, null=True)
    tb_net_tipo = models.CharField(max_length=2)
    tb_net_fp = models.FloatField(blank=True, null=True)
    objects: models.Manager()
    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_netlist'
        unique_together = (('tb_net_id_orig_eq_ele', 'tb_net_id_dest_eq_ele', 'tb_net_id_fos'),)


class TbOsProjeto(models.Model):
    tb_os_p_id = models.AutoField(primary_key=True)
    tb_os_p_id_os = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_os_p_id_os', blank=True, null=True)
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

class TbSinais(models.Model):
    tb_sinais_id = models.AutoField(primary_key=True)
    tb_sinais_desc = models.CharField(max_length=100)
    tb_sinais_nome = models.CharField(unique=True, max_length=10)
    tb_sinais_id_tc = models.ForeignKey('TbTipoCabo', models.DO_NOTHING, db_column='tb_sinais_id_tc', blank=True, null=True)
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


class TbSinalCarga(models.Model):
    tb_sinal_c_id = models.AutoField(primary_key=True)
    tb_sinal_c_id_eq_ele = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_sinal_c_id_eq_ele')
    tb_sinal_c_rev = models.IntegerField(blank=True, null=True)
    tb_sinal_c_id_sos = models.ForeignKey(TbSinaisOs, models.DO_NOTHING, db_column='tb_sinal_c_id_sos')

    objects: models.Manager()
    class Meta:

        app_label = 'eletrica'
        managed = False
        db_table = 'tb_sinal_carga'
        unique_together = (('tb_sinal_c_id_eq_ele', 'tb_sinal_c_id_sos'),)


class TbStatus(models.Model):
    tb_stt_id = models.AutoField(primary_key=True)
    tb_stt_desc = models.CharField(max_length=100)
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
    tb_tc_nome = models.CharField(unique=True, max_length=5)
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
    tb_tp_tipo = models.CharField(max_length=12, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_tipo_partida'


class TbTrafo(models.Model):
    tb_trf_id = models.AutoField(primary_key=True)
    tb_trf_id_sub_area = models.ForeignKey(TbSubArea, models.DO_NOTHING, db_column='tb_trf_id_sub_area')
    tb_trf_id_stt = models.ForeignKey(TbStatus, models.DO_NOTHING, db_column='tb_trf_id_stt')
    tb_trf_tag = models.CharField(max_length=100)
    tb_trf_desc_pt = models.TextField(blank=True, null=True)
    tb_trf_desc_en = models.TextField(blank=True, null=True)
    tb_trf_fabricante = models.CharField(max_length=30, blank=True, null=True)
    tb_trf_local_planta = models.CharField(max_length=50, blank=True, null=True)
    tb_trf_rev = models.IntegerField()
    tb_trf_potencia = models.FloatField(blank=True, null=True)
    tb_trf_grau_protecao = models.CharField(max_length=5, blank=True, null=True)
    tb_trf_fluxograma = models.CharField(max_length=50, blank=True, null=True)
    tb_trf_tag_cliente = models.CharField(max_length=50, blank=True, null=True)
    tb_trf_obs = models.TextField(blank=True, null=True)
    tb_trf_forma_construtiva = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        app_label = 'eletrica'
        managed = False
        db_table = 'tb_trafo'
        unique_together = (('tb_trf_id_sub_area', 'tb_trf_tag'),)

