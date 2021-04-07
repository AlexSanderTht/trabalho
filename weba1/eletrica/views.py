# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import HttpResponse, FileResponse, JsonResponse
from django.shortcuts import render, redirect
from django.views import View
from json import loads, dumps
from .tables import Table

from a1hub.utils import verify_user, upload

def a1pro_list_options(requests):
    """
    Lista as opções.
    """
    if requests.method == 'GET':
        a1pro_dict = requests.session['a1pro']
        columns = loads(requests.GET.get('columns'))
        table = requests.GET.get('table')
        key = requests.GET.get('key')
        search = loads(requests.GET.get('search'))
        if search:
            # Busca o id na sessão.
            for search_key, value in search.items():
                new_value = a1pro_dict.get(value)
                if new_value:
                    search.update({search_key: new_value})
        data = Table(table).create().create_select(columns, search)
        a1pro_dict[key] = {x[data.columns[1]]: x[data.columns[0]] for idx, x in data.iterrows()}
        requests.session['a1pro'] = a1pro_dict
        return JsonResponse({idx: x.values for idx, x in data.iterrows()})


def a1pro_select_insert(requests):
    """
    Obtém os dados da opção selecionada ou insere dados no banco.
    """
    a1pro_dict = requests.session['a1pro']
    if requests.method == 'GET':
        columns = loads(requests.GET.get('columns'))
        table = requests.GET.get('table')
        key = requests.GET.get('key')
        search = loads(requests.GET.get('search'))
        if search:
            # Busca o id na sessão.
            for search_key, value in search.items():
                new_value = a1pro_dict[key][value]
                search.update({search_key: new_value})
                a1pro_dict[key] = new_value
        data = Table(table).create().create_select(columns, search)
        requests.session['a1pro'] = a1pro_dict
        return JsonResponse({x: list(data[x]) for x in range(len(data))})
    elif requests.method == 'POST':
        data = loads(requests.POST.get('data'))
        for data_key, value in data.items():
            # Obter o id que está na sessão.
            new_value = a1pro_dict.get(value)
            if new_value:
                data.update({data_key: new_value})
        key = requests.POST.get('key')
        table = requests.POST.get('table')
        tb_data = Table(table).create().create_insert(data)
        status = tb_data.create_insert()
        a1pro_dict[key] = tb_data.id
        requests.session['a1pro'] = a1pro_dict
        return JsonResponse({'status': status})


def a1pro_exclude(requests):
    """
    Exclui o id selecionado.
    """
    if requests.method == 'POST':
        a1pro_dict = requests.session['a1pro']
        key = requests.POST.get('key')
        table = requests.POST.get('table')
        tb_data = Table(table).create().create_delete()
        status = tb_data.create_delete()
        if status == 'foi excluida':
            del a1pro_dict[key]
        requests.session['a1pro'] = a1pro_dict
        return JsonResponse({'status': status})


def a1pro_export_file(requests):
    """
    Obtém um arquivo com os dados do banco
    """
    if requests.method == 'GET':
        table = requests.GET.get('table')
        search = requests.GET.get('search', {})
        if search:
            search = loads(search)
        file = Table(table).create().create_select(search=search, file=True)
        return FileResponse(open(file, 'rb'))


def a1pro_import_file(requests):
    """
    Obtém um arquivo com os dados do banco
    """
    if requests.method == 'POST':
        table = requests.POST.get('table')
        file = upload(requests.FILES.get('file'))
        search = requests.POST.get('search', {})
        if search:
            search = loads(search)
        data = Table(table).create().create_insert(file)
        status = data['status'].value_counts()
        status = ''.join((f'{key} : {status[key]}; ' for key in status.keys()))
        return JsonResponse({'status': status})


def a1pro(requests):
    # Verifica o usuário
    #user_info = verify_user(requests)
    user_info = True
    if user_info:
        # Recebe o formulário em forma de um dicionário.
        if requests.method == 'POST':
            pass
        requests.session['a1pro'] = {}
        return render(requests, 'eletrica/a1pro.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')
