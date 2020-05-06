# -*- coding: utf-8 -*-
"""
☻
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse
from django.shortcuts import render
from tempfile import NamedTemporaryFile
import os
BASE_DIR = os.path.dirname(os.path.abspath(__file__))+'\\weba1\\templates'
from django.core.files.storage import FileSystemStorage
from a1ferramentas_a1robodoc import check_files
from a1ferramentas_a1rev import carregar_excel, revisar_excel
from a1ferramentas_a1mat_sec import soma_mat_sec, imprimir_mat_sec
from a1ferramentas_a1lst_sec import soma_lst_sec, imprimir_lst_sec
from a1ferramentas_a1lst_pri import soma_lst_pri, imprimir_lst_pri
from a1ferramentas_a1lst_iso import soma_lst_iso, imprimir_lst_iso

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
    tmp = NamedTemporaryFile().name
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
    if requests.method == 'POST':
        path = upload(requests.FILES.getlist('path'))
        tipo_item = int(requests.POST.get('tipo_item'))
        report = check_files(tipo_item, path)
        return FileResponse(open(report, 'rb'), content_type='text/plain')
    return render(requests, 'robodoc.html', {'tipo_item': [30083, 30024]})


def manual(requests):
    return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'), content_type='application/pdf')
