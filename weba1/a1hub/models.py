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
    report_path = models.CharField(max_length=250,default="C:/Temp", editable=True) #Armazena o caminho completo para a pasta dos relatórios
    task_id = models.ForeignKey(TaskResult, on_delete=models.CASCADE)
    report_user = models.CharField(max_length=50)
    report_desc = models.CharField(max_length=20)
    
    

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


def ld_path(doc, rev):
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



