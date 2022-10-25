from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views import View

from weba1.utils import verify_user, upload
from .a1ferramentas_a1rev import rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path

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
