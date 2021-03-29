from django.db import models
from celery import shared_task, Task
from ..a1hub.models import TbReports
from celery_progress.backend import ProgressRecorder
from django.utils import timezone
from time import sleep
from datetime import datetime,  timedelta
from django_celery_results.models import TaskResult
from pytz import timezone as tmz
from requests import get
from requests.auth import HTTPBasicAuth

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


class TbListDocStatus(models.Model):  # Armazena os status possíveis no documento
    status_list_doc = models.CharField(max_length=50)


class TbListDoc(models.Model):
    list_doc_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)  # Recebe ID do documento acima
    list_doc_gr = models.CharField(max_length=15)  # GR do documento na revisão em questão
    list_doc_path = models.CharField(max_length=250)  # Pasta que não apaga.
    list_doc_date = models.DateField()  # Data da gr
    list_doc_auth = models.CharField(max_length=50)  # Author do documento


class TbErrors(models.Model):
    document_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)
    error_desc = models.CharField(max_length=250)
    error_item = models.IntegerField()
    error_expected_value = models.CharField(max_length=100)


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


class TbProjects(models.Model):
    """
    Tabela que armazena os projetos e seus respectivos números
    """
    projeto_nome = models.CharField(max_length=50)  # Nome do projeto. Ex: WestRock né
    projeto_cod = models.IntegerField()  # Código do projeto. Ex: 30084



 #  Create your models here.
