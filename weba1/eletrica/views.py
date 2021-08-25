# -*- coding: utf-8 -*-
"""
Created on Mon Mar  9 16:59:22 2020

@author: luiz.rocha
"""
import json
from django.http import FileResponse, JsonResponse, HttpResponse
from django.shortcuts import render
from django.views import View
from json import loads
# from .tables import Table
from .models import TbAcessoriosOs, TbOsProjeto, TbArea, TbSubArea
from weba1.utils import verify_user, upload
from rest_framework.decorators import api_view
from .utils import (return_tb_os, return_tb_area, return_tb_sub_area, return_tb_tipo_cabo, return_tb_funcao,
                    return_tb_funcao_os, return_tb_status, return_list, selected_opt,)

from a1hub.models import TbServiceOrder


def a1pro_list_options(requests):
    """
    Lista as opções em função do id do campo selecionado pelo usuário no front-end via AJAX pelo método GET.
    """
    if requests.method == 'GET':
        return JsonResponse({'resposta': return_list(requests.GET.get('table'), requests.GET.get('find'))})


def a1pro_select_insert(requests):
    """
    Obtém os dados da opção selecionada ou insere dados no banco.
    """
    if requests.method == 'GET':
        return JsonResponse({'status': selected_opt(requests.GET.get('table'), requests.GET.get('find'))})


def a1pro_exclude(requests):
    """
    Exclui o id selecionado.
    """
    if requests.method == 'POST':
        a1pro_dict = requests.session['a1pro']
        key = requests.POST.get('key')
        table = requests.POST.get('table')
        tb_data = Table(table).create().create_delete()
        status = tb_data.create_delete()
        if status == 'foi excluida':
            del a1pro_dict[key]
        requests.session['a1pro'] = a1pro_dict
        return JsonResponse({'status': status})


def a1pro_export_file(requests):
    """
    Obtém um arquivo com os dados do banco
    """
    if requests.method == 'GET':
        table = requests.GET.get('table')
        search = requests.GET.get('search', {})
        if search:
            search = loads(search)
        file = Table(table).create().create_select(search=search, file=True)
        return FileResponse(open(file, 'rb'))


def a1pro_import_file(requests):
    """
    Obtém um arquivo com os dados do banco
    """
    if requests.method == 'POST':
        table = requests.POST.get('table')
        file = upload(requests.FILES.get('file'))
        search = requests.POST.get('search', {})
        if search:
            search = loads(search)
        data = Table(table).create().create_insert(file)
        status = data['status'].value_counts()
        status = ''.join((f'{key} : {status[key]}; ' for key in status.keys()))
        return JsonResponse({'status': status})


@api_view(['GET', 'PUT', 'DELETE'])
def angular_test(request, pk):
    # find tutorial by pk (id)
    try:
        tutorial = TbAcessoriosOs.objects.get(pk=pk)
    except TbAcessoriosOs.DoesNotExist:
        return JsonResponse({'mensagem': 'A tabela não existe!'})


class A1Pro(View):
    """
    Classe para view do super aplicativo da elétrica, contendo as antigas telas em modais integrados por AJAX
    """

    @verify_user(tool='A1Pro')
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
        Tb_os = return_tb_os(2123)
        TbArea1 = return_tb_area(Tb_os, 'area_c', desc='Descrição da area C')
        TbSubArea1 = return_tb_sub_area(TbArea1, 'sub_areaC', desc='Descrição da subarea GG')
        TbTipoCabo1 = return_tb_tipo_cabo('T1', desc='descricao do cabo')
        TbTipoCabo2 = return_tb_tipo_cabo('T2', desc='descricao do cabo2')
        TbFuncao = return_tb_funcao(TbTipoCabo1, 'func001')
        TbFuncao2 = return_tb_funcao(TbTipoCabo2, 'func002', desc='função 002, fins diversos')
        TbFuncaoOs = return_tb_funcao_os(TbFuncao, Tb_os, register=True)
        TbFuncaoOs1 = return_tb_funcao_os(TbFuncao2, Tb_os, register=True)
        TbFuncaoOs1 = return_tb_funcao_os(TbFuncao, Tb_os, register=False)
        TbFuncaoOs2 = return_tb_funcao_os(TbFuncao2, Tb_os, register=False)
        status = return_tb_status('status_1', register=True, desc_en='description', desc_pt='descricao')
        status = return_tb_status('status_1', register=False, desc_en='description', desc_pt='descricao')
        request.session['a1pro'] = {}
        acesso = request.session['user_info']['A1Pro']

        if acesso < 4:  # Convidados (nível 4) não podem acessar
            return render(request, 'eletrica/a1pro.html', {'nvl_acc': acesso, 'list_os': return_list('TbOsProjeto')},)
        else:
            return render(request, 'error.html')


