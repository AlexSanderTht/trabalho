# Importações do Django
import pandas as pd
from django.http import HttpResponse, JsonResponse, FileResponse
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
from a1hub.utils import save_task_user_id
from a1hub.models import TbPerson, TbServiceOrder
from intranet.models import *
from msys.models import *
from weba1.utils import verify_user, upload
from a1hub.utils import return_person_by_login
from django_pandas.io import read_frame
from .revision import *



# Create your views here.
class A1Histogramas(View):
    """
    A função get abaixo traz Nome, Classificação, nível do cargo, Projeto, Disciplina, Rh/OCH, ID_disciplina, Alocação e EAP.
    O post filtra todas as Eap's conforme a OS selecionada.
    """
    @verify_user('A1Histogramas')
    def get(self, requests):
        person = return_person_by_login(requests.session['user_info']['id_user'])
        users = TbPerson.objects.filter(tb_per_status=True).order_by('tb_per_name')
        if person:
            os_num = list(set([i.tb_control_id_os for i in TbControlOsHist.objects.filter(tb_control_id_per=person)]))
        else:
            os_num = []
        rev_os = TbHistogramas.objects.all()
        classificacao = TbHistClassificacao.objects.all()
        level = TbCargoLevel.objects.all()
        disciplina = TbAreas.objects.all()
        rh_ocv = TbTipoCusto.objects.all()
        os_rev = {i.tb_so_num:[i.tb_so_id,{j.tb_hist_rev:verify_if_object_exist(TbExcelView.objects.filter(tb_ex_vw_id_hist=j, tb_ex_vw_type_excel='HIST').last())
          for j in TbHistogramas.objects.filter(tb_hist_id_os=TbServiceOrder.objects.get(tb_so_num=i))}] for i in os_num}

        context = {'Users': users, 'Classification': classificacao, 'CargoLevel': level, 'OSRev':os_rev,
                   'NumOS': os_num, 'AreaIntranet': disciplina, 'RhOCV':rh_ocv}
        return render(requests, 'a1hist/a1hist_histogramas.html', context=context)

    @verify_user('A1Histogramas')
    def post(self, requests):
        is_ajax = requests.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'OsSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                id_projeto = json.loads(requests.POST.get('OsSelect'))
                SO = TbServiceOrder.objects.get(pk=id_projeto)
                # Busca as eap's associadas a OS e armazena no dicionário
                eap = [(Obj_eap.id_eap, Obj_eap.eap_item, Obj_eap.eap_nome)
                            if Obj_eap.id_pai != None else None
                          for Obj_pop in Proposta.objects.filter(id_os=SO.tb_so_id_os, proposta_tipo='ECC')
                         for Obj_eap in Eap.objects.filter(id_proposta=Obj_pop)]

                return JsonResponse({"EapFiltered": eap})


class AprovacaoHistogramas(View):
    """
    A função get abaixo exibe a tela de aprovação conforme as permissões.
    """
    @verify_user('A1Histogramas')
    def get(self, requests):
        person = return_person_by_login(requests.session['user_info']['id_user'])
        list_os = list(set([(i.tb_control_id_os, i.tb_control_id_tipo) for i in TbControlOsHist.objects.filter(tb_control_id_per=person)]))
        list_de_histogramas = list()
        for os, tipo_usuario_os in list_os:
            list_hitogramas = TbHistogramas.objects.filter(tb_hist_id_os=os).order_by("tb_hist_rev")
            list_aux = [(
              verify_if_object_exist(TbExcelView.objects.filter(tb_ex_vw_id_hist=i.tb_hist_id, tb_ex_vw_type_excel='HIST').last()),
              TbLogHistogramas.objects.filter(tb_log_id_hist=i.pk).latest('tb_log_date').tb_log_id_per.tb_per_name, os.tb_so_id, os.tb_so_num, person.tb_per_id,
              tipo_usuario_os, i.tb_hist_id, i.tb_hist_rev, i.tb_hist_status,
              TbLogHistogramas.objects.filter(tb_log_id_hist=i.pk).order_by(
                  "-tb_log_date").first().tb_log_date.strftime("%d/%m/%Y"), verify_if_exists_file_xlsx_comp_hist(i)) if TbLogHistogramas.objects.filter(
                tb_log_id_hist=i.pk).order_by("-tb_log_date").first()
              else (
                verify_if_object_exist(TbExcelView.objects.filter(tb_ex_vw_id_hist=i.tb_hist_id, tb_ex_vw_type_excel='HIST').last()),
                TbLogHistogramas.objects.filter(tb_log_id_hist=i.pk).latest('tb_log_date').tb_log_id_per.tb_per_name, os.tb_so_id, os.tb_so_num, person.tb_per_id,
                tipo_usuario_os, i.tb_hist_id, i.tb_hist_rev, i.tb_hist_status, '',
                verify_if_exists_file_xlsx_comp_hist(i))
              for i in list_hitogramas]
            list_de_histogramas.extend(list_aux)

        return render(requests, 'a1hist/aprovacao_hist.html', context={'list_rows': list_de_histogramas})

    def post(self, requests):
        status = requests.POST["Status"]
        idhist = requests.POST["IdHist"]
        tipo_usuario = requests.POST["TipoUsuario"]
        id_login = return_person_by_login(requests.session['user_info']['id_user'])
        histograma = TbHistogramas.objects.get(pk=idhist)
        var = netx_status_a1hist(status, int(tipo_usuario))
        histograma.tb_hist_status = var
        histograma.save()
        cadastro_log(histograma.tb_hist_id_os.pk, id_login)

        if var == status_hist_aprv:
            cadastra_alocacao_a1sys(idhist)
        if histograma.tb_hist_rev > 0:
            if var == status_hist_aprv or var == status_hist_liberado:
                data_revision = {'OsNum': histograma.tb_hist_id_os.pk, 'RevHist': histograma.tb_hist_rev}
                save_task_user_id(create_xlsx_comparing_reviews.delay(data_revision))
        return JsonResponse({"Data": ''})

