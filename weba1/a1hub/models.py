from django.db import models
from celery import shared_task, Task
from celery._state import _task_stack
from celery_progress.backend import ProgressRecorder
from django.utils import timezone
from os import path as ospath, mkdir
from time import sleep
from datetime import datetime,  timedelta
from django_celery_results.models import TaskResult
from pandas import ExcelFile, DataFrame
from numpy import nan
from pytz import timezone as tmz
from requests import get
from requests.auth import HTTPBasicAuth
from django.core.files.storage import FileSystemStorage
from django.conf import settings

from .ferramentas import Ferramentas



fs = FileSystemStorage(location=ospath.join(settings.STATIC_URL,'/static/templates'))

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
    report_ratio_ok = models.FloatField(null=True)#Documento foi processado com sucesso e não foram encontrados erros
    report_ratio_error = models.FloatField(null=True)#Documento foi processado com sucesso e erros foram encontrados
    report_ratio_fail = models.FloatField(null=True)#Documento não foi processado por falha no programa
    report_environment = models.CharField(max_length=30)
    report_path = models.CharField(max_length = 250,default="C:/Temp",editable=True) #Armazena o caminho completo para a pasta dos relatórios
    task_id = models.ForeignKey(TaskResult, on_delete=models.CASCADE)
    report_user = models.CharField(max_length=50)
    report_desc = models.CharField(max_length=20)
    
    
class TbDocuments(models.Model):
    report_id = models.ForeignKey(TbReports, on_delete=models.CASCADE)
    document_ext = models.CharField(max_length=5) #Extensão do documento
    document_name = models.CharField(max_length=25) #Código do documento no greendocs
    document_file = models.CharField(max_length=250)
    document_os = models.CharField(max_length=10)
    document_status = models.CharField(max_length=15)#Status da tarefa
    document_reason = models.CharField(max_length=50)#Requisição do greendocs
    document_disciplina =  models.CharField(max_length=35)#disciplina cadastrada no greendocs
    document_type = models.CharField(max_length=50)#Tipo do documento cadastrado no greendocs
    document_act = models.CharField(max_length=50)#Atividade do documento
    document_rev = models.CharField(max_length=7) #Revisão cadastrada do documento
    document_time = models.DateTimeField()
    document_dtime = models.DurationField() #Tempo total do documento


class TbListDocStatus(models.Model): #Armazena os status possíveis no documento
    status_list_doc = models.CharField(max_length = 50)


class TbListDoc(models.Model):
    list_doc_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE) #Recebe ID do documento acima
    list_doc_gr = models.CharField(max_length = 15) #GR do documento na revisão em questão
    list_doc_path = models.CharField(max_length = 250) #Pasta que não apaga.
    list_doc_date = models.DateField()#Data da gr
    list_doc_auth = models.CharField(max_length=50) #Author do documento


class TbErrors(models.Model):
    document_id = models.ForeignKey(TbDocuments, on_delete=models.CASCADE)
    error_desc = models.CharField(max_length=250)
    error_item = models.IntegerField()
    error_expected_value = models.CharField(max_length=100)


class TbTipoItem(models.Model):
    """
    CLasse que cria a tabela dos tipos_item disponíveis
    """
    desc = models.CharField(max_length=50) #Descrição para os comboboxes
    num = models.IntegerField() #Cria os números do tipo item para URL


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
    history_document_name = models.CharField(max_length=25) #Código da A1 para documentos.
    history_document_act = models.CharField(max_length=50) #Atividade do documento.
    history_document_rev = models.CharField(max_length=7)  # Revisão cadastrada do documento
    history_document_os = models.CharField(max_length=10)
    history_document_disciplina = models.CharField(max_length=35)  # disciplina cadastrada no greendocs
    history_document_type = models.CharField(max_length=50)  # Tipo do documento cadastrado no greendocs
    history_date = models.DateField()


class TbTemplates(models.Model):
    """
    Tabela para armazenamento dos templates de projetos, em função da PS e do Ambiente
    """
    template_ambiente = models.CharField(max_length=50) #Ambiente de cadastro, pode ser nome, depois relaciona
    template_os = models.CharField(max_length=10) #Os do documento em questão, após migração linkar com ID_OS
    template_path = models.ImageField(upload_to=fs) #Caminho do template em formato JPEG no servidor
    template_nome = models.CharField(max_length=50) #Nome do template em questão, ex: 'Template_Veolia_isometricos_A3_Extend'
    template_user = models.CharField(max_length=50) #Usuário que cadastrou aquele template
    template_tipo_item = models.CharField(max_length=50) #Tipo item daquele cadastro dentro do ambiente
    template_data = models.DateField() #Data de cadastro
    template_disc = models.CharField(max_length=50) #Disciplina do template cadastrado


class TbCrops(models.Model):
    """
    Armazena o corte do template em questão, com as posições e a propriedade
    """
    crop_id = models.ForeignKey(TbTemplates, on_delete=models.CASCADE)
    crop_atributo = models.CharField(max_length=50) #Atributo daquele campo em questão
    crop_x1 = models.IntegerField() #Posição inicial em X (Horizontal) do corte
    crop_x2 = models.IntegerField() #Posição final em X (Horizontal) do corte
    crop_y1 = models.IntegerField() #Posição inicial em Y (Vertical) do corte
    crop_y2 = models.IntegerField() #Posição final em Y (Vertical) do corte


