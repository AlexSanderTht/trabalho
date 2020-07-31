# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse, StreamingHttpResponse
from django.template import loader, RequestContext, Template
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from tempfile import NamedTemporaryFile
from time import sleep
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))+'\\weba1\\templates'
from django.core.files.storage import FileSystemStorage
from ldap3 import Server, Connection

from a1ferramentas_a1robodoc import check_files
from a1ferramentas_a1mat_listas import lst_pri, lst_sec, mat_sec, lst_iso
from a1ferramentas_a1rev import rev_xlsx, create_path
from task_test import go_to_sleep


def upload(path):
    """
    Realiza o upload dos arquivos para a pasta de media, ao final retorna uma lista com os caminhos dos arquivos.
    """
    if type(path) == str:
        path = [path]
    elif type(path) != list:
        raise Exception('Erro ao realizar upload.')
    elif not path:
        #Se lista vazia.
        return None
    while True:
        tmp = NamedTemporaryFile().name
        if os.path.basename(tmp) not in os.listdir(os.path.dirname(tmp)):
            break
    fs = FileSystemStorage(location=tmp)
    list_files = []
    for file in path:
        fs.save(file.name, file)
        list_files.append(os.path.join(tmp, file.name))
    return list_files


def update_bar(requests, temp, iterator):
    for x in iterator:
        x['bar_default_color'] = '#f58c32'
        yield temp.render(x, requests)
    x['bar_default_color'] = 'green'
    yield temp.render(x, requests)

def verify_user(requests):
    username = requests.session.get('username')
    password = requests.session.get('password')
    server = Server('araucaria.ad.a1.ind.br', 389)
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


#Só acessa elementos com o atributo name.
def home(requests):
    #grupo sea 22015
    if requests.method == 'POST':
        requests.session['username'] = requests.POST.get('username')
        requests.session['password'] = requests.POST.get('password')
        if verify_user(requests) != None:
            return render(requests, 'index.html')
    return render(requests, 'login.html')


def bar(requests):
    temp = loader.get_template('bar.html')
    if requests.method == 'POST':
        return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'),
                            content_type='application/pdf')
    return StreamingHttpResponse(update_bar(requests, temp,
                                            [{'percent':x} for x in range(0, 101)]))


def bar2(requests):

    if requests.method == 'POST':
        return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'),
                            content_type='application/pdf')
    task = go_to_sleep.delay(5)
    return render(requests, 'bar2.html', {'task_id' : task.task_id})


def manual(requests):
    return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'), content_type='application/pdf')


def robodoc(requests):
    #Verifica o usuário
    groups = verify_user(requests)
    groups = 22015
    if groups in [22015, 27769]:
        #Recebe o formulário em forma de um dicionário.
        temp = loader.get_template('robodoc.html')
        if requests.method == 'POST':
            del requests.session['render']
            path = upload(requests.FILES.getlist('path'))
            tipo_item = int(requests.POST.get('tipo_item'))
            ambiente = requests.POST.get('ambiente')
            tmp = create_path()
            requests.session['files'] = tmp+'.zip'
            task = check_files.delay(tipo_item, tmp, ambiente, path)
            return HttpResponse(temp.render({'task_id' : task.task_id}, requests))
        elif requests.method == 'GET':
            report = requests.session.get('files')
            try:
                report = open(report, 'rb')
            except:
                report = None
            if report:
                del requests.session['files']
                return FileResponse(report, content_type='application/zip')
        #Fazer uma vez
        rendered = requests.session.get('render')
        if not rendered:
            requests.session['render'] = True
            task = go_to_sleep.delay(1)
            return HttpResponse(temp.render({'task_id' : task.task_id}, requests))
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1mat_list(requests):
    groups = verify_user(requests)
    if groups in [22015]:
        values = {'range_rev': [x for x in range(10)], 'percent':0}
        temp = loader.get_template('a1mat_list.html')
        if requests.method == 'POST':
            path = upload(requests.FILES.getlist('path'))
            template = upload([requests.FILES.get('file1')])[0]
            options = requests.POST.get('options')
            rev = int(requests.POST.get('revision'))
            eng = requests.POST.get('english')
            if options == 'lst_pri':
                data = lst_pri(path, template, rev, eng=eng)
            elif options == 'mat_sec':
                data = mat_sec(path, template, rev, eng=eng)
            elif options == 'lst_sec':
                data = lst_sec(path, template, rev, eng=eng)
            requests.session['files'] = next(data)
            return StreamingHttpResponse(update_bar(requests, temp, data))
        elif requests.method == 'GET':
            report = requests.session.get('files')
            try:
                report = open(report, 'rb')
            except:
                report = None
            if report:
                del requests.session['files']
                return FileResponse(report, content_type='application/zip')
        return HttpResponse(temp.render(values, requests))
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1rev(requests):
    groups = verify_user(requests)
    if groups in [22015]:
        values = {'percent': 0}
        temp = loader.get_template('A1Rev.html')
        if requests.method == 'POST':
            arq1 = upload([requests.FILES.get('file1')])[0]
            arq2 = upload([requests.FILES.get('file2')])[0]
            key1 = requests.POST.get('key1')
            key2 = requests.POST.get('key2')
            tipo_lista = requests.POST.get('options')
            seq = requests.POST.get('sequence')
            data = rev_xlsx(arq1, arq2, key1, key2, tipo_lista=tipo_lista, seq=seq)
            requests.session['files'] = next(data)
            return StreamingHttpResponse(update_bar(requests, temp, data))
        elif requests.method == 'GET':
            report = requests.session.get('files')
            try:
                report = open(report, 'rb')
            except:
                report = None
            if report:
                del requests.session['files']
                return FileResponse(report, content_type='application/zip')
        return HttpResponse(temp.render(values, requests))
    else:
        return HttpResponse('Sem permissão para utilizar essa ferramenta')