class Controle(View):
    """
    O get abaixo envia os dados da tabela tb_service_order e da tabela tb_person do db_a1hub
    via context, podendo ser apresentado de acordo com a coluna chamada no front.
    """
    @verify_user('A1HistControleOS')
    def get(self, requests):
        users = TbPerson.objects.filter(tb_per_status=True).order_by('tb_per_name')
        # os_num = TbServiceOrder.objects.filter(tb_so_status='Contrato Ativo')
        unidade = {i.tb_un_neg_id:i.tb_un_neg_cod[-3:]
                   for i in TbUnidadeNegocio.objects.filter(tb_un_neg_exibir='sim')
                    if i.tb_un_neg_id == 2 or i.tb_un_neg_id == 3 or i.tb_un_neg_id == 4}

        context = {'UND': unidade, 'Colaborador': users}
        return render(requests, 'a1hist/controle_os.html', context=context)

    """
    Este post é dedicado ao cadastro do id da OS por id da pessoa no banco 
    conforme a seleção 1 para PMO ou 2 para Gestor,
    e retorna para o front a mensagem de existe caso dado seja encontrado no banco ou criado caso contrário.  
    """
    @verify_user('A1HistControleOS')
    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'DadosControleOS' in request.POST:
                data_dict = json.loads(request.POST.get('DadosControleOS'))
                id_os = data_dict['ID_OS']
                id_tipo = data_dict['ID_TIPO']
                id_user = data_dict['ID_COLAB']
                mensagem = ''
                obj_data_hist = TbControlOsHist.objects.filter(tb_control_id_os=id_os,
                                                               tb_control_id_per=id_user)

                if obj_data_hist.exists():
                    obj_data_hist = obj_data_hist[0]
                    obj_data_hist.tb_control_id_os = TbServiceOrder.objects.get(pk=id_os)
                    obj_data_hist.tb_control_id_tipo = id_tipo
                    obj_data_hist.tb_control_id_per = TbPerson.objects.get(pk=id_user)
                    mensagem = 'existe'
                    obj_data_hist.save()
                else:
                    obj_data_hist = TbControlOsHist(tb_control_id_os=TbServiceOrder.objects.get(pk=id_os),
                                                    tb_control_id_tipo=id_tipo,
                                                    tb_control_id_per=TbPerson.objects.get(pk=id_user))
                    mensagem = 'criado'
                    obj_data_hist.save()

                return JsonResponse({"DataSuccess": mensagem})


class FiltraOS(View):
    @verify_user('A1HistControleOS')
    def post(self, request):
        unidade = json.loads(request.POST.get('FiltraOS'))
        os_num = {j.tb_so_id: j.tb_so_num
                  for i in TbOs.objects.filter(tb_os_unid_neg=int(unidade), tb_os_exibir='sim',tb_os_status='Contrato Ativo')
                  for j in TbServiceOrder.objects.filter(tb_so_id_os=i.pk)}
        colab = {j.tb_per_id: j.tb_per_name
                  for i in TbCgContrato.objects.filter(tb_cg_c_id_un_neg=unidade, tb_cg_c_status=1)
                  for j in TbPerson.objects.filter(tb_per_id_cg=i.tb_cg_c_id_cg.pk, tb_per_status=True)}
        colab_sorted = sorted(colab.items(), key=lambda x: x[1])
        return JsonResponse({'OS': os_num, 'User': colab_sorted})


