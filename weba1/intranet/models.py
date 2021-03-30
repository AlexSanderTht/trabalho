from django.db import models

# Create your models here.


class Portfolio(models.Model):
    nome = models.CharField(max_length=255)
    projeto = models.CharField(max_length=255)
    local = models.CharField(max_length=255)
    cliente = models.CharField(max_length=255)
    escopo = models.CharField(max_length=255)
    img = models.CharField(max_length=255)
    img2 = models.CharField(max_length=255)
    img3 = models.CharField(max_length=255)
    img4 = models.CharField(max_length=255)
    img5 = models.CharField(max_length=255)
    img6 = models.CharField(max_length=255)
    img7 = models.CharField(max_length=255)
    img8 = models.CharField(max_length=255)
    img9 = models.CharField(max_length=255)
    img10 = models.CharField(max_length=255)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'portfolio'


class PortfolioEn(models.Model):
    nome = models.CharField(max_length=255)
    projeto = models.CharField(max_length=255)
    local = models.CharField(max_length=255)
    cliente = models.CharField(max_length=255)
    escopo = models.CharField(max_length=255)
    img = models.CharField(max_length=255)
    img2 = models.CharField(max_length=255)
    img3 = models.CharField(max_length=255)
    img4 = models.CharField(max_length=255)
    img5 = models.CharField(max_length=255)
    img6 = models.CharField(max_length=255)
    img7 = models.CharField(max_length=255)
    img8 = models.CharField(max_length=255)
    img9 = models.CharField(max_length=255)
    img10 = models.CharField(max_length=255)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'portfolio_en'


class TbAreaNeg(models.Model):
    tb_aneg_id = models.AutoField(primary_key=True)
    tb_aneg_desc = models.CharField(unique=True, max_length=45)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_area_neg'


