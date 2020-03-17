# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse
from django.shortcuts import render

from a1ferramentas_a1robodoc import check_files


def home(requests):
    return render(requests, 'index.html')


def hello(requests):
    return HttpResponse("Oieeeeeeeeeeeeeeeeee")


def robodoc(requests):
    #Recebe o formulário em forma de um dicionário.
    if requests.POST:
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
    if requests.POST:
        print(requests.POST)
    return render(requests, 'A1Rev.html')
