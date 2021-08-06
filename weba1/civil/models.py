import django
from django.core.files.storage import FileSystemStorage
from django.db import models
from datetime import datetime
from datetime import date
from a1hub.models import TbServiceOrder
from weba1.settings import CELERY_TIMEZONE
from django.utils import timezone


from django.db.models import Q
# Create your models here.
#Comando Migration:  py manage.py migrate civil --database=a1civ_db

class OrdemServico(models.Model):
    id = models.AutoField(db_column='tb_os_id', primary_key=True)
    OS = models.CharField(max_length=100, db_column='tb_os_os', blank=True, null=True, )
    DataInicio = models.DateTimeField(db_column='tb_os_datainicio', blank=True, null=True)
    IDA1HUB = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_so_id_fk', blank=True)
    DataFinalPlanejamento = models.DateField(db_column='tb_os_datafinalplanejamento', blank=True, null=True)
    DataConclusao = models.DateField(db_column='tb_os_dataconclusao', blank=True, null=True)
    objects: models.Manager()
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if(self.pk):
            self.OS = (TbServiceOrder.objects.get(tb_so_id=self.IDA1HUB.tb_so_id)).tb_so_num
            self.DataInicio = (TbServiceOrder.objects.get(tb_so_id=self.IDA1HUB.tb_so_id)).tb_so_open_date

    class Meta:
        managed = True
        db_table = 'tb_ordem_servico'

    def __unicode__(self):
        return (TbServiceOrder.objects.get(tb_so_id=self.IDA1HUB.tb_so_id).tb_so_num)

    def __str__(self):
        return self.OS

