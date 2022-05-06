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
from .models import *
from weba1.utils import verify_user, upload
from rest_framework.decorators import api_view
from weba1.settings import BASE_DIR
from .utils import *
from .defines import *
from django_celery_results.models import TaskResult
from a1hub.models import TbServiceOrder, TbToolAccess
import os
from django.http import HttpResponse, Http404, JsonResponse
from .utils import import_cargas, export_plan
from openpyxl import load_workbook
import pandas as pd
from django.db import IntegrityError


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
        request.session['a1pro'] = {}
        acesso = request.session['user_info']['A1Pro']

        if acesso < 4:  # Convidados (nível 4) não podem acessar
            return render(request, 'eletrica/a1pro.html', {'nvl_acc': acesso, 'list_os': return_list('TbOsProjeto')}, )
        else:
            return render(request, 'error.html')


class A1ProControl(View):

    @verify_user(tool='A1ProControl')
    def get(self, request):
        persons = {obj.tb_to_ac_id_per.tb_per_id: obj.tb_to_ac_id_per.tb_per_name for obj in TbToolAccess.objects.filter(tb_to_ac_id_tool__tb_tool_name='A1Pro')}
        return render(request, 'eletrica/a1procontrol.html', {'list_os': return_list('TbOsProjeto'), 'list_persons': persons})


class RegisterOs(View):
    """
    View que registrar uma OS caso ela ainda não exista
    """

    def post(self, request):
        if request.is_ajax() and request.POST:
            # registra os formularios no banco
            data_register = {'num': request.POST.get('num'),  # pega os dados vindos do front end
                             'sep': request.POST.get('sep'),
                             'client': request.POST.get('client'),
                             'project': request.POST.get('project'),
                             'num_proj': request.POST.get('num_proj'),
                             'initials': request.POST.get('initials_client'),
                             'unid': request.POST.get('unid_fabril'),
                             'path': request.POST.get('path')}
            search_fk = TbServiceOrder.objects.filter(tb_so_num=data_register['num'])  # pesquisa de chave estrangeira
            if not search_fk:  # cadastro se não achar fk
                print("Cadastramento sem FK")
                cad_model = TbOsProjeto(tb_os_p_num=data_register['num'], tb_os_p_cod_cliente=data_register['initials'],
                                        tb_os_p_projeto=data_register['project'],
                                        tb_os_p_uni_fabril=data_register['unid'],
                                        tb_os_p_path=data_register['path'], tb_os_p_cliente=data_register['client'],
                                        tb_os_p_desc=data_register['num_proj'],
                                        tb_os_p_caracter_tag=data_register['sep'])
            else:  # cadastro se achar fk
                fk = search_fk[0]
                print(fk)
                cad_model = TbOsProjeto(tb_os_p_num=data_register['num'], tb_os_p_cod_cliente=data_register['initials'],
                                        tb_os_p_projeto=data_register['project'],
                                        tb_os_p_uni_fabril=data_register['unid'],
                                        tb_os_p_path=data_register['path'], tb_os_p_cliente=data_register['client'],
                                        tb_os_p_desc=data_register['num_proj'],
                                        tb_os_p_caracter_tag=data_register['sep'], tb_os_p_id_os=fk)
            cad_model.save()
            return HttpResponse(json.dumps(data_register), content_type='application/json')