def get_history(os_doc=None, disciplina=None, tipo_doc=None,  description=None,
                    data_inicial=None, data_final=None, all=True):
    """
    Parameters
    os_doc : str
        Filtro para o número da OS.
    disciplina : str
        Filtro para a disciplina.
    tipo_doc: str
        Filtro para o tipo de documento
    description: str
        Filtro para a descrição do report
    data_inicial : str
        Filtro para a data inicial. '12-20-2020'
    data_final : str
        Filtro para a data final. '2020-12-9'
    all : bool
        Se verdadeiro traz todos os dados filtrados, se falso traz o ultimo mês.

    Returns
    bar_data_in : list
        Lista com a quantidade de documentos na atividade upload.
    bar_data_out : list
        Lista com a quantidade de documentos na atividade finalizado.
    bar_data_dif : list
        Lista com a diferença da quantidade entre as duas atividades.
    bar_week : list
        Lista com o intervalo de semanas.
    """
    tz = tmz('America/Sao_Paulo')
    week = timedelta(days=7)
    day = timedelta(days=1)
     #  Se o usuário informar a data inicial e final.
    if data_inicial and data_final:
        data_inicial = [int(x) for x in data_inicial.split('-')]
        date_i = datetime(data_inicial[0], data_inicial[1], data_inicial[2], tzinfo=tz)
        data_final = [int(x) for x in data_final.split('-')]
        date_f = datetime(data_final[0], data_final[1], data_final[2], tzinfo=tz)
        date_range = [date_i, date_f]
        query = TbHistory.objects.filter(history_date__range=date_range).order_by('history_date')
    else:
        query = TbHistory.objects.all().order_by('history_date')
    if not all and query:
        date_f = query[len(query) - 1].history_date
        date_i = date_f - timedelta(weeks=4)
        date_range = [date_i, date_f]
        query = query.filter(history_date__range=date_range)
    if os_doc:
        query = query.filter(history_document_os=os_doc)
    if disciplina:
        query = query.filter(history_document_disciplina=disciplina)
    if tipo_doc:
        query = query.filter(history_document_type=tipo_doc)
    if description:
        if 'externo' in description:
            query = query.filter(history_document_act__contains='EXT')
        else:
            query = query.exclude(history_document_act__contains='EXT')
    if not query:
        data = {'bar_data_in': [0], 'bar_data_out': [0], 'bar_data_dif': [0], 'bar_week': [''], 'week_data_in': [0],
                'week_data_out': [0], 'week_data_dif': [0], 'days': ['']}
        return data
     #  Gráfico de barra com o histórico.
    date_i = query[0].history_date
    date_f = query[len(query) - 1].history_date
     # date_w sempre deve ser uma sexta feira. (4, Friday)
    days = 5 - date_i.weekday()
    if days < 0:
         # Caso a quantidade de dias seja um valor negativo.
        days = 7 + days
    date_w = date_i + timedelta(days=days)
    data = {'bar_data_in': [], 'bar_data_out': [], 'bar_data_dif' : [], 'bar_week' : [], 'week_data_in' : [],
            'week_data_out' : [], 'week_data_dif' : [], 'days' : []}
    documents_dif_history = {}
    while True:
        if date_w > date_f:
            date_w = date_f
        if date_i > date_f:
            break
        date_range = [date_i, date_w]
        query_week = query.filter(history_date__range=date_range)
        data_in = query_week.filter(history_document_act__contains='Upload')
        data_out = query_week.filter(history_document_act__contains='Finalizado')
        documents_in = [x.history_document_name for x in data_in]
        documents_out = [x.history_document_name for x in data_out]
        len_data_in = len(data_in)
        len_data_out = len(data_out)
         # Documentos em pendência essa semana acrescido dos documentos em pendência da semana passada.
        documents_dif = [x for x in documents_in if x not in documents_out]
        documents_dif += [x for x in documents_dif_history if x not in documents_out]
        documents_dif_history = set(documents_dif)
         # dados do mês
        data['bar_data_in'].append(len_data_in)
        data['bar_data_out'].append(len_data_out)
        data['bar_data_dif'].append(len(documents_dif_history))
        data['bar_week'].append(date_i.strftime('%d/%m')+' - '+date_w.strftime('%d/%m'))
         #  Próxima semana, date_i será sábado.
        date_i = date_w + day
        date_w += week
     #  dados da ultima semana
    date_day = date_f - timedelta(days=6)
    date_range = [date_day, date_f]
    query_days = query.filter(history_date__range=date_range)
    data_in = query_days.filter(history_document_act__contains='Upload')
    data_out = query_days.filter(history_document_act__contains='Finalizado')
    documents_dif_history = {}
    while date_day <= date_f:
        documents_in = [x.history_document_name for x in data_in.filter(history_date=date_day)]
        documents_out = [x.history_document_name for x in data_out.filter(history_date=date_day)]
        len_week_in = len(documents_in)
        len_week_out = len(documents_out)
         # 
        documents_dif = [x for x in documents_in if x not in documents_out]
        documents_dif += [x for x in documents_dif_history if x not in documents_out]
        documents_dif_history = set(documents_dif)
        data['week_data_in'].append(len_week_in)
        data['week_data_out'].append(len_week_out)
        data['week_data_dif'].append(len(documents_dif_history))
        data['days'].append(date_day.strftime('%d/%m'))
        date_day += day
    return data


def cad_templates(ambiente,os,path,nome,user,tipo_item,disc):
    """
    Cadastra o template em questão tendo como base os inputs: (Parameters)
    ----------
    ambiente: STR
        Ambiente de projeto selecionado (engenharia, WestRock, etc...)
    os : STR
        Código da ordem de serviço escolhido pelo usuário.
    path : STR
        Caminho do template cadastrado no servidor.
    nome: STR
        Nome do template fornecido pelo usuário
    user : STR
        Usuário que cadastrou o documento.
    tipo_item : STR
        Código do greendocs para o tpo de item a ser cadastrado, por padrão é documento externo.
    disc : STR
        Disciplina do documento que será cadastrado, por algum motivo a documentação precisa desse dado
        ESSA INFORMAÇÃO DEVE SER SERIALIZADA POSTERIORMENTE
    Returns
    ---------
        None.

    from weba1.models import cad_templates


    """
    qr = TbTemplates(template_ambiente=ambiente,template_os=os,template_path=path,template_nome=nome,template_user=user,
                     template_tipo_item=tipo_item,template_data=timezone.localtime(timezone.now()),template_disc=disc)
    qr.save()   #  Salva a query executada
    return qr.id  # Retorna o ID

