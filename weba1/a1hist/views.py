# Importações do Django
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views import View
# Importações de bibliotecas back-end
from datetime import datetime, timedelta
from json import loads, dumps
import json
from .models import *
from a1hub.models import *
from intranet.models import *
from msys.models import *
from weba1.utils import verify_user


# Create your views here.
class A1Histogramas(View):
    @verify_user('A1Histogramas')
    def get(self, requests):
        users = TbPerson.objects.filter(tb_per_status=True).order_by('tb_per_name')
        os_num = TbServiceOrder.objects.filter(tb_so_status='Contrato Ativo')
        classificacao = TbHistClassificacao.objects.all()
        level = TbCargoLevel.objects.all()
        disciplina = TbAreas.objects.all()
        rh_ocv = TbTipoCusto.objects.all()
        aloc = [(aloc.tb_aloc_id, str(round(aloc.tb_aloc_desc*100))+"%") for aloc in TbAlocHistogramas.objects.all()]
        # aloc = TbAlocHistogramas.objects.all()
        context = {'Users': users, 'Classification': classificacao, 'CargoLevel': level,
                   'NumOS': os_num, 'AreaIntranet': disciplina, 'RhOCV':rh_ocv, 'AlocationPercent': aloc}
        return render(requests, 'a1hist/a1hist_histogramas.html', context=context)

    @verify_user('A1Histogramas')
    def post(self, requests):
        if requests.is_ajax():
            if 'OsSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                dados_registered = json.loads(requests.POST.get('OsSelect'))
                eap = {dados_registered:[[Obj_eap.id_eap, Obj_eap.eap_item, Obj_eap.eap_nome]
                         for Obj_eap in Eap.objects.filter(id_proposta=Obj_pop)]
                        for Obj_pop in Proposta.objects.filter(id_os=dados_registered)}

                return JsonResponse({"EapFiltered": eap})


class A1HistogramasDisciplina(View):
    @verify_user('A1Histogramas')
    def post(self, requests):
        if requests.is_ajax():
            if 'DiscSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                disc_registered = json.loads(requests.POST.get('DiscSelect'))
                discipline = [(area.tb_area_id, area.tb_area_descricao) for area in TbAreas.objects.filter(tb_area_id=disc_registered)]

                return JsonResponse({"DiscFiltered": discipline})


class A1HistogramasCadastro(View):
    @verify_user('A1Histogramas')
    def post(self, requests):
        if requests.is_ajax():
            if 'DadosFormSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                dados_registered = json.loads(requests.POST.get('DadosFormSelect'))

                # discipline = TbAreas.objects.filter(tb_area_id=dados_registered['Nome'])

                return JsonResponse({"DadosFiltered": dados_registered})