class RegisterOs(View):
    """
    View que registrar uma OS caso ela ainda não exista
    """
    def post(self, request):
        if request.is_ajax() and request.POST:
            # registra os formularios no banco
            data_register = {'num': request.POST.get('num'),
                             'sep': request.POST.get('sep'),
                             'client': request.POST.get('client'),
                             'project': request.POST.get('project'),
                             'num_proj': request.POST.get('num_proj'),
                             'initials': request.POST.get('initials_client'),
                             'unid': request.POST.get('unid_fabril'),
                             'path': request.POST.get('path')}
            search_fk = TbServiceOrder.objects.filter(tb_so_num=data_register['num'])
            if not search_fk:
                print("Cadastramento sem FK")
                cad_model = TbOsProjeto(tb_os_p_num=data_register['num'], tb_os_p_cod_cliente=data_register['initials'],
                                        tb_os_p_projeto=data_register['project'], tb_os_p_uni_fabril=data_register['unid'],
                                        tb_os_p_path=data_register['path'], tb_os_p_cliente=data_register['client'],
                                        tb_os_p_desc=data_register['num_proj'], tb_os_p_caracter_tag=data_register['sep'])
            else:
                fk = search_fk[0]
                print(fk)
                cad_model = TbOsProjeto(tb_os_p_num=data_register['num'], tb_os_p_cod_cliente=data_register['initials'],
                                        tb_os_p_projeto=data_register['project'],tb_os_p_uni_fabril=data_register['unid'],
                                        tb_os_p_path=data_register['path'], tb_os_p_cliente=data_register['client'],
                                        tb_os_p_desc=data_register['num_proj'],
                                        tb_os_p_caracter_tag=data_register['sep'], tb_os_p_id_os=fk.tb_so_id)
            cad_model.save()
            return HttpResponse(json.dumps(data_register), content_type='application/json')


