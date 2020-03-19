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

from a1ferramentas_a1robodoc import check_files
from a1ferramentas_a1rev import carregar_excel, revisar_excel

#Só acessa elementos com o atributo name.
def home(requests):
    return render(requests, 'index.html')


def hello(requests):
    return HttpResponse("Oieeeeeeeeeeeeeeeeee")


def robodoc(requests):
    #Recebe o formulário em forma de um dicionário.
    if requests.method == 'POST':
        extensions = []
        if 'type1' in requests.POST:
            extensions.append(requests.POST['type1'])
        if 'type2' in requests.POST:
            extensions.append(requests.POST['type2'])
        if 'type3' in requests.POST:
            extensions.append(requests.POST['type3'])
        print(extensions)
        #check_files(extensions)
    return render(requests, 'robodoc.html')


def a1rev(requests):
    if requests.method == 'POST':
        key1, key2 = requests.POST.get('key1'), requests.POST.get('key2')
        tipo_lista = requests.POST.get('options')
        seq = requests.POST.get('sequence')
        #print(key1, key2, tipo_lista)    
        file1, file2 = requests.FILES.get('file1'), requests.FILES.get('file2')
        pyxl_wb, pd_wb = carregar_excel(file1, file2)
        #print(type(pyxl_wb), type(pd_wb))
        pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, 2, seq=seq, tipo_lista=tipo_lista)
        #Salva como arquivo temporário.
        tmp = NamedTemporaryFile().name+'.xlsx'
        pyxl_wb.save(tmp)
        return FileResponse(open(tmp, 'rb'), content_type='application/xlsx')
    return render(requests, 'A1Rev.html')


def a1tip(requests):
    return render(requests, 'A1Tip.html')


def a1listas(requests):
    return render(requests, 'A1Listas.html')


def a1book(requests):
    return render(requests, 'A1Book.html')


def flxdoc(requests):
    return render(requests, 'A1FlxDoc.html')


def a1mat_list(requests):
    #upload de multiplos arquivos e download de arquivos.
    if requests.method == 'POST':
        tipo_lista = requests.POST.get('options')
        eng = requests.POST.get('english')
        path = requests.POST.get('path')
        file = requests.POST.get('file1')
        rev = requests.POST.get('revision')
        print(tipo_lista, eng, path, file, rev)
    return render(requests, 'a1mat_list.html', {'range': range(10)})


def manual(requests):
    return FileResponse(open(os.path.join(BASE_DIR, 'manual a1ferramentas.pdf'), 'rb'), content_type='application/pdf')