class SearchOs(View):
    """
    View que pega a OS digita e exibe todos seus campos nos formularios
    post: Usa o numero da os para fazer a pesquisa no banco e entregar para o front end
    """

    def post(self, request):
        num_os = request.POST.get('num_os')  # numero OS que veio do front end
        print(num_os)
        search = TbOsProjeto.objects.filter(tb_os_p_num=num_os)  # pesquisa num OS para verificação
        if not search:  # se não achar o numero da OS
            print("achei nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:  # se encontrar numero da OS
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
        datas = {  # dados que vieram do front end
            'search': request.POST.get('num'),
            'sep': request.POST.get('sep'),
            'client': request.POST.get('client'),
            'project': request.POST.get('project'),
            'num_proj': request.POST.get('num_proj'),
            'initials': request.POST.get('initials_client'),
            'unid': request.POST.get('unid_fabril'),
            'path': request.POST.get('path')}

        print(datas['search'])
        search = TbOsProjeto.objects.filter(tb_os_p_num=datas['search'])  # pesquisa o objeto no banco
        if not search:  # se não encontrar o objeto
            print("achamos nada")
        else:  # se encontrar atualiza os atributos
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
        num_os = {'num_os': request.GET.get('num')}  # numero OS que veio do front end
        search = TbOsProjeto.objects.filter(tb_os_p_num=num_os['num_os'])  # pesquisa o numero OS no banco
        obj_os = search[0]
        search_area = TbArea.objects.filter(
            tb_area_id_os_p=obj_os.tb_os_p_id)  # verifica se a OS tem alguma Area cadastrada
        if not search_area:  # se não tiver, exclui a OS
            print("deu boa")
            obj_os.delete()
            return HttpResponse(json.dumps(num_os), content_type='application/json')
        else:  # se tiver não deixa excluir
            print("deu ruim")
            return HttpResponse(json.dumps({'erro': 'Não podemos excluir sua OS pois ela tem uma area cadastrada'}))


class RegisterArea(View):
    """
    Classe que registrar os dados da Area no banco.
    """

    def post(self, request):
        data_register = {  # dados que vieram do front end
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'os': request.POST.get('os'),
        }

        if len(data_register['desc']) > 100:
            return JsonResponse({'erro_desc': 'Não é permitido uma descrição com mais de 100 caracteres!'})

        search_pk = TbOsProjeto.objects.filter(tb_os_p_num=data_register['os'])  # verifica FK
        if not search_pk:  # se não selecionar a OS
            return HttpResponse(json.dumps({'erro': 'OS não encontrada!'}), content_type='application/json')
        else:  # se fazer tudo certo cadastra
            fk = search_pk[0]
            reg_datas = TbArea(tb_area_id_os_p=fk, tb_area_desc=data_register['desc'],
                               tb_area_nome=data_register['cdg'])
            reg_datas.save()
            return HttpResponse(json.dumps(data_register), content_type='application/json')


class ListOptionsArea(View):
    """
    Classe que lista as opções no formulario para selecionar
    """

    def get(self, request, os):
        ids = {'ids': []}
        search_ids = TbArea.objects.filter(tb_area_id_os_p__tb_os_p_num=os)  # pega todos os objetos da TbArea
        for id in search_ids:
            ids['ids'].append(id.tb_area_nome)  # pega somente o codigo de cada objeto e manda pro front end
        return HttpResponse(json.dumps(ids), content_type='application/json')


class ManipulationFormsArea(View):
    """
    Classe que manda os dados de acordo com o codigo da Area para o front end
    """

    def post(self, request):
        cdg_area = request.POST.get('cdg')  # codigo da area que veio do front end
        print(cdg_area)
        search = TbArea.objects.filter(tb_area_nome=cdg_area)  # pesquisa o codigo no banco
        if not search:  # se não encontrar no banco
            print("achei nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:  # se encontrar manda pro front end para aparecer nos formularios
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
        datas = {  # dados que veio do front end
            'search': request.POST.get('cdg_search'),
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
        }
        if len(datas['desc']) > 100:
            return JsonResponse({'erro_desc': 'Não é permitido uma descrição com mais de 100 caracteres!'})

        search = TbArea.objects.filter(tb_area_nome=datas['search'])  # pesquisa o objeto para poder atualizar ele
        if not search:  # se não encontrar o objeto
            print("Achamos nada")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:  # se encontrar o objeto no banco atualiza
            obj = search[0]
            if datas['cdg']:
                obj.tb_area_nome = datas['cdg']
            if datas['desc']:
                obj.tb_area_desc = datas['desc']
            obj.save()
            return HttpResponse(json.dumps(datas), content_type='application/json')


class DropArea(View):
    """
    Classe que exclui o objeto se ele não existir uma Sub Area cadastrada
    """

    def get(self, request):
        cdg_area = request.GET.get('cdg')  # codigo da area  que veio do front end
        search = TbArea.objects.filter(tb_area_nome=cdg_area)  # pega o objeto do banco
        obj_area = search[0]
        search_sub_area = TbSubArea.objects.filter(
            tb_sub_area_id_area=obj_area)  # verifica se a area tem uma sub area cadastrada
        if not search_sub_area:  # se não tiver, deleta
            print("deu boa")
            obj_area.delete()
            return HttpResponse(json.dumps(cdg_area), content_type='application/json')
        else:  # se tiver não deleta
            print("deu ruim")
            return HttpResponse(
                json.dumps({'erro': 'Não podemos excluir sua area pois ela tem uma sub area cadastrada'}))


class RegisterSubArea(View):
    """
    Classe que registra uma Sub Area
    """

    def post(self, request):
        datas = {  # pega os dados que vieram do front end
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
            'area': request.POST.get('area'),
        }

        if len(datas['desc']) > 100:
            return JsonResponse({'erro_desc': 'Não é permitido uma descrição com mais de 100 caracteres!'})

        search_fk = TbArea.objects.filter(tb_area_nome=datas['area'])  # pesquisa a FK
        if not search_fk:  # se não tiver fk não cadastra
            print("Não existe area com esse Codigo")
            return HttpResponse(json.dumps({'erro': 'Não existe area com esse Código!'}),
                                content_type='application/json')
        else:  # se tiver cadastra
            fk = search_fk[0]
            register_sub_area = TbSubArea(tb_sub_area_id_area=fk, tb_sub_area_nome=datas['cdg'],
                                          tb_sub_area_desc=datas['desc'])
            register_sub_area.save()
            return HttpResponse(json.dumps(datas), content_type='application/json')


class ListOptionsSubArea(View):
    """
    Classe que lista as opções de Sub Area no formulario para selecionar
    """

    def get(self, request, area):
        ids = {'ids': []}
        search_ids = TbSubArea.objects.filter(
            tb_sub_area_id_area__tb_area_nome=str(area))  # pega todos os objetos da TbSubArea
        for id in search_ids:
            ids['ids'].append(id.tb_sub_area_nome)  # pega so os codigos dos objetos e manda pro front end
        return HttpResponse(json.dumps(ids), content_type='application/json')


class ManipulationFormsSubArea(View):
    """
    Classe que manda os campos da Sub Area com referencia ao código de pesquisa
    """

    def post(self, request):
        cod_sub_area = request.POST.get('cdg')  # pega o codigo da sub area que veio do front end
        search = TbSubArea.objects.filter(tb_sub_area_nome=cod_sub_area)  # pesquisa o objeto com o cod da sub area
        if not search:  # se não encontrar da ruim
            print("Nada foi encontrado")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:  # se encontrar pega os atributos e manda pro front end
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
        datas = {  # pega os dados que vieram do front end
            'search': request.POST.get('cdg_search'),
            'cdg': request.POST.get('codigo'),
            'desc': request.POST.get('desc'),
        }
        if len(datas['desc']) > 100:
            return JsonResponse({'erro_desc': 'Não é permitido uma descrição com mais de 100 caracteres!'})

        search = TbSubArea.objects.filter(tb_sub_area_nome=datas['search'])  # pesquisa o objeto no banco
        if not search:  # se não encontrar da ruim
            print("Nada foi encontrado")
            return HttpResponse(json.dumps({'erro': 'Deu ruim pois não encontramos nenhuma area associada a esse '
                                                    'nome'}), content_type='application/json')
        else:  # se encontrar atualiza
            obj = search[0]
            if datas['cdg']:
                obj.tb_area_nome = datas['cdg']
            if datas['desc']:
                obj.tb_sub_area_desc = datas['desc']
            obj.save()
            return HttpResponse(json.dumps(datas), content_type='application/json')


class DropSubArea(View):
    """
    Classe que deleta a Sub Area
    """

    def get(self, request):
        cdg_sub_area = request.GET.get('cdg')  # codigo sub area que veio do front end
        search = TbSubArea.objects.filter(tb_sub_area_nome=cdg_sub_area)  # pesquisa a sub area
        obj = search[0]
        try:
            obj.delete()  # exclui a sub area
        except IntegrityError:
            return HttpResponse(
                json.dumps({'erro': 'Não podemos excluir essa sub área pois tem equipamentos eletricos ligados a ela'}),
                content_type='application/json')
        return HttpResponse(json.dumps({'cdg': cdg_sub_area}), content_type='application/json')


class PrintDatasOsIndex(View):
    """
    Classe que exibe os dados na tela inicial de acordo com o numero da OS
    """

    def get(self, request):
        num_os = request.GET.get('num_os')  # numero da OS que veio do front end
        search_os = TbOsProjeto.objects.filter(tb_os_p_num=num_os)  # pesquisa o numero da os no banco
        if not search_os:  # se não encontrar da erro
            print("Nada foi encontrado")
            return JsonResponse({'erro': 'Não encontramos nenhuma OS com esse numero'})
        else:  # se encontrar manda pro front end
            obj = search_os[0]
            datas = {
                'project': obj.tb_os_p_projeto,
                'num_proj': obj.tb_os_p_desc,
                'unid': obj.tb_os_p_uni_fabril,
                'client': obj.tb_os_p_cliente,
            }

            return JsonResponse(datas)


class DownloadTemplateCargas(View):
    def get(self, request):
        Caminho = os.path.dirname(BASE_DIR) + f'\\templates\\{app_name}\\' + "import_carga.xlsx"
        if os.path.exists(Caminho):
            with open(Caminho, 'rb') as fh:
                response = HttpResponse(fh.read(),
                                        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(Caminho)
                return response
        raise Http404


class DownloadCargasInDb(View):

    def get(self, request, id_task):
        task_id = id_task
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        if ObjTaks.status == "SUCCESS":
            dir_to_file = str(ObjTaks.result).replace(r'"', '')

            with open(dir_to_file, 'rb') as excel:
                response = HttpResponse(excel.read(),
                                        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(dir_to_file)
                return response
        else:
            return JsonResponse({'result': 'Houve um problema!'})

    def post(self, request, id_task):
        osNum = request.COOKIES['OS']
        # task = export_plan(osNum, debug_task=True)
        task = export_plan.delay(osNum)
        return JsonResponse({'id': task.id})


class UploadExcelCargas(View):
    def post(self, request, id_task):
        if 'Arquivo' in request.FILES:
            osNum = request.POST['OSNUM']
            file_in_memory = request.FILES['Arquivo']
            direct_temp = upload(file_in_memory)
            #task = import_cargas(direct_temp, osNum, debug=True)
            task = import_cargas.delay(direct_temp, osNum)
            return JsonResponse({'id': task.id})
        else:
            return Http404

    def get(self, request, id_task):
        task_id = id_task
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        dir_to_file = str(ObjTaks.result).replace(r'"', '')
        context = pd.read_excel(dir_to_file)
        context[column_aux_default_0] = context[column_aux_style]
        context = context.drop([column_aux_style], axis=axis_y, inplace=False)
        context.rename(columns={column_aux_default_0: column_aux_style}, inplace=True)
        return render(request, 'eletrica/TableBase.html', {'dataframe': context})


class LoadCargas(View):
    @verify_acess_tool_a1pro('Ligações')
    def get(self, request):
        OS = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OS)
        QsetArea = TbArea.objects.filter(tb_area_id_os_p=TbOs)
        ListArea = [i.tb_area_nome for i in QsetArea]
        QsetSubArea = TbSubArea.objects.filter(tb_sub_area_id_area__tb_area_nome__in=ListArea)
        ListSubArea = list(set([i.tb_sub_area_nome for i in QsetSubArea]))
        QsetStatus = TbStatus.objects.filter()
        ListStatus = [i.tb_stt_nome for i in QsetStatus]
        QsetFuncao = TbFuncaoOs.objects.filter(tb_fos_id_os=TbOs)
        ListFuncao = [(i.tb_fos_id_fg.tb_fg_nome, i.tb_fos_id_fg.tb_fg_tipo, i.pk) for i in QsetFuncao]
        QsetTipoPartida = TbTipoPartida.objects.filter()
        ListaTipoPartida = [(i.tb_tp_nome, i.tb_tp_desc, i.tb_tp_tipo) for i in QsetTipoPartida]
        ListTagsAlimentador = TbEquipEletric.objects.filter(Q(tb_eq_ele_tipo=type_equip_painel) or Q(tb_eq_ele_tipo=type_equip_trafo), tb_eq_ele_id_os_p=TbOs)
        SinaisOs = TbSinaisOs.objects.filter(tb_sos_id_os_p=TbOs)
        SinaisOs = [i.tb_sos_id_sinais.tb_sinais_nome for i in SinaisOs]
        AcessOs = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=TbOs)
        AcessOs = [i.tb_acess_os_id_acess.tb_acess_nome for i in AcessOs]
        context = {'OS': OS, 'Area': Area, 'ListArea': ListArea, 'ListSubArea': ListSubArea, 'ListStatus': ListStatus,
                   'ListFuncao': ListFuncao, 'ListaPartida': ListaTipoPartida, 'TagsAlimentador': ListTagsAlimentador,
                   'SinaisOs': SinaisOs, 'AcessOs': AcessOs}
        return render(request, 'eletrica/cad_carga/cad_carga_main.html', context)


class RetornaEquipOs(View):

    def get(self, request):
        OsA1Pro = request.GET['OSA1PRO']
        AreaA1Pro = request.GET['AREAA1PRO']
        TipoEquip = request.GET['TIPOEQUIP']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OsA1Pro)
        TagInOs = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=AreaA1Pro, tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in TagInOs]
        QsetEqps = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=TbOs, tb_eq_ele_tipo=TipoEquip, tb_eq_ele_tag__in=TagInOs)
        tagsequip = [{'tag':i.tb_eq_ele_tag,
                      'id':i.pk} for i in QsetEqps]
        return JsonResponse({'Equips': tagsequip})


