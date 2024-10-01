from django.db import models
from tubulacao.models import TbStatus, TbPipePart
from a1hub.models import TbServiceOrder, TbPerson
from datetime import datetime
from django.core.files.storage import FileSystemStorage


####################################Tabelas controladas Flexbilidade#################################################
def group_based_upload_to(instance, filename):
    return "OS_{}/Sistema_{}/Rev_{}/Reports/{}".format(instance.tb_frf_sys.tb_sf_id_so.tb_so_num,
                                                       instance.tb_frf_sys.tb_sf_name, instance.tb_frf_sys.tb_sf_rev,
                                                       filename)




def upload_to_cii(instance, filename):
    return "OS_{}/Sistema_{}/Rev_{}/PD2CII/{}".format(instance.tb_pdf_id_sf.tb_sf_id_so.tb_so_num,
                                                      instance.tb_pdf_id_sf.tb_sf_name, instance.tb_pdf_id_sf.tb_sf_rev,
                                                      filename)


def upload_to_isometrico(instance, filename):
    return "OS_{}/Sistema_{}/Rev_{}/Isometricos/{}".format(instance.tb_pdf_id_sf.tb_sf_id_so.tb_so_num,
                                                           instance.tb_pdf_id_sf.tb_sf_name,
                                                           instance.tb_pdf_id_sf.tb_sf_rev, filename)


def upload_to_cii_wsf(instance, filename):
    return "OS_{}/Sistema_{}/Rev_{}/PD2CII/{}".format(instance.tb_wsf_id_sf.tb_sf_id_so.tb_so_num,
                                                      instance.tb_wsf_id_sf.tb_sf_name, instance.tb_wsf_id_sf.tb_sf_rev,
                                                      filename)


def upload_to_isometrico_wsf(instance, filename):
    return "OS_{}/Sistema_{}/Rev_{}/Isometricos/{}".format(instance.tb_wsf_id_sf.tb_sf_id_so.tb_so_num,
                                                           instance.tb_wsf_id_sf.tb_sf_name,
                                                           instance.tb_wsf_id_sf.tb_sf_rev, filename)


folder = "//carvalho/eng/APL/FLEX/SISTEMA_REQ"
fs = FileSystemStorage(location=folder)


class Infoimports(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    os = models.TextField(db_column='OS', blank=True, null=True)  # Field name made lowercase.
    sistema = models.TextField(db_column='Sistema', blank=True, null=True)  # Field name made lowercase.
    revisão = models.TextField(db_column='Revisão', blank=True, null=True)  # Field name made lowercase.
    dataenvio = models.DateTimeField(db_column='DataEnvio', blank=True)  # Field name made lowercase.
    NodeReferenciaDeslocamento = models.IntegerField(db_column='NodeReferenciaDeslocamento', blank=True)
    ReferenciaDeslocamentoX = models.FloatField(db_column='ReferenciaDeslocamentoX', default=0)
    ReferenciaDeslocamentoY = models.FloatField(db_column='ReferenciaDeslocamentoY', default=0)
    ReferenciaDeslocamentoZ = models.FloatField(db_column='ReferenciaDeslocamentoZ', default=0)
    CasoOperacaoSelecionado = models.CharField(db_column='CasoOperacaoSelecionado', max_length=100)
    DeslocamentoX = models.FloatField(db_column='DeslocamentoX', default=0)
    DeslocamentoY = models.FloatField(db_column='DeslocamentoY', default=0)
    DeslocamentoZ = models.FloatField(db_column='DeslocamentoZ', default=0)

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'InfoImports'



class TbSystemFlex(models.Model):
    tb_sf_id = models.AutoField(primary_key=True)
    tb_sf_id_inim = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='tb_sf_id_inim', blank=True, null=True)
    tb_sf_name = models.CharField(max_length=10)
    tb_sf_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_sf_id_so')
    tb_sf_rev = models.IntegerField()
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_system_flex'
        unique_together = (('tb_sf_name', 'tb_sf_id_so', 'tb_sf_rev'),)

class TbItensTabelaRelatorio(models.Model):
    tb_itr_id = models.AutoField(primary_key=True)
    tb_itr_id_inim = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='tb_itr_id_inim', blank=True, null=True)
    tb_itr_pos_x = models.FloatField(db_column='tb_itr_pos_x', default=0)
    tb_itr_pos_y = models.FloatField(db_column='tb_itr_pos_y', default=0)
    tb_itr_pos_z = models.FloatField(db_column='tb_itr_pos_z', default=0)
    tb_itr_rev_flex = models.CharField(max_length=45)
    tb_itr_n_imagem = models.CharField(max_length=45)
    tb_itr_disciplina = models.CharField(max_length=100)
    tb_itr_comentario = models.TextField()
    tb_itr_tipico_sugerido = models.CharField(max_length=50)
    tb_itr_prioridade = models.CharField(max_length=45)
    tb_itr_observacao = models.TextField()
    tb_itr_responsavel_id = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_itr_responsavel_id', blank=True, null=True)
    tb_itr_data_atendido = models.DateField()
    tb_itr_id_sistema = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, db_column='tb_itr_id_sistema', blank=True, null=True)
    tb_itr_node_caesar = models.IntegerField()
    tb_itr_id_relatorio = models.IntegerField()
    objects: models.Manager()

    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_itens_tabela_relatorios'

class InfoimportsAgenda(models.Model):
    InfoImportsAgenda_id = models.AutoField(db_column='InfoImportsAgenda_id', primary_key=True)  # Field name made lowercase.
    InfoImportsAgenda_DataEfetuado = models.DateField(db_column='InfoImportsAgenda_DataEfetuado', blank=True)  # Field name made lowercase.
    InfoImportsAgenda_Operacao = models.CharField(db_column='InfoImportsAgenda_Operacao', max_length=100)
    InfoImportsAgenda_id_inim = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='InfoImportsAgenda_id_inim', blank=True, null=True)
    InfoImportsAgenda_id_sf = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, db_column='InfoImportsAgenda_id_sf')
    
    
    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'infoimportsagenda'

class TbFlexSoStatus(models.Model):
    tb_flex_so_st_id = models.AutoField(primary_key=True)
    tb_flex_so_st_stt = models.CharField(max_length=45, blank=True, null=True)
    tb_flex_so_st_desc = models.CharField(max_length=100, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_flex_so_status'


class TbFlexActiveSO(models.Model):
    tb_faso_id = models.AutoField(primary_key=True)
    tb_faso_os = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_faso_os')
    tb_faso_id_stt_os = models.ForeignKey(TbFlexSoStatus, models.DO_NOTHING, db_column='tb_faso_id_stt_os')
    tb_faso_dt_fim = models.DateField(db_column='tb_faso_dt_fim')
    tb_faso_meta_horas_linha = models.FloatField(db_column='tb_faso_meta_horas_linha', default=4.0) #Valor padrão indicado por JB
    tb_faso_meta_qualidade = models.FloatField(db_column='tb_faso_meta_qualidade', default=92) #92 é a média do índice aplicado pela Ana em algumas OSs
    tb_faso_meta_frequencia = models.FloatField(db_column='tb_faso_meta_frequencia', default=3) #3 Hz como padrão
    tb_faso_meta_criterios = models.FloatField(db_column='tb_faso_meta_criterios', default=0)
    tb_faso_meta_estudos = models.FloatField(db_column='tb_faso_meta_estudos', default=0)
    tb_faso_meta_lista_molas = models.FloatField(db_column='tb_faso_meta_lista_molas', default=0)
    tb_faso_meta_lista_linhas = models.FloatField(db_column='tb_faso_meta_lista_linhas', default=0)
    tb_faso_meta_lista_juntas = models.FloatField(db_column='tb_faso_meta_lista_juntas', default=0)
    tb_faso_meta_memoriais = models.FloatField(db_column='tb_faso_meta_memoriais', default=0)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_flex_active_so'


class TbFlexUserOS(models.Model):
    tb_flx_uos_id = models.AutoField(primary_key=True)
    tb_flx_uos_user = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_flx_uos_user')
    tb_flx_uos_aos_id = models.ForeignKey(TbFlexActiveSO, models.DO_NOTHING, db_column='tb_flx_uos_aos_id')
    tb_flx_uos_admin = models.IntegerField(blank=True, null=True, db_column='tb_flx_uos_admin')
    tb_flx_uos_tub_req_ace = models.IntegerField(default=0, blank=True, null=True, db_column='tb_flx_uos_tub_req_ace') # usuário de tubulação (ctrl>2) escolhe receber e-mail quando a requisição é aceita
    tb_flx_uos_tub_req_rej = models.IntegerField(default=1, blank=True, null=True, db_column='tb_flx_uos_tub_req_rej') # usuário de tubulação (ctrl>2) escolhe receber e-mail quando a requisição é rejeitada
    tb_flx_uos_tub_req_areas = models.TextField(blank=True, null=True, db_column='tb_flx_uos_tub_req_areas') # armazena o id das áreas que o usuário deseja receber e-mail
    tb_flx_uos_flex_req_ace = models.IntegerField(default=0, blank=True, null=True, db_column='tb_flx_uos_flex_req_ace') # usuário de flexibilidade (ctrl<3) escolhe receber e-mail quando aceitar uma requisição
    tb_flx_uos_flex_req_rej = models.IntegerField(default=0, blank=True, null=True, db_column='tb_flx_uos_flex_req_rej') # usuário de flexibilidade (ctrl<3) escolhe receber e-mail quando rejeitar uma requisição
    tb_flx_uos_flex_req_email = models.IntegerField(default=0, blank=True, null=True, db_column='tb_flx_uos_flex_req_email') # usuário de flexibilidade (ctrl<3) escolhe receber e-mail quando há uma nova requisição
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_flex_user_os'


class FilesReportFlex(models.Model):
    tb_frf_id = models.AutoField(db_column='tb_frf_id', primary_key=True)
    tb_frf_sys = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, db_column='tb_frf_sys', blank=True, null=True)
    tb_frf_desc = models.TextField(db_column='tb_frf_desc', blank=True, null=True)
    tb_frf_pers = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_frf_pers', blank=True, null=True)
    tb_frf_file = models.FileField(upload_to=group_based_upload_to, storage=fs, db_column='tb_frf_file', blank=True,
                                   null=True)
    tb_frf_dt_up = models.DateTimeField(db_column='tb_frf_dt_up', blank=True, null=True)

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_files_report_flex'


class TbPipeFlex(models.Model):
    tb_pf_id = models.AutoField(primary_key=True)
    tb_pf_id_sf = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, db_column='tb_pf_id_sf')
    tb_pf_id_pp = models.ForeignKey(TbPipePart, models.DO_NOTHING, db_column='tb_pf_id_pp', blank=True, null=True)
    tb_pf_tag_flex = models.CharField(max_length=50)
    tb_pf_design_temperature = models.FloatField(blank=True, null=True, default=None)
    tb_pf_design_pressure = models.FloatField(max_length=5, blank=True, null=True, default=None)
    tb_pf_operation_temperature = models.FloatField(max_length=5, blank=True, null=True, default=None)
    tb_pf_operation_pressure = models.FloatField(max_length=5, blank=True, null=True, default=None)
    tb_pf_test_pressure = models.FloatField(max_length=5, blank=True, null=True, default=None)
    tb_pf_remark = models.CharField(max_length=150, blank=True, null=True)
    tb_pf_area = models.CharField(max_length=50)
    tb_pf_id_st = models.ForeignKey(TbStatus, models.DO_NOTHING, db_column='tb_pf_id_st')
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_flex'
        unique_together = (('tb_pf_id_sf', 'tb_pf_tag_flex'),)


class TbSystemFlexTime(models.Model):
    tb_sft_id = models.AutoField(primary_key=True)
    tb_sft_id_st = models.ForeignKey(TbStatus, models.DO_NOTHING, db_column='tb_sft_id_st')
    tb_sft_id_sf = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, db_column='tb_sft_id_sf')
    tb_sft_time_update = models.DateTimeField()
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_system_flex_time'
        unique_together = (('tb_sft_id_st', 'tb_sft_id_sf'),)


class TbPipeFlexTime(models.Model):
    id = models.AutoField(primary_key=True, db_column='tb_pft_id')
    tb_pft_id_st = models.ForeignKey(TbStatus, models.DO_NOTHING, db_column='tb_pft_id_st')
    tb_pft_id_pf = models.ForeignKey(TbPipeFlex, models.DO_NOTHING, db_column='tb_pft_id_pf')
    tb_pft_time_update = models.DateTimeField(db_column='tb_pft_time_update')
    tb_pft_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_pft_id_so')
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_flex_time'


class TbHourPersonFlex(models.Model):
    tb_hpf_id = models.AutoField(primary_key=True)
    tb_hpf_id_sf = models.ForeignKey('TbSystemFlex', models.DO_NOTHING, db_column='tb_hpf_id_sf')
    tb_hpf_id_per = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_hpf_id_per')
    tb_hpf_hour = models.FloatField()
    tb_hpf_dt_insert = models.DateField()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_hour_person_flex'
        unique_together = (('tb_hpf_id_sf', 'tb_hpf_id_per', 'tb_hpf_hour'),)


