from django.db import models
from intranet.models import TbAreas, TbCadastroGeral

class AcessoGrupo(models.Model):
    id_acesso_grupo = models.AutoField(primary_key=True)
    id_grupo = models.IntegerField()
    menus = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'acesso_grupo'


class AcessoGrupoLogin(models.Model):
    id_login = models.IntegerField(blank=True, null=True)
    id_grupo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'acesso_grupo_login'


class AcompanhamentoFatComentario(models.Model):
    id_acomp = models.AutoField(primary_key=True)
    data = models.DateField()
    comentario = models.CharField(max_length=255)
    num_os = models.CharField(max_length=7)

    class Meta:
        managed = False
        db_table = 'acompanhamento_fat_comentario'


class Aditivo(models.Model):
    id_aditivo = models.AutoField(primary_key=True)
    descricao = models.TextField()
    data = models.DateTimeField()
    status = models.CharField(max_length=45, blank=True, null=True)
    hh = models.IntegerField()
    custo = models.FloatField()
    recurso = models.CharField(max_length=45, blank=True, null=True)
    enviado = models.DateTimeField(blank=True, null=True)
    aprovado = models.DateTimeField(blank=True, null=True)
    faturado = models.DateTimeField(blank=True, null=True)
    asa = models.CharField(max_length=45, blank=True, null=True)
    id_os = models.CharField(max_length=5)
    item_eap = models.CharField(max_length=11)

    class Meta:
        managed = False
        db_table = 'aditivo'