class RetornaEquipDestTag(View):

    def get(self, request):
        OsA1Pro = request.GET['OSA1PRO']
        AreaA1Pro = request.GET['AREAA1PRO']
        TagEquip = request.GET['TAG']
        TipoEquip = request.GET['Tipo']
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=OsA1Pro)
        QsetLiga = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs,
                                            tb_lig_id_orig_eq_ele__tb_eq_ele_tag=TagEquip,
                                            tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=TipoEquip).values(
            'tb_lig_id_dest_eq_ele__tb_eq_ele_tag', 'tb_lig_id',
            'tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo').distinct()
        tagsequip = [{'Tag': (i['tb_lig_id_dest_eq_ele__tb_eq_ele_tag'],
                              i['tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo']),
                      'id': i['tb_lig_id']} for i in QsetLiga]
        return JsonResponse({'Equips': tagsequip})

class GetDatasAux(View):

    def get(self, request, id_eqp, type_lig):
        DatasAux = {'tag_cliente': '', 'fluxograma': '', 'local_planta': '', 'tag_eqp': '', 'pot_kw': '', 'pot_kva': '',
                    'pot_cv': '', 'corrente': '', 'tensao': '', 'grau_prot': '', 'fornecedor': '', 'area': '', 'sub_area': '',
                    'status': '', 'forma_construtiva': '', 'fabricante': '', 'rev': '', 'desc_pt': '', 'desc_en': '',
                    'obs': ''}
        Equip = TbEquipEletric.objects.get(pk=id_eqp)
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        AreaEqp, SubAreaEqp = find_area_sub_area_by_os_tag(TbOs, Equip.tb_eq_ele_tag)
        DatasAux['tag_eqp'] = Equip.tb_eq_ele_tag
        if type_lig == 'PRIN':
            DatasAux['tag_cliente'] = Equip.tb_eq_ele_tag_cliente
            DatasAux['fluxograma'] = Equip.tb_eq_ele_fluxograma
            DatasAux['local_planta'] = Equip.tb_eq_ele_local_planta
            DatasAux['pot_kw'] = Equip.tb_eq_ele_potencia_kw
            DatasAux['pot_kva'] = Equip.tb_eq_ele_potencia_kva
            DatasAux['pot_cv'] = Equip.tb_eq_ele_potencia_cv
            DatasAux['corrente'] = Equip.tb_eq_ele_corrente
            DatasAux['tensao'] = Equip.tb_eq_ele_tensao
            DatasAux['grau_prot'] = Equip.tb_eq_ele_grau_protecao
            DatasAux['fornecedor'] = Equip.tb_eq_ele_fornecedor
            DatasAux['area'] = AreaEqp
            DatasAux['sub_area'] = SubAreaEqp
            DatasAux['status'] = Equip.tb_eq_ele_id_stt.tb_stt_id
            DatasAux['forma_construtiva'] = Equip.tb_eq_ele_forma_construtiva
            DatasAux['fabricante'] = Equip.tb_eq_ele_fabricante
            DatasAux['rev'] = Equip.tb_eq_ele_rev
            DatasAux['desc_pt'] = Equip.tb_eq_ele_desc_pt
            DatasAux['desc_en'] = Equip.tb_eq_ele_desc_en
            DatasAux['obs'] = Equip.tb_eq_ele_obs
        else:
            SearchObjAux = TbAlimentacaoAux.objects.filter(tb_ali_aux_id_eq_ele=Equip, tb_ali_aux_tipo=type_lig)
            if SearchObjAux:
                ObjAux = SearchObjAux[0]
                DatasAux['pot_kw'] = ObjAux.tb_ali_aux_potencia_kw
                DatasAux['pot_kva'] = ObjAux.tb_ali_aux_potencia_kva
                DatasAux['pot_cv'] = ObjAux.tb_ali_aux_potencia_cv
                DatasAux['tensao'] = ObjAux.tb_ali_aux_tensao
                DatasAux['corrente'] = ObjAux.tb_ali_aux_corrente
                DatasAux['desc_pt'] = ObjAux.tb_ali_aux_desc
        return JsonResponse({'Eqp': DatasAux})