class TbProjects(models.Model):
    """
    Tabela que armazena os projetos e seus respectivos números
    """
    projeto_nome = models.CharField(max_length=50) #Nome do projeto. Ex: WestRock né
    projeto_cod = models.IntegerField() #Código do projeto. Ex: 30084


def new_report(tool_name, version, environment, task_id, user_name, desc, rep_path = None):

    if rep_path == None:
        base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
        rep_path = ospath.join(base_dir, 'Temp')

    time = timezone.localtime(timezone.now())
    date = time.date()
    #Verifica se a ferramenta já foi criada se não cria a ferramenta.
    query = TbTools.objects.filter(tool_name=tool_name, tool_version=version)
    if not query:
        query = TbTools(tool_name=tool_name, tool_version=version)
        query.save()
    else:
        query = query[0]
    tool_id = query
    #Verifica se o registro já foi criado se não cria o registro.
    query = TbRegisters.objects.filter(register_date=date, tool_id=tool_id)
    if not query:
        query = TbRegisters(register_date=date, tool_id=tool_id)
        query.save()
    else:
        query = query[0]
    register_id = query
    # Cria o report.
    query_task = TaskResult.objects.get(task_id=task_id)
    query = TbReports(report_time=time, report_environment=environment,
                      register_id=register_id, task_id=query_task, report_user=user_name, report_desc=desc)
    query.save()
    report_id = query.id
    return report_id


def new_document(report_id, ext, doc_name, file, num_os, status, reason, disc, tipo, act, rev, dtime, text_error):
    #Cria o documento.
    report_query = TbReports.objects.get(id=report_id)
    time = timezone.localtime(timezone.now())#Hora finalizado
    qr = TbDocuments(document_ext = ext, document_name = doc_name, document_file = file, document_os = num_os, document_status = status,
                     document_reason = reason, document_disciplina = disc, document_type = tipo, document_act = act, document_rev = rev,
                     document_time=time, document_dtime = dtime, report_id = report_query)
    qr.save()
    document_id = qr
    #Cria os erros
    
    if type(text_error) == dict: #Se for dicionário veio do RoboDoc, uma vez que um doc pode apresentar 'n' erros
        for x in text_error: #Cadastra cada um dos erros presentes
            query = TbErrors(error_desc=text_error[x][0], error_expected_value=text_error[x][1],
                             error_item = x, document_id=qr)
            query.save()

    elif type(text_error) == tuple: #A maioria do ListDoc (99.95%) vem como Tuple, pois é quase improvável detectar dois erros no mesmo doc, mas acontece
        
        query = TbErrors(error_desc = text_error[1], error_expected_value='',
                         error_item = text_error[0], document_id=qr)
        query.save()

    return document_id.id


def update_report(report_id, total, ok, error=0, fail=0):
    #Busca as informações cadastradas
    query = TbReports.objects.get(id=report_id)
    if not query:
        raise Exception('O Report ainda não foi criado')
    #Atualiza o report
    time = timezone.localtime(timezone.now())
    duration = time - query.report_time
    query.report_duration = duration
    query.report_length = total
    query.report_ratio_ok = ok
    query.report_ratio_error = error
    query.report_ratio_fail = fail
    query.save()
    return


def list_doc_cad(doc_id,cod_gr,path_lds,data,autor):
    """
    Realiza os cadastros do list doc

    Returns
    -------
    None
    
    """
    tz = tmz('America/Sao_Paulo')
    qr = TbDocuments.objects.get(id=doc_id)
    #status_rep = qr.id
    query = TbListDoc(list_doc_id = qr,list_doc_gr = cod_gr, list_doc_path = path_lds,
                      list_doc_date = datetime(int(data.split('/')[2]), int(data.split('/')[1]), int(data.split('/')[0]), tzinfo=tz), list_doc_auth = autor)
    query.save()
    doc_id = query.id
    return doc_id


def elapsed_time(basename, delay):
    #Busca o ultimo arquivo criado com o nome fornecido
    query = TbDocuments.objects.filter(document_file__contains=basename).order_by('document_time')
    if query:
        idx = len(query) - 1
        arq = query[idx]
        time = timezone.localtime(timezone.now())
        #Verifica se já passou o intervalo entre verificações.
        elapsed = time - arq.document_time
        if elapsed.seconds > delay:
            return True
        else:
            return False
    return True


def verify_doc_version(nome_doc, new_tool_version):
    #Verifica se o documento já foi revisado na versão atual da ferramenta.
    query = TbDocuments.objects.filter(document_name=nome_doc).order_by('document_time')
    if query:
        idx = len(query) - 1
        arq = query[idx]
        old_tool_version = arq.report_id.register_id.tool_id.tool_version
        if new_tool_version == old_tool_version:
            return False
    return True


