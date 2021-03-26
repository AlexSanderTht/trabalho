from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from pyodbc import connect
from django.views import View

from ..a1hub.views import verify_user, upload
from .a1ferramentas_a1robodoc import task_check_files, task_upload_files
from .a1ferramentas_a1listdoc import task_gera_ld, task_upload_lds # Importa a classe do list_doc
from .a1ferramentas_a1templates import cria_template, get_campos
from ..a1hub.models import (cons_tipos, dashboards_data, get_history, cons_proj, cons_disc, cad_crops, TbTemplates)

from datetime import datetime
from json import loads


class RoboDoc(View):
    def get(self, request):
        user_info = verify_user(request)
        if user_info:
            if user_info[2] in ('sea', 'doc'):
                doc = True
            else:
                doc = False
            return render(request, 'documentacao/robodoc.html', {'doc': doc})
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

    def post(self, request):
        user_info = verify_user(request)
        if user_info:
            path = upload([file for key, file in request.FILES.items()])
            tipo_item = int(request.POST.get('tipo_item'))
            button = request.POST.get('button')
            observation = request.POST.get('obs')
            if button == 'verify':
                task = task_check_files.delay(user_info, tipo_item=tipo_item, path=path)
            else:
                task = task_upload_files.delay(user_info, observation, tipo_item=tipo_item, path=path)
            request.session['task_id'] = task.task_id
            return JsonResponse({'task_id': task.task_id})
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')