class RetornaEqpInfo(View):

    def get(self, request, id_eqp):
        ObjEquipamento = TbEquipEletric.objects.get(pk=id_eqp)
        obj_os = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        AreaEqp, SubAreaEqp = find_area_sub_area_by_os_tag(obj_os, ObjEquipamento.tb_eq_ele_tag)
        AcessInEqp = {obj.tb_ace_eqp_id_acess_os.tb_acess_os_id: obj.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome for obj in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=ObjEquipamento)}
        Equipamento = {'tag_eqp': ObjEquipamento.tb_eq_ele_tag, 'tag_cliente': ObjEquipamento.tb_eq_ele_tag_cliente, 'fluxograma': ObjEquipamento.tb_eq_ele_fluxograma,
                       'local_planta': ObjEquipamento.tb_eq_ele_local_planta, 'pot_kw': ObjEquipamento.tb_eq_ele_potencia_kw, 'pot_kva': ObjEquipamento.tb_eq_ele_potencia_kva,
                       'pot_cv': ObjEquipamento.tb_eq_ele_potencia_cv, 'corrente': ObjEquipamento.tb_eq_ele_corrente, 'tensao': ObjEquipamento.tb_eq_ele_tensao,
                       'grau_prot': ObjEquipamento.tb_eq_ele_grau_protecao, 'fornecedor': ObjEquipamento.tb_eq_ele_fornecedor, 'status': ObjEquipamento.tb_eq_ele_id_stt.tb_stt_id,
                       'forma_construtiva': ObjEquipamento.tb_eq_ele_forma_construtiva, 'fabricante': ObjEquipamento.tb_eq_ele_fabricante, 'rev': ObjEquipamento.tb_eq_ele_rev,
                       'desc_pt': ObjEquipamento.tb_eq_ele_desc_pt, 'desc_en': ObjEquipamento.tb_eq_ele_desc_en, 'obs': ObjEquipamento.tb_eq_ele_obs, 'area':AreaEqp, 'sub_area': SubAreaEqp,
                       'acessorios': AcessInEqp}
        Motor = {}
        if ObjEquipamento.tb_eq_ele_tipo == 'MO':
            ObjMotor = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=ObjEquipamento)
            Carcaca = ObjMotor.tb_info_motor_carcaca
            Partida = ObjMotor.tb_info_motor_id_tp
            nome_carcaca = ''
            id_partida = 'none'
            rotacao = ''
            Npolos = ''
            TipoRotor = ''
            TipoMotor = ''
            IpIn = ''
            if Carcaca:
                nome_carcaca = Carcaca.tb_carcaca_desc_bsp

            if Partida:
                id_partida = Partida.tb_tp_id

            if ObjMotor.tb_info_motor_rotacao:
                rotacao = ObjMotor.tb_info_motor_rotacao

            if ObjMotor.tb_info_motor_npolos:
                Npolos = ObjMotor.tb_info_motor_npolos

            if ObjMotor.tb_info_motor_tipo_rotor:
                TipoRotor = ObjMotor.tb_info_motor_tipo_rotor

            if ObjMotor.tb_info_motor_tipo_motor:
                TipoMotor = ObjMotor.tb_info_motor_tipo_motor

            if ObjMotor.tb_info_motor_ip_in:
                IpIn = ObjMotor.tb_info_motor_ip_in

            Motor = {'rotacao': rotacao, 'npolos': Npolos, 'tipo_rotor': TipoRotor,
                     'tipo_motor': TipoMotor, 'carcaca': nome_carcaca, 'Partida': id_partida, 'ip_in': IpIn}
        datas_return = {}
        datas_return['Eqp'] = Equipamento
        if Motor:
            datas_return['Motor'] = Motor
        return JsonResponse(datas_return)


