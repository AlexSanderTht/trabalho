# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
import encodings.ascii
from os import path as ospath
from django.views import View
from django.shortcuts import render, redirect
from django.http import HttpResponse, FileResponse, JsonResponse
from django_celery_results.models import TaskResult

from a1hub.task_test import go_to_sleep
from .utils import login, verify_user

from flexibilidade.utils import Flexibilidade, PendFlex
from a1hub.utils import get_unique_tool_access
from geral.aniv import main

from eletrica.utils import import_cargas, export_plan
from eletrica.models import TbOsProjeto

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

#from a1hub.log import env_logs
from engenharia.a1ferramentas_a1mat_listas import cad_new_code
class Test(View):
    #@verify_user()
    def get(self, request):
        cad_new_code(r'P:\TRANSF\dqa\new_codes.txt')

        os = TbOsProjeto.objects.filter(tb_os_p_num=2123)
        if os:
            os = os[0]
            export_plan(os)
        import_cargas('C:\\DESENVOLVIMENTOS\\Temp\\tmpu_1bi823\\import_carga.xlsx', 2123, debug_function=True)

        return render(request, 'test.html')

    def post(self, request):
        task = go_to_sleep.delay(5, 2)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})