def get_tool_db(tool_name, csv=False, full=True):
    if full:
        query = TbErrors.objects.filter(document_id__report_id__register_id__tool_id__tool_name=tool_name)
        keys = ('task_id', 'tool_version', 'report_user', 'report_desc', 'document_name', 'document_os',
                'document_file', 'document_ext', 'document_time', 'document_status', 'document_reason', 'error_item',
                'error_desc', 'error_expected_value')
    else:
        query = TbReports.objects.filter(register_id__tool_id__tool_name=tool_name)
        keys = ('tool_version', 'report_time', 'report_duration', 'report_length', 'report_ratio_ok',
                'report_ratio_error', 'report_ratio_fail', 'report_environment', 'report_user', 'report_desc')
    if query:
        df = dict.fromkeys(keys, [nan])
        df = DataFrame(df)
        for row in query:
            if full:
                row_document = row.document_id
                row_report = row_document.report_id
                row_register = row_report.register_id
                row_task = row_report.task_id
                row_tool = row_register.tool_id
                values = ([row_task.task_id], [row_tool.tool_version], [row_report.report_user], [row_report.report_desc],
                          [row_document.document_name], [row_document.document_os], [row_document.document_file],
                          [row_document.document_ext], [row_document.document_time], [row_document.document_status],
                          [row_document.document_reason], [row.error_item], [row.error_desc],
                          [row.error_expected_value])
            else:
                row_register = row.register_id
                row_tool = row_register.tool_id
                values = ([row_tool.tool_version], [row.report_time], [row.report_duration],
                          [row.report_length], [row.report_ratio_ok], [row.report_ratio_error],
                          [row.report_ratio_fail], [row.report_environment], [row.report_user],
                          [row.report_desc])
            mat = dict(zip(keys, values))
            mat = DataFrame(mat)
            df = df.append(mat, ignore_index=True)
        df.dropna(inplace=True)
    else:
        return None
    if csv:
        base_dir = Ferramentas().create_path()
        file = ospath.join(base_dir, f'{tool_name}_data.csv')
        df.to_csv(file, index=False)
        return file
    else:
        return df
    return None


def update_task_worker(task_id, user='default'):
    if task_id:
        query = TaskResult.objects.get(task_id=task_id)
        if query:
            query.worker = user
            query.save()
            return True
    return False


def cons_tipos(): #Consulta os tipos item
    return TbTipoItem.objects.all()

def cons_proj(): #Consulta os projetos cadastrados
    return TbProjects.objects.all()

def cons_disc():
    return TbDisciplina.objects.all()

def list_doc_cons(tb,item):
    if tb == 'tipo': #Se for consulta de tipo_item, retorna a correspondência
        return TbTipoItem.objects.filter(desc = item)
    elif tb == 'disp':
        return TbDisciplina.objects.filter(disciplina_en = item)
    elif tb == 'fin':
        return TbFinalidades.objects.filter(andritz = item)
    elif tb == 'key':
        return TbChaves.objects.all()


def ld_path(doc,rev):
    """
    
    Parameters
    ----------
    doc : STR
        Código do documento no greendocs.
    rev : STR
        Revisão do documento no greendocs.

    Returns
    -------
    O caminho do documento em questão no servidor para realização do upload OU
    False se não encontrou  caminho do documento na revisão
    """
    cons_doc = TbDocuments.objects.filter(doc) #Recebe todas as versões do documento
    
    for doc in cons_doc: #Varre todos, até encontrar a revisão em questão
        qr = TbListDoc.objects.objects.filter(list_doc_id = cons_doc.list_doc_id)
        if qr.list_doc_rev == rev: #Se a revisão do documento em questão for igual
            return qr.list_doc_path #Retorna o caminho do item
    
    return False #Retorna falso se não encontrou
    
def update_disp(d_pt,d_en,ap): #Atualiza a tabela 
    qr = TbDisciplina(disciplina_pt = d_pt, disciplina_en = d_en, aprovador = ap)
    qr.save() #Salva a query executada


def update_tipo(d,tipo): #Atualiza a tabela de tipos item
    qr = TbTipoItem(desc = d, num = tipo)
    qr.save() #Salva a query executada

    
def update_fin(andr,a): #Atualiza a tabela 
    qr = TbFinalidades(andritz = andr, a1 = a)
    qr.save() #Salva a query executada

    
def update_key(conjunto,bomba): #Atualiza a tabela das chaves com conjunto e bomba
    qr = TbChaves(conj = conjunto, bomb = bomba)
    qr.save() #Salva a query executada

    
def cadastra_list_doc():

    ldocs = ExcelFile(ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))),'static','a1_list_doc.xlsx'))
    disp = ldocs.parse(sheet_name=1) #Carrega as disciplinas
    tipos = ldocs.parse(sheet_name=2) #Carrega os tipos itens disponíveis
    fin = ldocs.parse(sheet_name=3) #Associa as disciplinas à variavel fin
    chaves = ldocs.parse(sheet_name=6) #Carrega as chaves de bombas e equipamentos

    for d in disp.iterrows():
        if not(TbDisciplina.objects.filter(disciplina_pt = d[1][0], disciplina_en = d[1][1], aprovador = d[1][2])):
            update_disp(d[1][0],d[1][1],d[1][2])
            print(d[1][0],d[1][1],d[1][2])

    for tipo in tipos.iterrows():
        if not(TbTipoItem.objects.filter(desc = tipo[1][0], num = tipo[1][1])): #Senão está cadastrado, cadastra
            update_tipo(tipo[1][0],tipo[1][1])
            print(tipo[1][0],tipo[1][1])

    for f in fin.iterrows():
        if not(TbFinalidades.objects.filter(andritz = f[1][0], a1 = f[1][1])): #Senão está cadastrado, cadastra
            update_fin(f[1][0],f[1][1])
            print(f[1][0],f[1][1])

    for key in chaves.iterrows():
        if not(TbChaves.objects.filter(conj = key[1][0], bomb = key[1][1])): #Senão está cadastrado, cadastra
            update_key(key[1][0],key[1][1])
            print(key[1][0],key[1][1])
    cad_status_list_doc() #Cadastra os status do listdoc
    cad_projects() #Cadastra os projetos conforme mapa

