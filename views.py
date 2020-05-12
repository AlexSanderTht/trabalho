# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse, StreamingHttpResponse
from django.template import loader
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
        list_files.append(tmp+'/'+file.name)
    return list_files


#Só acessa elementos com o atributo name.
def home(requests):
    return render(requests, 'index.html')


def robodoc(requests):
    #Recebe o formulário em forma de um dicionário.
    temp = loader.get_template('bar.html')
    if requests.method == 'POST':
        path = upload(requests.FILES.getlist('path'))
        tipo_item = int(requests.POST.get('tipo_item'))
        #report = check_files(tipo_item, path)
        #return FileResponse(open(report, 'rb'), content_type='application/zip')
        data = check_files(tipo_item, path)
        def update_bar(iterator):
            for x in iterator:
                if type(x) != str:
                    yield temp.render({'percent': x})
                else:
                    yield temp.render({'file':x})
        return StreamingHttpResponse(update_bar(data))

    return render(requests, 'robodoc.html', {'tipo_item': [(30083, '2094'), (30024, '2121')]})


def bar(requests, iterator=None):
    temp = loader.get_template('bar.html')
    file = r'C:\Users\luiz.rocha\AppData\Local\Temp\tmpwcas22up.zip'
    if not iterator:
        def test_bar():
            for x in range(1, 101, 10):
                yield x, file
        iterator = test_bar()
    def update_bar(data):
        for x in data:
            sleep(1)
            if x[0] < 90:
                yield temp.render({'percent':x[0]})
            else:
                yield temp.render({'file': x[1]})
    return StreamingHttpResponse(update_bar(iterator))


def manual(requests):
    return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'), content_type='application/pdf')
