# -*- coding: utf-8 -*-
"""
Created on Tue Jul 6 08:59:22 2021

@author: marcelo.filho
"""
from django.http import FileResponse, JsonResponse
from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from a1hub.models import TbServiceOrder
from .a1_ferramentas_energia import A1EnergiaClass


"""
modelo de função chamada por AJAX
def a1pro_list_options(requests):

    if requests.method == 'GET':
        dict_opt = {('os-type', 'pro-os'): return_tb_os, 'area-type': return_tb_os}
        key = requests.GET.get('key')
        search = loads(requests.GET.get('search'))
        dict_opt[key](search)

        return JsonResponse({idx: x.values for idx, x in data.iterrows()})

"""


class A1Energia(View):
    """
    Classe para view do super aplicativo da elétrica, contendo as antigas telas em modais integrados por AJAX
    """

    @verify_user(tool='A1Energia')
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

        acesso = request.session['user_info']['A1Energia']
        if acesso < 4:  # Convidados (nível 4) não podem acessar
            list_os = [os.tb_so_num for os in TbServiceOrder.objects.all()]
            return render(request, 'energia/a1_energia_os.html', {'nvl_acc': acesso, 'list_os': list_os})
        else:
            return render(request, 'erros/error.html')


    def post(self, request):
        """
        Método que inicia a classe e recebe o token de autenticação
        """
        n_os = request.POST.get('os')
        class_energia = A1EnergiaClass()
        list_turb, token = (class_energia.get_turbinas(), class_energia.token)

        return render(request, 'energia/a1_energia_sel_Turb.html', {'token': token, 'turbinas': list_turb, 'os': n_os})
