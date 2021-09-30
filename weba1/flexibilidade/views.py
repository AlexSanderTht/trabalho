
from .a1flex_a1dim_lira import DimensionamentoLira
from .a1flex_a1dil_term import A1FlexDilTerm
from .a1flex_a1rigidez import A1FlexRigCil
from .a1flex_a1rigidez import A1FlexRigEsf
from flexibilidade.a1flex_a1vao import A1Vao
from .a1flex_a1tubulacao_pressao_interna import *
from flexibilidade.a1flex_a1sup_flex import A1SupFlex, list_perfis
from weba1.utils import verify_user, upload
from django.http import HttpResponse, JsonResponse, Http404
from .forms import UploadForm, FormInfoSuportes
from .converterMDB import Converter, Limpar_E_Converter_BD, RemoverSistema_BD, Limpar_E_Converter_Report3D
from .models import *
from tubulacao.models import TbStatus
from a1hub.models import TbServiceOrder, TbPerson,TbDiscipline
from .utils import Flexibilidade, PendFlex, SysFlexCtrl, DashBoardsFlex
from django import forms
from django.core.files.uploadedfile import TemporaryUploadedFile
from django.views import View
from django.core import serializers
from django.shortcuts import render, redirect, get_object_or_404
from pandas import isnull
from pyodbc import connect
from json import loads
from difflib import SequenceMatcher
from math import isnan
from datetime import datetime
import os
from os import path as ospath
from weba1.settings import host_intra, password_intra, user_intra
from a1hub.utils import copy_arq, get_tool_access
<<<<<<< HEAD
from .utils import ValidacaoCadastroSistemas
=======
>>>>>>> devel
from .CadastrarSistemas import *

import pandas as pd
import json
NaT = pd.NaT
from celery import Celery, Task
app = Celery()


# PROPOSTA 01
class A1FlexVao(View):  # Item 02 - Proposta 01 de flexibilidade
    @verify_user(tool='A1FlexVao')
    def get(self, requests):
        acesso = requests.session['user_info']['A1FlexVao']

        if acesso < 3:
            intern_context = {'list_diameter': A1Vao.lista_nps, 'list_sch': A1Vao.lista_sch,
                              'material': A1Vao.lista_materiais,
                              'isulation': A1Vao.isolamentos, 'criterion': A1Vao.lista_criterio_flecha,
                              'fluid': A1Vao.fluidos}

            return render(requests, 'flexibilidade/a1flx_p1_calc_vao.html', intern_context)
        else:
            return render(requests, 'error.html')


def a1_flex_vao_rep(requests):
    result_post = loads(requests.GET.get('dict_edit_flx'))['dict_vao']
    result = A1Vao(result_post).calc_vaos()

    if type(result) == str:
        resposta = result
        result = None
    else:
        resposta = None

    return JsonResponse({'dt': result, 'resposta': resposta})


def a1_flex_vao_rep_L(requests):
    result_post = loads(requests.GET.get('dict_edit_flx'))['dict_vao']
    dt_usr = loads(requests.GET.get('dict_edit_flx_vao'))['dict_vao_usr']

    result = A1Vao(result_post).calcula_vao_flecha_carga_usuario(dt_usr['vao_usuario'], dt_usr['modulo_elasticidade'], dt_usr['peso_total'], dt_usr['momento_inercia'])
    if type(result) == str:
        resposta = result
        result = None
    else:
        resposta = None

    return JsonResponse({'dt': result, 'resposta': resposta})


class A1FlexLira(View):  # Item 01 - Proposta 01 de flexibilidade
    def __init__(self):
        # Lista de inputs
        list_diametro = [2, 3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 24, 26, 28, 30, 32]
        list_mat = ["AÇO CARBONO", "AÇO INOX (304, 305, 316, 317, 321, 347, 348)", "AÇO INOX (309, 310, 315, XM-19)",
                    "TITÂNIO", "BAIXA LIGA"]
        list_sch = ["STD", "XS", "XXS", "5S", "10", "10S", "20", "20S", "30", "40", "40S", "60", "80", "100", "120",
                    "160"]
        list_fluido = ["Líquido (1 g/cm^3)", "Gás (0 g/cm^3)"]
        self.dict_input = {'diametros': list_diametro, 'materiais': list_mat, 'schs': list_sch, 'fluidos': list_fluido}

    @verify_user(tool='A1FlexLira')
    def get(self, requests):
        acesso = requests.session['user_info']['A1FlexLira']
        # if user_info[2] in ('sea', 'gestores', 'flex'):
        if acesso:
            return render(requests, 'flexibilidade/a1flx_p1_calc_lira.html',  self.dict_input)
        else:
            return render(requests, 'error.html')
        # return HttpResponse('Sem permissão para utilizar essa ferramenta')

def a1_flex_lira_rep(requests):

    temp = float(requests.GET.get('temp'))
    mat = requests.GET.get('mat')
    dens = requests.GET.get('dens')
    diam = float(requests.GET.get('diam'))
    sch = requests.GET.get('sch')
    comp = float(requests.GET.get('comp'))
    dados = DimensionamentoLira(diam, temp, mat, comp, sch, dens).main()

    return JsonResponse(dados)


class A1FlexRigidez(View):  # Item 03 - Proposta 01 de flexibilidade
    @verify_user(tool='A1FlexRigidez')
    def get(self, requests):
        return render(requests, 'flexibilidade/a1flx_p1_calc_rigidez.html')

        # return HttpResponse('Sem permissão para utilizar essa ferramenta')

    @verify_user(tool='A1FlexRigidez')
    def post(self, requests):
        return render(requests, 'flexibilidade/a1flx_p1_calc_rigidez.html')


class A1FlexRigidezCil(View):  # Item 03 - Proposta 01 de flexibilidade
    @verify_user(tool='A1FlexRigidez')
    def get(self, requests):
        acesso = requests.session['user_info']['A1FlexRigidez']
        # if user_info[2] in ('sea', 'gestores', 'flex'):
        if acesso:
            return render(requests, 'flexibilidade/a1flx_p1_calc_rigidez_cil.html')
        else:
            return render(requests, 'error.html')


    @verify_user(tool='A1FlexRigidez')
    def post(self, requests):
        return render(requests, 'flexibilidade/a1flx_p1_calc_rigidez_cil.html')

def a1_flex_rig_cil_rep(requests):

    diam_equip = float(requests.GET.get('diam_equip'))
    espessura_equip = float(requests.GET.get('espessura_equip'))
    diam_bocal = float(requests.GET.get('diam_bocal'))
    espessura_bocal = float(requests.GET.get('espessura_bocal'))
    dist_refor = float(requests.GET.get('dist_refor'))
    dist_refor_opos = float(requests.GET.get('dist_refor_opos'))
    modul_elast = float(requests.GET.get('modul_elast'))
    dados = A1FlexRigCil(diam_equip, espessura_equip, diam_bocal, espessura_bocal,dist_refor,dist_refor_opos,modul_elast).rodar_calculo_cilindrico()

    return JsonResponse(dados)


class A1FlexRigidezEsf(View):  # Item 03 - Proposta 01 de flexibilidade
    @verify_user(tool='A1FlexRigidez')
    def get(self, requests):
        acesso = requests.session['user_info']['A1FlexRigidez']
        # if user_info[2] in ('sea', 'gestores', 'flex'):
        if acesso:
            return render(requests, 'flexibilidade/a1flx_p1_calc_rigidez_esf.html')
        else:
            return render(requests, 'error.html')


        # return HttpResponse('Sem permissão para utilizar essa ferramenta')

    @verify_user(tool='A1FlexRigidez')
    def post(self, requests):
        return render(requests, 'flexibilidade/a1flx_p1_calc_rigidez_esf.html')


def a1_flex_rig_esf_rep(requests):

    r_esf = float(requests.GET.get('r_esf'))
    esp_tesf = float(requests.GET.get('esp_tesf'))
    diam_bocal = float(requests.GET.get('diam_bocal'))
    mod_young = float(requests.GET.get('mod_young'))
    esp_pad = float(requests.GET.get('esp_pad'))
    diam_pad = float(requests.GET.get('diam_pad'))

    dados = A1FlexRigEsf(r_esf, esp_tesf, diam_bocal, mod_young, esp_pad, diam_pad).rodar_calculo_esferico()

    return JsonResponse(dados)


class A1FlexDil(View):  # Item 04 - Proposta 01 de flexibilidade

    def __init__(self):
        self.list_mat = ['AÇO CARBONO', 'AÇO INOX (304, 305, 316, 317, 321, 347, 348)', 'A335 gr. P11/P22',
                         'AÇO INOX (309, 310, 315, XM-19)', 'TITÂNIO', 'DUPLEX (S32101, S32304, 32205, 32750)',
                         'SMO 254', 'A355 gr. P91']

    @verify_user(tool='A1FlexDil')
    def get(self, requests):
        acesso = requests.session['user_info']['A1FlexDil']

        if acesso:
            return render(requests, 'flexibilidade/a1flx_p1_calc_dil.html', {'dados_input': self.list_mat})
        else:
            return render(requests, 'error.html')
        # return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_dil_rep(requests):# Item 04 - Proposta 01 de flexibilidade
    temp_ambiente = float(requests.GET.get('temp_amb'))  # Recebe a temperatura ambiente inserida pelo usuário
    temp_design = float(requests.GET.get('temp_design'))  # Recebe a temperatura do projeto informada pelo usuário
    temp_ope = float(requests.GET.get('temp_ope'))  # Recebe a temperatura de operação informada pelo usuário
    material = requests.GET.get('material')  # Recebe o comprimento da tubulação
    lx = float(requests.GET.get('lx'))  # Dilatação térmica para a temperatura de desing e comprimento X
    ly = float(requests.GET.get('ly'))  # Dilatação térmica para a temperatura de desing e comprimento Y
    lz = float(requests.GET.get('lz'))  # Dilatação térmica para a temperatura de desing e comprimento Z
    report = A1FlexDilTerm([temp_ambiente, temp_design, temp_ope, material, lx, ly, lz]).calc_dil() # Resultado

    return JsonResponse(report)


