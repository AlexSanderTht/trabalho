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
        eap = {Obj_os.tb_so_num: [[[Obj_eap.id_eap, Obj_eap.eap_item, Obj_eap.eap_nome]
                                   for Obj_eap in Eap.objects.filter(id_proposta=Obj_pop)]
                                  for Obj_pop in Proposta.objects.filter(id_os=Obj_os.tb_so_id_os)]
               for Obj_os in TbServiceOrder.objects.filter(tb_so_status='Contrato Ativo')}
        context = {'Users': users, 'Classification': classificacao, 'CargoLevel': level,
                   'NumOS': os_num, 'AreaIntranet': disciplina, 'RhOCV':rh_ocv, 'CampoLivre':eap}
        return render(requests, 'a1hist/a1hist_histogramas.html', context=context)