def cad_status_list_doc():
    """
    Cadastra os status possíveis das listas geradas
    """
    list_status = ['Documento Novo','Documento Cadastrado','Documento Comentado',
                   'Documento de revisão menor ou igual']
    for status in list_status:
        if not (TbListDocStatus.objects.filter(status_list_doc=status)):  # Senão está cadastrado, cadastra
            qr = TbListDocStatus(status_list_doc=status)
            qr.save()

def cad_projects():
    """
    Cadastra o projeto e seu respectivo ambiente
    ambientes mapeados internos:
    'A1 Engenharia':30020,'A1GED (SoftExpert)':30022,'A1 Energia':30024,'A1 Financeiro':30025,
                'A1 Viagens':30026,'A1 Viabilidade':30027,'A1 Recursos Humanos':30028,
    """
    projetos = {'A1 Engenharia':30020,'WestRock':30030,'IRANI':30041,'BRACELL':30038,'LENZING':30039,'TANAC':30043}
    for projeto in projetos.keys():
        if not (TbProjects.objects.filter(projeto_nome=projeto,projeto_cod=projetos[projeto])):  # Senão está cadastrado, cadastra
            qr = TbProjects(projeto_nome=projeto,projeto_cod=projetos[projeto])
            qr.save() #Salva a query

def dashboards_data(tool=None, os_doc=None, disciplina=None, tipo_doc=None,  description=None,
                    data_inicial=None, data_final=None, all=True):
    """

    Parameters
    tool: str
        Filtro para a ferramenta.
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
    area_data : list
        Lista com a quantidade de documentos.
    area_week : list
        Lista com as semanas.
    err_data : list
        Lista com quantidade de erros.
    err_week : list
        Lista com o intervalo de semanas
    list_disc : list
        Lista de disciplinas.
    list_os : list
        Lista de OS.
    """
    tz = tmz('America/Sao_Paulo')
    week = timedelta(days=6)
    day = timedelta(days=1)
    # Filtra pela ferramenta
    if tool:
        query = TbDocuments.objects.filter(report_id__register_id__tool_id__tool_name=tool)
    else:
        query = TbDocuments.objects.all()
    #dados
    data = {'area_data': [], 'area_week': [], 'err_data': [], 'err_week': []}
    data['list_os'] = {doc.document_os for doc in query}
    data['list_disc'] = {doc.document_disciplina for doc in query}
    data['list_func'] = {doc.report_id.report_desc for doc in query}
    data['list_type'] = {doc.document_type for doc in query}
    #Se o usuário informar a data inicial e final.
    if data_inicial and data_final:
        data_inicial = [int(x) for x in data_inicial.split('-')]
        date_i = datetime(data_inicial[0], data_inicial[1], data_inicial[2], tzinfo=tz)
        data_final = [int(x) for x in data_final.split('-')]
        date_f = datetime(data_final[0], data_final[1], data_final[2], tzinfo=tz)
        date_range = [date_i, date_f]
        query = query.filter(report_id__report_time__range=date_range)
    query = query.order_by('report_id__report_time')
    if not all and query:
        date_f = query[len(query) - 1].report_id.report_time
        date_i = date_f - timedelta(weeks=4)
        date_range = [date_i, date_f]
        query = query.filter(report_id__report_time__range=date_range)
    #Filtros adicionais
    if os_doc:
        query = query.filter(document_os=os_doc)
    if disciplina:
        query = query.filter(document_disciplina=disciplina)
    if tipo_doc:
        query = query.filter(document_type=tipo_doc)
    if description:
        query = query.filter(report_id__report_desc = description)
    if not query:
        data.update({'area_data':[0], 'area_week':[0], 'err_data':[0], 'err_week':[0],
                     'list_disc':[0, 0, 0, 0, 0, 0, 0, 0, 0]})
        return data
    #Inicialização das variáveis.
    date_i = query[0].report_id.report_time
    date_f = query[len(query) - 1].report_id.report_time
    date_w = date_i + week
    # Gráfico de área.
    while True:
        if date_w > date_f:
            date_w = date_f
        if date_i > date_f:
            break
        date_range = [date_i, date_w]
        query_week = query.filter(report_id__report_time__range=date_range)
        data['area_data'].append(len(query_week))
        data['area_week'].append(date_w.strftime('%d/%m'))
        #Gráfico de barra
        erros = 0
        for doc in query_week:  # Para cada documento da lista dos recebidos
            qr_err = TbErrors.objects.filter(document_id=doc.id)  # Faz consulta pelo ID do doc em questão
            if qr_err:
                for err in qr_err:
                    if err.error_item != 0:  # Se o item de erro for diferente de 0
                        erros += 1  # Acrescenta um erro
        data['err_data'].append(erros)
        data['err_week'].append(date_i.strftime('%d/%m')+' - '+date_w.strftime('%d/%m'))
        #Próxima semana
        date_i = date_w + day
        date_w += week + day
    #Gráfico de pizza
    disciplinas = []
    for doc in query:  # Para cada documento da lista dos recebidos
        disciplinas.append(doc.document_disciplina)  # Coloca na lista a disciplina em questão
    all_disc = ['A - Automação', 'M - Mecânica', 'C - Civil/Estrutura Metálica', 'E - Elétrica',
                'I - Instrumentação', 'M - Tubulação', 'S - Suprimentos', 'G - Gerenciamento', 'P - Processo']
    data['list_disc'] = [disciplinas.count(dc) for dc in all_disc]
    return data