class RetornaLigacaoInfo(View):

    def get(self, request, id_ligacao):

        GavetaOrigem, CubiculoOrigem, GavetaDest, CubiculoDest = None, None, None, None
        Ligacao = TbLigacao.objects.get(pk=id_ligacao)
        EquiOrig = Ligacao.tb_lig_id_orig_eq_ele
        GavOrig = Ligacao.tb_lig_id_orig_gav
        GavDest = Ligacao.tb_lig_id_dest_gav
        Acessorio = Ligacao.tb_lig_id_acess_os
        Sinal = Ligacao.tb_lig_id_sos
        Funcao = Ligacao.tb_lig_id_fos
        AreaNome, SubAreaNome = find_area_sub_area_by_os_tag(EquiOrig.tb_eq_ele_id_os_p, EquiOrig.tb_eq_ele_tag)

        if GavOrig:
            GavetaOrigem = GavOrig.tb_gav_nome
            CubiculoOrigem = GavOrig.tb_gav_id_cub.tb_cub_nome

        Origem = {'TipoEquip': EquiOrig.tb_eq_ele_tipo, 'tag': EquiOrig.tb_eq_ele_tag,
                  'funcao': Funcao.tb_fos_id_fg.tb_fg_nome,
                  'status': EquiOrig.tb_eq_ele_id_stt.tb_stt_nome, 'cub': CubiculoOrigem, 'gav': GavetaOrigem,
                  'Area': AreaNome, 'SubArea': SubAreaNome}

        EquiDest = Ligacao.tb_lig_id_dest_eq_ele
        if Acessorio:
            Acessorio = Acessorio.tb_acess_os_id_acess.tb_acess_nome
        else:
            Acessorio = ''
        if Sinal:
            Sinal = Sinal.tb_sos_id_sinais.tb_sinais_nome
        else:
            Sinal = ''
        if GavDest:
            GavetaDest = GavDest.tb_gav_nome
            CubiculoDest = GavDest.tb_gav_id_cub.tb_cub_nome

        AreaNomeDest, SubAreaNomeDest = find_area_sub_area_by_os_tag(EquiDest.tb_eq_ele_id_os_p, EquiDest.tb_eq_ele_tag)

        Alimentador = {'tag': EquiDest.tb_eq_ele_tag, 'TipoEquip': EquiDest.tb_eq_ele_tipo, 'cub': CubiculoDest,
                       'gav': GavetaDest,
                       'Area': AreaNomeDest, 'SubArea': SubAreaNomeDest}

        DadosCarga = {'tagcliente': EquiOrig.tb_eq_ele_tag_cliente, 'fluxograma': EquiOrig.tb_eq_ele_fluxograma,
                      'LocalPlanta': EquiOrig.tb_eq_ele_local_planta,
                      'pot_kw': EquiOrig.tb_eq_ele_potencia_kw, 'pot_kva': EquiOrig.tb_eq_ele_potencia_kva,
                      'pot_cv': EquiOrig.tb_eq_ele_potencia_cv,
                      'corrente': EquiOrig.tb_eq_ele_corrente, 'tensao': EquiOrig.tb_eq_ele_tensao,
                      'gr_protecao': EquiOrig.tb_eq_ele_grau_protecao,
                      'fornecedor': EquiOrig.tb_eq_ele_fornecedor, 'desc_pt': EquiOrig.tb_eq_ele_desc_pt,
                      'desc_en': EquiOrig.tb_eq_ele_desc_en, 'forma_const': EquiOrig.tb_eq_ele_forma_construtiva,
                      'fabricante': EquiOrig.tb_eq_ele_fabricante,
                      'rev': EquiOrig.tb_eq_ele_rev, 'obs': EquiOrig.tb_eq_ele_obs, 'status': EquiOrig.tb_eq_ele_id_stt.tb_stt_desc,
                      'acessorio': Acessorio, 'tageqp': EquiOrig.tb_eq_ele_tag}
        DadosMotor = {}

        if EquiOrig.tb_eq_ele_tipo == 'MO':
            Motor = TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=EquiOrig.tb_eq_ele_id)
            Carcaca = Motor.tb_info_motor_carcaca
            Partida = Motor.tb_info_motor_id_tp
            nome_carcaca = ''
            nome_partida = ''
            rotacao = ''
            Npolos = ''
            TipoRotor = ''
            TipoMotor = ''
            IpIn = ''
            if Carcaca:
                nome_carcaca = Carcaca.tb_carcaca_desc_bsp

            if Partida:
                nome_partida = Partida.tb_tp_nome

            if Motor.tb_info_motor_rotacao:
                rotacao = Motor.tb_info_motor_rotacao

            if Motor.tb_info_motor_npolos:
                Npolos = Motor.tb_info_motor_npolos

            if Motor.tb_info_motor_tipo_rotor:
                TipoRotor = Motor.tb_info_motor_tipo_rotor

            if Motor.tb_info_motor_tipo_motor:
                TipoMotor = Motor.tb_info_motor_tipo_motor

            if Motor.tb_info_motor_ip_in:
                IpIn = Motor.tb_info_motor_ip_in

            DadosMotor = {'Rotacao': rotacao, 'NPolos': Npolos, 'TipoRotor': TipoRotor,
                          'TipoMotor': TipoMotor, 'Carcaca': nome_carcaca, 'Partida': nome_partida, 'IpIn': IpIn}

        return JsonResponse(
            {'Origem': Origem, 'Alimentador': Alimentador, 'DadosCarga': DadosCarga, 'Motor': DadosMotor})