class ListDoc(View):
    def get(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            list_tipo = [(tipo.desc,tipo.num) for tipo in cons_tipos()][0:-1]
            list_os = [2121, 2123, 2140]
            dict_values = {'os':list_os, 'tipo': list_tipo}
            return render(request, 'documentacao/listdoc.html', dict_values)
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

    def post(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            path = upload([file for key, file in request.FILES.items()])
            button = request.POST.get('button')
            num_os = request.POST.get('num_os')
            tipo = request.POST.get('tipo_item')
            user = request.session.get('username')
            ambiente = 'greendocs.a1.ind.br'
            if button == 'gerar_ld':
                task = task_gera_ld.delay(num_os, tipo, path, ambiente, user, 'gera')
            elif button == 'upload_letra':
                task = task_upload_lds.delay(num_os, tipo, path, ambiente, user, 'rev')
            elif button == 'upload_new':
                task = task_upload_lds.delay(num_os, tipo, path, ambiente, user, 'comm')
            request.session['task_id'] = task.task_id
            return JsonResponse({'task_id': task.task_id})
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

class ListDocDash(View):
    def get(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            dia_inicial, dia_final, os_d, user, function = None, None, None, None, None
            agr = datetime.strftime(datetime.now(), '%H:%M:%S')  # Tempo da atualização
            tool_data = dashboards_data(tool='A1_List_Doc', os_doc=os_d, description=function,
                                        data_inicial=dia_inicial, data_final=dia_final)

            dict_values = {'area_week': tool_data['area_week'], 'area_data': tool_data['area_data'],
                           'max_area': max(tool_data['area_data']), 'os': os_d, 'time_now': agr,
                           'err_week': tool_data['err_week'], 'err_data': tool_data['err_data'],
                           'max_err': max(tool_data['err_data']), 'disc_data': tool_data['list_disc']}
            return render(request, 'documentacao/dashboards.html', dict_values)
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

    def post(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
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
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

class RobodocDash(View):
    def get(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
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
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

    def post(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            dia_inicial = request.POST.get('dia_inicial')
            dia_final = request.POST.get('dia_final')
            os_doc = request.POST.get('os')
            doc_disc = request.POST.get('disc')
            tipo_doc = request.POST.get('tipo_doc')
            description = request.POST.get('description')
            tool_data = dashboards_data('Robodoc', os_doc, doc_disc, tipo_doc, description, dia_inicial, dia_final,
                                        False)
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
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

class UpTemplate(View):
    def get(self, request):  # Realiza upload do template submetido ao dropzone
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            list_tipo = list(dict.fromkeys([(tipo.desc, tipo.num) for tipo in cons_tipos()][0:-1]))[0:-3][::-1]
            list_proj = list(dict.fromkeys([(proj.projeto_nome, proj.projeto_cod) for proj in cons_proj()][0:-1]))
            con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
            cursor = con.cursor()
            cursor.execute("""SELECT tb_os_num_os FROM db_intranet.tb_os WHERE tb_os_status LIKE '%Ativo' AND tb_os_id_cliente != 'NULL' 
                              AND tb_os_trab_concluido = 'n' AND tb_os_num_os NOT LIKE '%-%' AND tb_os_exibir = 'sim' AND tb_os_unid_neg = '2'""")
            list_os = list(dict.fromkeys([str(os[0]) for os in cursor.fetchall()]))
            list_disc = list(dict.fromkeys([disc.disciplina_pt for disc in cons_disc()]))

            dict_values = {'projetos': list_proj, 'tipo': sorted(list_tipo)[2:], 'os': list_os, 'disc': list_disc, 'err': 0,
                           'task_id': None}
            return render(request, 'documentacao/a1templates_up.html', dict_values)
        return HttpResponse('Sem permissão para utilizar essa ferramenta')

    def post(self, request):  # Realiza upload do template submetido ao dropzone
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            list_tipo = list(dict.fromkeys([(tipo.desc, tipo.num) for tipo in cons_tipos()][0:-1]))[0:-3][::-1]
            list_proj = list(dict.fromkeys([(proj.projeto_nome, proj.projeto_cod) for proj in cons_proj()][0:-1]))
            con = connect(
                "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
            cursor = con.cursor()
            cursor.execute("""SELECT tb_os_num_os FROM db_intranet.tb_os WHERE tb_os_status LIKE '%Ativo' AND tb_os_id_cliente != 'NULL' 
                              AND tb_os_trab_concluido = 'n' AND tb_os_num_os NOT LIKE '%-%' AND tb_os_exibir = 'sim' AND tb_os_unid_neg = '2'""")
            list_os = list(dict.fromkeys([str(os[0]) for os in cursor.fetchall()]))
            list_disc = list(dict.fromkeys([disc.disciplina_pt for disc in cons_disc()]))
            dict_values = {'projetos': list_proj, 'tipo': sorted(list_tipo)[2:], 'os': list_os, 'disc': list_disc,
                           'err': 0,
                           'task_id': None}
            button = request.POST.get('button')
            path = upload([file for key, file in request.FILES.items()])
            ambiente = request.POST.get('projetos')
            disciplina = request.POST.get('disc')
            tipo_item = request.POST.get('tipo')
            num_os = request.POST.get('os')
            nome = request.POST.get('nome')
            # nome = ospath.basename(path).replace('.'+ospath.basename(path).split('.')[-1],'') #Nome do arquivo
            user = request.session.get('username')
            if button:  # Enquanto não houver caminho completo
                imagem, id_temp = cria_template(ambiente, num_os, path, nome, user, tipo_item,
                                                disciplina)  # Chama a tarefa que cria o template
                img_path = imagem.replace('\\', '/').split('weba1')[1]
                request.session['context'] = {'image': img_path, 'ambiente': ambiente, 'disciplina': disciplina,
                                              'tipo_it': tipo_item, 'proj_os': num_os, 'id': id_temp,
                                              'nome_doc': nome,
                                              'values': dict_values}
                return redirect('/app/documentacao/templates/')
            return render(request, 'documentacao/a1templates_up.html', dict_values)
        return HttpResponse('Sem permissão para utilizar essa ferramenta')

class CadTemplates(View):
    def get(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            template = request.session.get('context')['image']
            ambiente = request.session.get('context')['ambiente']
            tipo_item = request.session.get('context')['tipo_it']
            id_template = request.session.get('context')['id']
            cod_green = request.session.get('context')['nome_doc']
            try:
                atributos = get_campos(cod_green, tipo_item)
            except Exception as ex:
                msg_err = f'Erro de código não encontrado no greendocs! {ex}'
                request.session.get('context')['values']['err'] = msg_err
                return render(request, 'documentacao/a1templates_up.html', request.session.get('context')['values'])
            dict_values = {'image': template, 'campos': atributos, 'err': 0}
            return render(request, 'documentacao/a1templates.html', dict_values)
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

    def post(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            template = request.session.get('context')['image']
            ambiente = request.session.get('context')['ambiente']
            tipo_item = request.session.get('context')['tipo_it']
            id_template = request.session.get('context')['id']
            cod_green = request.session.get('context')['nome_doc']
            try:
                atributos = get_campos(cod_green, tipo_item)
            except Exception as ex:
                msg_err = f'Erro de código não encontrado no greendocs! {ex}'
                request.session.get('context')['values']['err'] = msg_err
                return render(request, 'documentacao/a1templates_up.html', request.session.get('context')['values'])
            dict_values = {'image': template, 'campos': atributos, 'err': 0}
            cortes = loads(request.POST.get('dict_coord'))
            if cortes: #Cadastra os cortes
                cad_crops(TbTemplates.objects.filter(id=id_template)[0], cortes['dict_cords'])
                return HttpResponse('Cortes enviados e cadastrados!')
            return render(request, 'documentacao/a1templates_up.html', dict_values)
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')

class UpTemplateEnv(View):
    def post(self, request):
        user_info = verify_user(request)
        if user_info[2] in ('sea', 'doc'):
            cortes = loads(request.POST.get('dict_coord'))
            if cortes:  # Cadastra os cortes
                id_template = request.session.get('context')['id']
                cad_crops(TbTemplates.objects.filter(id=id_template)[0], cortes['dict_cords'])
                return HttpResponse('Cortes enviados e cadastrados!')
        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')
