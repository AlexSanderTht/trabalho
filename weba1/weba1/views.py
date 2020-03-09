# -*- coding: utf-8 -*-
"""
Created on Fri Mar  6 17:13:25 2020

@author: luiz.rocha
"""
from django.http import HttpResponse
from .a1ferramentas_a1robodoc import check_files

#Recebe HttpRequest
#Retornar HttpResponse.
def hello(requests):
    return HttpResponse('Hello World')


def articles(requests, year):
    return HttpResponse('O ano enviado foi: '+str(year))


def lerDoBanco(nome):
    lista_nomes = [
            {'nome': 'Ana', 'idade': 20},
            {'nome': 'Pedro', 'idade': 25},
            {'nome': 'Joaquim', 'idade': 27}
            ]
    for pessoa in lista_nomes:
        if pessoa['nome'] == nome:
            return pessoa
        else:
            return {'nome': 'Não encontrado', 'idade': 0}


def fname(request, nome):
    result = str(lerDoBanco(nome))
    print(result)
    return HttpResponse(result)


def robodoc(request, ext):
    ext = ext.split(',')
    print(ext)
    path = check_files(ext, None)
    return HttpResponse(f'Verifique os reports da pasta {path}')    