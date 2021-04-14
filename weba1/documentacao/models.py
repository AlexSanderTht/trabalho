
from django.core.files.storage import FileSystemStorage
from django.db import models
from tubulacao.models import TbPipePart
from a1hub.models import TbServiceOrder
from os import path as ospath
from weba1 import settings
from django_celery_results.models import TaskResult


fs = FileSystemStorage(location=ospath.join(settings.STATIC_URL, '/static/templates'))


class TbTools(models.Model):
    tool_name = models.CharField(max_length=10)
    tool_version = models.CharField(max_length=10)


class TbRegisters(models.Model):
    tool_id = models.ForeignKey(TbTools, on_delete=models.CASCADE)
    register_date = models.DateField()


class TbReports(models.Model):
    register_id = models.ForeignKey(TbRegisters, on_delete=models.CASCADE)
    report_time = models.DateTimeField()
    report_duration = models.DurationField(null=True)
    report_length = models.IntegerField(null=True)
    report_ratio_ok = models.FloatField(null=True)  # Documento foi processado com sucesso e não foram encontrados erros
    report_ratio_error = models.FloatField(null=True)#Documento foi processado com sucesso e erros foram encontrados
    report_ratio_fail = models.FloatField(null=True)#Documento não foi processado por falha no programa
    report_environment = models.CharField(max_length=30)
    report_path = models.CharField(max_length=250, default="C:/Temp", editable=True) #Armazena o caminho completo para a pasta dos relatórios
    task_id = models.ForeignKey(TaskResult, on_delete=models.CASCADE)
    report_user = models.CharField(max_length=50)
    report_desc = models.CharField(max_length=20)


class TbDocuments(models.Model):
    report_id = models.ForeignKey(TbReports, on_delete=models.CASCADE)
    document_ext = models.CharField(max_length=5)  # Extensão do documento
    document_name = models.CharField(max_length=25)  # Código do documento no greendocs
    document_file = models.CharField(max_length=250)
    document_os = models.CharField(max_length=10)
    document_status = models.CharField(max_length=15)  # Status da tarefa
    document_reason = models.CharField(max_length=50) # Requisição do greendocs
    document_disciplina =  models.CharField(max_length=35)  # disciplina cadastrada no greendocs
    document_type = models.CharField(max_length=50)  # Tipo do documento cadastrado no greendocs
    document_act = models.CharField(max_length=50)  # Atividade do documento
    document_rev = models.CharField(max_length=7)  # Revisão cadastrada do documento
    document_time = models.DateTimeField()
    document_dtime = models.DurationField()  # Tempo total do documento


class TbErrors(models.Model):
    document_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)
    error_desc = models.CharField(max_length=250)
    error_item = models.IntegerField()
    error_expected_value = models.CharField(max_length=100)


class TbListDocStatus(models.Model):  # Armazena os status possíveis no documento
    status_list_doc = models.CharField(max_length=50)


class TbListDoc(models.Model):
    list_doc_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)  # Recebe ID do documento acima
    list_doc_gr = models.CharField(max_length=15)  # GR do documento na revisão em questão
    list_doc_path = models.CharField(max_length=250)  # Pasta que não apaga.
    list_doc_date = models.DateField()  # Data da gr
    list_doc_auth = models.CharField(max_length=50)  # Author do documento


class TbTipoItem(models.Model):
    """
    CLasse que cria a tabela dos tipos_item disponíveis
    """
    desc = models.CharField(max_length=50)  # Descrição para os comboboxes
    num = models.IntegerField()  # Cria os números do tipo item para URL


class TbDisciplina(models.Model):
    """
    Essa classe permite a criação de uma tabela que relaciona as disciplinas com os aprovadores.
    """
    disciplina_pt = models.CharField(max_length=50)
    disciplina_en = models.CharField(max_length=50)
    aprovador = models.CharField(max_length=50)


class TbFinalidades(models.Model):
    """
    Armazena a correspondência entre finalidades da andritz para as da A1
    """
    andritz = models.CharField(max_length=50)
    a1 = models.CharField(max_length=50)


class TbChaves(models.Model):
    """
    Tabela que armazena as chaves em função das tags
    """
    conj = models.CharField(max_length=50)
    bomb = models.CharField(max_length=50)


class TbHistory(models.Model):
    """
    Armazena o histórico de documentos com suas respectivas propriedades.
    """
    history_document_name = models.CharField(max_length=25)  # Código da A1 para documentos.
    history_document_act = models.CharField(max_length=50)  # Atividade do documento.
    history_document_rev = models.CharField(max_length=7)   #  Revisão cadastrada do documento
    history_document_os = models.CharField(max_length=10)
    history_document_disciplina = models.CharField(max_length=35)   #  disciplina cadastrada no greendocs
    history_document_type = models.CharField(max_length=50)   #  Tipo do documento cadastrado no greendocs
    history_date = models.DateField()


class TbTemplates(models.Model):
    """
    Tabela para armazenamento dos templates de projetos, em função da PS e do Ambiente
    """
    template_ambiente = models.CharField(max_length=50)  # Ambiente de cadastro, pode ser nome, depois relaciona
    template_os = models.CharField(max_length=10)  # Os do documento em questão, após migração linkar com ID_OS
    template_path = models.ImageField(upload_to=fs)  # Caminho do template em formato JPEG no servidor
    template_nome = models.CharField(max_length=50)  # Nome do template em questão, ex: 'Template_Veolia_isometricos_A3_Extend'
    template_user = models.CharField(max_length=50)  # Usuário que cadastrou aquele template
    template_tipo_item = models.CharField(max_length=50)  # Tipo item daquele cadastro dentro do ambiente
    template_data = models.DateField()  # Data de cadastro
    template_disc = models.CharField(max_length=50)  # Disciplina do template cadastrado


class TbCrops(models.Model):
    """
    Armazena o corte do template em questão, com as posições e a propriedade
    """
    crop_id = models.ForeignKey(TbTemplates, on_delete=models.CASCADE)
    crop_atributo = models.CharField(max_length=50)  # Atributo daquele campo em questão
    crop_x1 = models.IntegerField()  # Posição inicial em X (Horizontal) do corte
    crop_x2 = models.IntegerField()  # Posição final em X (Horizontal) do corte
    crop_y1 = models.IntegerField()  # Posição inicial em Y (Vertical) do corte
    crop_y2 = models.IntegerField()  # Posição final em Y (Vertical) do corte


class TbCells(models.Model):
    """
    Tabela para armazenamento de posição das células das planilhas em função dos atributos
    """
    cells_id = models.ForeignKey(TbTemplates, on_delete=models.CASCADE)
    cells_atributo = models.CharField(max_length=50)  # Atributo daquele campo em questão
    cells_plan = models.CharField(max_length=250)  # caminho da planilha em questão, que foi mapeada
    cells_cel = models.CharField(max_length=10)  # Posição da célula com o atriguto destacado


class TbProjects(models.Model):
    """
    Tabela que armazena os projetos e seus respectivos números
    """
    projeto_nome = models.CharField(max_length=50)  # Nome do projeto. Ex: WestRock né
    projeto_cod = models.IntegerField()  # Código do projeto. Ex: 30084


class TbGreenDocs(models.Model):
    tb_gd_id = models.AutoField(primary_key=True)
    tb_gd_id_pp = models.ForeignKey(TbPipePart, models.DO_NOTHING, db_column='tb_gd_id_pp', blank=True, null=True)
    tb_gd_id_so = models.ForeignKey(TbServiceOrder, models.DO_NOTHING, db_column='tb_gd_id_so')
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
        managed = False
        db_table = 'tb_greendocs'