class PesquisaAcessoOS(View):
    """
    Este post recebe o ID da OS vindo do front e através do list comprehension
    retorna a lista de id's da OS, ocupação e usuários de acordo com a OS
    """
    @verify_user('A1HistControleOS')
    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'PesquisaAcessoOS' in request.POST:
                data = json.loads(request.POST.get('PesquisaAcessoOS'))
                if int(data['ID_OS']) != 0 and int(data['ID_USER']) != 0:
                    data_dict = [(i.tb_control_id_os.tb_so_id,
                                  i.tb_control_id_os.tb_so_num,
                                  'Planejador' if i.tb_control_id_tipo == 1 else 'Gestor',
                                  i.tb_control_id_per.tb_per_id,
                                  i.tb_control_id_per.tb_per_name)
                                 for i in TbControlOsHist.objects.filter(tb_control_id_os=int(data['ID_OS']), tb_control_id_per=int(data['ID_USER']))]

                elif int(data['ID_OS']) == 0:
                    data_dict = [(i.tb_control_id_os.tb_so_id,
                                  i.tb_control_id_os.tb_so_num,
                                  'Planejador' if i.tb_control_id_tipo == 1 else 'Gestor',
                                  i.tb_control_id_per.tb_per_id,
                                  i.tb_control_id_per.tb_per_name)
                                 for i in TbControlOsHist.objects.filter(tb_control_id_per=int(data['ID_USER']))]
                else:
                    data_dict = [(i.tb_control_id_os.tb_so_id,
                                  i.tb_control_id_os.tb_so_num,
                                  'Planejador' if i.tb_control_id_tipo == 1 else 'Gestor',
                                  i.tb_control_id_per.tb_per_id,
                                  i.tb_control_id_per.tb_per_name)
                                 for i in TbControlOsHist.objects.filter(tb_control_id_os=int(data['ID_OS']))]

                return JsonResponse({"DataSearchSuccess": data_dict})


class RemoveAcessoOS(View):
    """
    A fução abaixo recebe o dict de id da OS e colaborador vindo pelo ajax
    e após remove o registro do banco.
    """
    @verify_user('A1HistControleOS')
    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'RemoveAcessoControleOS' in request.POST:
                data_dict = json.loads(request.POST.get('RemoveAcessoControleOS'))
                id_os = data_dict['ID_OS']
                id_user = data_dict['ID_PER']
                user_os = TbControlOsHist.objects.filter(tb_control_id_os=id_os, tb_control_id_per=id_user)
                if user_os.exists():
                    user_os[0].delete()

                return JsonResponse({"DeleteUserSuccess": id_user})


class DropFileHistograma(View):
    """
    Função recebe o arquivo .xlsx, tratao e cadastra no banco através da função percorre_xlsx(),
    esta também é responsável por retornar os erros caso haja algo no arquivo fora do pré-estabelecido.
    """
    @verify_user('A1Histogramas')
    def post(self, request):
        # Pega o arquivo .xlsx recebido pelo dropzone
        drop_file = upload(request.FILES.get('ArquivoHist'))
        id_login = return_person_by_login(request.session['user_info']['id_user'])
        # Recebe os dicionários formatado com base no arquivo
        task = percorre_xlsx(drop_file, id_login)

        return JsonResponse({'HistData':task})


class PesquisaRevisaoOS(View):
    """
    Função responsável por retornar revisões da OS.
    """
    @verify_user('A1Histogramas')
    def post(self, requests):
        is_ajax = requests.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'RevisionSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                id_os_select = json.loads(requests.POST.get('RevisionSelect'))
                list_revision = [i.tb_hist_rev for i in TbHistogramas.objects.filter(tb_hist_id_os=id_os_select)]
                return JsonResponse({"RevisionOS": list_revision})


class AtualizaTabela(View):
    """
    Função responsável por devolver dataframe histograma e header da tabela
    conforme id da OS fornecido.
    """
    @verify_user('A1Histogramas')
    def post(self, requests):
        is_ajax = requests.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'OsTable' in requests.POST:
                # Pega o input do formulário preenchido.
                os_select = json.loads(requests.POST.get('OsTable'))
                try:
                    histograma = dataframe_from_xlsx(os_select)
                    head_histograma = head_dataframe_from_xlsx(os_select)
                    title = 'OS - ' + str(os_select['NUM_OS']) + ' Revisão ' + str(os_select['Rev'])
                    result = render_to_string('a1hist/table.html',
                                         {'title': title, 'dataframe': histograma, 'header': list(histograma),
                                          'aux_header': head_histograma})
                except:
                    result = ''

                return JsonResponse({'HistData': result})



