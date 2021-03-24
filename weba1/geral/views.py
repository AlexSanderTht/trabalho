from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.views import View

from a1hub.views import verify_user, upload
from .a1ferramentas_a1rev import rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path

class A1Rev(View):
    def get(self, request):
        user_info = verify_user(request)
        if user_info:
            return render(request, 'geral/a1rev.html')
        return HttpResponse('Sem permissão para utilizar essa ferramenta')

    def post(self, request):
        user_info = verify_user(request)
        if user_info:
            arq1 = upload(request.FILES.get('anterior'))
            arq2 = upload(request.FILES.get('atual'))
            key1 = request.POST.get('key1')
            key2 = request.POST.get('key2')
            tipo_lista = request.POST.get('options')
            seq = request.POST.get('sequence')
            task = rev_xlsx.delay(arq1, arq2, key1, key2, tipo_lista=tipo_lista, seq=seq)
            request.session['task_id'] = task.task_id
            return JsonResponse({'task_id': task.task_id})
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


def a1revpdf(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            path1 = upload(requests.FILES.getlist('anterior'))
            path2 = upload(requests.FILES.getlist('atual'))
            task = compare_path.delay(path1, path2)
            requests.session['context'] = {'task_id': task.task_id}
            return redirect('/app/geral/a1revpdf/bar')
        return render(requests, 'geral/a1revpdf.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')
