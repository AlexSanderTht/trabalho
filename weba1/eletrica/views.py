# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
from django.http import FileResponse, JsonResponse
from django.shortcuts import render
from django.views import View
from json import loads
# from .tables import Table
from .models import TbAcessoriosOs
from weba1.utils import verify_user, upload
from rest_framework.decorators import api_view
from .utils import (return_tb_os, return_tb_area, return_tb_sub_area, return_tb_tipo_cabo, return_tb_funcao,
                    return_tb_funcao_os, return_tb_status)


def a1pro_list_options(requests):
    """
    Lista as opções em função do id do campo selecionado pelo usuário no front-end via AJAX pelo método GET.
    """
    if requests.method == 'GET':
        dict_opt = {'pro-os': return_tb_os,
                    'os-type': return_tb_os,
                    'area-type': return_tb_area,
                    'pro-area': return_tb_area,
                    'sub-area-type': return_tb_sub_area,
                    'motor-status-type': return_tb_status,
                    'tipo-partida-type': return_tb_tipo_cabo}
        key = requests.GET.get('key')
        search = requests.GET.get('search')
        if key in ('pro-os', 'os-type'):  # Caso especial, apenas um argumento
            query = dict_opt[key](search, register=False)
        else:
            query = dict_opt[key](search[0], search[1], register=False)

        return JsonResponse({'resposta': query})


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


@api_view(['GET', 'PUT', 'DELETE'])
def angular_test(request, pk):
    # find tutorial by pk (id)
    try:
        tutorial = TbAcessoriosOs.objects.get(pk=pk)
    except TbAcessoriosOs.DoesNotExist:
        return JsonResponse({'mensagem': 'A tabela não existe!'})


class A1Pro(View):
    """
    Classe para view do super aplicativo da elétrica, contendo as antigas telas em modais integrados por AJAX
    """

    @verify_user(tool='A1Pro')
    def get(self, request):
        """
        Método GET quando a página é aberta pela primeira vez,
        Input:
            request: Obj
                Enviado por urls.py, método builtin do Django
        returns:
            render HTML e envia {'nvl_acc': acesso} contendo o nível de acesso do usuário, caso esse seja menor que 4,
            caso contrário, o usuário não terá acesso à ferramenta
        """
        Tb_os = return_tb_os(2123)
        TbArea1 = return_tb_area(Tb_os, 'area_c', desc='Descrição da area C')
        TbSubArea1 = return_tb_sub_area(TbArea1, 'sub_areaC', desc='Descrição da subarea GG')
        TbTipoCabo1 = return_tb_tipo_cabo('T1', desc='descricao do cabo')
        TbTipoCabo2 = return_tb_tipo_cabo('T2', desc='descricao do cabo2')
        TbFuncao = return_tb_funcao(TbTipoCabo1, 'func001')
        TbFuncao2 = return_tb_funcao(TbTipoCabo2, 'func002', desc='função 002, fins diversos')
        TbFuncaoOs = return_tb_funcao_os(TbFuncao, Tb_os, register=True)
        TbFuncaoOs1 = return_tb_funcao_os(TbFuncao2, Tb_os, register=True)
        TbFuncaoOs1 = return_tb_funcao_os(TbFuncao, Tb_os, register=False)
        TbFuncaoOs2 = return_tb_funcao_os(TbFuncao2, Tb_os, register=False)
        status = return_tb_status('status_1', register=True, desc_en='description', desc_pt='descricao')
        status = return_tb_status('status_1', register=False, desc_en='description', desc_pt='descricao')
        request.session['a1pro'] = {}
        acesso = request.session['user_info']['A1Pro']
        if acesso < 4:  # Convidados (nível 4) não podem acessar
            return render(request, 'eletrica/a1pro.html', {'nvl_acc': acesso, 'list_os': return_tb_os(0)})
        else:
            return render(request, 'error.html')
