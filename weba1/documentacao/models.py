
from django.core.files.storage import FileSystemStorage
from django.db import models
from tubulacao.models import TbPipePart
from a1hub.models import TbServiceOrder, TbPerson
from os import path as ospath
from weba1 import settings
from django_celery_results.models import TaskResult


fs = FileSystemStorage(location=ospath.join(settings.STATIC_URL, '/static/templates'))


class TbTools(models.Model):
    id = models.BigAutoField(primary_key=True)
    tool_name = models.CharField(max_length=50)
    tool_version = models.CharField(max_length=50)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbtools'
        managed = True


class TbRegisters(models.Model):
    id = models.BigAutoField(primary_key=True)
    tool_id = models.ForeignKey(TbTools, on_delete=models.CASCADE)
    register_date = models.DateField()

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbregisters'
        managed = True


class TbReports(models.Model):
    id = models.BigAutoField(primary_key=True)
    register_id = models.ForeignKey(TbRegisters, on_delete=models.CASCADE)
    report_time = models.DateTimeField()
    report_duration = models.DurationField(null=True)
    report_length = models.IntegerField(null=True)
    report_ratio_ok = models.FloatField(null=True)  # Documento foi processado com sucesso e não foram encontrados erros
    report_ratio_error = models.FloatField(null=True)#Documento foi processado com sucesso e erros foram encontrados
    report_ratio_fail = models.FloatField(null=True)#Documento não foi processado por falha no programa
    report_environment = models.CharField(max_length=30)
    report_path = models.CharField(max_length=250) #Armazena o caminho completo para a pasta dos relatórios
    task_id = models.ForeignKey(TaskResult, on_delete=models.CASCADE)
    report_user = models.CharField(max_length=50)
    report_desc = models.CharField(max_length=300)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbreports'
        managed = True


class TbDocuments(models.Model):
    id = models.BigAutoField(primary_key=True)
    report_id = models.ForeignKey(TbReports, on_delete=models.CASCADE)
    document_ext = models.CharField(max_length=5)  # Extensão do documento
    document_name = models.CharField(max_length=300)  # Código do documento no greendocs
    document_file = models.CharField(max_length=250)
    document_os = models.CharField(max_length=10)
    document_status = models.CharField(max_length=15)  # Status da tarefa
    document_reason = models.CharField(max_length=50) # Requisição do greendocs
    document_disciplina = models.CharField(max_length=35)  # disciplina cadastrada no greendocs
    document_type = models.CharField(max_length=300)  # Tipo do documento cadastrado no greendocs
    document_act = models.CharField(max_length=50)  # Atividade do documento
    document_rev = models.CharField(max_length=7)  # Revisão cadastrada do documento
    document_time = models.DateTimeField()
    document_dtime = models.DurationField()  # Tempo total do documento

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbdocuments'
        managed = True


class TbErrors(models.Model):
    id = models.BigAutoField(primary_key=True)
    document_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)
    error_desc = models.CharField(max_length=250)
    error_key = models.CharField(max_length=50, null=True)
    error_value = models.CharField(max_length=100, null=True)
    error_item = models.IntegerField()
    error_expected_value = models.CharField(max_length=250)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tberrors'
        managed = True


class TbListDocStatus(models.Model):  # Armazena os status possíveis no documento
    id = models.BigAutoField(primary_key=True)
    status_list_doc = models.CharField(max_length=50)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tblistdocstatus'
        managed = True


class TbListDoc(models.Model):
    id = models.BigAutoField(primary_key=True)
    list_doc_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)  # Recebe ID do documento acima
    list_doc_gr = models.CharField(max_length=15)  # GR do documento na revisão em questão
    list_doc_path = models.CharField(max_length=250)  # Pasta que não apaga.
    list_doc_date = models.DateField()  # Data da gr
    list_doc_auth = models.CharField(max_length=50)  # Author do documento

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tblistdoc'
        managed = True