class TbWorkSystemFlex(models.Model):
    tb_wsf_id = models.AutoField(primary_key=True)
    tb_wsf_id_sf = models.OneToOneField(TbSystemFlex, models.DO_NOTHING, db_column='tb_wsf_id_sf')
    tb_wsf_conn_sf = models.TextField(blank=True, null=True)
    tb_wsf_total_lines = models.IntegerField(blank=True, null=True)
    tb_wsf_calc_lines = models.IntegerField(blank=True, null=True)
    tb_wsf_id_per_request = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_wsf_id_per_request',
                                              blank=True, null=True, related_name='person_request')
    tb_wsf_id_per_resp_analyze = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_wsf_id_per_resp_analyze',
                                                   blank=True, null=True, related_name='person_resp_analyze')
    tb_wsf_observ = models.TextField(blank=True, null=True)
    tb_wsf_rework = models.CharField(max_length=50, blank=True, null=True)
    tb_wsf_hyd = models.FloatField(null=True, default=0.0)
    tb_wsf_sus = models.FloatField(null=True, default=0.0)
    tb_wsf_exp = models.FloatField(null=True, default=0.0)
    tb_wsf_freq_1 = models.FloatField(null=True, default=0.0)
    tb_wsf_ope = models.FloatField(null=True, default=0.0)
    tb_wsf_notes = models.TextField(blank=True, null=True)
    tb_wsf_link = models.CharField(max_length=1024, blank=True, null=True)
    tb_wsf_path_iso = models.FileField(upload_to=upload_to_isometrico_wsf, storage=fs, db_column='tb_wsf_path_iso',
                                       blank=True, null=True)
    tb_wsf_path_pd2 = models.FileField(upload_to=upload_to_cii_wsf, storage=fs, db_column='tb_wsf_path_pd2', blank=True,
                                       null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_work_system_flex'


class TbStatusPendencyFlex(models.Model):
    tb_spf_id = models.AutoField(primary_key=True)
    tb_spf_name = models.CharField(unique=True, max_length=50, blank=True, null=True)
    tb_spf_desc = models.CharField(max_length=500, blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_status_pendency_flex'


class TbPendencyFlex(models.Model):
    tb_pdf_id = models.AutoField(primary_key=True)
    tb_pdf_id_sf = models.OneToOneField('TbSystemFlex', models.DO_NOTHING, db_column='tb_pdf_id_sf')
    tb_pdf_path_iso = models.FileField(upload_to=upload_to_isometrico, storage=fs, db_column='tb_pdf_path_iso',
                                       blank=True, null=True)
    tb_pdf_path_pd2 = models.FileField(upload_to=upload_to_cii, storage=fs, db_column='tb_pdf_path_pd2', blank=True,
                                       null=True)
    tb_pdf_demand = models.CharField(max_length=20)
    tb_pdf_lines_alter = models.TextField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pendency_flex'


class TbPendencyFlexLogs(models.Model):
    tb_pdf_log_id = models.AutoField(primary_key=True)
    tb_pdf_log_id_spf = models.ForeignKey('TbStatusPendencyFlex', models.DO_NOTHING, db_column='tb_pdf_log_id_spf')
    tb_pdf_log_id_pdf = models.ForeignKey(TbPendencyFlex, models.DO_NOTHING, db_column='tb_pdf_log_id_pdf')
    tb_pdf_log_id_per_request = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_pdf_log_id_per_request',
                                                  related_name='per_request')
    tb_pdf_log_time_request = models.DateTimeField()
    tb_pdf_log_obs_request = models.TextField(blank=True, null=True)
    tb_pdf_log_id_per_solver = models.ForeignKey('TbPerson', models.DO_NOTHING, db_column='tb_pdf_log_id_per_solver',
                                                 blank=True, null=True, related_name='per_solver')
    tb_pdf_log_time_solver = models.DateTimeField(blank=True, null=True)
    tb_pdf_log_obs_solver = models.TextField(blank=True, null=True)
    tb_pdf_log_obs_rev_log = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pendency_flex_logs'
        unique_together = (('tb_pdf_log_id_pdf', 'tb_pdf_log_obs_rev_log'),)


class TbSystemFlexHistory(models.Model):  # Tabela que armazena o histórico de flexibilidade em função das semanas
    tb_sfh_id = models.AutoField(primary_key=True)
    tb_sfh_id_os = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, db_column='tb_sf_id_os')
    tb_sfh_week = models.DateTimeField(blank=False, null=False)
    tb_hpf_f0 = models.IntegerField()
    tb_hpf_f1 = models.IntegerField()
    tb_hpf_f2 = models.IntegerField()
    tb_hpf_f3 = models.IntegerField()
    tb_hpf_f4 = models.IntegerField()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_sistem_flex_history'
        unique_together = (('tb_sfh_id_os', 'tb_sfh_week'),)


class TbPipeFlexHistory(models.Model):
    id = models.AutoField(db_column='tb_pf_h_id', primary_key=True)
    PipeFlex = models.ForeignKey(TbPipeFlex, models.DO_NOTHING, db_column='tb_pf_h_id_pf')
    NomeLinha = models.CharField(db_column='tb_pf_h_tag', blank=True, null=True, max_length=50)
    Sistema = models.CharField(db_column='tb_pf_h_sist', blank=True, null=True, max_length=50)
    TemperaturaProjeto = models.FloatField(db_column='tb_pf_h_temp_p', blank=True, null=True)
    TemperaturaOperacao = models.FloatField(db_column='tb_pf_h_temp_o', blank=True, null=True)
    PressaoProjeto = models.FloatField(db_column='tb_pf_h_press_p', blank=True, null=True)
    PressaoOperacao = models.FloatField(db_column='tb_pf_h_press_o', blank=True, null=True)
    PressaoHidrostatica = models.FloatField(db_column='tb_pf_h_press_h', blank=True, null=True)
    Remark = models.CharField(db_column='tb_pf_h_remark', blank=True, null=True, max_length=50)
    Area = models.CharField(db_column='tb_pf_h_area', blank=True, null=True, max_length=50)
    Responsavel = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_pf_h_person')
    DataAlteracao = models.DateTimeField(db_column='tb_pf_h_data', blank=True, null=True)

    class Meta:
        app_label = 'a1hub'
        managed = True
        db_table = 'tb_pipe_flex_history'


################################### Proposta 1 ##########################
class TbVaoLira(models.Model):
    tb_vl_id = models.AutoField(primary_key=True)
    norma_dimensional = models.TextField(db_column = "tb_vl_norma_dimensional")
    tb_vl_material = models.TextField(db_column = "tb_vl_material")
    tb_vl_temperatura = models.FloatField(db_column = "tb_vl_temperatura")
    tb_vl_densidade_fluido = models.FloatField(db_column = "tb_vl_densidade_fluido")
    tb_vl_nps = models.TextField(db_column = "tb_vl_nps")
    tb_vl_dn = models.FloatField(db_column = "tb_vl_dn")
    tb_vl_od = models.FloatField(db_column = "tb_vl_od")
    tb_vl_sch = models.TextField(db_column = "tb_vl_sch")
    tb_vl_wall = models.FloatField(db_column = "tb_vl_wall")
    tb_vl_wpe = models.FloatField(db_column = "tb_vl_wpe")
    tb_vl_espessura = models.FloatField(db_column = "tb_vl_espessura")
    tb_vl_area_vazia = models.FloatField(db_column = "tb_vl_area_vazia")
    tb_vl_area_metal = models.FloatField(db_column = "tb_vl_area_metal")
    tb_vl_momento_de_inercia = models.FloatField(db_column = "tb_vl_momento_de_inercia")
    tb_vl_momento_resistente = models.FloatField(db_column = "tb_vl_momento_resistente")
    tb_vl_densidade = models.FloatField(db_column = "tb_vl_densidade")
    tb_vl_modulo_elasticidade = models.FloatField(db_column = "tb_vl_modulo_elasticidade")
    tb_vl_tensao_admissivel_basica = models.FloatField(db_column = "tb_vl_tensao_admissivel_basica")
    tb_vl_coeficiente_seguranca = models.FloatField(db_column = "tb_vl_coeficiente_seguranca")
    tb_vl_tensao_admissivel_vao = models.FloatField(db_column = "tb_vl_tensao_admissivel_vao")
    tb_vl_area_secao_isolamento = models.FloatField(db_column = "tb_vl_area_secao_isolamento")
    tb_vl_peso_fluido = models.FloatField(db_column = "tb_vl_peso_fluido")
    tb_vl_peso_tubo = models.FloatField(db_column = "tb_vl_peso_tubo")
    tb_vl_peso_isolamento = models.FloatField(db_column = "tb_vl_peso_isolamento")
    tb_vl_peso_total_com_isolamento = models.FloatField(db_column = "tb_vl_peso_total_com_isolamento")
    tb_vl_od_wall = models.FloatField(db_column = "tb_vl_od_wall")
    tb_vl_vao_maximo_criterio_de_tensao = models.FloatField(db_column = "tb_vl_vao_maximo_criterio_de_tensao")
    tb_vl_vao_maximo_criterio_de_flecha = models.FloatField(db_column = "tb_vl_vao_maximo_criterio_de_flecha")
    tb_vl_lcpeng = models.FloatField(db_column = "tb_vl_lcpeng")
    tb_vl_petrobras_n_57_silva_telles = models.FloatField(db_column = "tb_vl_petrobras_n_57_silva_telles")
    tb_vl_jose_luiz_franca_filho = models.FloatField(db_column = "tb_vl_jose_luiz_franca_filho")
    tb_vl_viga_apoiada = models.FloatField(db_column = "tb_vl_viga_apoiada")
    tb_vl_viga_ancorada = models.FloatField(db_column = "tb_vl_viga_ancorada")
    tb_vl_vao_maximo = models.FloatField(db_column = "tb_vl_vao_maximo")
    tb_vl_flecha_meio_vao = models.FloatField(db_column = "tb_vl_flecha_meio_vao")
    tb_vl_carga_em_cada_apoio = models.FloatField(db_column = "tb_vl_carga_em_cada_apoio")
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_vao_lira'


class TbDadosNormasGuiasCatalogos(models.Model):
    tb_dngc_id = models.AutoField(primary_key=True)
    tb_dngc_norma_dimensional = models.TextField(blank=True, null=True)
    tb_dngc_nps = models.TextField(blank=True, null=True)
    tb_dngc_dn = models.TextField(blank=True, null=True)
    tb_dngc_od = models.FloatField(blank=True, null=True)
    tb_dngc_sch = models.TextField(blank=True, null=True)
    tb_dngc_wall = models.FloatField(blank=True, null=True)
    tb_dngc_wpe = models.FloatField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_dados_normas_guias_catalogos'


class TbPropriedadesAsmeB313(models.Model):
    tb_pr_asme_id = models.AutoField(primary_key=True)
    tb_pr_asme_spec_grade = models.TextField(blank=True, null=True)
    tb_pr_asme_temperatura = models.IntegerField(blank=True, null=True)
    tb_pr_asme_tensao_admissivel = models.FloatField(blank=True, null=True)
    tb_pr_asme_modulo_elasticidade = models.FloatField(blank=True, null=True)
    tb_pr_asme_tensao_ruptura = models.IntegerField(blank=True, null=True)
    tb_pr_asme_tensao_escoamento = models.IntegerField(blank=True, null=True)
    tb_pr_asme_densidade = models.IntegerField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_propriedades_asme_b31_3'


class TbPropriedadesFrp(models.Model):
    tb_pro_frp_id = models.AutoField(primary_key=True)
    tb_pro_frp_material = models.TextField(blank=True, null=True)
    tb_pro_frp_porcentagem_peso = models.FloatField(blank=True, null=True)
    tb_pro_frp_densidade = models.FloatField(blank=True, null=True)
    tb_pro_frp_modulo_elasticidade = models.FloatField(blank=True, null=True)
    tb_pro_frp_tensao_ruptura = models.FloatField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_propriedades_frp'


class tb_calcv_a_1a_1b(models.Model):
    calcv_1a1b_id = models.AutoField(primary_key=True, db_column='tb_calcv_1a1b_id')
    spec = models.CharField(max_length=45, db_column='tb_calcv_1a1b_a_spec')
    description = models.CharField(max_length=100, db_column='tb_calcv_1a1b_a_description')
    coef_e = models.FloatField(db_column='tb_calcv_1a1b_a_e')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_a_1a_1b'


class tb_calcv_a_1m(models.Model):
    tb_a1m_id = models.AutoField(primary_key=True, db_column='tb_a1m_id')
    spec = models.CharField(max_length=100, db_column='tb_a1m_spec')
    grau = models.CharField(max_length=100, db_column='tb_a1m_grau')
    material = models.CharField(max_length=100, db_column='tb_a1m_material')
    tb_a1m_y = models.CharField(max_length=100, db_column='tb_a1m_y')
    steel_group = models.CharField(max_length=100, db_column='tb_a1m_steel_group')
    temperatura = models.FloatField(db_column='tb_a1m_temperatura')
    admissivel = models.FloatField(db_column='tb_a1m_tensao_admissivel')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_a_1m'


