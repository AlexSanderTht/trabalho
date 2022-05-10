# Importações do Django
import pandas as pd
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views import View
from django.template import Context
from django.template.loader import get_template, render_to_string
# Importações de bibliotecas back-end
from datetime import datetime, timedelta, date
from json import loads, dumps
import json
from .models import *
from .utils import *
from a1hub.models import TbPerson, TbServiceOrder
from intranet.models import *
from msys.models import *
from weba1.utils import verify_user, upload
from django_pandas.io import read_frame
from dateutil.relativedelta import relativedelta


# Create your views here.
class A1Histogramas(View):
    """
    A função get abaixo traz Nome, Classificação, nível do cargo, Projeto, Disciplina, Rh/OCH, ID_disciplina, Alocação e EAP.
    O post filtra todas as Eap's conforme a OS selecionada.
    """
    @verify_user('A1Histogramas')
    def get(self, requests):
        users = TbPerson.objects.filter(tb_per_status=True).order_by('tb_per_name')
        os_num = TbServiceOrder.objects.filter(tb_so_status='Contrato Ativo')
        classificacao = TbHistClassificacao.objects.all()
        level = TbCargoLevel.objects.all()
        disciplina = TbAreas.objects.all()
        rh_ocv = TbTipoCusto.objects.all()

        context = {'Users': users, 'Classification': classificacao, 'CargoLevel': level,
                   'NumOS': os_num, 'AreaIntranet': disciplina, 'RhOCV':rh_ocv}
        return render(requests, 'a1hist/a1hist_histogramas.html', context=context)

    @verify_user('A1Histogramas')
    def post(self, requests):
        if requests.is_ajax():
            if 'OsSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                id_projeto = json.loads(requests.POST.get('OsSelect'))

                # Busca as eap's associadas a OS e armazena no dicionário
                eap = {id_projeto:[[Obj_eap.id_eap, Obj_eap.eap_item, Obj_eap.eap_nome]
                         for Obj_eap in Eap.objects.filter(id_proposta=Obj_pop)]
                        for Obj_pop in Proposta.objects.filter(id_os=id_projeto)}

                # Cadastra a OS no histograma e retorna a revisão
                obj_hist = retorna_histograma(id_projeto)

                return JsonResponse({"EapFiltered": eap})


class AprovacaoHistogramas(View):
    @verify_user('A1Histogramas')
    def get(self, requests):
        return render(requests, 'a1hist/aprovacao_hist.html')


class DropFileHistograma(View):
    @verify_user('A1Histogramas')
    def post(self, request):
        # Pega o arquivo .xlsx recebido pelo dropzone
        drop_file = upload(request.FILES.get('ArquivoHist'))
        # Recebe os dicionários formatado com base no arquivo
        task = percorre_xlsx(drop_file)

        return JsonResponse({'HistData':task})


class PreencheTabela(View):
    @verify_user('A1Histogramas')
    def post(self, request):
        # Pega o arquivo .xlsx recebido pelo dropzone
        drop_file = upload(request.FILES.get('ArquivoHist'))
        # Recebe os dicionários formatado com base no arquivo
        task = percorre_xlsx(drop_file)
        # data = read_frame(TbPerson.objects.all())
        t = render_to_string('a1hist/table.html', {'dataframe': task, 'header': list(task)})
        # return HttpResponse('<h1>Hello HttpResponse</h1>')
        return JsonResponse({'HistData':t})


class AtualizaTabela(View):
    @verify_user('A1Histogramas')
    def post(self, requests):
        if requests.is_ajax():
            if 'OsTable' in requests.POST:
                # Pega o input do formulário preenchido.
                os_select = json.loads(requests.POST.get('OsTable'))
                os_project = [os.tb_hist_id for os in TbHistogramas.objects.filter(tb_hist_id_os=os_select)]
                histograma = [[(p.tb_load_id_cg.tb_per_name,
                               p.tb_load_id_cl.tb_func_descricao,
                               p.tb_load_id_level.tb_level_desc,
                               p.tb_load_id_disc.tb_area_id,
                               p.tb_load_id_disc.tb_area_descricao,
                               p.tb_load_id_tipo.tb_tipo_desc,
                               os.tb_so_num,
                               p.tb_load_id_eap.eap_nome,
                               p.tb_load_obs,
                               p.tb_load_week,
                               datetime(p.tb_load_year, 1, 1) + relativedelta(weeks=+p.tb_load_week) - relativedelta(days=6),
                               datetime(p.tb_load_year, 1, 1) + relativedelta(weeks=+p.tb_load_week),
                               p.tb_load_aloc)
                               for os in TbServiceOrder.objects.filter(tb_so_id_os=p.tb_load_id_hist.tb_hist_id_os)]
                              for p in TbLoadPersonWeek.objects.filter(tb_load_id_hist=os_project[0])]

                return JsonResponse({'HistogramasPerson':histograma})

class A1HistogramasFuncao(View):
    """
    O post abaixo filtra todas as areas conforme a ID selecionada.
    """
    @verify_user('A1Histogramas')
    def post(self, requests):
        if requests.is_ajax():
            if 'UserSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                user_registered = json.loads(requests.POST.get('UserSelect'))
                function_filtered = {user_registered: [[Obj_function.tb_func_id, Obj_function.tb_func_descricao]
                                    for Obj_function in TbFuncoes.objects.filter(tb_func_id=Obj_user.tb_cg_c_id_funcao.pk)]
                                    for Obj_user in TbCgContrato.objects.filter(tb_cg_c_id_cg=user_registered, tb_cg_c_data_fim=None)}

                return JsonResponse({"FunctionFiltered": function_filtered})


class A1HistogramasCadastro(View):
    """
    O post abaixo recebe todos os dados do formulário e cadastra no banco.
    """
    @verify_user('A1Histogramas')
    def post(self, requests):
        if requests.is_ajax():
            if 'DadosFormSelect' in requests.POST:
                dados_registered = json.loads(requests.POST.get('DadosFormSelect'))
                name_input = dados_registered['NameInput']
                if name_input == 'user':
                    id_nome = int(dados_registered['IDNome'])
                else:
                    id_nome = dados_registered['TBD']
                id_classificacao = int(dados_registered['IDClassificacao'])
                id_nivel = int(dados_registered['IDNivelCargo'])
                id_projeto = int(dados_registered['IDProjetoOS'])
                id_disciplina = int(dados_registered['IDDisciplina'])
                id_rh_ocv = int(dados_registered['ID_RH_OCV'])
                data_ini = datetime.strptime(dados_registered['DataInicio'], "%Y-%m-%d").strftime("%W")
                data_fim = datetime.strptime(dados_registered['DataFim'], "%Y-%m-%d").strftime("%W")
                year_ini = datetime.strptime(dados_registered['DataInicio'], "%Y-%m-%d").strftime("%Y")
                year_fim = datetime.strptime(dados_registered['DataFim'], "%Y-%m-%d").strftime("%Y")
                id_eap = int(dados_registered['IDEAP'])
                observ = dados_registered['Observ']
                aloc = dados_registered['Aloc']

                # A função abaixo recebe o id da OS fornecidos pelo Ajax trata-os e cadastra o histograma no banco.
                obj_hist = retorna_histograma(id_projeto)

                # A função abaixo recebe os argumentos fornecidos pelo Ajax trata-os e cadastra o histograma no banco.
                objeto_get_data(obj_hist, name_input, id_nome, id_classificacao, id_nivel, id_disciplina, id_rh_ocv,
                                data_ini, data_fim, year_ini, year_fim, id_eap, observ, aloc)

                data_response = {}
                return JsonResponse({"DadosFiltered": data_response})