
import django

#from a1pro.weba1.flexibilidade.api_rest.serialisers import InfoImportsAgendaSerializer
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
from .converterMDB import Converter, Limpar_E_Converter_BD, RemoverSistema_BD, Limpar_E_Converter_Report3D, Limpar_E_Converter_Report3DAtividade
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
from a1hub.utils import copy_arq, get_tool_access, save_task_user_id
from django.core.serializers.json import DjangoJSONEncoder
from .CadastrarSistemas import *
from .ExportarRelatorios import *
from .a1flex_vaso_pressao_externa_calc_tabela import CalcularTabelaPressaoExt
from .email_requisicao import *
import traceback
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

        if acesso:
            # Criação da lista de nps
            list_nps = lista_nps()
            list_nps.append("Usuário")

            # Criação da lista de SCH
            dados_sch = lista_norma_tubo_schs()
            list_sch = dados_sch['ASME B36.19']
            list_sch.extend(dados_sch['ASME B36.10'])
            list_sch_updated = [value for value in list_sch if value != "Sugestão da ferramenta" if "mm" not in value]
            list_sch_updated.append("Usuário")
            intern_context = {'list_diameter': list_nps, 'list_sch': list_sch_updated,
                              'material': A1Vao.lista_materiais,
                              'isulation': A1Vao.isolamentos, 'criterion': A1Vao.lista_criterio_flecha,
                              'fluid': A1Vao.fluidos}

            return render(requests, 'flexibilidade/a1flx_p1_calc_vao.html', intern_context)
        else:
            return render(requests, 'erros/error.html')
    
    @verify_user(tool='A1FlexVao')
    def post(self, requests):

        # Criação da lista de nps
        list_nps = lista_nps()
        list_nps.append("Usuário")

        # Criação da lista de SCH
        dados_sch = lista_norma_tubo_schs()
        list_sch = dados_sch['ASME B36.19']
        list_sch.extend(dados_sch['ASME B36.10'])
        list_sch_updated = [value for value in list_sch if value != "Sugestão da ferramenta" if "mm" not in value]
        list_sch_updated.append("Usuário")

        lista_norma_sch = list_sch_updated
        lista_sch_frp = A1Vao.lista_sch_fpr
        response_data = {}
        response_data['result'] = 'Post com Sucesso!'
        response_data['lista_norma_sch'] = lista_norma_sch
        response_data['lista_sch_frp'] = lista_sch_frp
        return HttpResponse(json.dumps(response_data), content_type="application/json")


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
            return render(requests, 'erros/error.html')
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
            return render(requests, 'erros/error.html')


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
            return render(requests, 'erros/error.html')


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
            return render(requests, 'erros/error.html')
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

        
class PiViewTabAux(View):

    @verify_user(tool='A1FlexVaso')
    def get(self, requests):
        user_info = verify_user(requests)
        # print('carregar página')
        # if user_info[2] in ('sea', 'gestores', 'flex'):
        return render(requests, 'flexibilidade/a1flx_p1_calc_pi_tab_aux.html')
        # return HttpResponse('Sem permissão para utilizar essa ferramenta')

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
        
class A1FlexVasoExtDownloadTemplateInputDados(View):
    def get(self, request):
        Caminho = "//carvalho/eng/APL/FLEX/PRESSAO_EXTERNA/Tabelas/Tabela_Padrão_Pressão_Externa.xlsx"
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                response['Content-Disposition'] = 'inline; filename=' + os.path.basename(Caminho)
                return response
        raise Http404

class A1FlexVasoExtCalcularTabela(View):
    @verify_user(tool='A1FlexVasoExt')
    def post(self, request):
        if 'Tabela' in request.FILES:
            TaskID = request.POST.get('TaskID')
            file_in_memory = request.FILES['Tabela']
            caminho = "//carvalho/eng/APL/FLEX/PRESSAO_EXTERNA/Tabela_Padrão_Pressão_Externa_Calculada.xlsx"
            wb = openpyxl.load_workbook(file_in_memory, data_only=True)
            wb.save(caminho)
            Calc = CalcularTabelaPressaoExt.apply_async(args=(caminho, 2), task_id=TaskID)
            Calc.wait()
            response_data = {}
            response_data['result'] = 'Create post successful!'
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )

class A1FlexVasoExtDownloadTabelaCalculada(View):
    @verify_user(tool='A1FlexVasoExt')
    def get(self, request):
        Caminho = "//carvalho/eng/APL/FLEX/PRESSAO_EXTERNA/Tabela_Padrão_Pressão_Externa_Calculada.xlsx"
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'attachment; filename=' + os.path.basename(Caminho)
                return response
        raise Http404

# PROPOSTA 02 - FLEX

