# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from os import path as ospath
from django.views import View
from django.shortcuts import render, redirect
from django.http import HttpResponse, FileResponse, JsonResponse
from django.core.files.storage import FileSystemStorage
from ldap3 import Server, Connection
from pyodbc import connect
from django_celery_results.models import TaskResult
from pandas import DataFrame

from a1hub.utils import create_path
from a1hub.task_test import go_to_sleep


def upload(path):
    """
    Realiza o upload dos arquivos para a pasta temporária.

    Parameters
    ----------
    path: list
        Lista com django files.

    Returns
    -------
    tmp : str
        Caminho da pasta temporária, ou caminho do arquivo se só existir 1.

    """
    if not path:
        return None
    elif type(path) != list:
        path = [path]
    if len(path) == 1:
        is_file = True
    else:
        is_file = False
    #Cria a pasta temporária.
    tmp = create_path()
    fs = FileSystemStorage(location=tmp)
    #Salva os arquivos localmente.
    for file in path:
        fs.save(file.name, file)
        if is_file:
            tmp = ospath.join(tmp, file.name)
    return tmp


def verify_user(requests):
    #(fulano.tal, Fulano de Tal, geral)
    username = requests.session.get('username')
    password = requests.session.get('password')
    if username and password:
        server = Server('ad.a1.ind.br', 3268)
        conn = Connection(server, f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', password)
        if not conn.bind():
            conn.unbind()
            return None
        else:
            #user:a1ferramentas
            conn = Connection(server, 'CN=A1 Ferramentas,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Jo2e5jhnzbgMzKSzN4rw')
            conn.bind()
            #Verifica qual o grupo do usuário.
            for group in ('sea', 'doc', 'geral'):
                if conn.search(
                    search_base='DC=ad,DC=a1,DC=ind,DC=br',
                    search_filter=f'(&(objectClass=user)(cn={username})(memberOf=CN={group},CN=Users,DC=ad,DC=a1,DC=ind,DC=br))',
                    attributes=['cn', 'displayName', 'memberOf']
                ):
                    break
            #Obtém as informações da pessoa.
            conn.search(f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', '(objectClass=*)',
                        attributes=['cn', 'displayName', 'memberOf','initials','uidNumber'])
            dict_ldap = conn.entries[0].entry_attributes_as_dict
            user_info = (username, dict_ldap['displayName'][0], group,dict_ldap['initials'][0],dict_ldap['uidNumber'][0])
            conn.unbind()
            return user_info
    return ''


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


def download(requests):
    # Verifica o usuário
    user_info = verify_user(requests)
    if user_info:
        context = requests.session.get('context')
        if context:
            task_id = context.get('task_id')
        else:
            task_id = None
        url = requests.path.split('/')[2]
        if requests.method == 'POST' and task_id:
            #Ao final do progresso fornece o arquivo para download.
            file = ospath.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
            del requests.session['context']
            if ospath.isfile(file):
                report = open(file, 'rb')
                return FileResponse(report, content_type='application/zip')
        if not context:
            #Redireciona para a o próprio aplicativo.
            return redirect(f'/app/{url}')
        else:
            #Renderiza a barra de progresso.
            return render(requests, f'{url}.html', context)
    return HttpResponse('Sem permissão para utilizar essa ferramenta')

class DownLoad(View):
    def get(self, request):
        # Verifica o usuário
        user_info = verify_user(request)
        if user_info:
            task_id = request.session.get('task_id')
            #Ao final do progresso fornece o arquivo para download.
            file = ospath.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
            del request.session['task_id']
            if ospath.isfile(file):
                report = open(file, 'rb')
                return FileResponse(report, content_type='application/zip')
            return HttpResponse('Sem arquivos para download.')
        return HttpResponse('Sem permissão para utilizar essa ferramenta.')

#Só acessa elementos com o atributo name.
def home(requests):
    if requests.method == 'POST':
        requests.session['username'] = requests.POST.get('username')
        requests.session['password'] = requests.POST.get('password')
        user_info = verify_user(requests)
        if user_info:
            return redirect('/app')
    else:
        if requests.session.get('username'):
            del requests.session['username']
        if requests.session.get('password'):
            del requests.session['password']
    return render(requests, 'login.html')

def app(requests):
    user_info = verify_user(requests)
    if user_info:
        return render(requests, 'index.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def manual(requests):
    user_info = verify_user(requests)
    if user_info:
        file = ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))), 'static',
                            'A1-001-MUT-004 Manual A1 Ferramentas.pdf')
        return FileResponse(open(file, 'rb'), content_type='application/pdf')
    return HttpResponse('Sem permissão para utilizar essa ferramenta ')
