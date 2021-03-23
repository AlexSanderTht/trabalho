from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.views import View
#from django.apps import apps

from a1hub.views import upload

from .a1ferramentas_a1mat_listas import lst_pri, mat_sec, lst_sec, lst_iso, mat_lst
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra
from .a1ferramentas_a1tip import tip
from .convertdocs import dxf_to_dwg, dwg_to_pdf, pdf_merge
from a1hub.task_test import go_to_sleep

def a1mat_list(request):
    if request.method == 'GET':
        return render(request, 'engenharia/a1mat_list.html')
    elif request.method == 'POST':
        task = go_to_sleep.delay(5, 2)
        return JsonResponse({'task_id': task.id})


class A1List(View):
    def get(self, requests):
        return render(requests, 'engenharia/a1list.html', {'task_id': None})

    def post(self, requests):
        file1 = self.upload(requests.FILES.get('template'))
        file2 = self.upload(requests.FILES.get('query'))
        tipo_lista = requests.POST.get('options')
        rev = int(requests.POST.get('revision'))
        if tipo_lista != 'Lista de Compras':
            task = gerar_lista.delay(file1, file2, tipo_lista, rev)
        else:
            task = verificar_lista_compra.delay(file1, file2)
        requests.session['context'] = {'task_id': task.task_id}
        return redirect('/app/engenharia/a1list/bar')

class A1Tip(View):
    def get(self, requests):
        return render(requests, 'engenharia/a1tip.html', {'task_id': None})

    def post(self, requests):
            path = self.upload(requests.FILES.getlist('path'))
            template = self.upload(requests.FILES.get('file'))
            rev = int(requests.POST.get('options'))
            ext1 = requests.POST.get('ext1')
            ext2 = requests.POST.get('ext2')
            task = tip.delay(path, rev, ext1=ext1, ext2=ext2, template=template)
            requests.session['context'] = {'task_id':task.task_id}
            return redirect('/app/engenharia/a1tip/bar')

class ConvertDocs(View):
    def get(self, requests):
        return render(requests, 'engenharia/convertdocs.html', {'task_id': None})

    def post(self, requests):
        path = self.upload(requests.FILES.getlist('path'))
        # Opção conforme a entrada do arquivo.
        options = requests.POST.get('options')
        if options == 'dxf':
            pass
            task = dxf_to_dwg.delay(path)
        elif options == 'dwg':
            pass
            task = dwg_to_pdf.delay(path)
        elif options == 'pdf':
            pass
            task = pdf_merge.delay(path)
        if task:
            requests.session['context'] = {'task_id': task.task_id}
            return redirect('/app/engenharia/convertdocs/bar')
