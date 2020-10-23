from django.db import models
from celery import shared_task, Task
from celery._state import _task_stack
from celery_progress.backend import ProgressRecorder
from django.utils import timezone
from os import path as ospath
from time import sleep
import csv
import pytz
from django_celery_results.models import TaskResult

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
    task_id = models.ForeignKey(TaskResult, on_delete=models.CASCADE)
    report_user = models.CharField(max_length=15)
    report_desc = models.CharField(max_length=20)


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


def new_report(tool_name, version, environment, task_id, user_name, desc):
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


class ProgressTask(Task):
    def __call__(self, *args, **kwargs):
        """In celery task this function call the run method, here you can
        set some environment variable before the run of the task"""
        #Variavéis de ambiente.
        self.total = kwargs.get('total')
        self.sleep_duration = kwargs.get('duration')
        self.progress = ProgressRecorder(self)
        #Variáveis do celery.
        _task_stack.push(self)
        self.push_request(args=args, kwargs=kwargs)
        try:
            return self.run(*args, **kwargs)
        finally:
            self.pop_request()
            _task_stack.pop()

    def start_task(self):
        if not self.request.called_directly:
            self.progress.set_progress(0, 1, 'iniciando a tarefa...')
            task_id = self.request.id
            query = TaskResult.objects.get(task_id=task_id)
            if query:
                self.progress.set_progress(1, 1, 'Tarefa iniciada.')
            else:
                self.progress.set_progress(1, 1, 'Falha ao iniciar a tarefa.')
                raise Exception('O id da tarefa não foi encontrado no banco de dados.')
        else:
            print(1, 1, 'A tarefa não foi criada, o progresso será exibido no console.')


    def new_progress(self, total, sleep_duration=None):
        self.total = total
        self.sleep_duration = sleep_duration

    def update_progress(self, current, description=''):
        current = min(current, self.total)
        if not self.request.called_directly:
            self.progress.set_progress(current, self.total, description)
        else:
            print(current, self.total, description)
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