class A1FlexControleAdmin(View):
    @verify_user(tool='A1FlexCtrl')
    def get(self, requests, OS):
        #Check se o usuário atual está na lista de usuários admin da OS
        username = requests.session['user_info']['username']
        context = {'usuarioatual': username}
        OSObj = TbServiceOrder.objects.get(tb_so_num=OS)
        Person = TbPerson.objects.get(tb_per_id_ldap=username, tb_per_status=1)
        ActSO = TbFlexActiveSO.objects.filter(tb_faso_os=OSObj).first()
        if(ActSO is None): 
            return render(requests, 'erros/error.html')
        PersonAuth = TbFlexUserOS.objects.filter(tb_flx_uos_user=Person, tb_flx_uos_aos_id=ActSO, tb_flx_uos_admin=1).first()
        if PersonAuth:
            context["os"]=OS
            return render(requests, 'flexibilidade/a1flx_p2_controle_admin.html', context)
        else:
            return render(requests, 'erros/error.html')


    @verify_user(tool='A1FlexCtrl')
    def post(self, requests, OS):
        Operacao = requests.POST.get('Operacao')
        try:
            if(Operacao == "AtualizarDatas"):
                IDSistema = requests.POST.get('IDSistema')
                IDF0 = requests.POST.get('IDF0')
                IDF1 = requests.POST.get('IDF1')
                IDF2 = requests.POST.get('IDF2')
                IDF3 = requests.POST.get('IDF3')
                IDF4 = requests.POST.get('IDF4')
                DataF0 = requests.POST.get('DataF0')
                DataF1 = requests.POST.get('DataF1')
                DataF2 = requests.POST.get('DataF2')
                DataF3 = requests.POST.get('DataF3')
                DataF4 = requests.POST.get('DataF4')
                if(IDF4 and DataF4 == ""):
                    TbSystemFlexTime.objects.filter(tb_sft_id=IDF4).delete()
                if(IDF3 and DataF3  == ""):
                    TbSystemFlexTime.objects.filter(tb_sft_id=IDF3).delete()
                if(IDF2 and DataF2  == ""):
                    TbSystemFlexTime.objects.filter(tb_sft_id=IDF2).delete()
                if(IDF1 and DataF1  == ""):
                    TbSystemFlexTime.objects.filter(tb_sft_id=IDF1).delete()


                TUTC = pytz.timezone('UTC')

                if(DataF0):
                    DataF0t = datetime.fromtimestamp(int(requests.POST.get('DataF0'))).replace(tzinfo=TUTC)
                if(DataF1):
                    DataF1t = datetime.fromtimestamp(int(requests.POST.get('DataF1'))).replace(tzinfo=TUTC)
                if(DataF2):
                    DataF2t = datetime.fromtimestamp(int(requests.POST.get('DataF2'))).replace(tzinfo=TUTC)
                if(DataF3):
                    DataF3t = datetime.fromtimestamp(int(requests.POST.get('DataF3'))).replace(tzinfo=TUTC)
                if(DataF4):
                    DataF4t = datetime.fromtimestamp(int(requests.POST.get('DataF4'))).replace(tzinfo=TUTC)


                Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema);
                DiscFlex = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
                StatusF0 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Aguardando Tubulação (F0)')
                StatusF1 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Liberado para cálculo (F1)')
                StatusF2 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Em análise (F2)')
                StatusF3 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Calculado (F3)')
                StatusF4 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Tubulação ajustada (F4)')    
                #pegar status da data selecionada e colocar nas linhas
                if(DataF4):
                    #print("Atualizar status para F4")
                    if(IDF4 is None):
                        DataF4Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF4t, tb_sft_id_st=StatusF4)
                        DataF4Ob.save()
                    else:
                        DataF4Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF4)
                        DataF4Ob.tb_sft_time_update = DataF4t
                        DataF4Ob.save()

                    if(IDF3 is None):
                        DataF3Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF3t, tb_sft_id_st=StatusF3)
                        DataF3Ob.save()
                    else:
                        DataF3Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF3)
                        DataF3Ob.tb_sft_time_update = DataF3t
                        DataF3Ob.save()

                    if(IDF2 is None):
                        DataF2Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF2t, tb_sft_id_st=StatusF2)
                        DataF2Ob.save()
                    else:
                        DataF2Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF2)
                        DataF2Ob.tb_sft_time_update = DataF2t
                        DataF2Ob.save()

                    if(IDF1 is None):
                        DataF1Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF1t, tb_sft_id_st=StatusF1)
                        DataF1Ob.save()
                    else:
                        DataF1Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF1)
                        DataF1Ob.tb_sft_time_update = DataF1t
                        DataF1Ob.save()

                    DataF0Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF0)
                    DataF0Ob.tb_sft_time_update = DataF0t
                    DataF0Ob.save()


                elif(DataF3):
                    #print("Atualizar status para F3")
                    if(IDF3 is None):
                        DataF3Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF3t, tb_sft_id_st=StatusF3)
                        DataF3Ob.save()
                    else:
                        DataF3Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF3)
                        DataF3Ob.tb_sft_time_update = DataF3t
                        DataF3Ob.save()

                    if(IDF2 is None):
                        DataF2Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF2t, tb_sft_id_st=StatusF2)
                        DataF2Ob.save()
                    else:
                        DataF2Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF2)
                        DataF2Ob.tb_sft_time_update = DataF2t
                        DataF2Ob.save()

                    if(IDF1 is None):
                        DataF1Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF1t, tb_sft_id_st=StatusF1)
                        DataF1Ob.save()
                    else:
                        DataF1Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF1)
                        DataF1Ob.tb_sft_time_update = DataF1t
                        DataF1Ob.save()

                    DataF0Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF0)
                    DataF0Ob.tb_sft_time_update = DataF0t
                    DataF0Ob.save()
                elif(DataF2):
                    #print("Atualizar status para F2")
                    if(IDF2 is None):
                        DataF2Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF2t, tb_sft_id_st=StatusF2)
                        DataF2Ob.save()
                    else:
                        DataF2Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF2)
                        DataF2Ob.tb_sft_time_update = DataF2t
                        DataF2Ob.save()

                    if(IDF1 is None):
                        DataF1Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF1t, tb_sft_id_st=StatusF1)
                        DataF1Ob.save()
                    else:
                        DataF1Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF1)
                        DataF1Ob.tb_sft_time_update = DataF1t
                        DataF1Ob.save()

                    DataF0Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF0)
                    DataF0Ob.tb_sft_time_update = DataF0t
                    DataF0Ob.save()
                elif(DataF1):
                    #print("Atualizar status para F1")
                    if(IDF1 is None):
                        DataF1Ob = TbSystemFlexTime(tb_sft_id_sf=Sistema, tb_sft_time_update=DataF1t, tb_sft_id_st=StatusF1)
                        DataF1Ob.save()
                    else:
                        DataF1Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF1)
                        DataF1Ob.tb_sft_time_update = DataF1t
                        DataF1Ob.save()

                    DataF0Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF0)
                    DataF0Ob.tb_sft_time_update = DataF0t
                    DataF0Ob.save()
                elif(DataF0):
                    #print("Atualizar status para F0")
                    DataF0Ob = TbSystemFlexTime.objects.get(tb_sft_id=IDF0)
                    DataF0Ob.tb_sft_time_update = DataF0t
                    DataF0Ob.save()
            elif(Operacao == "AtualizarStatusLinha"): 
                pipeID = requests.POST.get('pipeID')
                IDStatus = requests.POST.get('IDStatus')
                IDSistema = requests.POST.get('IDSistema')
                Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
                DiscFlex = TbDiscipline.objects.get(tb_disc_name="FLEXIBILIDADE")
                StatusF0 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Aguardando Tubulação (F0)')
                StatusF1 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Liberado para cálculo (F1)')
                StatusF1R = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Para revisão (F1.1)')
                StatusF2 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Em análise (F2)')
                StatusF3 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Calculado (F3)')
                StatusF4 = TbStatus.objects.get(tb_st_id_disc=DiscFlex,tb_st_work_status='Tubulação ajustada (F4)') 
                StatusEscolhido = TbStatus.objects.get(tb_st_id=IDStatus) 
                PipeAlterar = TbPipeFlex.objects.get(tb_pf_id=pipeID)

                UltimoF0 = TbPipeFlexTime.objects.filter(tb_pft_id_st=StatusF0, tb_pft_id_pf=PipeAlterar).latest("tb_pft_time_update")
                TbPipeFlexTime.objects.filter(tb_pft_id_pf=PipeAlterar, tb_pft_time_update__gte=UltimoF0.tb_pft_time_update).delete()
                TimesSistema = TbSystemFlexTime.objects.filter(tb_sft_id_sf=Sistema)
                for time in TimesSistema:
                    if(time.tb_sft_id_st == StatusF1.tb_st_id and StatusEscolhido.tb_sft_id_st == StatusF1R.tb_st_id):
                        StatusNovo = TbPipeFlexTime(tb_pft_id_st=StatusF1, tb_pft_id_pf=PipeAlterar, tb_pft_time_update=time.tb_sft_time_update, tb_pft_id_so=Sistema.tb_sf_id_so)
                        StatusNovo.save()
                    elif(time.tb_sft_id_st == StatusF1R.tb_st_id and StatusEscolhido.tb_sft_id_st == StatusF1.tb_st_id):
                        StatusNovo = TbPipeFlexTime(tb_pft_id_st=StatusF1R, tb_pft_id_pf=PipeAlterar, tb_pft_time_update=time.tb_sft_time_update, tb_pft_id_so=Sistema.tb_sf_id_so)
                        StatusNovo.save()
                    else:
                        StatusNovo = TbPipeFlexTime(tb_pft_id_st=time.tb_sft_id_st, tb_pft_id_pf=PipeAlterar, tb_pft_time_update=time.tb_sft_time_update, tb_pft_id_so=Sistema.tb_sf_id_so)
                        StatusNovo.save()
                
                PipeAlterar.tb_pf_id_st = StatusEscolhido
                PipeAlterar.save()
                #print(UltimoF0)
                #print(Sistema, StatusEscolhido, PipeAlterar)
                #Alterar tb_pipe_flex_time conforme status do sistema até o status selecionado ID Status
                #Cuidado ao remover status antigos da linha, pois podem ser de outra revisão
                #pegar o status F0 com a data mais alta da linha, apagar dele pra cima, incluindo ele, e colocar todos os status conforme as datas do sistema
                #print("Atualizar Status Linha")
        except Exception:
            traceback.print_exc()

        return JsonResponse({'dt': 'Dados Atualizados!'})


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
        if acesso:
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
            return render(request, 'erros/error.html')

    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        num_os = request.POST.get('os')  # Unico item recebido da tela get
        request.session['num_os'] = num_os

        
        env = {'os': num_os, 'usuarioatual': request.session['user_info']['username']}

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
        TUTC = pytz.timezone('UTC')
        HourNV = TbHourPersonFlex(tb_hpf_id_sf=Sistema,tb_hpf_id_per=Usuario, tb_hpf_hour=HorasAdicionar, tb_hpf_dt_insert=datetime.now(TUTC))
        HourNV.save()
       
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexEditarHorasSistema(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        Ids = loads(request.POST.get('dados'))['Ids']
        Horas = loads(request.POST.get('dados'))['Horas']
        for i in range(len(Horas)):
            tabela = TbHourPersonFlex.objects.get(tb_hpf_id=Ids[i])
            tabela.tb_hpf_hour = Horas[i]
            tabela.save()
       
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexEditarHorasAtividades(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        Ids = loads(request.POST.get('dados'))['Ids']
        Horas = loads(request.POST.get('dados'))['Horas']
        for i in range(len(Horas)):
            tabela = TbAtivFlexHourPerson.objects.get(tb_atvflex_hper_id=Ids[i])
            tabela.tb_atvflex_hper_hour = Horas[i]
            tabela.save()
       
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
        Pendency.save()

        StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="ACEITO")
        PendencylogAntigo = TbPendencyFlexLogs.objects.get(tb_pdf_log_id_pdf=PendencyAntigo)
        PendencyLog = TbPendencyFlexLogs(tb_pdf_log_id_spf=StatusPendency, tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_per_request=PendencylogAntigo.tb_pdf_log_id_per_request, tb_pdf_log_id_per_solver=PendencylogAntigo.tb_pdf_log_id_per_solver, tb_pdf_log_time_request=datetime.now(TUTC), tb_pdf_log_obs_request=PendencylogAntigo.tb_pdf_log_obs_request)
        PendencyLog.save()

        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexCriarRequisicao(View):
    @verify_user(tool='A1FlexReq')
    def post(self, request):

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
            enviar_email_requisicao_nova_req(SistemaAntigo.tb_sf_name, SistemaAntigo.tb_sf_id_so, TbFlexActiveSO.objects.get(tb_faso_os=SistemaAntigo.tb_sf_id_so.tb_so_id), SistemaAntigo.tb_sf_rev)
        elif(StatusReq == "Aguardando Tubulação" and SistemaAntigo.tb_sf_rev==0):
            # É um sistema que nunca foi calculado
            TbWorkSystemAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistemaAntigo)
            TbWorkSystemAntigo.tb_wsf_id_per_request=PersonProjeto
            TbWorkSystemAntigo.tb_wsf_observ=Observacao
            TbWorkSystemAntigo.tb_wsf_path_iso=ArquivoIsometrico
            TbWorkSystemAntigo.tb_wsf_path_pd2=ArquivoCII
            TbWorkSystemAntigo.tb_wsf_calc_lines = TbWorkSystemAntigo.tb_wsf_total_lines
            TbWorkSystemAntigo.tb_wsf_rework=Retrabalho
            TbWorkSystemAntigo.save()

            Pendency = TbPendencyFlex(tb_pdf_id_sf=SistemaAntigo, tb_pdf_demand=Retrabalho, tb_pdf_lines_alter=' '.join(str(e) for e in LinhasRevisar))
            Pendency.save()

            StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="NOVO")
            PendencyLog = TbPendencyFlexLogs(tb_pdf_log_id_spf=StatusPendency, tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_per_request=PersonProjeto, tb_pdf_log_time_request=datetime.now(TUTC), tb_pdf_log_obs_request=Observacao)
            PendencyLog.save()
            enviar_email_requisicao_nova_req(SistemaAntigo.tb_sf_name, SistemaAntigo.tb_sf_id_so, TbFlexActiveSO.objects.get(tb_faso_os=SistemaAntigo.tb_sf_id_so.tb_so_id), SistemaAntigo.tb_sf_rev)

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
            Pendency.save()

            StatusPendency = TbStatusPendencyFlex.objects.get(tb_spf_name="NOVO")
            PendencyLog = TbPendencyFlexLogs(tb_pdf_log_id_spf=StatusPendency, tb_pdf_log_id_pdf=Pendency, tb_pdf_log_id_per_request=PersonProjeto, tb_pdf_log_time_request=datetime.now(TUTC), tb_pdf_log_obs_request=Observacao)
            PendencyLog.save()
            enviar_email_requisicao_nova_req(Sistema.tb_sf_name, Sistema.tb_sf_id_so, TbFlexActiveSO.objects.get(tb_faso_os=Sistema.tb_sf_id_so.tb_so_id), Sistema.tb_sf_rev)
        
        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexAtualizarRequisicao(View):
    @verify_user(tool='A1FlexReq')
    def post(self, request):
        StatusF1 = TbStatus.objects.get(tb_st_work_status="Liberado para cálculo (F1)")
        StatusF4 = TbStatus.objects.get(tb_st_work_status='Tubulação ajustada (F4)')
        StatusF1R = TbStatus.objects.get(tb_st_work_status="Para revisão (F1.1)")
        TUTC = pytz.timezone('UTC')
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        Observacao = request.POST.get('Observacao')
        IDSistema = request.POST.get('IDSistema')
        Operacao = request.POST.get('Operacao')
        Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
        StatusSistema = TbSystemFlexTime.objects.filter(tb_sft_id_sf=Sistema).last()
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
                    # if(Sistema.tb_sf_rev <= 1):
                    #  na lógica antiga (acima e comentada) os sistemas que foram aprovados em R0 não iam para o Status "Para revisão (F1.1)".
                    if(Sistema.tb_sf_rev == 0 and StatusSistema.tb_sft_id_st != StatusF4):
                        #  Se for um sistema em R0 e status diferente de F4 => Nunca foi calculado
                        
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

            if(Sistema.tb_sf_rev == 0 and StatusSistema.tb_sft_id_st != StatusF4):
                SFT = TbSystemFlexTime(tb_sft_id_st=StatusF1, tb_sft_id_sf=Sistema, tb_sft_time_update=datetime.now(TUTC))
                SFT.save()
            else:
                SFT = TbSystemFlexTime(tb_sft_id_st=StatusF1R, tb_sft_id_sf=Sistema, tb_sft_time_update=datetime.now(TUTC))
                SFT.save()
        
        PendencyLog.tb_pdf_log_id_spf = StatusPendencyRej
        PendencyLog.tb_pdf_log_obs_solver = Observacao
        PendencyLog.tb_pdf_log_id_per_solver = Person
        PendencyLog.tb_pdf_log_time_solver=datetime.now(TUTC)
        PendencyLog.save()

        # enviar_email_requisicao_status_req(Operacao, PendencyLog.tb_pdf_log_id_per_request, Person, Sistema.tb_sf_name, Sistema.tb_sf_id_so.tb_so_num, TbFlexActiveSO.objects.get(tb_faso_os=Sistema.tb_sf_id_so.tb_so_id), Sistema.tb_sf_rev, Observacao)

        return JsonResponse({'dt': 'Dados Atualizados!'})