class DatasEqp(View):

    def get(self, request):
        data = json.loads(request.GET['data'])
        Equip = data['Eqp']
        Motor = data['Motor']
        Osnum = request.COOKIES['OS']
        msg_return = insert_or_update_equip(Equip, Motor, Osnum)
        return JsonResponse({'data': msg_return})


class DeleteLigacao(View):
    def get(self, request, id_ligacao):
        if exclude_conection(id_ligacao):
            mensage = 'Exclusão bem sucedida!'
        else:
            mensage = 'Houve um problema ao excluir!'
        return JsonResponse({'data': mensage})


class DeleteEqp(View):
    def get(self, request, id_eqp):
        Equipamento = TbEquipEletric.objects.get(pk=id_eqp)
        TagEqp = Equipamento.tb_eq_ele_tag
        Equipamento.delete()
        return JsonResponse({'data': f'{TagEqp} Removido com sucesso!!'})


class SearchCub(View):
    def get(self, request, Tag, cub_search):
        cub_search = str(cub_search).strip()
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        ObjEqp = TbEquipEletric.objects.get(pk=Tag)
        QsetCubs = TbCub.objects.filter(tb_cub_id_eq_ele__tb_eq_ele_id_os_p=ObjOs, tb_cub_id_eq_ele=ObjEqp, tb_cub_nome__istartswith=cub_search)
        QsetCubs = [i.tb_cub_nome for i in QsetCubs]
        return JsonResponse({'data': QsetCubs})