def cons_week_err(tool_name, date_range): #Consulta os erros do list doc na semana
    query = TbDocuments.objects.filter(report_id__report_time__range=date_range).order_by('report_id__report_time')
    query_week = query.filter(report_id__register_id__tool_id__tool_name=tool_name) #Restringe pela ferramenta listdoc
    for doc in query_week: #Para cada documento na query semanal
        qr_err = TbErrors.objects.filter(document_id=doc.id)  # Faz consulta pelo ID do doc em questão
        if qr_err: #Se encontrou o erro
            for err in qr_err: #Para cada erro na query de erros
                if err.error_item != 0:  # Se o item de erro for diferente de 0
                    query_week.exclude(document_id=doc.id) #Retira o ID que não apresenta erro da Query
    return query_week #Ao final do processo retorna a query com os documentos que apresentam erros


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
    # Se o usuário informar a data inicial e final.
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
    # Gráfico de barra com o histórico.
    date_i = query[0].history_date
    date_f = query[len(query) - 1].history_date
    #date_w sempre deve ser uma sexta feira. (4, Friday)
    days = 5 - date_i.weekday()
    if days < 0:
        #Caso a quantidade de dias seja um valor negativo.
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
        #Documentos em pendência essa semana acrescido dos documentos em pendência da semana passada.
        documents_dif = [x for x in documents_in if x not in documents_out]
        documents_dif += [x for x in documents_dif_history if x not in documents_out]
        documents_dif_history = set(documents_dif)
        #dados do mês
        data['bar_data_in'].append(len_data_in)
        data['bar_data_out'].append(len_data_out)
        data['bar_data_dif'].append(len(documents_dif_history))
        data['bar_week'].append(date_i.strftime('%d/%m')+' - '+date_w.strftime('%d/%m'))
        # Próxima semana, date_i será sábado.
        date_i = date_w + day
        date_w += week
    # dados da ultima semana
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
    qr.save()  # Salva a query executada
    return qr.id #Retorna o ID

def cad_crops(id,cortes): #Cadastra vários crops usando o ID e os cortes
    if cortes:
        for corte in cortes.keys(): #Para cada atributo relacionado ao corte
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
    qr.save()  # Salva a query executada


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def cons_template(os,ambiente,nome_template):
    """
    Essa função retorna um dicionário do template selecionado para verificação
    """
    cons_temp = TbTemplates.objects.filter(template_os=os).filter(template_ambiente=ambiente).filter(template_nome__contains=nome_template)
    id = cons_temp[len(cons_temp)-1] #Recebe o cadastro mais atual do item (não aceita índice negativo)
    cons_crops = TbCrops.objects.filter(crop_id=id) #Filtra os cortes com ID daquele template
    atributos = list() #Cria lista dos atributos do corte em questão
    coords = list()#Cria lista de coordenadas em que o corte se ajusta
    for crop in cons_crops:
        atributos.append(crop.crop_atributo)
        coords.append([crop.crop_x1,crop.crop_y1,crop.crop_x2,crop.crop_y2]) #Incrementa uma lista na lista de posições

    dict_cortes = {};i = 0 #Cria dicionário dos cortes
    for atrib in atributos:
        dict_cortes[atrib] = coords[i]; i+=1 #Popula o dicionário e incrementa uma posição na lista das coordenadas

    return dict_cortes #Retorna o dicionário dos cortes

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
    #busca os documentos em cada atividade
    ambiente = 'greendocs.a1.ind.br'
    busca = ((30020, 30024, 'Finalizado'), (30020, 30029, 'Finalizado EXT'),
             (30020, 30024, 'Upload Responsável'), (30020, 30029, 'Upload Responsável EXT'))
    for projeto, tipo_item, atividade in busca:
        #Verifica se precisa pegar todos os documentos ou somente os de hoje.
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
            # Verifica se o documento já foi cadastrado.
            query = TbHistory.objects.filter(history_document_name=document_name,
                                             history_document_rev=document_rev,
                                             history_document_act=document_act)
            #Verifica se é para inserir ou atualizar o dado.
            if not query:
                #Cadastra novo documento
                query = TbHistory(history_document_name=document_name, history_document_act=document_act,
                                  history_document_rev=document_rev, history_document_os=document_os,
                                  history_document_disciplina=document_disciplina,
                                  history_document_type=document_type,
                                  history_date=today)
                query.save()
                if 'Finalizado' in document_act:
                    #Verifica se o documento finalizado já foi cadastrado como upload.
                    if 'EXT' in atividade:
                        atividade_upload = f'Upload Responsável EXT'
                    else:
                        atividade_upload = f'Upload Responsável'
                    query = TbHistory.objects.filter(history_document_name=document_name,
                                                     history_document_rev=document_rev,
                                                     history_document_act=atividade_upload)
                    if not query:
                        #Cadastra o upload no dia da entrega realizada.
                        query = TbHistory(history_document_name=document_name,
                                          history_document_act=atividade_upload,
                                          history_document_rev=document_rev,
                                          history_document_os=document_os,
                                          history_document_disciplina=document_disciplina,
                                          history_document_type=document_type,
                                          history_date=history_date)
                        query.save()
                    else:
                        # atualiza a data de upload
                        query.history_date = history_date
                        query.save()

            elif 'Upload' in document_act:
                #Atualiza a data de upload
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
        #Variavéis de ambiente.
        self.total = kwargs.get('total')
        self.sleep_duration = kwargs.get('duration')
        self.progress = ProgressRecorder(self)
        self.start_task()
        #Variáveis do celery.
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
        #self.new_progress(5,2)
        for i in range(self.total):
            self.update_progress(i, f'Aguarde {self.sleep_duration * (self.total - i)} segundos')
        return 'Done'