class A1FlexEmailRequisicao(View):
    @verify_user(tool='A1FlexReq')
    def post(self, request):
        Operacao = request.POST.get('Operacao')
        IDUsuario = request.POST.get('IDUsuario')
        Status = request.POST.get('Status')
        UsuarioEmail = TbFlexUserOS.objects.get(tb_flx_uos_id=IDUsuario)
        if Operacao == 'aceitareqflex':
            if(Status == 'true'):
                UsuarioEmail.tb_flx_uos_flex_req_ace = 1
            else:
                UsuarioEmail.tb_flx_uos_flex_req_ace = 0
            UsuarioEmail.save()
        elif Operacao == 'rejeitareqflex':
            if(Status == 'true'):
                UsuarioEmail.tb_flx_uos_flex_req_rej = 1
            else:
                UsuarioEmail.tb_flx_uos_flex_req_rej = 0
            UsuarioEmail.save()
        elif 'email-nova-req-' in Operacao:
            if(Status == 'true'):
                UsuarioEmail.tb_flx_uos_flex_req_email = 1
            else:
                UsuarioEmail.tb_flx_uos_flex_req_email = 0
            UsuarioEmail.save()
        elif Operacao == 'aceitareqtub':
            if(Status == 'true'):
                UsuarioEmail.tb_flx_uos_tub_req_ace = 1
            else:
                UsuarioEmail.tb_flx_uos_tub_req_ace = 0
            UsuarioEmail.save()
        elif Operacao == 'rejeitareqtub':
            if(Status == 'true'):
                UsuarioEmail.tb_flx_uos_tub_req_rej = 1
            else:
                UsuarioEmail.tb_flx_uos_tub_req_rej = 0
            UsuarioEmail.save()
        elif 'area-' in Operacao:
            if(Status == 'true' and not(UsuarioEmail.tb_flx_uos_tub_req_areas)):
                UsuarioEmail.tb_flx_uos_tub_req_areas = Operacao + ','
            elif(Status == 'true' and UsuarioEmail.tb_flx_uos_tub_req_areas):
                UsuarioEmail.tb_flx_uos_tub_req_areas += Operacao + ','
            else:
                areas = UsuarioEmail.tb_flx_uos_tub_req_areas
                UsuarioEmail.tb_flx_uos_tub_req_areas = areas.replace(Operacao + ',', '').strip()
            UsuarioEmail.save()

        return JsonResponse({'response': 'Response!'})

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
        PendencyLog.save()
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

