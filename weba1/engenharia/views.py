from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views import View

from a1hub.views import verify_user, upload

from .a1ferramentas_a1mat_listas import lst_pri, mat_sec, lst_sec, lst_iso, mat_lst
from .a1ferramentas_a1listas import gerar_lista, verificar_lista_compra
from .a1ferramentas_a1tip import tip
from .convertdocs import dxf_to_dwg, dwg_to_pdf, pdf_merge

class A1MatList(View):
    def get(self, request):
        user_info = verify_user(request)
        if user_info:
            return render(request, 'engenharia/a1mat_list.html')
        return HttpResponse('Sem permissão para utilizar essa ferramenta')

    def post(self, request):
        user_info = verify_user(request)
        if user_info:
            path = self.upload(request.FILES.getlist('path'))
            template = self.upload(request.FILES.get('file'))
            options = request.POST.get('options')
            rev = int(request.POST.get('revision'))
            eng = request.POST.get('english')
            if options == 'lst_pri':
                task = lst_pri.delay(path, template, rev, eng=eng)
            elif options == 'mat_sec':
                task = mat_sec.delay(path, template, rev, eng=eng)
            elif options == 'lst_sec':
                task = lst_sec.delay(path, template, rev, eng=eng)
            elif options == 'lst_iso':
                task = lst_iso.delay(path, template, rev, eng=eng)
            elif options == 'mat_lst':
                task = mat_lst.delay(path, template, rev, eng=eng)
            request.session['task_id'] = task.task_id
            return JsonResponse({'task_id': task.task_id})
        return HttpResponse('Sem permissão para utilizar essa ferramenta')

    def a1mat_list(self, requests):
        if self.user_info:
            if requests.method == 'POST':
                path = self.upload(requests.FILES.getlist('path'))
                template = self.upload(requests.FILES.get('file'))
                options = requests.POST.get('options')
                rev = int(requests.POST.get('revision'))
                eng = requests.POST.get('english')
                if options == 'lst_pri':
                    task = lst_pri.delay(path, template, rev, eng=eng)
                elif options == 'mat_sec':
                    task = mat_sec.delay(path, template, rev, eng=eng)
                elif options == 'lst_sec':
                    task = lst_sec.delay(path, template, rev, eng=eng)
                elif options == 'lst_iso':
                    task = lst_iso.delay(path, template, rev, eng=eng)
                elif options == 'mat_lst':
                    task = mat_lst.delay(path, template, rev, eng=eng)
                requests.session['context'] = {'task_id': task.task_id}
                return redirect('/app/a1mat_list/bar')
            return render(requests, 'a1mat_list.html', {'task_id': None})
        return HttpResponse('Sem permissão para utilizar essa ferramenta')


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