class RevisionHistograma(View):
    """
    Função responsável por comparar revisões
    """
    @verify_user('A1Histogramas')
    def get(self, request, os, rev, type_excel):
        request.session['hist_os'] = os
        request.session['hist_rev'] = rev
        comp_histograma = revision_from_xlsx(os,rev,type_excel)
        head_comp_histograma = head_revision_from_xlsx(os,rev,type_excel)
        title = 'Comparativo OS - '+ str(os) + ' revisão ' + str(rev) + ' com ' + 'revisão ' + str(rev-1)

        r = render_to_string('a1hist/table_rev.html', {'title_comp':title,'dataframe_comp': comp_histograma, 'header_comp': list(comp_histograma), 'aux_head_rev':head_comp_histograma})
        return JsonResponse({'CompRevHist': r})


class A1HistogramasFuncao(View):
    """
    O post abaixo filtra todas as areas conforme ID do usuário selecionada
    e devolve uma lista com a descrição da função e id.
    """
    @verify_user('A1Histogramas')
    def post(self, requests):
        is_ajax = requests.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'UserSelect' in requests.POST:
                # Pega o input do formulário preenchido.
                user_registered = json.loads(requests.POST.get('UserSelect'))
                function_filtered = [(Obj_function.tb_func_id, Obj_function.tb_func_descricao, Obj_function.tb_func_descricao[-2:],Obj_area.tb_area_id)
                                    for Obj_id_intranet in TbPerson.objects.filter(tb_per_id=user_registered)
                                    for Obj_user in TbCgContrato.objects.filter(tb_cg_c_id_cg=Obj_id_intranet.tb_per_id_cg, tb_cg_c_data_fim=None)
                                    for Obj_function in TbFuncoes.objects.filter(tb_func_id=Obj_user.tb_cg_c_id_funcao.pk)
                                    for Obj_area in TbAreas.objects.filter(tb_area_id=Obj_user.tb_cg_c_id_area.pk)]

                return JsonResponse({"FunctionFiltered": function_filtered})


class A1HistogramasCadastro(View):
    """
    O post abaixo recebe todos os dados do formulário e cadastra no banco.
    Tal função também é chamada ao dropar o arquivo xlsx.
    """
    @verify_user('A1Histogramas')
    def post(self, requests):
        is_ajax = requests.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'DadosFormSelect' in requests.POST:
                dados_registered = json.loads(requests.POST.get('DadosFormSelect'))
                id_login = return_person_by_login(requests.session['user_info']['id_user'])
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
                data_ini = dados_registered['DataInicio']
                data_fim = dados_registered['DataFim']
                id_eap = int(dados_registered['IDEAP'])
                observ = dados_registered['Observ']
                aloc = dados_registered['Aloc']

                # A função abaixo recebe o id da OS fornecidos pelo Ajax trata-os e cadastra o histograma no banco.
                obj_hist = retorna_histograma(id_projeto)

                # A função abaixo recebe os argumentos fornecidos pelo Ajax trata-os e cadastra o histograma no banco.
                objeto_get_data(obj_hist, name_input, id_nome, id_classificacao, id_nivel, id_disciplina, id_rh_ocv,id_eap, observ, aloc, data_ini, data_fim)

                # Abaixo é chamado a função de log após cadastrar os dados
                cadastro_log(id_projeto, id_login)
                data_response = {}
                save_task_user_id(create_excel_hist.delay(obj_hist.pk))
                # create_excel_hist(obj_hist.pk, debug=True)
                return JsonResponse({"DadosFiltered": data_response})


class DownloadExcel(View):
    """Função retorna arquivo de template para download."""
    def get(self, request):
        path = 'C:\\A1fer\\htdocs\\a1ferramentas\weba1\\templates\\a1hist\\template_excel.xlsx'
        temp_file_xlsx = open(path, 'rb')
        return FileResponse(temp_file_xlsx, content_type='application/xlsx')


class A1HistogramasDownloadExcel(View):
    """Através do id do arquivo na tabela tb_excel_view retorna o arquivo filtrado"""
    def get(self, request, id):
        ObjExcelView = TbExcelView.objects.get(pk=id)
        dir_file_xlsx = ObjExcelView.tb_ex_vw_path
        file_xlsx = open(dir_file_xlsx, 'rb')
        return FileResponse(file_xlsx, content_type='application/xlsx')