class A1FlexP2DownloadArquivoAtividade(View):
    def get(self, request, IDArquivo):
        Arquivo = TbAtividadesFlexArquivos.objects.get(tb_atvflex_arq_id=IDArquivo)
        Caminho = "//carvalho/eng/APL/FLEX/SISTEMA_REQ/" + str(Arquivo.tb_atvflex_arq_arquivo)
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
        elif Operacao == 'MudarAdmin':
            Status = request.POST.get('Status')
            IDUsuario = request.POST.get('IDUsuario')
            UsuarioMudarAdmin = TbFlexUserOS.objects.get(tb_flx_uos_id=IDUsuario)
            if(Status == 'true'):
                UsuarioMudarAdmin.tb_flx_uos_admin = 1
            else:
                UsuarioMudarAdmin.tb_flx_uos_admin = 0
            UsuarioMudarAdmin.save()
        elif Operacao == 'SalvarMetas':
            IDOSActive = request.POST.get('IDOSActive')
            HorasLinha = request.POST.get('HorasLinha')
            IndicadorQualidade = request.POST.get('IndicadorQualidade')
            FrequenciaMinima = request.POST.get('FrequenciaMinima')
            ActiveSO = TbFlexActiveSO.objects.get(tb_faso_id=IDOSActive)
            ActiveSO.tb_faso_meta_horas_linha = HorasLinha
            ActiveSO.tb_faso_meta_qualidade = IndicadorQualidade
            ActiveSO.tb_faso_meta_frequencia = FrequenciaMinima
            ActiveSO.save()
        elif Operacao == 'AtualizarAtividades':
            # TODO:
            # [X] Verificar se valores são números e positivos
            # [X] Verificar se o número de atividades selecionadas é maior ou igual ao número de atividades desenvolvidas


            IDOSActive = request.POST.get('IDOSActive')

            metaCriterios = request.POST.get('metaCriterios')
            metaEstudos = request.POST.get('metaEstudos')
            metaListaMolas = request.POST.get('metaListaMolas')
            metaListaLinhas = request.POST.get('metaListaLinhas')
            metaListaJuntas = request.POST.get('metaListaJuntas')
            metaMemoriais = request.POST.get('metaMemoriais')

            try:
                # Tenta converter os valores para inteiro
                # Checangem se o valor é vazio. Por algum motivo alguns zeros vêm vazio somente em produção (no devel não vem). Check feito aqui e no front tb.
                meta_criterios = int(0 if metaCriterios == "" else metaCriterios)
                meta_estudos = int(0 if metaEstudos == "" else metaEstudos)
                meta_lista_molas = int(0 if metaListaMolas == "" else metaListaMolas)
                meta_lista_linhas = int(0 if metaListaLinhas == "" else metaListaLinhas)
                meta_lista_juntas = int(0 if metaListaJuntas == "" else metaListaJuntas)
                meta_memoriais = int(0 if metaMemoriais == "" else metaMemoriais)
            
            except ValueError:
                return JsonResponse({'error': ['Só são aceitos números inteiros maiores que zero']}, status=400)

            erro = False
            erros = []


            # Checando se são números inteiros são de fato inteiros e positivos
            if not(isinstance(meta_criterios, int) and meta_criterios >= 0):
                erro = True
                erros.append('criterios')
                                
            if not(isinstance(meta_estudos, int) and meta_estudos >= 0):
                erro = True
                erros.append('estudos')

            if not(isinstance(meta_lista_molas, int) and meta_lista_molas >= 0):
                erro = True
                erros.append('listaMolas')

            if not(isinstance(meta_lista_linhas, int) and meta_lista_linhas >= 0):
                erro = True
                erros.append('indiceLinhas')

            if not(isinstance(meta_lista_juntas, int) and meta_lista_juntas >= 0):
                erro = True
                erros.append('listaJuntas')

            if not(isinstance(meta_memoriais, int) and meta_memoriais >= 0):
                erro = True
                erros.append('memorial')

            if erro:
                # Caso algum dos itens falhe na checagem anterior                
                return JsonResponse({'error': erros}, status=400)
            
            else:

                ActiveSO = TbFlexActiveSO.objects.get(tb_faso_id=IDOSActive)
                atividades = TbAtividadesFlex.objects.filter(tb_atvflex_os=ActiveSO.tb_faso_os, tb_atvflex_revisao=0) #  Só queremos a primeira revisão "tb_atvflex_revisao=0" para trazer valores únicos

                # Contagem de quantas atividades já foram desenvolvidas até o momento.

                id_criterios = [15, 19]
                id_estudos = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 20]
                id_lista_molas  = [17, 21]
                id_lista_linhas = [13, 22]
                id_lista_juntas = [16, 23]
                id_memoriais = [18, 24]

                numero_criterios = 0
                numero_estudos = 0
                numero_lista_molas = 0
                numero_lista_linhas = 0
                numero_lista_juntas = 0
                numero_memoriais = 0

                for item in atividades:
                    if item.tb_atvflex_identificador.tb_atv_ident_id in id_criterios:
                        numero_criterios += 1
                        continue

                    elif item.tb_atvflex_identificador.tb_atv_ident_id in id_estudos:
                        numero_estudos += 1
                        continue

                    elif item.tb_atvflex_identificador.tb_atv_ident_id in id_lista_molas:
                        numero_lista_molas += 1
                        continue

                    elif item.tb_atvflex_identificador.tb_atv_ident_id in id_lista_linhas:
                        numero_lista_linhas += 1
                        continue

                    elif item.tb_atvflex_identificador.tb_atv_ident_id in id_lista_juntas:
                        numero_lista_juntas += 1
                        continue

                    elif item.tb_atvflex_identificador.tb_atv_ident_id in id_memoriais:
                        numero_memoriais += 1
                
                if meta_criterios < numero_criterios:
                    erro = True
                    erros.append('criterios')

                if meta_estudos < numero_estudos:
                    erro = True
                    erros.append('estudos')

                if meta_lista_molas < numero_lista_molas:
                    erro = True
                    erros.append('listaMolas')

                if meta_lista_linhas < numero_lista_linhas:
                    erro = True
                    erros.append('indiceLinhas')

                if meta_lista_juntas < numero_lista_juntas:
                    erro = True
                    erros.append('listaJuntas')

                if meta_memoriais < numero_memoriais:
                    erro = True
                    erros.append('memorial')

                if erro:
                    # Caso algum dos itens falhe na checagem anterior                
                    return JsonResponse({'error': erros}, status=400)

                else:

                    ActiveSO.tb_faso_meta_criterios = meta_criterios
                    ActiveSO.tb_faso_meta_estudos = meta_estudos
                    ActiveSO.tb_faso_meta_lista_molas = meta_lista_molas
                    ActiveSO.tb_faso_meta_lista_linhas = meta_lista_linhas
                    ActiveSO.tb_faso_meta_lista_juntas = meta_lista_juntas
                    ActiveSO.tb_faso_meta_memoriais = meta_memoriais
                    ActiveSO.save()
                    return JsonResponse({'response': 'Novas metas cadastradas'}, status=200)
                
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
        dados = {'os': num_os, 'ctrl': ctrl, 'usuarioatual': login}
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

    @verify_user(tool='A1FlexCtrl')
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

        br_tz = pytz.timezone('America/Sao_Paulo')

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