class SearchGav(View):
    def get(self, request, Tag, cub_search, gav_search):
        cub_search = str(cub_search).strip()
        gav_search = str(gav_search).strip()
        ObjOs = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        QsetGavs = TbGav.objects.filter(tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_id_os_p=ObjOs, tb_gav_id_cub__tb_cub_id_eq_ele__tb_eq_ele_tag=Tag, tb_gav_id_cub__tb_cub_nome__istartswith=cub_search, tb_gav_nome__istartswith=gav_search)
        QsetGavs = [i.tb_gav_nome for i in QsetGavs]
        return JsonResponse({'data': QsetGavs})


class SetupAcessorios(View):
    """
    Classe para trazer acessorios e Sinais de acordo com
    Formação, seção, isolação e classe de Isolação.
    """
    @verify_acess_tool_a1pro('Setup Sinais e Acess')
    def get(self, request):
        # Abaixo os Objetos recebem um List Comprehension que acessam as colunas necessárias da tabela, transformando o Queryset em uma lista.
        os_A1pro = request.COOKIES['OS']
        all_acess_for_os = [(a) for a in TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p__tb_os_p_num=os_A1pro)]
        all_sinais_for_os = [(s) for s in TbSinaisOs.objects.filter(tb_sos_id_os_p__tb_os_p_num=os_A1pro)]
        list_acessorios = [(i.tb_acess_os_id_acess.tb_acess_nome,
                            i.pk,
                            i.tb_acess_os_id_acess.tb_acess_desc) for i in all_acess_for_os]
        list_sinais = [(j.tb_sos_id_sinais.tb_sinais_nome,
                        j.pk,
                        j.tb_sos_id_sinais.tb_sinais_desc) for j in all_sinais_for_os]
        list_secao = [(k.tb_sec_desc, k.tb_sec_id) for k in TbSecao.objects.all()]
        list_formacao = [(t.tb_form_id, t.tb_form_tipo, t.tb_form_desc) for t in TbFormacao.objects.all()]
        list_isol = [(c.tb_isol_material, c.tb_isol_id) for c in TbIsol.objects.all()]
        list_cl_isol = [(d.tb_list_ci_desc, d.tb_list_ci_id) for d in TbListClasseIsol.objects.all()]

        data_response = {'Acessorio':list_acessorios,
                         'Sinais':list_sinais,
                         'Secao':list_secao,
                         'Formacao':list_formacao,
                         'Isolacao':list_isol,
                         'ClasseIsolacao':list_cl_isol}

        return JsonResponse(data_response)

    def post(self, request):
        if request.is_ajax():
            if 'OptionSelecionado' in request.POST:
                option_select = json.loads(request.POST.get('OptionSelecionado'))
                filter_select = [(b) for b in TbSetupAcessorios.objects.filter(tb_setup_acess_id_acess_os=option_select)]
                list_acessorios = [(c.tb_setup_acess_id_form.tb_form_tipo,
                                    c.tb_setup_acess_id_form.tb_form_desc,
                                    c.tb_setup_acess_id_sec.tb_sec_desc,
                                    c.tb_setup_acess_id_isol.tb_isol_material,
                                    c.tb_setup_acess_ci_id_iso.tb_list_ci_desc) for c in filter_select]
                data_response = {'DadosAcessório': list_acessorios}

                return JsonResponse(data_response)


class SetupSinais(View):
    """
    Classe para trazer dados dos Sinais de acordo com
    Formação, seção, isolação e classe de Isolação.
    """
    def post(self, request):
        if request.is_ajax():
            if 'SinalSelecionado' in request.POST:
                option_select = json.loads(request.POST.get('SinalSelecionado'))
                filter_select = [(b) for b in TbSetupSinais.objects.filter(tb_setup_sin_id_sinais_os=option_select)]
                list_sinais = [(c.tb_setup_sin_id_form.tb_form_tipo,
                                c.tb_setup_sin_id_form.tb_form_desc,
                                c.tb_setup_sin_id_sec.tb_sec_desc,
                                c.tb_setup_sin_id_isol.tb_isol_material,
                                c.tb_setup_sin_ci_id_iso.tb_list_ci_desc) for c in filter_select]
                data_response = {'DadosSinal': list_sinais}

                return JsonResponse(data_response)


class AtualizaAcessorio(View):
    """
    Classe para atualizar dados dos Acessórios de acordo com
    Formação, seção, isolação e classe de Isolação.
    """

    def post(self, request):
        if request.is_ajax():
            if 'UpdateAcessorio' in request.POST:
                option_select = json.loads(request.POST.get('UpdateAcessorio'))
                acessorio = int(option_select['IDAcessorio'])
                formacao = int(option_select['IDFormacao'])
                secao = int(option_select['IDSecao'])
                isol = int(option_select['IDIsol'])
                cl_isol = int(option_select['IDClasseIsol'])
                tb_acessorio = TbAcessoriosOs.objects.get(tb_acess_os_id=acessorio)
                tb_formacao = TbFormacao.objects.get(tb_form_id=formacao)
                tb_secao = TbSecao.objects.get(tb_sec_id=secao)
                tb_isol = TbIsol.objects.get(tb_isol_id=isol)
                tb_cl_isol = TbListClasseIsol.objects.get(tb_list_ci_id=cl_isol)
                obj_acessorio = TbSetupAcessorios.objects.filter(tb_setup_acess_id_acess_os=tb_acessorio)
                if obj_acessorio.exists():
                    obj_acessorio = obj_acessorio[0]
                    obj_acessorio.tb_setup_acess_id_form = tb_formacao
                    obj_acessorio.tb_setup_acess_id_sec = tb_secao
                    obj_acessorio.tb_setup_acess_id_isol = tb_isol
                    obj_acessorio.tb_setup_acess_ci_id_iso = tb_cl_isol
                else:
                    obj_acessorio = TbSetupAcessorios(tb_setup_acess_id_acess_os=tb_acessorio,
                                                      tb_setup_acess_id_form=tb_formacao,
                                                      tb_setup_acess_id_sec=tb_secao,
                                                      tb_setup_acess_id_isol=tb_isol,
                                                      tb_setup_acess_ci_id_iso=tb_cl_isol)
                obj_acessorio.save()

                data_response = {}

                return JsonResponse(data_response)


