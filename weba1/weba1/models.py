from django.db import models
from django.utils import timezone
from os import path as ospath
import csv
import pytz
from django_celery_results.models import TaskResult
from pandas import ExcelFile

from .a1ferramentas_a1rev import create_path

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
    report_ratio_ok = models.FloatField(null=True)
    report_ratio_error = models.FloatField(null=True)
    report_ratio_fail = models.FloatField(null=True)
    report_environment = models.CharField(max_length=30)

class TbDocuments(models.Model):
    report_id = models.ForeignKey(TbReports, on_delete=models.CASCADE)
    document_ext = models.CharField(max_length=5)
    document_name = models.CharField(max_length=25)
    document_file = models.CharField(max_length=250)
    document_os = models.IntegerField()
    document_status = models.CharField(max_length=15)
    document_reason = models.CharField(max_length=50)
    document_time = models.DateTimeField()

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

def new_report(name, version, environment):
    time = timezone.localtime(timezone.now())
    date = time.date()
    #Verifica se a ferramenta já foi criada se não cria a ferramenta.
    query = TbTools.objects.filter(tool_name=name, tool_version=version)
    if not query:
        query = TbTools(tool_name=name, tool_version=version)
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
    query = TbReports(report_time=time, report_environment=environment,
                      register_id=register_id)
    query.save()
    report_id = query.id
    return report_id


def new_document(report_id, ext, doc_name, file, os, status, reason, text_error):
    #Cria o documento.
    report_query = TbReports.objects.get(id=report_id)
    time = timezone.localtime(timezone.now())
    query = TbDocuments(document_ext = ext, document_name = doc_name,
                        document_file = file, document_os = os,
                        document_status = status, document_reason = reason,
                        document_time=time, report_id = report_query)
    query.save()
    document_id = query
    #Cria os erros
    for x in text_error:
        query = TbErrors(error_desc=text_error[x][0], error_expected_value=text_error[x][1],
                         error_item = x, document_id=document_id)
        query.save()
    return

def update_report(report_id, ok, error=0, fail=0):
    #Busca as informações cadastradas
    query = TbReports.objects.get(id=report_id)
    if not query:
        raise Exception('O Report ainda não foi criado')
    #Atualiza o report
    time = timezone.localtime(timezone.now())
    duration = time - query.report_time
    query.report_duration = duration
    query.report_ratio_ok = ok
    query.report_ratio_error = error
    query.report_ratio_fail = fail
    query.save()
    return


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


def get_tool_db(tool_name):
    base_dir = create_path()
    file = ospath.join(base_dir, 'data.csv')
    query = TbErrors.objects.all()
    if query:
        with open(file, 'w', newline='') as csvfile:
            spam = csv.writer(csvfile)
            spam.writerow(['tool_version',
                           'document_name',
                           'document_time',
                           'document_status',
                           'document_ext',
                           'error_desc',
                           'error_item'])
            for row_error in query:
                row_document = row_error.document_id
                row_report = row_document.report_id
                row_register = row_report.register_id
                row_tool = row_register.tool_id
                if row_tool.tool_name == tool_name:
                    spam.writerow([row_tool.tool_version,
                                   row_document.document_name,
                                   row_document.document_time,
                                   row_document.document_status,
                                   row_document.document_ext,
                                   row_error.error_desc,
                                   row_error.error_item])
        return file
    return None

def update_task_worker(task_id, user='default'):
    if task_id:
        query = TaskResult.objects.get(task_id=task_id)
        if query:
            query.worker = user
            query.save()
            return True
    return False

def cons_tipos():
    return TbTipoItem.objects.all()

def list_doc_cons(tb,item):
    if tb == 'tipo': #Se for consulta de tipo_item, retorna a correspondência
        return TbTipoItem.objects.get(desc = item)
    elif tb == 'disp':
        return TbDisciplina.objects.get(disciplina_en = item)
    elif tb == 'fin':
        return TbFinalidades.objects.get(andritz = item)
    elif tb == 'key':
        return TbChaves.objects.all()
    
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
    
    ldocs = ExcelFile('P:/APL/SEA/a1_list_doc.xlsx')
    disp = ldocs.parse(sheet_name=1)
    tipos = ldocs.parse(sheet_name=2)
    fin = ldocs.parse(sheet_name=3)
    chaves = ldocs.parse(sheet_name=6)

    for d in disp.iterrows():
        update_disp(d[1][0],d[1][1],d[1][2])
        print(d[1][0],d[1][1],d[1][2])
        
    for tipo in tipos.iterrows():
        update_tipo(tipo[1][0],tipo[1][1])
        print(tipo[1][0],tipo[1][1])

    for f in fin.iterrows():
        update_fin(f[1][0],f[1][1])
        print(f[1][0],f[1][1])

    for key in chaves.iterrows():
        update_key(key[1][0],key[1][1])
        print(key[1][0],key[1][1])