class A1FlexSup(View):  # Item 05 - Proposta 01 de flexibilidade
    @verify_user(tool='A1FlexSup')
    def get(self, requests):

        perfis = list_perfis()
        return render(requests, 'flexibilidade/a1flx_p1_calc_sup_flex.html', {'perf': perfis})

        # return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1_flex_sup_rep(requests):
    """
    Recebe os dados do front-end, processa e modifica o modal com o relatório gerado.
    """
    elast = float(requests.GET.get('elast'))
    comp = float(requests.GET.get('comp'))
    perf = requests.GET.get('perf')
    tag = requests.GET.get('tag')
    dados = A1SupFlex(elast, comp, perf, tag).calc_sup_flex()

    return JsonResponse({'dt': dados})


class A1FlexPI(View): # Item 06 - Proposta 01 de flexibilidade (Fase 2)

    @verify_user(tool='A1FlexVaso')
    def get(self, requests):
        # if user_info[2] in ('sea', 'gestores', 'flex'):
        lista_materiais_tub, lista_materiais_flange, obs_flanges = lista_materiais_e_obs_flanges()
        lista_norma_sch = lista_norma_tubo_schs()
        context = {
            'list_diameter': lista_nps(),
            'list_mat_tubo': lista_materiais_tub,
            'list_mat_flange': lista_materiais_flange,
            'lista_norma_sch': lista_norma_sch,
            'lista_norma_flange': lista_norma_flange(),
            'lista_classe_pressao': lista_classe_pressao(),
        }

        return render(requests, 'flexibilidade/a1flx_p1_calc_pi.html', context)
        # return HttpResponse('Sem permissão para utilizar essa ferramenta')

    @verify_user(tool='A1FlexVaso')
    def post(self, requests):
        lista_norma_sch = lista_norma_tubo_schs()
        lista_dn = lista_nps()
        lista_materiais_tub, lista_materiais_flange, obs_flanges = lista_materiais_e_obs_flanges()
        response_data = {}
        response_data['result'] = 'Post com Sucesso!'
        response_data['lista_norma_sch'] = lista_norma_sch
        response_data['lista_nps'] = lista_dn
        response_data['list_mat_tubo'] = lista_materiais_tub
        response_data['lista_classe_pressao'] = lista_classe_pressao()
        response_data['list_mat_flange'] = lista_materiais_flange
        response_data['lista_norma_flange'] = lista_norma_flange()
        return HttpResponse(json.dumps(response_data), content_type="application/json")


class A1FlexVasoExt(View):

    @verify_user(tool='A1FlexVasoExt')
    def get(self, requests):
        user_info = verify_user(requests)
        # if user_info[2] in ('sea', 'gestores', 'flex'):
        return render(requests, 'flexibilidade/a1flx_p1_calc_vaso_ext.html')
        # return HttpResponse('Sem permissão para utilizar essa ferramenta')

    @verify_user(tool='A1FlexVasoExt')
    def post(self, requests):
        return render(requests, 'flexibilidade/a1flx_p1_calc_vaso_ext.html')

class A1FlexVasoExtVal(View):

    @verify_user(tool='A1FlexVasoExt')
    def get(self, requests):
        user_info = verify_user(requests)
        # if user_info[2] in ('sea', 'gestores', 'flex'):
        return render(requests, 'flexibilidade/a1flx_p1_calc_vaso_ext_validacao.html')
        # return HttpResponse('Sem permissão para utilizar essa ferramenta')


# PROPOSTA 02 - FLEX
class A1FlexSisOs(View):
    """
    Classe do sistema de flexibilidade em que o usuário é capaz de visualizar pendências
    Input:
        View

    """

    @verify_user(tool='A1FlexCtrl')
    def get(self, request):
        br_tz = pytz.timezone('America/Sao_Paulo')
        # Cria a lista com as OS que o usuário tem acesso
        acesso = request.session['user_info']['A1FlexCtrl']
        if acesso < 3:
            list_os_nv = []
            Usuario = TbPerson.objects.get(tb_per_id_ldap=request.session['user_info']['username'])
            ActiveOSsUsuario = TbFlexUserOS.objects.filter(tb_flx_uos_user=Usuario).order_by("tb_flx_uos_aos_id__tb_faso_os__tb_so_num")
            StatusEditavel = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Editável')
            StatusSL = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Desabilitada')
            for OS in ActiveOSsUsuario:
                if(OS.tb_flx_uos_aos_id.tb_faso_id_stt_os != StatusSL):
                    list_os_nv.append({"num": OS.tb_flx_uos_aos_id.tb_faso_os.tb_so_num, "Status":OS.tb_flx_uos_aos_id.tb_faso_id_stt_os.tb_flex_so_st_stt })
            return render(request, 'flexibilidade/a1flx_p2_os_control.html', {'list_os': list_os_nv})
        else:
            return render(request, 'error.html')

    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        num_os = request.POST.get('os')  # Unico item recebido da tela get
        request.session['num_os'] = num_os

        df = Flexibilidade(num_os).get_dataframe()  # Recebe um dataframe de flexibilidade
        df_uid = Flexibilidade(num_os).get_list_person_flex()
        all_login = Flexibilidade(num_os).get_list_person_flex(True)
        logins = {log[0]: log[1] for i, log in all_login.iterrows()}

        if not (df.empty):  # Se o dataframe não estiver vazio
            # Cria a lista da equipe de flexibilidade, para controle das colunas
            flex = [name for name in df['responsavel'].drop_duplicates().to_list() if not (name in (None, 'NULL'))]
            ix = df.columns.to_list().index('horas')  # ìndice da coluna de horas que será expandida
            df_aux = df  # Cria dataframe auxiliar
            dff = df_aux.drop(['Nome', 'Iniciais', 'horas'], axis=1).drop_duplicates()  # Remove colunas e duplicados
            eq_flex = {init[1]: init[0] for i, init in df_uid.iterrows() if init[1] in flex}
            # Cria as colunas de horas, eliminando duplicadas de mesma revisão e sistema
            horas = {f'{sis[4]}_{sis[3]}': [[sys[1] if sys[3] == ps else 0 for ps in flex] for i, sys in
                                            df[['rev', 'horas', 'atividade_sistema', 'Iniciais']][
                                                df['atividade_sistema'] == sis[4]].iterrows()
                                            if (sys[2] == sis[4] and sys[0] == sis[3])] for i, sis in
                     df[['Nome', 'Iniciais', 'horas', 'rev', 'atividade_sistema']].iterrows()}
            col_horas = list(zip(*[[sum([r[i] for r in horas[revs]]) for i in range(0, len(flex))] for revs in horas.keys()]))

            for p in range(len(flex)):
                dff.insert(ix, flex[p], col_horas[p])
                ix += 1

            # Trata colunas em timestamp
            for c in dff.columns.to_list()[6:10]:
                dff[c] = [f'{d.day}/{d.month}/{d.year}' if not (isnull(d) and d != 0) else '' for d in dff[c]]

            dff = dff.drop_duplicates()
            plan = [[r if not (isnull(r)) and r != 'NULL' else '' for r in row.to_list()] for i, row in dff.iterrows()]
            header = dff.columns.to_list()
            # plan.reverse()  # Reverte a ordem para o usuário visualizar itens mais recentes no topo da tabela
            dict_sis = {f'{pl[0]}_{pl[header.index("rev")]}': pl for pl in plan}

            df_pipe = Flexibilidade(num_os).get_list_pipe()
            df_pipe = df_pipe.drop(['sys_flex', 'rev', 'time_update'], axis=1)
            plan_pipe = [[r for r in rw] for i, rw in df_pipe.iterrows()]
            h_pipe = df_pipe.columns.to_list()

            # Muda a ordem da tabela de flexibilidade
            mapa = ['atividade_sistema', 'linhas_totais', 'linhas_calculo', 'projeto', 'responsavel', 'retrabalho',
                    'liberado_F1', 'analise_F2', 'calculado_F3', 'tub_ajust_F4']
            [mapa.append(inicial) for inicial in flex]  # Acrescenta a equipe de flexibilidade à lista
            [mapa.append(item) for item in ['conexao', 'obs', 'rev', 'hyd', 'ope', 'sus', 'exp_flx', 'freq', 'notes',
                                            'link', 'id_system_flex', 'status']]
            d = dff[mapa]  # Remapeia o dataframe
            nw_ord = [[r if not (isnull(r)) and r != 'NULL' else '' for r in rw.to_list()] for i, rw in d.iterrows()]
            dict_index = {f'{r[0]}_{int(r[12])}': i - 1 for i, r in dff.iterrows()}  # Carrega o indice da linha

            plan2 = list()
            for i in nw_ord:
                plan2.append(tuple(enumerate(i)))

        else:
            plan2, dict_sis, header, eq_flex, flex, logins, plan_pipe, h_pipe, mapa, nw_ord, dict_index = [], {}, [], [], [], {}, [], [], [], [], {}

        #env = {'sis': plan2, 'os': num_os, 'dict_sis': dict_sis, 'header': header, 'eq': eq_flex, 'mo': flex, 'logins':
        #       logins, 'plan_pipe': plan_pipe, 'h_pipe': h_pipe, 'sis_fl': nw_ord, 'ordem': mapa, 'dt_in': dict_index}
        env = {'dict_sis': dict_sis, 'os': num_os, 'eq': eq_flex, 'mo': flex, 'logins':
               logins, 'header': header, 'usuarioatual': request.session['user_info']['username']}

        return render(request, 'flexibilidade/a1flx_p2_control.html', env)