class TbProjects(models.Model):
    """
    Tabela que armazena os projetos e seus respectivos números
    """
    id = models.BigAutoField(primary_key=True)
    projeto_nome = models.CharField(max_length=50)  # Nome do projeto. Ex: WestRock né
    projeto_cod = models.IntegerField()  # Código do projeto. Ex: 30084
    status = models.CharField(max_length=7, blank=True, null=True)
    tipo_pesquisa = models.CharField(max_length=4, blank=True, null=True)
    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbprojects'
        managed = True


class TbTipoItem(models.Model):
    """
    CLasse que cria a tabela dos tipos_item disponíveis
    """
    id = models.BigAutoField(primary_key=True)
    desc = models.CharField(max_length=50)  # Descrição para os comboboxes
    num = models.IntegerField()  # Cria os números do tipo item para URL
    id_projeto = models.ForeignKey(TbProjects, models.DO_NOTHING, db_column='id_projeto', blank=True,
                                   null=True)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbtipoitem'
        managed = True


class TbDisciplina(models.Model):
    """
    Essa classe permite a criação de uma tabela que relaciona as disciplinas com os aprovadores.
    """
    id = models.BigAutoField(primary_key=True)
    disciplina_pt = models.CharField(max_length=50)
    disciplina_en = models.CharField(max_length=50)
    aprovador = models.CharField(max_length=50)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbdisciplina'
        managed = True


class TbFinalidades(models.Model):
    """
    Armazena a correspondência entre finalidades da andritz para as da A1
    """
    id = models.BigAutoField(primary_key=True)
    andritz = models.CharField(max_length=50)
    a1 = models.CharField(max_length=50)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbfinalidades'
        managed = True


class TbChaves(models.Model):
    """
    Tabela que armazena as chaves em função das tags
    """
    id = models.BigAutoField(primary_key=True)
    conj = models.CharField(max_length=50)
    bomb = models.CharField(max_length=50)

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbchaves'
        managed = True


class TbHistory(models.Model):
    """
    Armazena o histórico de documentos com suas respectivas propriedades.
    """
    id = models.BigAutoField(primary_key=True)
    history_document_name = models.CharField(max_length=25)  # Código da A1 para documentos.
    history_document_act = models.CharField(max_length=50)  # Atividade do documento.
    history_document_rev = models.CharField(max_length=7)   # Revisão cadastrada do documento
    history_document_os = models.CharField(max_length=10)
    history_document_disciplina = models.CharField(max_length=35)   # disciplina cadastrada no greendocs
    history_document_type = models.CharField(max_length=50)   # Tipo do documento cadastrado no greendocs
    history_date = models.DateField()

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbhistory'
        managed = True


class TbTemplatesSheet(models.Model):
    """
    Tabela para armazenamento dos templates de projetos, em função da PS e do Ambiente
    """
    id = models.IntegerField(primary_key=True)
    tmp_sheet_name = models.CharField(max_length=100, unique=True)
    tmp_sheet_land_prot = models.IntegerField()
    tmp_sheet_name_printer = models.CharField(max_length=200)
    tmp_sheet_x_pdf_len = models.FloatField()
    tmp_sheet_y_pdf_len = models.FloatField()
    tmp_sheet_x_img_len = models.FloatField()
    tmp_sheet_y_img_len = models.FloatField()

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tb_templates_sheet'
        managed = True


class TbTemplates(models.Model):
    """
    Tabela para armazenamento dos templates de projetos, em função da PS e do Ambiente
    """
    id = models.IntegerField(primary_key=True)
    template_id_sheet = models.ForeignKey(TbTemplatesSheet, models.CASCADE, db_column='template_id_sheet')
    template_os = models.IntegerField()  # Os é foreign key de tb_service_order
    template_path = models.ImageField(upload_to=fs, max_length=1000)  # Caminho do template em formato JPEG no servidor
    template_path_highlighted_crops = models.CharField(max_length=1000, blank=True, null=True)  # Caminho para imagem com os crop
    template_nome = models.CharField(max_length=50, unique=True)  # Nome do template em questão, ex: 'Template_Veolia_isometricos_A3_Extend'
    template_data = models.DateField()  # Data de cadastro
    template_status = models.CharField(max_length=8)  # Data de cadastro

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tb_templates'
        managed = True


