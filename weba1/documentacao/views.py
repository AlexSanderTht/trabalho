from django.http import HttpResponse, JsonResponse, FileResponse, Http404
from django.shortcuts import render, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
import mimetypes
from pyodbc import connect
from django.views import View
from .models import *
from weba1.utils import verify_user, upload
from .a1ferramentas_a1robodoc import task_check_files, task_upload_files, A1FerRobodoc, aprovacao_requested_docs
from .a1ferramentas_a1robodoc import task_check_files, task_upload_files, A1FerRobodoc
>>>>>>> weba1/documentacao/views.py
from .a1ferramentas_a1listdoc import task_gera_ld, task_upload_lds, A1FerListDoc  # Importa a classe do list_doc
from .a1ferramentas_a1templates import cria_template, get_campos, excel_to_dict
from .utils import (cons_tipos, dashboards_data, get_history, cons_proj, cons_disc, cad_crops, cad_plans, TbTemplates,
                    block_robodoc_verify)
from a1hub.models import TbServiceOrder
from dateutil.relativedelta import relativedelta
import datetime as dt
from datetime import datetime, date
from json import loads
from weba1.settings import host_intra, password_intra, user_intra, BLOCK_ROBODOC, ROBODOC_MAX_REQUEST, ti_email, DEBUG, \
    EMAIL_DEBUG
from a1hub.utils import env_mail, save_task_user_id
import json
import os
import pathlib
import base64
from .defines import *

from a1hub.models import TbServiceOrder, TbPerson