class A1FlexEditar(View):
    """
    Classe do sistema de flexibilidade em que o usuário é capaz de visualizar pendências e o usuário pode criar
    requisições ao setor
    Input:
        View
    """

    @verify_user(tool='A1FlexEditar')
    def post(self, request):
        flx_edit = loads(request.POST.get('dict_edit_flx'))['dict_flx']
        num_os = request.session['num_os']  # Unico item recebido da tela get
        Flexibilidade(num_os).insert_data(flx_edit)  # Cadastra o dado editado

        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexAtualizarIdentificacaoSistema(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        IDSistema = request.POST.get('IDSistema')
        LinhasCalculadas = request.POST.get('LinhasCalculadas')
        RespCalculo = request.POST.get('RespCalculo')
        RespProjeto = request.POST.get('RespProjeto')
        Retrabalho = request.POST.get('Retrabalho')
        WSF = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=IDSistema)
        WSF.tb_wsf_calc_lines = LinhasCalculadas;
        WSF.tb_wsf_id_per_resp_analyze = TbPerson.objects.get(tb_per_id=RespCalculo)
        WSF.tb_wsf_id_per_request = TbPerson.objects.get(tb_per_id=RespProjeto)
        WSF.tb_wsf_rework = Retrabalho;
        WSF.save();
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexAtualizarHorasSistema(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        IDSistema = request.POST.get('IDSistema')
        HorasAdicionar = float(request.POST.get('HorasAdicionar'))
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        Usuario = TbPerson.objects.get(tb_per_id_ldap=request.session['user_info']['username'])
        HourExistente = TbHourPersonFlex.objects.filter(tb_hpf_id_sf=Sistema,tb_hpf_id_per=Usuario).first()
        if(HourExistente):
            HourExistente.tb_hpf_hour += HorasAdicionar;
            HourExistente.save()
        else:
            HourNV = TbHourPersonFlex(tb_hpf_id_sf=Sistema,tb_hpf_id_per=Usuario, tb_hpf_hour=HorasAdicionar)
            HourNV.save()
       
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexAtualizarTecnicoSistema(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        IDSistema = request.POST.get('IDSistema')
        ValorHyd = request.POST.get('ValorHyd')
        ValorOpe = request.POST.get('ValorOpe')
        ValorSus = request.POST.get('ValorSus')
        ValorExp = request.POST.get('ValorExp')
        ValorF1 = request.POST.get('ValorF1')
        Obs = request.POST.get('Obs')
        Notes = request.POST.get('Notes')
        Conexao = request.POST.get('Conexao')
        WSF = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=IDSistema)
        WSF.tb_wsf_hyd = ValorHyd
        WSF.tb_wsf_sus = ValorSus
        WSF.tb_wsf_ope = ValorOpe
        WSF.tb_wsf_exp = ValorExp
        WSF.tb_wsf_freq_1 = ValorF1
        WSF.tb_wsf_observ = Obs
        WSF.tb_wsf_notes = Notes
        WSF.tb_wsf_conn_sf = Conexao
        WSF.save()
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexCadastrarArquivoReport(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        file_in_memory = request.FILES['Arquivo']
        IDSistema = request.POST.get('IDSistema')
        Descricao = request.POST.get('Descricao')
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        TUTC = pytz.timezone('UTC')
        ArquivoSalvar = FilesReportFlex(tb_frf_sys=Sistema, tb_frf_desc=Descricao, tb_frf_file=file_in_memory, tb_frf_pers = Person, tb_frf_dt_up=datetime.now(TUTC))
        ArquivoSalvar.save()
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexCadastrarArquivoReport3D(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        file_in_memory = request.FILES['Arquivo']
        TaskID = request.POST.get('TaskID')
        IDSistema = request.POST.get('IDSistema')
        Descricao = "Arquivo Report 3D"
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        TUTC = pytz.timezone('UTC')
        ArquivoSalvar = FilesReportFlex(tb_frf_sys=Sistema, tb_frf_desc=Descricao, tb_frf_file=file_in_memory, tb_frf_pers = Person, tb_frf_dt_up=datetime.now(TUTC))
        ArquivoSalvar.save()
        CadArquivo3D = Limpar_E_Converter_Report3D.apply_async((ArquivoSalvar.tb_frf_id, IDSistema), task_id=TaskID);
        CadArquivo3D.wait()
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexAvancarR0R1(View):
    @verify_user(tool='A1FlexReq')
    def post(self, request):
        DiscFlex = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
        StatusF0 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Aguardando Tubulação (F0)')
        StatusF1 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Liberado para cálculo (F1)')
        StatusF2 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Em análise (F2)')
        StatusF3 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Calculado (F3)')
        StatusF4 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Tubulação ajustada (F4)')
        TUTC = pytz.timezone('UTC')
        IDSistema = request.POST.get('IDSistema')
        StatusAtual = request.POST.get('StatusAtual')
        SistemaAntigo = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        LinhasSistema = TbPipeFlex.objects.filter(tb_pf_id_sf=SistemaAntigo)

        RevNova = SistemaAntigo.tb_sf_rev + 1
        SistemaNovo = TbSystemFlex(tb_sf_name=SistemaAntigo.tb_sf_name,tb_sf_id_so=SistemaAntigo.tb_sf_id_so, tb_sf_rev=RevNova)
        SistemaNovo.save()
        TbWorkSystemAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistemaAntigo)
        WorkSystemNv = TbWorkSystemFlex(tb_wsf_id_sf=SistemaNovo, tb_wsf_conn_sf=TbWorkSystemAntigo.tb_wsf_conn_sf,
                                        tb_wsf_total_lines=TbWorkSystemAntigo.tb_wsf_total_lines,
                                        tb_wsf_calc_lines=TbWorkSystemAntigo.tb_wsf_calc_lines,
                                        tb_wsf_id_per_request=TbWorkSystemAntigo.tb_wsf_id_per_request,
                                        tb_wsf_observ=TbWorkSystemAntigo.tb_wsf_observ,
                                        tb_wsf_path_iso=TbWorkSystemAntigo.tb_wsf_path_iso,
                                        tb_wsf_path_pd2=TbWorkSystemAntigo.tb_wsf_path_pd2,
                                        tb_wsf_rework=TbWorkSystemAntigo.tb_wsf_rework,
                                        tb_wsf_id_per_resp_analyze=TbWorkSystemAntigo.tb_wsf_id_per_resp_analyze)
        WorkSystemNv.save()

        SFTF0 = TbSystemFlexTime.objects.get(tb_sft_id_st=StatusF0,tb_sft_id_sf=SistemaAntigo)
        SFTF1 = TbSystemFlexTime.objects.get(tb_sft_id_st=StatusF1,tb_sft_id_sf=SistemaAntigo)

        SystemTimeF0 = TbSystemFlexTime(tb_sft_id_st=StatusF0,
                                        tb_sft_id_sf=SistemaNovo,
                                        tb_sft_time_update=SFTF0.tb_sft_time_update)
        SystemTimeF0.save()
        SystemTimeF1 = TbSystemFlexTime(tb_sft_id_st=StatusF1,
                                        tb_sft_id_sf=SistemaNovo,
                                        tb_sft_time_update=SFTF1.tb_sft_time_update)
        SystemTimeF1.save()
        if("F2" in StatusAtual or "F3" in StatusAtual or "F4" in StatusAtual):
            SFTF2 = TbSystemFlexTime.objects.get(tb_sft_id_st=StatusF2,tb_sft_id_sf=SistemaAntigo)
            SystemTimeF2 = TbSystemFlexTime(tb_sft_id_st=StatusF2,
                                    tb_sft_id_sf=SistemaNovo,
                                    tb_sft_time_update=SFTF2.tb_sft_time_update)
            SystemTimeF2.save()


        LinhasSistema = TbPipeFlex.objects.filter(tb_pf_id_sf=SistemaAntigo)
        for linha in LinhasSistema:
            linha.tb_pf_id_sf = SistemaNovo
            linha.tb_pf_id_st = StatusF1
            linha.save()
            sttLinhasF0 = TbPipeFlexTime(tb_pft_id_st=StatusF0, tb_pft_id_pf=linha, tb_pft_time_update=SFTF0.tb_sft_time_update, tb_pft_id_so=SistemaNovo.tb_sf_id_so)
            sttLinhasF0.save()
            sttLinhasF1 = TbPipeFlexTime(tb_pft_id_st=StatusF1, tb_pft_id_pf=linha, tb_pft_time_update=SFTF1.tb_sft_time_update, tb_pft_id_so=SistemaNovo.tb_sf_id_so)
            sttLinhasF1.save()
            if("F2" in StatusAtual or "F3" in StatusAtual or "F4" in StatusAtual):
                sttLinhasF2 = TbPipeFlexTime(tb_pft_id_st=StatusF2, tb_pft_id_pf=linha, tb_pft_time_update=SFTF2.tb_sft_time_update, tb_pft_id_so=SistemaNovo.tb_sf_id_so)
                sttLinhasF2.save()
                linha.tb_pf_id_st = StatusF2
                linha.save()

        PendencyAntigo = TbPendencyFlex.objects.get(tb_pdf_id_sf=SistemaAntigo)
        Pendency = TbPendencyFlex(tb_pdf_id_sf=SistemaNovo, tb_pdf_demand=PendencyAntigo.tb_pdf_demand, tb_pdf_lines_alter=PendencyAntigo.tb_pdf_lines_alter)
        Pendency.save();

        StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="ACEITO")
        PendencylogAntigo = TbPendencyFlexLogs.objects.get(tb_pdf_log_id_pdf=PendencyAntigo)
        PendencyLog = TbPendencyFlexLogs(tb_pdf_log_id_spf=StatusPendency, tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_per_request=PendencylogAntigo.tb_pdf_log_id_per_request, tb_pdf_log_time_request=datetime.now(TUTC), tb_pdf_log_obs_request=PendencylogAntigo.tb_pdf_log_obs_request)
        PendencyLog.save()

        return JsonResponse({'dt': 'Dados Atualizados!'})

#class A1FlexAvancarR0R1(View):
#    @verify_user(tool='A1FlexReq')
#    def post(self, request):
#        DiscFlex = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
#        StatusF0 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Aguardando Tubulação (F0)')
#        StatusF1 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Liberado para cálculo (F1)')
#        StatusF2 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Em análise (F2)')
#        StatusF3 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Calculado (F3)')
#        StatusF4 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Tubulação ajustada (F4)')
#        TUTC = pytz.timezone('UTC')
#        IDSistema = request.POST.get('IDSistema')
#        StatusAtual = request.POST.get('StatusAtual')
#        SistemaAntigo = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
#        LinhasSistema = TbPipeFlex.objects.filter(tb_pf_id_sf=SistemaAntigo)
#        for linha in LinhasSistema:
#            linha.tb_pf_id_st = StatusF4
#            linha.save()
#        if("F1" in StatusAtual):
#            SystemTimeF2 = TbSystemFlexTime(tb_sft_id_st=StatusF2, tb_sft_id_sf=SistemaAntigo, tb_sft_time_update=datetime.now(TUTC))
#            SystemTimeF2.save()
#            SystemTimeF3 = TbSystemFlexTime(tb_sft_id_st=StatusF3, tb_sft_id_sf=SistemaAntigo, tb_sft_time_update=datetime.now(TUTC))
#            SystemTimeF3.save()
#            SystemTimeF4 = TbSystemFlexTime(tb_sft_id_st=StatusF4, tb_sft_id_sf=SistemaAntigo, tb_sft_time_update=datetime.now(TUTC))
#            SystemTimeF4.save()

#            for linha in LinhasSistema:
#                sttLinhasF2 = TbPipeFlexTime(tb_pft_id_st=StatusF2, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=SistemaAntigo.tb_sf_id_so)
#                sttLinhasF2.save()
#                sttLinhasF3 = TbPipeFlexTime(tb_pft_id_st=StatusF3, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=SistemaAntigo.tb_sf_id_so)
#                sttLinhasF3.save()
#                sttLinhasF4 = TbPipeFlexTime(tb_pft_id_st=StatusF4, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=SistemaAntigo.tb_sf_id_so)
#                sttLinhasF4.save()

#        if("F2" in StatusAtual):
#            SystemTimeF3 = TbSystemFlexTime(tb_sft_id_st=StatusF3, tb_sft_id_sf=SistemaAntigo, tb_sft_time_update=datetime.now(TUTC))
#            SystemTimeF3.save()
#            SystemTimeF4 = TbSystemFlexTime(tb_sft_id_st=StatusF4, tb_sft_id_sf=SistemaAntigo, tb_sft_time_update=datetime.now(TUTC))
#            SystemTimeF4.save()
#            for linha in LinhasSistema:
#                sttLinhasF3 = TbPipeFlexTime(tb_pft_id_st=StatusF3, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=SistemaAntigo.tb_sf_id_so)
#                sttLinhasF3.save()
#                sttLinhasF4 = TbPipeFlexTime(tb_pft_id_st=StatusF4, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=SistemaAntigo.tb_sf_id_so)
#                sttLinhasF4.save()

#        if("F3" in StatusAtual):
#            SystemTimeF4 = TbSystemFlexTime(tb_sft_id_st=StatusF4, tb_sft_id_sf=SistemaAntigo, tb_sft_time_update=datetime.now(TUTC))
#            SystemTimeF4.save()
#            for linha in LinhasSistema:
#                sttLinhasF4 = TbPipeFlexTime(tb_pft_id_st=StatusF4,tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC),tb_pft_id_so=SistemaAntigo.tb_sf_id_so)
#                sttLinhasF4.save()
        

#        RevNova = SistemaAntigo.tb_sf_rev + 1
#        Sistema = TbSystemFlex(tb_sf_name=SistemaAntigo.tb_sf_name,tb_sf_id_so=SistemaAntigo.tb_sf_id_so, tb_sf_rev=RevNova)
#        Sistema.save()
#        TbWorkSystemAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistemaAntigo)
#        WorkSystemNv = TbWorkSystemFlex(tb_wsf_id_sf=Sistema, tb_wsf_conn_sf=TbWorkSystemAntigo.tb_wsf_conn_sf,
#                                        tb_wsf_total_lines=TbWorkSystemAntigo.tb_wsf_total_lines,
#                                        tb_wsf_calc_lines=TbWorkSystemAntigo.tb_wsf_calc_lines,
#                                        tb_wsf_id_per_request=TbWorkSystemAntigo.tb_wsf_id_per_request,
#                                        tb_wsf_observ=TbWorkSystemAntigo.tb_wsf_observ,
#                                        tb_wsf_path_iso=TbWorkSystemAntigo.tb_wsf_path_iso,
#                                        tb_wsf_path_pd2=TbWorkSystemAntigo.tb_wsf_path_pd2,
#                                        tb_wsf_rework=TbWorkSystemAntigo.tb_wsf_rework,
#                                        tb_wsf_id_per_resp_analyze=TbWorkSystemAntigo.tb_wsf_id_per_resp_analyze)
#        WorkSystemNv.save()
#        SystemTimeF0 = TbSystemFlexTime(tb_sft_id_st=StatusF0,
#                                        tb_sft_id_sf=Sistema,
#                                        tb_sft_time_update=datetime.now(TUTC))
#        SystemTimeF0.save()
#        SystemTimeF1 = TbSystemFlexTime(tb_sft_id_st=StatusF1,
#                                        tb_sft_id_sf=Sistema,
#                                        tb_sft_time_update=datetime.now(TUTC))
#        SystemTimeF1.save()
#        SystemTimeF2 = TbSystemFlexTime(tb_sft_id_st=StatusF2,
#                                        tb_sft_id_sf=Sistema,
#                                        tb_sft_time_update=datetime.now(TUTC))
#        SystemTimeF2.save()

#        LinhasSistema = TbPipeFlex.objects.filter(tb_pf_id_sf=SistemaAntigo)

#        for linha in LinhasSistema:
#            linha.tb_pf_id_sf = Sistema
#            linha.tb_pf_id_st = StatusF2
#            linha.save()
#            sttLinhasF0 = TbPipeFlexTime(tb_pft_id_st=StatusF0, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=Sistema.tb_sf_id_so)
#            sttLinhasF0.save()
#            sttLinhasF1 = TbPipeFlexTime(tb_pft_id_st=StatusF1, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=Sistema.tb_sf_id_so)
#            sttLinhasF1.save()
#            sttLinhasF2 = TbPipeFlexTime(tb_pft_id_st=StatusF2, tb_pft_id_pf=linha, tb_pft_time_update=datetime.now(TUTC), tb_pft_id_so=Sistema.tb_sf_id_so)
#            sttLinhasF2.save()

#        PendencyAntigo = TbPendencyFlex.objects.get(tb_pdf_id_sf=SistemaAntigo)
#        Pendency = TbPendencyFlex(tb_pdf_id_sf=Sistema, tb_pdf_demand=PendencyAntigo.tb_pdf_demand, tb_pdf_lines_alter=PendencyAntigo.tb_pdf_lines_alter)
#        Pendency.save();

#        StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="ACEITO")
#        PendencylogAntigo = TbPendencyFlexLogs.objects.get(tb_pdf_log_id_pdf=PendencyAntigo)
#        PendencyLog = TbPendencyFlexLogs(tb_pdf_log_id_spf=StatusPendency, tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_per_request=PendencylogAntigo.tb_pdf_log_id_per_request, tb_pdf_log_time_request=datetime.now(TUTC), tb_pdf_log_obs_request=PendencylogAntigo.tb_pdf_log_obs_request)
#        PendencyLog.save()



#        return JsonResponse({'dt': 'Dados Atualizados!'})


class A1FlexCriarRequisicao(View):
    @verify_user(tool='A1FlexReq')
    def post(self, request):
<<<<<<< HEAD
        num_os = request.POST.get('os')  # Unico item recebido da tela get
        login = request.session['user_info']['username']
        dict_req = []
        ctrl = request.session['user_info']['A1FlexReq']
        ctrl = 3

        if ctrl == 3:  # Vai para tela do requisitor
            df = PendFlex(num_os).list_pend_flex_to_flex(Person=login)
            # df = PendFlex(num_os).list_pend_flex_to_person(request.session['user_info']['username'])  # Dataframe com os dados das pendências## se ctrl=0 e se a pessoa estiver na ferramenta como usuário
=======
        TUTC = pytz.timezone('UTC')
        DiscFlex = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
        StatusF0 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Aguardando Tubulação (F0)')
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        PersonProjeto = TbPerson.objects.get(tb_per_id=request.POST.get('RespProj'))
        ArquivoIsometrico = request.FILES['ArquivoIsometrico']
        ArquivoCII = request.FILES['ArquivoCII']
        IDSistema = request.POST.get('IDSistema')
        Retrabalho = request.POST.get('Retrabalho')
        Observacao = request.POST.get('Observacao')
        LinhasRevisar = json.loads(request.POST.get("LinhasRevisar"))
        StatusReq = request.POST.get('StatusReq')
        SistemaAntigo = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        if(StatusReq == "Requisição REPROVADA pela Flexibilidade"):
            Pendency = TbPendencyFlex.objects.get(tb_pdf_id_sf=SistemaAntigo)
            Pendency.tb_pdf_path_iso=ArquivoIsometrico
            Pendency.tb_pdf_path_pd2 = ArquivoCII
            Pendency.save()
            StatusPendencyRej = TbStatusPendencyFlex.objects.get(tb_spf_name="REJEITADO")
            StatusPendencyNv = TbStatusPendencyFlex.objects.get(tb_spf_name="NOVO")
            PendencyLog = TbPendencyFlexLogs.objects.get(tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_spf=StatusPendencyRej)
            PendencyLog.tb_pdf_log_id_per_request=PersonProjeto 
            PendencyLog.tb_pdf_log_time_request=datetime.now(TUTC)
            PendencyLog.tb_pdf_log_obs_request=Observacao
            PendencyLog.tb_pdf_log_id_spf = StatusPendencyNv
            PendencyLog.save()
            TbWorkSystemAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistemaAntigo)
            TbWorkSystemAntigo.tb_wsf_path_iso.delete()
            TbWorkSystemAntigo.tb_wsf_path_pd2.delete()
            TbWorkSystemAntigo.tb_wsf_calc_lines=len(LinhasRevisar)
            TbWorkSystemAntigo.tb_wsf_id_per_request=PersonProjeto
            TbWorkSystemAntigo.tb_wsf_observ=Observacao
            TbWorkSystemAntigo.tb_wsf_path_iso=ArquivoIsometrico
            TbWorkSystemAntigo.tb_wsf_path_pd2=ArquivoCII
            TbWorkSystemAntigo.tb_wsf_rework=Retrabalho
            TbWorkSystemAntigo.save()
            TbSystemFlexTime.objects.filter(tb_sft_id_sf=SistemaAntigo).delete()
            SystemTime = TbSystemFlexTime(tb_sft_id_st=StatusF0,
                                          tb_sft_id_sf=SistemaAntigo,
                                          tb_sft_time_update=datetime.now(TUTC))
            SystemTime.save()
        elif(StatusReq == "Aguardando Tubulação" and SistemaAntigo.tb_sf_rev==0):
            TbWorkSystemAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistemaAntigo)
            TbWorkSystemAntigo.tb_wsf_id_per_request=PersonProjeto
            TbWorkSystemAntigo.tb_wsf_observ=Observacao
            TbWorkSystemAntigo.tb_wsf_path_iso=ArquivoIsometrico
            TbWorkSystemAntigo.tb_wsf_path_pd2=ArquivoCII
            TbWorkSystemAntigo.tb_wsf_rework=Retrabalho
            TbWorkSystemAntigo.save()

            Pendency = TbPendencyFlex(tb_pdf_id_sf=SistemaAntigo, tb_pdf_demand=Retrabalho, tb_pdf_lines_alter=' '.join(str(e) for e in LinhasRevisar))
            Pendency.save();

            StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="NOVO")
            PendencyLog = TbPendencyFlexLogs(tb_pdf_log_id_spf=StatusPendency, tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_per_request=PersonProjeto, tb_pdf_log_time_request=datetime.now(TUTC), tb_pdf_log_obs_request=Observacao)
            PendencyLog.save()
