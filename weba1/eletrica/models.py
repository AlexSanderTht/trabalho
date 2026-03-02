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

# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models

from a1hub.models import TbPerson


class TbAcessorios(models.Model):
    tb_acess_id = models.AutoField(primary_key=True)
    tb_acess_nome = models.CharField(unique=True, max_length=30)
    tb_acess_desc = models.CharField(max_length=100, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_acessorios'


class TbTipoAlimentacao(models.Model):
    tb_tali_id = models.AutoField(primary_key=True)
    tb_tali_nome = models.CharField(unique=True, max_length=50)
    tb_tali_desc = models.CharField(max_length=400, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_tipo_alimentacao'


class TbAcessoriosOs(models.Model):
    tb_acess_os_id = models.AutoField(primary_key=True)
    tb_acess_os_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_acess_os_id_os_p')
    tb_acess_os_id_acess = models.ForeignKey(TbAcessorios, models.DO_NOTHING, db_column='tb_acess_os_id_acess')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_acessorios_os'
        unique_together = (('tb_acess_os_id_os_p', 'tb_acess_os_id_acess'),)


class TbAlimentacaoAux(models.Model):
    tb_ali_aux_id = models.AutoField(primary_key=True)
    tb_ali_aux_id_eq_ele = models.ForeignKey('TbEquipEletric', models.DO_NOTHING, db_column='tb_ali_aux_id_eq_ele')
    tb_ali_aux_id_tali = models.ForeignKey(TbTipoAlimentacao, models.DO_NOTHING, db_column='tb_ali_aux_id_tali')
    tb_ali_aux_potencia_kw = models.FloatField(blank=True, null=True)
    tb_ali_aux_potencia_kva = models.FloatField(blank=True, null=True)
    tb_ali_aux_potencia_cv = models.FloatField(blank=True, null=True)
    tb_ali_aux_tensao = models.FloatField(blank=True, null=True)
    tb_ali_aux_corrente = models.FloatField(blank=True, null=True)
    tb_ali_aux_fp = models.FloatField(blank=True, null=True)
    tb_ali_aux_desc = models.TextField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_alimentacao_aux'
        unique_together = (('tb_ali_aux_id_eq_ele', 'tb_ali_aux_id_tali'),)


class TbArea(models.Model):
    tb_area_id = models.AutoField(primary_key=True)
    tb_area_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_area_id_os_p')
    tb_area_desc = models.CharField(max_length=100)
    tb_area_nome = models.CharField(max_length=10)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_area'
        unique_together = (('tb_area_id_os_p', 'tb_area_nome'),)


class TbClasseIsol(models.Model):
    tb_ci_id = models.AutoField(primary_key=True)
    tb_ci_type = models.CharField(max_length=6)
    tb_ci_id_list = models.ForeignKey('TbListClasseIsol', models.DO_NOTHING, db_column='tb_ci_id_list')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_classe_isol'
        unique_together = (('tb_ci_type', 'tb_ci_id_list'),)


class TbClasseIsolIsol(models.Model):
    tb_ci_iso_id = models.AutoField(primary_key=True)
    tb_ci_iso_id_ci = models.ForeignKey(TbClasseIsol, models.DO_NOTHING, db_column='tb_ci_iso_id_ci')
    tb_ci_iso_id_iso = models.ForeignKey('TbIsol', models.DO_NOTHING, db_column='tb_ci_iso_id_iso')
    tb_ci_iso_id_fos = models.ForeignKey('TbFuncaoOs', models.DO_NOTHING, db_column='tb_ci_iso_id_fos')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_classe_isol_isol'
        unique_together = (('tb_ci_iso_id_ci', 'tb_ci_iso_id_iso', 'tb_ci_iso_id_fos'),)


class TbControlUsers(models.Model):
    tb_control_id = models.AutoField(primary_key=True)
    tb_control_id_person = models.IntegerField()
    tb_control_id_hierarchy = models.ForeignKey('TbLevelHierarchy', models.DO_NOTHING, db_column='tb_control_id_hierarchy')
    tb_control_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_control_id_os')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_control_users'
        unique_together = (('tb_control_id_person', 'tb_control_id_os'),)


class TbCub(models.Model):
    tb_cub_id = models.AutoField(primary_key=True)
    tb_cub_id_eq_ele = models.ForeignKey('TbEquipEletric', models.DO_NOTHING, db_column='tb_cub_id_eq_ele')
    tb_cub_nome = models.CharField(max_length=30)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_cub'
        unique_together = (('tb_cub_id_eq_ele', 'tb_cub_nome'),)

class TbDiametroExternoForca(models.Model):
    tb_diam_fc_id = models.AutoField(primary_key=True)
    tb_diam_fc_formacao = models.CharField(max_length=15)
    tb_diam_fc_secao = models.CharField(max_length=15)
    tb_diam_fc_fabricante = models.CharField(max_length=55)
    tb_diam_fc_tamanho_externo = models.CharField(max_length=15)

    class Meta:
        managed = False
        db_table = 'tb_diametro_externo_forca'
        unique_together = (('tb_diam_fc_formacao', 'tb_diam_fc_secao', 'tb_diam_fc_fabricante'),)


class TbEquipEletric(models.Model):
    tb_eq_ele_id = models.AutoField(primary_key=True)
    tb_eq_ele_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_eq_ele_id_os_p')
    tb_eq_ele_id_stt = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_eq_ele_id_stt', blank=True, null=True)
    tb_eq_ele_tag = models.CharField(max_length=100)
    tb_eq_ele_tag_cliente = models.CharField(max_length=100, blank=True, null=True)
    tb_eq_ele_tipo = models.CharField(max_length=3)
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
    tb_eq_ele_gerar_cabo = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_equip_eletric'
        unique_together = (('tb_eq_ele_id_os_p', 'tb_eq_ele_tag'),)

    def __str__(self):
        return 'tag:'+str(self.tb_eq_ele_tag)+'    tipo:'+str(self.tb_eq_ele_tipo)

    def change_tipo(self, tipo):
        if tipo == self.tb_eq_ele_tipo:
            return False
        else:
            return True


class TbEquipSubArea(models.Model):
    tb_eq_sub_area_id = models.AutoField(primary_key=True)
    tb_eq_sub_area_tag = models.CharField(max_length=100)
    tb_eq_sub_area_id_sub_area = models.ForeignKey('TbSubArea', models.DO_NOTHING, db_column='tb_eq_sub_area_id_sub_area')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_equip_sub_area'
        unique_together = (('tb_eq_sub_area_tag', 'tb_eq_sub_area_id_sub_area'),)


class TbFinalidade(models.Model):
    tb_fdd_id = models.AutoField(primary_key=True)
    tb_fdd_desc = models.CharField(unique=True, max_length=50)
    tb_fdd_nome = models.CharField(unique=True, max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_finalidade'


class TbFormacao(models.Model):
    tb_form_id = models.AutoField(primary_key=True)
    tb_form_tipo = models.CharField(max_length=20)
    tb_form_desc = models.CharField(max_length=15)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_formacao'


class TbFormacaoCabo(models.Model):
    tb_formacao_id = models.AutoField(primary_key=True)
    tb_formacao_id_fos = models.OneToOneField('TbFuncaoOs', models.DO_NOTHING, db_column='tb_formacao_id_fos')
    tb_formacao_n_or_t = models.CharField(max_length=10)
    tb_formacao_selected_bt = models.CharField(max_length=8, blank=True, null=True)
    tb_formacao_pot_bt = models.FloatField(blank=True, null=True)
    tb_formacao_sec_bt = models.FloatField(blank=True, null=True)
    tb_formacao_selected_mt = models.CharField(max_length=8, blank=True, null=True)
    tb_formacao_pot_mt = models.FloatField(blank=True, null=True)
    tb_formacao_sec_mt = models.FloatField(blank=True, null=True)
    tb_formacao_cab_impares = models.CharField(max_length=3)
    tb_formacao_cab_pares = models.CharField(max_length=3)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_formacao_cabo'


class TbFuncaoGeral(models.Model):
    tb_fg_id = models.AutoField(primary_key=True)
    tb_fg_desc = models.CharField(max_length=100, blank=True, null=True)
    tb_fg_nome = models.CharField(unique=True, max_length=30)
    tb_fg_tipo = models.CharField(max_length=11)
    tb_fg_tensao = models.FloatField()
    tb_fg_id_tc = models.ForeignKey('TbTipoCaboFuncao', models.DO_NOTHING, db_column='tb_fg_id_tc')
    objects: models.Manager()
    class Meta:
        managed = False
        db_table = 'tb_funcao_geral'


class TbTipoCaboFuncao(models.Model):
    tb_tc_f_id = models.AutoField(primary_key=True)
    tb_tc_f_nome = models.CharField(max_length=200)
    tb_tc_f_sigla = models.CharField(unique=True, max_length=5)

    class Meta:
        managed = False
        db_table = 'tb_tipo_cabo_funcao'


class TbFuncaoOs(models.Model):
    tb_fos_id = models.AutoField(primary_key=True)
    tb_fos_id_fg = models.ForeignKey(TbFuncaoGeral, models.DO_NOTHING, db_column='tb_fos_id_fg')
    tb_fos_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_fos_id_os')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_funcao_os'
        unique_together = (('tb_fos_id_os', 'tb_fos_id_fg'),)


class TbGav(models.Model):
    tb_gav_id = models.AutoField(primary_key=True)
    tb_gav_id_cub = models.ForeignKey(TbCub, models.DO_NOTHING, db_column='tb_gav_id_cub')
    tb_gav_nome = models.CharField(max_length=30, blank=True, null=True)
    tb_gav_reserve = models.IntegerField(default=0)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_gav'
        unique_together = (('tb_gav_id_cub', 'tb_gav_nome'),)


class TbInfoMotor(models.Model):
    tb_info_motor_id = models.AutoField(primary_key=True)
    tb_info_motor_id_eq_ele = models.OneToOneField(TbEquipEletric, models.DO_NOTHING, db_column='tb_info_motor_id_eq_ele')
    tb_info_motor_id_tp = models.ForeignKey('TbTipoPartida', models.DO_NOTHING, db_column='tb_info_motor_id_tp', blank=True, null=True)
    tb_info_motor_npolos = models.IntegerField(blank=True, null=True)
    tb_info_motor_rotacao = models.IntegerField(blank=True, null=True)
    tb_info_motor_fp_partida = models.FloatField(blank=True, null=True)
    tb_info_motor_ip_in = models.CharField(max_length=30, blank=True, null=True)
    tb_info_motor_tipo_rotor = models.CharField(max_length=30, blank=True, null=True)
    tb_info_motor_tipo_motor = models.CharField(max_length=30, blank=True, null=True)
    tb_info_motor_carcaca = models.CharField(max_length=100, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_info_motor'


class TbIoTrafo(models.Model):
    tb_io_trf_id = models.AutoField(primary_key=True)
    tb_io_trf_id_eq_ele = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_io_trf_id_eq_ele')
    tb_io_trf_tensao = models.FloatField()
    tb_io_trf_tipo = models.CharField(max_length=3)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_io_trafo'
        unique_together = (('tb_io_trf_id_eq_ele', 'tb_io_trf_tensao', 'tb_io_trf_tipo'),)


class TbIsol(models.Model):
    tb_isol_id = models.AutoField(primary_key=True)
    tb_isol_material = models.CharField(unique=True, max_length=30)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_isol'


class TbLevelHierarchy(models.Model):
    tb_lh_id = models.AutoField(primary_key=True)
    tb_lh_type_user = models.CharField(unique=True, max_length=70)
    tb_lh_func_hierarchy = models.CharField(max_length=80)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_level_hierarchy'


class TbLigacao(models.Model):
    tb_lig_id = models.AutoField(primary_key=True)
    tb_lig_id_orig_eq_ele = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_lig_id_orig_eq_ele', related_name='orig_eq_ele')
    tb_lig_id_dest_eq_ele = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_lig_id_dest_eq_ele', related_name='dest_eq_ele')
    tb_lig_id_orig_gav = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_lig_id_orig_gav', blank=True, null=True, related_name='orig_gav')
    tb_lig_id_dest_gav = models.ForeignKey(TbGav, models.DO_NOTHING, db_column='tb_lig_id_dest_gav', blank=True, null=True, related_name='dest_gav')
    tb_lig_id_acess_os = models.ForeignKey(TbAcessoriosOs, models.DO_NOTHING, db_column='tb_lig_id_acess_os', blank=True, null=True)
    tb_lig_id_sos = models.ForeignKey('TbSinaisOs', models.DO_NOTHING, db_column='tb_lig_id_sos', blank=True, null=True)
    tb_lig_id_fos = models.ForeignKey(TbFuncaoOs, models.DO_NOTHING, db_column='tb_lig_id_fos')
    tb_lig_id_tali = models.ForeignKey(TbTipoAlimentacao, models.DO_NOTHING, db_column='tb_lig_id_tali')
    tb_lig_gera_cabos = models.IntegerField()
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_ligacao'
        unique_together = (('tb_lig_id_orig_eq_ele', 'tb_lig_id_dest_eq_ele', 'tb_lig_id_fos'),)


class TbListClasseIsol(models.Model):
    tb_list_ci_id = models.AutoField(primary_key=True)
    tb_list_ci_desc = models.CharField(unique=True, max_length=30)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_list_classe_isol'


class TbListTools(models.Model):
    tb_list_tools_id = models.AutoField(primary_key=True)
    tb_list_tools_name = models.CharField(unique=True, max_length=70)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_list_tools'


class TbOsProjeto(models.Model):
    tb_os_p_id = models.AutoField(primary_key=True)
    tb_os_p_id_os = models.IntegerField(blank=True, null=True)
    tb_os_p_num = models.IntegerField(unique=True)
    tb_os_p_desc = models.CharField(max_length=100)
    tb_os_p_projeto = models.CharField(max_length=100)
    tb_os_p_cliente = models.CharField(max_length=100)
    tb_os_p_uni_fabril = models.CharField(max_length=100, blank=True, null=True)
    tb_os_p_path = models.CharField(max_length=1024, blank=True, null=True, default='-')
    tb_os_p_caracter_tag = models.CharField(max_length=5, blank=True, null=True)
    tb_os_p_cod_cliente = models.CharField(max_length=5, blank=True, null=True)
    tb_os_p_finish_proj = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_os_projeto'


class TbProblemStatusPro(models.Model):
    tb_psttp_id = models.AutoField(primary_key=True)
    tb_psttp_cod = models.CharField(unique=True, max_length=100)
    tb_psttp_desc = models.TextField()
    tb_psttp_status = models.CharField(max_length=7, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_problem_status_pro'


class TbSecao(models.Model):
    tb_sec_id = models.AutoField(primary_key=True)
    tb_sec_desc = models.CharField(max_length=10)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_secao'


class TbSetupAcessorios(models.Model):
    tb_setup_acess_id = models.AutoField(primary_key=True)
    tb_setup_acess_id_acess_os = models.OneToOneField(TbAcessoriosOs, models.DO_NOTHING, db_column='tb_setup_acess_id_acess_os')
    tb_setup_acess_id_form = models.ForeignKey(TbFormacao, models.DO_NOTHING, db_column='tb_setup_acess_id_form')
    tb_setup_acess_id_sec = models.ForeignKey(TbSecao, models.DO_NOTHING, db_column='tb_setup_acess_id_sec')
    tb_setup_acess_id_isol = models.ForeignKey(TbIsol, models.DO_NOTHING, db_column='tb_setup_acess_id_isol')
    tb_setup_acess_ci_id_iso = models.ForeignKey(TbListClasseIsol, models.DO_NOTHING, db_column='tb_setup_acess_ci_id_iso')

    class Meta:
        managed = False
        db_table = 'tb_setup_acessorios'


class TbSetupSinais(models.Model):
    tb_setup_sin_id = models.AutoField(primary_key=True)
    tb_setup_sin_id_sinais_os = models.OneToOneField('TbSinaisOs', models.DO_NOTHING, db_column='tb_setup_sin_id_sinais_os')
    tb_setup_sin_id_form = models.ForeignKey(TbFormacao, models.DO_NOTHING, db_column='tb_setup_sin_id_form')
    tb_setup_sin_id_sec = models.ForeignKey(TbSecao, models.DO_NOTHING, db_column='tb_setup_sin_id_sec')
    tb_setup_sin_id_isol = models.ForeignKey(TbIsol, models.DO_NOTHING, db_column='tb_setup_sin_id_isol')
    tb_setup_sin_ci_id_iso = models.ForeignKey(TbListClasseIsol, models.DO_NOTHING, db_column='tb_setup_sin_ci_id_iso')

    class Meta:
        managed = False
        db_table = 'tb_setup_sinais'


class TbSinais(models.Model):
    tb_sinais_id = models.AutoField(primary_key=True)
    tb_sinais_desc = models.CharField(max_length=100)
    tb_sinais_nome = models.CharField(unique=True, max_length=10)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_sinais'


class TbSinaisOs(models.Model):
    tb_sos_id = models.AutoField(primary_key=True)
    tb_sos_id_sinais = models.ForeignKey(TbSinais, models.DO_NOTHING, db_column='tb_sos_id_sinais')
    tb_sos_id_os_p = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_sos_id_os_p')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_sinais_os'
        unique_together = (('tb_sos_id_sinais', 'tb_sos_id_os_p'),)


class TbStatus(models.Model):
    tb_stt_id = models.AutoField(primary_key=True)
    tb_stt_desc = models.CharField(max_length=100)
    tb_stt_nome = models.CharField(unique=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_status'


class TbSubArea(models.Model):
    tb_sub_area_id = models.AutoField(primary_key=True)
    tb_sub_area_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_sub_area_id_area')
    tb_sub_area_desc = models.CharField(max_length=100)
    tb_sub_area_nome = models.CharField(max_length=10)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_sub_area'
        unique_together = (('tb_sub_area_id_area', 'tb_sub_area_nome'),)


class TbTipoPartida(models.Model):
    tb_tp_id = models.AutoField(primary_key=True)
    tb_tp_nome = models.CharField(unique=True, max_length=50)
    tb_tp_desc = models.CharField(max_length=200)
    tb_tp_tipo = models.CharField(max_length=12, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_tipo_partida'


class TbToolsHierarchy(models.Model):
    tb_th_id = models.AutoField(primary_key=True)
    tb_th_id_hierarchy = models.ForeignKey(TbLevelHierarchy, models.DO_NOTHING, db_column='tb_th_id_hierarchy')
    tb_th_id_tool = models.ForeignKey(TbListTools, models.DO_NOTHING, db_column='tb_th_id_tool')
    objects: models.Manager()

    class Meta:
        managed = False
        db_table = 'tb_tools_hierarchy'
        unique_together = (('tb_th_id_hierarchy', 'tb_th_id_tool'),)


class TbAcessorioEqp(models.Model):
    tb_ace_eqp_id = models.AutoField(primary_key=True)
    tb_ace_eqp_id_eqp = models.ForeignKey('TbEquipEletric', models.DO_NOTHING, db_column='tb_ace_eqp_id_eqp')
    tb_ace_eqp_id_acess_os = models.ForeignKey('TbAcessoriosOs', models.DO_NOTHING, db_column='tb_ace_eqp_id_acess_os')

    class Meta:
        managed = False
        db_table = 'tb_acessorio_eqp'
        unique_together = (('tb_ace_eqp_id_eqp', 'tb_ace_eqp_id_acess_os'),)



class TbTbrInfo(models.Model):
    tb_tbr_info_id = models.AutoField(primary_key=True)
    tb_tbr_info_tensao = models.FloatField()
    tb_tbr_info_fator_agrupa = models.FloatField()
    tb_tbr_info_tipo_equipamento = models.CharField(max_length=2)
    tb_tbr_info_corrente_circuito = models.FloatField()
    tb_tbr_info_path_arquivo = models.CharField(max_length=100)
    tb_tbr_info_id_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_tbr_info_id_os')

    class Meta:
        managed = False
        db_table = 'tb_tbr_info'
        unique_together = (('tb_tbr_info_tensao', 'tb_tbr_info_id_os', 'tb_tbr_info_tipo_equipamento'),)


class TbSecaoNominalCabos(models.Model):
    tb_sec_nc_id = models.AutoField(primary_key=True)
    tb_sec_nc_mm2 = models.FloatField(unique=True)

    class Meta:
        managed = False
        db_table = 'tb_secao_nominal_cabos'

class TbPosicaoEqp(models.Model):
    tb_pos_eqp_id = models.AutoField(primary_key=True)
    tb_pos_eqp_id_eqp = models.OneToOneField(TbEquipEletric, models.DO_NOTHING, db_column='tb_pos_eqp_id_eqp')
    tb_coordenadas_pdms = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'tb_posicao_eqp'


class TbPotenciasOs(models.Model):
    tb_pot_id = models.AutoField(primary_key=True)
    tb_pot_value = models.FloatField()
    tb_pot_id_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_pot_id_os')

    class Meta:
        managed = False
        db_table = 'tb_potencias_os'
        unique_together = (('tb_pot_value', 'tb_pot_id_os'),)


class TbTbrLoad(models.Model):
    tb_tbr_load_id = models.AutoField(primary_key=True)
    tb_tbr_load_id_pot = models.ForeignKey(TbPotenciasOs, models.DO_NOTHING, db_column='tb_tbr_load_id_pot')
    tb_tbr_load_id_sec = models.ForeignKey(TbSecaoNominalCabos, models.DO_NOTHING, db_column='tb_tbr_load_id_sec')
    tb_tbr_load_id_tbr_info = models.ForeignKey(TbTbrInfo, models.DO_NOTHING, db_column='tb_tbr_load_id_tbr_info')
    tb_tbr_load_quant_sec = models.IntegerField()
    tb_tbr_load_corrente = models.FloatField()
    tb_tbr_load_distancia = models.FloatField()
    tb_tbr_load_cavalos = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_tbr_load'
        unique_together = (('tb_tbr_load_id_sec', 'tb_tbr_load_quant_sec', 'tb_tbr_load_id_pot', 'tb_tbr_load_id_tbr_info'),)

class TbTipicoForcaSuportes(models.Model):
    tb_tfs_id = models.AutoField(primary_key=True)
    tb_tfs_codigo_tip = models.CharField(max_length=50)
    tb_tfs_id_eqp = models.ForeignKey(TbEquipEletric, models.DO_NOTHING, db_column='tb_tfs_id_eqp')

    class Meta:
        managed = False
        db_table = 'tb_tipico_forca_suportes'

class TbTipicoForcaFixacaoPlanta(models.Model):
    tb_tffp_id = models.AutoField(primary_key=True)
    tb_tffp_id_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_tffp_id_os')
    tb_tffp_diametro = models.ForeignKey('TbTipicosForcaDiameterEletroduct', models.DO_NOTHING, db_column='tb_tffp_diametro')
    tb_tffp_tipico_cod = models.CharField(max_length=50)
    tb_tffp_quant_sup = models.IntegerField()
    tb_tffp_dist_sup = models.FloatField()
    tb_tffp_comprimento = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_tipico_forca_fixacao_planta'


class TbDistMedia(models.Model):
    tb_dm_id = models.AutoField(primary_key=True)
    tb_dm_id_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_dm_id_os')
    tb_dm_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_dm_id_area')
    tb_mc_dist = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_dist_media'
        unique_together = (('tb_dm_id_os', 'tb_dm_id_area'),)


class TbFormacaoTag(models.Model):
    tb_ft_id = models.AutoField(primary_key=True)
    tb_ft_tipo_cabo = models.CharField(max_length=11)
    tb_ft_tag_selected = models.CharField(max_length=11, blank=True, null=True)
    tb_ft_first_caractere = models.CharField(max_length=1, blank=True, null=True)
    tb_ft_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_ft_id_os')

    class Meta:
        managed = False
        db_table = 'tb_formacao_tag'
        unique_together = (('tb_ft_tipo_cabo', 'tb_ft_id_os'),)


class TbFormacaoTagCaractere(models.Model):
    tb_c_ft_id = models.AutoField(primary_key=True)
    tb_c_ft_id_ft = models.ForeignKey(TbFormacaoTag, models.DO_NOTHING, db_column='tb_c_ft_id_ft')
    tb_c_ft_caractere_num = models.IntegerField()
    tb_c_ft_selected_option = models.CharField(max_length=6, blank=True, null=True)
    tb_c_ft_apply = models.IntegerField(blank=True, null=True)
    tb_c_ft_l_or_n = models.CharField(max_length=5, blank=True, null=True)
    tb_c_ft_multi_or_uni = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_formacao_tag_caractere'
        unique_together = (('tb_c_ft_id_ft', 'tb_c_ft_caractere_num', 'tb_c_ft_multi_or_uni'),)


class TbFormacaoTagCaractereAcess(models.Model):
    tb_c_ft_acess_id = models.AutoField(primary_key=True)
    tb_c_ft_acess_id_ft = models.ForeignKey(TbFormacaoTag, models.DO_NOTHING, db_column='tb_c_ft_acess_id_ft')
    tb_c_ft_acess_caractere_num = models.IntegerField()
    tb_c_ft_acess_selected_option = models.CharField(max_length=6, blank=True, null=True)
    tb_c_ft_acess_apply = models.IntegerField(blank=True, null=True)
    tb_c_ft_acess_l_or_n = models.CharField(max_length=5, blank=True, null=True)
    tb_c_ft_acess_id_acess_os = models.ForeignKey(TbAcessoriosOs, models.DO_NOTHING, db_column='tb_c_ft_acess_id_acess_os', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_formacao_tag_caractere_acess'
        unique_together = (('tb_c_ft_acess_id_ft', 'tb_c_ft_acess_caractere_num', 'tb_c_ft_acess_id_acess_os'),)


class TbFormacaoTagCaractereSinal(models.Model):
    tb_c_ft_sin_id = models.AutoField(primary_key=True)
    tb_c_ft_sin_id_ft = models.ForeignKey(TbFormacaoTag, models.DO_NOTHING, db_column='tb_c_ft_sin_id_ft')
    tb_c_ft_sin_caractere_num = models.IntegerField()
    tb_c_ft_sin_selected_option = models.CharField(max_length=6, blank=True, null=True)
    tb_c_ft_sin_apply = models.IntegerField(blank=True, null=True)
    tb_c_ft_sin_l_or_n = models.CharField(max_length=5, blank=True, null=True)
    tb_c_ft_sin_id_sinal_os = models.ForeignKey('TbSinaisOs', models.DO_NOTHING, db_column='tb_c_ft_sin_id_sinal_os', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_formacao_tag_caractere_sinal'
        unique_together = (('tb_c_ft_sin_id_ft', 'tb_c_ft_sin_caractere_num', 'tb_c_ft_sin_id_sinal_os'),)


class TbFormacaoTagFases(models.Model):
    tb_f_ft_id = models.AutoField(primary_key=True)
    tb_f_ft_fase = models.CharField(max_length=1)
    tb_f_ft_caractere = models.CharField(max_length=1, blank=True, null=True)
    tb_f_ft_id_c_ft = models.ForeignKey(TbFormacaoTagCaractere, models.DO_NOTHING, db_column='tb_f_ft_id_c_ft', blank=True, null=True)
    tb_f_ft_id_c_ft_sin = models.ForeignKey(TbFormacaoTagCaractereSinal, models.DO_NOTHING, db_column='tb_f_ft_id_c_ft_sin', blank=True, null=True)
    tb_f_ft_id_c_ft_acess = models.ForeignKey(TbFormacaoTagCaractereAcess, models.DO_NOTHING, db_column='tb_f_ft_id_c_ft_acess', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_formacao_tag_fases'
        unique_together = (('tb_f_ft_id_c_ft', 'tb_f_ft_id_c_ft_sin', 'tb_f_ft_id_c_ft_acess', 'tb_f_ft_fase'),)


class TbFormacaoTagTensao(models.Model):
    tb_t_ft_id = models.AutoField(primary_key=True)
    tb_t_ft_tensao = models.FloatField()
    tb_t_ft_caractere = models.CharField(max_length=1)
    tb_t_ft_id_c_ft = models.ForeignKey(TbFormacaoTagCaractere, models.DO_NOTHING, db_column='tb_t_ft_id_c_ft', blank=True, null=True)
    tb_t_ft_id_c_ft_sin = models.ForeignKey(TbFormacaoTagCaractereSinal, models.DO_NOTHING, db_column='tb_t_ft_id_c_ft_sin', blank=True, null=True)
    tb_t_ft_id_c_ft_acess = models.ForeignKey(TbFormacaoTagCaractereAcess, models.DO_NOTHING, db_column='tb_t_ft_id_c_ft_acess', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_formacao_tag_tensao'
        unique_together = (('tb_t_ft_id_c_ft', 'tb_t_ft_id_c_ft_sin', 'tb_t_ft_id_c_ft_acess', 'tb_t_ft_tensao'),)


class TbFormacaoTagTipoAlim(models.Model):
    tb_t_ft_id = models.AutoField(primary_key=True)
    tb_t_ft_tipo_alim = models.CharField(max_length=10)
    tb_t_ft_caractere = models.CharField(max_length=1)
    tb_t_ft_id_c_ft = models.ForeignKey(TbFormacaoTagCaractere, models.DO_NOTHING, db_column='tb_t_ft_id_c_ft', blank=True, null=True)
    tb_t_ft_id_c_ft_sin = models.ForeignKey(TbFormacaoTagCaractereSinal, models.DO_NOTHING, db_column='tb_t_ft_id_c_ft_sin', blank=True, null=True)
    tb_t_ft_id_c_ft_acess = models.ForeignKey(TbFormacaoTagCaractereAcess, models.DO_NOTHING, db_column='tb_t_ft_id_c_ft_acess', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_formacao_tag_tipo_alim'
        unique_together = (('tb_t_ft_id_c_ft', 'tb_t_ft_id_c_ft_sin', 'tb_t_ft_id_c_ft_acess', 'tb_t_ft_tipo_alim'),)


class TbListaCabos(models.Model):
    tb_lista_cabos_id = models.AutoField(primary_key=True)
    tb_lista_cabos_id_lig = models.OneToOneField(TbLigacao, models.DO_NOTHING, db_column='tb_lista_cabos_id_lig')
    tb_lista_cabos_quant_sec = models.IntegerField()
    tb_lista_cabos_polaridade = models.CharField(max_length=50)
    tb_lista_cabos_method_calc = models.CharField(max_length=9)


    class Meta:
        managed = False
        db_table = 'tb_lista_cabos'


class TbListaCabosTags(models.Model):
    tb_lc_tags_id = models.AutoField(primary_key=True)
    tb_lc_tags_id_lc = models.ForeignKey(TbListaCabos, models.DO_NOTHING, db_column='tb_lc_tags_id_lc')
    tb_lc_tags_tag_cabo = models.CharField(max_length=256)
    tb_lc_tags_class_isol = models.CharField(max_length=70)
    tb_lc_tags_isol = models.CharField(max_length=70)
    tb_lc_tags_nivel_tensao = models.CharField(max_length=6, blank=True, null=True)
    tb_lc_tags_form_cabo = models.CharField(max_length=30, blank=True, null=True)
    tb_lc_tags_sec_calc = models.FloatField(blank=True, null=True)
    tb_lc_tags_tipo_instalacao = models.CharField(max_length=100)
    tb_lc_tags_tipo_instalacao_manual = models.CharField(max_length=100)
    tb_lc_tags_tipo_select = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_lista_cabos_tags'


class TbListaMateriaisRevit(models.Model):
    tb_lm_revit_id = models.AutoField(primary_key=True)
    tb_lm_revit_num_fornecedor = models.CharField(max_length=255)
    tb_lm_revit_rev_fornecedor = models.CharField(max_length=10)
    tb_lm_revit_num_cliente = models.CharField(max_length=255)
    tb_lm_revit_rev_cliente = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_lista_materiais_revit'


class TbStatusGeracaoCabo(models.Model):
    tb_st_gc_id = models.AutoField(primary_key=True)
    tb_st_gc_id_lig = models.OneToOneField(TbLigacao, models.DO_NOTHING, db_column='tb_st_gc_id_lig')
    tb_st_gc_status = models.CharField(max_length=7)
    tb_st_gc_desc = models.CharField(max_length=256)

    class Meta:
        managed = False
        db_table = 'tb_status_geracao_cabo'


class TbRota(models.Model):
    tb_rota_id = models.AutoField(primary_key=True)
    tb_rota_id_lig = models.ForeignKey(TbLigacao, models.DO_NOTHING, db_column='tb_rota_id_lig')
    tb_rota_circuito = models.CharField(max_length=200)
    tb_rota_comp_elet = models.CharField(max_length=50)
    tb_rota_comp_elet_manual = models.CharField(max_length=50)
    tb_rota_comp_elet_check = models.IntegerField()
    tb_rota_rota = models.TextField(blank=True, null=True)
    tb_rota_bandeja = models.TextField(blank=True, null=True)
    tb_rota_dist_manual = models.FloatField(blank=True, null=True)
    tb_rota_dist_rota = models.FloatField(blank=True, null=True)
    tb_rota_dist_manual_checked = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_rota'
        unique_together = (('tb_rota_id_lig', 'tb_rota_circuito'),)


class TbRotaPdms(models.Model):
    tb_r_pdms_id = models.AutoField(primary_key=True)
    tb_r_pdms_id_lig = models.OneToOneField(TbLigacao, models.DO_NOTHING, db_column='tb_r_pdms_id_lig')
    tb_r_pdms_rota = models.TextField(blank=True, null=True)
    tb_r_pdms_bandeja = models.TextField(blank=True, null=True)
    tb_r_pdms_dist_manual = models.FloatField(blank=True, null=True)
    tb_r_pdms_comp_elet = models.CharField(max_length=10, blank=True, null=True)
    tb_r_pdms_dist_rota = models.FloatField(blank=True, null=True)
    tb_r_pdms_dist_manual_checked = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_rota_pdms'


class TbConfigCalcCabosBt(models.Model):
    tb_c_cc_bt_id = models.AutoField(primary_key=True)
    tb_c_cc_bt_id_modo_instal = models.IntegerField()
    tb_c_cc_bt_id_sistema = models.IntegerField()
    tb_c_cc_bt_id_cabo = models.IntegerField()
    tb_c_cc_bt_id_func_os = models.OneToOneField('TbFuncaoOs', models.DO_NOTHING, db_column='tb_c_cc_bt_id_func_os')
    tb_c_cc_bt_id_conform = models.IntegerField(blank=True, null=True)
    tb_c_cc_bt_id_dist_uni = models.IntegerField(blank=True, null=True)
    tb_c_cc_bt_id_temp_ambiente = models.IntegerField()
    tb_c_cc_bt_material_cond = models.CharField(max_length=8)
    tb_c_cc_bt_f_agrup = models.FloatField()
    tb_c_cc_bt_corrent_curto = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_harmonicos = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_id_sec_min = models.IntegerField(blank=True, null=True)
    tb_c_cc_bt_id_sec_max = models.IntegerField(blank=True, null=True)
    tb_c_cc_bt_cond_por_fase = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_dp = models.CharField(max_length=19, blank=True, null=True)
    tb_c_cc_bt_dp_tempo_atuacao = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_corrente_nom_disj = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_corrente_curto_limitada = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_corrente_regulada = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_queda_tensao_circuito = models.FloatField()
    tb_c_cc_bt_queda_tensao_circuito_partida = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_circuito_desiquilibrado = models.IntegerField()
    tb_c_cc_bt_tempo_livre = models.IntegerField()
    tb_c_cc_bt_sobrecarga = models.IntegerField()
    tb_c_cc_bt_curto_circuito = models.IntegerField()
    tb_c_cc_bt_check_corrente_regulada = models.IntegerField()
    tb_c_cc_bt_unipolar_checked = models.CharField(max_length=3, blank=True, null=True)
    tb_c_cc_bt_uni_pot_value = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_uni_sec_value = models.FloatField(blank=True, null=True)
    tb_c_cc_bt_uni_impares = models.CharField(max_length=3, blank=True, null=True)
    tb_c_cc_bt_uni_pares = models.CharField(max_length=3, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_config_calc_cabos_bt'


class TbAreaRevControl(models.Model):
    tb_area_rc_id = models.AutoField(primary_key=True)
    tb_area_rc_id_area = models.OneToOneField(TbArea, models.DO_NOTHING, db_column='tb_area_rc_id_area')
    tb_area_rc_rev = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_area_rev_control'


class TbLigRegistrosSaida(models.Model):
    tb_lig_rs_id = models.AutoField(primary_key=True)
    tb_lig_rs_id_lig = models.OneToOneField('TbLigacao', models.DO_NOTHING, db_column='tb_lig_rs_id_lig')
    tb_lig_rs_id_rs = models.IntegerField()
    tb_lig_rs_nivel_tensao = models.CharField(max_length=2)

    class Meta:
        managed = False
        db_table = 'tb_lig_registros_saida'


class TbImportacaoAcessorios(models.Model):
    tb_imp_acess_id = models.AutoField(primary_key=True)
    tb_imp_acess_id_os = models.ForeignKey(TbAcessoriosOs, models.DO_NOTHING, db_column='tb_imp_acess_id_os')
    tb_imp_cod_acess = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_importacao_acessorios'


class TbImportacaoCaboCodigo(models.Model):
    tb_imp_cod_id = models.AutoField(primary_key=True)
    tb_imp_cod_id_fos = models.OneToOneField(TbFuncaoOs, models.DO_NOTHING, db_column='tb_imp_cod_id_fos')
    tb_imp_cod_unipolar = models.CharField(max_length=11, blank=True, null=True)
    tb_imp_cod_bipolar = models.CharField(max_length=11, blank=True, null=True)
    tb_imp_cod_tripolar = models.CharField(max_length=11, blank=True, null=True)
    tb_imp_cod_tetrapolar = models.CharField(max_length=11, blank=True, null=True)
    tb_imp_cod_pentapolar = models.CharField(max_length=11, blank=True, null=True)
    tb_imp_cod_shield = models.CharField(max_length=11, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_importacao_cabo_codigo'


class TbImportacaoCabos(models.Model):
    tb_imp_cabos_id = models.AutoField(primary_key=True)
    tb_imp_cabos_id_os = models.IntegerField(blank=True, null=True)
    tb_imp_cabos_cod_terra = models.CharField(max_length=20)
    tb_imp_cabos_cod_neutro = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_importacao_cabos'


class TbImportacaoSinais(models.Model):
    tb_imp_sin_id = models.AutoField(primary_key=True)
    tb_imp_sin_id_os = models.ForeignKey('TbSinaisOs', models.DO_NOTHING, db_column='tb_imp_sin_id_os')
    tb_imp_cod_sinais = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_importacao_sinais'


class TbConfigCalcCabosMt(models.Model):
    tb_config_cc_mt_id = models.AutoField(primary_key=True)
    tb_config_cc_mt_id_func = models.OneToOneField('TbFuncaoOs', models.DO_NOTHING, db_column='tb_config_cc_mt_id_func')
    tb_config_cc_mt_id_maneira_intall = models.IntegerField()
    tb_config_cc_mt_id_class_tensao = models.IntegerField()
    tb_config_cc_mt_id_cabo = models.IntegerField()
    tb_config_cc_mt_id_blindagem = models.IntegerField()
    tb_config_cc_mt_tipo_cabo = models.CharField(max_length=30)
    tb_config_cc_mt_id_temperatura = models.IntegerField()
    tb_config_cc_mt_material = models.CharField(max_length=8)
    tb_config_cc_queda_tensao_max = models.FloatField()
    tb_config_cc_queda_tensao_max_partida = models.FloatField(blank=True, null=True)
    tb_config_cc_mt_fator_agrupamento = models.FloatField()
    tb_config_cc_mt_icc = models.FloatField()
    tb_config_cc_mt_tempo_icc = models.FloatField()
    tb_config_cc_mt_id_sec_min = models.IntegerField(blank=True, null=True)
    tb_config_cc_mt_id_sec_max = models.IntegerField(blank=True, null=True)
    tb_config_cc_mt_numero_condutores = models.IntegerField(blank=True, null=True)
    tb_config_cc_mt_fator_profund = models.FloatField(blank=True, null=True)
    tb_config_cc_mt_fator_resist = models.FloatField(blank=True, null=True)
    tb_config_cc_mt_check_blind = models.IntegerField()
    tb_config_cc_mt_icc_terra = models.FloatField(blank=True, null=True)
    tb_config_cc_mt_tempo_icc_terra = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_config_calc_cabos_mt'


class TbLogFuncoes(models.Model):
    tb_log_func_id = models.AutoField(primary_key=True)
    tb_log_func_id_per = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_log_func_id_per')
    tb_log_func_id_func = models.ForeignKey(TbFuncaoGeral, models.DO_NOTHING, db_column='tb_log_func_id_func')
    tb_log_func_timestamp = models.DateTimeField()
    tb_log_func_desc = models.CharField(max_length=250)

    class Meta:
        managed = False
        db_table = 'tb_log_funcoes'


class TbFabricantesGeral(models.Model):
    tb_fabg_id = models.AutoField(primary_key=True)
    tb_fabg_nome = models.CharField(unique=True, max_length=80)
    tb_fabg_desc = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_fabricantes_geral'


class TbFabricantesOs(models.Model):
    tb_fab_os_id = models.AutoField(primary_key=True)
    tb_fab_os_id_fabg = models.ForeignKey(TbFabricantesGeral, models.DO_NOTHING, db_column='tb_fab_os_id_fabg')
    tb_fab_os_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_fab_os_id_os')

    class Meta:
        managed = False
        db_table = 'tb_fabricantes_os'
        unique_together = (('tb_fab_os_id_fabg', 'tb_fab_os_id_os'),)


class TbTipoCaboFolga(models.Model):
    tb_tc_f_id = models.AutoField(primary_key=True)
    tb_tc_f_id_tc = models.ForeignKey('TbTipoCaboFuncao', models.DO_NOTHING, db_column='tb_tc_f_id_tc')
    tb_tc_f_folga = models.FloatField()
    tb_tc_f_id_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_tc_f_id_os')

    class Meta:
        managed = False
        db_table = 'tb_tipo_cabo_folga'
        unique_together = (('tb_tc_f_id_tc', 'tb_tc_f_id_os'),)


class TbBobinas(models.Model):
    tb_bobinas_id = models.AutoField(primary_key=True)
    tb_bobinas_id_class_isol = models.ForeignKey('TbListClasseIsol', models.DO_NOTHING, db_column='tb_bobinas_id_class_isol')
    tb_bobinas_id_isol = models.ForeignKey('TbIsol', models.DO_NOTHING, db_column='tb_bobinas_id_isol')
    tb_bobinas_id_sec = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_bobinas_id_sec')
    tb_bobinas_coda1 = models.CharField(max_length=80)
    tb_bobinas_id_fabg = models.ForeignKey('TbFabricantesGeral', models.DO_NOTHING, db_column='tb_bobinas_id_fabg')
    tb_bobinas_comprimento = models.FloatField()
    tb_bobinas_formacao = models.CharField(max_length=30)
    tb_bobinas_tipo_formacao = models.CharField(max_length=15)

    class Meta:
        managed = False
        db_table = 'tb_bobinas'
        unique_together = (('tb_bobinas_id_fabg', 'tb_bobinas_coda1', 'tb_bobinas_tipo_formacao'),)


class TbTipoDocDetalhesTipicos(models.Model):
    tb_td_dt_id = models.AutoField(primary_key=True)
    tb_td_dt_nome = models.CharField(max_length=70)

    class Meta:
        managed = False
        db_table = 'tb_tipo_doc_detalhes_tipicos'


class TbDocumentosDetalhesTipicos(models.Model):
    tb_doc_dt_id = models.AutoField(primary_key=True)
    tb_doc_dt_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_doc_dt_id_os')
    tb_doc_dt_id_tipo_doc = models.ForeignKey('TbTipoDocDetalhesTipicos', models.DO_NOTHING, db_column='tb_doc_dt_id_tipo_doc')
    tb_doc_dt_desc_doc = models.CharField(max_length=200, blank=True, null=True)
    tb_doc_dt_num_doc = models.CharField(max_length=100)
    tb_doc_dt_num_cliente = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_rev_a1 = models.IntegerField()
    tb_doc_dt_rev_cliente = models.IntegerField()
    tb_doc_dt_data = models.DateTimeField()
    tb_doc_dt_desc_rev = models.CharField(max_length=200, blank=True, null=True)
    tb_doc_dt_id_status = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_doc_dt_id_status')
    tb_doc_dt_id_person_elab = models.IntegerField()
    tb_doc_dt_id_person_verif = models.IntegerField()
    tb_doc_dt_id_person_aprov = models.IntegerField()
    tb_doc_dt_desc_tipo = models.CharField(max_length=200, blank=True, null=True)
    tb_doc_dt_desc_area = models.CharField(max_length=200, blank=True, null=True)
    tb_doc_dt_id_finalidade = models.ForeignKey('TbFinalidade', models.DO_NOTHING, db_column='tb_doc_dt_id_finalidade',
                                                blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_documentos_detalhes_tipicos'
        unique_together = (('tb_doc_dt_id_os', 'tb_doc_dt_num_doc'),)


class TbDocumentosDetalhesTipicosMapTable(models.Model):
    tb_doc_dt_mt_id = models.AutoField(primary_key=True)
    tb_doc_dt_mt_id_doc_dt_sb = models.ForeignKey('TbDocumentosDetalhesTipicosSubBand', models.DO_NOTHING, db_column='tb_doc_dt_mt_id_doc_dt_sb')
    tb_doc_dt_me_num_order = models.IntegerField(blank=True, null=True)
    tb_doc_dt_mt_gate = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_mt_l1 = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_mt_l2 = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_mt_h1 = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_mt_h2 = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_mt_d = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_mt_quant = models.CharField(max_length=100, blank=True, null=True)
    tb_doc_dt_mt_status = models.CharField(max_length=11, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_documentos_detalhes_tipicos_map_table'
        unique_together = (('tb_doc_dt_mt_id_doc_dt_sb', 'tb_doc_dt_mt_gate'),)


class TbDocumentosDetalhesTipicosMateriais(models.Model):
    tb_doc_dt_mt_id = models.AutoField(primary_key=True)
    tb_doc_dt_mt_id_doc_sb = models.ForeignKey('TbDocumentosDetalhesTipicosSubBand', models.DO_NOTHING, db_column='tb_doc_dt_mt_id_doc_sb')
    tb_doc_dt_mt_matcode = models.CharField(max_length=100)
    tb_doc_dt_mt_quant = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_documentos_detalhes_tipicos_materiais'
        unique_together = (('tb_doc_dt_mt_id_doc_sb', 'tb_doc_dt_mt_matcode'),)


class TbDocumentosDetalhesTipicosSubBand(models.Model):
    tb_doc_dt_sb_id = models.AutoField(primary_key=True)
    tb_doc_dt_sb_id_doc_dt = models.ForeignKey(TbDocumentosDetalhesTipicos, models.DO_NOTHING, db_column='tb_doc_dt_sb_id_doc_dt')
    tb_doc_dt_sb_nome_tipico = models.CharField(max_length=100)
    tb_doc_dt_sb_num_order = models.IntegerField()
    tb_doc_dt_sb_rev = models.CharField(max_length=100)
    tb_doc_dt_sb_status = models.CharField(max_length=11)
    tb_doc_dt_sb_tipo_suporte = models.CharField(max_length=11, blank=True, null=True)
    tb_doc_dt_sb_path_file = models.TextField()
    tb_doc_dt_sb_descricao = models.TextField(blank=True, null=True)
    tb_doc_dt_sb_quant_total = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_documentos_detalhes_tipicos_sub_band'
        unique_together = (('tb_doc_dt_sb_id_doc_dt', 'tb_doc_dt_sb_nome_tipico'),)


class TbDocumentosDetalhesTipicosTabelaChumbs(models.Model):
    tb_doc_dt_tc_id = models.AutoField(primary_key=True)
    tb_doc_dt_tc_id_doc_sb = models.ForeignKey(TbDocumentosDetalhesTipicosSubBand, models.DO_NOTHING, db_column='tb_doc_dt_tc_id_doc_sb')
    tb_doc_dt_tc_nome_tipicos = models.CharField(max_length=100)
    tb_doc_dt_tc_quant = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_documentos_detalhes_tipicos_tabela_chumbs'
        unique_together = (('tb_doc_dt_tc_id_doc_sb', 'tb_doc_dt_tc_nome_tipicos'),)


class TbNotasDocDetalhesTipicos(models.Model):
    tb_notas_doc_dt_id = models.AutoField(primary_key=True)
    tb_notas_doc_dt_id_doc = models.ForeignKey(TbDocumentosDetalhesTipicos, models.DO_NOTHING, db_column='tb_notas_doc_dt_id_doc')
    tb_notas_doc_dt_nota = models.CharField(max_length=250)

    class Meta:
        managed = False
        db_table = 'tb_notas_doc_detalhes_tipicos'
        unique_together = (('tb_notas_doc_dt_id_doc', 'tb_notas_doc_dt_nota'),)


class TbOsCaboForca(models.Model):
    tb_os_cabo_fc_id = models.AutoField(primary_key=True)
    tb_os_cabo_fc_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_os_cabo_fc_os')
    tb_os_cabo_fc_tipo = models.CharField(max_length=55)
    tb_os_cabo_fc_fabricante = models.CharField(max_length=55)

    class Meta:
        managed = False
        db_table = 'tb_os_cabo_forca'
        unique_together = (('tb_os_cabo_fc_os', 'tb_os_cabo_fc_tipo'),)


class TbBlocksTipicosInsercao(models.Model):
    tb_blocks_in_id = models.AutoField(primary_key=True)
    tb_blocks_in_bloco = models.CharField(unique=True, max_length=9)
    tb_blocks_in_file = models.CharField(max_length=255, blank=True, null=True)
    tb_blocks_in_img = models.CharField(max_length=255, blank=True, null=True)
    tb_blocks_in_altura = models.FloatField(blank=True, null=True)
    tb_blocks_in_largura = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_blocks_tipicos_insercao'


class TbBlocksTipicosBandElet(models.Model):
    tb_block_tip_be_id = models.AutoField(primary_key=True)
    tb_block_tip_be_hight = models.FloatField()
    tb_block_tip_be_width = models.FloatField()
    tb_block_tip_be_name = models.CharField(unique=True, max_length=255)
    tb_block_tip_be_x_ini_blk = models.FloatField()
    tb_block_tip_be_y_ini_blk = models.FloatField()
    tb_block_tip_be_type = models.CharField(max_length=11)
    tb_block_tip_be_first_blk = models.IntegerField()
    tb_block_tip_be_first_blk_x = models.FloatField()
    tb_block_tip_be_first_blk_y = models.FloatField()
    tb_block_tip_be_path_dwg = models.TextField()
    tb_block_tip_be_path_img = models.TextField()

    class Meta:
        managed = False
        app_label = 'eletrica'
        db_table = 'tb_blocks_tipicos_band_elet'


class TbGerenciarTipicosAreas(models.Model):
    tb_gt_areas_id = models.AutoField(primary_key=True)
    tb_gt_areas_nome = models.CharField(unique=True, max_length=100)
    tb_gt_areas_desc = models.CharField(unique=True, max_length=50)
    class Meta:
        managed = False
        db_table = 'tb_gerenciar_tipicos_areas'


class TbGerenciarTipicosGpsBandejas(models.Model):
    tb_gt_gp_band_id = models.AutoField(primary_key=True)
    tb_gt_gp_band_tipo = models.CharField(max_length=11)
    tb_gt_gp_band_vista_planta = models.IntegerField()
    tb_gt_gp_band_nome = models.CharField(unique=True, max_length=80)
    tb_gt_gp_fixacao = models.CharField(max_length=12)

    class Meta:
        managed = False
        db_table = 'tb_gerenciar_tipicos_gps_bandejas'


class TbGerenciarTipicosGrupos(models.Model):
    tb_gt_gp_id = models.AutoField(primary_key=True)
    tb_gt_gp_nome = models.CharField(unique=True, max_length=240)
    tb_gt_gp_tipo_grupo = models.CharField(max_length=7)

    class Meta:
        managed = False
        db_table = 'tb_gerenciar_tipicos_grupos'


class TbGerenciarTipicosMateriais(models.Model):
    tb_gt_mat_id = models.AutoField(primary_key=True)
    tb_gt_mat_nome = models.CharField(unique=True, max_length=100)
    tb_gt_mat_desc = models.CharField(max_length=240)

    class Meta:
        managed = False
        db_table = 'tb_gerenciar_tipicos_materiais'


class TbGerenciarTipicosMatsCodes(models.Model):
    tb_gt_mt_cd_id = models.AutoField(primary_key=True)
    tb_gt_mt_cd_id_area = models.ForeignKey(TbGerenciarTipicosAreas, models.DO_NOTHING, db_column='tb_gt_mt_cd_id_area')
    tb_gt_mt_cd_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_gt_mt_cd_id_os')
    tb_gt_mt_cd_id_mat = models.ForeignKey(TbGerenciarTipicosMateriais, models.DO_NOTHING, db_column='tb_gt_mt_cd_id_mat')
    tb_gt_mt_cd_cod_mat = models.CharField(max_length=60)

    class Meta:
        managed = False
        db_table = 'tb_gerenciar_tipicos_mats_codes'
        unique_together = (('tb_gt_mt_cd_id_area', 'tb_gt_mt_cd_id_os', 'tb_gt_mt_cd_id_mat'),)


class TbGerenciarTipicosMatsGp(models.Model):
    tb_gt_mt_gp_id = models.AutoField(primary_key=True)
    tb_gt_mt_gp_id_mat = models.ForeignKey(TbGerenciarTipicosMateriais, models.DO_NOTHING, db_column='tb_gt_mt_gp_id_mat')
    tb_gt_mt_gp_id_gp = models.ForeignKey(TbGerenciarTipicosGrupos, models.DO_NOTHING, db_column='tb_gt_mt_gp_id_gp', blank=True, null=True)
    tb_gt_mt_gp_id_gp_band = models.ForeignKey(TbGerenciarTipicosGpsBandejas, models.DO_NOTHING, db_column='tb_gt_mt_gp_id_gp_band', blank=True, null=True)
    tb_gt_mt_gp_quant = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_gerenciar_tipicos_mats_gp'
        unique_together = (('tb_gt_mt_gp_id_mat', 'tb_gt_mt_gp_id_gp', 'tb_gt_mt_gp_id_gp_band'),)


class TbTipicosForcaAcessorios(models.Model):
    tb_acess_tip_id = models.AutoField(primary_key=True)
    tb_acess_tip_identify = models.CharField(max_length=5)
    tb_acess_tip_desc = models.CharField(max_length=255)
    tb_acess_tip_motora = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_acessorios'


class TbTipicosForcaAlim(models.Model):
    tb_alim_tip_id = models.AutoField(primary_key=True)
    tb_alim_tip_identify = models.CharField(max_length=5)
    tb_alim_tip_desc = models.CharField(max_length=255)
    tb_alim_tip_dependency = models.ForeignKey(TbTipicosForcaAcessorios, models.DO_NOTHING, db_column='tb_alim_tip_dependency')

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_alim'


class TbTipicosForcaArea(models.Model):
    tb_area_tip_id = models.AutoField(primary_key=True)
    tb_area_tip_identify = models.CharField(max_length=5)
    tb_area_tip_desc = models.CharField(max_length=50)
    tb_area_tip_motora = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_area'


class TbTipicosForcaDiameterEletroduct(models.Model):
    tb_diameter_tip_id = models.AutoField(primary_key=True)
    tb_diameter_tip_identify = models.CharField(max_length=5)
    tb_diameter_tip_desc = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_diameter_eletroduct'


class TbTipicosForcaRoscaEletroduto(models.Model):
    tb_rosca_elet_tip_id = models.AutoField(primary_key=True)
    tb_rosca_elet_tip_identify = models.CharField(max_length=5)
    tb_rosca_elet_tip_desc = models.CharField(max_length=100)
    tb_rosca_elet_tip_dependency = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_rosca_eletroduto'


class TbTipicosForcaDiametroFuroCaixa(models.Model):
    tb_dia_furo_caixa_tip_id = models.AutoField(primary_key=True)
    tb_dia_furo_caixa_tip_identify = models.CharField(max_length=5)
    tb_dia_furo_caixa_tip_desc = models.CharField(max_length=255)
    tb_dia_furo_caixa_tip_rosca = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_diametro_furo_caixa'


class TbTipicosForcaTipoRosca(models.Model):
    tb_tipo_rosca_tip_id = models.AutoField(primary_key=True)
    tb_tipo_rosca_tip_identify = models.CharField(max_length=5)
    tb_tipo_rosca_tip_desc = models.CharField(max_length=100)
    tb_tipo_rosca_tip_motora = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_tipo_rosca'


class TbTipicosForcaMaterialEquip(models.Model):
    tb_mat_equip_tip_id = models.AutoField(primary_key=True)
    tb_mat_equip_tip_identify = models.CharField(max_length=2)
    tb_mat_equip_tip_desc = models.CharField(max_length=255)
    tb_mat_equip_tip_dependency = models.IntegerField(db_column='tb_mat_equip_TIP_dependency', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_material_equip'


class TbTipicosForcaDimencionamentoEletroduto(models.Model):
    tb_dim_tip_id = models.AutoField(primary_key=True)
    tb_dim_tip_condutores_cabo = models.CharField(max_length=10)
    tb_dim_tip_secao_cabo = models.FloatField(blank=True, null=True)
    tb_dim_tip_id_eletroduto = models.ForeignKey(TbTipicosForcaDiameterEletroduct, models.DO_NOTHING, db_column='tb_dim_tip_id_eletroduto')

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_dimencionamento_eletroduto'
        unique_together = (('tb_dim_tip_condutores_cabo', 'tb_dim_tip_secao_cabo', 'tb_dim_tip_id_eletroduto'),)


class TbTipicosForcaFuroCaixaEquip(models.Model):
    tb_caixa_equip_tip_id = models.AutoField(primary_key=True)
    tb_caixa_equip_tip_identify = models.CharField(max_length=2)
    tb_caixa_equip_tip_caract_cond = models.CharField(max_length=2)
    tb_caixa_equip_tip_desc = models.CharField(max_length=100, blank=True, null=True)
    tb_caixa_equip_tip_pmin = models.FloatField(blank=True, null=True)
    tb_caixa_equip_tip_pmax = models.FloatField(blank=True, null=True)
    tb_caixa_equip_tip_carcmin = models.FloatField(blank=True, null=True)
    tb_caixa_equip_tip_carcmax = models.FloatField(blank=True, null=True)
    tb_caixa_equip_tip_tipo = models.CharField(max_length=10)
    tb_caixa_equip_tip_diam = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_furo_caixa_equip'
        unique_together = (('tb_caixa_equip_tip_pmin', 'tb_caixa_equip_tip_pmax', 'tb_caixa_equip_tip_carcmin', 'tb_caixa_equip_tip_carcmax', 'tb_caixa_equip_tip_identify', 'tb_caixa_equip_tip_caract_cond'),)


class TbTipicosForcaEquipamentos(models.Model):
    tb_equipamento_tip_id = models.AutoField(primary_key=True)
    tb_equipamento_tip_cod = models.CharField(max_length=30)
    tb_equipamento_tip_eq = models.ForeignKey(TbEquipEletric, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_equipamentos'
        unique_together = (('tb_equipamento_tip_cod', 'tb_equipamento_tip_eq'),)


class TbTipicoForcaTipoDerivacao(models.Model):
    tb_tftd_id = models.AutoField(primary_key=True)
    tb_tftd_id_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_tftd_id_os')
    tb_tftd_posicao = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_tipico_forca_tipo_derivacao'


class TbTipicosForcaAcessEletr(models.Model):
    tb_tfae_id = models.AutoField(primary_key=True)
    tb_tfae_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_tfae_os')
    tb_tfae_nome = models.CharField(max_length=50)
    tb_tfae_codigo = models.CharField(max_length=255)
    tb_tfae_quantidade = models.IntegerField()
    tb_tfae_pc_eletr = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_acess_eletr'


class TbTipicosForcaAcessdiams(models.Model):
    tb_acessdiams_tip_id = models.AutoField(primary_key=True)
    tb_acessdiams_tip_tipoacessorio = models.OneToOneField(TbAcessoriosOs, models.DO_NOTHING, db_column='tb_acessdiams_tip_tipoacessorio')
    tb_acessdiams_tip_furacao = models.ForeignKey('TbTipicosForcaDiameterEletroduct', models.DO_NOTHING, db_column='tb_acessdiams_tip_furacao', related_name='furacao_tipicos')
    tb_acessdiams_tip_eletr = models.ForeignKey('TbTipicosForcaDiameterEletroduct', models.DO_NOTHING, db_column='tb_acessdiams_tip_eletr', related_name='eletr_tipicos')

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_acessdiams'


class TbTipicosForcaAcessequips(models.Model):
    tb_acessequips_tip_id = models.AutoField(primary_key=True)
    tb_acessequips_tip_cod = models.CharField(max_length=30)
    tb_acessequips_tip_acess = models.ForeignKey(TbAcessorioEqp, models.CASCADE)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_acessequips'
        unique_together = (('tb_acessequips_tip_cod', 'tb_acessequips_tip_acess'),)


class TbTipicosForcaMateriatAcessorio(models.Model):
    tb_mat_acess_tip_id = models.AutoField(primary_key=True)
    tb_mat_acess_tip_identify = models.CharField(max_length=5)
    tb_mat_acess_tip_desc = models.CharField(max_length=255)
    tb_mat_acess_tip_dependency = models.ForeignKey(TbTipicosForcaAcessorios, models.DO_NOTHING, db_column='tb_mat_acess_tip_dependency')
    tb_mat_acess_tip_cod = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_tipicos_forca_materiat_acessorio'



class TbInfoCabosSecaoMmDiamExterno(models.Model):
    tb_info_cabo_sec_diam_ext_id = models.AutoField(primary_key=True)
    tb_info_cabo_sec_diam_ext_id_secao = models.ForeignKey(TbSecaoNominalCabos, models.DO_NOTHING, db_column='tb_info_cabo_sec_diam_ext_id_secao')
    tb_info_cabo_sec_diam_ext_valor = models.FloatField()
    tb_info_cabo_sec_diam_ext_formacao = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_info_cabos_secao_mm_diam_externo'


class TbInfoCabosDiamNominal(models.Model):
    tb_info_cabo_diam_nom_id = models.AutoField(primary_key=True)
    tb_info_cabo_diam_nom_desc = models.CharField(max_length=11)

    class Meta:
        managed = False
        db_table = 'tb_info_cabos_diam_nominal'


class TbInfoCabosEletrodutoAcoCarbonoGalv(models.Model):
    tb_info_cabo_elet_aco_carb_id = models.AutoField(primary_key=True)
    tb_info_cabo_elet_aco_carb_interno = models.FloatField()
    tb_info_cabo_elet_aco_carb_externo = models.FloatField()
    tb_info_cabo_elet_aco_carb_diam_nominal = models.ForeignKey(TbInfoCabosDiamNominal, models.DO_NOTHING, db_column='tb_info_cabo_elet_aco_carb_diam_nominal')

    class Meta:
        managed = False
        db_table = 'tb_info_cabos_eletroduto_aco_carbono_galv'


class TbTiposMateriaisForca(models.Model):
    tb_tm_fc_id = models.AutoField(primary_key=True)
    tb_tm_fc_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_tm_fc_os')
    tb_tm_fc_area = models.ForeignKey(TbTipicosForcaArea, models.DO_NOTHING, db_column='tb_tm_fc_area')
    tb_tm_fc_nome = models.CharField(max_length=50)
    tb_tm_fc_cod = models.CharField(max_length=15)
    tb_tm_fc_quant = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_tipos_materiais_forca'
        unique_together = (('tb_tm_fc_os', 'tb_tm_fc_nome', 'tb_tm_fc_area'),)


class TbMateriaisForca(models.Model):
    tb_mat_fc_id = models.AutoField(primary_key=True)
    tb_mat_fc_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_mat_fc_id_os')
    tb_mat_fc_id_area = models.ForeignKey(TbTipicosForcaArea, models.DO_NOTHING, db_column='tb_mat_fc_id_area')
    tb_mat_fc_id_tipo_mat = models.ForeignKey('TbTiposMateriaisForca', models.DO_NOTHING, db_column='tb_mat_fc_id_tipo_mat')
    tb_mat_fc_code = models.CharField(max_length=80)
    tb_mat_fc_quant = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_materiais_forca'
        unique_together = (('tb_mat_fc_id_os', 'tb_mat_fc_id_area', 'tb_mat_fc_id_tipo_mat'),)


class TbLstMatTipoMateriais(models.Model):
    tb_lst_mat_tipo_mater_id = models.AutoField(primary_key=True)
    tb_lst_mat_tipo_mater_nome = models.CharField(unique=True, max_length=50)
    tb_lst_mat_tipo_mater_desc = models.CharField(max_length=300, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_tipo_materiais'


class TbLstMatTipoTampas(models.Model):
    tb_lst_mat_tipo_tamp_id = models.AutoField(primary_key=True)
    tb_lst_mat_tipo_tamp_nome = models.CharField(unique=True, max_length=50)
    tb_lst_mat_tipo_tamp_desc = models.CharField(max_length=300, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_tipo_tampas'


class TbLstMatTalas(models.Model):
    tb_lst_mat_t_id = models.AutoField(primary_key=True)
    tb_lst_mat_t_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_lst_mat_t_id_os')
    tb_lst_mat_t_tala = models.CharField(max_length=10)
    tb_lst_mat_t_band_ele = models.CharField(max_length=11)
    tb_lst_mat_t_id_tipo_material = models.ForeignKey('TbLstMatTipoMateriais', models.DO_NOTHING, db_column='tb_lst_mat_t_id_tipo_material', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_talas'
        unique_together = (('tb_lst_mat_t_id_os', 'tb_lst_mat_t_tala', 'tb_lst_mat_t_band_ele', 'tb_lst_mat_t_id_tipo_material'),)


class TbLstMatTalasFiltros(models.Model):
    tb_lst_mat_tf_id = models.AutoField(primary_key=True)
    tb_lst_mat_tf_id_tala = models.ForeignKey(TbLstMatTalas, models.DO_NOTHING, db_column='tb_lst_mat_tf_id_tala')
    tb_lst_mat_tf_code = models.CharField(max_length=80)

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_talas_filtros'
        unique_together = (('tb_lst_mat_tf_id_tala', 'tb_lst_mat_tf_code'),)


class TbLstMatTalasMatsAdc(models.Model):
    tb_lst_mat_talas_mats_adc_id = models.AutoField(primary_key=True)
    tb_lst_mat_talas_mats_adc_id_tala = models.ForeignKey(TbLstMatTalas, models.DO_NOTHING, db_column='tb_lst_mat_talas_mats_adc_id_tala')
    tb_lst_mat_talas_mats_adc_code = models.CharField(max_length=80)
    tb_lst_mat_talas_mats_adc_quant = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_talas_mats_adc'
        unique_together = (('tb_lst_mat_talas_mats_adc_id_tala', 'tb_lst_mat_talas_mats_adc_code'),)


class TbLstMatGMatFilhosFiltros(models.Model):
    tb_lst_mat_g_mat_ff_id = models.AutoField(primary_key=True)
    tb_lst_mat_g_mat_ff_id_ft = models.ForeignKey('TbLstMatGMatFiltros', models.DO_NOTHING, db_column='tb_lst_mat_g_mat_ff_id_ft')
    tb_lst_mat_g_mat_ff_nome = models.CharField(max_length=80)

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_g_mat_filhos_filtros'


class TbLstMatGMatFiltros(models.Model):
    tb_lst_mat_g_mat_ft_id = models.AutoField(primary_key=True)
    tb_lst_mat_g_mat_ft_id_tala = models.ForeignKey('TbLstMatTalas', models.DO_NOTHING, db_column='tb_lst_mat_g_mat_ft_id_tala')
    tb_lst_mat_g_mat_ft_filter_name = models.CharField(max_length=80)
    tb_lst_mat_g_mat_ft_qnt_talas = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_g_mat_filtros'
        unique_together = (('tb_lst_mat_g_mat_ft_id_tala', 'tb_lst_mat_g_mat_ft_filter_name'),)


class TbLstMatDeParaTampas(models.Model):
    tb_lst_mat_dpt_id = models.AutoField(primary_key=True)
    tb_lst_mat_dpt_id_tipo_tamp = models.ForeignKey(TbLstMatTipoTampas, models.DO_NOTHING, db_column='tb_lst_mat_dpt_id_tipo_tamp')
    tb_lst_mat_dpt_band_ele = models.CharField(max_length=11)
    tb_lst_mat_dpt_cod = models.CharField(max_length=80)
    tb_lst_mat_dpt_cod_tampa = models.CharField(max_length=80)
    tb_lst_mat_dpt_presilha = models.CharField(max_length=80)
    tb_lst_mat_dpt_quant = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_lst_mat_de_para_tampas'


class TbVeias(models.Model):
    tb_veias_id = models.AutoField(primary_key=True)
    tb_veias_desc_cores = models.CharField(max_length=200)
    tb_veias_sigla_cores = models.CharField(unique=True, max_length=8)
    tb_veias_check_unipolar = models.IntegerField()
    tb_veias_check_bipolar = models.IntegerField()
    tb_veias_check_tripolar = models.IntegerField()
    tb_veias_check_pentapolar = models.IntegerField()
    tb_veias_check_tetrapolar = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_veias'


class TbGtManageTagsTemplates(models.Model):
    tb_gt_manage_tag_tem_id = models.AutoField(primary_key=True)
    tb_gt_manage_tag_tem_codigo = models.CharField(max_length=50)
    tb_gt_manage_tag_tem_bloco = models.CharField(max_length=50)

    class Meta:
        managed = False
        db_table = 'tb_gt_manage_tags_templates'
        unique_together = (('tb_gt_manage_tag_tem_codigo', 'tb_gt_manage_tag_tem_bloco'),)


class TbPlanoDeCorteArea(models.Model):
    tb_plano_corte_id = models.AutoField(primary_key=True)
    tb_plano_corte_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_plano_corte_id_area')
    tb_plano_corte_disponibilidade = models.CharField(max_length=12)
    tb_plano_corte_bobina_name = models.CharField(max_length=50)
    tb_plano_corte_id_bobina = models.ForeignKey(TbBobinas, models.DO_NOTHING, db_column='tb_plano_corte_id_bobina')
    tb_plano_corte_id_class_isol = models.ForeignKey(TbListClasseIsol, models.DO_NOTHING, db_column='tb_plano_corte_id_class_isol')
    tb_plano_corte_id_isol = models.ForeignKey(TbIsol, models.DO_NOTHING, db_column='tb_plano_corte_id_isol')
    tb_plano_corte_id_sec = models.ForeignKey('TbSecaoNominalCabos', models.DO_NOTHING, db_column='tb_plano_corte_id_sec')
    tb_plano_corte_formacao = models.CharField(max_length=30)
    tb_plano_corte_comprimento = models.FloatField()
    tb_plano_corte_rev = models.IntegerField()
    tb_plano_corte_rev_consolidado = models.IntegerField()
    tb_plano_corte_rev_consolidado_cliente = models.IntegerField(blank=True, null=True)
    tb_plano_corte_status = models.CharField(max_length=11)

    class Meta:
        managed = False
        db_table = 'tb_plano_de_corte_area'
        unique_together = (('tb_plano_corte_bobina_name', 'tb_plano_corte_id_bobina', 'tb_plano_corte_id_class_isol', 'tb_plano_corte_id_isol', 'tb_plano_corte_id_sec', 'tb_plano_corte_formacao', 'tb_plano_corte_rev', 'tb_plano_corte_rev_consolidado'),)


class TbPlanoDeCorteCabos(models.Model):
    tb_plano_corte_cabos_id = models.AutoField(primary_key=True)
    tb_plano_corte_cabos_id_bobina = models.ForeignKey(TbPlanoDeCorteArea, models.DO_NOTHING, db_column='tb_plano_corte_cabos_id_bobina')
    tb_plano_corte_cabos_desc = models.CharField(max_length=100)
    tb_plano_corte_cabos_desc_modif = models.CharField(max_length=100)
    tb_plano_corte_cabos_comp = models.FloatField()
    tb_plano_corte_cabos_rev = models.IntegerField()
    tb_plano_corte_cabos_rev_consolidado = models.IntegerField()
    tb_plano_corte_cabos_rev_consolidado_cliente = models.IntegerField(blank=True, null=True)
    tb_plano_corte_cabos_tc_f_folga = models.IntegerField()
    tb_plano_corte_cabos_id_lig = models.IntegerField()
    tb_plano_corte_cabos_status = models.CharField(max_length=11)

    class Meta:
        managed = False
        db_table = 'tb_plano_de_corte_cabos'
        unique_together = (('tb_plano_corte_cabos_id_bobina', 'tb_plano_corte_cabos_desc', 'tb_plano_corte_cabos_desc_modif', 'tb_plano_corte_cabos_rev', 'tb_plano_corte_cabos_rev_consolidado'),)




class TbPlanoDeCorteCabosLixeira(models.Model):
    tb_plano_corte_cabos_id = models.AutoField(primary_key=True)
    tb_plano_corte_cabos_id_bobina = models.ForeignKey(TbPlanoDeCorteArea, models.DO_NOTHING, db_column='tb_plano_corte_cabos_id_bobina')
    tb_plano_corte_cabos_desc = models.CharField(max_length=100)
    tb_plano_corte_cabos_comp = models.FloatField()
    tb_plano_corte_cabos_status = models.CharField(max_length=11)
    tb_plano_corte_cabos_rev = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_plano_de_corte_cabos_lixeira'


class TbGtFilesTalasChumb(models.Model):
    tb_gt_ftc_id = models.AutoField(primary_key=True)
    tb_gt_ftc_tipo = models.CharField(max_length=11)
    tb_gt_ftc_dir_dwg = models.CharField(max_length=255)
    tb_gt_ftc_img_dwg = models.CharField(max_length=255)
    tb_gt_ftc_rodape_x = models.FloatField()
    tb_gt_ftc_rodape_y = models.FloatField()
    tb_gt_ftc_tabela_x = models.FloatField()
    tb_gt_ftc_tabela_y = models.FloatField()
    tb_gt_ftc_logo_x = models.FloatField()
    tb_gt_ftc_logo_y = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_gt_files_talas_chumb'


class TbImportacaoTerminais(models.Model):
    tb_imp_term_id = models.AutoField(primary_key=True)
    tb_imp_term_id_os = models.OneToOneField('TbOsProjeto', models.DO_NOTHING, db_column='tb_imp_term_id_os')
    tb_imp_term_sec = models.FloatField()
    tb_imp_term_tipo_curto = models.CharField(max_length=20)
    tb_imp_term_tipo_longo = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_importacao_terminais'


class TbGtTalasOs(models.Model):
    tb_gt_t_os_id = models.AutoField(primary_key=True)
    tb_gt_t_os_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_gt_t_os_id_os')
    tb_gt_t_os_id_tala = models.ForeignKey(TbGtFilesTalasChumb, models.DO_NOTHING, db_column='tb_gt_t_os_id_tala')

    class Meta:
        managed = False
        db_table = 'tb_gt_talas_os'


class TbGtChumbsOs(models.Model):
    tb_gt_c_os_id = models.AutoField(primary_key=True)
    tb_gt_c_os_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_gt_c_os_id_os')
    tb_gt_c_os_id_chumb = models.ForeignKey('TbGtFilesTalasChumb', models.DO_NOTHING, db_column='tb_gt_c_os_id_chumb')
    tb_gt_c_os_type = models.CharField(max_length=11, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_gt_chumbs_os'


class TbGtFilesBlocosTipicos(models.Model):
    tb_gfbt_id = models.AutoField(primary_key=True)
    tb_gfbt_tipo = models.CharField(max_length=255)
    tb_gfbt_dir_dwg = models.CharField(max_length=255)
    tb_gfbt_img_dwg = models.CharField(max_length=255)
    tb_gfbt_dist_max_x = models.FloatField(blank=True, null=True)
    tb_gfbt_dist_max_y = models.FloatField(blank=True, null=True)
    tb_gfbt_posicao_insert_x = models.FloatField(blank=True, null=True)
    tb_gfbt_posicao_insert_y = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_gt_files_blocos_tipicos'


class TbGtFilesForca(models.Model):
    tb_gfsf_id = models.AutoField(primary_key=True)
    tb_gfsf_nome = models.CharField(max_length=255, blank=True, null=True)
    tb_gfsf_tipo = models.CharField(max_length=100)
    tb_gfsf_dir_dwg = models.CharField(max_length=255)
    tb_gfsf_img_dwg = models.CharField(max_length=255)
    tb_gfsf_rodape_x = models.FloatField()
    tb_gfsf_rodape_y = models.FloatField()
    tb_gfsf_tabela_x = models.FloatField()
    tb_gfsf_tabela_y = models.FloatField()
    tb_gfsf_logo_x = models.FloatField()
    tb_gfsf_logo_y = models.FloatField()

    class Meta:
        managed = False
        db_table = 'tb_gt_files_forca'


class TbGtTemplates(models.Model):
    tb_gt_tem_id = models.AutoField(primary_key=True)
    tb_gt_tem_file = models.CharField(max_length=255)
    tb_gt_tem_tipico = models.CharField(unique=True, max_length=80)
    tb_gt_tem_img_template = models.CharField(max_length=255)
    tb_gt_tem_x_footer = models.FloatField()
    tb_gt_tem_y_footer = models.FloatField()
    tb_gt_tem_x_table = models.FloatField()
    tb_gt_tem_y_table = models.FloatField()
    tb_gt_tem_x_logo = models.FloatField()
    tb_gt_tem_y_logo = models.FloatField()
    tb_gt_tem_chumbs = models.CharField(max_length=100, blank=True, null=True)
    tb_gt_tem_quant_chumbs = models.IntegerField()
    tb_gt_tem_fixacao = models.CharField(max_length=9, blank=True, null=True)
    tb_gt_tem_vista_planta = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_gt_templates'


class TbGtTemplatesMats(models.Model):
    tb_gt_tem_mt_id = models.AutoField(primary_key=True)
    tb_gt_tem_mt_id_file = models.ForeignKey(TbGtTemplates, models.DO_NOTHING, db_column='tb_gt_tem_mt_id_file')
    tb_gt_tem_mt_id_mat = models.ForeignKey(TbGerenciarTipicosMateriais, models.DO_NOTHING, db_column='tb_gt_tem_mt_id_mat')
    tb_gt_tem_mt_mat_num = models.IntegerField()
    tb_gt_tem_mt_id_gp = models.ForeignKey(TbGerenciarTipicosGrupos, models.DO_NOTHING, db_column='tb_gt_tem_mt_id_gp')
    tb_gt_tem_mt_qnt_gp = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_gt_templates_mats'
        unique_together = (('tb_gt_tem_mt_id_file', 'tb_gt_tem_mt_mat_num', 'tb_gt_tem_mt_id_gp'),)


class TbGtTalasGroup(models.Model):
    tb_gt_ta_gr_id = models.AutoField(primary_key=True)
    tb_gt_ta_gr_id_gt_ftc = models.OneToOneField(TbGtFilesTalasChumb, models.DO_NOTHING, db_column='tb_gt_ta_gr_id_gt_ftc')
    tb_gt_ta_gr_id_gt_gp = models.ForeignKey(TbGerenciarTipicosGrupos, models.DO_NOTHING, db_column='tb_gt_ta_gr_id_gt_gp')

    class Meta:
        managed = False
        db_table = 'tb_gt_talas_group'


class TbRevListaCabos(models.Model):
    tb_rev_lc_id = models.AutoField(primary_key=True)
    tb_rev_lc_id_lig = models.IntegerField()
    tb_rev_lc_id_equip_orig = models.IntegerField(blank=True, null=True)
    tb_rev_lc_id_equip_dest = models.IntegerField(blank=True, null=True)
    tb_rev_lc_circuito = models.CharField(max_length=100)
    tb_rev_lc_circuito_alt = models.CharField(max_length=100)
    tb_rev_lc_potencia = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_tensao = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_bobina = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_classe_isolacao = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_tipo_isolacao_cabo = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_formacao = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_secao = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_veia = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_origem = models.CharField(max_length=100)
    tb_rev_lc_destino = models.CharField(max_length=100)
    tb_rev_lc_cub_gav_orig = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_cub_gav_dest = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_distancia = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_regua_origem = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_regua_destino = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_borne_origem = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_borne_destino = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_rota = models.TextField(blank=True, null=True)
    tb_rev_lc_notas = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_nome_aba = models.CharField(max_length=100, blank=True, null=True)
    tb_rev_lc_rev_lista = models.IntegerField(blank=True, null=True)
    tb_rev_lc_rev_consolidado = models.IntegerField()
    tb_rev_lc_datetime = models.DateTimeField()
    tb_rev_lc_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_rev_lc_id_area')
    tb_rev_lc_id_os = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_rev_lc_id_os')

    FIELDS_TO_COMPARE = ['tb_rev_lc_circuito_alt', 'tb_rev_lc_tensao', 'tb_rev_lc_bobina', 'tb_rev_lc_classe_isolacao',
                         'tb_rev_lc_formacao', 'tb_rev_lc_secao', 'tb_rev_lc_veia', 'tb_rev_lc_origem',
                         'tb_rev_lc_destino', 'tb_rev_lc_cub_gav_orig', 'tb_rev_lc_cub_gav_dest', 'tb_rev_lc_distancia',
                         'tb_rev_lc_regua_origem', 'tb_rev_lc_regua_destino', 'tb_rev_lc_borne_destino',
                         'tb_rev_lc_borne_origem', 'tb_rev_lc_rota', 'tb_rev_lc_notas', 'tb_rev_lc_nome_aba']

    class Meta:
        managed = False
        db_table = 'tb_rev_lista_cabos'
        unique_together = (('tb_rev_lc_id_area', 'tb_rev_lc_id_lig', 'tb_rev_lc_circuito_alt', 'tb_rev_lc_rev_consolidado'),)

    def __eq__(self, other_object):
        if not isinstance(other_object, TbRevListaCabos):
            return False

        for field_name in self.FIELDS_TO_COMPARE:
            if str(getattr(self, field_name)) != str(getattr(other_object, field_name)):
                return False
        return True


class TbArquivosPontoConsolidacaoListaCabos(models.Model):
    tb_arq_con_lc_id = models.AutoField(primary_key=True)
    tb_arq_con_lc_id_os = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_arq_con_lc_id_os')
    tb_arq_con_lc_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_arq_con_lc_id_area')
    tb_arq_con_lc_rev_consolidacao = models.IntegerField()
    tb_arq_con_lc_path_file = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_arquivos_ponto_consolidacao_lista_cabos'
        unique_together = (('tb_arq_con_lc_rev_consolidacao', 'tb_arq_con_lc_id_area'),)


class TbGpBandElet(models.Model):
    tb_gp_be_id = models.AutoField(primary_key=True)
    tb_gp_be_id_gt_ftc = models.OneToOneField(TbGtFilesTalasChumb, models.CASCADE, db_column='tb_gp_be_id_gt_ftc')
    tb_gp_be_id_gps_band = models.ForeignKey(TbGerenciarTipicosGpsBandejas, models.CASCADE, db_column='tb_gp_be_id_gps_band')

    class Meta:
        managed = False
        db_table = 'tb_gp_band_elet'


class TbGpMatBandElet(models.Model):
    tb_gp_mbe_id = models.AutoField(primary_key=True)
    tb_gp_mbe_id_gt_be = models.ForeignKey(TbGpBandElet, models.CASCADE, db_column='tb_gp_mbe_id_gt_be')
    tb_gp_mbe_item_number = models.IntegerField(blank=True, null=True)
    tb_gp_mbe_id_gt_mat = models.ForeignKey(TbGerenciarTipicosMateriais, models.DO_NOTHING, db_column='tb_gp_mbe_id_gt_mat')

    class Meta:
        managed = False
        db_table = 'tb_gp_mat_band_elet'



class TbDiagramaInterligacaoBorne(models.Model):
    tb_dim_borne_id = models.AutoField(primary_key=True)
    tb_dim_borne_funcao = models.ForeignKey('TbFuncaoOs', models.DO_NOTHING, db_column='tb_dim_borne_funcao')
    tb_dim_borne_tipo = models.CharField(max_length=10)
    tb_dim_borne_regua = models.CharField(max_length=10, blank=True, null=True)
    tb_dim_borne_cor = models.CharField(max_length=10)
    tb_dim_borne_nome = models.CharField(max_length=10)
    tb_dim_borne_formacao = models.CharField(max_length=20)

    class Meta:
        managed = False
        db_table = 'tb_diagrama_interligacao_borne'


class TbCoordenadasInsercaoBornes(models.Model):
    tb_cib_id = models.AutoField(primary_key=True)
    tb_cib_eqp = models.CharField(max_length=100)
    tb_cib_origem_x = models.CharField(max_length=10)
    tb_cib_origem_y = models.CharField(max_length=10)
    tb_cib_destino_x = models.CharField(max_length=10)
    tb_cib_destino_y = models.CharField(max_length=10)

    class Meta:
        managed = False
        db_table = 'tb_coordenadas_insercao_bornes'


class TbCabecalhoDin(models.Model):
    tb_cabe_din_id = models.AutoField(primary_key=True)
    tb_cabe_din_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_cabe_din_id_os_p')
    tb_cabe_din_id_eq_ele = models.ForeignKey('TbEquipEletric', models.DO_NOTHING, db_column='tb_cabe_din_id_eq_ele')
    tb_cabe_din_num_a1 = models.CharField(max_length=255)
    tb_cabe_din_rev_a1 = models.CharField(max_length=255)
    tb_cabe_din_num_cliente = models.CharField(max_length=255)
    tb_cabe_din_rev_cliente = models.CharField(max_length=255)
    tb_cabe_din_desc_doc = models.CharField(max_length=255)
    tb_cabe_din_desc_area = models.CharField(max_length=255)
    tb_cabe_din_diag_func = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_cabecalho_din'
        unique_together = (('tb_cabe_din_id_os_p', 'tb_cabe_din_id_eq_ele'),)


class TbDadosDocumentosListaCabos(models.Model):
    tb_ddlc_id = models.AutoField(primary_key=True)
    tb_ddlc_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_ddlc_id_area', unique=True)
    tb_ddlc_n_doc_a1 = models.CharField(max_length=200)
    tb_ddlc_n_doc_cliente = models.CharField(max_length=200, blank=True, null=True)
    tb_ddlc_n_rev_a1 = models.CharField(max_length=10, blank=True, null=True)
    tb_ddlc_n_rev_cliente = models.CharField(max_length=10, blank=True, null=True)
    tb_ddlc_path_capa = models.TextField(blank=True, null=True)
    tb_ddlc_path_templates = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_dados_documentos_lista_cabos'


class TbDadosDocumentosListaMaterial(models.Model):
    tb_ddlm_id = models.AutoField(primary_key=True)
    tb_ddlm_id_area = models.ForeignKey('TbArea', models.CASCADE, db_column='tb_ddlm_id_area')
    tb_ddlm_n_doc_a1 = models.CharField(max_length=200)
    tb_ddlm_n_doc_cliente = models.CharField(max_length=200, blank=True, null=True)
    tb_ddlm_n_rev_a1 = models.CharField(max_length=10, blank=True, null=True)
    tb_ddlm_n_rev_cliente = models.CharField(max_length=10, blank=True, null=True)
    tb_ddlm_path_capa = models.TextField(blank=True, null=True)
    tb_ddlm_path_templates_abas = models.TextField(blank=True, null=True)
    tb_ddlm_path_templates = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_dados_documentos_lista_material'
        unique_together = (('tb_ddlm_id_area', 'tb_ddlm_n_doc_a1'),)


class TbAcessoriosNamesOs(models.Model):
    tb_ac_name_os_id = models.AutoField(primary_key=True)
    tb_ac_name_os_id_ac_name = models.ForeignKey('TbAcessoriosNamesStandard', models.DO_NOTHING, db_column='tb_ac_name_os_id_ac_name')
    tb_ac_name_os_id_acess = models.ForeignKey(TbAcessorios, models.DO_NOTHING, db_column='tb_ac_name_os_id_acess')
    tb_ac_name_os_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_ac_name_os_id_os_p')
    tb_ac_name_os_altura = models.FloatField()
    tb_ac_name_os_largura = models.FloatField()
    tb_ac_name_os_img = models.CharField(max_length=255)
    tb_ac_name_os_path = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_acessorios_names_os'


class TbAcessoriosNamesStandard(models.Model):
    tb_ac_name_id = models.AutoField(primary_key=True)
    tb_ac_name_std = models.CharField(unique=True, max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_acessorios_names_standard'


class TbEquipamentosNamesOs(models.Model):
    tb_equip_name_os_id = models.AutoField(primary_key=True)
    tb_equip_name_os_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_equip_name_os_id_os_p')
    tb_equip_name_os_id_fg = models.ForeignKey('TbFuncaoGeral', models.DO_NOTHING, db_column='tb_equip_name_os_id_fg')
    tb_equip_name_fg_name_resul = models.CharField(max_length=255)
    tb_equip_name_img = models.TextField()
    tb_equip_name_os_path = models.TextField()

    class Meta:
        managed = False
        db_table = 'tb_equipamentos_names_os'
        unique_together = (('tb_equip_name_os_id_os_p', 'tb_equip_name_os_id_fg', 'tb_equip_name_fg_name_resul'),)


class TbSinaisNamesOs(models.Model):
    tb_sig_name_os_id = models.AutoField(primary_key=True)
    tb_sig_name_os_id_os_p = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_sig_name_os_id_os_p')
    tb_sig_name_os_id_fg = models.ForeignKey(TbFuncaoGeral, models.DO_NOTHING, db_column='tb_sig_name_os_id_fg')
    tb_sig_name_img = models.TextField()
    tb_sig_name_os_path = models.TextField()

    class Meta:
        managed = False
        db_table = 'tb_sinais_names_os'
        unique_together = (('tb_sig_name_os_id_os_p', 'tb_sig_name_os_id_fg'),)


class TbTemplatesNamesDiStandard(models.Model):
    tb_template_name_id = models.AutoField(primary_key=True)
    tb_template_name_std = models.CharField(unique=True, max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_templates_names_di_standard'


class TbTempletesDiNamesOs(models.Model):
    tb_templete_name_os_id = models.AutoField(primary_key=True)
    tb_templete_name_id_os_p = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_templete_name_id_os_p')
    tb_template_name_id_templates_di_names_os = models.ForeignKey(TbTemplatesNamesDiStandard, models.DO_NOTHING, db_column='tb_template_name_id_templates_di_names_os')
    tb_templete_name_os_path = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_templetes_di_names_os'
        unique_together = (('tb_templete_name_id_os_p', 'tb_template_name_id_templates_di_names_os'),)



class TbTempletesGeralDiOs(models.Model):
    tb_temp_geral_di_os_id = models.AutoField(primary_key=True)
    tb_temp_geral_di_os_id_os_p = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_temp_geral_di_os_id_os_p')
    tb_temp_geral_di_tipo = models.CharField(max_length=12)
    tb_temp_geral_di_os_path = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_templetes_geral_di_os'
        unique_together = (('tb_temp_geral_di_os_id_os_p', 'tb_temp_geral_di_tipo'),)

class TbStatusGeracaoCaboFile(models.Model):
    tb_sgcf_id = models.AutoField(primary_key=True)
    tb_sgcf_id_os_p = models.ForeignKey(TbOsProjeto, models.DO_NOTHING, db_column='tb_sgcf_id_os_p')
    tb_sgcf_id_area = models.ForeignKey(TbArea, models.DO_NOTHING, db_column='tb_sgcf_id_area')
    tb_sgcf_path_file = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_status_geracao_cabo_file'
        unique_together = (('tb_sgcf_id_os_p', 'tb_sgcf_id_area'),)

class TbTempletesGeralDiOsCoordenadas(models.Model):
    tb_temp_geral_di_os_coord_id = models.AutoField(primary_key=True)
    tb_temp_geral_di_os_coord_di_temp_geral_di_os = models.OneToOneField(TbTempletesGeralDiOs, models.DO_NOTHING, db_column='tb_temp_geral_di_os_coord_di_temp_geral_di_os')
    tb_temp_geral_di_os_coord_id_x = models.FloatField(blank=True, null=True)
    tb_temp_geral_di_os_coord_id_y = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_templetes_geral_di_os_coordenadas'


class TbDinNotesCards(models.Model):
    tb_din_notes_cards_id = models.AutoField(primary_key=True)
    tb_din_notes_cards_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_din_notes_cards_id_os_p', blank=True, null=True)
    tb_din_notes_cards_text = models.TextField(blank=True, null=True)
    tb_din_notes_cards_general = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_din_notes_cards'

class TbDinInfoBornes(models.Model):
    tb_din_inf_bor_id = models.AutoField(primary_key=True)
    tb_din_inf_bor_id_funcao_os = models.ForeignKey('TbFuncaoOs', models.DO_NOTHING, db_column='tb_din_inf_bor_id_funcao_os')
    tb_din_inf_bor_orig_dest = models.CharField(max_length=7)
    tb_din_inf_bor_veia_cor = models.CharField(max_length=255)
    tb_din_inf_bor_indice_borne = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_din_info_bornes'

class TbDadosDocumentosPlanoDeCorte(models.Model):
    tb_ddpc_id = models.AutoField(primary_key=True)
    tb_ddpc_id_area = models.OneToOneField(TbArea, models.DO_NOTHING, db_column='tb_ddpc_id_area')
    tb_ddpc_n_doc_a1 = models.CharField(max_length=200)
    tb_ddpc_n_doc_cliente = models.CharField(max_length=200, blank=True, null=True)
    tb_ddpc_n_rev_a1 = models.CharField(max_length=10, blank=True, null=True)
    tb_ddpc_n_rev_cliente = models.CharField(max_length=10, blank=True, null=True)
    tb_ddpc_path_capa = models.TextField(blank=True, null=True)
    tb_ddpc_path_templates = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_dados_documentos_plano_de_corte'

class TbMapSistemAmountBorne(models.Model):
    tb_map_sis_amo_bor_id = models.AutoField(primary_key=True)
    tb_map_sis_amo_bor_sistem = models.CharField(max_length=10)
    tb_map_sis_amo_bor_amount = models.CharField(max_length=1)
    tb_map_sis_amo_bor_voltage_level = models.CharField(max_length=2)
    tb_map_sis_amo_bor_phase_type = models.CharField(max_length=10)
    tb_map_sis_amo_bor_type_current = models.CharField(max_length=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_map_sistem_amount_borne'




# ----------------------------------------------------------------------------------------------------------------------
# BORNES
class TbInfoSistema(models.Model):
    tb_inf_sis_id = models.AutoField(primary_key=True)
    tb_inf_sis_sistema = models.CharField(max_length=10)
    tb_inf_sis_formacao = models.CharField(max_length=10, blank=True, null=True)
    tb_inf_sis_quant_vias = models.CharField(max_length=1)
    tb_inf_sis_nivel_tensao = models.CharField(max_length=2)
    tb_inf_sis_fase_tipo = models.CharField(max_length=10)
    tb_inf_sis_corrente_tipo = models.CharField(max_length=2)
    tb_inf_sis_terra = models.IntegerField()
    tb_inf_sis_neutro = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'tb_info_sistema'


class TbCadastroBornesOs(models.Model):
    id = models.AutoField(primary_key=True, db_column='tb_cadas_bor_os_id')
    id_cadas_reg = models.ForeignKey('TbCadastroReguasOs', models.DO_NOTHING, db_column='tb_cadas_bor_os_id_cadas_reg')
    cod_orig = models.CharField(max_length=100, db_column='tb_cadas_bor_os_cod_orig')
    cod_dest = models.CharField(max_length=100, db_column='tb_cadas_bor_os_cod_dest')
    cor_via = models.CharField(max_length=100, db_column='tb_cadas_bor_os_cor_via')

    class Meta:
        managed = False
        db_table = 'tb_cadastro_bornes_os'


class TbCadastroReguasOs(models.Model):
    id = models.AutoField(primary_key=True, db_column='tb_cadas_reg_id')
    id_fg = models.ForeignKey('TbFuncaoGeral', models.DO_NOTHING, db_column='tb_cadas_reg_id_fg')
    a1_mat_code = models.CharField(max_length=100, db_column='tb_cadas_reg_a1_mat_code')
    cod_orig = models.CharField(max_length=100, db_column='tb_cadas_reg_cod_orig')
    cod_dest = models.CharField(max_length=100, db_column='tb_cadas_reg_cod_dest')
    tipo_form_categoria = models.CharField(max_length=10, db_column='tb_cadas_reg_tipo_form_categoria')
    utilidade_cabo = models.CharField(max_length=6, db_column='tb_cadas_reg_utilidade_cabo')

    class Meta:
        managed = False
        db_table = 'tb_cadastro_reguas_os'
        unique_together = (('id_fg', 'a1_mat_code', 'utilidade_cabo'),)
    


class TbCadastroReguaBornesDwg(models.Model):
    tb_cadas_reg_bor_id = models.BigAutoField(primary_key=True)
    tb_cadas_reg_bor_id_os_p = models.ForeignKey('TbOsProjeto', models.DO_NOTHING, db_column='tb_cadas_reg_bor_id_os_p')
    tb_cadas_reg_bor_type = models.CharField(max_length=5, blank=True, null=True)
    tb_cadas_reg_bor_altura = models.FloatField()
    tb_cadas_reg_borg_comprimento = models.FloatField()
    tb_cadas_reg_bor_path = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'tb_cadastro_regua_bornes_dwg'
        unique_together = (('tb_cadas_reg_bor_id_os_p', 'tb_cadas_reg_bor_type'),)
 
# ----------------------------------------------------------------------------------------------------------------------





# ----------------------------------------------------------------------------------------------------------------------
# CELERY TASKS PAINEL
class TbQueueTaskCelery(models.Model):

    STATUS_CHOICES = (('PENDING', 'Na Fila'),
                      ('STARTED', 'Executando'),
                      ('SUCCESS', 'Concluído'),
                      ('FAILURE', 'Falha'),
                      ('REVOKED', 'Cancelado'),)

    TYPE_CHOICES = (
        ('HEAVY', 'Pesado (DWG)'),
        ('LIGHT', 'Leve (Padrão)'),)

    id = models.AutoField(primary_key=True, db_column='tb_que_tas_cel_id')
    task_id = models.CharField(unique=True, max_length=255, db_column='tb_que_tas_cel_task_id')
    task_name = models.CharField(max_length=255, db_column='tb_que_tas_cel_name')
    user_id = models.IntegerField(db_column='tb_que_tas_cel_id_user')
    user_name = models.CharField(max_length=255, blank=True, null=True, db_column='tb_que_tas_cel_user_name')
    os_num = models.CharField(max_length=50, blank=True, null=True, db_column='tb_que_tas_cel_os_num')
    area_num = models.CharField(max_length=50, blank=True, null=True, db_column='tb_que_tas_cel_area')
    status = models.CharField(max_length=20, db_column='tb_que_tas_cel_status', choices=STATUS_CHOICES, default='PENDING')
    worker_queue = models.CharField(max_length=50, blank=True, null=True, db_column='tb_que_tas_cel_worker_queue')
    type1 = models.CharField(max_length=5, blank=True, null=True, choices=TYPE_CHOICES, default='LIGHT', db_column='tb_que_tas_cel_type')
    created_at = models.DateTimeField(db_column='tb_que_tas_cel_created_at', auto_now_add=True)
    started_at = models.DateTimeField(blank=True, null=True, db_column='tb_que_tas_cel_started_at')
    finished_at = models.DateTimeField(blank=True, null=True, db_column='tb_que_tas_cel_finished_at')
    result = models.TextField(blank=True, null=True, db_column='tb_que_tas_cel_result')

    class Meta:
        managed = False
        db_table = 'tb_queue_task_celery'

    def __str__(self):
        return f"{self.task_name} - {self.status}"
# ----------------------------------------------------------------------------------------------------------------------