class SearchOs(View):
    """
    View que pega a OS digita e exibe todos seus campos nos formularios
    post: Usa o numero da os para fazer a pesquisa no banco e entregar para o front end
    """

    def post(self, request):
        num_os = request.POST.get('num_os')
        print(num_os)
        search = TbOsProjeto.objects.filter(tb_os_p_num=num_os)
        if not search:
            print("achei nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:
            obj = search[0]
            datas = {
                'num': obj.tb_os_p_num,
                'sep': obj.tb_os_p_caracter_tag,
                'client': obj.tb_os_p_cliente,
                'project': obj.tb_os_p_projeto,
                'num_proj': obj.tb_os_p_desc,
                'initials': obj.tb_os_p_cod_cliente,
                'unid': obj.tb_os_p_uni_fabril,
                'path': obj.tb_os_p_path,
            }
            return HttpResponse(json.dumps(datas), content_type='application/json')


class UpdateOs(View):
    """
    View que atualiza os dados tirados da pesquisa feita na view SearchOs
    """
    def post(self, request):
        datas = {
                 'search': request.POST.get('num'),
                 'sep': request.POST.get('sep'),
                 'client': request.POST.get('client'),
                 'project': request.POST.get('project'),
                 'num_proj': request.POST.get('num_proj'),
                 'initials': request.POST.get('initials_client'),
                 'unid': request.POST.get('unid_fabril'),
                 'path': request.POST.get('path')}

        print(datas['search'])
        search = TbOsProjeto.objects.filter(tb_os_p_num=datas['search'])
        if not search:
            print("achamos nada")
        else:
            obj = search[0]
            if datas['sep']:
                obj.tb_os_p_caracter_tag = datas['sep']
            if datas['client']:
                obj.tb_os_p_cliente = datas['client']
            if datas['project']:
                obj.tb_os_p_projeto = datas['project']
            if datas['num_proj']:
                obj.tb_os_p_desc = datas['num_proj']
            if datas['initials']:
                obj.tb_os_p_cod_cliente = datas['initials']
            if datas['unid']:
                obj.tb_os_p_uni_fabril = datas['unid']
            if datas['path']:
                obj.tb_os_p_path = datas['path']
            obj.save()
            return HttpResponse(json.dumps(datas), content_type='application/json')


class DropOs(View):
    """
    View que exclui a OS caso ela não tenha cadastramento de area
    """
    def get(self, request):
        num_os = {'num_os': request.GET.get('num')}
        search = TbOsProjeto.objects.filter(tb_os_p_num=num_os['num_os'])
        obj_os = search[0]
        search_area = TbArea.objects.filter(tb_area_id_os_p=obj_os.tb_os_p_id)
        if not search_area:
            print("deu boa")
            obj_os.delete()
            return HttpResponse(json.dumps(num_os), content_type='application/json')
        else:
            print("deu ruim")
            return HttpResponse(json.dumps({'erro': 'Não podemos excluir sua OS pois ela tem uma area cadastrada'}))


class RegisterArea(View):
    """
    Classe que registrar os dados da Area no banco.
    """
    def post(self, request):
        data_register = {
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'os': request.POST.get('os'),
        }
        search_pk = TbOsProjeto.objects.filter(tb_os_p_num=data_register['os'])
        if not search_pk:
            return HttpResponse(json.dumps({'erro': 'OS não encontrada!'}), content_type='application/json')
        else:
            fk = search_pk[0]
            reg_datas = TbArea(tb_area_id_os_p=fk, tb_area_desc=data_register['desc'], tb_area_nome=data_register['cdg'])
            reg_datas.save()
            return HttpResponse(json.dumps(data_register), content_type='application/json')


class ListOptionsArea(View):
    """
    Classe que lista as opções no formulario para selecionar
    """
    def get(self, request):
        ids = {'ids': []}
        search_ids = TbArea.objects.all()
        for id in search_ids:
            ids['ids'].append(id.tb_area_nome)
        return HttpResponse(json.dumps(ids), content_type='application/json')


class ManipulationFormsArea(View):
    """
    Classe que manda os dados de acordo com o codigo da Area para o front end
    """
    def post(self, request):
        cdg_area = request.POST.get('cdg')
        print(cdg_area)
        search = TbArea.objects.filter(tb_area_nome=cdg_area)
        if not search:
            print("achei nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:
            obj = search[0]
            datas = {
                'cdg': obj.tb_area_nome,
                'desc': obj.tb_area_desc,
            }
            return HttpResponse(json.dumps(datas), content_type='application/json')


class UpdateArea(View):
    """
    Classe que atualiza os atributos do objeto
    """
    def post(self, request):
        datas = {
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
        }
        search = TbArea.objects.filter(tb_area_nome=datas['cdg'])
        if not search:
            print("Achamos nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:
            obj = search[0]
            if datas['desc']:
                obj.tb_area_desc = datas['desc']
            obj.save()
            return HttpResponse(json.dumps(datas), content_type='application/json')


class DropArea(View):
    """
    Classe que exclui o objeto se ele não existir uma Sub Area cadastrada
    """
    def get(self, request):
        cdg_area = request.GET.get('cdg')
        search = TbArea.objects.filter(tb_area_nome=cdg_area)
        obj_area = search[0]
        search_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area=obj_area)
        if not search_sub_area:
            print("deu boa")
            obj_area.delete()
            return HttpResponse(json.dumps(cdg_area), content_type='application/json')
        else:
            print("deu ruim")
            return HttpResponse(json.dumps({'erro': 'Não podemos excluir sua area pois ela tem uma sub area cadastrada'}))


class RegisterSubArea(View):
    """
    Classe que registra uma Sub Area
    """
    def post(self, request):
        datas = {
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'area': request.POST.get('area'),
        }
        search_fk = TbArea.objects.filter(tb_area_nome=datas['area'])
        if not search_fk:
            print("Não existe area com esse Codigo")
            return HttpResponse(json.dumps({'erro': 'Não existe area com esse Código!'}),
                                content_type='application/json')
        else:
            fk = search_fk[0]
            register_sub_area = TbSubArea(tb_sub_area_id_area=fk, tb_sub_area_nome=datas['cdg'],
                                          tb_sub_area_desc=datas['desc'])
            register_sub_area.save()
            return HttpResponse(json.dumps(datas), content_type='application/json')


class ListOptionsSubArea(View):
    """
    Classe que lista as opções de Sub Area no formulario para selecionar
    """
    def get(self, request):
        ids = {'ids': []}
        search_ids = TbSubArea.objects.all()
        for id in search_ids:
            ids['ids'].append(id.tb_sub_area_nome)
        return HttpResponse(json.dumps(ids), content_type='application/json')


class ManipulationFormsSubArea(View):
    """
    Classe que manda os campos da Sub Area com referencia ao código de pesquisa
    """
    def post(self, request):
        cod_sub_area = request.POST.get('cdg')
        print(cod_sub_area)
        search = TbSubArea.objects.filter(tb_sub_area_nome=cod_sub_area)
        if not search:
            print("achei nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:
            obj = search[0]
            datas = {
                'cdg': obj.tb_sub_area_nome,
                'desc': obj.tb_sub_area_desc,
            }
            return HttpResponse(json.dumps(datas), content_type='application/json')


class UpdateSubArea(View):
    """
    Classe que atualiza os atributos do objeto
    """
    def post(self, request):
        datas = {
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
        }
        search = TbSubArea.objects.filter(tb_sub_area_nome=datas['cdg'])
        if not search:
            print("Achamos nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:
            obj = search[0]
            if datas['desc']:
                obj.tb_sub_area_desc = datas['desc']
            obj.save()
            return HttpResponse(json.dumps(datas), content_type='application/json')


class DropSubArea(View):
    """
    Classe que deleta a Sub Area
    """
    def get(self, request):
        cdg_sub_area = request.GET.get('cdg')
        search = TbSubArea.objects.filter(tb_sub_area_nome=cdg_sub_area)
        obj = search[0]
        obj.delete()
        return HttpResponse(json.dumps({'cdg': cdg_sub_area}), content_type='application/json')