>>>>>>> devel
        else:
            RevNova = SistemaAntigo.tb_sf_rev + 1
            Sistema = TbSystemFlex(tb_sf_name=SistemaAntigo.tb_sf_name,tb_sf_id_so=SistemaAntigo.tb_sf_id_so, tb_sf_rev=RevNova)
            Sistema.save()
            TbWorkSystemAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistemaAntigo)
            WorkSystemNv = TbWorkSystemFlex(tb_wsf_id_sf=Sistema, tb_wsf_conn_sf=TbWorkSystemAntigo.tb_wsf_conn_sf,
                                            tb_wsf_total_lines=TbWorkSystemAntigo.tb_wsf_total_lines,
                                            tb_wsf_calc_lines=len(LinhasRevisar),
                                            tb_wsf_id_per_request=PersonProjeto,
                                            tb_wsf_observ=Observacao,
                                            tb_wsf_path_iso=ArquivoIsometrico,
                                            tb_wsf_path_pd2=ArquivoCII,
                                            tb_wsf_rework=Retrabalho)
            WorkSystemNv.save()
            SystemTime = TbSystemFlexTime(tb_sft_id_st=StatusF0,
                                          tb_sft_id_sf=Sistema,
                                          tb_sft_time_update=datetime.now(TUTC))
            SystemTime.save()

            LinhasSistema = TbPipeFlex.objects.filter(tb_pf_id_sf=SistemaAntigo)

            for linha in LinhasSistema:
                linha.tb_pf_id_sf = Sistema
                linha.save()

            Pendency = TbPendencyFlex(tb_pdf_id_sf=Sistema, tb_pdf_demand=Retrabalho, tb_pdf_lines_alter=' '.join(str(e) for e in LinhasRevisar))
            Pendency.save();

            StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="NOVO")
            PendencyLog = TbPendencyFlexLogs(tb_pdf_log_id_spf=StatusPendency, tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_per_request=PersonProjeto, tb_pdf_log_time_request=datetime.now(TUTC), tb_pdf_log_obs_request=Observacao)
            PendencyLog.save()
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexAtualizarRequisicao(View):
    @verify_user(tool='A1FlexReq')
    def post(self, request):
        StatusF1 = TbStatus.objects.get(tb_st_work_status="Liberado para cálculo (F1)")
        StatusF1R = TbStatus.objects.get(tb_st_work_status="Para revisão (F1.1)")
        TUTC = pytz.timezone('UTC')
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        Observacao = request.POST.get('Observacao')
        IDSistema = request.POST.get('IDSistema')
        Operacao = request.POST.get('Operacao')
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        Pendency = TbPendencyFlex.objects.get(tb_pdf_id_sf=Sistema)
        StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="NOVO")
        PendencyLog = TbPendencyFlexLogs.objects.get(tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_spf=StatusPendency)
        if(Operacao == "Rejeitar"):
            StatusPendencyRej = TbStatusPendencyFlex.objects.get(tb_spf_name="REJEITADO")
        elif(Operacao == "Aceitar"):
            StatusPendencyRej = TbStatusPendencyFlex.objects.get(tb_spf_name="ACEITO")
            if(Pendency.tb_pdf_lines_alter):
                IDSLinhas = Pendency.tb_pdf_lines_alter.split(" ")
                for idln in IDSLinhas:
                    LinhaAlterar = TbPipeFlex.objects.get(tb_pf_id=idln)
                    if(Sistema.tb_sf_rev <= 1):
                        LinhaAlterar.tb_pf_id_st = StatusF1
                        sttLinhas = TbPipeFlexTime(tb_pft_id_st=StatusF1, 
                                                   tb_pft_id_pf=LinhaAlterar,
                                                   tb_pft_time_update=datetime.now(TUTC),
                                                   tb_pft_id_so=Sistema.tb_sf_id_so)
                        sttLinhas.save()
                    else:
                        LinhaAlterar.tb_pf_id_st = StatusF1R
                        sttLinhas = TbPipeFlexTime(tb_pft_id_st=StatusF1R, 
                                                   tb_pft_id_pf=LinhaAlterar,
                                                   tb_pft_time_update=datetime.now(TUTC),
                                                   tb_pft_id_so=Sistema.tb_sf_id_so)
                        sttLinhas.save()
                    LinhaAlterar.save()

            if(Sistema.tb_sf_rev <= 1):
                    SFT = TbSystemFlexTime(tb_sft_id_st=StatusF1, tb_sft_id_sf=Sistema, tb_sft_time_update=datetime.now(TUTC))
                    SFT.save();
            else:
                SFT = TbSystemFlexTime(tb_sft_id_st=StatusF1R, tb_sft_id_sf=Sistema, tb_sft_time_update=datetime.now(TUTC))
                SFT.save();
        
        PendencyLog.tb_pdf_log_id_spf = StatusPendencyRej
        PendencyLog.tb_pdf_log_obs_solver = Observacao
        PendencyLog.tb_pdf_log_id_per_solver = Person
        PendencyLog.tb_pdf_log_time_solver=datetime.now(TUTC)
        PendencyLog.save()

        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexComentariosAtendidosRequisicao(View):
    @verify_user(tool='A1FlexReq')
    def post(self, request):
        StatusF3 = TbStatus.objects.get(tb_st_work_status="Calculado (F3)")
        StatusF4 = TbStatus.objects.get(tb_st_work_status="Tubulação ajustada (F4)")
        TUTC = pytz.timezone('UTC')
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        IDSistema = request.POST.get('IDSistema')
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        Pendency = TbPendencyFlex.objects.get(tb_pdf_id_sf=Sistema)
        StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="ACEITO")
        PendencyLog = TbPendencyFlexLogs.objects.get(tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_spf=StatusPendency)
        StatusPendencyAtendido = TbStatusPendencyFlex.objects.get(tb_spf_name="ATENDIDO")
        PendencyLog.tb_pdf_log_id_spf = StatusPendencyAtendido;
        PendencyLog.save();
        SystemTime = TbSystemFlexTime(tb_sft_id_st=StatusF4,
                                          tb_sft_id_sf=Sistema,
                                          tb_sft_time_update=datetime.now(TUTC))
        SystemTime.save()
        LinhasSistema = TbPipeFlex.objects.filter(tb_pf_id_sf=Sistema)

        if(Sistema.tb_sf_rev == 1):
            SistemaR0Teste = TbSystemFlex.objects.filter(tb_sf_name=Sistema.tb_sf_name, tb_sf_id_so=Sistema.tb_sf_id_so, tb_sf_rev=0).first()
            if(SistemaR0Teste):
                StatusF4 = TbStatus.objects.filter(tb_st_work_status='Tubulação ajustada (F4)', tb_st_id_disc=3).first()
                TesteF4 = TbSystemFlexTime.objects.filter(tb_sft_id_st=StatusF4, tb_sft_id_sf=SistemaR0Teste)
                if(len(TesteF4) == 0): ##Testa se existe algum sistema em R0 com status F4, se não existir, altera o status junto com o R1
                    SystemTimeR0 = TbSystemFlexTime(tb_sft_id_st=StatusF4,
                                          tb_sft_id_sf=SistemaR0Teste,
                                          tb_sft_time_update=datetime.now(TUTC))
                    SystemTimeR0.save()


        for linha in LinhasSistema:
            linha.tb_pf_id_st=StatusF4
            linha.save()
            sttLinhas = TbPipeFlexTime(tb_pft_id_st=StatusF4, 
                                        tb_pft_id_pf=linha,
                                        tb_pft_time_update=datetime.now(TUTC),
                                        tb_pft_id_so=Sistema.tb_sf_id_so)
            sttLinhas.save()
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexExcluirArquivoReport(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        IDArquivo = request.POST.get('IDArquivo')
        Arquivo = FilesReportFlex.objects.get(tb_frf_id=IDArquivo)
        Arquivo.tb_frf_file.delete()
        Arquivo.delete()
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexP2DownloadArquivoReport(View):
    def get(self, request, IDArquivo):
        Arquivo = FilesReportFlex.objects.get(tb_frf_id=IDArquivo)
        Caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/" + str(Arquivo.tb_frf_file)
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline; filename=' + os.path.basename(Caminho)
                return response
        raise Http404

class A1FlexP2DownloadIsometricoSistema(View):
    def get(self, request, IDSistema):
        WSF = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=IDSistema)
        Caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/" + str(WSF.tb_wsf_path_iso)
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline; filename=' + os.path.basename(Caminho)
                return response
        raise Http404