class TbAreas(models.Model):
    tb_area_id = models.AutoField(primary_key=True)
    tb_area_id_areas_grp = models.BigIntegerField(blank=True, null=True)
    tb_area_descricao = models.CharField(unique=True, max_length=50)
    tb_area_exibir = models.CharField(max_length=3, blank=True, null=True)
    tb_area_exibir_cg = models.CharField(max_length=3, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_areas'


class TbAreasGrupo(models.Model):
    tb_area_grp_id = models.BigAutoField(primary_key=True)
    tb_area_grp_cod = models.CharField(max_length=5, blank=True, null=True)
    tb_area_grp_descricao = models.CharField(max_length=50, blank=True, null=True)
    tb_area_grp_exibir = models.CharField(max_length=3)
    tb_area_grp_id_un_neg = models.IntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_areas_grupo'


class TbAtividade(models.Model):
    tb_atividade_id = models.AutoField(primary_key=True)
    tb_atividade_id_item = models.IntegerField()
    tb_atividade_cod = models.CharField(max_length=40)
    tb_atividade_nome = models.CharField(max_length=60)
    tb_atividade_hora_negativa = models.CharField(max_length=3)
    tb_atividade_popecc = models.CharField(max_length=3)
    tb_atividade_id_a1doc_tipdoc = models.BigIntegerField(blank=True, null=True)
    tb_atividade_ativo = models.IntegerField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_atividade'


class TbBancoHoras(models.Model):
    tb_bh_id = models.BigAutoField(primary_key=True)
    tb_bh_id_cg = models.BigIntegerField()
    tb_bh_data = models.DateField()
    tb_bh_hora_decimal = models.CharField(max_length=50)
    tb_bh_obs = models.CharField(max_length=100, blank=True, null=True)
    tb_bh_inclusao_automatica = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_banco_horas'


class TbCadastroGeral(models.Model):
    tb_cg_id = models.AutoField(primary_key=True)
    tb_cg_id_uf = models.IntegerField(blank=True, null=True)
    tb_cg_nome = models.CharField(max_length=70)
    tb_cg_iniciais = models.CharField(max_length=10, blank=True, null=True)
    tb_cg_sexo = models.CharField(max_length=1)
    tb_cg_fone_res = models.CharField(max_length=13, blank=True, null=True)
    tb_cg_fone_com = models.CharField(max_length=13, blank=True, null=True)
    tb_cg_fone_cel = models.CharField(max_length=13, blank=True, null=True)
    tb_cg_logradouro = models.CharField(max_length=150, blank=True, null=True)
    tb_cg_num = models.CharField(max_length=10, blank=True, null=True)
    tb_cg_complemento = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_bairro = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_cidade = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_cep = models.CharField(max_length=10, blank=True, null=True)
    tb_cg_email = models.CharField(max_length=60, blank=True, null=True)
    tb_cg_emergencia_contato = models.CharField(max_length=70, blank=True, null=True)
    tb_cg_emergencia_fone = models.CharField(max_length=13, blank=True, null=True)
    tb_cg_nascimento = models.DateField(blank=True, null=True)
    tb_cg_naturalidade = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_nacionalidade = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_grupo_sanguineo_rh = models.CharField(max_length=10, blank=True, null=True)
    tb_cg_estado_civil = models.CharField(max_length=20, blank=True, null=True)
    tb_cg_profissao = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_rg = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_rg_data_emissao_uf = models.CharField(max_length=15, blank=True, null=True)
    tb_cg_cpf = models.CharField(max_length=14, blank=True, null=True)
    tb_cg_pis_pasep = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_titulo_eleitor = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_titulo_eleitor_zona = models.CharField(max_length=10, blank=True, null=True)
    tb_cg_cart_prof = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_cart_prof_serie = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_ident_prof = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_ident_prof_orgao_exped = models.CharField(max_length=30, blank=True, null=True)
    tb_cg_orgao_classe = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_regiao_estado = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_cert_reserv = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_cert_reserv_categoria = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_cart_habilit = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_cart_habilit_categoria = models.CharField(max_length=2, blank=True, null=True)
    tb_cg_agencia_num = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_conta_num = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_pai_nome = models.CharField(max_length=70, blank=True, null=True)
    tb_cg_mae_nome = models.CharField(max_length=70, blank=True, null=True)
    tb_cg_conjuge = models.CharField(max_length=70, blank=True, null=True)
    tb_cg_dependentes = models.TextField(blank=True, null=True)
    tb_cg_foto = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_obs = models.TextField(blank=True, null=True)
    tb_cg_banco_nome = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_fone_com_ramal = models.CharField(max_length=10, blank=True, null=True)
    tb_cg_fone_res_view = models.CharField(max_length=3, blank=True, null=True)
    tb_cg_fone_cel_view = models.CharField(max_length=3, blank=True, null=True)
    tb_cg_id_login = models.IntegerField(unique=True, blank=True, null=True)
    tb_cg_exibir = models.CharField(max_length=3)
    tb_cg_valor_hora = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_cg_permissoes = models.BigIntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_cadastro_geral'


class TbCargoFuncao(models.Model):
    tb_cargo_func_id = models.BigAutoField(primary_key=True)
    tb_cargo_func_id_cargo = models.BigIntegerField()
    tb_cargo_func_id_funcao = models.BigIntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_cargo_funcao'


class TbCargos(models.Model):
    tb_cargo_id = models.AutoField(primary_key=True)
    tb_cargo_descricao = models.CharField(unique=True, max_length=50)
    tb_cargo_salarial_piso = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_cargo_salarial_media = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_cargo_salarial_teto = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_cargo_salarial_tipo = models.CharField(max_length=20, blank=True, null=True)
    tb_cargo_exibir = models.CharField(max_length=3, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_cargos'


class TbCgContrato(models.Model):
    tb_cg_c_id = models.AutoField(primary_key=True)
    tb_cg_c_id_cg = models.ForeignKey('TbCadastroGeral', models.DO_NOTHING, db_column='tb_cg_c_id_cg')
    tb_cg_c_id_pj = models.ForeignKey('TbPessoaJuridica', models.DO_NOTHING, db_column='tb_cg_c_id_pj')
    tb_cg_c_id_un_neg = models.ForeignKey('TbUnidadeNegocio', models.DO_NOTHING, db_column='tb_cg_c_id_un_neg')
    tb_cg_c_id_area = models.ForeignKey('TbAreas', models.DO_NOTHING, db_column='tb_cg_c_id_area')
    tb_cg_c_id_funcao = models.ForeignKey('TbFuncoes', models.DO_NOTHING, db_column='tb_cg_c_id_funcao')
    tb_cg_c_id_cg_gestor = models.ForeignKey('TbCadastroGeral', models.DO_NOTHING, db_column='tb_cg_c_id_cg_gestor', related_name='tb_cg_gestor_id')
    tb_cg_c_id_modalidade = models.ForeignKey('TbModalidade', models.DO_NOTHING, db_column='tb_cg_c_id_modalidade')
    tb_cg_c_gerente_projeto = models.IntegerField()
    tb_cg_c_controle_contrato = models.IntegerField()
    tb_cg_c_matricula = models.CharField(max_length=50, blank=True, null=True)
    tb_cg_c_data_inicio = models.DateField()
    tb_cg_c_data_fim = models.DateField(blank=True, null=True)
    tb_cg_c_status = models.CharField(max_length=1)
    tb_cg_c_id_protheus = models.CharField(max_length=45, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_cg_contrato'


class TbCgDoc(models.Model):
    tb_cg_doc_id = models.AutoField(primary_key=True)
    tb_cg_doc_id_dl = models.ForeignKey('TbCgDocLista', models.DO_NOTHING, db_column='tb_cg_doc_id_dl')
    tb_cg_doc_id_cg = models.ForeignKey(TbCadastroGeral, models.DO_NOTHING, db_column='tb_cg_doc_id_cg')
    tb_cg_doc_data_emissao = models.DateTimeField(blank=True, null=True)
    tb_cg_doc_data_validade = models.DateTimeField(blank=True, null=True)
    tb_cg_doc_arquivo = models.CharField(max_length=100, blank=True, null=True)
    tb_cg_doc_pendente = models.IntegerField(blank=True, null=True)
    tb_cg_doc_data_upload = models.DateTimeField(blank=True, null=True)
    tb_cg_doc_id_cg_upload = models.IntegerField(blank=True, null=True)
    tb_cg_doc_observacao = models.CharField(max_length=50, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_cg_doc'


class TbCgDocLista(models.Model):
    tb_cg_dl_id = models.AutoField(primary_key=True)
    tb_cg_dl_sigla = models.CharField(max_length=10)
    tb_cg_dl_doc_desc = models.CharField(max_length=100)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_cg_doc_lista'


class TbCtto(models.Model):
    tb_ctto_id = models.AutoField(primary_key=True)
    tb_ctto_titulo = models.CharField(max_length=45, blank=True, null=True)
    tb_ctto_nome = models.CharField(max_length=45, blank=True, null=True)
    tb_ctto_cargo = models.CharField(max_length=45, blank=True, null=True)
    tb_ctto_id_pj = models.ForeignKey('TbPessoaJuridica', models.DO_NOTHING, db_column='tb_ctto_id_pj', blank=True, null=True)
    tb_ctto_obs = models.TextField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ctto'


class TbCttoNum(models.Model):
    tb_ctto_num_id = models.AutoField(primary_key=True)
    tb_ctto_num_num = models.CharField(max_length=45, blank=True, null=True)
    tb_ctto_num_id_ctto = models.ForeignKey(TbCtto, models.DO_NOTHING, db_column='tb_ctto_num_id_ctto', blank=True, null=True)
    tb_ctto_num_id_tipo = models.ForeignKey('TbCttoNumTipo', models.DO_NOTHING, db_column='tb_ctto_num_id_tipo', blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ctto_num'


class TbCttoNumTipo(models.Model):
    tb_ctto_num_tipo_id = models.AutoField(primary_key=True)
    tb_ctto_num_tipo_nome = models.CharField(max_length=45, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ctto_num_tipo'


class TbDeleg(models.Model):
    tb_deleg_id = models.BigAutoField(primary_key=True)
    tb_deleg_cg_id = models.BigIntegerField(blank=True, null=True)
    tb_deleg_cg_id_delegado = models.BigIntegerField(blank=True, null=True)
    tb_deleg_int_perms = models.IntegerField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_deleg'
        unique_together = (('tb_deleg_cg_id', 'tb_deleg_cg_id_delegado'),)


class TbEndereco(models.Model):
    tb_endereco_id = models.AutoField(primary_key=True)
    tb_endereco_titulo = models.CharField(max_length=100, blank=True, null=True)
    tb_endereco_nome = models.CharField(max_length=200)
    tb_endereco_cep = models.CharField(max_length=9, blank=True, null=True)
    tb_endereco_bairro = models.CharField(max_length=45, blank=True, null=True)
    tb_endereco_cidade = models.CharField(max_length=45)
    tb_endereco_id_uf = models.IntegerField()
    tb_endereco_iso = models.ForeignKey('TbPaises', models.DO_NOTHING, db_column='tb_endereco_iso', blank=True, null=True)
    tb_endereco_obs = models.CharField(max_length=255, blank=True, null=True)
    tb_endereco_id_ctto = models.ForeignKey(TbCtto, models.DO_NOTHING, db_column='tb_endereco_id_ctto', blank=True, null=True)
    tb_endereco_id_pj = models.ForeignKey('TbPessoaJuridica', models.DO_NOTHING, db_column='tb_endereco_id_pj', blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_endereco'


class TbEscolaridade(models.Model):
    tb_esc_id = models.AutoField(primary_key=True)
    tb_esc_id_cg = models.IntegerField(blank=True, null=True)
    tb_esc_id_uf = models.CharField(max_length=2, blank=True, null=True)
    tb_esc_escola_faculdade = models.CharField(max_length=80, blank=True, null=True)
    tb_esc_cidade = models.CharField(max_length=50, blank=True, null=True)
    tb_esc_curso = models.CharField(max_length=50, blank=True, null=True)
    tb_esc_status = models.CharField(max_length=10, blank=True, null=True)
    tb_esc_periodo_de = models.CharField(max_length=15, blank=True, null=True)
    tb_esc_periodo_ate = models.CharField(max_length=10, blank=True, null=True)
    tb_esc_habilitacao = models.CharField(max_length=50, blank=True, null=True)
    tb_esc_graduacao = models.CharField(max_length=50, blank=True, null=True)
    tb_esc_exibir = models.CharField(max_length=3, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_escolaridade'


class TbExpProf(models.Model):
    tb_exp_prof_id = models.AutoField(primary_key=True)
    tb_exp_prof_id_cg = models.IntegerField(blank=True, null=True)
    tb_exp_prof_periodo_de = models.CharField(max_length=15, blank=True, null=True)
    tb_exp_prof_periodo_ate = models.CharField(max_length=10, blank=True, null=True)
    tb_exp_prof_empresa = models.CharField(max_length=80, blank=True, null=True)
    tb_exp_prof_atribuicoes = models.TextField(blank=True, null=True)
    tb_exp_prof_cargo = models.CharField(max_length=60, blank=True, null=True)
    tb_exp_prof_fone = models.CharField(max_length=13, blank=True, null=True)
    tb_exp_prof_exibir = models.CharField(max_length=3, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_exp_prof'


class TbExpresso(models.Model):
    tb_x_id = models.AutoField(primary_key=True)
    tb_x_oscc = models.IntegerField(blank=True, null=True)
    tb_x_nf = models.CharField(max_length=45, blank=True, null=True)
    tb_x_nf_id = models.IntegerField(blank=True, null=True)
    tb_x_data = models.DateField(blank=True, null=True)
    tb_x_valor = models.FloatField(blank=True, null=True)
    tb_x_vlr_baixado = models.FloatField(blank=True, null=True)
    tb_x_descr = models.CharField(max_length=150, blank=True, null=True)
    tb_x_tipo = models.CharField(max_length=2, blank=True, null=True)
    tb_x_exibir = models.TextField(blank=True, null=True)  # This field type is a guess.

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_expresso'


class TbFeriados(models.Model):
    tb_fer_id = models.BigAutoField(primary_key=True)
    tb_fer_data = models.DateField(unique=True)
    tb_fer_descricao = models.CharField(max_length=100, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_feriados'


class TbFichaTempo(models.Model):
    tb_ft_id = models.AutoField(primary_key=True)
    tb_ft_id_cg = models.IntegerField(blank=True, null=True)
    tb_ft_id_ft_mes = models.ForeignKey('TbFichaTempoMes', models.DO_NOTHING, db_column='tb_ft_id_ft_mes')
    tb_ft_id_os = models.ForeignKey('TbOs', models.DO_NOTHING, db_column='tb_ft_id_os')
    tb_ft_id_os_aux = models.IntegerField(blank=True, null=True)
    tb_ft_id_item = models.IntegerField()
    tb_ft_id_atividade = models.IntegerField()
    tb_ft_id_estimativa = models.PositiveIntegerField(blank=True, null=True)
    tb_ft_id_of = models.PositiveIntegerField(blank=True, null=True)
    tb_ft_id_un_neg = models.ForeignKey('TbUnidadeNegocio', models.DO_NOTHING, db_column='tb_ft_id_un_neg', blank=True, null=True)
    tb_ft_id_eap_a1sys = models.CharField(max_length=255, blank=True, null=True)
    tb_ft_id_area = models.IntegerField(blank=True, null=True)
    tb_ft_num_cliente = models.CharField(max_length=10, blank=True, null=True)
    tb_ft_data = models.DateField()
    tb_ft_timestamp = models.DateTimeField()
    tb_ft_horas = models.TimeField(blank=True, null=True)
    tb_ft_valor_hora = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_valor_total = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_aprovado = models.CharField(max_length=3)
    tb_ft_aprovado_id_cg = models.ForeignKey(TbCadastroGeral, models.DO_NOTHING, db_column='tb_ft_aprovado_id_cg', blank=True, null=True)
    tb_ft_aprovado_time = models.DateTimeField(blank=True, null=True)
    tb_ft_aprovado_dir = models.CharField(max_length=3)
    tb_ft_valor_hora_liq = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_valor_total_liq = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_retrab_obs = models.CharField(max_length=200, blank=True, null=True)
    tb_ft_retrab = models.IntegerField()
    tb_ft_id_a1sys_adt = models.IntegerField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ficha_tempo'


class TbFichaTempoLog(models.Model):
    tb_ft_log_id = models.BigAutoField(primary_key=True)
    tb_ft_log_id_cg = models.BigIntegerField()
    tb_ft_log_id_cg_aprov = models.BigIntegerField()
    tb_ft_log_time = models.DateTimeField()
    tb_ft_log_ref_mes_ano = models.DateField(blank=True, null=True)
    tb_ft_log_evento = models.TextField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ficha_tempo_log'


class TbFichaTempoMes(models.Model):
    tb_ft_mes_id = models.AutoField(primary_key=True)
    tb_ft_mes_id_cg_c = models.IntegerField()
    tb_ft_mes_id_cg = models.IntegerField()
    tb_ft_mes_data = models.DateField()
    tb_ft_mes_horas_dia = models.TimeField(blank=True, null=True)
    tb_ft_mes_id_horario = models.ForeignKey('TbHorario', models.DO_NOTHING, db_column='tb_ft_mes_id_horario', blank=True, null=True)
    tb_ft_mes_bh = models.CharField(max_length=3)
    tb_ft_mes_he = models.CharField(max_length=3)
    tb_ft_mes_fixo = models.IntegerField()
    tb_ft_mes_ponto = models.IntegerField()
    tb_ft_mes_valor_bruto = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_mes_valor_liquido = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_ft_mes_percent = models.DecimalField(max_digits=11, decimal_places=6, blank=True, null=True)
    tb_ft_mes_obs = models.TextField(blank=True, null=True)
    tb_ft_mes_tipo = models.CharField(max_length=1, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ficha_tempo_mes'
        unique_together = (('tb_ft_mes_id_cg', 'tb_ft_mes_data'),)


class TbFichaTempoObs(models.Model):
    tb_ft_obs_id = models.BigAutoField(primary_key=True)
    tb_ft_obs_data = models.DateField()
    tb_ft_obs_id_cg = models.BigIntegerField()
    tb_ft_obs_observacao = models.TextField(blank=True, null=True)
    tb_ft_obs_liberado_aprovar = models.CharField(max_length=3)
    tb_ft_obs_timestamp = models.DateTimeField()
    tb_ft_obs_mensal = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ficha_tempo_obs'


class TbFilesDownload(models.Model):
    tb_file_down_id = models.AutoField(primary_key=True)
    tb_files_dow_id_categ = models.IntegerField()
    tb_file_down_nome = models.CharField(unique=True, max_length=70)
    tb_file_down_descricao = models.CharField(max_length=100)
    tb_file_down_status = models.CharField(max_length=20)
    tb_file_down_exibir = models.CharField(max_length=3, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_files_download'


class TbFilesDownloadCateg(models.Model):
    tb_files_dow_categ_id = models.AutoField(primary_key=True)
    tb_files_dow_categ_nome = models.CharField(unique=True, max_length=30)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_files_download_categ'


class TbFuncoes(models.Model):
    tb_func_id = models.AutoField(primary_key=True)
    tb_func_tipo = models.CharField(max_length=50)
    tb_func_descricao = models.CharField(max_length=50)
    tb_func_exibir = models.CharField(max_length=3, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_funcoes'


class TbHist(models.Model):
    tb_hist_id = models.AutoField(primary_key=True)
    tb_hist_timestamp = models.DateTimeField()
    tb_hist_id_cg = models.ForeignKey(TbCadastroGeral, models.DO_NOTHING, db_column='tb_hist_id_cg')
    tb_hist_class = models.CharField(max_length=45)
    tb_hist_id_class = models.IntegerField()
    tb_hist_prop = models.CharField(max_length=45)
    tb_hist_old = models.CharField(max_length=255, blank=True, null=True)
    tb_hist_new = models.CharField(max_length=255, blank=True, null=True)
    tb_hist_bool_newprop = models.IntegerField()
    tb_hist_bool_newobj = models.IntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_hist'


class TbHorario(models.Model):
    tb_horario_id = models.AutoField(primary_key=True)
    tb_horario_nome = models.CharField(max_length=45)
    tb_horario_obs = models.CharField(max_length=200, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_horario'


class TbHorarioDet(models.Model):
    tb_horario_det_id = models.AutoField(primary_key=True)
    tb_horario_det_id_horario = models.ForeignKey(TbHorario, models.DO_NOTHING, db_column='tb_horario_det_id_horario')
    tb_horario_det_id_cg = models.IntegerField()
    tb_horario_det_time = models.DateTimeField()
    tb_horario_det_data = models.DateField()
    tb_horario_det_h1 = models.TimeField()
    tb_horario_det_h2 = models.TimeField()
    tb_horario_det_h3 = models.TimeField(blank=True, null=True)
    tb_horario_det_h4 = models.TimeField(blank=True, null=True)
    tb_horario_det_h5 = models.TimeField(blank=True, null=True)
    tb_horario_det_h6 = models.TimeField(blank=True, null=True)
    tb_horario_det_obs = models.CharField(max_length=200, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_horario_det'
        unique_together = (('tb_horario_det_data', 'tb_horario_det_id_horario'),)


class TbIdiomas(models.Model):
    tb_idioma_id = models.AutoField(primary_key=True)
    tb_idioma_id_cg = models.IntegerField(blank=True, null=True)
    tb_idioma_nome = models.CharField(max_length=50, blank=True, null=True)
    tb_idioma_nivel = models.CharField(max_length=50, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_idiomas'


class TbItem(models.Model):
    tb_item_id = models.AutoField(primary_key=True)
    tb_item_id_item_gp = models.IntegerField()
    tb_item_id_area = models.BigIntegerField(blank=True, null=True)
    tb_item_cod = models.CharField(unique=True, max_length=40)
    tb_item_nome = models.CharField(max_length=40, blank=True, null=True)
    tb_item_ft = models.CharField(max_length=3)
    tb_item_exibir = models.CharField(max_length=3)
    tb_item_viasoft = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_item'


class TbItemGroup(models.Model):
    tb_item_gp_id = models.BigAutoField(primary_key=True)
    tb_item_gp_id_item_tipo = models.PositiveIntegerField(blank=True, null=True)
    tb_item_gp_cod = models.CharField(unique=True, max_length=5)
    tb_item_gp_descricao = models.CharField(max_length=50)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_item_group'


class TbItemPcf(models.Model):
    tb_item_pcf_id = models.BigAutoField(primary_key=True)
    tb_item_id = models.BigIntegerField()
    tb_pcf_id = models.CharField(max_length=20)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_item_pcf'


class TbItemTipo(models.Model):
    tb_item_tipo_id = models.AutoField(primary_key=True)
    tb_item_tipo_cod = models.CharField(unique=True, max_length=5, blank=True, null=True)
    tb_item_tipo_nome = models.CharField(max_length=30, blank=True, null=True)
    tb_item_tipo_exibir = models.IntegerField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_item_tipo'


class TbLimites(models.Model):
    tb_limites_id = models.AutoField(primary_key=True)
    tb_limites_uid = models.CharField(max_length=45)
    tb_limites_tipo = models.CharField(max_length=12)
    tb_limites_valor = models.PositiveIntegerField()
    tb_limites_data = models.DateField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_limites'
        unique_together = (('tb_limites_uid', 'tb_limites_tipo'),)


class TbLog(models.Model):
    tb_log_id = models.BigAutoField(primary_key=True)
    tb_log_id_cg_ref = models.BigIntegerField(blank=True, null=True)
    tb_log_id_login = models.BigIntegerField()
    tb_log_id_ref = models.BigIntegerField(blank=True, null=True)
    tb_log_evento = models.TextField()
    tb_log_time = models.DateTimeField()
    tb_log_tb_name = models.CharField(max_length=20, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_log'


class TbModalidade(models.Model):
    tb_mod_id = models.AutoField(primary_key=True)
    tb_mod_descricao = models.CharField(unique=True, max_length=50)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_modalidade'


class TbModt(models.Model):
    tb_modt_id = models.AutoField(primary_key=True)
    tb_modt_cargo = models.CharField(max_length=50, blank=True, null=True)
    tb_modt_data_admissao = models.DateField(blank=True, null=True)
    tb_modt_data_demissao = models.DateField(blank=True, null=True)
    tb_modt_total_horas = models.FloatField(blank=True, null=True)
    tb_modt_salario_base = models.FloatField(blank=True, null=True)
    tb_modt_id_os = models.BigIntegerField(blank=True, null=True)
    tb_modt_nome = models.CharField(max_length=100, blank=True, null=True)
    tb_modt_valor_hora = models.FloatField(blank=True, null=True)
    tb_modt_eap_item = models.CharField(max_length=10, blank=True, null=True)
    tb_modt_id_area = models.IntegerField(blank=True, null=True)
    tb_modt_mes = models.DateField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_modt'


class TbOeOnde(models.Model):
    tb_oe_onde_id = models.AutoField(primary_key=True)
    tb_oe_onde_onde = models.CharField(unique=True, max_length=45)
    tb_oe_onde_exibir = models.CharField(max_length=1)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_oe_onde'


class TbOhead(models.Model):
    tb_oh_id = models.AutoField(primary_key=True)
    tb_oh_id_popecc = models.IntegerField(blank=True, null=True)
    tb_oh_tb_user_id = models.IntegerField()
    tb_oh_tb_un_neg_id = models.IntegerField()
    tb_oh_date = models.DateTimeField()
    tb_oh_comentario = models.CharField(max_length=255)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ohead'
        unique_together = (('tb_oh_tb_un_neg_id', 'tb_oh_date', 'tb_oh_id_popecc'),)


class TbOheadItem(models.Model):
    tb_oh_item_id = models.AutoField(primary_key=True)
    tb_oh_item_id_oh = models.IntegerField()
    tb_oh_item_id_item_tipo = models.IntegerField()
    tb_oh_item_categoria = models.CharField(max_length=3)
    tb_oh_item_valor = models.DecimalField(max_digits=15, decimal_places=8)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ohead_item'
        unique_together = (('tb_oh_item_id_oh', 'tb_oh_item_id_item_tipo', 'tb_oh_item_categoria'),)


class TbOndeestou(models.Model):
    tb_oe_id = models.AutoField(primary_key=True)
    tb_oe_id_cg = models.IntegerField()
    tb_oe_id_onde = models.ForeignKey(TbOeOnde, models.DO_NOTHING, db_column='tb_oe_id_onde')
    tb_oe_data_inicio = models.DateField(blank=True, null=True)
    tb_oe_data_fim = models.DateField(blank=True, null=True)
    tb_oe_obs = models.CharField(max_length=255, blank=True, null=True)
    tb_oe_timestamp = models.DateTimeField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_ondeestou'


class TbOs(models.Model):
    tb_os_id = models.AutoField(primary_key=True)
    tb_os_id_cliente = models.IntegerField(blank=True, null=True)
    tb_os_id_cadastro_geral = models.IntegerField()
    tb_os_id_area_neg = models.ForeignKey(TbAreaNeg, models.DO_NOTHING, db_column='tb_os_id_area_neg', blank=True, null=True)
    tb_os_num_os = models.CharField(unique=True, max_length=20)
    tb_os_tipo = models.CharField(max_length=2)
    tb_os_data_abertura = models.DateField()
    tb_os_descricao = models.TextField(blank=True, null=True)
    tb_os_status = models.CharField(max_length=50, blank=True, null=True)
    tb_os_id_un_fab = models.IntegerField(blank=True, null=True)
    tb_os_exibir = models.CharField(max_length=3, blank=True, null=True)
    tb_os_valor_previsto = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    tb_os_valor_realizado = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    tb_os_unid_neg = models.IntegerField()
    tb_os_trab_concluido = models.CharField(max_length=1)
    tb_os_a1pcp_peso = models.FloatField(blank=True, null=True)
    tb_os_a1sys = models.IntegerField(blank=True, null=True)
    tb_os_ft_histograma = models.IntegerField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_os'


class TbOsAtividade(models.Model):
    tb_os_ativ_id = models.BigAutoField(primary_key=True)
    tb_os_ativ_id_os = models.BigIntegerField()
    tb_os_ativ_id_atividade = models.BigIntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_os_atividade'


class TbOsItem(models.Model):
    tb_os_item_id = models.BigAutoField(primary_key=True)
    tb_os_item_id_os = models.BigIntegerField()
    tb_os_item_id_item = models.BigIntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_os_item'


class TbOsLog(models.Model):
    tb_os_log_id = models.BigAutoField(primary_key=True)
    tb_os_log_id_os = models.BigIntegerField()
    tb_os_log_time = models.DateTimeField()
    tb_os_log_id_login = models.BigIntegerField()
    tb_os_log_id_cg = models.BigIntegerField()
    tb_os_log_id_cgde = models.BigIntegerField(db_column='tb_os_log_id_cgDe', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_id_cgpara = models.BigIntegerField(db_column='tb_os_log_id_cgPara', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_statusde = models.CharField(db_column='tb_os_log_statusDe', max_length=50, blank=True, null=True)  # Field name made lowercase.
    tb_os_log_statuspara = models.CharField(db_column='tb_os_log_statusPara', max_length=50, blank=True, null=True)  # Field name made lowercase.
    tb_os_log_id_clientede = models.BigIntegerField(db_column='tb_os_log_id_clienteDe', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_id_clientepara = models.BigIntegerField(db_column='tb_os_log_id_clientePara', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_id_unfabde = models.BigIntegerField(db_column='tb_os_log_id_unFabDe', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_id_unfabpara = models.BigIntegerField(db_column='tb_os_log_id_unFabPara', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_id_unnegde = models.BigIntegerField(db_column='tb_os_log_id_unNegDe', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_id_unnegpara = models.BigIntegerField(db_column='tb_os_log_id_unNegPara', blank=True, null=True)  # Field name made lowercase.
    tb_os_log_desc = models.CharField(max_length=20)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_os_log'


class TbOsPf(models.Model):
    tb_os_pf_id = models.BigAutoField(primary_key=True)
    tb_os_pf_id_os = models.BigIntegerField()
    tb_os_pf_id_cg = models.BigIntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_os_pf'


class TbOsUnidadeNegocio(models.Model):
    tb_os_un_neg_id = models.BigAutoField(primary_key=True)
    tb_os_un_neg_id_os = models.BigIntegerField()
    tb_os_un_neg_id_un_neg = models.BigIntegerField()
    tb_os_un_neg_percentual = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_os_unidade_negocio'


class TbOutrasInf(models.Model):
    tb_out_inf_id = models.AutoField(primary_key=True)
    tb_out_inf_id_cg = models.IntegerField(blank=True, null=True)
    tb_out_inf_qualificacoes = models.TextField(blank=True, null=True)
    tb_out_inf_outras_informacoes = models.TextField(blank=True, null=True)
    tb_out_inf_referencias = models.TextField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_outras_inf'


class TbOutrosCursos(models.Model):
    tb_out_curs_id = models.AutoField(primary_key=True)
    tb_out_curs_id_cg = models.IntegerField(blank=True, null=True)
    tb_out_curs_nome = models.CharField(max_length=100, blank=True, null=True)
    tb_out_curs_entidade = models.CharField(max_length=100, blank=True, null=True)
    tb_out_curs_periodo_de = models.CharField(max_length=15, blank=True, null=True)
    tb_out_curs_periodo_ate = models.CharField(max_length=10, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_outros_cursos'


class TbPaises(models.Model):
    tb_paises_iso = models.CharField(primary_key=True, max_length=2)
    tb_paises_iso3 = models.CharField(max_length=3)
    tb_paises_code = models.SmallIntegerField(blank=True, null=True)
    tb_paises_nome = models.CharField(max_length=255)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_paises'


class TbPessoaJuridica(models.Model):
    tb_pj_id = models.AutoField(primary_key=True)
    tb_pj_cliente = models.IntegerField(blank=True, null=True)
    tb_pj_fornecedor = models.IntegerField(blank=True, null=True)
    tb_pj_codigo = models.CharField(max_length=3)
    tb_pj_razao_social = models.CharField(max_length=80)
    tb_pj_nome_fantasia = models.CharField(max_length=45)
    tb_pj_cnpj = models.CharField(max_length=20)
    tb_pj_ie = models.CharField(max_length=50, blank=True, null=True)
    tb_pj_url = models.CharField(max_length=200, blank=True, null=True)
    tb_pj_obs = models.TextField(blank=True, null=True)
    tb_pj_exibir = models.IntegerField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_pessoa_juridica'


class TbPopecc(models.Model):
    tb_popecc_id = models.BigAutoField(primary_key=True)
    tb_popecc_id_os = models.BigIntegerField()
    tb_popecc_id_ohead = models.IntegerField(blank=True, null=True)
    tb_popecc_status = models.CharField(max_length=3)
    tb_popecc_data = models.DateField()
    tb_popecc_alternativa = models.BigIntegerField(blank=True, null=True)
    tb_popecc_rev = models.BigIntegerField()
    tb_popecc_evento_pgto = models.IntegerField(blank=True, null=True)
    tb_popecc_evento_proj = models.IntegerField(blank=True, null=True)
    tb_popecc_evento_reproj = models.IntegerField(blank=True, null=True)
    tb_popecc_ev_proj_dt_inicio = models.DateField(blank=True, null=True)
    tb_popecc_ev_proj_dt_fim = models.DateField(blank=True, null=True)
    tb_popecc_id_login_preparado = models.BigIntegerField()
    tb_popecc_id_login_aprovado = models.BigIntegerField(blank=True, null=True)
    tb_popecc_id_login_diretoria = models.BigIntegerField(blank=True, null=True)
    tb_popecc_obs = models.TextField(blank=True, null=True)
    tb_popecc_cond_pv = models.CharField(max_length=3, blank=True, null=True)
    tb_popecc_cond_ev = models.CharField(max_length=3, blank=True, null=True)
    tb_popecc_cond_viagem = models.CharField(max_length=3, blank=True, null=True)
    tb_popecc_cond_obs = models.TextField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc'


class TbPopeccEventoPgto(models.Model):
    tb_popecc_ev_pgto_id = models.BigAutoField(primary_key=True)
    tb_popecc_ev_pgto_id_popecc = models.BigIntegerField()
    tb_popecc_ev_pgto_data_fat = models.DateField(blank=True, null=True)
    tb_popecc_ev_pgto_valor = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_ev_pgto_percentual = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_ev_pgto_pago = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_ev_pgto_obs = models.TextField(blank=True, null=True)
    tb_popecc_ev_pgto_concluido = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_evento_pgto'


class TbPopeccEventoPgtoExtrato(models.Model):
    tb_popecc_ev_pgto_ext_id = models.BigAutoField(primary_key=True)
    tb_popecc_ev_pgto_ext_id_popecc = models.BigIntegerField()
    tb_popecc_ev_pgto_ext_id_ev_pgt = models.BigIntegerField()
    tb_popecc_ev_pgto_ext_data_rec = models.DateField()
    tb_popecc_ev_pgto_ext_valor_rec = models.DecimalField(max_digits=11, decimal_places=2)
    tb_popecc_ev_pgto_ext_obs = models.TextField(blank=True, null=True)
    tb_popecc_ev_pgto_ext_data_fat = models.DateField()
    tb_popecc_ev_pgto_ext_valor_fat = models.DecimalField(max_digits=11, decimal_places=2)
    tb_popecc_ev_pgto_ext_imposto = models.DecimalField(max_digits=11, decimal_places=2)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_evento_pgto_extrato'


class TbPopeccEventoPrj(models.Model):
    tb_popecc_ev_prj_id = models.BigAutoField(primary_key=True)
    tb_popecc_ev_prj_id_popecc = models.BigIntegerField()
    tb_popecc_ev_prj_id_item = models.BigIntegerField()
    tb_popecc_ev_prj_data = models.DateField(blank=True, null=True)
    tb_popecc_ev_prj_horas = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_ev_prj_tb = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_evento_prj'


class TbPopeccEventoReprj(models.Model):
    tb_popecc_ev_reprj_id = models.BigAutoField(primary_key=True)
    tb_popecc_ev_reprj_id_popecc = models.BigIntegerField()
    tb_popecc_ev_reprj_id_item = models.BigIntegerField()
    tb_popecc_ev_reprj_data = models.DateField(blank=True, null=True)
    tb_popecc_ev_reprj_horas = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_ev_reprj_tb = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_evento_reprj'


class TbPopeccFd(models.Model):
    tb_popecc_fd_id = models.BigAutoField(primary_key=True)
    tb_popecc_fd_id_popecc = models.BigIntegerField()
    tb_popecc_fd_id_item = models.BigIntegerField()
    tb_popecc_fd_item = models.CharField(max_length=50)
    tb_popecc_fd_valor = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_fd'


class TbPopeccGrv(models.Model):
    tb_popecc_grv_id = models.BigAutoField(primary_key=True)
    tb_popecc_grv_id_os = models.BigIntegerField()
    tb_popecc_grv_id_popecc = models.BigIntegerField()
    tb_popecc_grv_mkp = models.DecimalField(max_digits=15, decimal_places=8)
    tb_popecc_grv_mod = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_grv_md = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_grv_ocv = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_grv_fd = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_grv_custoliq = models.DecimalField(db_column='tb_popecc_grv_custoLiq', max_digits=11, decimal_places=2, blank=True, null=True)  # Field name made lowercase.
    tb_popecc_grv_precoparcial = models.DecimalField(db_column='tb_popecc_grv_precoParcial', max_digits=11, decimal_places=2, blank=True, null=True)  # Field name made lowercase.
    tb_popecc_grv_precovenda = models.DecimalField(db_column='tb_popecc_grv_precoVenda', max_digits=11, decimal_places=2, blank=True, null=True)  # Field name made lowercase.

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_grv'


class TbPopeccLog(models.Model):
    tb_popecc_log_id = models.BigAutoField(primary_key=True)
    tb_popecc_log_id_login = models.BigIntegerField()
    tb_popecc_log_os_id = models.BigIntegerField()
    tb_popecc_log_popecc_id = models.BigIntegerField()
    tb_popecc_log_evento = models.CharField(max_length=150)
    tb_popecc_log_popecc_status = models.CharField(max_length=5, blank=True, null=True)
    tb_popecc_log_popecc_alternativa = models.BigIntegerField(blank=True, null=True)
    tb_popecc_log_popecc_rev = models.CharField(max_length=4, blank=True, null=True)
    tb_popecc_log_time = models.DateTimeField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_log'


class TbPopeccMarkup(models.Model):
    tb_popecc_mkp_id = models.BigAutoField(primary_key=True)
    tb_popecc_mkp_id_popecc = models.BigIntegerField()
    tb_popecc_mkp_classe = models.CharField(max_length=10)
    tb_popecc_mkp_id_item_tipo = models.PositiveIntegerField()
    tb_popecc_mkp_desc = models.CharField(max_length=40)
    tb_popecc_mkp_valor = models.DecimalField(max_digits=15, decimal_places=8)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_markup'


class TbPopeccMd(models.Model):
    tb_popecc_md_id = models.BigAutoField(primary_key=True)
    tb_popecc_md_id_popecc = models.BigIntegerField()
    tb_popecc_md_id_ativ = models.BigIntegerField()
    tb_popecc_md_qtd = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_md_custo_un = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_md_docs = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_md'


class TbPopeccMod(models.Model):
    tb_popecc_mod_id = models.BigAutoField(primary_key=True)
    tb_popecc_mod_id_popecc = models.BigIntegerField()
    tb_popecc_mod_id_ativ = models.BigIntegerField()
    tb_popecc_mod_horas = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_mod_custo_un = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)
    tb_popecc_mod_docs = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_mod'


class TbPopeccOcv(models.Model):
    tb_popecc_ocv_id = models.BigAutoField(primary_key=True)
    tb_popecc_ocv_id_popecc = models.BigIntegerField()
    tb_popecc_ocv_id_item = models.BigIntegerField()
    tb_popecc_ocv_item = models.CharField(max_length=50)
    tb_popecc_ocv_valor = models.DecimalField(max_digits=11, decimal_places=2, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_popecc_ocv'


class TbRep(models.Model):
    tb_rep_id = models.BigAutoField(primary_key=True)
    tb_os_id = models.BigIntegerField()
    tb_rep_status_popecc = models.CharField(max_length=3, blank=True, null=True)
    tb_popecc_id = models.BigIntegerField()
    tb_cg_id = models.BigIntegerField()
    tb_rep_data = models.DateField()
    tb_rep_fat = models.DecimalField(max_digits=11, decimal_places=2)
    tb_rep_recliqvend = models.DecimalField(db_column='tb_rep_recLiqVend', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_recliqtotal = models.DecimalField(db_column='tb_rep_recLiqTotal', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_custosdirind = models.DecimalField(db_column='tb_rep_custosDirInd', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_custosdir = models.DecimalField(db_column='tb_rep_custosDir', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_custosind = models.DecimalField(db_column='tb_rep_custosInd', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_lucrobruto = models.DecimalField(db_column='tb_rep_lucroBruto', max_digits=11, decimal_places=2, blank=True, null=True)  # Field name made lowercase.
    tb_rep_despcsc = models.DecimalField(db_column='tb_rep_despCsc', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_despoutra = models.DecimalField(db_column='tb_rep_despOutra', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_lucrooperacional = models.DecimalField(db_column='tb_rep_lucroOperacional', max_digits=11, decimal_places=2, blank=True, null=True)  # Field name made lowercase.
    tb_rep_lucroliquido = models.DecimalField(db_column='tb_rep_lucroLiquido', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_marglucroliq = models.DecimalField(db_column='tb_rep_margLucroLiq', max_digits=11, decimal_places=2)  # Field name made lowercase.
    tb_rep_tag = models.CharField(max_length=1)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_rep'


class TbRepItem(models.Model):
    tb_rep_item_id = models.BigAutoField(primary_key=True)
    tb_rep_id = models.BigIntegerField()
    tb_item_tipo_id = models.BigIntegerField()
    tb_item_gp_id = models.BigIntegerField()
    tb_item_tipo_valor = models.DecimalField(max_digits=11, decimal_places=2)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_rep_item'


class TbRfep(models.Model):
    tb_rfep_id = models.BigAutoField(primary_key=True)
    tb_rfep_id_os = models.BigIntegerField()
    tb_rfep_valor = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    tb_rfep_item = models.CharField(max_length=10)
    tb_rfep_data = models.DateField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_rfep'


class TbRt(models.Model):
    tb_rt_id = models.AutoField(primary_key=True)
    tb_rt_id_un = models.ForeignKey('TbUnidadeNegocio', models.DO_NOTHING, db_column='tb_rt_id_un')
    tb_rt_ano = models.IntegerField()
    tb_rt_regime = models.CharField(max_length=1)
    tb_rt_iml = models.DecimalField(max_digits=10, decimal_places=9, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_rt'


class TbTmpSp(models.Model):
    tipo = models.CharField(max_length=50, blank=True, null=True)
    tb_un_neg_cod = models.CharField(max_length=50, blank=True, null=True)
    tb_os_tipo = models.CharField(max_length=50, blank=True, null=True)
    tb_ft_valor_total = models.FloatField(blank=True, null=True)
    rateio = models.FloatField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_tmp_sp'


class TbUf(models.Model):
    tb_uf_id = models.AutoField(primary_key=True)
    tb_uf_nome = models.CharField(max_length=30, blank=True, null=True)
    tb_uf_abreviado = models.CharField(max_length=2, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_uf'


class TbUnidadeMedida(models.Model):
    tb_un_med_id = models.BigAutoField(primary_key=True)
    tb_un_med_grandeza = models.CharField(max_length=20, blank=True, null=True)
    tb_un_med_cod = models.CharField(max_length=7)
    tb_un_med_descricao = models.CharField(max_length=100)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_unidade_medida'


class TbUnidadeNegocio(models.Model):
    tb_un_neg_id = models.AutoField(primary_key=True)
    tb_un_neg_id_cg = models.BigIntegerField()
    tb_un_neg_cod = models.CharField(unique=True, max_length=20)
    tb_un_neg_exibir = models.CharField(max_length=3)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_unidade_negocio'


class TbVaga(models.Model):
    tb_vaga_id = models.AutoField(primary_key=True)
    tb_vaga_id_uf = models.ForeignKey(TbUf, models.DO_NOTHING, db_column='tb_vaga_id_uf')
    tb_vaga_nome = models.CharField(max_length=50)
    tb_vaga_descricao = models.CharField(max_length=255)
    tb_vaga_cidade = models.CharField(max_length=50)
    tb_vaga_quantidade = models.CharField(max_length=2)
    tb_vaga_data = models.DateTimeField()
    tb_vaga_id_cg = models.ForeignKey(TbCadastroGeral, models.DO_NOTHING, db_column='tb_vaga_id_cg')
    tb_vaga_data_abertura = models.DateField()
    tb_vaga_data_fim = models.DateField(blank=True, null=True)
    tb_vaga_exibir = models.IntegerField()
    tb_vaga_status = models.IntegerField()

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_vaga'


class TbViagemDespesa(models.Model):
    tb_viagem_despesa_id = models.AutoField(primary_key=True)
    tb_viagem_despesa_descricao = models.CharField(max_length=60)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_viagem_despesa'


class TbViagemFormulario(models.Model):
    tb_viagem_formulario_id = models.AutoField(primary_key=True)
    tb_viagem_formulario_empresa_destino = models.CharField(max_length=50, blank=True, null=True)
    tb_viagem_formulario_destino = models.CharField(max_length=50, blank=True, null=True)
    tb_viagem_formulario_motivo = models.CharField(max_length=50, blank=True, null=True)
    tb_viagem_formulario_data_ida = models.DateField(blank=True, null=True)
    tb_viagem_formulario_data_volta = models.DateField(blank=True, null=True)
    tb_viagem_formulario_id_os = models.ForeignKey(TbOs, models.DO_NOTHING, db_column='tb_viagem_formulario_id_os', blank=True, null=True)
    tb_viagem_formulario_tipo = models.CharField(max_length=4, blank=True, null=True)
    tb_viagem_formulario_valor_adiantamento = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tb_viagem_formulario_valor_gasto = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tb_viagem_formulario_data_bloqueio = models.DateField(blank=True, null=True)
    tb_viagem_formulario_status = models.IntegerField(blank=True, null=True)
    tb_viagem_formulario_id_cg = models.ForeignKey(TbCadastroGeral, models.DO_NOTHING, db_column='tb_viagem_formulario_id_cg', blank=True, null=True)
    tb_viagem_formulario_numero = models.CharField(max_length=11, blank=True, null=True)
    tb_viagem_formulario_data_emissao = models.DateField(blank=True, null=True)
    tb_viagem_formulario_valor_liquido = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tb_viagem_formulario_observacao = models.CharField(max_length=255, blank=True, null=True)
    tb_viagem_formulario_bloqueado = models.IntegerField(blank=True, null=True)
    tb_viagem_formulario_banco = models.CharField(max_length=30, blank=True, null=True)
    tb_viagem_formulario_agencia = models.CharField(max_length=20, blank=True, null=True)
    tb_viagem_formulario_conta = models.CharField(max_length=20, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_viagem_formulario'


class TbViagemFormularioItem(models.Model):
    tb_viagem_formulario_item_id = models.AutoField(primary_key=True)
    tb_viagem_formulario_item_id_formulario = models.ForeignKey(TbViagemFormulario, models.DO_NOTHING, db_column='tb_viagem_formulario_item_id_formulario', blank=True, null=True)
    tb_viagem_formulario_item_id_despesa = models.ForeignKey(TbViagemDespesa, models.DO_NOTHING, db_column='tb_viagem_formulario_item_id_despesa', blank=True, null=True)
    tb_viagem_formulario_item_quantidade = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tb_viagem_formulario_item_custo_unitario = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    tb_viagem_formulario_item_total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tb_viagem_formulario_item'


class TmpMat(models.Model):
    tb_list_mat_id = models.AutoField(primary_key=True)
    id_doc = models.IntegerField(blank=True, null=True)
    tb_list_mat_id_gen_list_mat = models.IntegerField(blank=True, null=True)
    tb_list_mat_quantidade = models.IntegerField(blank=True, null=True)

    objects: models.Manager()
    class Meta:

        app_label = 'intranet'
        managed = False
        db_table = 'tmp_mat'