class tb_calcv_b16_5_materiais(models.Model):
    tb_b16_5_id = models.AutoField(primary_key=True, db_column='tb_b16_5_id')
    spec = models.CharField(max_length=100, db_column='tb_b16_5_m_spec')
    grade = models.CharField(max_length=100, db_column='tb_b16_5_m_grade')
    material = models.CharField(max_length=100, db_column='tb_b16_5_m_material')
    tabela = models.CharField(max_length=100, db_column='tb_b16_5_m_tabela')
    fabricacao = models.CharField(max_length=100, db_column='tb_b16_5_m_fabricacao')
    n1 = models.FloatField(db_column='tb_b16_5_m_n1')
    n2 = models.FloatField(db_column='tb_b16_5_m_n2')
    n3 = models.FloatField(db_column='tb_b16_5_m_n3')
    n4 = models.FloatField(db_column='tb_b16_5_m_n4')
    n1_t = models.FloatField(db_column='tb_b16_5_m_n1_t')
    n2_t = models.FloatField(db_column='tb_b16_5_m_n2_t')
    n3_t = models.FloatField(db_column='tb_b16_5_m_n3_t')
    n4_t = models.FloatField(db_column='tb_b16_5_m_n4_t')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_b16_5_materiais'


class tb_calcv_b16_5_tabelas(models.Model):
    tb_b16_5_t_id = models.AutoField(primary_key=True, db_column='tb_b16_5_t_id')
    tabela = models.CharField(max_length=45, db_column='tb_b16_5_t_tabela')
    temp = models.FloatField(db_column='tb_b16_5_t_temp')
    classe = models.FloatField(db_column='tb_b16_5_t_classe')
    pressao = models.FloatField(db_column='tb_b16_5_t_pressao')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_b16_5_tabelas'


class tb_calcv_b36_10(models.Model):
    tb_b36_10_id = models.AutoField(primary_key=True, db_column='tb_b36_10_id')
    nps = models.FloatField(db_column='tb_b36_10_nps')
    sch = models.CharField(max_length=45, db_column='tb_b36_10_sch')
    dn = models.FloatField(db_column='tb_b36_10_dn')
    od = models.FloatField(db_column='tb_b36_10_od')
    wall = models.FloatField(db_column='tb_b36_10_wall')
    wpe = models.FloatField(db_column='tb_b36_10_wpe')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_b36_10'


class tb_calcv_b36_19(models.Model):
    tb_b36_19_id = models.AutoField(primary_key=True, db_column='tb_b36_19_id')
    nps = models.FloatField(db_column='tb_b36_19_nps')
    sch = models.CharField(max_length=45, db_column='tb_b36_19_sch')
    dn = models.FloatField(db_column='tb_b36_19_dn')
    od = models.FloatField(db_column='tb_b36_19_od')
    wall = models.FloatField(db_column='tb_b36_19_wall')
    wpe = models.FloatField(db_column='tb_b36_19_wpe')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_b36_19'


class tb_calcv_coeficiente_w(models.Model):
    tb_cw_id = models.AutoField(primary_key=True, db_column='tb_cw_id')
    steel_group = models.CharField(max_length=100, db_column='tb_cw_steel_group')
    temperatura = models.FloatField(db_column='tb_cw_temperatura')
    coef_w = models.FloatField(db_column='tb_cw_w')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_coeficiente_w'


class tb_calcv_coeficiente_y(models.Model):
    tb_cy_id = models.AutoField(primary_key=True, db_column='tb_cy_id')
    material = models.CharField(max_length=100, db_column='tb_cy_material')
    temperatura = models.FloatField(db_column='tb_cy_temperatura')
    coef_y = models.FloatField(db_column='tb_cy_y')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_coeficiente_y'


class tb_calcv_mm(models.Model):
    tb_mm_id = models.AutoField(primary_key=True, db_column='tb_mm_id')
    nps = models.FloatField(db_column='tb_mm_nps')
    sch = models.CharField(max_length=45, db_column='tb_mm_sch')
    dn = models.FloatField(db_column='tb_mm_dn')
    od = models.FloatField(db_column='tb_mm_od')
    wall = models.FloatField(db_column='tb_mm_wall')
    wpe = models.FloatField(db_column='tb_mm_wpe')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_calcv_mm'


class TbVasoPressExterna(models.Model):
    tb_vpe_id = models.AutoField(primary_key=True)
    dot = models.FloatField(db_column='tb_vpe_t')
    ldo = models.FloatField(db_column='tb_vpe_l')
    a = models.FloatField(db_column='tb_vpe_a')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_vaso_press_externa'
        unique_together = (('dot', 'ldo', 'a'),)


class TbVpe(models.Model):
    tb_vpe_id = models.AutoField(primary_key=True)
    temp = models.FloatField(db_column='tb_vpe_t')
    a = models.FloatField(db_column='tb_vpe_a')
    b = models.FloatField(db_column='tb_vpe_b')
    mtype = models.CharField(max_length=10, db_column='tb_vpe_type')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_vpe'
        unique_together = (('temp', 'a', 'b', 'mtype'),)


class TbVpeS(models.Model):
    tb_vpe_s_id = models.AutoField(primary_key=True)
    temp = models.IntegerField(db_column='tb_vpe_s_t')
    s = models.FloatField(db_column='tb_vpe_s_s')
    material = models.CharField(max_length=30, db_column='tb_vpe_s_material')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_vpe_s'
        unique_together = (('temp', 's', 'material'),)


class TbVpeE(models.Model):
    tb_vpe_id = models.AutoField(primary_key=True, db_column='tb_vpe_E_id')
    temp = models.FloatField(db_column='tb_vpe_E_temp')
    e = models.FloatField(db_column='tb_vpe_E_E')
    mtype = models.FloatField(db_column='tb_vpe_E_type')

    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_vpe_e'


######### Classes da flexibilidade - Proposta 03
class Upload(models.Model):
    image = models.FileField(upload_to='a1flx', blank=True)
    os = models.CharField(max_length=50)
    sistema = models.CharField(max_length=50)
    revisao = models.CharField(max_length=50)
    substituir = models.CharField(max_length=50, blank=True)

    # image=models.ImageField(upload_to='images')
    def __str__(self):
        return str(self.pk)

    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'UPLOAD_DB'