@shared_task(bind=True, base=ProgressTask, name='weba1.models.sleeping')
def task_sleeping(self, *args, **kwargs):
    return self.sleeping()


############################# models a1hub ########################################################
class TbAcess(models.Model):
    tb_acc_id = models.AutoField(primary_key=True)
    tb_acc_name = models.CharField(unique=True, max_length=100)
    tb_acc_desc = models.CharField(max_length=500)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_acess'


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


class TbEncode(models.Model):
    tb_enc_id = models.AutoField(primary_key=True)
    tb_enc_id_os = models.IntegerField()
    tb_enc_area_name = models.CharField(max_length=100)
    tb_enc_encode = models.CharField(max_length=4)
    tb_enc_area_num = models.CharField(max_length=4)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_encode'
        unique_together = (('tb_enc_id_os', 'tb_enc_area_name', 'tb_enc_encode', 'tb_enc_area_num'),)


class TbGreendocs(models.Model):
    tb_gd_id = models.AutoField(primary_key=True)
    tb_gd_id_pp = models.ForeignKey('TbPipePart', models.DO_NOTHING, db_column='tb_gd_id_pp', blank=True, null=True)
    tb_gd_id_os = models.IntegerField()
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


class TbListPipe(models.Model):
    tb_lp_id = models.AutoField(primary_key=True)
    tb_lp_id_os = models.IntegerField()
    tb_lp_pid_no = models.CharField(max_length=40)
    tb_lp_tag_pipe = models.CharField(max_length=40)
    tb_lp_material = models.CharField(max_length=50, blank=True, null=True)
    tb_lp_pressure_oper = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_temperature_oper = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_temperature_design = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_pressure_design = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_type = models.CharField(max_length=5, blank=True, null=True)
    tb_lp_rev = models.IntegerField()
    tb_lp_pipe_hack = models.IntegerField(blank=True, null=True)
    tb_lp_sub_div_1 = models.CharField(max_length=100, blank=True, null=True)
    tb_lp_sub_div_2 = models.CharField(max_length=100, blank=True, null=True)
    tb_lp_sub_div_3 = models.CharField(max_length=100, blank=True, null=True)
    objects : models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_list_pipe'
        unique_together = (('tb_lp_pid_no', 'tb_lp_tag_pipe', 'tb_lp_id_os'),)


class TbLmt(models.Model):
    tb_lmt_id = models.AutoField(primary_key=True)
    tb_lmt_id_pp = models.ForeignKey('TbPipePart', models.DO_NOTHING, db_column='tb_lmt_id_pp')
    tb_lmt_code = models.CharField(max_length=30)
    tb_lmt_description = models.TextField(blank=True, null=True)
    tb_lmt_un = models.CharField(max_length=5, blank=True, null=True)
    tb_lmt_dimension = models.CharField(max_length=20, blank=True, null=True)
    tb_lmt_total_qty = models.FloatField(blank=True, null=True)
    tb_lmt_total_weght = models.FloatField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_lmt'
        unique_together = (('tb_lmt_id_pp', 'tb_lmt_code'),)


class TbNameArc(models.Model):
    tb_na_id = models.AutoField(primary_key=True)
    tb_na_id_os = models.IntegerField()
    tb_na_name = models.CharField(max_length=100)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_name_arc'
        unique_together = (('tb_na_name', 'tb_na_id_os'),)


class TbPendency(models.Model):
    tb_pd_id = models.AutoField(primary_key=True)
    tb_pd_id_os = models.IntegerField()
    tb_pd_id_area = models.IntegerField()
    tb_pd_id_pp = models.IntegerField(blank=True, null=True)
    tb_pd_id_sf = models.IntegerField(blank=True, null=True)
    tb_pd_id_cg = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pendency'
        unique_together = (('tb_pd_id_os', 'tb_pd_id_area', 'tb_pd_id_pp', 'tb_pd_id_sf', 'tb_pd_id_cg'),)