class RoboDoc(View):
    @verify_user(tool='RoboDoc')
    def get(self, request):

        if request.session.get('user_info')['RoboDoc'] <= 2:
            doc = True
        else:
            doc = False
        block_robodoc = block_robodoc_verify()
        if block_robodoc:
            env_mail([ti_email if not DEBUG else EMAIL_DEBUG],
                     f"Usuário {request.session.get('user_info')['username']} Não concesegue acessar o ROBODOC",
                     F"ROBODOC ESTÁ NO MODO:{'BLOQUEIO' if BLOCK_ROBODOC else 'LIBERADO'} ")
        projects = [(i.projeto_cod, i.projeto_nome, {j.num: j.desc for j in TbTipoItem.objects.filter(id_projeto=i)})
                    for i in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/robodoc.html',
                      {'doc': doc, 'projects': projects, 'block_robodoc': block_robodoc})

    @verify_user(tool='RoboDoc')
    def post(self, request):
        user_info = request.session.get('user_info')
        path = upload([file for key, file in request.FILES.items()])
        tipo_item = int(request.POST.get('tipo_item'))
        projeto = int(request.POST.get('projeto'))
        if not tipo_item or not tipo_item:
            return JsonResponse({'task_id': '0'})
        button = request.POST.get('button')
        observation = request.POST.get('obs')
        if button == 'verify':
            task = task_check_files.delay(user_info, False, tipo_item=tipo_item, projeto=projeto, path=path, observacao=observation)
            save_task_user_id(task)
        else:
            # rb = A1FerRobodoc(user_info, False, tipo_item=tipo_item, projeto=projeto, path=path)
            # ask = rb.upload_files(user_info, 'False')
            task = task_upload_files.delay(user_info, tipo_item=tipo_item, projeto=projeto, path=path, observacao=observation)
            save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class VerifiedRoboDoc(View):
    @verify_user(tool='RoboDoc')
    def get(self, request):

        if request.session.get('user_info')['RoboDoc'] <= 2:
            doc = True
        else:
            doc = False
        block_robodoc = block_robodoc_verify()
        if block_robodoc:
            env_mail([ti_email if not DEBUG else EMAIL_DEBUG],
                     f"Usuário {request.session.get('user_info')['username']} Não concesegue acessar o ROBODOC",
                     F"ROBODOC ESTÁ NO MODO:{'BLOQUEIO' if BLOCK_ROBODOC else 'LIBERADO'} ")
        projects = [(i.projeto_cod, i.projeto_nome, {j.num: j.desc for j in TbTipoItem.objects.filter(id_projeto=i)})
                    for i in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/robodoc_verified.html',
                      {'doc': doc, 'projects': projects, 'block_robodoc': block_robodoc})

    @verify_user(tool='RoboDoc')
    def post(self, request):
        user_info = request.session.get('user_info')
        path = upload([file for key, file in request.FILES.items()])
        tipo_item = int(request.POST.get('tipo_item'))
        os_doc = int(request.POST.get('os_doc'))
        projeto = int(request.POST.get('projeto'))
        if not tipo_item or not tipo_item:
            return JsonResponse({'task_id': '0'})
        observation = request.POST.get('obs')

        task = task_check_files.delay(user_info, False, tipo_item=tipo_item, projeto=projeto, path=path, os_doc=os_doc,
                                      observacao=observation)
        save_task_user_id(task)
        # rb = A1FerRobodoc(user_info, False, tipo_item=tipo_item, projeto=projeto, path=path, template_validation=True,
        #                   os_doc=os_doc)
        # task = rb.vefify_docs(user_info, observation)
        # task = rb.vefify_docs(user_info)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class RequestedDocs(View):
    @verify_user(tool='RoboDoc')
    def get(self, request):

        obj_reqs_docs_list = TbRequestDoc.objects.all().order_by('-tb_req_d_id')
        page = request.GET.get('page', 1)
        paginator = Paginator(obj_reqs_docs_list, items_per_page)

        try:
            items_on_page = paginator.page(page)
        except PageNotAnInteger:
            items_on_page = paginator.page(1)
        except EmptyPage:
            items_on_page = paginator.page(paginator.num_pages)

        current_page = items_on_page.number
        total_pages = paginator.num_pages

        start_page = max(1, current_page - (max_pages_displayed // 2))
        end_page = min(total_pages, start_page + max_pages_displayed - 1)

        if end_page - start_page + 1 < max_pages_displayed:
            start_page = max(1, end_page - max_pages_displayed + 1)

        page_range = range(start_page, end_page + 1)

        context = {
            'items': items_on_page,
            'paginator': paginator,
            'page_range': page_range,
            'current_page': current_page,
            'total_pages': total_pages,
        }

        return render(request, 'documentacao/tela_controle_requested_docs.html',
                      context=context)


class DocsInRequestedDocs(View):
    @verify_user(tool='RoboDoc')
    def get(self, request, id_req_docs):
        obj_req_doc = TbRequestDoc.objects.get(pk=id_req_docs)
        list_docs_req = TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d=obj_req_doc)

        page = request.GET.get('page', 1)

        paginator = Paginator(list_docs_req, items_per_page)

        try:
            items_on_page = paginator.page(page)
        except PageNotAnInteger:
            items_on_page = paginator.page(1)
        except EmptyPage:
            items_on_page = paginator.page(paginator.num_pages)

        current_page = items_on_page.number
        total_pages = paginator.num_pages

        start_page = max(1, current_page - (max_pages_displayed // 2))
        end_page = min(total_pages, start_page + max_pages_displayed - 1)

        if end_page - start_page + 1 < max_pages_displayed:
            start_page = max(1, end_page - max_pages_displayed + 1)

        page_range = range(start_page, end_page + 1)

        context = {
            'items': items_on_page,
            'paginator': paginator,
            'page_range': page_range,
            'current_page': current_page,
            'total_pages': total_pages,
        }

        return render(request, 'documentacao/tela_controle_docs_requested.html', context=context)


class DocVerified(View):
    @verify_user(tool='RoboDoc')
    def get(self, request, id_req_docs, id_docs_req):
        obj_req_doc = TbDocsInRequest.objects.get(pk=id_docs_req)
        obj_req_fields = TbDocsInRequestFields.objects.filter(tb_docs_in_req_fd_id_docs_in_req=obj_req_doc)
        list_fields = list()
        for field in obj_req_fields:
            file = open(str(field.tb_docs_in_req_fd_path_to_image), 'rb')
            img = base64.b64encode(file.read()).decode()
            file.close()
            body = str(field.tb_docs_in_req_fd_body).replace('#&#', img)
            field_name_green = field.tb_docs_in_req_fd_field_name
            if not field_name_green:
                field_name_green = ''
            status_field = field.tb_docs_in_req_fd_status
            obs_field = field.tb_docs_in_req_fd_obs if field.tb_docs_in_req_fd_obs else ''
            list_fields.append((field.pk, body, field_name_green, status_field, obs_field))

        return render(request, 'documentacao/tela_view_docs_verified.html', context={'html_body': list_fields, 'id_req_docs': id_req_docs, 'id_docs_req': id_docs_req})


class FileView(View):
    @verify_user(tool='RoboDoc')
    def get(self, request, id_req_docs, id_docs_req):
        obj_req_doc = TbDocsInRequest.objects.get(pk=id_docs_req)
        file_pdf_path = obj_req_doc.tb_docs_in_req_path_to_file_pdf
        if file_pdf_path:
            file_path = str(file_pdf_path).split('.')[-1]
            file = open(file_pdf_path, 'rb')
            response = FileResponse(file, content_type=f'application/{file_path}')
            # file.close()
            # html_body = obj_req_doc = obj_req_doc.tb_docs_in_req_info_to_verify
            return response
        else:
            return HttpResponse()


class GetObsFromDocument(View):
    @verify_user(tool='RoboDoc')
    def get(self, request, id_docs_req):
        obj_req_doc = TbDocsInRequest.objects.get(pk=id_docs_req)
        return JsonResponse({'data': obj_req_doc.tb_docs_in_req_obs})

    @verify_user(tool='RoboDoc')
    def post(self, request, id_docs_req):
        obj_req_doc = TbDocsInRequest.objects.get(pk=id_docs_req)
        obj_req_doc.tb_docs_in_req_obs = request.POST.get('data')
        obj_req_doc.save()
        return JsonResponse({'data': 'Observação Atualizada!'})


class SetObsFromField(View):

    @verify_user(tool='RoboDoc')
    def post(self, request, id_docs_req_field):
        obj_req_field = TbDocsInRequestFields.objects.get(pk=id_docs_req_field)
        obj_req_field.tb_docs_in_req_fd_obs = request.POST.get('data')
        obj_req_field.save()
        return JsonResponse({'data': 'Observação Atualizada!'})


class SetAprovacaoReprovacaoField(View):

    @verify_user(tool='RoboDoc')
    def post(self, request, id_docs_req_field, bool_aprovacao):

        obj_req_field = TbDocsInRequestFields.objects.get(pk=id_docs_req_field)
        status_aprovacao = status_documento_aprovado if bool_aprovacao else status_documento_reprovado
        field_greendocs = obj_req_field.tb_docs_in_req_fd_field_name
        obj_req_field.tb_docs_in_req_fd_status = status_aprovacao
        obj_req_field.save()
        father_fields = obj_req_field.tb_docs_in_req_fd_id_docs_in_req
        list_of_status_all_fields = list()
        for fields in TbDocsInRequestFields.objects.filter(tb_docs_in_req_fd_id_docs_in_req=father_fields):
            list_of_status_all_fields.append(fields.tb_docs_in_req_fd_status)
        return_back = False
        if (status_documento_reprovado in list_of_status_all_fields) and \
                not (status_documento_nao_verificado in list_of_status_all_fields):
            father_fields.tb_docs_in_req_status = status_documento_reprovado
            father_fields.tb_docs_in_req_last_modified_id_person = TbPerson.objects.get(pk=request.session.get('user_info')['id_user'])
            father_fields.save()
            return_back = True

        if (status_documento_aprovado in list_of_status_all_fields) and \
                not (status_documento_nao_verificado in list_of_status_all_fields) and \
                not (status_documento_reprovado in list_of_status_all_fields):
            father_fields.tb_docs_in_req_status = status_documento_aprovado
            father_fields.save()
            return_back = True

        return JsonResponse({'data': f'Campo {field_greendocs} {status_aprovacao}!', 'return': return_back})


class SetAprovacaoDocumento(View):
    @verify_user(tool='RoboDoc')
    def post(self, request, id_docs_in_req, bool_aprovacao):

        obj_req_field = TbDocsInRequest.objects.get(pk=id_docs_in_req)
        status_aprovacao = status_documento_aprovado if bool_aprovacao else status_documento_reprovado
        list_of_status_all_fields = list()
        for fields in TbDocsInRequestFields.objects.filter(tb_docs_in_req_fd_id_docs_in_req=obj_req_field):
            list_of_status_all_fields.append(fields.tb_docs_in_req_fd_status)
        # O documento só será aprovado se não se alterou o status de nenhum filtro
        if not (status_documento_reprovado in list_of_status_all_fields) and \
                not (status_documento_aprovado in list_of_status_all_fields):
            obj_req_field.tb_docs_in_req_status = status_aprovacao
            obj_req_field.tb_docs_in_req_last_modified_id_person = TbPerson.objects.get(pk=request.session.get('user_info')['id_user'])
            obj_req_field.save()
            return JsonResponse({'data': f'Status Atualizado!', 'status': True})
        else:
            return JsonResponse({'data': f'Não foi possivel atualizar! Já foi iniciado o processo nos campos do Greendocs.', 'status': False})


class SetAprovacaoRequisicao(View):

    @verify_user(tool='RoboDoc')
    def post(self, request, id_req_docs, bool_aprovacao):
        status_aprovacao = True if bool_aprovacao == 1 else False
        #task = aprovacao_requested_docs.delay(status_aprovacao, id_req_docs)
        #save_task_user_id(task)
        task = aprovacao_requested_docs(status_aprovacao, id_req_docs, debug=True)
        return JsonResponse({'task_id': task.task_id})


class DownloadFiles(View):

    @verify_user(tool='RoboDoc')
    def get(self, request, id_req_docs, id_docs_req):
        obj_req_doc = TbDocsInRequest.objects.get(pk=id_docs_req)
        file_path = obj_req_doc.tb_docs_in_req_path_to_file

        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type is None:
            mime_type = 'image/x-dwg'
        if os.path.exists(file_path):
            with open(file_path, 'rb') as fh:
                response = HttpResponse(fh.read(), content_type=mime_type)
                response['Content-Disposition'] = 'inline; filename=' + os.path.basename(file_path)
                return response
        raise Http404


class GetTipoItem(View):
    @verify_user(tool='RoboDoc')
    def get(self, request):
        id_projeto = int(request.GET.get('id_projeto'))
        list_tipo_item = {i.num: i.desc for i in TbTipoItem.objects.filter(id_projeto__projeto_cod=id_projeto)}
        list_os = {TbServiceOrder.objects.get(pk=i.tb_osp_id_service_order).pk: TbServiceOrder.objects.get(
            pk=i.tb_osp_id_service_order).tb_so_num for i in
                   DocumentacaoTbosprojects.objects.filter(tb_osp_id_projeto__projeto_cod=id_projeto,
                                                           tb_osp_status='ATIVO')}
        return JsonResponse({'list_tipo_item': list_tipo_item, 'list_os': list_os})


class ListDoc(View):
    @verify_user(tool='A1ListDoc')
    def get(self, request):
        list_tipo = [(tipo.desc, tipo.num) for tipo in cons_tipos()][0:-1]
        list_os = [i.tb_os_listdoc_num_os for i in Tbostipoitem.objects.filter(tb_os_listdoc_activate=True)]
        dict_values = {'os': list_os, 'tipo': list_tipo}
        return render(request, 'documentacao/listdoc.html', dict_values)

    @verify_user(tool='A1ListDoc')
    def post(self, request):
        path = upload([file for key, file in request.FILES.items()])
        button = request.POST.get('button')
        num_os = request.POST.get('num_os')
        tipo = request.POST.get('tipo_item')
        user = request.session.get('user_info')['name']
        login = request.session.get('user_info')['username']
        ambiente = 'greendocs.a1.ind.br'
        if button == 'gerar_ld':
            # task = A1FerListDoc(num_os, tipo, path, ambiente, user, 'gera', login)
            # task.gera_ld()
            task = task_gera_ld.delay(num_os, tipo, path, ambiente, user, 'gera', login)
            save_task_user_id(task)
        elif button == 'upload_letra':
            task = task_upload_lds.delay(num_os, tipo, path, ambiente, user, 'rev', login)
            save_task_user_id(task)
        elif button == 'upload_new':
            # task = A1FerListDoc(num_os, tipo, path, ambiente, user, 'gera', login)
            # task.upload_lds()
            task = task_upload_lds.delay(num_os, tipo, path, ambiente, user, 'comm', login)
            save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class ListDocDash(View):
    @verify_user(tool='A1ListDocDash')
    def get(self, request):
        dia_inicial, dia_final, os_d, user, function = None, None, None, None, None
        agr = datetime.strftime(datetime.now(), '%H:%M:%S')  # Momento da atualização
        tool_data = dashboards_data(tool='A1_List_Doc', os_doc=os_d, description=function,
                                    data_inicial=dia_inicial, data_final=dia_final)

        dict_values = {'area_week': tool_data['area_week'], 'area_data': tool_data['area_data'],
                       'max_area': max(tool_data['area_data']), 'os': os_d, 'time_now': agr,
                       'err_week': tool_data['err_week'], 'err_data': tool_data['err_data'],
                       'max_err': max(tool_data['err_data']), 'disc_data': tool_data['list_disc']}
        return render(request, 'documentacao/dashboards.html', dict_values)

    @verify_user(tool='A1ListDocDash')
    def post(self, request):
        user, function = None, None
        dia_inicial = request.POST.get('dia_inicial')
        dia_final = request.POST.get('dia_final')
        os_d = request.POST.get('os')

        agr = datetime.strftime(datetime.now(), '%H:%M:%S')  # Tempo da atualização
        tool_data = dashboards_data(tool='A1_List_Doc', os_doc=os_d, description=function,
                                    data_inicial=dia_inicial, data_final=dia_final)

        dict_values = {'area_week': tool_data['area_week'], 'area_data': tool_data['area_data'],
                       'max_area': max(tool_data['area_data']), 'os': os_d, 'time_now': agr,
                       'err_week': tool_data['err_week'], 'err_data': tool_data['err_data'],
                       'max_err': max(tool_data['err_data']), 'disc_data': tool_data['list_disc']}
        return render(request, 'documentacao/dashboards.html', dict_values)


class RobodocDash(View):
    @verify_user(tool='RobodocDash')
    def get(self, request):
        dia_inicial, dia_final, os_doc, doc_disc, tipo_doc, description = None, None, None, None, None, None
        tool_data = dashboards_data('Robodoc', os_doc, doc_disc, tipo_doc, description, dia_inicial, dia_final, False)
        history_data = get_history(os_doc, doc_disc, tipo_doc, description, dia_inicial, dia_final, False)
        dict_values = {'list_os': tool_data['list_os'], 'list_disc': tool_data['list_disc'],
                       'area_week': tool_data['area_week'], 'area_data': tool_data['area_data'],
                       'max_area': max(tool_data['area_data']), 'err_week': tool_data['err_week'],
                       'err_data': tool_data['err_data'], 'max_err': max(tool_data['err_data']),
                       'disc_data': tool_data['list_disc'], 'bar_data_in': history_data['bar_data_in'],
                       'bar_data_out': history_data['bar_data_out'], 'bar_data_dif': history_data['bar_data_dif'],
                       'bar_week': history_data['bar_week'],
                       'max_bar': max(history_data['bar_data_in'] + history_data['bar_data_out']),
                       'week_data_in': history_data['week_data_in'], 'week_data_out': history_data['week_data_out'],
                       'week_data_dif': history_data['week_data_dif'], 'days': history_data['days'],
                       'max_week': max(history_data['week_data_in'] + history_data['week_data_out']),
                       'list_func': tool_data['list_func'], 'list_type': tool_data['list_type']}
        return render(request, 'documentacao/robodoc_dashboards.html', dict_values)

    @verify_user(tool='RobodocDash')
    def post(self, request):
        dia_inicial = request.POST.get('dia_inicial')
        dia_final = request.POST.get('dia_final')
        os_doc = request.POST.get('os')
        doc_disc = request.POST.get('disc')
        tipo_doc = request.POST.get('tipo_doc')
        description = request.POST.get('description')
        tool_data = dashboards_data('Robodoc', os_doc, doc_disc, tipo_doc, description, dia_inicial, dia_final, True)
        history_data = get_history(os_doc, doc_disc, tipo_doc, description, dia_inicial, dia_final, True)
        dict_values = {'list_os': tool_data['list_os'], 'list_disc': tool_data['list_disc'],
                       'area_week': tool_data['area_week'], 'area_data': tool_data['area_data'],
                       'max_area': max(tool_data['area_data']), 'err_week': tool_data['err_week'],
                       'err_data': tool_data['err_data'], 'max_err': max(tool_data['err_data']),
                       'disc_data': tool_data['list_disc'], 'bar_data_in': history_data['bar_data_in'],
                       'bar_data_out': history_data['bar_data_out'], 'bar_data_dif': history_data['bar_data_dif'],
                       'bar_week': history_data['bar_week'],
                       'max_bar': max(history_data['bar_data_in'] + history_data['bar_data_out']),
                       'week_data_in': history_data['week_data_in'], 'week_data_out': history_data['week_data_out'],
                       'week_data_dif': history_data['week_data_dif'], 'days': history_data['days'],
                       'max_week': max(history_data['week_data_in'] + history_data['week_data_out']),
                       'list_func': tool_data['list_func'], 'list_type': tool_data['list_type']}
        return render(request, 'documentacao/robodoc_dashboards.html', dict_values)


class UpTemplate(View):
    @verify_user(tool='A1Templates')
    def get(self, request, id_service_order):  # Realiza upload do template submetido ao dropzone
        obj_service_order = TbServiceOrder.objects.get(pk=id_service_order)
        dict_values = {}
        return render(request, 'documentacao/GerenciarTemplates.html', dict_values)

    @verify_user(tool='A1Templates')
    def post(self, request, id_service_order):  # Realiza upload do template submetido ao dropzone
        obj_service_order = TbServiceOrder.objects.get(pk=id_service_order)
        dir_dwg = upload(request.FILES.getlist('filesDWG'))
        list_id = loads(request.POST.get('listID'))
        list_file_dwg = list()
        path_win = pathlib.Path(dir_dwg)
        if not ('.dwg' in dir_dwg) and not ('.docx' in dir_dwg) and not ('.pdf' in dir_dwg):
            for file in path_win.iterdir():
                if os.path.basename(file) in list_id:
                    if file.is_file():
                        list_file_dwg.append(str(file))
        else:
            list_file_dwg.append(dir_dwg)
        task = cria_template.delay(obj_service_order.pk, list_file_dwg)
        # task = cria_template(obj_service_order.pk, list_file_dwg, debug=True)
        save_task_user_id(task)
        return JsonResponse({'task_id': task.task_id})


class TeplateViewer(View):
    @verify_user(tool='A1Templates')
    def get(self, request, id_template):
        obj_tmp = TbTemplates.objects.get(pk=id_template)
        if os.path.isfile(str(obj_tmp.template_path_highlighted_crops)):
            file = open(str(obj_tmp.template_path_highlighted_crops), 'rb')
        else:
            file = open(str(obj_tmp.template_path), 'rb')
        list_campos_grendocs = [(i.tb_cmt_id, i.tb_cmt_alias) for i in TbCamposMapeadosTemplate.objects.all()]
        img = base64.b64encode(file.read())
        file.close()
        list_crops = [(index + 1, value.id_campos_gren.tb_cmt_alias) for index, value in
                      enumerate(TbCrops.objects.filter(id_template=id_template))]

        return render(request, 'documentacao/a1templates_viewer.html',
                      context={'image': img.decode(), 'campos': list_campos_grendocs, 'list_crops': list_crops})


class CadTemplates(View):
    @verify_user(tool='A1Templates')
    def get(self, request, id_template):
        obj_tmp = TbTemplates.objects.get(pk=id_template)
        list_campos_grendocs = [
            (i.tb_cmt_id, i.tb_cmt_alias, 'bg-warning') if TbCrops.objects.filter(id_template=id_template,
                                                                                  id_campos_gren=i.pk).exists() else (
            i.tb_cmt_id, i.tb_cmt_alias, '') for i in TbCamposMapeadosTemplate.objects.all()]
        file = open(str(obj_tmp.template_path), 'rb')
        img = base64.b64encode(file.read())
        file.close()
        return render(request, 'documentacao/a1templates.html',
                      context={'image': img.decode(), 'campos': list_campos_grendocs})
        template = request.session.get('context')['image']
        tipo_item = request.session.get('context')['tipo_it']
        cod_green = request.session.get('context')['nome_doc']
        try:
            atributos = get_campos(cod_green,
                                   tipo_item)  # FUNÇÃO ESTÁ DANDO BASTANTE ERRO, NECESSÁRIO AJUSTAR ISSO, PARECE QUE NÃO ESTÁ ENCAIXANDO A COBINAÇÃO ENTRE O NOME DO DOCUMENTO NO GRENDOCS E O NUMERO DO TIPO DO ITEM QUE ELE ESTÁ FAZENDO A REQUISIÇÃO.
        except Exception as ex:
            msg_err = f'Erro de código não encontrado no greendocs! {ex}'
            request.session.get('context')['values']['err'] = msg_err
            return render(request, 'documentacao/a1templates.html', context=request.session.get('context')['values'])
        atributos.append('Id_Template')
        atributos.append('Numero_Revisao')
        if request.session.get('context')['type'] == 'plan':
            dict_values = {'dict_plan': excel_to_dict(template), 'campos': atributos, 'err': 0}
            return render(request, 'documentacao/a1templates_plan.html', dict_values)
        else:
            dict_values = {'image': template, 'campos': atributos, 'err': 0}
            return render(request, 'documentacao/a1templates.html', dict_values)

    @verify_user(tool='A1Templates')
    def post(self, request, id_template):
        cortes = loads(request.POST.get('dict_coord'))
        if cortes:  # Cadastra os cortes
            cad_crops(TbTemplates.objects.get(pk=id_template), cortes['dict_cords'])
            return JsonResponse({'data': 'Cortes enviados e cadastrados!'})
        else:
            return JsonResponse({'data': 'Não havia cortes para cadastrar!'})


class UpTemplateEnv(View):
    @verify_user(tool='A1Templates')
    def post(self, request, i):
        cortes = loads(request.POST.get('dict_coord'))
        if cortes:  # Cadastra os cortes
            id_template = request.session.get('context')['id']
            cad_crops(TbTemplates.objects.filter(id=id_template)[0], cortes['dict_cords'])
            return HttpResponse('Cortes enviados e cadastrados!')


class TelaControleDisciplina(View):

    def get(self, request):
        RegistrosDisc = TbDisciplina.objects.all()
        RegistrosDisc = [(disc.id, disc.disciplina_pt, disc.disciplina_en, disc.aprovador) for disc in RegistrosDisc]
        return render(request, 'documentacao/tela_controle_disciplina.html', context={'RegistrosDisc': RegistrosDisc})

    def post(self, request):
        id_discipline = request.POST['id']
        desc_pt = request.POST['desc_pt']
        desc_en = request.POST['desc_en']
        nome_aprovador = request.POST['nome_aprovador']
        if (not desc_pt) or (not desc_en) or (not nome_aprovador):
            return JsonResponse({'data': 'Dados inválidos, corrija antes de prosseguir!'})
        if id_discipline:
            Disc = TbDisciplina.objects.get(pk=id_discipline)
            Disc.disciplina_pt = desc_pt
            Disc.disciplina_en = desc_en
            Disc.aprovador = nome_aprovador
        else:
            Disc = TbDisciplina(disciplina_pt=desc_pt, disciplina_en=desc_en, aprovador=nome_aprovador)
        Disc.save()
        return JsonResponse({'data': 'Dados cadastrados com sucesso!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = TbDisciplina.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})


class TelaControleOsListDoc(View):
    def get(self, request):
        RegistrosOsTipoItem = Tbostipoitem.objects.all()
        RegistrosOsTipoItem = [(os.tb_os_listdoc_num_os, os.tb_os_listdoc_activate, os.tb_os_email_envio) for os in
                               RegistrosOsTipoItem]
        ListOs = [os.tb_so_num for os in TbServiceOrder.objects.filter(tb_so_type='OS')]
        return render(request, 'documentacao/tela_controle_os_list_doc.html',
                      context={'RegistrosOsTipoItem': RegistrosOsTipoItem, 'ListOs': ListOs})

    def post(self, request):
        Os = request.POST['os']
        status = request.POST['status']
        email = request.POST['email']
        FilterOs = Tbostipoitem.objects.filter(tb_os_listdoc_num_os=Os)
        if FilterOs.exists():
            OsTipoItem = FilterOs[0]
            OsTipoItem.tb_os_listdoc_activate = status
            OsTipoItem.tb_os_email_envio = email
            OsTipoItem.save()
            return JsonResponse({'data': 'Dados atualizados com sucesso!'})
        else:
            TbOsA1hub = TbServiceOrder.objects.get(tb_so_num=Os, tb_so_type='OS')
            OsTipoItem = Tbostipoitem(tb_os_listdoc_id_so=TbOsA1hub.tb_so_id, tb_os_listdoc_num_os=Os,
                                      tb_os_listdoc_activate=status, tb_os_email_envio=email)
            OsTipoItem.save()
            return JsonResponse({'data': 'Dados cadastrados com sucesso!'})


class TelaControleTipoItem(View):
    def get(self, request):
        registrostipoitem = [(proj.id, proj.desc, proj.num, proj.id_projeto.projeto_nome) for proj in
                             TbTipoItem.objects.all()]
        projeto = [(proj.id, proj.projeto_nome) for proj in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/tela_controle_tipo_item.html',
                      context={'RegistrosProjeto': registrostipoitem, 'Projeto': projeto})

    def post(self, request):
        id_tipo_item = request.POST['id']
        descricao = request.POST['descricao']
        codigo = request.POST['codigo']
        proj_id = request.POST['proj_id']
        proj = TbProjects.objects.get(id=proj_id)
        if (not descricao) or (not codigo) or (not str(codigo).isnumeric()):
            return JsonResponse({'data': 'Dados inválidos, corrija antes de prosseguir!'})
        if id_tipo_item:
            Proj = TbTipoItem.objects.get(pk=id_tipo_item)
            Proj.desc = descricao
            Proj.num = codigo
            Proj.id_projeto = proj
        else:
            Proj = TbTipoItem(desc=descricao, num=codigo, id_projeto=proj)
        Proj.save()
        return JsonResponse({'data': 'Dados cadastrados com sucesso!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = TbTipoItem.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})


class TelaControleProjetos(View):
    def get(self, request):
        RegistrosProject = TbProjects.objects.all()
        RegistrosProject = [(proj.id, proj.projeto_nome, proj.projeto_cod, proj.status, proj.tipo_pesquisa) for proj in
                            RegistrosProject]
        return render(request, 'documentacao/tela_controle_projetos.html',
                      context={'RegistrosProjeto': RegistrosProject})

    def post(self, request):
        id_proj = request.POST['id']
        nome_projeto = request.POST['nome_projeto']
        codigo_proj = request.POST['codigo_proj']
        status = request.POST['status']
        tipo_pesquisa = request.POST['tipo_pesquisa']

        if (not nome_projeto) or (not codigo_proj) or (not str(codigo_proj).isnumeric()):
            return JsonResponse({'data': 'Dados inválidos, corrija antes de prosseguir!'})
        if id_proj:
            Proj = TbProjects.objects.get(pk=id_proj)
            Proj.projeto_nome = nome_projeto
            Proj.projeto_cod = codigo_proj
            Proj.status = status
            Proj.tipo_pesquisa = tipo_pesquisa
        else:
            Proj = TbProjects(projeto_nome=nome_projeto, projeto_cod=codigo_proj, status=status,
                              tipo_pesquisa=tipo_pesquisa)
        Proj.save()
        return JsonResponse({'data': 'Dados cadastrados com sucesso!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = TbProjects.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})


class IdGreendocs(View):

    def get(self, request):
        registrostipoitem = [(
                             green.tb_idgreen_id, green.tb_idgreen_id_projeto.projeto_nome, green.tb_idgreen_nome_campo,
                             green.tb_idgreen_number_id) for green in
                             TbIdGreendocs.objects.filter(tb_idgreen_id_projeto__status='ATIVO')]
        projeto = [(proj.id, proj.projeto_nome) for proj in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/tela_controle_idgreendocs.html',
                      context={'RegistrosProjeto': registrostipoitem, 'Projeto': projeto})

    def post(self, request):
        id_register = request.POST['id']
        nome_campo = request.POST['nome_campo']
        id_green = request.POST['id_green']
        id_proj = request.POST['id_proj']
        if (not nome_campo) or (not str(id_green).isnumeric()) or (not str(id_proj).isnumeric()):
            return JsonResponse({'data': 'Dados inválidos, corrija antes de prosseguir!'})
        Proj_select = TbProjects.objects.get(pk=id_proj)
        if id_register:
            GreenId = TbIdGreendocs.objects.get(pk=id_register)
            GreenId.tb_idgreen_id_projeto = Proj_select
            GreenId.tb_idgreen_nome_campo = nome_campo
            GreenId.tb_idgreen_number_id = id_green
        else:
            GreenId = TbIdGreendocs(tb_idgreen_id_projeto=Proj_select, tb_idgreen_nome_campo=nome_campo,
                                    tb_idgreen_number_id=id_green)
        GreenId.save()
        return JsonResponse({'data': 'Dados cadastrados com sucesso!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = TbIdGreendocs.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})


class OsProjeto(View):

    def get(self, request):
        list_os_project = [(osp.tb_osp_id, osp.tb_osp_id_projeto.projeto_nome,
                            TbServiceOrder.objects.get(pk=osp.tb_osp_id_service_order).tb_so_num, osp.tb_osp_status,
                            osp.tb_osp_status_validador) for osp in DocumentacaoTbosprojects.objects.all()]
        list_os_ativa = [(os.pk, os.tb_so_num) for os in TbServiceOrder.objects.filter(tb_so_type='OS')]
        projeto = [(proj.id, proj.projeto_nome) for proj in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/tela_controle_os_projeto.html',
                      context={'OsListaAtiva': list_os_ativa, 'Projeto': projeto, 'OSProject': list_os_project})

    def post(self, request):
        id_reg = request.POST['id']
        proj_id = request.POST['proj_id']
        service_order_id = request.POST['service_order_id']
        status_os = request.POST['status_os']
        status_valid = request.POST['status_valid']
        if (not status_os or not status_valid) or (not str(proj_id).isnumeric()) or (
        not str(service_order_id).isnumeric()):
            return JsonResponse({'data': 'Dados inválidos, corrija antes de prosseguir!'})
        obj_proj = TbProjects.objects.get(pk=proj_id)
        if id_reg:
            Proj_select = DocumentacaoTbosprojects.objects.get(pk=id_reg)
            Proj_select.tb_osp_id_projeto = obj_proj
            Proj_select.tb_osp_id_service_order = service_order_id
            Proj_select.tb_osp_status = status_os
            Proj_select.tb_osp_status_validador = status_valid
        else:
            Proj_select = DocumentacaoTbosprojects(tb_osp_id_projeto=obj_proj, tb_osp_id_service_order=service_order_id,
                                                   tb_osp_status=status_os, tb_osp_status_validador=status_valid)
        Proj_select.save()
        return JsonResponse({'data': 'Dados cadastrados com sucesso!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = DocumentacaoTbosprojects.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})


class SelectOsProjeto(View):
    def get(self, request):
        Obj_os_proj = DocumentacaoTbosprojects.objects.filter(tb_osp_status='ATIVO')
        list_os_ativa = [TbServiceOrder.objects.get(pk=i.tb_osp_id_service_order) for i in Obj_os_proj]
        return render(request, 'documentacao/selecionar_os_template.html',
                      context={'OsListaAtiva': list_os_ativa})


class RequestTemplates(View):
    def get(self, request, id_service_order):
        list_templates = [{'index': index, 'nome': templa.template_nome,
                           'data': templa.template_data.strftime("%Y-%m-%d"),
                           'status_os': templa.template_status,
                           'status_cadastro': True if TbCrops.objects.filter(id_template=templa).exists() else False,
                           'id_template': templa.pk} for index, templa in
                          enumerate(TbTemplates.objects.filter(template_os=id_service_order).order_by('template_nome'))]

        return JsonResponse({'data': list_templates})

    def post(self, request, id_service_order):
        id_template = request.POST['id_template']
        status = request.POST['status']
        ob_tmp = TbTemplates.objects.get(pk=id_template)
        ob_tmp.template_status = status
        ob_tmp.save()
        return JsonResponse({'data': f'Status alterado para: {status}'})

    def delete(self, request, id_service_order):
        id_reg = str(request.body).split('&')[0].split('=')[1].replace("'", '')
        obj = TbTemplates.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})


class RequestImgScreen(View):
    def get(self, request, id_template):
        obj_template = TbTemplates.objects.get(pk=id_template)
        file = open(str(obj_template.template_path), 'rb')
        str_dwg = base64.b64encode(file.read())
        file.close()
        return JsonResponse({'img': str_dwg.decode()})


class CamposMapeadosTemplate(View):

    def get(self, request):
        list_campos = [(obj.tb_cmt_id, obj.tb_cmt_alias, obj.tb_cmt_nome_green) for obj in
                       TbCamposMapeadosTemplate.objects.all()]
        return render(request, 'documentacao/tela_controle_campos_template.html',
                      context={'ListCamposTemplate': list_campos})

    def post(self, request):
        id_reg = request.POST['id']
        alias = request.POST['alias']
        green_name = request.POST['nome_green']
        if not id_reg:
            obj_cmt = TbCamposMapeadosTemplate(tb_cmt_alias=alias, tb_cmt_nome_green=green_name)
            obj_cmt.save()
            return JsonResponse({'data': 'Dados cadastrados com sucesso!'})
        else:
            obj_cmt = TbCamposMapeadosTemplate.objects.get(pk=id_reg)
            obj_cmt.tb_cmt_alias = alias
            obj_cmt.tb_cmt_nome_green = green_name
            try:
                obj_cmt.save()
                return JsonResponse({'data': 'Dados atualizados com sucesso!'})
            except:
                return JsonResponse({
                                        'data': 'Houve um problema na na atualização dos dados, provavelmente você está tentando atualizar para um nome que já existe!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = TbCamposMapeadosTemplate.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})
