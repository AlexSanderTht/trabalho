# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
import os

import encodings.ascii
from os import path as ospathex

import openpyxl
from django.views import View
from django.shortcuts import render, redirect
from django.http import HttpResponse, FileResponse, JsonResponse
from django_celery_results.models import TaskResult
from a1hub.task_test import go_to_sleep
from a1hub.models import TbHistoricTask
from .utils import login, verify_user
from django.template import RequestContext
from eletrica.tipicos import percorre_dwg, create_excel_sheets_separated
from a1hub.utils import save_task_user_id
from os import path as ospath


def handler_400(request, exception=None):
    return render(request, '400.html', status=400)


def handler_403(request, exception=None):
    return render(request, '403.html', status=403)


def handler_404(request, exception=None):
    return render(request, '404.html', status=404)


def handler_500(request, exception=None):
    return render(request, '500.html', status=500)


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

from eletrica.rev_lista_cabos import create_ponto_consolidado_lista_cabos, export_lista_cabos_rev, select_last_rev_lista_cabos
from eletrica.models import TbOsProjeto, TbArea
class Test(View):
    #@verify_user()
    def get(self, request):

        #create_ponto_consolidado_lista_cabos('2252', '4011', debug=True)
        #export_lista_cabos_rev('2252', '4011', '', debug=True)
        ob_os = TbOsProjeto.objects.get(tb_os_p_num='2252')
        ob_area = TbArea.objects.get(tb_area_id_os_p=ob_os, tb_area_nome='4011')
        print(select_last_rev_lista_cabos(ob_os, ob_area))
        return render(request, 'test.html')


    def post(self, request):
        task = save_task_user_id(go_to_sleep.delay(5, 2))
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})