def cad_crops(id,cortes):  # Cadastra vários crops usando o ID e os cortes
    if cortes:
        for corte in cortes.keys():  # Para cada atributo relacionado ao corte
            cad_crop(id,corte,cortes[corte])

def cad_crop(tem_id,atributo,pos):
    """
    Cadastra o corte em questão tendo como base os inputs: (Parameters)
    ----------
    tem_id: STR
        Id do template cadastrado relacionado a um dos cortes
    atributo : STR
        Código da ordem de serviço escolhido pelo usuário.
    pos : STR
        Caminho do template cadastrado no servidor.
    Returns
    -------
    None
    """
    qr = TbCrops(crop_id=tem_id,crop_atributo=atributo,crop_x1=pos[0],crop_y1=pos[1],crop_x2=pos[2],crop_y2=pos[3])
    qr.save()   #  Salva a query executada


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def cons_template(os,ambiente,nome_template):
    """
    Essa função retorna um dicionário do template selecionado para verificação
    """
    cons_temp = TbTemplates.objects.filter(template_os=os).filter(template_ambiente=ambiente).filter(template_nome__contains=nome_template)
    id = cons_temp[len(cons_temp)-1]  # Recebe o cadastro mais atual do item (não aceita índice negativo)
    cons_crops = TbCrops.objects.filter(crop_id=id)  # Filtra os cortes com ID daquele template
    atributos = list()  # Cria lista dos atributos do corte em questão
    coords = list() # Cria lista de coordenadas em que o corte se ajusta
    for crop in cons_crops:
        atributos.append(crop.crop_atributo)
        coords.append([crop.crop_x1,crop.crop_y1,crop.crop_x2,crop.crop_y2])  # Incrementa uma lista na lista de posições

    dict_cortes = {};i = 0  # Cria dicionário dos cortes
    for atrib in atributos:
        dict_cortes[atrib] = coords[i]; i+=1  # Popula o dicionário e incrementa uma posição na lista das coordenadas

    return dict_cortes  # Retorna o dicionário dos cortes

@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def update_history(self, date=None):
    """
    Atualiza o histórico de documentos

    -------
    date : str
        data no formato d/m/Y
    """

    if not date:
        time = timezone.localtime(timezone.now())
        today = time.date()
        date = today.strftime('%d/%m/%Y')
    else:
        time = datetime.strptime(date, '%d/%m/%Y')
        today = time.date()
     # busca os documentos em cada atividade
    ambiente = 'greendocs.a1.ind.br'
    busca = ((30020, 30024, 'Finalizado'), (30020, 30029, 'Finalizado EXT'),
             (30020, 30024, 'Upload Responsável'), (30020, 30029, 'Upload Responsável EXT'))
    for projeto, tipo_item, atividade in busca:
         # Verifica se precisa pegar todos os documentos ou somente os de hoje.
        url = (f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&"
                "camposPesquisa={" f"16:'0|_|Docs de Projeto - {atividade}'"
                f",'Entrega_realizada':'{date}'"
                "}&retornaMetadados=True")
        request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        response_doc = request1.json()
        for document in response_doc:
            document_name, document_rev, document_act = document['Nome_Documento'], document['NumeroRevisao'], document['NomeAtividade']
            request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={document_name}&TipoItem={tipo_item}",
                           auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            document = request1.json()
            document_os, document_disciplina, document_type = document['Numero_da_OS'], document.get('Disciplina', '-'), document.get('Tipo_de_documento', '-')
            entrega_realizada = document.get('Entrega_realizada')
            history_date = datetime.strptime(entrega_realizada, '%d/%m/%Y %H:%M:%S').date()
             #  Verifica se o documento já foi cadastrado.
            query = TbHistory.objects.filter(history_document_name=document_name,
                                             history_document_rev=document_rev,
                                             history_document_act=document_act)
             # Verifica se é para inserir ou atualizar o dado.
            if not query:
                 # Cadastra novo documento
                query = TbHistory(history_document_name=document_name, history_document_act=document_act,
                                  history_document_rev=document_rev, history_document_os=document_os,
                                  history_document_disciplina=document_disciplina,
                                  history_document_type=document_type,
                                  history_date=today)
                query.save()
                if 'Finalizado' in document_act:
                     # Verifica se o documento finalizado já foi cadastrado como upload.
                    if 'EXT' in atividade:
                        atividade_upload = f'Upload Responsável EXT'
                    else:
                        atividade_upload = f'Upload Responsável'
                    query = TbHistory.objects.filter(history_document_name=document_name,
                                                     history_document_rev=document_rev,
                                                     history_document_act=atividade_upload)
                    if not query:
                         # Cadastra o upload no dia da entrega realizada.
                        query = TbHistory(history_document_name=document_name,
                                          history_document_act=atividade_upload,
                                          history_document_rev=document_rev,
                                          history_document_os=document_os,
                                          history_document_disciplina=document_disciplina,
                                          history_document_type=document_type,
                                          history_date=history_date)
                        query.save()
                    else:
                         #  atualiza a data de upload
                        query.history_date = history_date
                        query.save()

            elif 'Upload' in document_act:
                 # Atualiza a data de upload
                query.history_date = history_date
                query.save()