class BaselineCusto(models.Model):
    id_baseline_custo = models.AutoField(primary_key=True)
    id_rtp_eap_custo = models.IntegerField(blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    id_rtp_calendario = models.ForeignKey('RtpCalendario', models.DO_NOTHING, db_column='id_rtp_calendario', blank=True, null=True)
    revisao = models.IntegerField()
    criacao = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'baseline_custo'


class BaselineFaturamento(models.Model):
    id_baseline_faturamento = models.AutoField(primary_key=True)
    id_rtp_calendario = models.ForeignKey('RtpCalendario', models.DO_NOTHING, db_column='id_rtp_calendario', blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    id_os = models.IntegerField(blank=True, null=True)
    revisao = models.IntegerField()
    criacao = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'baseline_faturamento'


class Calendario(models.Model):
    id_calendario = models.AutoField(primary_key=True)
    id_proposta = models.ForeignKey('Proposta', models.DO_NOTHING, db_column='id_proposta', blank=True, null=True)
    inicio = models.DateField(blank=True, null=True)
    termino = models.DateField(blank=True, null=True)
    calendario_tipo = models.CharField(max_length=1, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'calendario'


class Cockpit(models.Model):
    id_cockpit = models.AutoField(primary_key=True)
    id_un_neg = models.IntegerField()
    os_num = models.IntegerField()
    os_desc = models.TextField(blank=True, null=True)
    faturamentovendido = models.FloatField(db_column='FaturamentoVendido', blank=True, null=True)  # Field name made lowercase.
    faturamentoplanejado = models.FloatField(db_column='FaturamentoPlanejado', blank=True, null=True)  # Field name made lowercase.
    faturamentorealizado = models.FloatField(db_column='FaturamentoRealizado', blank=True, null=True)  # Field name made lowercase.
    lucroliquidovendido = models.FloatField(db_column='LucroLiquidoVendido', blank=True, null=True)  # Field name made lowercase.
    lucroliquidoplanejado = models.FloatField(db_column='LucroLiquidoPlanejado', blank=True, null=True)  # Field name made lowercase.
    lucroliquidorealizado = models.FloatField(db_column='LucroLiquidoRealizado', blank=True, null=True)  # Field name made lowercase.
    os_resp = models.TextField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cockpit'


class CondPagamento(models.Model):
    id_cond_pagamento = models.AutoField(primary_key=True)
    descricao = models.CharField(max_length=45, blank=True, null=True)
    dias = models.IntegerField(blank=True, null=True)
    ordem = models.IntegerField(blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'cond_pagamento'


class Config(models.Model):
    parametro = models.CharField(max_length=20)
    valor = models.CharField(max_length=200)

    class Meta:
        managed = False
        db_table = 'config'


class Eap(models.Model):
    id_eap = models.AutoField(primary_key=True)
    id_proposta = models.ForeignKey('Proposta', models.DO_NOTHING, db_column='id_proposta', blank=True, null=True)
    id_pai = models.ForeignKey('self', models.DO_NOTHING, db_column='id_pai', blank=True, null=True)
    eap_item = models.CharField(max_length=255, blank=True, null=True)
    eap_nome = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'eap'


class EapCusto(models.Model):
    id_eap_custo = models.AutoField(primary_key=True)
    id_eap = models.ForeignKey(Eap, models.DO_NOTHING, db_column='id_eap', blank=True, null=True)
    id_disciplina = models.IntegerField(blank=True, null=True)
    id_grupo_produto = models.IntegerField(blank=True, null=True)
    id_natureza = models.IntegerField(blank=True, null=True)
    eap_custo_categoria = models.CharField(max_length=3, blank=True, null=True)
    quantidade = models.FloatField(blank=True, null=True)
    custo_unitario = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'eap_custo'


class EapEntregavel(models.Model):
    id_eap_entregavel = models.AutoField(primary_key=True)
    id_eap = models.ForeignKey(Eap, models.DO_NOTHING, db_column='id_eap', blank=True, null=True)
    id_entregavel = models.ForeignKey('Entregavel', models.DO_NOTHING, db_column='id_entregavel', blank=True, null=True)
    quantidade = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'eap_entregavel'


class Entregavel(models.Model):
    id_entregavel = models.AutoField(primary_key=True)
    entregavel_codigo = models.CharField(max_length=45, blank=True, null=True)
    entregavel_tipo = models.CharField(max_length=45, blank=True, null=True)
    entregavel_subtipo = models.CharField(max_length=45, blank=True, null=True)
    entregavel_nome = models.CharField(max_length=45, blank=True, null=True)
    entregavel_unidade = models.CharField(max_length=5, blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'entregavel'


class EventoAvanco(models.Model):
    id_evento_avanco = models.AutoField(primary_key=True)
    id_eap = models.ForeignKey(Eap, models.DO_NOTHING, db_column='id_eap', blank=True, null=True)
    id_calendario = models.ForeignKey(Calendario, models.DO_NOTHING, db_column='id_calendario', blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'evento_avanco'


class EventoFaturamento(models.Model):
    id_evento_faturamento = models.AutoField(primary_key=True)
    id_proposta = models.ForeignKey('Proposta', models.DO_NOTHING, db_column='id_proposta', blank=True, null=True)
    id_calendario = models.ForeignKey(Calendario, models.DO_NOTHING, db_column='id_calendario', blank=True, null=True)
    data = models.DateField(blank=True, null=True)
    descricao = models.CharField(max_length=255, blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'evento_faturamento'


class EventoProjeto(models.Model):
    id_evento_projeto = models.AutoField(primary_key=True)
    id_eap_custo = models.ForeignKey(EapCusto, models.DO_NOTHING, db_column='id_eap_custo', blank=True, null=True)
    id_calendario = models.ForeignKey(Calendario, models.DO_NOTHING, db_column='id_calendario', blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'evento_projeto'


class Imposto(models.Model):
    id_imposto = models.AutoField(primary_key=True)
    imposto_codigo = models.CharField(max_length=15, blank=True, null=True)
    imposto_nome = models.CharField(max_length=150, blank=True, null=True)
    imposto_tipo = models.CharField(max_length=3, blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'imposto'


class ImpostoRegime(models.Model):
    id_imposto_regime = models.AutoField(primary_key=True)
    id_unidade_negocio = models.IntegerField(blank=True, null=True)
    id_imposto_regime_ano = models.CharField(max_length=4, blank=True, null=True)
    id_imposto_regime_nome = models.CharField(max_length=45, blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'imposto_regime'


class Link(models.Model):
    id_link = models.AutoField(primary_key=True)
    id_os = models.IntegerField(blank=True, null=True)
    nome = models.CharField(max_length=45, blank=True, null=True)
    caminho = models.CharField(max_length=200, blank=True, null=True)
    sequencia = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'link'


class Log(models.Model):
    id_log = models.AutoField(primary_key=True)
    tabela = models.CharField(max_length=45)
    acao = models.CharField(max_length=45)
    data_hora = models.DateTimeField()
    id_tabela = models.IntegerField()
    id_os = models.IntegerField()
    host = models.CharField(max_length=45)

    class Meta:
        managed = False
        db_table = 'log'


class LogRotina(models.Model):
    rotina = models.CharField(max_length=50, blank=True, null=True)
    acesso = models.DateTimeField(blank=True, null=True)
    usuario = models.IntegerField(blank=True, null=True)
    os = models.CharField(max_length=10, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'log_rotina'


class OsPf(models.Model):
    os_pf_id = models.BigAutoField(primary_key=True)
    os_pf_id_os = models.BigIntegerField()
    os_pf_id_cg = models.BigIntegerField()
    eap_item = models.CharField(max_length=255)
    os_pf_inicio = models.DateField(blank=True, null=True)
    os_pf_termino = models.DateField(blank=True, null=True)
    os_pf_alocacao = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'os_pf'


class Overhead(models.Model):
    id_overhead = models.AutoField(primary_key=True)
    overhead_codigo = models.CharField(max_length=5, blank=True, null=True)
    overhead_tipo = models.CharField(max_length=3, blank=True, null=True)
    overhead_nome = models.CharField(max_length=45, blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'overhead'


class OverheadVersao(models.Model):
    id_overhead_versao = models.AutoField(primary_key=True)
    id_unidade_negocio = models.IntegerField(blank=True, null=True)
    id_elaborador = models.IntegerField(blank=True, null=True)
    overhead_versao_data = models.DateField(blank=True, null=True)
    overhead_versao_comentario = models.CharField(max_length=255, blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'overhead_versao'


class OverheadVersaoValor(models.Model):
    id_overhead_versao_valor = models.AutoField(primary_key=True)
    id_overhead_versao = models.ForeignKey(OverheadVersao, models.DO_NOTHING, db_column='id_overhead_versao', blank=True, null=True)
    id_overhead = models.ForeignKey(Overhead, models.DO_NOTHING, db_column='id_overhead', blank=True, null=True)
    categoria_custo = models.CharField(max_length=3, blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'overhead_versao_valor'


class Proposta(models.Model):
    id_proposta = models.AutoField(primary_key=True)
    id_os = models.IntegerField(blank=True, null=True)
    id_unid_neg = models.IntegerField(blank=True, null=True)
    id_cliente = models.IntegerField(blank=True, null=True)
    id_unid_fabril = models.IntegerField(blank=True, null=True)
    id_elaborador = models.IntegerField(blank=True, null=True)
    id_aprovador = models.IntegerField(blank=True, null=True)
    id_responsavel = models.IntegerField(blank=True, null=True)
    id_cond_pagamento = models.ForeignKey(CondPagamento, models.DO_NOTHING, db_column='id_cond_pagamento', blank=True, null=True)
    proposta_tipo = models.CharField(max_length=3, blank=True, null=True)
    proposta_numero = models.CharField(max_length=25, blank=True, null=True)
    proposta_revisao = models.CharField(max_length=5, blank=True, null=True)
    proposta_numero_cliente = models.CharField(max_length=50, blank=True, null=True)
    proposta_descricao = models.CharField(max_length=255, blank=True, null=True)
    proposta_data = models.DateField(blank=True, null=True)
    proposta_medicoes = models.IntegerField(blank=True, null=True)
    proposta_custos_viagem = models.IntegerField(blank=True, null=True)
    proposta_regime_fornecimento = models.IntegerField(blank=True, null=True)
    proposta_faturamento = models.IntegerField(blank=True, null=True)
    proposta_observacoes = models.TextField(blank=True, null=True)
    proposta_status = models.CharField(max_length=50, blank=True, null=True)
    data_inicio = models.DateField(blank=True, null=True)
    data_termino = models.DateField(blank=True, null=True)
    data_reajuste = models.DateField(blank=True, null=True)
    calendario_tipo = models.CharField(max_length=1, blank=True, null=True)
    contato_cliente = models.CharField(max_length=100, blank=True, null=True)
    data_solicitacao = models.DateField(blank=True, null=True)
    data_entrega = models.DateField(blank=True, null=True)
    data_envio = models.DateField(blank=True, null=True)
    valor_pv = models.FloatField(blank=True, null=True)
    ativo = models.IntegerField(blank=True, null=True)
    tipo = models.CharField(max_length=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'proposta'
        unique_together = (('proposta_tipo', 'proposta_numero'),)


class PropostaImposto(models.Model):
    id_proposta_imposto = models.AutoField(primary_key=True)
    id_proposta = models.ForeignKey(Proposta, models.DO_NOTHING, db_column='id_proposta', blank=True, null=True)
    id_imposto = models.ForeignKey(Imposto, models.DO_NOTHING, db_column='id_imposto', blank=True, null=True)
    id_imposto_regime = models.ForeignKey(ImpostoRegime, models.DO_NOTHING, db_column='id_imposto_regime', blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'proposta_imposto'


class PropostaOverhead(models.Model):
    id_proposta_overhead = models.AutoField(primary_key=True)
    id_proposta = models.ForeignKey(Proposta, models.DO_NOTHING, db_column='id_proposta', blank=True, null=True)
    id_overhead = models.ForeignKey(Overhead, models.DO_NOTHING, db_column='id_overhead', blank=True, null=True)
    id_overhead_versao = models.ForeignKey(OverheadVersao, models.DO_NOTHING, db_column='id_overhead_versao', blank=True, null=True)
    categoria_custo = models.CharField(max_length=3, blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'proposta_overhead'


class RepPrevisao(models.Model):
    rep_previsao_id = models.AutoField(primary_key=True)
    rep_previsao_os_id = models.IntegerField()
    rep_previsao_cg_id = models.IntegerField(blank=True, null=True)
    rep_previsao_data = models.DateField(blank=True, null=True)
    rep_previsao_fat = models.FloatField()
    rep_previsao_mo = models.FloatField()
    rep_previsao_mp = models.FloatField()
    rep_previsao_ocv = models.FloatField()
    rep_previsao_ctg = models.FloatField()

    class Meta:
        managed = False
        db_table = 'rep_previsao'


class RtpCalendario(models.Model):
    id_rtp_calendario = models.AutoField(primary_key=True)
    inicio = models.DateField(blank=True, null=True)
    termino = models.DateField(blank=True, null=True)
    calendario_tipo = models.CharField(max_length=1, blank=True, null=True)
    bloqueado = models.IntegerField(blank=True, null=True)
    id_os = models.CharField(max_length=45, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_calendario'


class RtpEapCusto(models.Model):
    id_rtp_eap_custo = models.AutoField(primary_key=True)
    id_disciplina = models.IntegerField(blank=True, null=True)
    id_natureza = models.IntegerField(blank=True, null=True)
    eap_custo_categoria = models.CharField(max_length=3, blank=True, null=True)
    quantidade = models.FloatField(blank=True, null=True)
    custo_unitario = models.FloatField(blank=True, null=True)
    id_os = models.IntegerField()
    eap_item = models.CharField(max_length=255)
    id_grupo_produto = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_eap_custo'


class RtpEventoAvanco(models.Model):
    id_rtp_evento_avanco = models.AutoField(primary_key=True)
    id_rtp_calendario = models.ForeignKey(RtpCalendario, models.DO_NOTHING, db_column='id_rtp_calendario', blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    eap_item = models.CharField(max_length=255, blank=True, null=True)
    id_os = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_evento_avanco'


class RtpEventoAvancoDisc(models.Model):
    id_rtp_evento_avanco_disc = models.AutoField(primary_key=True)
    id_rtp_calendario = models.IntegerField(blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    eap_item = models.CharField(max_length=765, blank=True, null=True)
    id_os = models.IntegerField(blank=True, null=True)
    id_disciplina = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_evento_avanco_disc'


class RtpEventoAvancoRev(models.Model):
    id_rtp_evento_avanco_rev = models.AutoField(primary_key=True)
    eap_item = models.CharField(max_length=255)
    id_os = models.IntegerField()
    revisao = models.IntegerField()
    data = models.DateTimeField()
    peso = models.FloatField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_evento_avanco_rev'


class RtpEventoAvancoRevItem(models.Model):
    id_rtp_evento_avanco_rev_item = models.AutoField(primary_key=True)
    id_rtp_evento_avanco_rev = models.ForeignKey(RtpEventoAvancoRev, models.DO_NOTHING, db_column='id_rtp_evento_avanco_rev', blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    id_rtp_calendario = models.ForeignKey(RtpCalendario, models.DO_NOTHING, db_column='id_rtp_calendario', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_evento_avanco_rev_item'


class RtpEventoFaturamento(models.Model):
    id_rtp_evento_faturamento = models.AutoField(primary_key=True)
    id_rtp_calendario = models.ForeignKey(RtpCalendario, models.DO_NOTHING, db_column='id_rtp_calendario', blank=True, null=True)
    data = models.DateField(blank=True, null=True)
    descricao = models.CharField(max_length=255, blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    id_os = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'rtp_evento_faturamento'
        unique_together = (('id_rtp_calendario', 'id_os'),)


class RtpEventoPlanAvancoDisc(models.Model):
    id_rtp_evento_plan_avanco_disc = models.AutoField(primary_key=True)
    id_rtp_calendario = models.IntegerField(blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    eap_item = models.CharField(max_length=765, blank=True, null=True)
    id_os = models.IntegerField(blank=True, null=True)
    id_disciplina = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_evento_plan_avanco_disc'


class RtpEventoProjeto(models.Model):
    id_rtp_evento_projeto = models.AutoField(primary_key=True)
    id_rtp_eap_custo = models.IntegerField(blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    id_rtp_calendario = models.ForeignKey(RtpCalendario, models.DO_NOTHING, db_column='id_rtp_calendario', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_evento_projeto'


class RtpFichaTempo(models.Model):
    tb_os_num_os = models.CharField(max_length=255)
    tb_ft_data = models.DateField(blank=True, null=True)
    tb_area_id = models.IntegerField(blank=True, null=True)
    tb_ft_valor_total_liq = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_valor_hora_liq = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_valor_total = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    eap_item = models.CharField(max_length=255, blank=True, null=True)
    tb_ft_horas = models.TimeField(blank=True, null=True)
    tb_ft_id_cg = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_ficha_tempo'


class RtpItemAditivo(models.Model):
    id_rtp_item_aditivo = models.AutoField(primary_key=True)
    id_os = models.IntegerField(blank=True, null=True)
    id_disciplina = models.IntegerField(blank=True, null=True)
    id_natureza = models.IntegerField(blank=True, null=True)
    id_grupo_produto = models.IntegerField(blank=True, null=True)
    id_aditivo = models.CharField(max_length=765, blank=True, null=True)
    eap_custo_categoria = models.CharField(max_length=9, blank=True, null=True)
    quantidade = models.FloatField(blank=True, null=True)
    custo_unitario = models.FloatField(blank=True, null=True)
    obs = models.CharField(max_length=765, blank=True, null=True)
    descricao = models.CharField(max_length=765, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_item_aditivo'


class RtpItensProjeto(models.Model):
    origem = models.CharField(max_length=300, blank=True, null=True)
    dt = models.DateTimeField(blank=True, null=True)
    valor = models.FloatField(blank=True, null=True)
    status_item = models.CharField(max_length=150, blank=True, null=True)
    id_os = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'rtp_itens_projeto'


class RtpReajuste(models.Model):
    id_rtp_reajuste = models.AutoField(primary_key=True)
    id_calendario = models.IntegerField()
    contato = models.CharField(max_length=45, blank=True, null=True)
    percentual = models.FloatField(blank=True, null=True)
    status = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'rtp_reajuste'


class TbCgArea(models.Model):
    tb_cg_area_id = models.AutoField(primary_key=True)
    tb_cg_area_id_cg = models.ForeignKey(TbCadastroGeral, models.DO_NOTHING, db_column='tb_cg_area_id_cg', blank=True, null=True)
    tb_cg_area_id_area = models.ForeignKey(TbAreas, models.DO_NOTHING, db_column='tb_cg_area_id_area', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tb_cg_area'
        unique_together = (('tb_cg_area_id_cg', 'tb_cg_area_id_area'),)


class WorkloadAjuste(models.Model):
    id_workload_ajuste = models.AutoField(primary_key=True)
    id_disciplina = models.IntegerField(blank=True, null=True)
    data = models.DateField(blank=True, null=True)
    horas = models.FloatField(blank=True, null=True)
    descricao = models.CharField(max_length=255, blank=True, null=True)
    id_usuario = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'workload_ajuste'