class A1FlexP2OutrasAtividades(View):
    @verify_user(tool='A1FlexCtrl')
    def get(self, request, OS):
        context = {'usuarioatual': request.session['user_info']['username']}
        list_os_nv = []
        Usuario = TbPerson.objects.get(tb_per_id_ldap=request.session['user_info']['username'])
        ActiveOSsUsuario = TbFlexUserOS.objects.filter(tb_flx_uos_user=Usuario).order_by("tb_flx_uos_aos_id__tb_faso_os__tb_so_num")
        StatusEditavel = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Editável')
        StatusSomenteLeitura = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Somente Leitura')
        for ActOS in ActiveOSsUsuario:
            if((ActOS.tb_flx_uos_aos_id.tb_faso_id_stt_os == StatusEditavel or ActOS.tb_flx_uos_aos_id.tb_faso_id_stt_os == StatusSomenteLeitura ) and ActOS.tb_flx_uos_aos_id.tb_faso_os.tb_so_num==OS):
                list_os_nv.append(ActOS.tb_flx_uos_aos_id.tb_faso_os)
        OSsFiltradas = list_os_nv
        context["OSs"]=OSsFiltradas
        context["os"]=OS
        if(len(OSsFiltradas)==0):
             return render(request, 'erros/error.html')
        return render(request, 'flexibilidade/a1flx_p2_outras_atividades.html', context=context)

    @verify_user(tool='A1FlexCtrl')
    def post(self, request, OS):
        response_data = {}
        TUTC = pytz.timezone('UTC')
        Usuario = TbPerson.objects.get(tb_per_id_ldap=request.session['user_info']['username'])
        if(request.POST.get('Novo')):
            IdentificadorID = request.POST.get('Identificador')
            NUMOS = request.POST.get('OS')
            OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
            Identificador = TbAtividadesIdentificador.objects.get(tb_atv_ident_id=IdentificadorID)
            SerialNo = 0
            AtividadesPorIdentificador = TbAtividadesFlex.objects.filter(tb_atvflex_identificador__tb_atv_ident_identif=Identificador.tb_atv_ident_identif, tb_atvflex_os=OS)
            if(len(AtividadesPorIdentificador) == 0):
                SerialNo = 1
            else:
                SerialNo = AtividadesPorIdentificador.order_by('-tb_atvflex_serialnumber').first().tb_atvflex_serialnumber + 1

            Titulo = request.POST.get('Titulo')
            Hyd = request.POST.get('Hyd')
            Ope = request.POST.get('Ope')
            Sus = request.POST.get('Sus')
            Exp = request.POST.get('Exp')
            F1 = request.POST.get('F1')
            if(Hyd==''): Hyd = None
            if(Ope==''): Ope = None
            if(Sus==''): Sus = None
            if(Exp==''): Exp = None
            if(F1==''): F1 = None
            ComentariosEntrada = request.POST.get('ComentariosEntrada')
            ComentariosSaida = request.POST.get('ComentariosSaida')
            Vinculo = request.POST.get('Vinculo')

            AtivSalvar = TbAtividadesFlex(tb_atvflex_serialnumber=SerialNo,
                                         tb_atvflex_identificador=Identificador,
                                         tb_atvflex_os=OS,
                                         tb_atvflex_revisao=0,
                                         tb_atvflex_obs_entr=ComentariosEntrada,
                                         tb_atvflex_obs_said=ComentariosSaida,
                                         tb_atvflex_dt_inicio=datetime.now(TUTC),
                                         tb_atvflex_titulo=Titulo,
                                         tb_atvflex_hyd=Hyd,
                                         tb_atvflex_sus=Sus,
                                         tb_atvflex_ope=Ope,
                                         tb_atvflex_exp=Exp,
                                         tb_atvflex_f1=F1,
                                         tb_atvflex_sistema = Vinculo,
                                         tb_atvflex_status=TbAtividadesFlexStatus.objects.get(tb_atvfl_st_nomerefe='em aberto')
                                         )
            AtivSalvar.save()
            AtivSalvar.tb_atvflex_idr0 = AtivSalvar.tb_atvflex_id
            AtivSalvar.save()

        elif(request.POST.get('SalvarTitulo')):
            IDAtividade = request.POST.get('IDAtividade')
            Titulo = request.POST.get('Titulo')
            AtivSalvar = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            AtividadesAlterar = TbAtividadesFlex.objects.filter(tb_atvflex_idr0=AtivSalvar.tb_atvflex_idr0)
            for AtividadeTodasSalvar in AtividadesAlterar:
                AtividadeTodasSalvar.tb_atvflex_titulo = Titulo
                AtividadeTodasSalvar.save()

        elif(request.POST.get('CriarVinculo')):
            IDAtividade = request.POST.get('IDAtividade')
            IDSistema = request.POST.get('IDSistema')
            AtivSalvar = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            Sistema = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
            Vinculo = TbVinculoAtividadeSistema(tb_vc_at_sis_sistema_id=Sistema, tb_vc_at_sis_atividade_id=AtivSalvar);
            Vinculo.save()

        elif(request.POST.get('RemoverVinculo')):
            IDVinculo = request.POST.get('IDVinculo')
            TbVinculoAtividadeSistema.objects.filter(tb_vc_at_sis_id=IDVinculo).delete()
            
        elif(request.POST.get('ExcluirArquivo')):
            IDAtividade = request.POST.get('IDAtividade')
            IDArquivo = request.POST.get('IDArquivo')
            Arquivo = TbAtividadesFlexArquivos.objects.get(tb_atvflex_arq_id=IDArquivo)
            Arquivo.tb_atvflex_arq_arquivo.delete()
            Arquivo.delete()

        elif(request.POST.get('SalvarHoras')):
            IDAtividade = request.POST.get('IDAtividade')
            HorasAdicionar = request.POST.get('HorasAdicionar')
            AtivSalvar = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            HorasUsuario = TbAtivFlexHourPerson(tb_atvflex_hper_atividade=AtivSalvar, tb_atvflex_hper_per=Usuario, tb_atvflex_hper_hour=HorasAdicionar, tb_atvflex_hper_dt_inser=datetime.now(TUTC))
            HorasUsuario.save()
        
        elif(request.POST.get('SalvarData')):
            IDAtividade = request.POST.get('IDAtividade')
            Ativ = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            data_inicial = datetime.fromisoformat(request.POST.get('DataInicial'))  #converte a data
            Ativ.tb_atvflex_dt_inicio = data_inicial
            if(request.POST.get('DataFinal')):
                data_final = datetime.fromisoformat(request.POST.get('DataFinal'))
                Ativ.tb_atvflex_dt_final = data_final
            Ativ.save()

        elif(request.POST.get('ExcluirAtividade')):
            IDAtividade = request.POST.get('IDAtividade')
            Ativ = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            AtivHoras = TbAtivFlexHourPerson.objects.filter(tb_atvflex_hper_atividade=IDAtividade)  # Carrega todas as linhas com as horas da atividade selecionada
            AtivHoras.delete()
            Ativ.delete()
            
        elif(request.POST.get('FinalizarAtividade')):
            IDAtividade = request.POST.get('IDAtividade')
            AtivSalvar = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            AtivSalvar.tb_atvflex_dt_final = datetime.now(TUTC)
            AtivSalvar.tb_atvflex_status = TbAtividadesFlexStatus.objects.get(tb_atvfl_st_nomerefe='concluído')
            AtivSalvar.save()

        elif(request.POST.get('EnviarArquivo')):
            IDAtividade = request.POST.get('IDAtividade')
            Desc = request.POST.get('Descricao')
            Arquivo = request.FILES['Arquivo']
            AtivSalvar = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            ArquivoAtiv = TbAtividadesFlexArquivos(tb_atvflex_arq_id_atvflex=AtivSalvar, tb_atvflex_arq_desc=Desc, tb_atvflex_arq_pers=Usuario, tb_atvflex_arq_dt_upload=datetime.now(TUTC), tb_atvflex_arq_arquivo=Arquivo)
            ArquivoAtiv.save()

        elif(request.POST.get('SubirRevisao')):
            IDAtividade = request.POST.get('IDAtividade')
            AtivRevAntiga = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            IDR0 = AtivRevAntiga.tb_atvflex_idr0

            AtivRNova = TbAtividadesFlex(tb_atvflex_serialnumber=AtivRevAntiga.tb_atvflex_serialnumber,
                                         tb_atvflex_identificador=AtivRevAntiga.tb_atvflex_identificador,
                                         tb_atvflex_os=AtivRevAntiga.tb_atvflex_os,
                                         tb_atvflex_revisao=AtivRevAntiga.tb_atvflex_revisao + 1,
                                         tb_atvflex_dt_inicio=datetime.now(TUTC),
                                         tb_atvflex_titulo=AtivRevAntiga.tb_atvflex_titulo,
                                         tb_atvflex_sistema = AtivRevAntiga.tb_atvflex_sistema,
                                         tb_atvflex_status=TbAtividadesFlexStatus.objects.get(tb_atvfl_st_nomerefe='em aberto'),
                                         tb_atvflex_idr0=IDR0
                                         )
            AtivRNova.save()
            response_data['IDNova'] = AtivRNova.tb_atvflex_id

        elif(request.POST.get('ArquivoReport3D')):
            Arquivo = request.FILES['Arquivo']
            TaskID = request.POST.get('TaskID')
            IDAtividade = request.POST.get('IDAtividade')
            Descricao = "Arquivo Report 3D"
            Username = request.session['user_info']['username']
            Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()

            AtivSalvar = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            ArquivoAtiv = TbAtividadesFlexArquivos(tb_atvflex_arq_id_atvflex=AtivSalvar, tb_atvflex_arq_desc=Descricao, tb_atvflex_arq_pers=Person, tb_atvflex_arq_dt_upload=datetime.now(TUTC), tb_atvflex_arq_arquivo=Arquivo)
            ArquivoAtiv.save()

            CadArquivo3D = Limpar_E_Converter_Report3DAtividade.apply_async((ArquivoAtiv.tb_atvflex_arq_id, IDAtividade), task_id=TaskID);
            CadArquivo3D.wait()

        elif(request.POST.get('SalvarTecnico')):
            IDAtividade = request.POST.get('IDAtividade')
            ValorHyd = request.POST.get('ValorHyd')
            if(ValorHyd == ""): ValorHyd = None;
            ValorOpe = request.POST.get('ValorOpe')
            if(ValorOpe == ""): ValorOpe = None;
            ValorSus = request.POST.get('ValorSus')
            if(ValorSus == ""): ValorSus = None;
            ValorExp = request.POST.get('ValorExp')
            if(ValorExp == ""): ValorExp = None;
            ValorF1 = request.POST.get('ValorF1')
            if(ValorF1 == ""): ValorF1 = None;
            ObsEntrada = request.POST.get('ObsEntrada')
            ObsSaida = request.POST.get('ObsSaida')
            Conexao = request.POST.get('Conexao')
            AtivSalvar = TbAtividadesFlex.objects.get(tb_atvflex_id=IDAtividade)
            AtivSalvar.tb_atvflex_hyd = ValorHyd;
            AtivSalvar.tb_atvflex_sus = ValorSus;
            AtivSalvar.tb_atvflex_ope = ValorOpe;
            AtivSalvar.tb_atvflex_exp = ValorExp;
            AtivSalvar.tb_atvflex_f1 = ValorF1;
            AtivSalvar.tb_atvflex_obs_entr = ObsEntrada;
            AtivSalvar.tb_atvflex_obs_said = ObsSaida;
            AtivSalvar.tb_atvflex_sistema = Conexao;
            AtivSalvar.save();



        
        response_data['result'] = 'Create post successful!'
        return HttpResponse(
            json.dumps(response_data),
            content_type="application/json"
        )