class TbCells(models.Model):
    """
    Tabela para armazenamento de posição das células das planilhas em função dos atributos
    """
    id = models.BigAutoField(primary_key=True)
    cells_id = models.ForeignKey(TbTemplates, on_delete=models.CASCADE)
    cells_atributo = models.CharField(max_length=50)  # Atributo daquele campo em questão
    cells_plan = models.CharField(max_length=250)  # caminho da planilha em questão, que foi mapeada
    cells_cel = models.CharField(max_length=10)  # Posição da célula com o atributo destacado

    class Meta:
        app_label = 'documentacao'
        db_table = 'documentacao_tbcells'
        managed = True


class Tbostipoitem(models.Model):
    tb_os_listdoc_id = models.AutoField(primary_key=True)
    tb_os_listdoc_id_so = models.IntegerField(blank=True, null=True)
    tb_os_listdoc_num_os = models.IntegerField(unique=True)
    tb_os_listdoc_activate = models.IntegerField(blank=True, null=True)
    tb_os_email_envio = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        app_label = 'documentacao'
        managed = False
        db_table = 'documentacao_tbostipoitem'


class TbIdGreendocs(models.Model):
    tb_idgreen_id = models.AutoField(primary_key=True)
    tb_idgreen_id_projeto = models.ForeignKey('Tbprojects', models.DO_NOTHING, db_column='tb_idgreen_id_projeto')
    tb_idgreen_nome_campo = models.CharField(max_length=50)
    tb_idgreen_number_id = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'documentacao_tbidgreendocs'
        unique_together = (('tb_idgreen_nome_campo', 'tb_idgreen_id_projeto'),)


class TbGreenDocs(models.Model):
    tb_gd_id = models.AutoField(primary_key=True)
    tb_gd_id_pp = models.ForeignKey(TbPipePart, models.DO_NOTHING, db_column='tb_gd_id_pp', blank=True, null=True)
    tb_gd_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_gd_id_so', blank=True, null=True)
    tb_gd_rev = models.IntegerField()
    tb_gd_doc_num = models.CharField(unique=True, max_length=50)
    tb_gd_tag = models.CharField(max_length=50, blank=True, null=True)
    tb_gd_cod = models.CharField(max_length=30, blank=True, null=True)
    tb_gd_status = models.CharField(max_length=30, blank=True, null=True)
    tb_gd_acti = models.CharField(max_length=30, blank=True, null=True)
    tb_gd_time = models.DateTimeField(blank=True, null=True)
    objects: models.Manager()

    class Meta:
        app_label = 'a1hub'
        managed = True
        db_table = 'tb_greendocs'


class DocumentacaoLogsRequests(models.Model):
    tb_log_req_id = models.AutoField(primary_key=True)
    tb_log_req_url_request = models.TextField()
    tb_log_req_method = models.CharField(max_length=10)
    tb_log_req_time_now = models.DateTimeField()
    tb_log_req_type = models.CharField(max_length=6)

    class Meta:
        app_label = 'documentacao'
        managed = False
        db_table = 'documentacao_logs_requests'
        unique_together = (('tb_log_req_url_request', 'tb_log_req_time_now', 'tb_log_req_method'),)


class DocumentacaoTbosprojects(models.Model):
    tb_osp_id = models.AutoField(primary_key=True)
    tb_osp_id_projeto = models.ForeignKey('Tbprojects', models.DO_NOTHING, db_column='tb_osp_id_projeto')
    tb_osp_id_service_order = models.IntegerField()
    tb_osp_status = models.CharField(max_length=7)
    tb_osp_status_validador = models.CharField(max_length=7)

    class Meta:
        managed = False
        db_table = 'documentacao_tbosprojects'
        unique_together = (('tb_osp_id_projeto', 'tb_osp_id_service_order'),)


