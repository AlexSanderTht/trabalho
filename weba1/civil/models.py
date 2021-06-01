from django.db import models
from datetime import datetime
from datetime import date
# Create your models here.
#Comando Migration:  py manage.py migrate civil --database=a1civ_db

class OrdemServico(models.Model): #Alterar nome campos BD e tabela
    id = models.AutoField(db_column='tb_os_id', primary_key=True)
    OS = models.CharField(db_column='tb_os_os', blank=True, null=True, max_length=100)
    Nome = models.CharField(db_column='tb_os_nome', blank=True, null=True, max_length=100)
    DataFinalPlanejamento = models.DateField(db_column='tb_os_datafinalplanejamento', blank=True, null=True)
    DataConclusao = models.DateField(db_column='tb_os_dataconclusao', blank=True, null=True)
    class Meta:
        managed = True
        db_table = 'tb_ordem_servico'

    def __unicode__(self):
        return (self.OS)

    def __str__(self):
        return self.OS

class Disciplina(models.Model):#Alterar nome campos BD e tabela
    id = models.AutoField(db_column='tb_disc_id', primary_key=True)
    Nome = models.CharField(db_column='tb_disc_nome', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_disciplinas'

    def __str__(self):
        return self.Nome

class StatusAtividade(models.Model):
    id = models.AutoField(db_column='tb_sttatv_id', primary_key=True)
    Status = models.CharField(db_column='tb_sttatv_status', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_status_atividade'

    def __str__(self):
        return self.Status

class TipoDocumentoAtividade(models.Model):
    id = models.AutoField(db_column='tb_tda_id', primary_key=True)
    TipoDocumento = models.CharField(db_column='tb_tda_tipo_doc', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_tipo_documento_atividade'

    def __str__(self):
        return self.TipoDocumento

class FinalidadeAtividade(models.Model):
    id = models.AutoField(db_column='tb_fin_at_id', primary_key=True)
    Finalidade = models.CharField(db_column='tb_fin_at_finalidade', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_finalidade_atividade'

    def __str__(self):
        return self.Finalidade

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

    DataPrazoEmissao = models.DateField(db_column='tb_atv_dt_prz_em', blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'tb_atividades'

class ProjetoReferencia(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    Titulo = models.CharField(db_column='Titulo', blank=True, null=True, max_length=200)
    Descricao = models.TextField(db_column='Descricao', blank=True, null=True)
    DataObservacao = models.DateField(db_column='DataObservacao', blank=True, null=True, default=date.today)
    class Meta:
        managed = True
        db_table = 'tb_ProjetoReferencia'


class Hold(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    Comentarios = models.TextField(db_column='Comentarios', blank=True, null=True)
    TituloHold = models.CharField(db_column='TituloHold', blank=True, null=True, max_length=100)
    ResponsavelHold = models.CharField(db_column='ResponsavelHold', blank=True, null=True, max_length=100)
    DataHold = models.DateField(db_column='DataHold', blank=True, null=True, default=date.today)
    DataHoldResolvido = models.DateField(db_column='DataHoldResolvido', blank=True, null=True)
    ComentariosHoldResolvido = models.TextField(db_column='ComentariosHoldResolvido', blank=True, null=True)
    ResponsavelHoldResolvido = models.CharField(db_column='ResponsavelHoldResolvido', blank=True, null=True, max_length=100)
    EmitidoComHold = models.BooleanField(db_column='EmitidoComHold', default=False, null=True)
    DataEmitidoComHold = models.DateField(db_column='DataEmitidoComHold', blank=True, null=True, max_length=100)
    ComentariosEmitidoComHold = models.TextField(db_column='ComentariosEmitidoComHold', blank=True, null=True)
    ResponsavelEmitidoComHold = models.CharField(db_column='ResponsavelEmitidoComHold', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_Hold'

class ComentarioAtividade(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    DataComentario = models.DateField(db_column='DataComentario', blank=True, null=True, default=date.today)
    Comentario = models.TextField(db_column='Comentario', blank=True, null=True)
    ResponsavelComentario = models.CharField(db_column='ResponsavelComentario', blank=True, null=True, max_length=100)
    TipoComentario = models.CharField(db_column='TipoComentario', blank=True, null=True, max_length=100, default='Atividade')
    class Meta:
        managed = True
        db_table = 'tb_ComentarioAtividade'

class StatusConceitoEstudo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    NomeStatus = models.CharField(db_column='NomeStatus', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='Progresso', blank=True, null=True, decimal_places=2, max_digits=5)
    class Meta:
        managed = True
        db_table = 'tb_StatusConceitoEstudo'

    def __unicode__(self):
        return (self.NomeStatus)

    def __str__(self):
        return self.NomeStatus

class ConceitoEstudo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='DataPlanejamentoInterno', blank=True, null=True)
    DataConclusao = models.DateField(db_column='DataConclusao', blank=True, null=True)
    Status = models.ForeignKey(StatusConceitoEstudo, models.DO_NOTHING, db_column='Status', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='OS', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='DataCadastro', blank=True, null=True, default=datetime.now)
    DataNaoIniciado = models.DateField(db_column='DataNaoIniciado', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='DataEmAndamento', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='DataEmRevisao', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='ResponsavelNaoIniciado', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='ResponsavelEmAndamento', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='ResponsavelEmRevisao', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='ResponsavelConcluido', blank=True, null=True, max_length=100)

    class Meta:
        managed = True
        db_table = 'tb_ConceitoEstudo'

    def __unicode__(self):
        return (self.Status)

    def __str__(self):
        return self.Status

class ObservacaoConceitoEstudo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    ConceitoEstudo = models.ForeignKey(ConceitoEstudo, models.DO_NOTHING, db_column='ConceitoEstudo', blank=True, null=True)
    DataObservacao = models.DateField(db_column='DataObservacao', blank=True, null=True)
    Observacao = models.TextField(db_column='Observacao', blank=True, null=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_ObservacaoConceitoEstudo'

class StatusCalculo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    NomeStatus = models.CharField(db_column='NomeStatus', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='Progresso', blank=True, null=True, decimal_places=2, max_digits=5)
    class Meta:
        managed = True
        db_table = 'tb_StatusCalculo'
    def __unicode__(self):
        return (self.NomeStatus)

    def __str__(self):
        return self.NomeStatus

class Calculo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='DataPlanejamentoInterno', blank=True, null=True)
    DataConclusao = models.DateField(db_column='DataConclusao', blank=True, null=True)
    Status = models.ForeignKey(StatusCalculo, models.DO_NOTHING, db_column='Status', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='OS', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='DataCadastro', blank=True, null=True, default=datetime.now)
    DataNaoIniciado = models.DateField(db_column='DataNaoIniciado', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='DataEmAndamento', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='DataEmRevisao', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='ResponsavelNaoIniciado', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='ResponsavelEmAndamento', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='ResponsavelEmRevisao', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='ResponsavelConcluido', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_Calculo'

class ObservacaoCalculo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Calculo = models.ForeignKey(Calculo, models.DO_NOTHING, db_column='Calculo', blank=True, null=True)
    DataObservacao = models.DateField(db_column='DataObservacao', blank=True, null=True)
    Observacao = models.TextField(db_column='Observacao', blank=True, null=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_ObservacaoCalculo'

class StatusModelo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    NomeStatus = models.CharField(db_column='NomeStatus', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='Progresso', blank=True, null=True, decimal_places=2, max_digits=5)
    class Meta:
        managed = True
        db_table = 'tb_StatusModelo'
    def __unicode__(self):
        return (self.NomeStatus)

    def __str__(self):
        return self.NomeStatus

class TipoVerificacao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_TipoVerificacao'
    def __unicode__(self):
        return (self.Nome)

    def __str__(self):
        return self.Nome

class LVEVerificacao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Disciplina = models.ForeignKey(Disciplina, models.DO_NOTHING, db_column='Disciplina', blank=True, null=True)
    TipoVerificacao = models.ForeignKey(TipoVerificacao, models.DO_NOTHING, db_column='TipoVerificacao', blank=True, null=True)
    CodigoDocumento = models.CharField(db_column='CodigoDocumento', blank=True, null=True, max_length=100)
    Titulo = models.CharField(db_column='Titulo', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_LVEVerificacao'
    def __unicode__(self):
        return (self.Titulo)

    def __str__(self):
        return self.Titulo

class ItemLVEVerificacao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    Selecao = models.CharField(db_column='Selecao', blank=True, null=True, max_length=100)
    Grupo = models.CharField(db_column='Grupo', blank=True, null=True, max_length=100)
    LVEVerificacao = models.ForeignKey(LVEVerificacao, models.DO_NOTHING, db_column='LVEVerificacao', blank=True, null=True)
    PesoItem = models.DecimalField(db_column='PesoItem', blank=True, null=True, decimal_places=2, max_digits=5)
    class Meta:
        managed = True
        db_table = 'tb_ItemLVEVerificacao'
    def __unicode__(self):
        return (self.Nome)

    def __str__(self):
        return self.Nome

class StatusDocumento(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    NomeStatus = models.CharField(db_column='NomeStatus', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='Progresso', blank=True, null=True, decimal_places=2, max_digits=5)
    class Meta:
        managed = True
        db_table = 'tb_StatusDocumento'
    def __unicode__(self):
        return (self.NomeStatus)

    def __str__(self):
        return self.NomeStatus

class StatusVerificacao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    NomeStatus = models.CharField(db_column='NomeStatus', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='Progresso', blank=True, null=True, decimal_places=2, max_digits=5)
    class Meta:
        managed = True
        db_table = 'tb_StatusVerificacao'
    def __unicode__(self):
        return (self.NomeStatus)

    def __str__(self):
        return self.NomeStatus

class Modelo(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='DataPlanejamentoInterno', blank=True, null=True)
    DataConclusao = models.DateField(db_column='DataConclusao', blank=True, null=True)
    Status = models.ForeignKey(StatusModelo, models.DO_NOTHING, db_column='Status', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='OS', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='DataCadastro', blank=True, null=True, default=datetime.now)
    DataNaoIniciado = models.DateField(db_column='DataNaoIniciado', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='DataEmAndamento', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='DataEmRevisao', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='ResponsavelNaoIniciado', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='ResponsavelEmAndamento', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='ResponsavelEmRevisao', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='ResponsavelConcluido', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_Modelo'

class Documento(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='DataPlanejamentoInterno', blank=True, null=True)
    DataConclusao = models.DateField(db_column='DataConclusao', blank=True, null=True)
    Status = models.ForeignKey(StatusDocumento, models.DO_NOTHING, db_column='Status', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='OS', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='DataCadastro', blank=True, null=True, default=datetime.now)
    DataNaoIniciado = models.DateField(db_column='DataNaoIniciado', blank=True, null=True)
    DataEmAndamento = models.DateField(db_column='DataEmAndamento', blank=True, null=True)
    DataEmRevisao = models.DateField(db_column='DataEmRevisao', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='ResponsavelNaoIniciado', blank=True, null=True, max_length=100)
    ResponsavelEmAndamento = models.CharField(db_column='ResponsavelEmAndamento', blank=True, null=True, max_length=100)
    ResponsavelEmRevisao = models.CharField(db_column='ResponsavelEmRevisao', blank=True, null=True, max_length=100)
    ResponsavelConcluido = models.CharField(db_column='ResponsavelConcluido', blank=True, null=True, max_length=100)

    class Meta:
        managed = True
        db_table = 'tb_Documento'

class Verificacao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Modelo = models.ForeignKey(Modelo, models.DO_NOTHING, db_column='Modelo', blank=True, null=True)
    Documento = models.ForeignKey(Documento, models.DO_NOTHING, db_column='Documento', blank=True, null=True)
    Calculo = models.ForeignKey(Calculo, models.DO_NOTHING, db_column='Calculo', blank=True, null=True)
    DataPlanejamentoInterno = models.DateField(db_column='DataPlanejamentoInterno', blank=True, null=True)
    DataConclusao = models.DateField(db_column='DataConclusao', blank=True, null=True)
    Status = models.ForeignKey(StatusVerificacao, models.DO_NOTHING, db_column='Status', blank=True, null=True)
    DataNaoIniciado = models.DateField(db_column='DataNaoIniciado', blank=True, null=True)
    DataVerificado = models.DateField(db_column='DataVerificado', blank=True, null=True)
    DataCorrigido = models.DateField(db_column='DataCorrigido', blank=True, null=True)
    DataCorrecaoAprovada = models.DateField(db_column='DataCorrecaoAprovada', blank=True, null=True)
    DataCorrecaoReprovada = models.DateField(db_column='DataCorrecaoReprovada', blank=True, null=True)
    ResponsavelNaoIniciado = models.CharField(db_column='ResponsavelNaoIniciado', blank=True, null=True, max_length=100)
    ResponsavelVerificado = models.CharField(db_column='ResponsavelVerificado', blank=True, null=True, max_length=100)
    ResponsavelCorrigido = models.CharField(db_column='ResponsavelCorrigido', blank=True, null=True, max_length=100)
    ResponsavelCorrecaoAprovada = models.CharField(db_column='ResponsavelCorrecaoAprovada', blank=True, null=True, max_length=100)
    ResponsavelCorrecaoReprovada = models.CharField(db_column='ResponsavelCorrecaoReprovada', blank=True, null=True, max_length=100)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='OS', blank=True, null=True)
    DataCadastro = models.DateTimeField(db_column='DataCadastro', blank=True, null=True, default=datetime.now)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    class Meta:
        managed = True
        db_table = 'tb_Verificacao'



class UsuarioCadastroAtividades(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='UsuarioLoginA1', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_UsuarioConfiguracao'

class UsuarioAdministrador(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='UsuarioLoginA1', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_UsuarioAdministrador'

class UsuarioRelatorios(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='UsuarioLoginA1', blank=True, null=True, max_length=100)
    class Meta:
        managed = True
        db_table = 'tb_UsuarioRelatorios'

class Usuario(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    UsuarioLoginA1 = models.CharField(db_column='UsuarioLoginA1', blank=True, null=True, max_length=100)

    class Meta:
        managed = True
        db_table = 'tb_Usuario'

    def __unicode__(self):
        return (self.Nome)

    def __str__(self):
        return self.Nome

class DetalhesPreenchimento(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Verificacao = models.ForeignKey(Verificacao, models.DO_NOTHING, db_column='Verificacao', blank=True, null=True)
    Status = models.ForeignKey(StatusVerificacao, models.DO_NOTHING, db_column='Status', blank=True, null=True)
    LVEVerificacao = models.ForeignKey(LVEVerificacao, models.DO_NOTHING, db_column='LVEVerificacao', blank=True, null=True)
    DataCadastro = models.DateField(db_column='DataCadastro', blank=True, null=True, default=date.today)
    DataAutoVerificacao = models.DateField(db_column='DataAutoVerificacao', blank=True, null=True)
    DataVerificacao = models.DateField(db_column='DataVerificacao', blank=True, null=True)
    DataCorrecao = models.DateField(db_column='DataCorrecao', blank=True, null=True)
    DataCorrecaoVerificacao = models.DateField(db_column='DataCorrecaoVerificacao', blank=True, null=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    PDFVerificacao = models.FileField(upload_to='ArquivosAtividades/Verificacoes/', db_column='PDFVerificacao', blank=True, null=True)
    PDFCorrecao = models.FileField(upload_to='ArquivosAtividades/Correcoes/', db_column='PDFCorrecao', blank=True, null=True)
    PDFVerificacaoDaCorrecao = models.FileField(upload_to='ArquivosAtividades/VerificacaoDaCorrecao/', db_column='PDFVerificacaoDaCorrecao', blank=True, null=True)
    NomeArquivo = models.CharField(db_column='NomeArquivo', blank=True, null=True, max_length=200, default=" ")
    NomeArquivoCorrecao = models.CharField(db_column='NomeArquivoCorrecao', blank=True, null=True, max_length=200, default=" ")
    NomeArquivoVerificacaoCorrecao = models.CharField(db_column='NomeArquivoVerificacaoCorrecao', blank=True, null=True, max_length=200, default=" ")
    class Meta:
        managed = True
        db_table = 'tb_DetalhesPreenchimento'


class PreenchimentoLVE(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Verificacao = models.ForeignKey(Verificacao, models.DO_NOTHING, db_column='Verificacao', blank=True, null=True)
    ValorAutoVerificacao = models.CharField(db_column='ValorAutoVerificacao', blank=True, null=True, max_length=100)
    ValorVerificacao = models.CharField(db_column='ValorVerificacao', blank=True, null=True, max_length=100)
    ValorCorrecao = models.CharField(db_column='ValorCorrecao', blank=True, null=True, max_length=100)
    ValorVerificacaoCorrecao = models.CharField(db_column='ValorVerificacaoCorrecao', blank=True, null=True, max_length=100)
    Nome = models.CharField(db_column='Nome', blank=True, null=True, max_length=100)
    Selecao = models.CharField(db_column='Selecao', blank=True, null=True, max_length=100)
    Grupo = models.CharField(db_column='Grupo', blank=True, null=True, max_length=100)
    PesoItem = models.DecimalField(db_column='PesoItem', blank=True, null=True, decimal_places=2, max_digits=5)
    LVEVerificacao = models.ForeignKey(LVEVerificacao, models.DO_NOTHING, db_column='LVEVerificacao', blank=True, null=True)
    DetalhesPreenchimento = models.ForeignKey(DetalhesPreenchimento, models.DO_NOTHING, db_column='DetalhesPreenchimento', blank=True, null=True)
    class Meta:
        managed = True
        db_table = 'tb_PreenchimentoLVE'

    def __unicode__(self):
        return (self.Nome)

    def __str__(self):
        return self.Nome

class DisciplinaIntegracao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Disciplina = models.CharField(db_column='Disciplina', blank=True, null=True, max_length=100)

    class Meta:
        managed = True
        db_table = 'tb_DisciplinaIntegracao'

    def __unicode__(self):
        return (self.Disciplina)

    def __str__(self):
        return self.Disciplina

class StatusIntegracao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Status = models.CharField(db_column='Status', blank=True, null=True, max_length=100)
    Progresso = models.DecimalField(db_column='Progresso', blank=True, null=True, decimal_places=2, max_digits=5)
    class Meta:
        managed = True
        db_table = 'tb_StatusIntegracao'

    def __unicode__(self):
        return (self.Status)

    def __str__(self):
        return self.Status

class Integracao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='OS', blank=True, null=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    Observacao = models.TextField(db_column='Observacao', blank=True, null=True)
    DataCadastro = models.DateField(db_column='DataCadastro', blank=True, null=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    DataPrazoIntegracao = models.DateField(db_column='DataPrazoIntegracao', blank=True, null=True)
    StatusAutomatico = models.CharField(db_column='StatusAutomatico', blank=True, null=True, max_length=100)
    DataConclusao = models.DateField(db_column='DataConclusao', blank=True, null=True)
    class Meta:
        managed = True
        db_table = 'tb_Integracao'



def group_based_upload_to(instance, filename):
    return "ArquivosAtividades/{}/{}/{}".format(instance.Atividade.id, instance.EtapaArquivo, filename)

def ArquivoIntegracaoUpload(instance, filename):
    return "ArquivosAtividades/{}/Integracoes/{}/{}".format(instance.Atividade.id, instance.Integracao.id, filename)


def AnexoItemIntegracaoUpload(instance, filename):
    return "ArquivosAtividades/{}/Integracoes/Anexos/{}/{}/{}".format(instance.Atividade.id, instance.Integracao.id,instance.id,
                                                                   filename)


class ItemIntegracao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    DisciplinaIntegracao = models.ForeignKey(DisciplinaIntegracao, models.DO_NOTHING, db_column='DisciplinaIntegracao', blank=True, null=True)
    Integracao = models.ForeignKey(Integracao, models.DO_NOTHING, db_column='Integracao', blank=True, null=True)
    ObservacaoIntegrador = models.TextField(db_column='ObservacaoIntegrador', blank=True, null=True)
    DataPreenchimento = models.DateField(db_column='DataPreenchimento', blank=True, null=True)
    StatusIntegracao = models.ForeignKey(StatusIntegracao, models.DO_NOTHING, db_column='StatusIntegracao', blank=True, null=True)
    AnexoComentario = models.FileField(upload_to=AnexoItemIntegracaoUpload, db_column='AnexoComentario', blank=True, null=True)
    DataPrazoIntegracao = models.DateField(db_column='DataPrazoIntegracao', blank=True, null=True)
    OS = models.ForeignKey(OrdemServico, models.DO_NOTHING, db_column='OS', blank=True, null=True)
    class Meta:
        managed = True
        db_table = 'tb_ItemIntegracao'


class Arquivos(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    EtapaArquivo = models.CharField(db_column='EtapaArquivo', blank=True, null=True, max_length=100)
    DescricaoArquivo = models.TextField(db_column='DescricaoArquivo', blank=True, null=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Arquivo = models.FileField(upload_to=group_based_upload_to, db_column='Arquivo', blank=True, null=True)
    DataUpload = models.DateField(db_column='DataUpload', blank=True, null=True)
    class Meta:
        managed = True
        db_table = 'tb_Arquivos'

class ArquivosIntegracao(models.Model):
    id = models.AutoField(db_column='Id', primary_key=True)
    Atividade = models.ForeignKey(Atividade, models.DO_NOTHING, db_column='Atividade', blank=True, null=True)
    Integracao = models.ForeignKey(Integracao, models.DO_NOTHING, db_column='Integracao', blank=True, null=True)
    DescricaoArquivo = models.TextField(db_column='DescricaoArquivo', blank=True, null=True)
    Responsavel = models.CharField(db_column='Responsavel', blank=True, null=True, max_length=100)
    Arquivo = models.FileField(upload_to=ArquivoIntegracaoUpload, db_column='Arquivo', blank=True, null=True)
    DataUpload = models.DateField(db_column='DataUpload', blank=True, null=True)
    class Meta:
        managed = True
        db_table = 'tb_ArquivosIntegracao'
