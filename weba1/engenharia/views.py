import os.path

import pandas as pd
from django.http import HttpResponse, JsonResponse, FileResponse
from django.shortcuts import render
from django.views import View
from weba1.utils import verify_user, upload
from .a1ferramentas_a1mat_listas import lst_pri, lst_iso, new_lst_sec, lst_mont
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra
from .a1ferramentas_a1tip import tip
from .convertdocs import dxf_to_dwg, dwg_to_pdf, pdf_merge
from flexibilidade.a1flex_a1sup_flex import A1SupFlex
from a1hub.models import TbPdmsProject, TbServiceOrder
from a1hub.utils import save_task_user_id
from weba1.password import host_review
import requests
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .utils import DatasPdms
from .pdms_pnc import RegisterTbPdmsRev
#from a1hub.models import RR
from .defines import dir_templates_eng
from engenharia.a1ferramentas_a1mat_listas import cad_new_code


class A1MatList(View):
    @verify_user(tool='A1MatList')
    def get(self, request):
        return render(request, 'engenharia/a1mat_list.html')

    @verify_user(tool='A1MatList')
    def post(self, request):
        path = upload(request.FILES.getlist('path'))
        template = upload(request.FILES.get('file'))
        options = request.POST.get('options')
        rev = int(request.POST.get('revision'))
        eng = request.POST.get('english')
        if options == 'lst_pri':
            # task = lst_pri(path, template, rev, eng=eng, debug=True)
            task = lst_pri.delay(path, template, rev, eng=eng)
            save_task_user_id(task)
        elif options == 'new_lst_sec':
            task = new_lst_sec.delay(path, template, rev, eng=eng, celery=True)
            # task = new_lst_sec(path, template, rev, eng=eng, celery=False)
            save_task_user_id(task)
        elif options == 'lst_iso':
            task = lst_iso.delay(path, template, rev, eng=eng)
            save_task_user_id(task)
        elif options == 'lst_mont':
            task = lst_mont.delay(path, template, rev)
            save_task_user_id(task)
            # task = lst_mont(path, template, rev, debug=True)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class DownloadTemplates(View):
    def get(self, request, name_file):
        dir_file = os.path.join(dir_templates_eng, f'{name_file}.xlsx')
        file = open(dir_file, 'rb')
        return FileResponse(file, content_type='application/zip')


class A1List(View):
    @verify_user(tool='A1Listas')
    def get(self, request):
        return render(request, 'engenharia/a1list.html')

    @verify_user(tool='A1Listas')
    def post(self, request):
        file1 = upload(request.FILES.get('template'))
        file2 = upload(request.FILES.get('query'))
        tipo_lista = request.POST.get('options')
        rev = int(request.POST.get('revision'))
        if tipo_lista != 'compras':
            task = gerar_lista.delay(file1, file2, tipo_lista, rev)
            save_task_user_id(task)
        else:
            task = verificar_lista_compra.delay(file1, file2)
            save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class A1Tip(View):
    @verify_user(tool='A1Tip')
    def get(self, request):
        return render(request, 'engenharia/a1tip.html')

    @verify_user(tool='A1Tip')
    def post(self, request):
        path = upload(request.FILES.getlist('path'))
        template = upload(request.FILES.get('file'))
        rev = int(request.POST.get('options'))
        ext1 = request.POST.get('ext1')
        ext2 = request.POST.get('ext2')
        task = tip.delay(path, rev, ext1=ext1, ext2=ext2, template=template)
        save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class ConvertDocs(View):
    @verify_user(tool='ConvertDocs')
    def get(self, request):
        return render(request, 'engenharia/convertdocs.html')

    @verify_user(tool='ConvertDocs')
    def post(self, request):
        path = upload(request.FILES.getlist('path'))
        # Opção conforme a entrada do arquivo.
        options = request.POST.get('options')
        if options == 'dxf':
            task = dxf_to_dwg.delay(path)
            save_task_user_id(task)
        elif options == 'dwg':
            task = dwg_to_pdf.delay(path)
            # task = dwg_to_pdf(path)
            save_task_user_id(task)
        elif options == 'pdf':
            task = pdf_merge.delay(path)
            save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class Test(View):
    #@verify_user()
    def get(self, request):
        #args = list()
        #args.append(2)
        #args.append('W 360 x 57,8 kg/m')
        #args.append('AAA-BBB-CCC')
        #args.append(0.00000005)
        #kwargs = [args, ]
        # args = 2
        a = A1SupFlex(2, 'W 360 x 57,8 kg/m', 'AAA-BBB-CCC', 0.00000005)
        b = a.calc_sup_flex()
        return render(request, 'test.html')


class Review(View):
    @verify_user(tool='A1Review')
    def get(self, request):
        userinfo = request.session['user_info']['username']
        list_project = TbPdmsProject.objects.filter(tb_pdms_project_show=True).values('tb_pdms_project_id_so__tb_so_num', 'tb_pdms_project_initials')
        list_os = dict()
        for project in list_project:
            list_os[project['tb_pdms_project_id_so__tb_so_num']] = project['tb_pdms_project_initials']
        return render(request, 'engenharia/review.html', {'list_os': list_os, 'user_info': userinfo,
                                                          'mic_review': host_review})

class ReviewRequest(View):
    def post(self, request, login, path):
        url = host_review + r'/' + login + r'/' + path
        r = requests.post(url)
        if r.status_code == 200 or r.status_code == 201 or r.status_code == 203:
            data = r.json()
            return JsonResponse(data)
        else:
            return Response(status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class A1NewCodes(View):
    @verify_user(tool='A1NewCodes')
    def get(self, request):
        return render(request, 'engenharia/a1new_codes.html')

    def post(self, request):
        file = upload(request.FILES.get('fileTXT'))
        cad_new_code(file)
        return JsonResponse({'response': file.split('\\')[-1]})