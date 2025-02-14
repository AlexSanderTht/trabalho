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
from engenharia.utils import exec_pdms_pnc
from os import path as ospath
from asgiref.sync import sync_to_async
from a1hub.models import TbHistoricTask, TbPerson
from django_celery_results.models import TaskResult
import logging
import json
import aioredis
import redis
from django.core.cache import cache

logger = logging.getLogger("channels")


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

class MyTest(View):

    @verify_user()

    def get(self, request):
        my_card_list = [
            {'card_number': 1, 'content': 'Conteúdo do Card 1'},
            {'card_number': 2, 'content': 'Conteúdo do Card 2'},
            {'card_number': 3, 'content': 'Conteúdo do Card 3'},
            {'card_number': 4, 'content': 'Conteúdo do Card 4'},
        ]

        return render(request, 'myTest.html', {'my_card_list': my_card_list})


class Manual(View):
    @verify_user()
    def get(self, request):
        file = ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))), 'static',
                            'A1-001-MUT-004 Manual A1 Ferramentas.pdf')
        return FileResponse(open(file, 'rb'), content_type='application/pdf')

from geral.utils import bring_matcode_desc
class Test(View):
    #@verify_user()
    def get(self, request):
        bring_matcode_desc('TTUN4S2EC0B')
        return render(request, 'test.html')


    def post(self, request):
        task = save_task_user_id(go_to_sleep.delay(5, 2))
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


def check_session_active(request):
    last_login = request.session.get('last_login', None)
    if last_login:
        is_authenticated = True
    else:
        is_authenticated = False
    return JsonResponse({'session_active': is_authenticated})


# def get_redis_connection():
#     try:
#         redis_conn = aioredis.from_url("redis://localhost:6379/0")
#         return redis_conn
#     except Exception as e:
#         logger.error("Error connecting to Redis: %s", e, exc_info=True)
#         return None


class TaskListView(View):
    def get(self, request, person_id):
        try:
            # Fetch task results asynchronously
            task_results = get_task_result(person_id) #get_task_result(person_id)
            return JsonResponse({'tasks': task_results})
        except Exception as e:
            logger.error("Error in TaskListConsumer receive: %s", e, exc_info=True)


class TaskResultView(View):
    def post(self, request):
        try:
            data = json.loads(request.body)
            task_ids = data.get("task_ids", [])
            task_updates = get_task_updates(task_ids)
            qtd_tasks = count_waiting_tasks() #await sync_to_async(count_waiting_tasks)('files_using_dwg')
            # qtd_tasks += count_waiting_tasks('default')
            return JsonResponse({"tasks": task_updates, 'qtd_tasks': qtd_tasks})
        except Exception as e:
            logger.error("Error in TaskResultView: %s", e, exc_info=True)
            return JsonResponse({'error': 'Failed to retrieve task updates'}, status=500)


def get_task_result(person_id):
    max_len_tasks = 15
    cache_key = f"task_result_{person_id}"
    cached_result = cache.get(cache_key)
    if cached_result is not None:
        return cached_result
    if int(person_id) == 0:
        # Return a limited number of tasks for all users
        all_tasks_person = TbHistoricTask.objects.all().order_by('-tb_hist_task_id')
        all_tasks_person_aux = all_tasks_person[:max_len_tasks]
        dicts_ids_person = {f'{obj_hist_task.tb_hist_task_id_task}': f'{TbPerson.objects.get(pk=obj_hist_task.tb_hist_task_id_person).tb_per_id_ldap}' for obj_hist_task in all_tasks_person_aux}
        list_id_tasks = [task.tb_hist_task_id_task for task in all_tasks_person_aux]
        list_tasks_all = [{'status': task.status, 'result': task.task_id, 'name': task.task_name, 'date_c': task.date_created.strftime('%d-%m-%Y %H:%M:%S'), 'per_name': dicts_ids_person[task.task_id]} for task in TaskResult.objects.filter(task_id__in=list_id_tasks)]
        cache.set(cache_key, list_tasks_all, timeout=15)  # Cache for 10 seconds
        return list_tasks_all
    else:
        # Get tasks specific to a person
        person_obj = TbPerson.objects.get(tb_per_id=person_id)
        all_tasks_person = TbHistoricTask.objects.filter(tb_hist_task_id_person=person_obj.pk)
        filtered_obj_tasks = [(TaskResult.objects.filter(task_id=i.tb_hist_task_id_task)[0], i.tb_hist_task_id_task) for i in all_tasks_person.order_by('-tb_hist_task_id')[:max_len_tasks] if TaskResult.objects.filter(task_id=i.tb_hist_task_id_task)]
        list_tasks_user = [{'status': task.status, 'result': task.task_id, 'name': task.task_name, 'date_c': task.date_created.strftime('%d-%m-%Y %H:%M:%S'), 'per_name': 'Você'} for task, per_name in filtered_obj_tasks[:max_len_tasks]]
        cache.set(cache_key, list_tasks_user, timeout=15)
        return list_tasks_user


def get_task_updates(task_ids):
    # Fetch task results from the database
    tasks = TaskResult.objects.filter(task_id__in=task_ids)
    return [
        {"id": task.task_id, "status": task.status, "progress": (json.loads(task.result).get("percent", 0) if '{' in task.result and '}' in task.result and 'percent' in task.result else 100)}
        for task in tasks if task.result
    ]


redis_pool = redis.ConnectionPool(host='localhost', port=6379, db=0)

def get_redis_connection():
    return redis.Redis(connection_pool=redis_pool)


def count_waiting_tasks():
    redis_conn = get_redis_connection()
    # redis_conn = get_redis_connection()
    if redis_conn:
        pipe = redis_conn.pipeline()
        for queue_name in ['files_using_dwg', 'default']:
            pipe.llen(queue_name)
        queue_lengths = pipe.execute()
        return sum(queue_lengths)
    else:
        return 0