class Contents(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    jobname = models.TextField(db_column='JOBNAME', blank=True, null=True)  # Field name made lowercase.
    issue_no = models.TextField(db_column='ISSUE_NO', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'CONTENTS'


class Cversion(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    version = models.TextField(db_column='VERSION', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'CVERSION'


class CargaPorApoioDados(models.Model):
    id = models.AutoField(db_column='ID', primary_key=True)  # Field name made lowercase.
    normadimensional = models.CharField(db_column='NormaDimensional', max_length=45, blank=True,
                                        null=True)  # Field name made lowercase.
    material = models.CharField(db_column='Material', max_length=45, blank=True,
                                null=True)  # Field name made lowercase.
    temperatura = models.FloatField(db_column='Temperatura', blank=True, null=True)  # Field name made lowercase.
    nps = models.CharField(db_column='NPS', max_length=45, blank=True, null=True)  # Field name made lowercase.
    dn = models.CharField(db_column='DN', max_length=45, blank=True, null=True)  # Field name made lowercase.
    od = models.FloatField(db_column='OD', blank=True, null=True)  # Field name made lowercase.
    sch = models.CharField(db_column='SCH', max_length=45, blank=True, null=True)  # Field name made lowercase.
    wall = models.FloatField(db_column='Wall', blank=True, null=True)  # Field name made lowercase.
    wpe = models.FloatField(db_column='Wpe', blank=True, null=True)  # Field name made lowercase.
    pesofluido = models.FloatField(db_column='PesoFluido', blank=True, null=True)  # Field name made lowercase.
    pesotubo = models.FloatField(db_column='PesoTubo', blank=True, null=True)  # Field name made lowercase.
    pesoisolamento = models.FloatField(db_column='PesoIsolamento', blank=True, null=True)  # Field name made lowercase.
    pesototalcomisolamento = models.FloatField(db_column='PesoTotalComIsolamento', blank=True,
                                               null=True)  # Field name made lowercase.
    relacaoodwall = models.FloatField(db_column='RelacaoODWall', blank=True, null=True)  # Field name made lowercase.
    vaomaximocriteriotensao = models.FloatField(db_column='VaoMaximoCriterioTensao', blank=True,
                                                null=True)  # Field name made lowercase.
    vaomaximocriterioflecha = models.FloatField(db_column='VaoMaximoCriterioFlecha', blank=True,
                                                null=True)  # Field name made lowercase.
    vaomaximo = models.FloatField(db_column='VaoMaximo', blank=True, null=True)  # Field name made lowercase.
    flechameiovao = models.FloatField(db_column='FlechaMeioVao', blank=True, null=True)  # Field name made lowercase.
    cargaemcadaapoio = models.FloatField(db_column='CargaEmCadaApoio', blank=True,
                                         null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'Carga_Por_Apoio_Dados'


class IbelData(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    from_node_name = models.TextField(db_column='FROM_NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    to_node_name = models.TextField(db_column='TO_NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    line_no = models.TextField(db_column='LINE_NO', blank=True, null=True)  # Field name made lowercase.
    material_num = models.IntegerField(db_column='MATERIAL_NUM')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    bend_ptr = models.IntegerField(db_column='BEND_PTR')  # Field name made lowercase.
    rigid_ptr = models.IntegerField(db_column='RIGID_PTR')  # Field name made lowercase.
    expj_ptr = models.IntegerField(db_column='EXPJ_PTR')  # Field name made lowercase.
    rest_ptr = models.IntegerField(db_column='REST_PTR')  # Field name made lowercase.
    disp_ptr = models.IntegerField(db_column='DISP_PTR')  # Field name made lowercase.
    forcmnt_ptr = models.IntegerField(db_column='FORCMNT_PTR')  # Field name made lowercase.
    uload_ptr = models.IntegerField(db_column='ULOAD_PTR')  # Field name made lowercase.
    wload_ptr = models.IntegerField(db_column='WLOAD_PTR')  # Field name made lowercase.
    eoff_ptr = models.IntegerField(db_column='EOFF_PTR')  # Field name made lowercase.
    allow_ptr = models.IntegerField(db_column='ALLOW_PTR')  # Field name made lowercase.
    int_ptr = models.IntegerField(db_column='INT_PTR')  # Field name made lowercase.
    hgr_ptr = models.IntegerField(db_column='HGR_PTR')  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    reducer_ptr = models.IntegerField(db_column='REDUCER_PTR')  # Field name made lowercase.
    flange_ptr = models.IntegerField(db_column='FLANGE_PTR')  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.
    clad_density = models.FloatField(db_column='CLAD_DENSITY')  # Field name made lowercase.
    clad_thk = models.FloatField(db_column='CLAD_THK')  # Field name made lowercase.
    corr_allow = models.FloatField(db_column='CORR_ALLOW')  # Field name made lowercase.
    delta_x = models.FloatField(db_column='DELTA_X')  # Field name made lowercase.
    delta_y = models.FloatField(db_column='DELTA_Y')  # Field name made lowercase.
    delta_z = models.FloatField(db_column='DELTA_Z')  # Field name made lowercase.
    diameter = models.FloatField(db_column='DIAMETER')  # Field name made lowercase.
    fluid_density = models.FloatField(db_column='FLUID_DENSITY')  # Field name made lowercase.
    hydro_pressure = models.FloatField(db_column='HYDRO_PRESSURE')  # Field name made lowercase.
    insul_clad_u_w = models.FloatField(db_column='INSUL_CLAD_U_W')  # Field name made lowercase.
    insul_density = models.FloatField(db_column='INSUL_DENSITY')  # Field name made lowercase.
    insul_thick = models.FloatField(db_column='INSUL_THICK')  # Field name made lowercase.
    mill_tol_minus = models.FloatField(db_column='MILL_TOL_MINUS')  # Field name made lowercase.
    mill_tol_plus = models.FloatField(db_column='MILL_TOL_PLUS')  # Field name made lowercase.
    pipe_density = models.FloatField(db_column='PIPE_DENSITY')  # Field name made lowercase.
    pressure1 = models.FloatField(db_column='PRESSURE1')  # Field name made lowercase.
    pressure2 = models.FloatField(db_column='PRESSURE2')  # Field name made lowercase.
    refract_density = models.FloatField(db_column='REFRACT_DENSITY')  # Field name made lowercase.
    refract_thk = models.FloatField(db_column='REFRACT_THK')  # Field name made lowercase.
    seam_weld = models.FloatField(db_column='SEAM_WELD')  # Field name made lowercase.
    temp_exp_c1 = models.FloatField(db_column='TEMP_EXP_C1')  # Field name made lowercase.
    temp_exp_c2 = models.FloatField(db_column='TEMP_EXP_C2')  # Field name made lowercase.
    wall_thick = models.FloatField(db_column='WALL_THICK')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'IBEL_DATA'


class InputAllowables(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    allowbl_ptr = models.IntegerField(db_column='ALLOWBL_PTR')  # Field name made lowercase.
    case_num = models.IntegerField(db_column='CASE_NUM')  # Field name made lowercase.
    cold_allow = models.FloatField(db_column='COLD_ALLOW')  # Field name made lowercase.
    hot_allow = models.FloatField(db_column='HOT_ALLOW')  # Field name made lowercase.
    cyc_red_factor = models.FloatField(db_column='CYC_RED_FACTOR')  # Field name made lowercase.
    eff = models.FloatField(db_column='EFF')  # Field name made lowercase.
    sy = models.FloatField(db_column='SY')  # Field name made lowercase.
    hot_sy = models.FloatField(db_column='HOT_SY')  # Field name made lowercase.
    su = models.FloatField(db_column='SU')  # Field name made lowercase.
    hot_su = models.FloatField(db_column='HOT_SU')  # Field name made lowercase.
    fac = models.FloatField(db_column='FAC')  # Field name made lowercase.
    pmax = models.FloatField(db_column='PMAX')  # Field name made lowercase.
    piping_code = models.FloatField(db_column='PIPING_CODE')  # Field name made lowercase.
    buttweldcycles = models.FloatField(db_column='BUTTWELDCYCLES')  # Field name made lowercase.
    buttweldstress = models.FloatField(db_column='BUTTWELDSTRESS')  # Field name made lowercase.
    filletweldcycles = models.FloatField(db_column='FILLETWELDCYCLES')  # Field name made lowercase.
    filletweldstress = models.FloatField(db_column='FILLETWELDSTRESS')  # Field name made lowercase.
    app_p_ope_all_reduction = models.IntegerField(db_column='APP_P_OPE_ALL_REDUCTION')  # Field name made lowercase.
    allowbl_stress_indicator = models.TextField(db_column='ALLOWBL_STRESS_INDICATOR', blank=True,
                                                null=True)  # Field name made lowercase.
    design_factor = models.TextField(db_column='DESIGN_FACTOR', blank=True, null=True)  # Field name made lowercase.
    hoop_stress_factor = models.FloatField(db_column='HOOP_STRESS_FACTOR')  # Field name made lowercase.
    supp_rqr = models.IntegerField(db_column='SUPP_RQR')  # Field name made lowercase.
    mat_lp = models.IntegerField(db_column='MAT_LP')  # Field name made lowercase.
    alpha_h = models.FloatField(db_column='ALPHA_H')  # Field name made lowercase.
    alpha_fab = models.FloatField(db_column='ALPHA_FAB')  # Field name made lowercase.
    burst_ope = models.IntegerField(db_column='BURST_OPE')  # Field name made lowercase.
    burst_test = models.IntegerField(db_column='BURST_TEST')  # Field name made lowercase.
    collapse = models.IntegerField(db_column='COLLAPSE')  # Field name made lowercase.
    propbuck = models.IntegerField(db_column='PROPBUCK')  # Field name made lowercase.
    lcc = models.IntegerField(db_column='LCC')  # Field name made lowercase.
    dcc = models.IntegerField(db_column='DCC')  # Field name made lowercase.
    gamma_c = models.FloatField(db_column='GAMMA_C')  # Field name made lowercase.
    r = models.FloatField(db_column='R')  # Field name made lowercase.
    alpha_gw = models.FloatField(db_column='ALPHA_GW')  # Field name made lowercase.
    design_lt = models.FloatField(db_column='DESIGN_LT')  # Field name made lowercase.
    chemical_res = models.FloatField(db_column='CHEMICAL_RES')  # Field name made lowercase.
    curve_radius = models.FloatField(db_column='CURVE_RADIUS')  # Field name made lowercase.
    buried = models.IntegerField(db_column='BURIED')  # Field name made lowercase.
    ehb = models.FloatField(db_column='EHB')  # Field name made lowercase.
    df = models.FloatField(db_column='DF')  # Field name made lowercase.
    yd = models.FloatField(db_column='YD')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_ALLOWABLES'


class InputBends(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    bend_ptr = models.IntegerField(db_column='BEND_PTR')  # Field name made lowercase.
    radius = models.FloatField(db_column='RADIUS')  # Field name made lowercase.
    type = models.IntegerField(db_column='TYPE')  # Field name made lowercase.
    angle1 = models.FloatField(db_column='ANGLE1')  # Field name made lowercase.
    node1 = models.FloatField(db_column='NODE1')  # Field name made lowercase.
    angle2 = models.FloatField(db_column='ANGLE2')  # Field name made lowercase.
    node2 = models.FloatField(db_column='NODE2')  # Field name made lowercase.
    angle3 = models.FloatField(db_column='ANGLE3')  # Field name made lowercase.
    node3 = models.FloatField(db_column='NODE3')  # Field name made lowercase.
    num_miter = models.FloatField(db_column='NUM_MITER')  # Field name made lowercase.
    kfactor = models.FloatField(db_column='KFACTOR')  # Field name made lowercase.
    seam_weld = models.IntegerField(db_column='SEAM_WELD')  # Field name made lowercase.
    wi_factor = models.IntegerField(db_column='WI_FACTOR')  # Field name made lowercase.
    fit_thick = models.FloatField(db_column='FIT_THICK')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_BENDS'


class InputControl(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    numelt = models.IntegerField(db_column='NUMELT')  # Field name made lowercase.
    numnoz = models.IntegerField(db_column='NUMNOZ')  # Field name made lowercase.
    nohgrs = models.IntegerField(db_column='NOHGRS')  # Field name made lowercase.
    numbend = models.IntegerField(db_column='NUMBEND')  # Field name made lowercase.
    numrigid = models.IntegerField(db_column='NUMRIGID')  # Field name made lowercase.
    numexpjnt = models.IntegerField(db_column='NUMEXPJNT')  # Field name made lowercase.
    numrest = models.IntegerField(db_column='NUMREST')  # Field name made lowercase.
    numdisp = models.IntegerField(db_column='NUMDISP')  # Field name made lowercase.
    numforcmnt = models.IntegerField(db_column='NUMFORCMNT')  # Field name made lowercase.
    numunfload = models.IntegerField(db_column='NUMUNFLOAD')  # Field name made lowercase.
    numwind = models.IntegerField(db_column='NUMWIND')  # Field name made lowercase.
    numeleoff = models.IntegerField(db_column='NUMELEOFF')  # Field name made lowercase.
    numallow = models.IntegerField(db_column='NUMALLOW')  # Field name made lowercase.
    numisect = models.IntegerField(db_column='NUMISECT')  # Field name made lowercase.
    numflange = models.IntegerField(db_column='NUMFLANGE')  # Field name made lowercase.
    version = models.TextField(db_column='VERSION', blank=True, null=True)  # Field name made lowercase.
    vert_i = models.FloatField(db_column='VERT_I')  # Field name made lowercase.
    vert_j = models.FloatField(db_column='VERT_J')  # Field name made lowercase.
    vert_k = models.FloatField(db_column='VERT_K')  # Field name made lowercase.
    north_x = models.FloatField(db_column='NORTH_X')  # Field name made lowercase.
    north_y = models.FloatField(db_column='NORTH_Y')  # Field name made lowercase.
    north_z = models.FloatField(db_column='NORTH_Z')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_CONTROL'


class InputDisplmnt(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    disp_ptr = models.IntegerField(db_column='DISP_PTR')  # Field name made lowercase.
    disp_num = models.IntegerField(db_column='DISP_NUM')  # Field name made lowercase.
    node_num = models.IntegerField(db_column='NODE_NUM')  # Field name made lowercase.
    vector_num = models.IntegerField(db_column='VECTOR_NUM')  # Field name made lowercase.
    rx = models.FloatField(db_column='RX')  # Field name made lowercase.
    ry = models.FloatField(db_column='RY')  # Field name made lowercase.
    rz = models.FloatField(db_column='RZ')  # Field name made lowercase.
    dx = models.FloatField(db_column='DX')  # Field name made lowercase.
    dy = models.FloatField(db_column='DY')  # Field name made lowercase.
    dz = models.FloatField(db_column='DZ')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_DISPLMNT'


class InputEquipment(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    eqp_ptr = models.IntegerField(db_column='EQP_PTR')  # Field name made lowercase.
    node1 = models.IntegerField(db_column='NODE1')  # Field name made lowercase.
    cosx1 = models.FloatField(db_column='COSX1')  # Field name made lowercase.
    cosy1 = models.FloatField(db_column='COSY1')  # Field name made lowercase.
    cosz1 = models.FloatField(db_column='COSZ1')  # Field name made lowercase.
    rating1 = models.FloatField(db_column='RATING1')  # Field name made lowercase.
    method1 = models.IntegerField(db_column='METHOD1')  # Field name made lowercase.
    node2 = models.IntegerField(db_column='NODE2')  # Field name made lowercase.
    cosx2 = models.FloatField(db_column='COSX2')  # Field name made lowercase.
    cosy2 = models.FloatField(db_column='COSY2')  # Field name made lowercase.
    cosz2 = models.FloatField(db_column='COSZ2')  # Field name made lowercase.
    rating2 = models.FloatField(db_column='RATING2')  # Field name made lowercase.
    method2 = models.IntegerField(db_column='METHOD2')  # Field name made lowercase.
    fx1 = models.FloatField(db_column='FX1')  # Field name made lowercase.
    fx2 = models.FloatField(db_column='FX2')  # Field name made lowercase.
    fy1 = models.FloatField(db_column='FY1')  # Field name made lowercase.
    fy2 = models.FloatField(db_column='FY2')  # Field name made lowercase.
    fz1 = models.FloatField(db_column='FZ1')  # Field name made lowercase.
    fz2 = models.FloatField(db_column='FZ2')  # Field name made lowercase.
    mx1 = models.FloatField(db_column='MX1')  # Field name made lowercase.
    mx2 = models.FloatField(db_column='MX2')  # Field name made lowercase.
    my1 = models.FloatField(db_column='MY1')  # Field name made lowercase.
    my2 = models.FloatField(db_column='MY2')  # Field name made lowercase.
    mz1 = models.FloatField(db_column='MZ1')  # Field name made lowercase.
    mz2 = models.FloatField(db_column='MZ2')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_EQUIPMENT'


class InputExpjt(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    expjt_ptr = models.IntegerField(db_column='EXPJT_PTR')  # Field name made lowercase.
    axial_stif = models.FloatField(db_column='AXIAL_STIF')  # Field name made lowercase.
    bel_dia = models.FloatField(db_column='BEL_DIA')  # Field name made lowercase.
    bend_stif = models.FloatField(db_column='BEND_STIF')  # Field name made lowercase.
    tors_stif = models.FloatField(db_column='TORS_STIF')  # Field name made lowercase.
    trans_stif = models.FloatField(db_column='TRANS_STIF')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_EXPJT'


class InputFlanges(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    flg_ptr = models.IntegerField(db_column='FLG_PTR')  # Field name made lowercase.
    flange_location = models.TextField(db_column='FLANGE_LOCATION', blank=True, null=True)  # Field name made lowercase.
    method = models.TextField(db_column='METHOD', blank=True, null=True)  # Field name made lowercase.
    class_grade = models.TextField(db_column='CLASS_GRADE', blank=True, null=True)  # Field name made lowercase.
    bolt_area = models.FloatField(db_column='BOLT_AREA')  # Field name made lowercase.
    bolt_circle_dia = models.FloatField(db_column='BOLT_CIRCLE_DIA')  # Field name made lowercase.
    gasket_diameter = models.FloatField(db_column='GASKET_DIAMETER')  # Field name made lowercase.
    pressure1 = models.FloatField(db_column='PRESSURE1')  # Field name made lowercase.
    pressure10 = models.FloatField(db_column='PRESSURE10')  # Field name made lowercase.
    pressure11 = models.FloatField(db_column='PRESSURE11')  # Field name made lowercase.
    pressure12 = models.FloatField(db_column='PRESSURE12')  # Field name made lowercase.
    pressure13 = models.FloatField(db_column='PRESSURE13')  # Field name made lowercase.
    pressure14 = models.FloatField(db_column='PRESSURE14')  # Field name made lowercase.
    pressure15 = models.FloatField(db_column='PRESSURE15')  # Field name made lowercase.
    pressure16 = models.FloatField(db_column='PRESSURE16')  # Field name made lowercase.
    pressure17 = models.FloatField(db_column='PRESSURE17')  # Field name made lowercase.
    pressure18 = models.FloatField(db_column='PRESSURE18')  # Field name made lowercase.
    pressure19 = models.FloatField(db_column='PRESSURE19')  # Field name made lowercase.
    pressure2 = models.FloatField(db_column='PRESSURE2')  # Field name made lowercase.
    pressure20 = models.FloatField(db_column='PRESSURE20')  # Field name made lowercase.
    pressure21 = models.FloatField(db_column='PRESSURE21')  # Field name made lowercase.
    pressure22 = models.FloatField(db_column='PRESSURE22')  # Field name made lowercase.
    pressure23 = models.FloatField(db_column='PRESSURE23')  # Field name made lowercase.
    pressure24 = models.FloatField(db_column='PRESSURE24')  # Field name made lowercase.
    pressure3 = models.FloatField(db_column='PRESSURE3')  # Field name made lowercase.
    pressure4 = models.FloatField(db_column='PRESSURE4')  # Field name made lowercase.
    pressure5 = models.FloatField(db_column='PRESSURE5')  # Field name made lowercase.
    pressure6 = models.FloatField(db_column='PRESSURE6')  # Field name made lowercase.
    pressure7 = models.FloatField(db_column='PRESSURE7')  # Field name made lowercase.
    pressure8 = models.FloatField(db_column='PRESSURE8')  # Field name made lowercase.
    pressure9 = models.FloatField(db_column='PRESSURE9')  # Field name made lowercase.
    sy1 = models.FloatField(db_column='SY1')  # Field name made lowercase.
    sy2 = models.FloatField(db_column='SY2')  # Field name made lowercase.
    sy3 = models.FloatField(db_column='SY3')  # Field name made lowercase.
    sy4 = models.FloatField(db_column='SY4')  # Field name made lowercase.
    sy5 = models.FloatField(db_column='SY5')  # Field name made lowercase.
    sy6 = models.FloatField(db_column='SY6')  # Field name made lowercase.
    sy7 = models.FloatField(db_column='SY7')  # Field name made lowercase.
    sy8 = models.FloatField(db_column='SY8')  # Field name made lowercase.
    sy9 = models.FloatField(db_column='SY9')  # Field name made lowercase.
    sy_cold = models.FloatField(db_column='SY_COLD')  # Field name made lowercase.
    temperature1 = models.FloatField(db_column='TEMPERATURE1')  # Field name made lowercase.
    temperature10 = models.FloatField(db_column='TEMPERATURE10')  # Field name made lowercase.
    temperature11 = models.FloatField(db_column='TEMPERATURE11')  # Field name made lowercase.
    temperature12 = models.FloatField(db_column='TEMPERATURE12')  # Field name made lowercase.
    temperature13 = models.FloatField(db_column='TEMPERATURE13')  # Field name made lowercase.
    temperature14 = models.FloatField(db_column='TEMPERATURE14')  # Field name made lowercase.
    temperature15 = models.FloatField(db_column='TEMPERATURE15')  # Field name made lowercase.
    temperature16 = models.FloatField(db_column='TEMPERATURE16')  # Field name made lowercase.
    temperature17 = models.FloatField(db_column='TEMPERATURE17')  # Field name made lowercase.
    temperature18 = models.FloatField(db_column='TEMPERATURE18')  # Field name made lowercase.
    temperature19 = models.FloatField(db_column='TEMPERATURE19')  # Field name made lowercase.
    temperature2 = models.FloatField(db_column='TEMPERATURE2')  # Field name made lowercase.
    temperature20 = models.FloatField(db_column='TEMPERATURE20')  # Field name made lowercase.
    temperature21 = models.FloatField(db_column='TEMPERATURE21')  # Field name made lowercase.
    temperature22 = models.FloatField(db_column='TEMPERATURE22')  # Field name made lowercase.
    temperature23 = models.FloatField(db_column='TEMPERATURE23')  # Field name made lowercase.
    temperature24 = models.FloatField(db_column='TEMPERATURE24')  # Field name made lowercase.
    temperature3 = models.FloatField(db_column='TEMPERATURE3')  # Field name made lowercase.
    temperature4 = models.FloatField(db_column='TEMPERATURE4')  # Field name made lowercase.
    temperature5 = models.FloatField(db_column='TEMPERATURE5')  # Field name made lowercase.
    temperature6 = models.FloatField(db_column='TEMPERATURE6')  # Field name made lowercase.
    temperature7 = models.FloatField(db_column='TEMPERATURE7')  # Field name made lowercase.
    temperature8 = models.FloatField(db_column='TEMPERATURE8')  # Field name made lowercase.
    temperature9 = models.FloatField(db_column='TEMPERATURE9')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_FLANGES'


class InputForcmnt(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    forcmnt_ptr = models.IntegerField(db_column='FORCMNT_PTR')  # Field name made lowercase.
    forcmnt_num = models.IntegerField(db_column='FORCMNT_NUM')  # Field name made lowercase.
    node_num = models.IntegerField(db_column='NODE_NUM')  # Field name made lowercase.
    vector_num = models.IntegerField(db_column='VECTOR_NUM')  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_FORCMNT'


class InputHangers(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    hanger_ptr = models.IntegerField(db_column='HANGER_PTR')  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    cnode = models.IntegerField(db_column='CNODE')  # Field name made lowercase.
    freeanchor1 = models.FloatField(db_column='FREEANCHOR1')  # Field name made lowercase.
    freeanchor2 = models.FloatField(db_column='FREEANCHOR2')  # Field name made lowercase.
    doftype1 = models.FloatField(db_column='DOFTYPE1')  # Field name made lowercase.
    doftype2 = models.FloatField(db_column='DOFTYPE2')  # Field name made lowercase.
    hgr_tag = models.TextField(db_column='HGR_TAG', blank=True, null=True)  # Field name made lowercase.
    hgr_guid = models.TextField(db_column='HGR_GUID', blank=True, null=True)  # Field name made lowercase.
    avail_space = models.FloatField(db_column='AVAIL_SPACE')  # Field name made lowercase.
    cold_load = models.FloatField(db_column='COLD_LOAD')  # Field name made lowercase.
    const_eff_load = models.FloatField(db_column='CONST_EFF_LOAD')  # Field name made lowercase.
    hgr_table = models.FloatField(db_column='HGR_TABLE')  # Field name made lowercase.
    hot_load = models.FloatField(db_column='HOT_LOAD')  # Field name made lowercase.
    load_var = models.FloatField(db_column='LOAD_VAR')  # Field name made lowercase.
    max_travel = models.FloatField(db_column='MAX_TRAVEL')  # Field name made lowercase.
    multi_lc = models.FloatField(db_column='MULTI_LC')  # Field name made lowercase.
    num_hgr = models.FloatField(db_column='NUM_HGR')  # Field name made lowercase.
    rigid_sup = models.FloatField(db_column='RIGID_SUP')  # Field name made lowercase.
    short_range = models.FloatField(db_column='SHORT_RANGE')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_HANGERS'


class InputNodalCoordinates(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    from_node_x = models.FloatField(db_column='FROM_NODE_X')  # Field name made lowercase.
    from_node_y = models.FloatField(db_column='FROM_NODE_Y')  # Field name made lowercase.
    from_node_z = models.FloatField(db_column='FROM_NODE_Z')  # Field name made lowercase.
    to_node_x = models.FloatField(db_column='TO_NODE_X')  # Field name made lowercase.
    to_node_y = models.FloatField(db_column='TO_NODE_Y')  # Field name made lowercase.
    to_node_z = models.FloatField(db_column='TO_NODE_Z')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_NODAL_COORDINATES'


class InputNozzlesApi650(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    tank_node = models.IntegerField(db_column='TANK_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    deltat = models.FloatField(db_column='DELTAT')  # Field name made lowercase.
    emod = models.FloatField(db_column='EMOD')  # Field name made lowercase.
    fluid_height = models.FloatField(db_column='FLUID_HEIGHT')  # Field name made lowercase.
    fluid_sg = models.FloatField(db_column='FLUID_SG')  # Field name made lowercase.
    noz_height = models.FloatField(db_column='NOZ_HEIGHT')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    noz_wt = models.FloatField(db_column='NOZ_WT')  # Field name made lowercase.
    reinforce = models.FloatField(db_column='REINFORCE')  # Field name made lowercase.
    tank_od = models.FloatField(db_column='TANK_OD')  # Field name made lowercase.
    tank_wt = models.FloatField(db_column='TANK_WT')  # Field name made lowercase.
    therm_exp_coeff = models.FloatField(db_column='THERM_EXP_COEFF')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_NOZZLES_API650'


class InputNozzlesCustom(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    vessel_node = models.IntegerField(db_column='VESSEL_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    ves_cent_x = models.FloatField(db_column='VES_CENT_X')  # Field name made lowercase.
    ves_cent_y = models.FloatField(db_column='VES_CENT_Y')  # Field name made lowercase.
    ves_cent_z = models.FloatField(db_column='VES_CENT_Z')  # Field name made lowercase.
    ves_mat = models.FloatField(db_column='VES_MAT')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    axial_tran_stiff = models.FloatField(db_column='AXIAL_TRAN_STIFF')  # Field name made lowercase.
    in_plane_bend_stiff = models.FloatField(db_column='IN_PLANE_BEND_STIFF')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    noz_wt = models.FloatField(db_column='NOZ_WT')  # Field name made lowercase.
    out_plane_bend_stiff = models.FloatField(db_column='OUT_PLANE_BEND_STIFF')  # Field name made lowercase.
    torsional_bend_stiff = models.FloatField(db_column='TORSIONAL_BEND_STIFF')  # Field name made lowercase.
    ves_od = models.FloatField(db_column='VES_OD')  # Field name made lowercase.
    ves_rpt = models.FloatField(db_column='VES_RPT')  # Field name made lowercase.
    ves_wt = models.FloatField(db_column='VES_WT')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_NOZZLES_CUSTOM'


class InputNozzlesPd5500(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    vessel_node = models.IntegerField(db_column='VESSEL_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    vessel_type = models.IntegerField(db_column='VESSEL_TYPE')  # Field name made lowercase.
    ves_cent_x = models.FloatField(db_column='VES_CENT_X')  # Field name made lowercase.
    ves_cent_y = models.FloatField(db_column='VES_CENT_Y')  # Field name made lowercase.
    ves_cent_z = models.FloatField(db_column='VES_CENT_Z')  # Field name made lowercase.
    ves_mat = models.FloatField(db_column='VES_MAT')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    dist_head = models.FloatField(db_column='DIST_HEAD')  # Field name made lowercase.
    dist_opp_head = models.FloatField(db_column='DIST_OPP_HEAD')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    ves_od = models.FloatField(db_column='VES_OD')  # Field name made lowercase.
    ves_rpt = models.FloatField(db_column='VES_RPT')  # Field name made lowercase.
    ves_temp = models.FloatField(db_column='VES_TEMP')  # Field name made lowercase.
    ves_wt = models.FloatField(db_column='VES_WT')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_NOZZLES_PD5500'


class InputNozzlesWrc297(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    noz_ptr = models.IntegerField(db_column='NOZ_PTR')  # Field name made lowercase.
    vessel_node = models.IntegerField(db_column='VESSEL_NODE')  # Field name made lowercase.
    nozzle_node = models.IntegerField(db_column='NOZZLE_NODE')  # Field name made lowercase.
    ves_cent_x = models.FloatField(db_column='VES_CENT_X')  # Field name made lowercase.
    ves_cent_y = models.FloatField(db_column='VES_CENT_Y')  # Field name made lowercase.
    ves_cent_z = models.FloatField(db_column='VES_CENT_Z')  # Field name made lowercase.
    ves_mat = models.FloatField(db_column='VES_MAT')  # Field name made lowercase.
    material_name = models.TextField(db_column='MATERIAL_NAME', blank=True, null=True)  # Field name made lowercase.
    dist_head = models.FloatField(db_column='DIST_HEAD')  # Field name made lowercase.
    dist_opp_head = models.FloatField(db_column='DIST_OPP_HEAD')  # Field name made lowercase.
    noz_od = models.FloatField(db_column='NOZ_OD')  # Field name made lowercase.
    noz_wt = models.FloatField(db_column='NOZ_WT')  # Field name made lowercase.
    ves_od = models.FloatField(db_column='VES_OD')  # Field name made lowercase.
    ves_rpt = models.FloatField(db_column='VES_RPT')  # Field name made lowercase.
    ves_temp = models.FloatField(db_column='VES_TEMP')  # Field name made lowercase.
    ves_wt = models.FloatField(db_column='VES_WT')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_NOZZLES_WRC297'


class InputOffsets(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    offsets_ptr = models.IntegerField(db_column='OFFSETS_PTR')  # Field name made lowercase.
    fromx = models.FloatField(db_column='FROMX')  # Field name made lowercase.
    fromy = models.FloatField(db_column='FROMY')  # Field name made lowercase.
    fromz = models.FloatField(db_column='FROMZ')  # Field name made lowercase.
    tox = models.FloatField(db_column='TOX')  # Field name made lowercase.
    toy = models.FloatField(db_column='TOY')  # Field name made lowercase.
    toz = models.FloatField(db_column='TOZ')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_OFFSETS'


class InputReducers(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    red_ptr = models.IntegerField(db_column='RED_PTR')  # Field name made lowercase.
    alpha = models.FloatField(db_column='ALPHA')  # Field name made lowercase.
    diameter2 = models.FloatField(db_column='DIAMETER2')  # Field name made lowercase.
    r1 = models.FloatField(db_column='R1')  # Field name made lowercase.
    r2 = models.FloatField(db_column='R2')  # Field name made lowercase.
    thickness2 = models.FloatField(db_column='THICKNESS2')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_REDUCERS'


class InputRestraints(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    rest_ptr = models.IntegerField(db_column='REST_PTR')  # Field name made lowercase.
    node_num = models.IntegerField(db_column='NODE_NUM')  # Field name made lowercase.
    node_name = models.TextField(db_column='NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    res_typeid = models.IntegerField(db_column='RES_TYPEID')  # Field name made lowercase.
    xcosine = models.FloatField(db_column='XCOSINE')  # Field name made lowercase.
    ycosine = models.FloatField(db_column='YCOSINE')  # Field name made lowercase.
    zcosine = models.FloatField(db_column='ZCOSINE')  # Field name made lowercase.
    res_tag = models.TextField(db_column='RES_TAG', blank=True, null=True)  # Field name made lowercase.
    res_guid = models.TextField(db_column='RES_GUID', blank=True, null=True)  # Field name made lowercase.
    cnode = models.FloatField(db_column='CNODE')  # Field name made lowercase.
    fric_coef = models.FloatField(db_column='FRIC_COEF')  # Field name made lowercase.
    gap = models.FloatField(db_column='GAP')  # Field name made lowercase.
    stiffness = models.FloatField(db_column='STIFFNESS')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_RESTRAINTS'


class InputRigids(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    rigid_ptr = models.IntegerField(db_column='RIGID_PTR')  # Field name made lowercase.
    rigid_type = models.TextField(db_column='RIGID_TYPE', blank=True, null=True)  # Field name made lowercase.
    rigid_wgt = models.FloatField(db_column='RIGID_WGT')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_RIGIDS'


class InputSiftees(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    sif_ptr = models.IntegerField(db_column='SIF_PTR')  # Field name made lowercase.
    sif_num = models.IntegerField(db_column='SIF_NUM')  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    type = models.IntegerField(db_column='TYPE')  # Field name made lowercase.
    b1 = models.FloatField(db_column='B1')  # Field name made lowercase.
    b2 = models.FloatField(db_column='B2')  # Field name made lowercase.
    crotch = models.FloatField(db_column='CROTCH')  # Field name made lowercase.
    fillet = models.FloatField(db_column='FILLET')  # Field name made lowercase.
    ftg_ro = models.FloatField(db_column='FTG_RO')  # Field name made lowercase.
    pad_thk = models.FloatField(db_column='PAD_THK')  # Field name made lowercase.
    sif_axial = models.FloatField(db_column='SIF_AXIAL')  # Field name made lowercase.
    sif_in = models.FloatField(db_column='SIF_IN')  # Field name made lowercase.
    sif_out = models.FloatField(db_column='SIF_OUT')  # Field name made lowercase.
    sif_pressure = models.FloatField(db_column='SIF_PRESSURE')  # Field name made lowercase.
    sif_torsion = models.FloatField(db_column='SIF_TORSION')  # Field name made lowercase.
    stressindex_ia = models.FloatField(db_column='STRESSINDEX_Ia')  # Field name made lowercase.
    stressindex_iin = models.FloatField(db_column='STRESSINDEX_Iin')  # Field name made lowercase.
    stressindex_iout = models.FloatField(db_column='STRESSINDEX_Iout')  # Field name made lowercase.
    stressindex_ipr = models.FloatField(db_column='STRESSINDEX_Ipr')  # Field name made lowercase.
    stressindex_it = models.FloatField(db_column='STRESSINDEX_It')  # Field name made lowercase.
    weld_id = models.FloatField(db_column='WELD_ID')  # Field name made lowercase.
    weld_d = models.FloatField(db_column='WELD_d')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_SIFTEES'


class InputTitle(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    title = models.TextField(db_column='TITLE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_TITLE'


class InputUniform(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    unif_ptr = models.IntegerField(db_column='UNIF_PTR')  # Field name made lowercase.
    vector_num = models.IntegerField(db_column='VECTOR_NUM')  # Field name made lowercase.
    utype = models.IntegerField(db_column='UTYPE')  # Field name made lowercase.
    ux = models.FloatField(db_column='UX')  # Field name made lowercase.
    uy = models.FloatField(db_column='UY')  # Field name made lowercase.
    uz = models.FloatField(db_column='UZ')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_UNIFORM'


class InputUnits(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    length = models.TextField(db_column='LENGTH', blank=True, null=True)  # Field name made lowercase.
    force = models.TextField(db_column='FORCE', blank=True, null=True)  # Field name made lowercase.
    mass_dyn = models.TextField(db_column='MASS_DYN', blank=True, null=True)  # Field name made lowercase.
    moment_in = models.TextField(db_column='MOMENT_IN', blank=True, null=True)  # Field name made lowercase.
    moment_out = models.TextField(db_column='MOMENT_OUT', blank=True, null=True)  # Field name made lowercase.
    stress = models.TextField(db_column='STRESS', blank=True, null=True)  # Field name made lowercase.
    temp = models.TextField(db_column='TEMP', blank=True, null=True)  # Field name made lowercase.
    pressure = models.TextField(db_column='PRESSURE', blank=True, null=True)  # Field name made lowercase.
    emodulus = models.TextField(db_column='EMODULUS', blank=True, null=True)  # Field name made lowercase.
    pipe_density = models.TextField(db_column='PIPE_DENSITY', blank=True, null=True)  # Field name made lowercase.
    insul_density = models.TextField(db_column='INSUL_DENSITY', blank=True, null=True)  # Field name made lowercase.
    fluid_density = models.TextField(db_column='FLUID_DENSITY', blank=True, null=True)  # Field name made lowercase.
    trans = models.TextField(db_column='TRANS', blank=True, null=True)  # Field name made lowercase.
    rot_stiff = models.TextField(db_column='ROT_STIFF', blank=True, null=True)  # Field name made lowercase.
    unif_load = models.TextField(db_column='UNIF_LOAD', blank=True, null=True)  # Field name made lowercase.
    gload = models.TextField(db_column='GLOAD', blank=True, null=True)  # Field name made lowercase.
    wind_load = models.TextField(db_column='WIND_LOAD', blank=True, null=True)  # Field name made lowercase.
    elevation = models.TextField(db_column='ELEVATION', blank=True, null=True)  # Field name made lowercase.
    comp_len = models.TextField(db_column='COMP_LEN', blank=True, null=True)  # Field name made lowercase.
    diameter = models.TextField(db_column='DIAMETER', blank=True, null=True)  # Field name made lowercase.
    thickness = models.TextField(db_column='THICKNESS', blank=True, null=True)  # Field name made lowercase.
    clength = models.FloatField(db_column='CLENGTH')  # Field name made lowercase.
    cforce = models.FloatField(db_column='CFORCE')  # Field name made lowercase.
    cmass_dyn = models.FloatField(db_column='CMASS_DYN')  # Field name made lowercase.
    cmoment_in = models.FloatField(db_column='CMOMENT_IN')  # Field name made lowercase.
    cmoment_out = models.FloatField(db_column='CMOMENT_OUT')  # Field name made lowercase.
    cstress = models.FloatField(db_column='CSTRESS')  # Field name made lowercase.
    ctemp = models.FloatField(db_column='CTEMP')  # Field name made lowercase.
    cpressure = models.FloatField(db_column='CPRESSURE')  # Field name made lowercase.
    cemod = models.FloatField(db_column='CEMOD')  # Field name made lowercase.
    cpdens = models.FloatField(db_column='CPDENS')  # Field name made lowercase.
    cidens = models.FloatField(db_column='CIDENS')  # Field name made lowercase.
    cfdens = models.FloatField(db_column='CFDENS')  # Field name made lowercase.
    ctrans = models.FloatField(db_column='CTRANS')  # Field name made lowercase.
    crotstiff = models.FloatField(db_column='CROTSTIFF')  # Field name made lowercase.
    cunifload = models.FloatField(db_column='CUNIFLOAD')  # Field name made lowercase.
    cgload = models.FloatField(db_column='CGLOAD')  # Field name made lowercase.
    cwload = models.FloatField(db_column='CWLOAD')  # Field name made lowercase.
    celevation = models.FloatField(db_column='CELEVATION')  # Field name made lowercase.
    ccomplen = models.FloatField(db_column='CCOMPLEN')  # Field name made lowercase.
    cdiameter = models.FloatField(db_column='CDIAMETER')  # Field name made lowercase.
    cthickness = models.FloatField(db_column='CTHICKNESS')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_UNITS'


class InputUserNodalCoordinates(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    node_x = models.FloatField(db_column='NODE_X')  # Field name made lowercase.
    node_y = models.FloatField(db_column='NODE_Y')  # Field name made lowercase.
    node_z = models.FloatField(db_column='NODE_Z')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_USER_NODAL_COORDINATES'


class InputWind(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey('Infoimports', models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    wind_ptr = models.IntegerField(db_column='WIND_PTR')  # Field name made lowercase.
    entry_type = models.FloatField(db_column='ENTRY_TYPE')  # Field name made lowercase.
    wadd_mass = models.FloatField(db_column='WADD_MASS')  # Field name made lowercase.
    wlift_coeff = models.FloatField(db_column='WLIFT_COEFF')  # Field name made lowercase.
    wmar_growth = models.FloatField(db_column='WMAR_GROWTH')  # Field name made lowercase.
    wmar_growth_density = models.FloatField(db_column='WMAR_GROWTH_DENSITY')  # Field name made lowercase.
    wshap_wdrc = models.FloatField(db_column='WSHAP_WDRC')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'INPUT_WIND'


class OutputComponentStresses(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    piping_code = models.TextField(db_column='PIPING_CODE', blank=True, null=True)  # Field name made lowercase.
    check_status = models.TextField(db_column='CHECK_STATUS', blank=True, null=True)  # Field name made lowercase.
    stress_units = models.TextField(db_column='STRESS_UNITS', blank=True, null=True)  # Field name made lowercase.
    allow_stressf = models.FloatField(db_column='ALLOW_STRESSF')  # Field name made lowercase.
    bending_stressf = models.FloatField(db_column='BENDING_STRESSF')  # Field name made lowercase.
    code_stressf = models.FloatField(db_column='CODE_STRESSF')  # Field name made lowercase.
    ratiof = models.FloatField(db_column='RATIOF')  # Field name made lowercase.
    sifinf = models.FloatField(db_column='SIFINF')  # Field name made lowercase.
    sifoutf = models.FloatField(db_column='SIFOUTF')  # Field name made lowercase.
    torsion_stressf = models.FloatField(db_column='TORSION_STRESSF')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_COMPONENT_STRESSES'


class OutputDisplacements(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    dx = models.FloatField(db_column='DX')  # Field name made lowercase.
    dy = models.FloatField(db_column='DY')  # Field name made lowercase.
    dz = models.FloatField(db_column='DZ')  # Field name made lowercase.
    dunits = models.TextField(db_column='DUNITS', blank=True, null=True)  # Field name made lowercase.
    rx = models.FloatField(db_column='RX')  # Field name made lowercase.
    ry = models.FloatField(db_column='RY')  # Field name made lowercase.
    rz = models.FloatField(db_column='RZ')  # Field name made lowercase.
    runits = models.TextField(db_column='RUNITS', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_DISPLACEMENTS'


class OutputDnvComponent(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    check_status = models.TextField(db_column='CHECK_STATUS', blank=True, null=True)  # Field name made lowercase.
    u_operationf = models.FloatField(db_column='U_OPERATIONF')  # Field name made lowercase.
    u_systestf = models.FloatField(db_column='U_SYSTESTF')  # Field name made lowercase.
    u_collapsef = models.FloatField(db_column='U_COLLAPSEF')  # Field name made lowercase.
    u_buckf = models.FloatField(db_column='U_BUCKF')  # Field name made lowercase.
    u_lccaf = models.FloatField(db_column='U_LCCAF')  # Field name made lowercase.
    u_lccbf = models.FloatField(db_column='U_LCCBF')  # Field name made lowercase.
    u_dccaf = models.FloatField(db_column='U_DCCAF')  # Field name made lowercase.
    u_dccbf = models.FloatField(db_column='U_DCCBF')  # Field name made lowercase.
    t_operationf = models.FloatField(db_column='T_OPERATIONF')  # Field name made lowercase.
    t_systestf = models.FloatField(db_column='T_SYSTESTF')  # Field name made lowercase.
    t_collapsef = models.FloatField(db_column='T_COLLAPSEF')  # Field name made lowercase.
    t_buckf = models.FloatField(db_column='T_BUCKF')  # Field name made lowercase.
    t_lccaf = models.FloatField(db_column='T_LCCAF')  # Field name made lowercase.
    t_lccbf = models.FloatField(db_column='T_LCCBF')  # Field name made lowercase.
    t_dccaf = models.FloatField(db_column='T_DCCAF')  # Field name made lowercase.
    t_dccbf = models.FloatField(db_column='T_DCCBF')  # Field name made lowercase.
    wallthickf = models.FloatField(db_column='WALLTHICKF')  # Field name made lowercase.
    warningf = models.TextField(db_column='WARNINGF', blank=True, null=True)  # Field name made lowercase.
    depthf = models.FloatField(db_column='DEPTHF')  # Field name made lowercase.
    pextf = models.FloatField(db_column='PEXTF')  # Field name made lowercase.
    pint1f = models.FloatField(db_column='PINT1F')  # Field name made lowercase.
    pint2f = models.FloatField(db_column='PINT2F')  # Field name made lowercase.
    faxlforcef = models.FloatField(db_column='FAXLFORCEF')  # Field name made lowercase.
    eaxlforcef = models.FloatField(db_column='EAXLFORCEF')  # Field name made lowercase.
    fmomentf = models.FloatField(db_column='FMOMENTF')  # Field name made lowercase.
    emomentf = models.FloatField(db_column='EMOMENTF')  # Field name made lowercase.
    fstrainf = models.FloatField(db_column='FSTRAINF')  # Field name made lowercase.
    estrainf = models.FloatField(db_column='ESTRAINF')  # Field name made lowercase.
    thick_units = models.TextField(db_column='THICK_UNITS', blank=True, null=True)  # Field name made lowercase.
    elevation_units = models.TextField(db_column='ELEVATION_UNITS', blank=True, null=True)  # Field name made lowercase.
    pressure_units = models.TextField(db_column='PRESSURE_UNITS', blank=True, null=True)  # Field name made lowercase.
    force_units = models.TextField(db_column='FORCE_UNITS', blank=True, null=True)  # Field name made lowercase.
    moment_units = models.TextField(db_column='MOMENT_UNITS', blank=True, null=True)  # Field name made lowercase.
    u_operationt = models.FloatField(db_column='U_OPERATIONT')  # Field name made lowercase.
    u_systestt = models.FloatField(db_column='U_SYSTESTT')  # Field name made lowercase.
    u_collapset = models.FloatField(db_column='U_COLLAPSET')  # Field name made lowercase.
    u_buckt = models.FloatField(db_column='U_BUCKT')  # Field name made lowercase.
    u_lccat = models.FloatField(db_column='U_LCCAT')  # Field name made lowercase.
    u_lccbt = models.FloatField(db_column='U_LCCBT')  # Field name made lowercase.
    u_dccat = models.FloatField(db_column='U_DCCAT')  # Field name made lowercase.
    u_dccbt = models.FloatField(db_column='U_DCCBT')  # Field name made lowercase.
    t_operationt = models.FloatField(db_column='T_OPERATIONT')  # Field name made lowercase.
    t_systestt = models.FloatField(db_column='T_SYSTESTT')  # Field name made lowercase.
    t_collapset = models.FloatField(db_column='T_COLLAPSET')  # Field name made lowercase.
    t_buckt = models.FloatField(db_column='T_BUCKT')  # Field name made lowercase.
    t_lccat = models.FloatField(db_column='T_LCCAT')  # Field name made lowercase.
    t_lccbt = models.FloatField(db_column='T_LCCBT')  # Field name made lowercase.
    t_dccat = models.FloatField(db_column='T_DCCAT')  # Field name made lowercase.
    t_dccbt = models.FloatField(db_column='T_DCCBT')  # Field name made lowercase.
    wallthickt = models.FloatField(db_column='WALLTHICKT')  # Field name made lowercase.
    warningt = models.TextField(db_column='WARNINGT', blank=True, null=True)  # Field name made lowercase.
    deptht = models.FloatField(db_column='DEPTHT')  # Field name made lowercase.
    pextt = models.FloatField(db_column='PEXTT')  # Field name made lowercase.
    pint1t = models.FloatField(db_column='PINT1T')  # Field name made lowercase.
    pint2t = models.FloatField(db_column='PINT2T')  # Field name made lowercase.
    faxlforcet = models.FloatField(db_column='FAXLFORCET')  # Field name made lowercase.
    eaxlforcet = models.FloatField(db_column='EAXLFORCET')  # Field name made lowercase.
    fmomentt = models.FloatField(db_column='FMOMENTT')  # Field name made lowercase.
    emomentt = models.FloatField(db_column='EMOMENTT')  # Field name made lowercase.
    fstraint = models.FloatField(db_column='FSTRAINT')  # Field name made lowercase.
    estraint = models.FloatField(db_column='ESTRAINT')  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_DNV_COMPONENT'


class OutputEquipment(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    method = models.IntegerField(db_column='METHOD')  # Field name made lowercase.
    fx_limit = models.FloatField(db_column='FX_LIMIT')  # Field name made lowercase.
    fy_limit = models.FloatField(db_column='FY_LIMIT')  # Field name made lowercase.
    fz_limit = models.FloatField(db_column='FZ_LIMIT')  # Field name made lowercase.
    mx_limit = models.FloatField(db_column='MX_LIMIT')  # Field name made lowercase.
    my_limit = models.FloatField(db_column='MY_LIMIT')  # Field name made lowercase.
    mz_limit = models.FloatField(db_column='MZ_LIMIT')  # Field name made lowercase.
    fres_limit = models.FloatField(db_column='FRES_LIMIT')  # Field name made lowercase.
    mres_limit = models.FloatField(db_column='MRES_LIMIT')  # Field name made lowercase.
    passfail = models.FloatField(db_column='PASSFAIL')  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.
    fres = models.FloatField(db_column='FRES')  # Field name made lowercase.
    mres = models.FloatField(db_column='MRES')  # Field name made lowercase.
    fx_per = models.FloatField(db_column='FX_PER')  # Field name made lowercase.
    fy_per = models.FloatField(db_column='FY_PER')  # Field name made lowercase.
    fz_per = models.FloatField(db_column='FZ_PER')  # Field name made lowercase.
    mx_per = models.FloatField(db_column='MX_PER')  # Field name made lowercase.
    my_per = models.FloatField(db_column='MY_PER')  # Field name made lowercase.
    mz_per = models.FloatField(db_column='MZ_PER')  # Field name made lowercase.
    fres_per = models.FloatField(db_column='FRES_PER')  # Field name made lowercase.
    mres_per = models.FloatField(db_column='MRES_PER')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_EQUIPMENT'


class OutputGlobalElementForces(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    axial_forcef = models.FloatField(db_column='AXIAL_FORCEF')  # Field name made lowercase.
    shear_forcef = models.FloatField(db_column='SHEAR_FORCEF')  # Field name made lowercase.
    bending_momentf = models.FloatField(db_column='BENDING_MOMENTF')  # Field name made lowercase.
    torsion_momentf = models.FloatField(db_column='TORSION_MOMENTF')  # Field name made lowercase.
    axial_forcet = models.FloatField(db_column='AXIAL_FORCET')  # Field name made lowercase.
    shear_forcet = models.FloatField(db_column='SHEAR_FORCET')  # Field name made lowercase.
    bending_momentt = models.FloatField(db_column='BENDING_MOMENTT')  # Field name made lowercase.
    torsion_momentt = models.FloatField(db_column='TORSION_MOMENTT')  # Field name made lowercase.
    fxf = models.FloatField(db_column='FXF')  # Field name made lowercase.
    fyf = models.FloatField(db_column='FYF')  # Field name made lowercase.
    fzf = models.FloatField(db_column='FZF')  # Field name made lowercase.
    fxt = models.FloatField(db_column='FXT')  # Field name made lowercase.
    fyt = models.FloatField(db_column='FYT')  # Field name made lowercase.
    fzt = models.FloatField(db_column='FZT')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mxf = models.FloatField(db_column='MXF')  # Field name made lowercase.
    myf = models.FloatField(db_column='MYF')  # Field name made lowercase.
    mzf = models.FloatField(db_column='MZF')  # Field name made lowercase.
    mxt = models.FloatField(db_column='MXT')  # Field name made lowercase.
    myt = models.FloatField(db_column='MYT')  # Field name made lowercase.
    mzt = models.FloatField(db_column='MZT')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_GLOBAL_ELEMENT_FORCES'


class OutputHangers(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    numreq = models.IntegerField(db_column='NUMREQ')  # Field name made lowercase.
    fignum = models.TextField(db_column='FIGNUM', blank=True, null=True)  # Field name made lowercase.
    size = models.TextField(db_column='SIZE', blank=True, null=True)  # Field name made lowercase.
    vert_movement = models.FloatField(db_column='VERT_MOVEMENT')  # Field name made lowercase.
    hot_load = models.FloatField(db_column='HOT_LOAD')  # Field name made lowercase.
    th_install_load = models.FloatField(db_column='TH_INSTALL_LOAD')  # Field name made lowercase.
    ac_install_load = models.FloatField(db_column='AC_INSTALL_LOAD')  # Field name made lowercase.
    spring_rate = models.FloatField(db_column='SPRING_RATE')  # Field name made lowercase.
    hor_movement = models.FloatField(db_column='HOR_MOVEMENT')  # Field name made lowercase.
    load_variation = models.FloatField(db_column='LOAD_VARIATION')  # Field name made lowercase.
    manuf = models.TextField(db_column='MANUF', blank=True, null=True)  # Field name made lowercase.
    load_units = models.TextField(db_column='LOAD_UNITS', blank=True, null=True)  # Field name made lowercase.
    movement_units = models.TextField(db_column='MOVEMENT_UNITS', blank=True, null=True)  # Field name made lowercase.
    spring_units = models.TextField(db_column='SPRING_UNITS', blank=True, null=True)  # Field name made lowercase.
    hor_movement_axial = models.FloatField(db_column='HOR_MOVEMENT_AXIAL')  # Field name made lowercase.
    hor_movement_lateral = models.FloatField(db_column='HOR_MOVEMENT_LATERAL')  # Field name made lowercase.
    design_info = models.TextField(db_column='DESIGN_INFO', blank=True, null=True)  # Field name made lowercase.
    hgr_tag = models.TextField(db_column='HGR_TAG', blank=True, null=True)  # Field name made lowercase.
    hgr_guid = models.TextField(db_column='HGR_GUID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_HANGERS'


class OutputLocalElementForces(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    fxf = models.FloatField(db_column='FXF')  # Field name made lowercase.
    fyf = models.FloatField(db_column='FYF')  # Field name made lowercase.
    fzf = models.FloatField(db_column='FZF')  # Field name made lowercase.
    fxt = models.FloatField(db_column='FXT')  # Field name made lowercase.
    fyt = models.FloatField(db_column='FYT')  # Field name made lowercase.
    fzt = models.FloatField(db_column='FZT')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mxf = models.FloatField(db_column='MXF')  # Field name made lowercase.
    myf = models.FloatField(db_column='MYF')  # Field name made lowercase.
    mzf = models.FloatField(db_column='MZF')  # Field name made lowercase.
    mxt = models.FloatField(db_column='MXT')  # Field name made lowercase.
    myt = models.FloatField(db_column='MYT')  # Field name made lowercase.
    mzt = models.FloatField(db_column='MZT')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_LOCAL_ELEMENT_FORCES'


class OutputRestraints(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    node_name = models.TextField(db_column='NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    resultantf = models.FloatField(db_column='RESULTANTF')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.
    resultantm = models.FloatField(db_column='RESULTANTM')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    type = models.TextField(db_column='TYPE', blank=True, null=True)  # Field name made lowercase.
    res_tag = models.TextField(db_column='RES_TAG', blank=True, null=True)  # Field name made lowercase.
    res_guid = models.TextField(db_column='RES_GUID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_RESTRAINTS'


class OutputRestraintsSummary(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.
    node_name = models.TextField(db_column='NODE_NAME', blank=True, null=True)  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    fx = models.FloatField(db_column='FX')  # Field name made lowercase.
    fy = models.FloatField(db_column='FY')  # Field name made lowercase.
    fz = models.FloatField(db_column='FZ')  # Field name made lowercase.
    resultantf = models.FloatField(db_column='RESULTANTF')  # Field name made lowercase.
    funits = models.TextField(db_column='FUNITS', blank=True, null=True)  # Field name made lowercase.
    mx = models.FloatField(db_column='MX')  # Field name made lowercase.
    my = models.FloatField(db_column='MY')  # Field name made lowercase.
    mz = models.FloatField(db_column='MZ')  # Field name made lowercase.
    resultantm = models.FloatField(db_column='RESULTANTM')  # Field name made lowercase.
    munits = models.TextField(db_column='MUNITS', blank=True, null=True)  # Field name made lowercase.
    type = models.TextField(db_column='TYPE', blank=True, null=True)  # Field name made lowercase.
    res_tag = models.TextField(db_column='RES_TAG', blank=True, null=True)  # Field name made lowercase.
    res_guid = models.TextField(db_column='RES_GUID', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_RESTRAINTS_SUMMARY'


class OutputStress(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    from_node = models.IntegerField(db_column='FROM_NODE')  # Field name made lowercase.
    to_node = models.IntegerField(db_column='TO_NODE')  # Field name made lowercase.
    lcase_num = models.IntegerField(db_column='LCASE_NUM')  # Field name made lowercase.
    case = models.TextField(db_column='CASE', blank=True, null=True)  # Field name made lowercase.
    lcase_name = models.TextField(db_column='LCASE_NAME', blank=True, null=True)  # Field name made lowercase.
    piping_code = models.TextField(db_column='PIPING_CODE', blank=True, null=True)  # Field name made lowercase.
    check_status = models.TextField(db_column='CHECK_STATUS', blank=True, null=True)  # Field name made lowercase.
    axial_stressf = models.FloatField(db_column='AXIAL_STRESSF')  # Field name made lowercase.
    bending_stressf = models.FloatField(db_column='BENDING_STRESSF')  # Field name made lowercase.
    torsion_stressf = models.FloatField(db_column='TORSION_STRESSF')  # Field name made lowercase.
    hoop_stressf = models.FloatField(db_column='HOOP_STRESSF')  # Field name made lowercase.
    stress_units = models.TextField(db_column='STRESS_UNITS', blank=True, null=True)  # Field name made lowercase.
    tresdmaxf = models.FloatField(db_column='TRESDMAXF')  # Field name made lowercase.
    sifinf = models.FloatField(db_column='SIFINF')  # Field name made lowercase.
    sifoutf = models.FloatField(db_column='SIFOUTF')  # Field name made lowercase.
    code_stressf = models.FloatField(db_column='CODE_STRESSF')  # Field name made lowercase.
    allow_stressf = models.FloatField(db_column='ALLOW_STRESSF')  # Field name made lowercase.
    prct_strf = models.FloatField(db_column='PRCT_STRF')  # Field name made lowercase.
    axial_stresst = models.FloatField(db_column='AXIAL_STRESST')  # Field name made lowercase.
    bending_stresst = models.FloatField(db_column='BENDING_STRESST')  # Field name made lowercase.
    torsion_stresst = models.FloatField(db_column='TORSION_STRESST')  # Field name made lowercase.
    hoop_stresst = models.FloatField(db_column='HOOP_STRESST')  # Field name made lowercase.
    tresdmaxt = models.FloatField(db_column='TRESDMAXT')  # Field name made lowercase.
    sifint = models.FloatField(db_column='SIFINT')  # Field name made lowercase.
    sifoutt = models.FloatField(db_column='SIFOUTT')  # Field name made lowercase.
    code_stresst = models.FloatField(db_column='CODE_STRESST')  # Field name made lowercase.
    allow_stresst = models.FloatField(db_column='ALLOW_STRESST')  # Field name made lowercase.
    prct_strt = models.FloatField(db_column='PRCT_STRT')  # Field name made lowercase.
    element_name = models.TextField(db_column='ELEMENT_NAME', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'OUTPUT_STRESS'


class RestraintExcludeTableUser(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    node = models.IntegerField(db_column='NODE')  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'RESTRAINT_EXCLUDE_TABLE_USER'


class RestraintTypes(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    res_typeid = models.IntegerField(db_column='RES_TYPEID')  # Field name made lowercase.
    res_type = models.TextField(db_column='RES_TYPE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'RESTRAINT_TYPES'


class SifOrTeeType(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='DDsId', blank=True,
                              null=True)  # Field name made lowercase.
    siftypeid = models.IntegerField(db_column='SIFTYPEID')  # Field name made lowercase.
    sif_tee_type = models.TextField(db_column='SIF_TEE_TYPE', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'SIF_OR_TEE_TYPE'


class Efmigrationshistory(models.Model):
    migrationid = models.CharField(db_column='MigrationId', primary_key=True,
                                   max_length=150)  # Field name made lowercase.
    productversion = models.CharField(db_column='ProductVersion', max_length=32)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = '__EFMigrationsHistory'


class TbAdmissiveismaximossuporte(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)  # Field name made lowercase.
    diametro = models.FloatField(db_column='Diametro', blank=True, null=True)  # Field name made lowercase.
    maximoforca = models.FloatField(db_column='MaximoForca', blank=True, null=True)  # Field name made lowercase.
    maximomomento = models.FloatField(db_column='MaximoMomento', blank=True, null=True)  # Field name made lowercase.

    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_admissiveismaximossuporte'


class PrioridadeSuportePrim(models.Model):
    id = models.AutoField(db_column='tb_spp_pr_id', primary_key=True)
    Prioridade = models.CharField(db_column='tb_spp_pr_pr', blank=True, null=True, max_length=100)

    class Meta:
        managed = True
        db_table = 'tb_spprim_prior'

    def __unicode__(self):
        return (self.Prioridade)

    def __str__(self):
        return self.Prioridade


class SuportePrimario(models.Model):
    id = models.AutoField(db_column='tb_spflx_id', primary_key=True)
    diametro = models.FloatField(db_column='tb_spflx_diam', blank=True, null=True)
    NomeSuporte = models.CharField(db_column='tb_spflx_nome', blank=True, null=True, max_length=45)
    Spref = models.CharField(db_column='tb_spflx_spref', blank=True, null=True, max_length=45)
    P1Label = models.CharField(db_column='tb_spflx_p1lbl', blank=True, null=True, max_length=45)
    P2Label = models.CharField(db_column='tb_spflx_p2lbl', blank=True, null=True, max_length=45)
    P3Label = models.CharField(db_column='tb_spflx_p3lbl', blank=True, null=True, max_length=45)
    P4Label = models.CharField(db_column='tb_spflx_p4lbl', blank=True, null=True, max_length=45)
    P5Label = models.CharField(db_column='tb_spflx_p5lbl', blank=True, null=True, max_length=45),
    P6Label = models.CharField(db_column='tb_spflx_p6lbl', blank=True, null=True, max_length=45)
    P7Label = models.CharField(db_column='tb_spflx_p7lbl', blank=True, null=True, max_length=45)
    P8Label = models.CharField(db_column='tb_spflx_p8lbl', blank=True, null=True, max_length=45)
    P9Label = models.CharField(db_column='tb_spflx_p9lbl', blank=True, null=True, max_length=45)
    P10Label = models.CharField(db_column='tb_spflx_p10lbl', blank=True, null=True, max_length=45)

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'tb_suportes_prim_flx'


class InfoSuportePrimario(models.Model):
    id = models.AutoField(db_column='tb_inf_sp_id', primary_key=True)  # Field name made lowercase.
    ddsid = models.ForeignKey(Infoimports, models.DO_NOTHING, db_column='tb_inf_sp_id_InfI', blank=True,
                              null=True)  # Field name made lowercase.
    IDCaesar = models.IntegerField(db_column='tb_inf_sp_idflex')  # Field name made lowercase.
    TipoPrimario = models.ForeignKey(SuportePrimario, models.DO_NOTHING, db_column='tb_inf_sp_tipo', blank=True,
                                     null=True)  # Field name made lowercase.
    P1Val = models.FloatField(db_column='tb_inf_sp_p1val', blank=True, null=True)
    P2Val = models.FloatField(db_column='tb_inf_sp_p2val', blank=True, null=True)
    P3Val = models.FloatField(db_column='tb_inf_sp_p3val', blank=True, null=True)
    P4Val = models.FloatField(db_column='tb_inf_sp_p4val', blank=True, null=True)
    P5Val = models.FloatField(db_column='tb_inf_sp_p5val', blank=True, null=True)
    P6Val = models.FloatField(db_column='tb_inf_sp_p6val', blank=True, null=True)
    P7Val = models.FloatField(db_column='tb_inf_sp_p7val', blank=True, null=True)
    P8Val = models.FloatField(db_column='tb_inf_sp_p8val', blank=True, null=True)
    P9Val = models.FloatField(db_column='tb_inf_sp_p9val', blank=True, null=True)
    P10Val = models.FloatField(db_column='tb_inf_sp_p10val', blank=True, null=True)
    Imagem = models.CharField(db_column='tb_inf_sp_img', blank=True, null=True, max_length=45)
    Area = models.CharField(db_column='tb_inf_sp_area', blank=True, null=True, max_length=45)
    Comentario = models.TextField(db_column='tb_inf_sp_coment', blank=True, null=True)
    Observacao = models.TextField(db_column='tb_inf_sp_obs', blank=True, null=True)
    Responsavel = models.CharField(db_column='tb_inf_sp_resp', blank=True, null=True, max_length=45)
    DataAtendido = models.DateField(db_column='tb_inf_sp_atend', blank=True, null=True)
    Prioridade = models.ForeignKey(PrioridadeSuportePrim, models.DO_NOTHING, db_column='tb_inf_sp_id_prior', blank=True,
                                   null=True)
    Diametro = models.FloatField(db_column='tb_inf_sp_diam', blank=True, null=True)
    Linha = models.CharField(db_column='tb_inf_sp_linha', blank=True, null=True, max_length=100)
    Material = models.CharField(db_column='tb_inf_sp_mat', blank=True, null=True, max_length=100)
    Nome = models.CharField(db_column='tb_inf_sp_nome', blank=True, null=True, max_length=100)

    class Meta:
        app_label = 'flexibilidade'
        managed = True
        db_table = 'tb_info_sup_prim'


class TbAtividadesIdentificador(models.Model):
    tb_atv_ident_id = models.AutoField(primary_key=True)  # Field name made lowercase.
    tb_atv_ident_identif = models.CharField(max_length=10)
    tb_atv_ident_descritivo = models.CharField(max_length=100)
   
    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_atividades_identificador'

class TbAtividadesFlexStatus(models.Model):
    tb_atvfl_st_id = models.AutoField(primary_key=True)  # Field name made lowercase.
    tb_atvfl_st_nome = models.CharField(max_length=45)
    tb_atvfl_st_avanco = models.FloatField()
    tb_atvfl_st_nomerefe = models.CharField(max_length=45)

    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_atividades_flex_status'

class TbAtividadesFlex(models.Model):
    tb_atvflex_id = models.AutoField(primary_key=True)  # Field name made lowercase.
    tb_atvflex_serialnumber = models.IntegerField()
    tb_atvflex_identificador = models.ForeignKey(TbAtividadesIdentificador, models.DO_NOTHING, blank=True, null=True, db_column='tb_atvflex_identificador')
    tb_atvflex_os = models.ForeignKey(TbServiceOrder, models.DO_NOTHING,blank=True, null=True, db_column='tb_atvflex_os')
    tb_atvflex_sistema = models.TextField(blank=True, null=True)
    tb_atvflex_revisao = models.IntegerField()
    tb_atvflex_id_inim = models.ForeignKey(Infoimports, models.DO_NOTHING, blank=True, null=True, db_column='tb_atvflex_id_inim')
    tb_atvflex_obs_entr = models.TextField(blank=True, null=True)
    tb_atvflex_obs_said = models.TextField(blank=True, null=True)
    tb_atvflex_dt_inicio = models.DateField()
    tb_atvflex_dt_final = models.DateField()
    tb_atvflex_titulo = models.CharField(blank=True, null=True, max_length=100)
    tb_atvflex_hyd = models.FloatField(blank=True, null=True, default=None)
    tb_atvflex_sus = models.FloatField(blank=True, null=True, default=None)
    tb_atvflex_ope = models.FloatField(blank=True, null=True, default=None)
    tb_atvflex_exp = models.FloatField(blank=True, null=True, default=None)
    tb_atvflex_f1 = models.FloatField(blank=True, null=True, default=None)
    tb_atvflex_status = models.ForeignKey(TbAtividadesFlexStatus, models.DO_NOTHING, blank=True, null=True, db_column='tb_atvflex_status')
    tb_atvflex_idr0 = models.IntegerField(db_column='tb_atvflex_idr0')
    objects: models.Manager()
    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_atividades_flex'


def group_based_upload_to_arquivo_atividade(instance, filename):
    return "OS_{}/{}/R{}/Arquivos/{}".format(instance.tb_atvflex_arq_id_atvflex.tb_atvflex_os.tb_so_num,
                                                       instance.tb_atvflex_arq_id_atvflex.tb_atvflex_identificador.tb_atv_ident_identif + '{0}'.format(str(instance.tb_atvflex_arq_id_atvflex.tb_atvflex_serialnumber).zfill(3)),
                                                       instance.tb_atvflex_arq_id_atvflex.tb_atvflex_revisao,
                                                       filename)

class TbAtividadesFlexArquivos(models.Model):
    tb_atvflex_arq_id = models.AutoField(primary_key=True)  # Field name made lowercase.
    tb_atvflex_arq_id_atvflex = models.ForeignKey(TbAtividadesFlex, models.DO_NOTHING, blank=True, null=True, db_column='tb_atvflex_arq_id_atvflex')
    tb_atvflex_arq_desc = models.TextField()
    tb_atvflex_arq_pers = models.ForeignKey(TbPerson, models.DO_NOTHING, blank=True, null=True, db_column='tb_atvflex_arq_pers')
    tb_atvflex_arq_dt_upload = models.DateTimeField();
    tb_atvflex_arq_arquivo = models.FileField(upload_to=group_based_upload_to_arquivo_atividade, storage=fs, blank=True,
                                   null=True)
    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_atividades_flex_arquivos'


class TbAtivFlexHourPerson(models.Model):
    tb_atvflex_hper_id = models.AutoField(primary_key=True)  # Field name made lowercase.
    tb_atvflex_hper_atividade = models.ForeignKey(TbAtividadesFlex, models.DO_NOTHING, blank=True, null=True, db_column='tb_atvflex_hper_atividade')
    tb_atvflex_hper_per = models.ForeignKey(TbPerson, models.DO_NOTHING, blank=True, null=True, db_column='tb_atvflex_hper_per')
    tb_atvflex_hper_hour = models.FloatField()
    tb_atvflex_hper_dt_inser = models.DateField()
    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_atividades_flex_hour_person'

class TbVinculoAtividadeSistema(models.Model):
    tb_vc_at_sis_id = models.AutoField(primary_key=True)  # Field name made lowercase.
    tb_vc_at_sis_sistema_id = models.ForeignKey(TbSystemFlex, models.DO_NOTHING, blank=True, null=True, db_column='tb_vc_at_sis_sistema_id')
    tb_vc_at_sis_atividade_id = models.ForeignKey(TbAtividadesFlex, models.DO_NOTHING, blank=True, null=True, db_column='tb_vc_at_sis_atividade_id')
    class Meta:
        app_label = 'flexibilidade'
        managed = False
        db_table = 'tb_vinculo_atividade_sistema'
