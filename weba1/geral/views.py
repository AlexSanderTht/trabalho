from django.http import HttpResponse
from django.shortcuts import render, redirect

from a1hub.views import verify_user, upload
from .a1ferramentas_a1rev import rev_xlsx
from .a1ferramentas_a1rev_pdf import compare_path


def a1rev(requests):
    user_info = verify_user(requests)
    if user_info:
        if requests.method == 'POST':
            arq1 = upload(requests.FILES.get('anterior'))
            arq2 = upload(requests.FILES.get('atual'))
            key1 = requests.POST.get('key1')
            key2 = requests.POST.get('key2')
            tipo_lista = requests.POST.get('options')
            seq = requests.POST.get('sequence')
            task = rev_xlsx.delay(arq1, arq2, key1, key2, tipo_lista=tipo_lista, seq=seq)
            requests.session['context'] = {'task_id': task.task_id}
            return redirect('/app/geral/a1rev/bar')
        return render(requests, 'geral/a1rev.html', {'task_id': None})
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