class A1FlexP2DownloadCIISistema(View):
    def get(self, request, IDSistema):
        WSF = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=IDSistema)
        Caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/" + str(WSF.tb_wsf_path_pd2)
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline; filename=' + os.path.basename(Caminho)
                return response
        raise Http404

class A1Flex_AtualizarRemark(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        IDPipeFlex = request.POST.get('IDPipe')
        NovoRemark = request.POST.get('NovoRemark')
        br_tz = pytz.timezone('America/Sao_Paulo')
        Linha = TbPipeFlex.objects.get(tb_pf_id=IDPipeFlex)
        Linha.tb_pf_remark = NovoRemark;
        Linha.save();
        Historico = TbPipeFlexHistory()
        Historico.PipeFlex = Linha
        Historico.NomeLinha = Linha.tb_pf_tag_flex
        Historico.Sistema = Linha.tb_pf_id_sf.tb_sf_name
        Historico.TemperaturaProjeto = Linha.tb_pf_design_temperature
        Historico.TemperaturaOperacao = Linha.tb_pf_operation_temperature
        Historico.PressaoProjeto = Linha.tb_pf_design_pressure
        Historico.PressaoOperacao = Linha.tb_pf_operation_pressure
        Historico.PressaoHidrostatica = Linha.tb_pf_test_pressure
        Historico.Remark = Linha.tb_pf_remark
        Historico.Area = Linha.tb_pf_area
        Historico.Responsavel = Person
        Historico.DataAlteracao = datetime.now(br_tz)
        Historico.save()
     

        return JsonResponse({'dt': 'Dados Atualizados!'})


class A1FlexControleOSView(View):
    """
    Página para definição do status das OS(somente leitura, editável ou Desabilitada)
    """

    @verify_user(tool='A1FlexControleOS')
    def get(self, request):
        return render(request, 'flexibilidade/a1flx_p2_controle_os.html')

    @verify_user(tool='A1FlexControleOS')
    def post(self, request):
        Operacao = request.POST.get('Operacao')
        if Operacao == 'CadastrarOS':
            IDOS = request.POST.get('IDOS')
            OS = TbServiceOrder.objects.get(tb_so_id=IDOS)
            SOStatus = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Desabilitada')
            if(len(TbFlexActiveSO.objects.filter(tb_faso_os=OS)) == 0):
                ActiveSO = TbFlexActiveSO(tb_faso_os=OS, tb_faso_id_stt_os=SOStatus)
                ActiveSO.save()
        elif Operacao == 'AlterarStatusOS':
            IDOSActive = request.POST.get('IDOSActive')
            IDStatusNovo = request.POST.get('IDStatusNovo')
            SOStatus = TbFlexSoStatus.objects.get(tb_flex_so_st_id=IDStatusNovo)
            ActiveSO = TbFlexActiveSO.objects.get(tb_faso_id=IDOSActive)
            ActiveSO.tb_faso_id_stt_os=SOStatus
            ActiveSO.save()
        elif Operacao == 'CadastrarUsuario':
            IDOSActive = request.POST.get('IDOSActive')
            IDUsuario = request.POST.get('IDUsuario')
            Usr = TbPerson.objects.get(tb_per_id=IDUsuario)
            ActiveSO = TbFlexActiveSO.objects.get(tb_faso_id=IDOSActive)
            TbFlexUserOSAdd = TbFlexUserOS(tb_flx_uos_user=Usr, tb_flx_uos_aos_id=ActiveSO)
            TbFlexUserOSAdd.save()
        elif Operacao == 'ExcluirUsuario':
            IDOSActive = request.POST.get('IDOSActive')
            IDUsuario = request.POST.get('IDUsuario')
            Usr = TbPerson.objects.get(tb_per_id=IDUsuario)
            ActiveSO = TbFlexActiveSO.objects.get(tb_faso_id=IDOSActive)
            TbFlexUserOS.objects.filter(tb_flx_uos_user=Usr, tb_flx_uos_aos_id=ActiveSO).delete()
        return JsonResponse({'response': 'Response!'})

class A1FlexReq(View):
    """
    Página para criação de requisições ao setor de flexibilidade
    """

    @verify_user(tool='A1FlexReq')
    def get(self, request):
        list_os_nv = []
        Usuario = TbPerson.objects.get(tb_per_id_ldap=request.session['user_info']['username'])
        ActiveOSsUsuario = TbFlexUserOS.objects.filter(tb_flx_uos_user=Usuario).order_by("tb_flx_uos_aos_id__tb_faso_os__tb_so_num")
        StatusEditavel = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Editável')
        StatusSL = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Desabilitada')
        for OS in ActiveOSsUsuario:
            if(OS.tb_flx_uos_aos_id.tb_faso_id_stt_os != StatusSL):
                list_os_nv.append({"num": OS.tb_flx_uos_aos_id.tb_faso_os.tb_so_num, "Status":OS.tb_flx_uos_aos_id.tb_faso_id_stt_os.tb_flex_so_st_stt })
        return render(request, 'flexibilidade/a1flx_p2_os_control.html', {'list_os': list_os_nv})

    @verify_user(tool='A1FlexReq')
    def post(self, request):
        num_os = request.POST.get('os')  # Unico item recebido da tela get
        login = request.session['user_info']['username']
        dict_req = []
        ctrl = request.session['user_info']['A1FlexReq']
        #ctrl = 3

        #if ctrl == 3:  # Vai para tela do requisitor
        #    df = PendFlex(num_os).list_pend_flex_to_flex(Person=login)
        #    # df = PendFlex(num_os).list_pend_flex_to_person(request.session['user_info']['username'])  # Dataframe com os dados das pendências## se ctrl=0 e se a pessoa estiver na ferramenta como usuário
        #else:
        #    df = PendFlex(num_os).list_pend_flex_to_flex()  # Dataframe com os dados das pendências## se ctrl=0 e se a pessoa estiver na ferramenta como usuário

        #df['data_requerimento'] = [f"{i.day}/{i.month}/{i.year} {i.hour}:{i.minute}" if (i is not NaT) else None for i in df['data_requerimento']]

        #df['data_solver'] = [f"{i.day}/{i.month}/{i.year} {i.hour}:{i.minute}" if (i is not NaT and i is not None) else None for i in df['data_solver']]
        ## weba1.flexibilidade.utils.Flexibilidade.list_pend_flex_to_flex() se ctrl == 0 se a pessoa estiver na ferramenta mas como guest
        ## weba1.flexibilidade.utils.Flexibilidade.get_list_pipe() se ctrl == 1
        #df_pipe = Flexibilidade(num_os).get_list_pipe()

        #if not (df_pipe.empty):  # Se o dataframe não estiver vazio
        #    # Cria tabela de pipes para envio de requisições da flexibilidade
        #    df_pipe = df_pipe.drop(['sys_flex', 'time_update'], axis=1)
        #    plan_pipe = [[r for r in rw] for i, rw in df_pipe.iterrows()]
        #    header_pipe = df_pipe.columns.to_list()
        #    last_rev = {rw[0]: rw[1] for i, rw in df_pipe.iterrows()}

        #    all_login = Flexibilidade(num_os).get_list_person_flex(True)  # Todos os logins cadastrados em noss DB
        #    logins = {log[2]: log[1] for i, log in all_login.iterrows()}  # Dicionário onde chave são as iniciais e

        #    # Cria uma lista em forma de planilha iterável no HTML do front-end
        #    plan = [[r if not (isnull(r)) and r != 'NULL' else int(r) if (
        #                not (isnull(r)) and r != 'NULL' and (type(r) == float)) else '' for r in row.to_list()] for
        #            i, row in df.iterrows()]

        #    header = df.columns.to_list()  # Cria uma variável com a header da tabela

        #    # Formata o dataframe para transformar em dicionário
        #    df = df.drop(['id_pend_log', 'demanda', 'nome_requerente', 'data_requerimento',
        #                  'obs_requerimento', 'data_solver', 'obs_solver', 'resultado_requisicao'], axis=1)

        #    if ctrl != 3:
        #        for i in plan:
        #            if i[-1] == 'NOVO':
        #                dict_req.append(i)
        #    else:
        #        for i in plan:
        #            dict_sys_status = {sys[0]: sys[11] for i, sys in df_pipe.iterrows()}
        #            if i[1] in dict_sys_status:
        #                if i[-1] == 'ACEITO' and dict_sys_status[i[1]] == 'Calculado (F3)':
        #                    dict_req.append(i)

        #    dict_pipe = {f'{rw[0]}_{rw[1]}': rw[10] for i, rw in df_pipe.iterrows()}
        #else:  # Se não há requisição ainda para a OS em questão, retorna listas e dicionários vazios
        #    plan, header, plan_pipe, header_pipe, dict_req, last_rev, dict_pipe = [], [], [], [], {}, {}, {}

        #dados = {'sis': plan, 'header': header, 'lvl_ctrl': ctrl, 'dict_req': dict_req, 'os': num_os, 'log': login,
        #         'last_rev': last_rev, 'plan_pipe': plan_pipe, 'header_pipe': header_pipe, 'dict_pipe': dict_pipe, 'ctrl': ctrl}
        #request.session['dict_pipe'] = dict_pipe  # Salva o dicionário de requisições na sessão
        #request.session['os'] = num_os  # Salva o numero da OS na sessão
        dados = {'os': num_os, 'ctrl': ctrl}
        request.session['os'] = num_os  # Salva o numero da OS na sessão
        return render(request, 'flexibilidade/a1flx_p2_requisicoes.html', dados)


def avanca_status(request):
    system = loads(request.POST.get('dict_edit_flx'))['dict_flx']
    os_num = request.session['num_os']
    if system:
        sys_split = system.split('_')
        os = TbServiceOrder.objects.get(tb_so_num=os_num)
        obj_sys_flex = TbSystemFlex.objects.get(tb_sf_name=sys_split[0], tb_sf_rev=sys_split[1], tb_sf_id_so=os)
        result = Flexibilidade(os_num).status_foward(obj_sys_flex.tb_sf_id)
    else:
        result = 'Sistema inválido'
    return JsonResponse({'dt': result})


class A1FlexAtualizarReq(View):
    """
    Classe do sistema de flexibilidade em que o usuário é capaz de alterar ou criar novas linhas no sistema de controle
    requisições ao setor
    Input:
        View
    """

    @verify_user(tool='A1FlexAtualizar')
    def post(self, request):
        RespostasOK = ['Pendência Aceita!', 'Houve um erro na inserção da pendência anterior, foi criado uma nova pendência!', 'Pendencia inserida com sucesso!']
        # Carrega a OS e cria um dicionário com as requisição de flexibilidade em forma de métodos
        os = str(request.session.get('os'))
        OSDB = TbServiceOrder.objects.get(tb_so_num=os)
        dict_req = request.session.get('dict_pipe')
        PendFL=PendFlex(os);
        dict_req_flex = {'Atualizar': PendFL.request_flex_request, 'aceita_rejeita': PendFL.solver_flex, 'finaliza_sis': PendFL.request_flex_final}
        if 'LinhasRevisar' in request.POST:
            LinhasRevisar = json.loads(request.POST.get("LinhasRevisar"))
        # Carrega a variável de requisição, transforma em tupla e chama a respectiva função
        if 'observacao' in request.POST.keys():  # Caso especial, envolve arquivos
            sis = [str(request.POST.get(key)) for key in ['sistema', 'revisao']]
            req = [dict_req[f'{sis[0]}_{sis[1]}']]  # Cria lista de requisição iniciando com o id do sistema de flex
            base_flex = '//carvalho/eng/APL/FLEX/SISTEMA_REQ'  # Caminho base dos sistemas de requisição

            for tp in ['arq-iso', 'arq-pd2']:  # Para cada tipo de arquivo enviado
                arq = upload(request.FILES.getlist(tp))  # Recebe o arquivo do formulário na requisição AJAX
                dest_arq = ospath.join(base_flex, f'OS_{os}', f'Sistema_{sis[0]}', f'Rev_{sis[1]}', tp.split("-")[1].upper(), ospath.basename(arq))
                copy_arq(arq, dest_arq)  # Copia o arquivo das pasta tempo ao arquivo de destino
                req.append(dest_arq.replace('//carvalho/eng/', 'P:/').replace('\\', '/'))  # Acrescenta à lista de requisição os arquivos ISO e PD2

            req.append(request.POST.get('observacao'))  # Anexa o campo observação à requisição de flexibilidade
            requisicao = 'Atualizar'
            req.append('FLEXIBILIDADE')  # Acrescenta à lista de requisição o propósito dessa requisição
            req.append(request.session['user_info']['username'])
        else:
            dict_ajax = loads(request.POST.get('dict_req_flx'))
            req = dict_ajax['list_req']
            requisicao = dict_ajax['tipo_req']
        TotalLinhasCalcular = 0;
<<<<<<< HEAD
=======
        br_tz = pytz.timezone('America/Sao_Paulo')
>>>>>>> devel
        resultado = dict_req_flex[requisicao](tuple(req))
        if(resultado in RespostasOK):
            for Linha in LinhasRevisar:
                if(Linha['Operacao']=='Revisar Linha'):
                    LinBD = TbPipeFlex.objects.filter(tb_pf_id=Linha['IDLinha']).first()
                    if(LinBD):
                        Disc = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
                        Stt = TbStatus.objects.get(tb_st_id_disc=Disc, tb_st_work_status="Para revisão (F1)")
                        LinBD.tb_pf_id_st = Stt
                        LinBD.save()
                elif (Linha['Operacao'] == 'Calculo Novo'):
                    LinBD = TbPipeFlex.objects.filter(tb_pf_id=Linha['IDLinha']).first()
                    if (LinBD):
                        Disc = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
                        Stt = TbStatus.objects.get(tb_st_id_disc=Disc, tb_st_work_status="Liberado para cálculo (F1)")
                        LinBD.tb_pf_id_st = Stt
                        LinBD.save()
                else:
                    LinBD = TbPipeFlex.objects.filter(tb_pf_id=Linha['IDLinha']).first()
                    if (LinBD):
                        Disc = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
                        Stt = TbStatus.objects.get(tb_st_id_disc=Disc, tb_st_work_status="Tubulação ajustada (F4)")
                        LinBD.tb_pf_id_st = Stt
                        LinBD.save()
        if 'LinhasRevisar' in request.POST:
            for Linha in LinhasRevisar:
                if (Linha['Operacao'] == 'Revisar Linha' or Linha['Operacao'] == 'Calculo Novo'):
                    TotalLinhasCalcular += 1
            if(len(LinhasRevisar)>0):
                LinBD = TbPipeFlex.objects.filter(tb_pf_id=LinhasRevisar[0]['IDLinha']).first()
                if(LinBD):
                    TBWSF = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=LinBD.tb_pf_id_sf)
                    TBWSF.tb_wsf_calc_lines = TotalLinhasCalcular
                    TBWSF.save()

        return JsonResponse({'response': resultado})