class TbCamposMapeadosTemplate(models.Model):
    tb_cmt_id = models.AutoField(primary_key=True)
    tb_cmt_alias = models.CharField(max_length=100, unique=True)
    tb_cmt_nome_green = models.CharField(max_length=100)

    class Meta:
        managed = False
        db_table = 'documentacao_tb_campos_mapeados_template'


class TbCrops(models.Model):
    id_template = models.ForeignKey(TbTemplates, models.DO_NOTHING, db_column='id_template')
    id_campos_gren = models.ForeignKey(TbCamposMapeadosTemplate, models.DO_NOTHING, db_column='id_campos_gren')
    crop_x1 = models.IntegerField()
    crop_y1 = models.IntegerField(db_column='crop_Y1')  # Field name made lowercase.
    crop_x2 = models.IntegerField()
    crop_y2 = models.IntegerField(db_column='crop_Y2')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'documentacao_tb_crops'
        unique_together = (('id_template', 'id_campos_gren'),)


class TbRequestDoc(models.Model):
    tb_req_d_id = models.AutoField(primary_key=True)
    tb_req_d_id_person = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_req_d_id_person')
    tb_req_d_datetime_send = models.DateTimeField()
    tb_req_d_status = models.CharField(max_length=20, default='NÃO VERIFICADO')
    tb_req_d_projeto = models.IntegerField()
    tb_req_d_tipo_item = models.IntegerField()
    tb_req_d_tipo_obs = models.TextField(null=True, blank=True)
    class Meta:
        managed = False
        db_table = 'documentacao_tb_request_doc'


class TbDocsInRequest(models.Model):
    tb_docs_in_req_id = models.AutoField(primary_key=True)
    tb_docs_in_req_id_req_d = models.ForeignKey(TbRequestDoc, models.DO_NOTHING, db_column='tb_docs_in_req_id_req_d')
    tb_docs_in_req_name_file = models.CharField(max_length=255)
    tb_docs_in_req_path_to_file = models.TextField()
    tb_docs_in_req_obs = models.TextField(blank=True, null=True)
    tb_docs_in_req_format = models.CharField(max_length=50, blank=True, null=True)
    tb_docs_in_req_path_to_file_pdf = models.TextField(blank=True, null=True)
    tb_docs_in_req_status = models.CharField(max_length=14, default='NÃO VERIFICADO')
    tb_docs_in_req_datetime_update = models.DateTimeField(auto_now=True)
    tb_docs_in_req_last_modified_id_person = models.ForeignKey(TbPerson, models.DO_NOTHING, db_column='tb_docs_in_req_last_modified_id_person')

    class Meta:
        managed = False
        db_table = 'documentacao_tb_docs_in_request'
        unique_together = (('tb_docs_in_req_id_req_d', 'tb_docs_in_req_name_file'),)


class TbDocsInRequestFields(models.Model):
    tb_docs_in_req_fd_id = models.AutoField(primary_key=True)
    tb_docs_in_req_fd_id_docs_in_req = models.ForeignKey(TbDocsInRequest, models.DO_NOTHING, db_column='tb_docs_in_req_fd_id_docs_in_req')
    tb_docs_in_req_fd_body = models.TextField()
    tb_docs_in_req_fd_field_name = models.CharField(max_length=255, default='###')
    tb_docs_in_req_fd_path_to_image = models.TextField()
    tb_docs_in_req_fd_obs = models.TextField(blank=True, null=True)
    tb_docs_in_req_fd_status = models.CharField(max_length=20, default='NÃO VERIFICADO')

    class Meta:
        managed = False
        db_table = 'documentacao_tb_docs_in_request_fields'