class TbPendencyTime(models.Model):
    tb_pdt_id = models.AutoField(primary_key=True)
    tb_pdt_id_pd = models.ForeignKey(TbPendency, models.DO_NOTHING, db_column='tb_pdt_id_pd')
    tb_pdt_time = models.DateTimeField()
    tb_pdt_status = models.CharField(max_length=12, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pendency_time'
        unique_together = (('tb_pdt_id_pd', 'tb_pdt_time', 'tb_pdt_status'),)


class TbPeriod(models.Model):
    tb_per_id = models.AutoField(primary_key=True)
    tb_per_year = models.IntegerField()
    tb_per_week = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_period'
        unique_together = (('tb_per_week', 'tb_per_year'),)


class TbPipeFlex(models.Model):
    tb_pf_id = models.AutoField(primary_key=True)
    tb_pf_id_sf = models.ForeignKey('TbSystemFlex', models.DO_NOTHING, db_column='tb_pf_id_sf')
    tb_pf_id_pp = models.ForeignKey('TbPipePart', models.DO_NOTHING, db_column='tb_pf_id_pp', blank=True, null=True)
    tb_pf_tag_flex = models.CharField(max_length=50)
    tb_pf_design_temperature = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_design_pressure = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_operation_temperature = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_operation_pressure = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_test_pressure = models.CharField(max_length=5, blank=True, null=True)
    tb_pf_remark = models.CharField(max_length=50, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_flex'
        unique_together = (('tb_pf_id_sf', 'tb_pf_tag_flex'),)


class TbPipeMain(models.Model):
    tb_pm_id = models.AutoField(primary_key=True)
    tb_pm_id_lp = models.ForeignKey(TbListPipe, models.DO_NOTHING, db_column='tb_pm_id_lp', blank=True, null=True)
    tb_pm_id_os = models.IntegerField()
    tb_pm_area = models.CharField(max_length=4)
    tb_pm_fluid = models.CharField(max_length=3)
    tb_pm_sequential = models.CharField(max_length=4)
    tb_pm_type = models.CharField(max_length=1, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_main'
        unique_together = (('tb_pm_area', 'tb_pm_fluid', 'tb_pm_sequential', 'tb_pm_type', 'tb_pm_id_os'),)


class TbPipePart(models.Model):
    tb_pp_id = models.AutoField(primary_key=True)
    tb_pp_id_pm = models.ForeignKey(TbPipeMain, models.DO_NOTHING, db_column='tb_pp_id_pm')
    tb_pp_status = models.IntegerField()
    tb_pp_ref = models.CharField(max_length=40)
    tb_pp_diameter = models.CharField(max_length=5)
    tb_pp_spec = models.CharField(max_length=10)
    tb_pp_suffix = models.CharField(max_length=10, blank=True, null=True)
    tb_pp_doc_numb = models.CharField(max_length=40, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_part'
        unique_together = (('tb_pp_id_pm', 'tb_pp_diameter', 'tb_pp_spec', 'tb_pp_suffix'),)


class TbPipePartTime(models.Model):
    tb_ppt_id = models.AutoField(primary_key=True)
    tb_ppt_id_pp = models.ForeignKey(TbPipePart, models.DO_NOTHING, db_column='tb_ppt_id_pp')
    tb_ppt_id_st = models.ForeignKey('TbStatus', models.DO_NOTHING, db_column='tb_ppt_id_st')
    tb_ppt_time_update = models.DateTimeField()
    tb_ppt_id_cg = models.IntegerField(blank=True, null=True)
    tb_ppt_altern_name = models.CharField(max_length=100, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_pipe_part_time'
        unique_together = (('tb_ppt_id_pp', 'tb_ppt_time_update'),)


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


class TbStatus(models.Model):
    tb_st_id = models.AutoField(primary_key=True)
    tb_st_discipline = models.CharField(max_length=50)
    tb_st_work_status = models.CharField(max_length=100)
    tb_st_description = models.CharField(max_length=1024)
    tb_st_percentual_advance = models.CharField(max_length=5)
    tb_st_type_of_ctrl = models.IntegerField()
    tb_st_weitgh = models.FloatField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_status'
        unique_together = (('tb_st_type_of_ctrl', 'tb_st_discipline', 'tb_st_work_status'),)


class TbSystemFlex(models.Model):
    tb_sf_id = models.AutoField(primary_key=True)
    tb_sf_name = models.CharField(max_length=10)
    tb_sf_id_os = models.IntegerField()
    tb_sf_rev = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_system_flex'
        unique_together = (('tb_sf_name', 'tb_sf_id_os', 'tb_sf_rev'),)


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
        unique_together = (('tb_sft_id_st', 'tb_sft_id_sf', 'tb_sft_time_update'),)


class TbTool(models.Model):
    tb_tool_id = models.AutoField(primary_key=True)
    tb_tool_name = models.CharField(unique=True, max_length=100)
    tb_tool_desc = models.CharField(max_length=500)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_tool'


class TbToolAccess(models.Model):
    tb_to_ac_id = models.AutoField(primary_key=True)
    tb_to_ac_id_cg = models.IntegerField()
    tb_to_ac_id_tool = models.ForeignKey(TbTool, models.DO_NOTHING, db_column='tb_to_ac_id_tool')
    tb_to_ac_id_acc = models.ForeignKey(TbAcess, models.DO_NOTHING, db_column='tb_to_ac_id_acc')
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_tool_access'
        unique_together = (('tb_to_ac_id_cg', 'tb_to_ac_id_tool'),)


class TbTypeOfCtrl(models.Model):
    tb_toc_id = models.AutoField(primary_key=True)
    tb_toc_id_os = models.IntegerField()
    tb_toc_tub = models.IntegerField()
    tb_toc_flex = models.IntegerField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_type_of_ctrl'
        unique_together = (('tb_toc_id_os', 'tb_toc_tub', 'tb_toc_flex'),)


class TbVaoLira(models.Model):
    tb_vl_id = models.AutoField(primary_key=True)
    tb_vl_norma_dimensional = models.TextField(blank=True, null=True)
    tb_vl_material = models.TextField(blank=True, null=True)
    tb_vl_temperatura = models.FloatField(blank=True, null=True)
    tb_vl_densidade_fluido = models.FloatField(blank=True, null=True)
    tb_vl_nps = models.TextField(blank=True, null=True)
    tb_vl_dn = models.FloatField(blank=True, null=True)
    tb_vl_od = models.FloatField(blank=True, null=True)
    tb_vl_sch = models.TextField(blank=True, null=True)
    tb_vl_wall = models.FloatField(blank=True, null=True)
    tb_vl_wpe = models.FloatField(blank=True, null=True)
    tb_vl_espessura = models.FloatField(blank=True, null=True)
    tb_vl_area_vazia = models.FloatField(blank=True, null=True)
    tb_vl_area_metal = models.FloatField(blank=True, null=True)
    tb_vl_momento_de_inercia = models.FloatField(blank=True, null=True)
    tb_vl_momento_resistente = models.FloatField(blank=True, null=True)
    tb_vl_densidade = models.FloatField(blank=True, null=True)
    tb_vl_modulo_elasticidade = models.FloatField(blank=True, null=True)
    tb_vl_tensao_admissivel_basica = models.FloatField(blank=True, null=True)
    tb_vl_coeficiente_seguranca = models.FloatField(blank=True, null=True)
    tb_vl_tensao_admissivel_vao = models.FloatField(blank=True, null=True)
    tb_vl_area_secao_isolamento = models.FloatField(blank=True, null=True)
    tb_vl_peso_fluido = models.FloatField(blank=True, null=True)
    tb_vl_peso_tubo = models.FloatField(blank=True, null=True)
    tb_vl_peso_isolamento = models.FloatField(blank=True, null=True)
    tb_vl_peso_total_com_isolamento = models.FloatField(blank=True, null=True)
    tb_vl_od_wall = models.FloatField(blank=True, null=True)
    tb_vl_vao_maximo_criterio_de_tensao = models.FloatField(blank=True, null=True)
    tb_vl_vao_maximo_criterio_de_flecha = models.FloatField(blank=True, null=True)
    tb_vl_lcpeng = models.FloatField(blank=True, null=True)
    tb_vl_petrobras_n_57_silva_telles = models.FloatField(blank=True, null=True)
    tb_vl_jose_luiz_franca_filho = models.FloatField(blank=True, null=True)
    tb_vl_viga_apoiada = models.FloatField(blank=True, null=True)
    tb_vl_viga_ancorada = models.FloatField(blank=True, null=True)
    tb_vl_vao_maximo = models.FloatField(blank=True, null=True)
    tb_vl_flecha_meio_vao = models.FloatField(blank=True, null=True)
    tb_vl_carga_em_cada_apoio = models.FloatField(blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_vao_lira'


class TbWorkSystemFlex(models.Model):
    tb_wsf_id = models.AutoField(primary_key=True)
    tb_wsf_id_sf = models.OneToOneField(TbSystemFlex, models.DO_NOTHING, db_column='tb_wsf_id_sf')
    tb_wsf_conn_sf = models.CharField(max_length=10, blank=True, null=True)
    tb_wsf_total_lines = models.IntegerField(blank=True, null=True)
    tb_wsf_calc_lines = models.IntegerField(blank=True, null=True)
    tb_wsf_project = models.CharField(max_length=15, blank=True, null=True)
    tb_wsf_resp_analyze = models.CharField(max_length=15, blank=True, null=True)
    tb_wsf_observ = models.TextField(blank=True, null=True)
    tb_wsf_rework = models.CharField(max_length=50, blank=True, null=True)
    tb_wsf_hyd = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_sus = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_exp = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_freq_1 = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_ope = models.CharField(max_length=5, blank=True, null=True)
    tb_wsf_notes = models.TextField(blank=True, null=True)
    tb_wsf_link = models.CharField(max_length=1024, blank=True, null=True)
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_work_system_flex'


class TbWorkload(models.Model):
    tb_wl_id = models.AutoField(primary_key=True)
    tb_wl_id_os = models.IntegerField()
    tb_wl_id_cg = models.IntegerField()
    tb_wl_id_per = models.ForeignKey(TbPeriod, models.DO_NOTHING, db_column='tb_wl_id_per')
    tb_wl_percent = models.FloatField()
    objects: models.Manager()
    class Meta:
        app_label = 'a1hub'
        managed = False
        db_table = 'tb_workload'
        unique_together = (('tb_wl_id_os', 'tb_wl_id_cg', 'tb_wl_id_per', 'tb_wl_percent'),)