class A1FlexP2CadastrarSistemas(View):
    @verify_user(tool='A1FlexAtualizar')
    def get(self, request, OS):
        context = {}
<<<<<<< HEAD
        OSs = TbServiceOrder.objects.filter(tb_so_status__icontains='ativo').order_by('-tb_so_num')
        context["OSs"]=OSs

        # OS = TbServiceOrder.objects.get(tb_so_num=2121)
        # print(OS)
        # Linhas = TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OS)
        # QTD = len(Linhas)
        # print(QTD)
        # cont = 0;
        # for lin in Linhas:
        #     cont+=1;
        #     print(cont,'/',QTD)
        #     IDSIS = lin.tb_pf_id_sf
        #     StatusSis = TbSystemFlexTime.objects.filter(tb_sft_id_sf=IDSIS).first()
        #     if(StatusSis):
        #         lin.tb_pf_id_st = StatusSis.tb_sft_id_st;
        # TbPipeFlex.objects.bulk_update(Linhas, fields=['tb_pf_id_st'])


        # L1 = "3141-AVS-0031-T-14-15L44"
        # L2 = "3141-AVS-0017-T-12-15L44"
        # AchouIgual = True
        # ratio = 1
        # ratioTst = SequenceMatcher(None, L1, L2).ratio()
        # while(ratio > ratioTst):
        #         ratio -= 0.01
        # print(ratio)
        return render(request, 'flexibilidade/a1flx_p2_cadastro_sistemas.html', context=context)

    @verify_user(tool='A1FlexAtualizar')
    def post(self, request):
