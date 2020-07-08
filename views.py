# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse, StreamingHttpResponse
from django.template import loader, RequestContext, Template
from django.views.decorators.csrf import csrf_protect
from django.shortcuts import render
from tempfile import NamedTemporaryFile
from time import sleep
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))+'\\weba1\\templates'
from django.core.files.storage import FileSystemStorage

from a1ferramentas_a1robodoc import check_files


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
        if tmp.split('\\')[-1] not in os.listdir(os.path.dirname(tmp)):
            break
    fs = FileSystemStorage(location=tmp)
    list_files = []
    for file in path:
        fs.save(file.name, file)
        list_files.append(tmp+'\\'+file.name)
    return list_files


def update_bar(temp, iterator, requests):
    for x in iterator:
        yield temp.render(x, requests)


#Só acessa elementos com o atributo name.
def home(requests):
    return render(requests, 'index.html')


def robodoc(requests):
    #Recebe o formulário em forma de um dicionário.
    temp = loader.get_template('robodoc.html')
    if requests.method == 'POST':
        path = upload(requests.FILES.getlist('path'))
        tipo_item = int(requests.POST.get('tipo_item'))
        ambiente = requests.POST.get('ambiente')
        data = check_files(tipo_item, ambiente, path)
        return StreamingHttpResponse(update_bar(temp, data, requests))
    elif requests.method == 'GET':
        report = requests.GET.get('file')
        if report:
            return FileResponse(open(report, 'rb'), content_type='application/zip')
    return HttpResponse(temp.render({'tipo_item': [(30083, '2094'), (30024, '2121')],'percent':0, 'files':''},
                                    requests))


def bar(requests):
    temp = loader.get_template('bar.html')
    return StreamingHttpResponse(update_bar(temp,
                                            [{'percent':x} for x in range(0, 101)],
                                            requests))


def manual(requests):
    return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'), content_type='application/pdf')