class Disciplina(models.Model):#Alterar nome campos BD e tabela
    id = models.AutoField(db_column='tb_disc_id', primary_key=True)
    Nome = models.CharField(db_column='tb_disc_nome', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_disciplinas'

    def __str__(self):
        return self.Nome

class StatusAtividade(models.Model):
    id = models.AutoField(db_column='tb_sttatv_id', primary_key=True)
    Status = models.CharField(db_column='tb_sttatv_status', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_status_atividade'

    def __str__(self):
        return self.Status

class TipoDocumentoAtividade(models.Model):
    id = models.AutoField(db_column='tb_tda_id', primary_key=True)
    TipoDocumento = models.CharField(db_column='tb_tda_tipo_doc', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_tipo_documento_atividade'

    def __str__(self):
        return self.TipoDocumento

class FinalidadeAtividade(models.Model):
    id = models.AutoField(db_column='tb_fin_at_id', primary_key=True)
    Finalidade = models.CharField(db_column='tb_fin_at_finalidade', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_finalidade_atividade'

    def __str__(self):
        return self.Finalidade


class StatusEmissao(models.Model):
    id = models.AutoField(db_column='tb_st_emi_id', primary_key=True)
    NomeStatus = models.CharField(db_column='tb_st_emi_nome', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='tb_st_emi_prog', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_status_emissao'
        
    def __unicode__(self):
        return self.NomeStatus

    def __str__(self):
        return self.NomeStatus

class Atividade(models.Model):
    id = models.AutoField(db_column='tb_atv_id', primary_key=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_atv_os', blank=True, null=True)
    Disciplina = models.ForeignKey(Disciplina, models.DO_NOTHING, db_column='tb_atv_disc', blank=True, null=True)
    Status = models.ForeignKey(StatusAtividade, models.DO_NOTHING, db_column='tb_atv_stts', blank=True, null=True)
    CodigoDocumento = models.CharField(db_column='tb_atv_cod_doc', blank=True, null=True, max_length=100)
    Revisao = models.CharField(db_column='tb_atv_rev', blank=True, null=True, max_length=100)
    QtdDesenhos = models.IntegerField(db_column='tb_atv_qtd_des', blank=True, null=True)
    IdPMO = models.IntegerField(db_column='tb_atv_id_pmo', blank=True, null=True)
    Tag = models.CharField(db_column='tb_atv_tag', blank=True, null=True, max_length=100)
    ComentarioCliente = models.BooleanField(db_column='tb_atv_coment_cli', default=False)
    StatusPDMSEngVolumetrica = models.CharField(db_column='tb_atv_stts_pdms_eng', blank=True, null=True, max_length=100)
    AreaCorrespondente = models.CharField(db_column='tb_atv_ar_corr', blank=True, null=True, max_length=100)
    Descricao = models.TextField(db_column='tb_atv_desc', blank=True, null=True)
    TipoDocumento = models.ForeignKey(TipoDocumentoAtividade, models.DO_NOTHING, db_column='tb_atv_tip_doc', blank=True, null=True)
    Finalidade = models.ForeignKey(FinalidadeAtividade, models.DO_NOTHING, db_column='tb_atv_final', blank=True, null=True)
    ResponsavelEmissao = models.CharField(db_column='tb_atv_resp_em', blank=True, null=True, max_length=100)
    DataPrazoEmissao = models.DateField(db_column='tb_atv_dt_prz_em', blank=True, null=True)
    DataEmitido = models.DateField(db_column='tb_atv_dt_emitido', blank=True, null=True)
    StatusEmissao = models.ForeignKey(StatusEmissao, models.DO_NOTHING, db_column='tb_atv_stt_emi', blank=True, null=True)
    NumeroGR = models.CharField(db_column='tb_atv_num_gr', blank=True, null=True, max_length=100)
    StatusHold = models.CharField(db_column='tb_atv_stt_hld', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_atividades'
        unique_together = (('OS', 'CodigoDocumento', 'Revisao'),)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        if(self.StatusEmissao is None):
            self.StatusEmissao = StatusEmissao.objects.get(Progresso=0)
        Holds = Hold.objects.filter(Atividade=self).filter(ComentariosHoldResolvido__isnull=True ,ComentariosEmitidoComHold__isnull=True)
        
        if(self.id):
            if(len(Holds) > 0):
                self.StatusHold = "Hold"
            else:
                #self.StatusHold = self.Status.Status
                self.StatusHold = "Free"


class ProjetoReferencia(models.Model):
    id = models.AutoField(db_column='tb_proj_ref_id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    Nome = models.CharField(db_column='tb_proj_ref_nome', blank=True, null=True, max_length=100)
    Titulo = models.CharField(db_column='tb_proj_ref_titulo', blank=True, null=True, max_length=200)
    Descricao = models.TextField(db_column='tb_proj_ref_desc', blank=True, null=True)
    DataObservacao = models.DateField(db_column='tb_proj_ref_dt_obs', blank=True, null=True, default=date.today)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_projeto_referencia'


class Hold(models.Model):
    id = models.AutoField(db_column='tb_hld_id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_hld_ativ', blank=True, null=True)
    Comentarios = models.TextField(db_column='tb_hld_coment', blank=True, null=True)
    TituloHold = models.CharField(db_column='tb_hld_titulo', blank=True, null=True, max_length=100)
    ResponsavelHold = models.CharField(db_column='tb_hld_resp', blank=True, null=True, max_length=100)
    DataHold = models.DateField(db_column='tb_hld_data', blank=True, null=True, default=date.today)
    DataHoldResolvido = models.DateField(db_column='tb_hld_dt_resolv', blank=True, null=True)
    ComentariosHoldResolvido = models.TextField(db_column='tb_hld_coment_hold', blank=True, null=True)
    ResponsavelHoldResolvido = models.CharField(db_column='tb_hld_resp_hold_res', blank=True, null=True, max_length=100)
    EmitidoComHold = models.BooleanField(db_column='tb_hld_em_c_hld', default=False, null=True)
    DataEmitidoComHold = models.DateField(db_column='tb_hld_dt_em_c-hld', blank=True, null=True, max_length=100)
    ComentariosEmitidoComHold = models.TextField(db_column='tb_hld_com_em_hld', blank=True, null=True)
    ResponsavelEmitidoComHold = models.CharField(db_column='tb_hld_resp_em_hld', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_hold'


class ComentarioAtividade(models.Model):
    id = models.AutoField(db_column='tb_com_atv_id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_com_atv_atividade', blank=True, null=True)
    DataComentario = models.DateField(db_column='tb_com_atv_data_com', blank=True, null=True, default=date.today)
    Comentario = models.TextField(db_column='tb_com_atv_com', blank=True, null=True)
    ResponsavelComentario = models.CharField(db_column='tb_com_atv_resp_com', blank=True, null=True, max_length=100)
    TipoComentario = models.CharField(db_column='tb_com_atv_tp_com', blank=True, null=True, max_length=100, default='Atividade')
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_comentario_atividade'


class StatusConceitoEstudo(models.Model):
    id = models.AutoField(db_column='tb_stt_con_es_id', primary_key=True)
    NomeStatus = models.CharField(db_column='tb_stt_con_es_nome', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='tb_stt_con_es_prog', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_status_conc_est'

    def __unicode__(self):
        return self.NomeStatus

    def __str__(self):
        return self.NomeStatus


class ConceitoEstudo(models.Model):
    id = models.AutoField(db_column='tb_conc_est_id', primary_key=True)
    Responsavel = models.CharField(db_column='tb_conc_est_resp', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_conc_est_atv', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='tb_conc_est_dt_plan', blank=True, null=True)
    DataConclusao = models.DateField(db_column='tb_conc_est_dt_conc', blank=True, null=True)
    Status = models.ForeignKey(StatusConceitoEstudo, models.DO_NOTHING, db_column='tb_conc_est_stat', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_conc_est_os', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='tb_conc_est_dt_cad', blank=True, null=True, auto_now_add=True)
    DataNaoIniciado = models.DateField(db_column='tb_conc_est_dt_n_inic', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='tb_conc_est_dt_and', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='tb_conc_est_dt_rev', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='tb_conc_est_resp_n_ini', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='tb_conc_est_resp_and', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='tb_conc_est_resp_rev', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='tb_conc_est_resp_conc', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_conceito_estudo'

    def __unicode__(self):
        return self.Status

    def __str__(self):
        return self.Status


class StatusCalculo(models.Model):
    id = models.AutoField(db_column='tb_stt_clc_id', primary_key=True)
    NomeStatus = models.CharField(db_column='tb_stt_clc_nome', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='tb_stt_clc_prog', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_status_calculo'
        
    def __unicode__(self):
        return self.NomeStatus

    def __str__(self):
        return self.NomeStatus


class Calculo(models.Model):
    id = models.AutoField(db_column='tb_calc_id', primary_key=True)
    Responsavel = models.CharField(db_column='tb_calc_resp', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_calc_id_ativ', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='tb_calc_dt_plan_int', blank=True, null=True)
    DataConclusao = models.DateField(db_column='tb_calc_dt_conc', blank=True, null=True)
    Status = models.ForeignKey(StatusCalculo, models.DO_NOTHING, db_column='tb_calc_stat', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_calc_id_os', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='tb_calc_dt_cad', blank=True, null=True, default=datetime.now)
    DataNaoIniciado = models.DateField(db_column='tb_calc_dt_n_ini', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='tb_calc_dt_and', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='tb_calc_dt_rev', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='tb_calc_resp_n_ini', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='tb_calc_resp_and', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='tb_calc_resp_rev', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='tb_calc_resp_conc', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_calculo'


class StatusModelo(models.Model):
    id = models.AutoField(db_column='tb_st_mod_id', primary_key=True)
    NomeStatus = models.CharField(db_column='tb_st_mod_nome', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='tb_st_mod_prog', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_status_modelo'
        
    def __unicode__(self):
        return self.NomeStatus

    def __str__(self):
        return self.NomeStatus


class TipoVerificacao(models.Model):
    id = models.AutoField(db_column='tb_tp_ver_id', primary_key=True)
    Nome = models.CharField(db_column='tb_tp_ver_nom', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_tipo_verificacao'
        
    def __unicode__(self):
        return self.Nome

    def __str__(self):
        return self.Nome


class LVEVerificacao(models.Model):
    id = models.AutoField(db_column='tb_lve_v_id', primary_key=True)
    Disciplina = models.ForeignKey(Disciplina, models.DO_NOTHING, db_column='tb_lve_v_id_disc', blank=True, null=True)
    TipoVerificacao = models.ForeignKey(TipoVerificacao, models.DO_NOTHING, db_column='tb_lve_v_id_tp_v', blank=True, null=True)
    CodigoDocumento = models.CharField(db_column='tb_lve_v_cod_doc', blank=True, null=True, max_length=100)
    Titulo = models.CharField(db_column='tb_lve_v_tit', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_lve_verificacao'
        
    def __unicode__(self):
        return self.Titulo

    def __str__(self):
        return self.Titulo


class ItemLVEVerificacao(models.Model):
    id = models.AutoField(db_column='tb_it_lve_v_Id', primary_key=True)
    Nome = models.CharField(db_column='tb_it_lve_v_nom', blank=True, null=True, max_length=250)
    Selecao = models.CharField(db_column='tb_it_lve_v_sel', blank=True, null=True, max_length=100)
    Grupo = models.CharField(db_column='tb_it_lve_v_grp', blank=True, null=True, max_length=100)
    LVEVerificacao = models.ForeignKey(LVEVerificacao, models.DO_NOTHING, db_column='tb_it_lve_v_id_lve', blank=True, null=True)
    PesoItem = models.DecimalField(db_column='tb_it_lve_v_peso', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_item_lve_verif'
        
    def __unicode__(self):
        return self.Nome

    def __str__(self):
        return self.Nome


class StatusDocumento(models.Model):
    id = models.AutoField(db_column='tb_stt_doc_id', primary_key=True)
    NomeStatus = models.CharField(db_column='tb_stt_doc_nome', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='tb_stt_doc_prog', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_status_doc'
        
    def __unicode__(self):
        return self.NomeStatus

    def __str__(self):
        return self.NomeStatus


class StatusVerificacao(models.Model):
    id = models.AutoField(db_column='tb_stt_ver_id', primary_key=True)
    NomeStatus = models.CharField(db_column='tb_stt_ver_stt', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='tb_stt_ver_prog', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_status_verif'
        
    def __unicode__(self):
        return self.NomeStatus

    def __str__(self):
        return self.NomeStatus


class Modelo(models.Model):
    id = models.AutoField(db_column='tb_mod_id', primary_key=True)
    Responsavel = models.CharField(db_column='tb_mod_resp', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_mod_id_ativ', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='tb_mod_dt_plan_int', blank=True, null=True)
    DataConclusao = models.DateField(db_column='tb_mod_dt_conc', blank=True, null=True)
    Status = models.ForeignKey(StatusModelo, models.DO_NOTHING, db_column='tb_mod_id_stt', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_mod_id_OS', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='tb_mod_dt_cad', blank=True, null=True, default=datetime.now)
    DataNaoIniciado = models.DateField(db_column='tb_mod_dt_n_ini', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='tb_mod_dt_and', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='tb_mod_dt_rev', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='tb_mod_resp_n_ini', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='tb_mod_resp_and', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='tb_mod_resp_rev', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='tb_mod_resp_conc', blank=True, null=True, max_length=100)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_modelo'


class Documento(models.Model):
    id = models.AutoField(db_column='tb_doc_id', primary_key=True)
    Responsavel = models.CharField(db_column='tb_doc_resp', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_doc_id_ativ', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='tb_doc_dt_plan', blank=True, null=True)
    DataConclusao = models.DateField(db_column='tb_doc_dt_conc', blank=True, null=True)
    Status = models.ForeignKey(StatusDocumento, models.DO_NOTHING, db_column='tb_doc_id_stt', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_doc_id_os', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='tb_doc_dt_cad', blank=True, null=True, default=datetime.now)
    DataNaoIniciado = models.DateField(db_column='tb_doc_dt_n_ini', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='tb_doc_dt_and', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='tb_doc_dt_rev', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='tb_doc_resp_n_ini', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='tb_doc_resp_and', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='tb_doc_resp_rev', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='tb_doc_resp_conc', blank=True, null=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_documento'


class Verificacao(models.Model):
    id = models.AutoField(db_column='tb_verif_id', primary_key=True)
    Responsavel = models.CharField(db_column='tb_verif_resp', blank=True, null=True, max_length=100)
    Modelo = models.ForeignKey(Modelo, models.DO_NOTHING, db_column='tb_verif_id_mod', blank=True, null=True)
    Documento = models.ForeignKey(Documento, models.DO_NOTHING, db_column='tb_verif_id_doc', blank=True, null=True)
    Calculo = models.ForeignKey(Calculo, models.DO_NOTHING, db_column='tb_verif_id_calc', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='tb_verif_dt_plan', blank=True, null=True)
    DataConclusao = models.DateField(db_column='tb_verif_dt_conc', blank=True, null=True)
    Status = models.ForeignKey(StatusVerificacao, models.DO_NOTHING, db_column='tb_verif_stat', blank=True, null=True)
    DataNaoIniciado = models.DateField(db_column='tb_verif_dt_n_ini', blank=True, null=True)
    DataVerificado = models.DateField(db_column='tb_verif_dt_verif', blank=True, null=True)
    DataCorrigido = models.DateField(db_column='tb_verif_dt_corr', blank=True, null=True)
    DataCorrecaoAprovada = models.DateField(db_column='tb_verif_dt_corr_apr', blank=True, null=True)
    DataCorrecaoReprovada = models.DateField(db_column='tb_verif_dt_corr_rep', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='tb_verif_resp_n_ini', blank=True, null=True, max_length=100)
    ResponsavelVerificado = models.CharField(db_column='tb_verif_resp_ver', blank=True, null=True, max_length=100)
    ResponsavelCorrigido = models.CharField(db_column='tb_verif_resp_corr', blank=True, null=True, max_length=100)
    ResponsavelCorrecaoAprovada = models.CharField(db_column='tb_verif_resp_corr_ap', blank=True, null=True, max_length=100)
    ResponsavelCorrecaoReprovada = models.CharField(db_column='tb_verif_resp_corr_rep', blank=True, null=True, max_length=100)
    NotaAutomaticaAtv = models.FloatField(db_column='tb_verif_nota_auto', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_verif_id_os', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='tb_verif_dt_cad', blank=True, null=True, default=datetime.now)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_verif_id_ativ', blank=True, null=True)
    objects: models.Manager()
    
    class Meta:
        managed = True
        db_table = 'tb_verificacao'
        
    def CalcularNota(self):
        if(self.Status.NomeStatus != "Não Iniciada"):
            Preenchs = PreenchimentoLVE.objects.filter(Verificacao=self)
            nota = 100
            for item in Preenchs:
                if(item.ValorVerificacao == 'Х'):
                    nota = nota - item.PesoItem
            self.NotaAutomaticaAtv = nota
        else:
            self.NotaAutomaticaAtv = None


class UsuarioCadastroAtividades(models.Model):
    id = models.AutoField(db_column='tb_usr_conf_id', primary_key=True)
    Nome = models.CharField(db_column='tb_usr_conf_nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='tb_usr_conf_usr', blank=True, null=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_usuario_configuracao'


class UsuarioAdministrador(models.Model):
    id = models.AutoField(db_column='tb_usr_adm_id', primary_key=True)
    Nome = models.CharField(db_column='tb_usr_adm_nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='tb_usr_adm_usr', blank=True, null=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_usuario_admin'


class UsuarioRelatorios(models.Model):
    id = models.AutoField(db_column='tb_usr_rel_id', primary_key=True)
    Nome = models.CharField(db_column='tb_usr_rel_nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='tb_usr_rel_usr', blank=True, null=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_usuario_relatorios'

class Usuario(models.Model):
    id = models.AutoField(db_column='tb_usr_id', primary_key=True)
    Nome = models.CharField(db_column='tb_usr_nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='tb_usr_usr', blank=True, null=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_usuario'

    def __unicode__(self):
        return (self.Nome)

    def __str__(self):
        return self.Nome


class DetalhesPreenchimento(models.Model):
    id = models.AutoField(db_column='tb_det_pre_id', primary_key=True)
    Verificacao = models.ForeignKey(Verificacao, models.DO_NOTHING, db_column='tb_det_pre_id_ver', blank=True, null=True)
    Status = models.ForeignKey(StatusVerificacao, models.DO_NOTHING, db_column='tb_det_pre_id_stt', blank=True, null=True)
    LVEVerificacao = models.ForeignKey(LVEVerificacao, models.DO_NOTHING, db_column='tb_det_pre_id_lve', blank=True, null=True)
    DataCadastro = models.DateField(db_column='tb_det_pre_dt_cad', blank=True, null=True, default=date.today)
    DataAutoVerificacao = models.DateField(db_column='tb_det_pre_dt_autove', blank=True, null=True)
    DataVerificacao = models.DateField(db_column='tb_det_pre_dt_ver', blank=True, null=True)
    DataCorrecao = models.DateField(db_column='tb_det_pre_dt_corr', blank=True, null=True)
    DataCorrecaoVerificacao = models.DateField(db_column='tb_det_pre_dt_corr_ver', blank=True, null=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_det_pre_id_atv', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_detalhes_preenchimento'


class PreenchimentoLVE(models.Model):
    id = models.AutoField(db_column='tb_prr_lve_id', primary_key=True)
    Verificacao = models.ForeignKey(Verificacao, models.DO_NOTHING, db_column='tb_prr_lve_veri', blank=True, null=True)
    ValorAutoVerificacao = models.CharField(db_column='tb_prr_lve_vlr_auto', blank=True, null=True, max_length=100)
    ValorVerificacao = models.CharField(db_column='tb_prr_lve_vlr_ver', blank=True, null=True, max_length=100)
    ValorCorrecao = models.CharField(db_column='tb_prr_lve_vlr_corr', blank=True, null=True, max_length=100)
    ValorVerificacaoCorrecao = models.CharField(db_column='tb_prr_lve_vlr_ver_corr', blank=True, null=True, max_length=100)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=250)
    Selecao = models.CharField(db_column='Selecao', blank=True, null=True, max_length=100)
    Grupo = models.CharField(db_column='Grupo', blank=True, null=True, max_length=100)
    PesoItem = models.DecimalField(db_column='PesoItem', blank=True, null=True, decimal_places=2, max_digits=5)
    LVEVerificacao = models.ForeignKey(LVEVerificacao, models.DO_NOTHING, db_column='tb_prr_lve_id_lve', blank=True, null=True)
    DetalhesPreenchimento = models.ForeignKey(DetalhesPreenchimento, models.DO_NOTHING, db_column='tb_prr_lve_det_pre', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_preenchimento_lve'

    def __unicode__(self):
        return (self.Nome)

    def __str__(self):
        return self.Nome


class DisciplinaIntegracao(models.Model):
    id = models.AutoField(db_column='tb_disc_int_id', primary_key=True)
    Disciplina = models.CharField(db_column='tb_disc_int_disc', blank=True, null=True, max_length=100)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_disciplina_integracao'

    def __unicode__(self):
        return (self.Disciplina)

    def __str__(self):
        return self.Disciplina


class StatusIntegracao(models.Model):
    id = models.AutoField(db_column='tb_stt_int_id', primary_key=True)
    Status = models.CharField(db_column='tb_stt_int_stt', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='tb_stt_int_prog', blank=True, null=True, decimal_places=2, max_digits=5)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_status_integracao'

    def __unicode__(self):
        return (self.Status)

    def __str__(self):
        return self.Status


class Integracao(models.Model):
    id = models.AutoField(db_column='tb_integ_id', primary_key=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_integ_id_OS', blank=True, null=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_integ_id_ativ', blank=True, null=True)
    Observacao = models.TextField(db_column='tb_integ_obs', blank=True, null=True)
    DataCadastro = models.DateField(db_column='tb_integ_dt_cad', blank=True, null=True)
    Responsavel = models.CharField(db_column='tb_integ_resp', blank=True, null=True, max_length=100)
    DataPrazoIntegracao = models.DateField(db_column='tb_integ_dt_praz_int', blank=True, null=True)
    StatusAutomatico = models.CharField(db_column='tb_integ_stat_auto', blank=True, null=True, max_length=100)
    DataConclusao = models.DateField(db_column='tb_integ_dt_conc', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_integracao'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if(self.pk and self.Atividade.pk):
            Itens = ItemIntegracao.objects.filter(Atividade=self.Atividade.id)
            self.StatusAutomatico = "Não Iniciado"
            contagemAprovados = 0
            for x in Itens:
                Stat = StatusIntegracao.objects.filter(id=x.StatusIntegracao.id).first()
                if (Stat.Status == "Aprovado"):
                    contagemAprovados += 1
                elif (Stat.Status == "Reprovado"):
                    self.StatusAutomatico = "Integr. Reprovada"
                    break
                else:
                    self.StatusAutomatico = "Aguard. Aprovações"

            if (contagemAprovados == Itens.count() and contagemAprovados != 0):
                self.StatusAutomatico = "Integr. Aprovadas"


def group_based_upload_to(instance, filename):
    return "ArquivosAtividades/{}/{}/{}".format(instance.Atividade.id, instance.EtapaArquivo, filename)


def ArquivoIntegracaoUpload(instance, filename):
    return "ArquivosAtividades/{}/Integracoes/{}/{}".format(instance.Atividade.id, instance.Integracao.id, filename)


def ArquivoCadastroLote(instance, filename):
    return "TabelasAtividadesImportadas/{}/{}".format(instance.id, filename)


def AnexoItemIntegracaoUpload(instance, filename):
    return "ArquivosAtividades/{}/Integracoes/Anexos/{}/{}/{}".format(instance.Atividade.id,
                                                                      instance.Integracao.id,instance.id,filename)


folder = "//carvalho/eng/APL/CIVIL/A1CIV/"
file_name = "processed.xlsx"
fs = FileSystemStorage(location=folder)


class ItemIntegracao(models.Model):
    id = models.AutoField(db_column='tb_itm_int_id', primary_key=True)
    Responsavel = models.CharField(db_column='tb_itm_int_resp', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_itm_int_id_atv', blank=True, null=True)
    DisciplinaIntegracao = models.ForeignKey(DisciplinaIntegracao, models.DO_NOTHING, db_column='tb_itm_int_id_disc_int', blank=True, null=True)
    Integracao = models.ForeignKey(Integracao, models.DO_NOTHING, db_column='tb_itm_int_id_int', blank=True, null=True)
    ObservacaoIntegrador = models.TextField(db_column='tb_itm_int_obs_int', blank=True, null=True)
    DataPreenchimento = models.DateField(db_column='tb_itm_int_dt_pree', blank=True, null=True)
    StatusIntegracao = models.ForeignKey(StatusIntegracao, models.DO_NOTHING, db_column='tb_itm_int_stt_int', blank=True, null=True)
    AnexoComentario = models.FileField(upload_to=AnexoItemIntegracaoUpload, storage=fs, db_column='tb_itm_int_anx', blank=True, null=True)
    DataPrazoIntegracao = models.DateField(db_column='tb_itm_int_dt_prz_int', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_itm_int_id_os', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_item_integracao'


class Arquivos(models.Model):
    id = models.AutoField(db_column='tb_arq_id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_arq_id_atv', blank=True, null=True)
    EtapaArquivo = models.CharField(db_column='tb_arq_etp_arq', blank=True, null=True, max_length=100)
    DescricaoArquivo = models.TextField(db_column='tb_arq_desc_arq', blank=True, null=True)
    Responsavel = models.CharField(db_column='tb_arq_resp', blank=True, null=True, max_length=100)
    Arquivo = models.FileField(upload_to=group_based_upload_to, storage=fs, db_column='tb_arq_arquivo', blank=True, null=True)
    DataUpload = models.DateField(db_column='tb_arq_dt_up', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_arquivos'


class ArquivosIntegracao(models.Model):
    id = models.AutoField(db_column='tb_arq_int_id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='tb_arq_int_id_ativ', blank=True, null=True)
    Integracao = models.ForeignKey(Integracao, models.DO_NOTHING, db_column='tb_arq_int_id_int', blank=True, null=True)
    DescricaoArquivo = models.TextField(db_column='tb_arq_int_desc_arq', blank=True, null=True)
    Responsavel = models.CharField(db_column='tb_arq_int_resp', blank=True, null=True, max_length=100)
    Arquivo = models.FileField(upload_to=ArquivoIntegracaoUpload, storage=fs, db_column='tb_arq_int_arquivo', blank=True, null=True)
    DataUpload = models.DateField(db_column='tb_arq_int_dt_up', blank=True, null=True)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_arquivos_integracao'


class CadastroAtividadeLote(models.Model):
    id = models.AutoField(db_column='tb_cad_lote_id', primary_key=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='tb_doc_id_os', blank=True, null=True)
    Responsavel = models.CharField(db_column='tb_cad_lote_resp', blank=True, null=True, max_length=100)
    ArquivoExcel = models.FileField(upload_to=ArquivoCadastroLote, storage=fs, db_column='tb_cad_lote_arquivo', blank=True, null=True)
    Data = models.DateField(db_column='tb_cad_lote_data', blank=True, null=True)
    JaCadastrado = models.BooleanField(db_column='tb_cad_lote_cadastrado', blank=True, null=True, default=False)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_cadastro_lote'


class ErroCadastroLote(models.Model):
    id = models.AutoField(db_column='tb_erro_lote_id', primary_key=True)
    CadastroAtividadeLote = models.ForeignKey(CadastroAtividadeLote, models.DO_NOTHING, db_column='tb_erro_lote_id_cad', blank=True, null=True)
    Erro = models.CharField(db_column='tb_erro_lote_err', blank=True, null=True, max_length=200)
    objects: models.Manager()

    class Meta:
        managed = True
        db_table = 'tb_erro_cad_lote'
