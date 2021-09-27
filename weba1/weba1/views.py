# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
import encodings.ascii
from os import path as ospath
from django.views import View
from django.shortcuts import render, redirect
from django.http import HttpResponse, FileResponse, JsonResponse
from django_celery_results.models import TaskResult

from a1hub.task_test import go_to_sleep
from .utils import login, verify_user
from tubulacao.utils import Tubulacao
from flexibilidade.utils import PigFlex
from tubulacao.utils import Tubulacao
from flexibilidade.utils import Flexibilidade
from a1hub.class_a1hub.class_lmt import Lmt
from a1hub.utils import intranet_to_hub_cg, intranet_to_hub_os
from flexibilidade.utils import Flexibilidade, PendFlex
from flexibilidade.a1flex_a1sup_flex import A1SupFlex
from intranet.utils import Person
from flexibilidade.models import TbSystemFlex
from a1hub.utils import get_unique_tool_access
from geral.aniv import main
class DownLoad(View):
    @verify_user()
    def get(self, request):
        task_id = request.session.get('task_id')
        #Ao final do progresso fornece o arquivo para download.
        file = ospath.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
        del request.session['task_id']
        if ospath.isfile(file):
            report = open(file, 'rb')
            return FileResponse(report, content_type='application/zip')
        return HttpResponse('Sem arquivos para download.')


class Home(View):
    @login
    def post(self, request):
        return redirect('/app')

    def get(self, request):
        if request.session.get('user_info'):
            del request.session['user_info']
        return render(request, 'login.html')


class AppPage(View):
    @verify_user()
    def get(self, request):
        return render(request, 'index.html')


class Manual(View):
    @verify_user()
    def get(self, request):
        file = ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))), 'static',
                            'A1-001-MUT-004 Manual A1 Ferramentas.pdf')
        return FileResponse(open(file, 'rb'), content_type='application/pdf')

#from a1hub.log import env_logs
class Test(View):
    #@verify_user()
    def get(self, request):
        # env_logs()
        #flex = Flexibilidade(2121)
        #intranet_to_hub_os()
        #intranet_to_hub_os()
        #t = Tubulacao(2121)
        #t.import_list(r"C:\e\importacao\\")
        #t.import_reports(r"\\carvalho\eng\SEA\Reports\OS-2121")
        context = request.session['user_info']
        #Civ = A1Civ.cad_lote(1, context, 31)
        #p = PigFlex(r'C:\e\flex\A1_OS2121_flexibilidade_R2.xlsm', 2121)
        #p.import_sys_flex()
        #p.insert_pipe_flex()
        #list = flex.get_list_status()
        """
        a = Flexibilidade(2121)
        df = a.get_list_pipe()

        args = list()
        args.append(2)
        args.append('W 360 x 57,8 kg/m')
        args.append('AAA-BBB-CCC')
        args.append(0.00000005)
        kwargs = [args,]
        #args = 2
        a = A1SupFlex(args, kwargs)
        #b = a(2, 'W 360 x 57,8 kg/m', 'AAA-BBB-CCC', 0.00000005)"""

        a = get_unique_tool_access('doglas.anjos', 'A1FlexCtrl')
        flex = Flexibilidade(2121)
        dict = {'atividade_sistema':'S029', 'linhas_totais':'3', 'linhas_calculo':'4', 'responsavel':'doglas.anjos',
                         'conexao':'SAAA', 'obs':'Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantium, totam rem aperiam, \n'
                                                 'eaque ipsa quae ab illo inventore veritatis et quasi architecto beatae vitae dicta sunt explicabo. Nemo enim ipsam voluptatem\n'
                                                 ' quia voluptas sit aspernatur aut odit aut fugit, sed quia consequuntur magni dolores eos qui ratione voluptatem sequi nesciunt.\n'
                                                 ' Neque porro quisquam est, qui dolorem ipsum quia dolor sit amet, consectetur, adipisci velit, sed quia non numquam eius modi\n'
                                                 ' tempora incidunt ut labore et dolore magnam aliquam quaerat voluptatem',
                                                 'rev': 6, 'hyd': '13', 'sus': '19', 'exp_flx': '116', 'ope': '11', 'freq': '',
                                                 'notes':'Lorem ipsum dolor sit amet, consectetur adipiscing elit, sed do eiusmod tempor incididunt ut labore et dolore \n'
                                                        ' magna aliqua. Ut enim ad minim veniam, quis nostrud exercitation ullamco laboris nisi ut aliquip ex ea commodo\n'
                                                        ' consequat. Duis aute irure dolor in reprehenderit in voluptate velit esse cillum dolore eu fugiat nulla pariatur.\n'
                                                        ' Excepteur sint occaecat cupidatat non proident, sunt in culpa qui officia deserunt mollit anim id est laborum',
                                                'link':'c://teste', 'retrabalho': 'SIM', 'per_horas': {'doglas.anjos': '12', 'marcelo.filho': '1', 'maiara.mariano': '5'}}
        #df = flex
        #pf = PendFlex(2121)
        #p =Person()
        #list_ = flex.get_dataframe()
        #pf.tub_pend_ok(578, 'doglas.anjos')
        #req_flex = (484, 'C:\\teste', 'C:\\teste', 'testes', 'TUBULAÇÃO', 'doglas.anjos')
        #r1 = pf.request_flex_request(req_flex)

        #solv_flex = (581, 'Teste finalizado', 'ACEITO', 'marcelo.filho')
        #r2 = pf.solver_flex(solv_flex)

        #df = pf.list_pend_flex_to_flex()
        #sys_flex = TbSystemFlex.objects.get(tb_sf_id=131)
        #flex.insert_hour_per(sys_flex, 'vinicius.oliveira', 5)
        #flex.insert_hour_per(sys_flex, 'thiago.oliveira', 5)


        #df = flex.insert_data(dict)

        #req_flex = (560, 'doglas.anjos')
        #pf.request_flex_final(req_flex)
        #l = Lmt(r'C:\e\LMT\LMT-30-11-2020.xlsx', 2121)
        #l.import_lmt()
        main()
        return render(request, 'test.html')



    def post(self, request):
        task = go_to_sleep.delay(5, 2)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})
