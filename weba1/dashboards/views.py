# -*- coding: utf-8 -*-
"""
Created on Tue Jan 14 11:30:22 2022

@author: vinicius.santos
"""

import json
from django.http import FileResponse, JsonResponse
from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user
from .defines import *
from .utils import *
from a1hub.utils import Query
from datetime import datetime
from .utils import parse_str_datetime, apply_filters

class A1Gateway(View):
    @verify_user(tool='A1DashGateway')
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

        acesso = request.session['user_info']['A1DashGateway']
        if acesso < 4:  # Convidados (nível 4) não podem acessar
            return render(request, 'catracas/inicio_catracas.html', {'nvl_acc': acesso})
        else:
            return render(request, 'error.html')


class A1GatewayPortaria(View):
    @verify_user(tool='A1DashGateway')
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
        acesso = request.session['user_info']['A1DashGateway']
        if acesso < 4:  # Convidados (nível 4) não podem acessar
            q = Query('catraca')
            all_person_from_db = q.select_all(str_query_all_persons)
            all_equips_from_db = q.select_all(str_query_all_equips)
            all_equips = [[objs[0], objs[1].replace('CATRACA', '')] for objs in all_equips_from_db]
            all_persons = [objs for objs in all_person_from_db]
            smaller_date = q.select_all(str_query_smaller_date)[index_first_element][index_first_element].date()
            max_date = datetime.now().date()
            return render(request, 'catracas/portaria.html', {'nvl_acc': acesso, 'persons': all_persons,
                                                              'equips': all_equips, 'min_date': str(smaller_date),
                                                              'max_date': str(max_date)})
        else:
            return render(request, 'error.html')


class GetDataInfo(View):

    def get(self, request):
        """
        Método get utilizado na abertura da ferramenta, mandando todos os dados de 2 meses atrás se baseando na data atual
        """
        q = Query('catraca')  # Conexão com o banco de catracas DMPAcesso
        str_query = compile_full_query_catraca(None, None, None, None, None)  # pega a query aq
        data_base = q.select_all(str_query)  # executa a query mas ela não vem em df
        dataframe = q.select_all(str_query, data_frame=True)  # aqui executa e ela retorna em formato de dataframe
        dict_return = format_datas_for_return(dataframe, data_base)  # formatando todos os dados que precisa no front end
        return JsonResponse(dict_return)

    def post(self, request):
        """
        Método post dessa classe é acionado quando aperta o botao de aplicar filtros, os filtros sao aplicados conforme são preenchidos
        """
        all_datas = json.loads(request.POST.get('data'))  # pega tudo q vem do front
        date_initial = None
        date_final = None
        names = None
        catracas = None
        evento = None
        if all_datas['date_initial']:
            date_initial = parse_str_datetime(all_datas['date_initial'])
        if all_datas['date_final']:
            date_final = parse_str_datetime(all_datas['date_final'])
        if all_datas['per']:
            names = all_datas['per']
        if all_datas['catracas']:
            catracas = all_datas['catracas']
        if all_datas['ev']:
            evento = all_datas['ev']
        filter_dates = apply_filters(date_initial, date_final, names, catracas, evento)  # faz a query de acordo com os dados enviados e formata os dados para retorno
        return JsonResponse({'all_datas': filter_dates})