=======
        list_os_nv = []
        Usuario = TbPerson.objects.get(tb_per_id_ldap=request.session['user_info']['username'])
        ActiveOSsUsuario = TbFlexUserOS.objects.filter(tb_flx_uos_user=Usuario).order_by("tb_flx_uos_aos_id__tb_faso_os__tb_so_num")
        StatusEditavel = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Editável')
        for ActOS in ActiveOSsUsuario:
            if(ActOS.tb_flx_uos_aos_id.tb_faso_id_stt_os == StatusEditavel and ActOS.tb_flx_uos_aos_id.tb_faso_os.tb_so_num==OS):
                list_os_nv.append(ActOS.tb_flx_uos_aos_id.tb_faso_os)
        OSsFiltradas = list_os_nv
        context["OSs"]=OSsFiltradas
        context["os"]=OS
        if(len(OSsFiltradas)==0):
             return render(request, 'error.html')
        return render(request, 'flexibilidade/a1flx_p2_cadastro_sistemas.html', context=context)

    @verify_user(tool='A1FlexAtualizar')
    def post(self, request, OS):
>>>>>>> devel
        if (request.POST.get('DadosArquivo')):
            if 'Arquivo' in request.FILES:
                file_in_memory = request.FILES['Arquivo']
                ValidacaoArquivo = ValidacaoCadastroSistemas(file_in_memory);
                IDOS = request.POST.get('IDOS')
                DadosArquivo = ValidacaoArquivo.DadosArquivo(IDOS);
                response_data = {}
                response_data['Dados'] = DadosArquivo
                return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )
        if(request.POST.get('Validar')):
            if 'Arquivo' in request.FILES:
                file_in_memory = request.FILES['Arquivo']
                IDOS = request.POST.get('IDOS')
                TaskID = request.POST.get('TaskID')
                DadosDoArquivo = ConverterDadosArquivo(file_in_memory)
                ValidacaoArquivo = RetornarDadosArquivo.apply_async((DadosDoArquivo, IDOS), task_id=TaskID);
                response_data = {}
                response_data['result'] = 'Create post successful!'
                response_data['Erros'] = ValidacaoArquivo.wait()
                 #response_data['Linhas'] = ValidacaoArquivo.InfoLinhas
                return HttpResponse(
                    json.dumps(response_data),
                    content_type="application/json"
                )

        if ("Aplicar" in request.POST):
            Dados = json.loads(request.POST.get('Itens'))
            TaskID = request.POST.get('TaskID')
            IDOS = request.POST.get('IDOS')
            Erros = AjustarLinhas.apply_async((Dados, request.session['user_info']['username'], IDOS), task_id=TaskID);
            response_data = {}
            response_data['result'] = 'Create post successful!'
            response_data['Erros'] = Erros.wait();
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )


class A1FlexP2DownloadTemplateCadastroAtividades(View):
    def get(self, request):
        Caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/Tabelas/Tabela_Padrão_Cadastro_Sistemas.xlsx"
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                response['Content-Disposition'] = 'inline; filename=' + os.path.basename(Caminho)
                return response
        raise Http404

class A1FlexControleSistemas(View):

    @verify_user(tool='A1FlexCtrl')
    def get(self, request):
        # Cria a lista com as OS em questão, que não se repitam e estejam associadas a algum sistema de flexibilidade
        acesso = request.session['user_info']['A1FlexCtrl']
        if acesso == 1:  # Apenas admins desenvolvedores podem usar esse funcionalidade
            list_obj_os = TbServiceOrder.objects.filter()
            list_os = [os.tb_so_num for os in list_obj_os]
            return render(request, 'flexibilidade/a1flx_p2_os_control.html', {'list_os': list_os})
        else:
            return render(request, 'error.html')

    def post(self, request):
        request.session['num_os'] = request.POST.get('os')
        return render(request, 'flexibilidade/a1flx_p2_insere_sistema.html')


