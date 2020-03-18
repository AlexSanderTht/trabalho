# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse
from django.shortcuts import render
from io import StringIO

from a1ferramentas_a1robodoc import check_files
from a1ferramentas_a1rev import carregar_excel, revisar_excel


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
        #print(key1, key2, tipo_lista)    
        file1, file2 = requests.FILES.get('file1'), requests.FILES.get('file2')
        pyxl_wb, pd_wb = carregar_excel(file1, file2)
        #print(type(pyxl_wb), type(pd_wb))
        pyxl_wb = revisar_excel(pyxl_wb, pd_wb, key1, key2, 2, seq=False, tipo_lista=tipo_lista)
        pyxl_wb.save('media/revisado.xlsx')
        #return FileResponse(open('media/revisado.xlsx'), content_type='application/xlsx')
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
        print(tipo_lista, eng, path, file)
    return render(requests, 'a1mat_list.html')
