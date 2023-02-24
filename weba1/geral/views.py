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
from materials.models import *
from a1hub.models import TbHeaderTableA1Mat
import pandas as pd
from django.template.loader import render_to_string
from django.template import RequestContext
from django.db.models import Q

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


class FindA1MatRule(View):
    @verify_user(tool='A1MatConsultas')
    def get(self, request):
        first_select = [(i.pk,i.rule_code, i.rule_name) for i in TbRule.objects.filter(rule_owner=0).order_by('rule_name')]
        categoria = TbHeaderTableA1Mat.objects.all().order_by('tb_hea_a1mat_id')
        return render(request, 'geral/mat_consultas.html', context={'first': first_select, 'categoria': categoria})

    def post(self, request):
        """
        Tal função recebe como parâmetro id referente a categoria selecionada
        """
        item = json.loads(request.POST.get('id_select'))
        if item['dir'] == 'Next':
            sub_categorias = [(i.pk, i.rule_code, i.rule_name) for i in
                              TbRule.objects.filter(rule_owner=item['id']).order_by('rule_name')]
        else:
            sub_categorias = [(i.pk, i.rule_code, i.rule_name) for i in
                              TbRule.objects.filter(rule_owner=TbRule.objects.get(pk=item['id']).rule_owner).order_by('rule_name')]

        # Adiciona os itens não encontrados em uma lista
        list_code_not_found = [value for value in sub_categorias if value[1] == '--' or value[1] == '-']

        if list_code_not_found:
            # Primeiramente remove os itens com código não encontrado na tabela TbRule
            for tup in list_code_not_found:
                sub_categorias.remove(tup)

            # Após adiciona novamente os códigos encontrados na tabela TbRuleItem
            for i in list_code_not_found:
               for j in TbRuleItem.objects.filter(rule_id=i[0]).order_by('item_code'):
                   sub_categorias.append((j.rule_id, j.item_code, j.item_name))

        return JsonResponse({'result': sub_categorias})


class FindDescA1MatFull(View):
    """
    Busca dados do código conforme filtrado no front
    """
    def get(self, request):
        # Pega os dados solicitados do front
        list_code = json.loads(request.GET.get('find_code'))

        # Cria lista de pesquisa no models
        result_list = []

        # Percorre a lista de dicionários contendo o id da categoria e descrição ou código
        for item in list_code:
            if item['cod'].startswith('%') and item['cod'].endswith('%'):
                categoria = TbHeaderTableA1Mat.objects.get(**{'pk': item['id']}).tb_hea_a1mat_db_col
                result_list.append(f"Q({categoria}__icontains='{item['cod'][1:-1]}')")
            elif item['cod'].startswith('%'):
                categoria = TbHeaderTableA1Mat.objects.get(**{'pk': item['id']}).tb_hea_a1mat_db_col
                result_list.append(f"Q({categoria}__endswith='{item['cod'][1:]}')")
            elif item['cod'].endswith('%'):
                categoria = TbHeaderTableA1Mat.objects.get(**{'pk': item['id']}).tb_hea_a1mat_db_col
                result_list.append(f"Q({categoria}__startswith='{item['cod'][:-1]}')")
            else:
                categoria = TbHeaderTableA1Mat.objects.get(**{'pk': item['id']}).tb_hea_a1mat_db_col
                result_list.append(f"Q({categoria}__exact='{item['cod']}')")

        # Concatena todas as atrings da lista numa única string
        string_concat = ' & '.join(result_list) if len(result_list) > 1 else result_list[0]

        # Cria dataframe com base nos filtros
        tb_materials = pd.DataFrame([(i.material_code,
                                      i.material_long_desc,
                                      i.material_short_desc,
                                      i.material_unit,
                                      i.material_unit_buy,
                                      i.material_dimension,
                                      i.material_weight,
                                      i.material_manufacturer,
                                      i.material_supplier,
                                      TbFamily.objects.get(family_id=i.family_id).family_name if i.family_id else "",
                                      i.material_extra_1,
                                      i.material_extra_2,
                                      i.material_extra_3)
                                     for i in TbMaterial.objects.filter(eval(string_concat)).order_by('material_code')][:500])

        header = ['Código', 'Descrição completa', 'Descrição resumida', 'Un. Medida', 'Un. Compra', 'Dimensão', 'Peso(kg)', 'Fabricante', 'Fornecedor', 'Família', 'Extra 1', 'Extra 2', 'Extra 3'];
        dict_result = {'header': header, 'json': tb_materials.to_dict('records')}
        return JsonResponse(dict_result, safe=False)
