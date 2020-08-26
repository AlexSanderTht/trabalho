# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse
from django.shortcuts import render
import os
from django.core.files.storage import FileSystemStorage
from ldap3 import Server, Connection
from django_celery_results.models import TaskResult

from .task_test import go_to_sleep
from .a1ferramentas_a1robodoc import check_files
from .a1ferramentas_a1mat_listas import lst_pri, lst_sec, mat_sec, lst_iso, mat_lst
from .a1ferramentas_a1rev import create_path, rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path
from .a1ferramentas_a1tip import tip


def upload(path, return_path):
    """
    Realiza o upload dos arquivos para a pasta temporária.

    Parameters
    ----------
    path: list
        Lista com django files.
    return_path : bool
        Caso verdadeiro retorna o caminho da pasta temporária,
        caso falso retorna a lista de arquivos

    Returns
    -------
    tmp : str
        Caminho da pasta temporária.
    list_dir = list
        Retorna uma lista de caminhos.

    """
    if not path:
        return None
    elif type(path) != list:
        path = [path]
    #Cria a pasta temporária.
    tmp = create_path()
    fs = FileSystemStorage(location=tmp)
    #Salva os arquivos localmente.
    list_dir = []
    for file in path:
        fs.save(file.name, file)
        list_dir.append(os.path.join(tmp, file.name))
    if return_path:
        return tmp
    else:
        return list_dir


def verify_user(requests):
    username = requests.session.get('username')
    password = requests.session.get('password')
    server = Server('DC00.ad.a1.ind.br', 389)
    conn = Connection(server, f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', password)
    if not conn.bind():
        conn.unbind()
        return False
    else:
        #user:a1ferramentas
        conn = Connection(server, 'CN=A1 Ferramentas,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Jo2e5jhnzbgMzKSzN4rw')
        conn.bind()
        conn.search(f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', '(objectClass=*)', attributes='primaryGroupID')
        entries = conn.entries[0].entry_attributes_as_dict
        groups = entries['primaryGroupID'][0]
        conn.unbind()
        return groups


def bar(requests):
    task = go_to_sleep.delay(5, 5)
    return render(requests, 'task_test.html', {'task_id': task.task_id})


def download(requests):
    if requests.method == 'GET':
        task_id = requests.session.get('task_id')
        if task_id:
            file = os.path.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
            del requests.session['task_id']
            if os.path.isfile(file):
                report = open(file, 'rb')
                return FileResponse(report, content_type='application/zip')
            elif file == 'Done':
                return HttpResponse('Done')
    return HttpResponse('A server error occurred. Please contact the administrator')


#Só acessa elementos com o atributo name.
def home(requests):
    #grupo sea 22015
    if requests.method == 'POST':
        requests.session['username'] = requests.POST.get('username')
        requests.session['password'] = requests.POST.get('password')
        if verify_user(requests) != None:
            return render(requests, 'index.html')
    return render(requests, 'login.html')


def manual(requests):
    file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'weba1', 'templates', 'manual a1ferramentas.pdf')
    return FileResponse(open(file, 'rb'), content_type='application/pdf')


def robodoc(requests):
    #Verifica o usuário
    groups = verify_user(requests)
    if groups in (22015, ):
        #Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'), True)
            tipo_item = int(requests.POST.get('tipo_item'))
            ambiente = requests.POST.get('ambiente')
            task = check_files.delay(tipo_item, ambiente, path)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id' : task.task_id})
        return render(requests, 'robodoc.html')
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1mat_list(requests):
    groups = verify_user(requests)
    if groups in (22015, ):
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'), False)
            template = upload(requests.FILES.get('file1'), False)[0]
            options = requests.POST.get('options')
            rev = int(requests.POST.get('revision'))
            eng = requests.POST.get('english')
            if options == 'lst_pri':
                task = lst_pri.delay(path, template, rev, eng=eng)
            elif options == 'mat_sec':
                task = mat_sec.delay(path, template, rev, eng=eng)
            elif options == 'lst_sec':
                task = lst_sec.delay(path, template, rev, eng=eng)
            elif options == 'lst_iso':
                task = lst_iso.delay(path[0], template, rev, eng=eng)
            elif options == 'mat_lst':
                task = mat_lst.delay(path, template, rev, eng=eng)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'a1mat_list.html')
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1rev(requests):
    groups = verify_user(requests)
    if groups in (22015, ):
        if requests.method == 'POST':
            arq1 = upload(requests.FILES.get('file1'), False)[0]
            arq2 = upload(requests.FILES.get('file2'), False)[0]
            key1 = requests.POST.get('key1')
            key2 = requests.POST.get('key2')
            tipo_lista = requests.POST.get('options')
            seq = requests.POST.get('sequence')
            task = rev_xlsx.delay(arq1, arq2, key1, key2, tipo_lista=tipo_lista, seq=seq)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'A1Rev.html')
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1revpdf(requests):
    groups = verify_user(requests)
    if groups in (22015, ):
        if requests.method == 'POST':
            path1 = upload(requests.FILES.get('path1'), True)
            path2 = upload(requests.FILES.get('path2'), True)
            task = compare_path.delay(path1, path2)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'A1RevPDF.html')
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1tip(requests):
    groups = verify_user(requests)
    if groups in (22015,):
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'), True)
            template = upload(requests.FILES.get('file'), False)[0]
            rev = int(requests.POST.get('options'))
            ext1 = requests.POST.get('ext1')
            ext2 = requests.POST.get('ext2')
            task = tip.delay(path, rev, ext1=ext1, ext2=ext2, template=template)
            requests.session['task_id'] = task.task_id
            return render(requests, 'bar.html', {'task_id': task.task_id})
        return render(requests, 'A1Tip.html')
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')