def fix_history(days):
    time = timezone.localtime(timezone.now())
    date_f = time.date()
    date_i = date_f - timedelta(days=days)
    date_range = [date_i, date_f]
    query = TbHistory.objects.filter(history_date__range=date_range)
    ambiente = 'greendocs.a1.ind.br'
    total = len(query)
    c = 0
    for row in query:
        nome_doc = row.history_document_name
        atividade = row.history_document_act
        if 'EXT' in atividade:
            tipo_item = 30029
        else:
            tipo_item = 30024
        request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}",
                       auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        document = request1.json()
        document_type = document.get('Tipo_de_documento', '-')
        row.history_document_type = document_type
        row.save()
        c+=1
        print(f'{c} de {total}')


class ProgressTask(Task):
    def __call__(self, *args, **kwargs):
        """In celery task this function call the run method, here you can
        set some environment variable before the run of the task"""
         # Variavéis de ambiente.
        self.total = kwargs.get('total')
        self.sleep_duration = kwargs.get('duration')
        self.progress = ProgressRecorder(self)
        self.start_task()
         # Variáveis do celery.
        return self.run(*args, **kwargs)
        """
        _task_stack.push(self)
        self.push_request(args=args, kwargs=kwargs)
        try:
            return self.run(*args, **kwargs)
        finally:
            self.pop_request()
            _task_stack.pop()
        """

    def start_task(self):
        if not self.request.called_directly:
            self.progress.set_progress(0, 1, 'iniciando a tarefa...')
            task_id = self.request.id
            query = TaskResult.objects.get(task_id=task_id)
            if query:
                self.progress.set_progress(1, 1, 'Tarefa iniciada.')
                return True
            else:
                self.progress.set_progress(1, 1, 'Falha ao iniciar a tarefa.')
                raise Exception('O id da tarefa não foi encontrado no banco de dados.')
        else:
            print('A tarefa não foi criada, o progresso será exibido no console.')
            return False

    def new_progress(self, total, sleep_duration=None):
        self.total = total
        self.sleep_duration = sleep_duration

    def update_progress(self, current, description=''):
        current = min(current, self.total)
        if not self.request.called_directly:
            self.progress.set_progress(current, self.total, description)
        else:
            print(f'status: {round(100*current/self.total, 2)}%, description: {description}')
        if self.sleep_duration:
            sleep(self.sleep_duration)
        if current < self.total:
            return current + 1
        return self.total

    def sleeping(self):
         # self.new_progress(5,2)
        for i in range(self.total):
            self.update_progress(i, f'Aguarde {self.sleep_duration * (self.total - i)} segundos')
        return 'Done'

@shared_task(bind=True, base=ProgressTask, name='weba1.models.sleeping')
def task_sleeping(self, *args, **kwargs):
    return self.sleeping()