class A1FlexP2CadastrarSistemas(View):
    @verify_user(tool='A1FlexCtrl')
    def get(self, request, OS):
        context = {}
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
             return render(request, 'erros/error.html')
        return render(request, 'flexibilidade/a1flx_p2_cadastro_sistemas.html', context=context)

    @verify_user(tool='A1FlexCtrl')
    def post(self, request, OS):
        """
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
                )"""
        if(request.POST.get('Validar')):
            if 'Arquivo' in request.FILES:
                file_in_memory = request.FILES['Arquivo']
                IDOS = request.POST.get('IDOS')
                OS = TbServiceOrder.objects.get(tb_so_id=IDOS)
                TaskID = request.POST.get('TaskID')
                DadosDoArquivo = ConverterDadosArquivo(file_in_memory)
                ValidacaoArquivo = RetornarDadosArquivo.apply_async((DadosDoArquivo, IDOS), task_id=TaskID);
                response_data = {}
                response_data['result'] = 'Create post successful!'
                response_data['Erros'] = ValidacaoArquivo.wait()
                response_data['Linhas'] = json.loads(django.core.serializers.serialize('json', TbPipeFlex.objects.filter(tb_pf_id_sf__tb_sf_id_so=OS)))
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
            return render(request, 'erros/error.html')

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


class A1FlexArquivoDash(View):

    @verify_user(tool='A1FlexDash')
    def get(self, request, NUMOS):
        # Cria a lista com as OS em questão, que não se repitam e estejam associadas a algum sistema de flexibilidade
        list_os_nv = []

        OS = TbServiceOrder.objects.filter(tb_so_num=NUMOS).first()
        if(OS):
            Caminho = CriarRelatorioOS(OS)
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type="application/octet-stream")
                response['Content-Disposition'] = 'inline; filename=' + os.path.basename(Caminho)
                return response
            
        else:
            return render(request, 'erros/error.html')
        
        

