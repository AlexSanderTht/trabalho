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
from a1hub.models import TbPerson
from intranet.models import TbCadastroGeral
from e3d_info.models import TbProject, TbSecao, TbPriceE3d
import pandas as pd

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


class A1DashLicanca(View):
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
            all_section_unq_person = list(set([i.tb_sec_id_uid for i in TbSecao.objects.all()]))
            all_persons = [(obj_per.tb_cg_id_login, obj_per.tb_cg_nome) for obj_per in TbCadastroGeral.objects.filter(tb_cg_id_login__in=all_section_unq_person).order_by("tb_cg_nome")]
            all_equips_from_db = ''
            all_os = [(i.pk, i.tb_prj_os)for i in TbProject.objects.all() if 'OS' in i.tb_prj_os]
            smaller_date = ''
            max_date = datetime.now().date()
            return render(request, 'dashboards/dashboard_licencas.html', {'nvl_acc': acesso, 'persons': all_persons,
                                                              'all_os': all_os, 'min_date': str(smaller_date),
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


class GetDataInfoE3D(View):

    def get(self, request):
        """
        Método get utilizado na abertura da ferramenta, mandando todos os dados de 2 meses atrás se baseando na data atual
        """
        q = Query('catraca')  # Conexão com o banco de catracas DMPAcesso
        str_query = compile_full_query_catraca(None, None, None, None, None)  # pega a query aq
        data_base = q.select_all(str_query)  # executa a query mas ela não vem em df
        dataframe = q.select_all(str_query, data_frame=True)  # aqui executa e ela retorna em formato de dataframe
        dataframe_2 = ''
        dict_return = format_datas_for_e3d(dataframe, data_base)  # formatando todos os dados que precisa no front end
        return JsonResponse(dict_return)

    def post(self, request):
        """
        Método post dessa classe é acionado quando aperta o botao de aplicar filtros, os filtros sao aplicados conforme são preenchidos
        """
        all_datas = json.loads(request.POST.get('data'))  # pega tudo q vem do front
        date_initial = None
        date_final = None
        names = None
        list_os = None
        filter_dict = dict()
        if all_datas['date_initial']:
            date_initial = parse_str_datetime(all_datas['date_initial'])
            filter_dict = dict({'tb_sec_initial_datetime__gte': date_initial}, **filter_dict)
        if all_datas['date_final']:
            date_final = parse_str_datetime(all_datas['date_final'])
            filter_dict = dict({'tb_sec_initial_datetime__lte': date_final}, **filter_dict)
        if all_datas['per']:
            names = all_datas['per']
            filter_dict = dict({'tb_sec_id_uid__in': names}, **filter_dict)
        if all_datas['catracas']:
            list_os = all_datas['catracas']
            objs_prj = TbProject.objects.filter(pk__in=list_os)
            filter_dict = dict({'tb_sec_id_prj__in': objs_prj}, **filter_dict)

        filtered_records = TbSecao.objects.filter(**filter_dict)

        records_list = list(filtered_records.values())


        df = pd.DataFrame(records_list)
        df['tb_sec_initial_date'] = pd.to_datetime(df['tb_sec_initial_datetime']).dt.date
        df.drop_duplicates(subset=['tb_sec_id_uid', 'tb_sec_id_prj_id', 'tb_sec_initial_date'], keep='first', inplace=True)

        q_result_cg = TbCadastroGeral.objects.filter(tb_cg_id_login__in=df['tb_sec_id_uid'])
        q_result_prj = TbProject.objects.filter(pk__in=df['tb_sec_id_prj_id'])

        for index, row in df.iterrows():
            uid_df = row['tb_sec_id_uid']
            prj_id = row['tb_sec_id_prj_id']

            for obj in q_result_cg:
                if uid_df == obj.tb_cg_id_login:
                    df.at[index, 'tb_sec_id_uid'] = obj.tb_cg_nome
                elif (uid_df == uid_ldap_sea_system) or (uid_df == uid_ldap_test_account):
                    df.at[index, 'tb_sec_id_uid'] = 'Sea Systems'

            for obj_prj in q_result_prj:
                if obj_prj.tb_prj_id == prj_id:
                    df.at[index, 'tb_sec_id_prj_id'] = obj_prj.tb_prj_os

        q_result_prj = [prj.tb_prj_os for prj in q_result_prj for id_os in df['tb_sec_id_prj_id'] if
                                    id_os == prj.pk]
        filter_dates = format_datas_for_e3d(df, df)  # faz a query de acordo com os dados enviados e formata os dados para retorno
        try:
            return JsonResponse({'all_datas': filter_dates})
        except Exception as e:
            return JsonResponse({})


class ValueLic(View):

    def get(self, request):
        """
        Método get utilizado na abertura da ferramenta, mandando todos os dados de 2 meses atrás se baseando na data atual
        """
        value = TbPriceE3d.objects.all()
        if value.exists():
            value = value[index_first_element]
            value = value.tb_p_e3d_valor
            return JsonResponse({'data': value})
        else:
            return JsonResponse({'data': 0})

    def post(self, request):
        """
        Método post dessa classe é acionado quando aperta o botao de aplicar filtros, os filtros sao aplicados conforme são preenchidos
        """
        value = json.loads(request.POST.get('data'))
        for obj in TbPriceE3d.objects.all():
            obj.delete()
        try:
            value = float(value)
        except ValueError:
            return JsonResponse({'data': 'Não foi possivel converter o número!'})

        obj = TbPriceE3d(tb_p_e3d_valor=value)
        obj.save()

        return JsonResponse({'data': 'Valor Cadastrado'})