def insert_archive(request):
    path = upload([file for key, file in request.FILES.items()])
    num_os = request.session['num_os']
    if num_os:
        flex = Flexibilidade(num_os)
        flex.import_system(path)
        flex.import_lines(path)
        flex.insert_first_hour()
    return JsonResponse({'response': 'Response!'})


class A1FlexDash(View):

    @verify_user(tool='A1FlexDash')
    def get(self, request):
        # Cria a lista com as OS em questão, que não se repitam e estejam associadas a algum sistema de flexibilidade
        acesso = request.session['user_info']['A1FlexDash']
        if acesso < 3:
            list_os_nv = []
            ActiveOSsUsuario = TbFlexActiveSO.objects.all().order_by("tb_faso_os__tb_so_num")
            StatusSL = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Desabilitada')
            for OS in ActiveOSsUsuario:
                if(OS.tb_faso_id_stt_os != StatusSL):
                    list_os_nv.append({"num": OS.tb_faso_os.tb_so_num, "Status":"Editável" })
            return render(request, 'flexibilidade/a1flx_p2_os_control.html', {'list_os': list_os_nv})
        else:
            return render(request, 'error.html')

    @verify_user(tool='A1FlexDash')
    def post(self, request):
        num_os = request.POST.get('os')  # Unico item recebido da tela get
        dash = DashBoardsFlex(num_os)  # Inicia a classe com o número da OS uma vez só e depois distribui as variáveis
        #plan_sis, header_sis = dash.flex_dash_table_sis()
        #plan_pipe, header_pipe = dash.flex_dash_table_pipe()
        #dict_status, weeks = dash.flex_dash_status()  # Computa os dados do dashboard de status
        dict_linhas = dash.flex_dash_linhas()
        list_prog = dash.flex_dash_prog()
        dict_h_rev = dash.flex_dash_revs()
        prog_percent = [round(100*p/sum(list_prog), 2) for p in list_prog]
        dict_dt = dash.flex_dash_dados()

        ctrl = request.session['user_info']['A1FlexCtrl']

        # dados = {'sis': plan_sis, 'h_sis': header_sis, 'pipe': plan_pipe, 'h_pipe': header_pipe, 'dict_misc': dict_dt,
        #          'linhas': dict_linhas, 'prog': list_prog, 'prog_percent': prog_percent, 'lvl_ctrl': ctrl, 'os': num_os,
        #          'horas_rev': dict_h_rev, 'dict_status': dict_status, 'semanas': weeks}
        dados = {'dict_misc': dict_dt,
                 'linhas': dict_linhas, 'prog': list_prog, 'prog_percent': prog_percent, 'lvl_ctrl': ctrl, 'os': num_os,
                 'horas_rev': dict_h_rev}

        return render(request, 'flexibilidade/a1flx_p2_dashboards.html', dados)


# Classes da Proposta 03 de flexibilidade
class A1FlexPesquisarSistemas(View):
    @verify_user(tool='A1FlexPesquisarSistemas')
    def get(self, request):
        dadosler = Infoimports.objects.order_by('sistema')
        InfoImpDict = {'InfoImports_records': dadosler}
        return render(request, 'flexibilidade/a1flx_p3_pesquisar_sistema.html', context=InfoImpDict)


class A1FlexPesquisarLinhas(View):
    @verify_user(tool='A1FlexPesquisarLinhas')
    def get(self, request):
        return render(request, 'flexibilidade/a1flx_p3_pesquisar_linhas.html')


class A1FlexPesquisarSuportes(View):
    @verify_user(tool='A1FlexPesquisarSuportes')
    def get(self, request):
        return render(request, 'flexibilidade/a1flx_p3_pesquisar_suportes.html')


class A1FlexDetalhesSistema(View):
    @verify_user(tool='A1FlexDetalhesSistema')
    def get(self, request, OS=None, Sistema=None, Rev=None):
        infoImp = Infoimports()
        infoImp.os = OS
        infoImp.sistema = Sistema
        infoImp.revisão = Rev
        Sistema = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Rev)[0]
        IbelDatas = IbelData.objects.filter(ddsid=Sistema)
        Linhas = [x.line_no for x in IbelDatas if x.rigid_ptr == 0]
        LinhasUnico = sorted(list(dict.fromkeys(Linhas)))
        InputCtrl = InputControl.objects.filter(ddsid=Sistema)[0]

        InfoImpDict = {'InfoImports_records': infoImp, "Linhas": LinhasUnico, "Controle": InputCtrl,
                       "DataEnvio": Sistema.dataenvio}
        return render(request, 'flexibilidade/a1flx_p3_detalhes_sistema.html', context=InfoImpDict)


class A1FlexRemoverSistema(View):
    @verify_user(tool='A1FlexRemoverSistema')
    def get(self, request, OS=None, Sistema=None, Rev=None):
        RemoverSistema_BD(OS, Sistema, Rev)
        return redirect('PesquisarSistemas')


class A1FlexMostrarModelo3D(View):
    @verify_user(tool='A1FlexMostrarModelo3D')
    def get(self, request, OS=None, Sistema=None, Rev=None):
        infoImp = Infoimports()
        infoImp.os = OS
        infoImp.sistema = Sistema
        infoImp.revisão = Rev
        InfoImpDict = {'InfoImports_records': infoImp}
        return render(request, 'flexibilidade/a1flx_p3_mostrar_modelo_3d.html', context=InfoImpDict)


class A1FlexUploadModelo(View):
    @verify_user(tool='A1FlexUploadModelo')
    def get(self, request):
        form = UploadForm(request.POST or None, request.FILES or None)
        form.fields['image'].widget = forms.HiddenInput()
        return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html', {'form': form})

    @verify_user(tool='A1FlexUploadModelo')
    def post(self, request):
        task_id = 0
        form = UploadForm(request.POST or None, request.FILES or None)
        if request.is_ajax() or request.method == 'POST':
            if form.is_valid():
                # (0)Recebe os dados de uma primeira tentativa e verifica se já existe no banco de dados
                if (Infoimports.objects.all().filter(os=form.cleaned_data['os']).filter(
                        sistema=form.cleaned_data['sistema']).filter(revisão=form.cleaned_data['revisao']).count() > 0):
                    # (0)Já existe, o que fazer? enviar um form para pegar o valor de substituir
                    Substituir = form.cleaned_data['substituir']
                    # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                    if (Substituir == "Sim" and isinstance(form.cleaned_data['image'], TemporaryUploadedFile) == False):
                        form.fields['os'].widget = forms.HiddenInput()
                        form.fields['sistema'].widget = forms.HiddenInput()
                        form.fields['revisao'].widget = forms.HiddenInput()
                        return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html', {'form': form})
                    elif (Substituir == "Não"):  # (2)Retornar nova janela, não altera nada
                        form = UploadForm()
                        form.fields['image'].widget = forms.HiddenInput()
                        return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html', {'form': form})
                    elif (Substituir == "Sim" and isinstance(form.cleaned_data['image'], TemporaryUploadedFile)):
                        form.save()
                        Substituir = form.cleaned_data['substituir']
                        if (
                                Substituir == "Sim"):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                            TSK = Limpar_E_Converter_BD.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                              form.cleaned_data['revisao'],
                                                              form.files['image'].name)
                            task_id = TSK.task_id

                        else:
                            TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                  form.cleaned_data['revisao'],
                                                  form.files['image'].name, )
                            task_id = TSK.task_id

                        return render(request, 'flexibilidade/a1flx_p3_upload_modelo_finalizado.html',
                                      {'form': form, 'task_id': task_id, "os": form.cleaned_data['os'],
                                       "sistema": form.cleaned_data['sistema'],
                                       "revisao": form.cleaned_data['revisao'], })
                        form = UploadForm()
                        form.fields['image'].widget = forms.HiddenInput()
                        return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html',
                                      {'form': form, 'task_id': task_id})
                    else:  # (1)Enviando form para pegar o valor de substituir, dizendo que já existe BD com os dados informados
                        form = UploadForm(request.POST or None, request.FILES or None)
                        form.fields['image'].widget = forms.HiddenInput()
                        return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html', {'form': form,
                                                                                             'erro': 'Já existe um modelo carregado com essas informações, deseja substituir?'})
                else:
                    if isinstance(form.cleaned_data['image'], TemporaryUploadedFile):
                        form.save()
                        Substituir = form.cleaned_data['substituir']
                        if (
                                Substituir == "Sim"):  # (2)Recebemos o valor de substituir e é sim, limpar BD e inserir novos dados
                            TSK = Limpar_E_Converter_BD.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                              form.cleaned_data['revisao'],
                                                              form.files['image'].name)
                            task_id = TSK.task_id
                            form.save()

                        else:
                            TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                  form.cleaned_data['revisao'],
                                                  form.files['image'].name, )
                            task_id = TSK.task_id
                        return render(request, 'flexibilidade/a1flx_p3_upload_modelo_finalizado.html',
                                      {'form': form, 'task_id': task_id, "os": form.cleaned_data['os'],
                                       "sistema": form.cleaned_data['sistema'],
                                       "revisao": form.cleaned_data['revisao'], })
                        form = UploadForm()
                        form.fields['image'].widget = forms.HiddenInput()

                    else:
                        form.fields['os'].widget = forms.HiddenInput()
                        form.fields['sistema'].widget = forms.HiddenInput()
                        form.fields['revisao'].widget = forms.HiddenInput()

                        return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html',
                                      {'form': form, 'task_id': task_id})

            form.fields['image'].widget = forms.HiddenInput()
            return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html', {'form': form})

class DefinicaoSuportes(View):
    @verify_user(tool='A1FlexUploadModelo')
    def get(self, request):
        forms = FormInfoSuportes()
        return render(request, 'flexibilidade/a1flx_p3_definicao_suportes.html')

    def post(self, request):
        if request.POST.get('TextoNumero'):
            TextoNumero = request.POST.get('TextoNumero')
            ID = request.POST.get('IdInfoSuporte')
            InfoSup = InfoSuportePrimario.objects.filter(id=ID).first()
            InfoSup.Imagem = TextoNumero;
            InfoSup.save()
            response_data = {}
            response_data['result'] = 'Post com Sucesso!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")