class A1FlexDash(View):

    @verify_user(tool='A1FlexDash')
    def get(self, request):
        # Cria a lista com as OS em questão, que não se repitam e estejam associadas a algum sistema de flexibilidade
        list_os_nv = []
        ActiveOSsUsuario = TbFlexActiveSO.objects.all().order_by("tb_faso_os__tb_so_num")
        StatusSL = TbFlexSoStatus.objects.get(tb_flex_so_st_stt='Desabilitada')
        for OS in ActiveOSsUsuario:
            if(OS.tb_faso_id_stt_os != StatusSL  and len(TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_faso_os)) > 0 ):
                list_os_nv.append({"num": OS.tb_faso_os.tb_so_num, "Status":"Editável" })
        return render(request, 'flexibilidade/a1flx_p2_os_control.html', {'list_os': list_os_nv})


    @verify_user(tool='A1FlexDash')
    def post(self, request):
        num_os = request.POST.get('os')  # Unico item recebido da tela get
        #dash = DashBoardsFlex(num_os)  # Inicia a classe com o número da OS uma vez só e depois distribui as variáveis
        #plan_sis, header_sis = dash.flex_dash_table_sis()
        #plan_pipe, header_pipe = dash.flex_dash_table_pipe()
        #dict_status, weeks = dash.flex_dash_status()  # Computa os dados do dashboard de status
        #dict_linhas = dash.flex_dash_linhas()
        #list_prog = dash.flex_dash_prog()
        #dict_h_rev = dash.flex_dash_revs()
        #prog_percent = [round(100*p/sum(list_prog), 2) for p in list_prog]
        #dict_dt = dash.flex_dash_dados()

        ctrl = request.session['user_info']['A1FlexDash']

        # dados = {'sis': plan_sis, 'h_sis': header_sis, 'pipe': plan_pipe, 'h_pipe': header_pipe, 'dict_misc': dict_dt,
        #          'linhas': dict_linhas, 'prog': list_prog, 'prog_percent': prog_percent, 'lvl_ctrl': ctrl, 'os': num_os,
        #          'horas_rev': dict_h_rev, 'dict_status': dict_status, 'semanas': weeks}
        #dados = {'dict_misc': dict_dt,
        #         'linhas': dict_linhas, 'prog': list_prog, 'prog_percent': prog_percent, 'lvl_ctrl': ctrl, 'os': num_os,
        #         'horas_rev': dict_h_rev}
        dados = {'lvl_ctrl': ctrl, 'os': num_os }


        return render(request, 'flexibilidade/a1flx_p2_dashboards.html', dados)

class A1FlexAlterarSistema(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        Username = request.session['user_info']['username']
        Person = TbPerson.objects.filter(tb_per_id_ldap=Username).first()
        IDPipeFlex = request.POST.get('IDPipe')
        SistemaNovo = request.POST.get('SistemaNovo')
        NUMOS = request.POST.get('OS')
        OS = TbServiceOrder.objects.get(tb_so_num=NUMOS)
        br_tz = pytz.timezone('America/Sao_Paulo')
        Linha = TbPipeFlex.objects.get(tb_pf_id=IDPipeFlex)
        Historico = TbPipeFlexHistory()
        SistemaBD = TbSystemFlex.objects.filter(tb_sf_id_so=OS.tb_so_id, tb_sf_name=SistemaNovo).order_by('-tb_sf_rev').first()
        if SistemaBD:
            # Se o sistema novo já exisitir no banco de dados, atualiza o remark e jogar a linha nele
            SistemaAntigo = Linha.tb_pf_id_sf
            WorkSystemFlexAntigo = TbWorkSystemFlex.objects.get(tb_wsf_id_sf=SistemaAntigo)
            WorkSystemFlexAntigo.tb_wsf_total_lines -= 1
            WorkSystemFlexAntigo.tb_wsf_calc_lines -= 1
            WorkSystemFlexAntigo.save()
            Linha.tb_pf_id_sf = SistemaBD
            Linha.save()
            WorkSystemFlexNovo = TbWorkSystemFlex.objects.filter(tb_wsf_id_sf=SistemaBD).first()
            if (WorkSystemFlexNovo):
                WorkSystemFlexNovo.tb_wsf_total_lines += 1
                WorkSystemFlexNovo.tb_wsf_calc_lines += 1
                WorkSystemFlexNovo.save()
            else:
                TotalLinhas = len(TbPipeFlex.objects.filter(tb_pf_id_sf=SistemaNovo))
                WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistemaNovo, tb_wsf_total_lines=TotalLinhas, tb_wsf_calc_lines=TotalLinhas)
                WSFNV.save()
        else:
            # Se o sistema novo não exisitir no banco de dados, cria-se o sistema
            SistemaBD = TbSystemFlex(tb_sf_name=SistemaNovo,tb_sf_id_so=OS, tb_sf_rev=0)
            SistemaBD.save()
            FlexTime = TbSystemFlexTime()
            FlexTime.tb_sft_id_st = TbStatus.objects.get(tb_st_work_status="Aguardando Tubulação (F0)")
            FlexTime.tb_sft_id_sf = SistemaBD
            FlexTime.tb_sft_time_update = datetime.now(br_tz)
            FlexTime.save()
            Linha.tb_pf_id_sf = SistemaBD
            Linha.save()
            WSFNV = TbWorkSystemFlex(tb_wsf_id_sf=SistemaBD, tb_wsf_total_lines=1, tb_wsf_calc_lines=1)
            WSFNV.save()

        # Atualiza o histórico de mudança de sistema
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

class A1FlexDetalhesSistemaID(View):
    @verify_user(tool='A1FlexDetalhesSistema')
    def get(self, request, ID=None):
        Sistema = Infoimports.objects.get(id=ID)
        IbelDatas = IbelData.objects.filter(ddsid=Sistema)
        Linhas = [x.line_no for x in IbelDatas if x.rigid_ptr == 0]
        LinhasUnico = sorted(list(dict.fromkeys(Linhas)))
        InputCtrl = InputControl.objects.filter(ddsid=Sistema)[0]

        InfoImpDict = {'InfoImports_records': Sistema, "Linhas": LinhasUnico, "Controle": InputCtrl,
                       "DataEnvio": Sistema.dataenvio}
        return render(request, 'flexibilidade/a1flx_p3_detalhes_sistema.html', context=InfoImpDict)


class A1FlexRemoverSistema(View):
    @verify_user(tool='A1FlexRemoverSistema')
    def post(self, request, OS=None, Sistema=None, Rev=None):
        infoimp = Infoimports.objects.filter(os=OS, sistema=Sistema, revisão=Rev).first()
        Sistemat = TbSystemFlex.objects.filter(tb_sf_id_inim=infoimp).first()
        Atividade = TbAtividadesFlex.objects.filter(tb_atvflex_id_inim=infoimp).first()
        if(Sistemat or Atividade):
            response_data = {}
            response_data['result'] = 'Create post successful!'
            response_data['Erro'] = "Não é possível remover sistema vinculado!";
            return HttpResponse(
                json.dumps(response_data),
                content_type="application/json"
            )
        else:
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
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax or request.method == 'POST':
            if form.is_valid():
                # (0)Recebe os dados de uma primeira tentativa e verifica se já existe no banco de dados
                if (Infoimports.objects.all().filter(os=form.cleaned_data['os']).filter(
                        sistema=form.cleaned_data['sistema']).filter(revisão=form.cleaned_data['revisao']).count() > 0):
                    InfoImpT = Infoimports.objects.filter(os=form.cleaned_data['os'],
                                                         sistema=form.cleaned_data['sistema'],
                                                         revisão=form.cleaned_data['revisao']).first()
                    AtivImp = TbAtividadesFlex.objects.filter(tb_atvflex_id_inim=InfoImpT).first()
                    Sistema = TbSystemFlex.objects.filter(tb_sf_id_inim=InfoImpT).first()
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
                            save_task_user_id(TSK)
                            task_id = TSK.task_id

                        else:
                            TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                  form.cleaned_data['revisao'],
                                                  form.files['image'].name, )
                            save_task_user_id(TSK)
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
                        if(Sistema or AtivImp):
                            return render(request, 'flexibilidade/a1flx_p3_upload_modelo.html', {'form': form,
                                                                                             'errovinculo': 'Não é possível substituir um modelo 3D vinculado!'})
                        else:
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
                            save_task_user_id(TSK)
                            task_id = TSK.task_id
                            form.save()

                        else:
                            TSK = Converter.delay(form.cleaned_data['os'], form.cleaned_data['sistema'],
                                                  form.cleaned_data['revisao'],
                                                  form.files['image'].name, )
                            save_task_user_id(TSK)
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

