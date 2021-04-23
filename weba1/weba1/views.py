# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from os import path as ospath
from django.views import View
from django.shortcuts import render, redirect
from django.http import HttpResponse, FileResponse, JsonResponse
from django_celery_results.models import TaskResult

from a1hub.task_test import go_to_sleep
from .utils import login, verify_user
from tubulacao.utils import Tubulacao
from flexibilidade.utils import PigFlex
from tubulacao.utils import Tubulacao
from flexibilidade.utils import Flexibilidade
from a1hub.class_a1hub.class_lmt import Lmt
from a1hub.utils import intranet_to_hub_cg, intranet_to_hub_os
from flexibilidade.utils import Flexibilidade, PendFlex

def bar(requests):
    task = go_to_sleep.delay(5,2)
    requests.session['task_id'] = task.task_id
    return render(requests, 'bar.html', {'task_id': task.task_id})


def render_task(requests):
    #POST com ajax o render não funciona, tem q utilizar window.location.href = '/render_task/' dentro do javascript.
    task_id = requests.session.get('task_id')
    if task_id:
        return render(requests, 'bar.html', {'task_id': task_id})
    return HttpResponse('Nenhuma tarefa na sessão.')


class DownLoad(View):
    @verify_user()
    def get(self, request):
        task_id = request.session.get('task_id')
        #Ao final do progresso fornece o arquivo para download.
        file = ospath.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
        del request.session['task_id']
        if ospath.isfile(file):
            report = open(file, 'rb')
            return FileResponse(report, content_type='application/zip')
        return HttpResponse('Sem arquivos para download.')


class Home(View):
    @login
    def post(self, request):
        return redirect('/app')

    def get(self, request):
        if request.session.get('user_info'):
            del request.session['user_info']
        return render(request, 'login.html')


class AppPage(View):
    @verify_user()
    def get(self, request):
        return render(request, 'index.html')


class Manual(View):
    @verify_user()
    def get(self, request):
        file = ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))), 'static',
                            'A1-001-MUT-004 Manual A1 Ferramentas.pdf')
        return FileResponse(open(file, 'rb'), content_type='application/pdf')


class Test(View):

    def get(self, request):
        #flex = Flexibilidade(2121)
        #intranet_to_hub_os()
        #intranet_to_hub_os()
        #t = Tubulacao(2121)
        #t.import_list(r"C:\e\importacao\\")
        #t.import_reports(r"\\carvalho\eng\SEA\Reports\OS-2121")

        #p = PigFlex(r'C:\e\flex\A1_OS2121_flexibilidade_R2.xlsm', 2121)
        #p.import_sys_flex()
        #p.insert_pipe_flex()
        #list = flex.get_list_status()

        flex = Flexibilidade(2121)
        #df = flex.get_dataframe()
        #pf = PendFlex(2121)
        #req_flex = (2, 'C:\\teste', 'C:\\teste', 'testes', 'TUBULAÇÃO', 'doglas.anjos')
        #pf.request_flex_request(req_flex)

        #solv_flex = (561, 'Teste finalizado', 'ACEITO', 'marcelo.filho')
        #pf.solver_flex(solv_flex)
        #df = pf.list_pend_flex_to_person('marcelo.filho')
        df = flex.get_list_pipe()
        #req_flex = (560, 'doglas.anjos')
        #pf.request_flex_final(req_flex)
        #l = Lmt(r'C:\e\LMT\LMT-30-11-2020.xlsx', 2121)
        #l.import_lmt()
        return render(request, 'test.html')

    def post(self, request):
        return JsonResponse({'test': 'abc'})
