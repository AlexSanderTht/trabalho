import os

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views import View
import json
import pathlib
from django_celery_results.models import TaskResult

from weba1.utils import verify_user, upload
from .a1ferramentas_a1rev import rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path
from geral.utils import pdfdwg_to_text
class A1Rev(View):
    @verify_user(tool='A1RevExcel')
    def get(self, request):
        return render(request, 'geral/a1rev.html')

    @verify_user(tool='A1RevExcel')
    def post(self, request):
        arq1 = upload(request.FILES.get('anterior'))
        arq2 = upload(request.FILES.get('atual'))
        key1 = request.POST.get('key1')
        key2 = request.POST.get('key2')
        tipo_lista = request.POST.get('options')
        seq = request.POST.get('sequence')
        task = rev_xlsx.delay(arq1, arq2, key1, key2, tipo_lista=tipo_lista, seq=seq)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class A1RevPdf(View):
    @verify_user(tool='A1RevPdf')
    def get(self, request):
        return render(request, 'geral/a1revpdf.html')

    @verify_user(tool='A1RevPdf')
    def post(self, request):
        path1 = upload(request.FILES.getlist('anterior'))
        path2 = upload(request.FILES.getlist('atual'))
        task = compare_path.delay(path1, path2)
        # task = compare_path(path1, path2, debug=True)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class A1ConvertPdfToText(View):
    @verify_user(tool='A1RevPdf')
    def get(self, request):
        return render(request, 'geral/convert_pdf_text.html')


    @verify_user(tool='A1RevPdf')
    def post(self, request):
        dir_pdf = upload(request.FILES.getlist('filesPDF'))
        list_id = json.loads(request.POST.get('listID'))
        codigo = request.POST.get('codigo')
        path = []
        path_win = pathlib.Path(dir_pdf)
        if '.pdf' not in dir_pdf and '.dwg' not in dir_pdf:
            for file in path_win.iterdir():
                if os.path.basename(file) in list_id:
                    if file.is_file():
                        path.append(file)

            path = [str(i) for i in path]
        else:
            path.append(dir_pdf)
        # task = pdfdwg_to_text.delay(path, codigo, debug=True)
        task = pdfdwg_to_text.delay(path, codigo)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


class DownloadFilePDF(View):
    def get(self, request, id_task):
        task_id = id_task
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        if ObjTaks.status == "SUCCESS":
            dir_to_file = str(ObjTaks.result).replace(r'"', '')

            with open(dir_to_file, 'rb') as pdf:
                response = HttpResponse(pdf, content_type="application/zip")
                response['Content-Disposition'] = 'inline filename=' + os.path.basename(dir_to_file)
                return response
        else:
            return JsonResponse({'result': 'Houve um problema!'})