class VinculoPDMS(View):
    @verify_user(tool='A1FlexCtrl')
    def post(self, request):
        if request.POST.get('Funcao') == "ConfsGerais":
            NohCaesar = request.POST.get('NohCaesar')
            CoordXNavis = request.POST.get('CoordXNavis')
            CoordYNavis = request.POST.get('CoordYNavis')
            CoordZNavis = request.POST.get('CoordZNavis')

            if(CoordXNavis is None): CoordXNavis=0;
            if(CoordYNavis is None): CoordYNavis=0;
            if(CoordZNavis is None): CoordZNavis=0;

            CasoOpe = request.POST.get('CasoOpe')
            IDInim = request.POST.get('IDInim')
            Infoimp = Infoimports.objects.get(id = IDInim)

            Infoimp.NodeReferenciaDeslocamento = NohCaesar;
            Infoimp.ReferenciaDeslocamentoX = CoordXNavis;
            Infoimp.ReferenciaDeslocamentoY = CoordYNavis;
            Infoimp.ReferenciaDeslocamentoZ = CoordZNavis;
            Infoimp.CasoOperacaoSelecionado = CasoOpe;
            Infoimp.save()
            response_data = {}
            response_data['result'] = 'Post com Sucesso!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")

        if request.POST.get('Funcao') == "AgendarImportacao":
            IDInim = request.POST.get('IDInim')
            IDSistema = request.POST.get('IDSistema')
            Infoimp = Infoimports.objects.get(id = IDInim)
            SistemaF = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
            
            Erros = []
            if(Infoimp.NodeReferenciaDeslocamento is None):
               Erros.append("Nó de referência Caesar II não cadastrado!")
            if(Infoimp.ReferenciaDeslocamentoX is None):
               Erros.append("Referência de deslocamento X inválida!")
            if(Infoimp.ReferenciaDeslocamentoY is None):
               Erros.append("Referência de deslocamento Y inválida!")
            if(Infoimp.ReferenciaDeslocamentoZ is None):
               Erros.append("Referência de deslocamento Z inválida!")

            if(Infoimp.NodeReferenciaDeslocamento and Infoimp.ReferenciaDeslocamentoX and Infoimp.ReferenciaDeslocamentoY and Infoimp.ReferenciaDeslocamentoZ):
                NoEncontrado = False;
                NodalCoordinatesSistema = InputNodalCoordinates.objects.filter(ddsid=Infoimp)
                for nodal in NodalCoordinatesSistema :
                    if(nodal.from_node == Infoimp.NodeReferenciaDeslocamento):
                        Infoimp.DeslocamentoX = Infoimp.ReferenciaDeslocamentoX - nodal.from_node_x;
                        Infoimp.DeslocamentoY = Infoimp.ReferenciaDeslocamentoY - nodal.from_node_y;
                        Infoimp.DeslocamentoZ = Infoimp.ReferenciaDeslocamentoZ - nodal.from_node_z;
                        Infoimp.save()
                        NoEncontrado = True;
                        break;
                    if(nodal.to_node == Infoimp.NodeReferenciaDeslocamento):
                        Infoimp.DeslocamentoX = Infoimp.ReferenciaDeslocamentoX - nodal.to_node_x;
                        Infoimp.DeslocamentoY = Infoimp.ReferenciaDeslocamentoY - nodal.to_node_y;
                        Infoimp.DeslocamentoZ = Infoimp.ReferenciaDeslocamentoZ - nodal.to_node_z;
                        Infoimp.save()
                        NoEncontrado = True;
                        break;
                if(NoEncontrado == False):
                    Erros.append("Nó Caesar II não encontrado!")

                DadosTabela = TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=Infoimp, tb_itr_id_sistema=SistemaF)
                for DadosTab in DadosTabela:
                    NoEncontrado = False
                    for nodal in NodalCoordinatesSistema:
                        if nodal.from_node == DadosTab.tb_itr_node_caesar:
                            DadosTab.tb_itr_pos_x = nodal.from_node_x + Infoimp.DeslocamentoX
                            DadosTab.tb_itr_pos_y = nodal.from_node_y + Infoimp.DeslocamentoY
                            DadosTab.tb_itr_pos_z = nodal.from_node_z + Infoimp.DeslocamentoZ
                            DadosTab.save()
                            NoEncontrado = True;
                            break;
                        if(nodal.to_node == DadosTab.tb_itr_node_caesar):
                            DadosTab.tb_itr_pos_x = nodal.to_node_x + Infoimp.DeslocamentoX
                            DadosTab.tb_itr_pos_y = nodal.to_node_y + Infoimp.DeslocamentoY
                            DadosTab.tb_itr_pos_z = nodal.to_node_z + Infoimp.DeslocamentoZ
                            DadosTab.save()
                            NoEncontrado = True;
                            break;
                    if(NoEncontrado == False):
                        Erros.append("(" + str(DadosTab.tb_itr_id_relatorio) + ")Nó " + str(DadosTab.tb_itr_node_caesar) +" não encontrado no modelo Caesar II!")

            InfoimportsAgenda.objects.filter(InfoImportsAgenda_id_inim=Infoimp).delete();
            if(len(Erros)==0):
                #Agendar
                
                Agendamento = InfoimportsAgenda(InfoImportsAgenda_id_inim=Infoimp, InfoImportsAgenda_Operacao="Importar", InfoImportsAgenda_id_sf=SistemaF);
                Agendamento.save();
            response_data = {}
            response_data['Erros'] = Erros
            response_data['result'] = 'Post com Sucesso!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")

        if request.POST.get('Funcao') == "ProcessarArquivoExcel":
            IDSistema = request.POST.get('IDSistema')
            Arquivo = request.FILES['Arquivo']
            SistemaF = TbSystemFlex.objects.get(tb_sf_id=IDSistema)
            Infoimp = SistemaF.tb_sf_id_inim
            TbItensTabelaRelatorio.objects.filter(tb_itr_id_inim=Infoimp, tb_itr_id_sistema=SistemaF).delete()
            wb = openpyxl.load_workbook(Arquivo, data_only=True)
            worksheet = wb["Tabela"]
            NumeroLinha = 2
            Cell = worksheet.cell(row=NumeroLinha, column=1)

            while (Cell.value != None):
                if(str(worksheet.cell(row=NumeroLinha, column=1).value).isnumeric()):
                    id_tab = worksheet.cell(row=NumeroLinha, column=1).value
                    rev_tab = worksheet.cell(row=NumeroLinha, column=2).value
                    imagem_tab = worksheet.cell(row=NumeroLinha, column=3).value
                    disciplina_tab = worksheet.cell(row=NumeroLinha, column=4).value
                    comentario_tab = worksheet.cell(row=NumeroLinha, column=5).value
                    tipico_tab = worksheet.cell(row=NumeroLinha, column=6).value
                    prioridade_tab = worksheet.cell(row=NumeroLinha, column=7).value
                    observacao_tab = worksheet.cell(row=NumeroLinha, column=8).value
                    iniciais_responsavel = worksheet.cell(row=NumeroLinha, column=9).value
                    NohCii = worksheet.cell(row=NumeroLinha, column=11).value
                    Responsavel = TbPerson.objects.filter(tb_per_initials=iniciais_responsavel, tb_per_status=1).first()

                    ItemRelatorio = TbItensTabelaRelatorio(tb_itr_id_inim=Infoimp,
                                                           tb_itr_rev_flex=rev_tab,
                                                           tb_itr_n_imagem=imagem_tab,
                                                           tb_itr_disciplina=disciplina_tab,
                                                           tb_itr_comentario=comentario_tab,
                                                           tb_itr_tipico_sugerido=tipico_tab,
                                                           tb_itr_prioridade=prioridade_tab,
                                                           tb_itr_observacao=observacao_tab,
                                                           tb_itr_responsavel_id=Responsavel,
                                                           tb_itr_id_sistema=SistemaF,
                                                           tb_itr_id_relatorio = id_tab,
                                                           tb_itr_node_caesar=NohCii)
                    ItemRelatorio.save()
                NumeroLinha+=1
                Cell = worksheet.cell(row=NumeroLinha, column=1)
            #print(file_in_memory.name)
            response_data = {}
            response_data['result'] = 'Post com Sucesso!'
            return HttpResponse(json.dumps(response_data), content_type="application/json")
