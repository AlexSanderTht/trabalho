# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
import encodings.ascii
from os import path as ospathex
from django.views import View
from django.shortcuts import render, redirect
from django.http import HttpResponse, FileResponse, JsonResponse
from django_celery_results.models import TaskResult
from a1hub.task_test import go_to_sleep
from .utils import login, verify_user
from django.template import RequestContext
from calc_cabos.utils import fill_excel_calc_br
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

class Test(View):
    #@verify_user()
    def get(self, request):
        kwargs = {
            'os': '-',
            'area': '-',
            'maneira_instalar': '-',
            'sistema': '-',
            'cabo': '-',
            'num_condutores': '-',
            'secao_nominal': '-',
            'secao_minima': '-',
            'temperatura_ambiente': '-',
            'verif_sobrecarga': '-',
            'comp_circuito': '-',
            'queda_tensao_max': '-',
            'queda_partida': '-',
            'tensao_fase': '-',
            'fator_correcao': '-',
            'corrente_presumida': '-',
            'qtd_motores_iguais': '-',
            'corrente_nominal': '-',
            'fator_potencia_regime': '-',
            'considera_partida': '-',
            'potencia_cv': '-',
            'corrente_partida': '-',
            'fator_potencia_partida': '-',
            'corrente_circuito_regime': '-',
            'fator_potencia_circuito_regime': '-',
            'corrente_circuito_partida': '-',
            'fator_potencia_circuito_partida': '-',
            'secao_nomi_condutores': '-',
            'criterio_dimensionamento': '-',
            'capacidade_conducao_corrente': '-',
            'fator_correcao_agrupamento': '-',
            'corrente_presumida_cc': '-',
            'fator_correcao_temperatura': '-',
            'resistencia_ca': '-',
            'reatancia_indutiva': '-',
            'queda_tensao_efetiva': '-',
            'queda_tensao_partida': '-',
            'ikmin': '-',
            'secao_curto_circuito': '-',
            'secao_neutro': '-',
            'secao_protecao': '-',
            'contem_motor': '-',
        }
        fill_excel_calc_br(tem_motor=True, **kwargs)
        return render(request, 'test.html')

    def post(self, request):
        task = go_to_sleep.delay(5, 2)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})