class AtualizaSinal(View):
    """
    Classe para atualizar dados dos Sinais de acordo com
    Formação, seção, isolação e classe de Isolação.
    """

    def post(self, request):
        if request.is_ajax():
            if 'UpdateSinais' in request.POST:
                option_select = json.loads(request.POST.get('UpdateSinais'))
                sinal = int(option_select['IDSinal'])
                formacao = int(option_select['IDFormacao'])
                secao = int(option_select['IDSecao'])
                isol = int(option_select['IDIsol'])
                cl_isol = int(option_select['IDClasseIsol'])
                tb_sinal = TbSinaisOs.objects.get(tb_sos_id=sinal)
                tb_formacao = TbFormacao.objects.get(tb_form_id=formacao)
                tb_secao = TbSecao.objects.get(tb_sec_id=secao)
                tb_isol = TbIsol.objects.get(tb_isol_id=isol)
                tb_cl_isol = TbListClasseIsol.objects.get(tb_list_ci_id=cl_isol)
                obj_sinal = TbSetupSinais.objects.filter(tb_setup_sin_id_sinais_os=tb_sinal)
                if obj_sinal.exists():
                    obj_sinal = obj_sinal[0]
                    obj_sinal.tb_setup_sin_id_form = tb_formacao
                    obj_sinal.tb_setup_sin_id_sec = tb_secao
                    obj_sinal.tb_setup_sin_id_isol = tb_isol
                    obj_sinal.tb_setup_sin_ci_id_iso = tb_cl_isol
                else:
                    obj_sinal = TbSetupSinais(tb_setup_sin_id_acess_os=tb_sinal,
                                                  tb_setup_sin_id_form=tb_formacao,
                                                  tb_setup_sin_id_sec=tb_secao,
                                                  tb_setup_sin_id_isol=tb_isol,
                                                  tb_setup_sin_ci_id_iso=tb_cl_isol)

                obj_sinal.save()
                data_response = {}

                return JsonResponse(data_response)


class LoadEquipamentos(View):
    @verify_acess_tool_a1pro('Equipamentos')
    def get(self, request):
        OS = request.COOKIES['OS']
        Area = request.COOKIES['Area']
        TiposPartidas = [(i.tb_tp_nome, i.tb_tp_desc, i.tb_tp_tipo, i.pk) for i in TbTipoPartida.objects.all()]
        ListArea = [obj_area.tb_area_nome for obj_area in TbArea.objects.filter(tb_area_id_os_p__tb_os_p_num=OS)]
        AllStatus = {obj.pk: obj.tb_stt_nome for obj in TbStatus.objects.all()}
        context = {'OS': OS, 'Area': Area, 'TiposPartida': TiposPartidas, 'List_Areas': ListArea, 'AllStatus': AllStatus}
        return render(request, 'eletrica/equipamentos.html', context)


class VerifyToolsUserA1Pro(View):

    def get(self, request):
        num_os = request.COOKIES['OS']
        id_person = request.session.get('user_info')['id']
        obj_hierarchy_gerent = TbLevelHierarchy.objects.get(tb_lh_type_user='GERENTE DE DISCIPLINA')
        verify_if_person_is_gerent = TbControlUsers.objects.filter(tb_control_id_person=id_person, tb_control_id_hierarchy=obj_hierarchy_gerent)
        if verify_if_person_is_gerent:
            name_hierarchy = 'GERENTE DE DISCIPLINA'
            obj_hierarchy = obj_hierarchy_gerent
        else:
            obj_os = TbOsProjeto.objects.get(tb_os_p_num=num_os)
            search_hierarchy = TbControlUsers.objects.filter(tb_control_id_person=id_person, tb_control_id_os=obj_os)
            if search_hierarchy:
                obj_hierarchy = search_hierarchy[0].tb_control_id_hierarchy
                name_hierarchy = obj_hierarchy.tb_lh_type_user
            else:
                name_hierarchy = 'USUÁRIO DA DISCIPLINA'
                obj_hierarchy = TbLevelHierarchy.objects.get(tb_lh_type_user=name_hierarchy)
        list_hierarchy = [obj.tb_list_tools_name for obj in TbListTools.objects.all()]
        all_name_tools = [obj.tb_th_id_tool.tb_list_tools_name for obj in TbToolsHierarchy.objects.filter(tb_th_id_hierarchy=obj_hierarchy)]
        return JsonResponse({'names_tools': all_name_tools, 'name_hierarchy': name_hierarchy,
                             'list_hierarchy': list_hierarchy})


class SubAreasPerArea(View):

    def get(self, request, area):
        Os = TbOsProjeto.objects.get(tb_os_p_num=request.COOKIES['OS'])
        SubAreas = [obj_subarea.tb_sub_area_nome for obj_subarea in TbSubArea.objects.filter(tb_sub_area_id_area__tb_area_nome=area, tb_sub_area_id_area__tb_area_id_os_p=Os)]
        return JsonResponse({'sub_areas': SubAreas})