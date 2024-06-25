from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from pyodbc import connect
from django.views import View
from .models import *
from weba1.utils import verify_user, upload
from .a1ferramentas_a1robodoc import task_check_files, task_upload_files, A1FerRobodoc
from .a1ferramentas_a1listdoc import task_gera_ld, task_upload_lds, A1FerListDoc # Importa a classe do list_doc
from .a1ferramentas_a1templates import cria_template, get_campos, excel_to_dict
from .utils import (cons_tipos, dashboards_data, get_history, cons_proj, cons_disc, cad_crops, cad_plans, TbTemplates, block_robodoc_verify)
from a1hub.models import TbServiceOrder
from dateutil.relativedelta import relativedelta
import datetime as dt
from datetime import datetime, date
from json import loads
from weba1.settings import host_intra, password_intra, user_intra, BLOCK_ROBODOC, ROBODOC_MAX_REQUEST, ti_email, DEBUG, EMAIL_DEBUG
from a1hub.utils import env_mail, save_task_user_id

class RoboDoc(View):
    @verify_user(tool='RoboDoc')
    def get(self, request):

        if request.session.get('user_info')['RoboDoc'] <= 2:
            doc = True
        else:
            doc = False
        block_robodoc = block_robodoc_verify()
        if block_robodoc:
            env_mail([ti_email if not DEBUG else EMAIL_DEBUG], f"Usuário {request.session.get('user_info')['username']} Não concesegue acessar o ROBODOC", F"ROBODOC ESTÁ NO MODO:{'BLOQUEIO' if BLOCK_ROBODOC else 'LIBERADO'} ")
        projects = [(i.projeto_cod, i.projeto_nome, {j.num: j.desc for j in TbTipoItem.objects.filter(id_projeto=i)}) for i in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/robodoc.html', {'doc': doc, 'projects': projects, 'block_robodoc': block_robodoc})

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
            task = task_check_files.delay(user_info, False, tipo_item=tipo_item, projeto=projeto, path=path)
            save_task_user_id(task)
        else:
            #rb = A1FerRobodoc(user_info, False, tipo_item=tipo_item, projeto=projeto, path=path)
            #task = rb.upload_files(user_info, 'False')
            task = task_upload_files.delay(user_info, observation, tipo_item=tipo_item, projeto=projeto, path=path)
            save_task_user_id(task)
        request.session['task_id'] = task.task_id
        return JsonResponse({'task_id': task.task_id})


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
            #task = A1FerListDoc(num_os, tipo, path, ambiente, user, 'gera', login)
            #task.gera_ld()
            task = task_gera_ld.delay(num_os, tipo, path, ambiente, user, 'gera', login)
            save_task_user_id(task)
        elif button == 'upload_letra':
            task = task_upload_lds.delay(num_os, tipo, path, ambiente, user, 'rev', login)
            save_task_user_id(task)
        elif button == 'upload_new':
            #task = A1FerListDoc(num_os, tipo, path, ambiente, user, 'gera', login)
            #task.upload_lds()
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
    def get(self, request):  # Realiza upload do template submetido ao dropzone
        list_tipo = list(dict.fromkeys([(tipo.desc, tipo.num) for tipo in cons_tipos()]))[::-1]
        list_proj = list(dict.fromkeys([(proj.projeto_nome, proj.projeto_cod) for proj in cons_proj()]))
        con = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_materials;USER=sea;PASSWORD=IS5utac7o5mDQrfZWyOg")
        cursor = con.cursor()
        cursor.execute("""SELECT tb_os_num_os FROM db_intranet.tb_os WHERE tb_os_status LIKE '%Ativo' AND tb_os_id_cliente != 'NULL' 
                          AND tb_os_trab_concluido = 'n' AND tb_os_num_os NOT LIKE '%-%' AND tb_os_exibir = 'sim' AND tb_os_unid_neg = '2'""")
        list_os = list(dict.fromkeys([str(os[0]) for os in cursor.fetchall()]))
        list_disc = list(dict.fromkeys([disc.disciplina_pt for disc in cons_disc()]))

        dict_values = {'projetos': list_proj, 'tipo': sorted(list_tipo), 'os': list_os, 'disc': list_disc, 'err': 0,
                       'task_id': None}
        if request.session.get('context'):
            del request.session['context']
        return render(request, 'documentacao/GerenciarTemplates.html', dict_values)

    @verify_user(tool='A1Templates')
    def post(self, request):  # Realiza upload do template submetido ao dropzone
        list_tipo = list(dict.fromkeys([(tipo.desc, tipo.num) for tipo in cons_tipos()][0:-1]))
        list_proj = list(dict.fromkeys([(proj.projeto_nome, proj.projeto_cod) for proj in cons_proj()][0:-1]))
        con = connect(
            "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")
        cursor = con.cursor()
        cursor.execute("""SELECT tb_os_num_os FROM db_intranet.tb_os WHERE tb_os_status LIKE '%Ativo' AND tb_os_id_cliente != 'NULL' 
                          AND tb_os_trab_concluido = 'n' AND tb_os_num_os NOT LIKE '%-%' AND tb_os_exibir = 'sim' AND tb_os_unid_neg = '2'""")
        list_os = list(dict.fromkeys([str(os[0]) for os in cursor.fetchall()]))
        list_disc = list(dict.fromkeys([disc.disciplina_pt for disc in cons_disc()]))
        dict_values = {'projetos': list_proj, 'tipo': sorted(list_tipo)[2:], 'os': list_os, 'disc': list_disc, 'err': 0,
                       'task_id': None}
        path = upload([file for key, file in request.FILES.items()])
        ambiente = request.POST.get('projetos')
        disciplina = request.POST.get('disc')
        tipo_item = request.POST.get('tipo')
        num_os = request.POST.get('os')
        nome = request.POST.get('nome')
        # nome = ospath.basename(path).replace('.'+ospath.basename(path).split('.')[-1],'') #Nome do arquivo
        user = request.session.get('user_info')['name']
        ## Chama a tarefa que cria o template
        imagem, id_temp, template_type = cria_template(ambiente, num_os, path, nome, user, tipo_item, disciplina)
        temp_path = imagem.replace('\\', '/').split('weba1')[1]
        request.session['context'] = {'image': temp_path, 'ambiente': ambiente, 'disciplina': disciplina,
                                      'tipo_it': tipo_item, 'proj_os': num_os, 'id': id_temp, 'nome_doc': nome,
                                      'values': dict_values, 'type': template_type}
        return JsonResponse({'status': 'done'})


class CadTemplates(View):
    @verify_user(tool='A1Templates')
    def get(self, request):
        template = request.session.get('context')['image']
        tipo_item = request.session.get('context')['tipo_it']
        cod_green = request.session.get('context')['nome_doc']
        try:
            atributos = get_campos(cod_green, tipo_item) # FUNÇÃO ESTÁ DANDO BASTANTE ERRO, NECESSÁRIO AJUSTAR ISSO, PARECE QUE NÃO ESTÁ ENCAIXANDO A COBINAÇÃO ENTRE O NOME DO DOCUMENTO NO GRENDOCS E O NUMERO DO TIPO DO ITEM QUE ELE ESTÁ FAZENDO A REQUISIÇÃO.
        except Exception as ex:
            msg_err = f'Erro de código não encontrado no greendocs! {ex}'
            request.session.get('context')['values']['err'] = msg_err
            return render(request, 'documentacao/a1templates_up.html', context=request.session.get('context')['values'])
        atributos.append('Id_Template')
        atributos.append('Numero_Revisao')
        if request.session.get('context')['type'] == 'plan':
            dict_values = {'dict_plan': excel_to_dict(template), 'campos': atributos, 'err': 0}
            return render(request, 'documentacao/a1templates_plan.html', dict_values)
        else:
            dict_values = {'image': template, 'campos': atributos, 'err': 0}
            return render(request, 'documentacao/a1templates.html', dict_values)

    @verify_user(tool='A1Templates')
    def post(self, request):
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
        if cortes:  # Cadastra os cortes
            cad_crops(TbTemplates.objects.filter(id=id_template)[0], cortes['dict_cords'])
            return JsonResponse('Cortes enviados e cadastrados!')
        return render(request, 'documentacao/a1templates_up.html', dict_values)


class UpTemplateEnv(View):
    @verify_user(tool='A1Templates')
    def post(self, request):
        if request.POST.get('dict_coord'):
            cortes = loads(request.POST.get('dict_coord'))
            if cortes:  # Cadastra os cortes
                id_template = request.session.get('context')['id']
                cad_crops(TbTemplates.objects.filter(id=id_template)[0], cortes['dict_cords'])
                return HttpResponse('Cortes enviados e cadastrados!')
        elif request.POST.get('dict_plans'):
            cortes = loads(request.POST.get('dict_plans'))
            if cortes:  # Cadastra os cortes
                id_template = request.session.get('context')['id']
                cad_plans(TbTemplates.objects.filter(id=id_template)[0], cortes['dict_plan'])
                return HttpResponse('Cortes enviados e cadastrados!')


class TelaControleDisciplina(View):

    def get(self, request):
        RegistrosDisc = TbDisciplina.objects.all()
        RegistrosDisc = [(disc.id,disc.disciplina_pt, disc.disciplina_en, disc.aprovador) for disc in RegistrosDisc]
        return render(request, 'documentacao/tela_controle_disciplina.html', context={'RegistrosDisc':RegistrosDisc})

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
        RegistrosOsTipoItem = [(os.tb_os_listdoc_num_os, os.tb_os_listdoc_activate, os.tb_os_email_envio) for os in RegistrosOsTipoItem]
        ListOs = [os.tb_so_num for os in TbServiceOrder.objects.filter(tb_so_type='OS')]
        return render(request, 'documentacao/tela_controle_os_list_doc.html', context={'RegistrosOsTipoItem': RegistrosOsTipoItem, 'ListOs': ListOs})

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
        registrostipoitem = [(proj.id, proj.desc, proj.num, proj.id_projeto.projeto_nome) for proj in TbTipoItem.objects.all()]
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
        RegistrosProject = [(proj.id, proj.projeto_nome, proj.projeto_cod, proj.status, proj.tipo_pesquisa) for proj in RegistrosProject]
        return render(request, 'documentacao/tela_controle_projetos.html', context={'RegistrosProjeto': RegistrosProject})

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
            Proj = TbProjects(projeto_nome=nome_projeto, projeto_cod=codigo_proj, status=status, tipo_pesquisa=tipo_pesquisa)
        Proj.save()
        return JsonResponse({'data': 'Dados cadastrados com sucesso!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = TbProjects.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})

class IdGreendocs(View):

    def get(self, request):
        registrostipoitem = [(green.tb_idgreen_id, green.tb_idgreen_id_projeto.projeto_nome, green.tb_idgreen_nome_campo, green.tb_idgreen_number_id) for green in TbIdGreendocs.objects.filter(tb_idgreen_id_projeto__status='ATIVO')]
        projeto = [(proj.id, proj.projeto_nome) for proj in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/tela_controle_idgreendocs.html', context={'RegistrosProjeto': registrostipoitem, 'Projeto': projeto})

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
            GreenId = TbIdGreendocs(tb_idgreen_id_projeto=Proj_select, tb_idgreen_nome_campo=nome_campo, tb_idgreen_number_id=id_green)
        GreenId.save()
        return JsonResponse({'data': 'Dados cadastrados com sucesso!'})

    def delete(self, request):
        id_reg = str(request.body).split('&')[0].split('=')[1]
        obj = TbIdGreendocs.objects.get(pk=id_reg)
        obj.delete()
        return JsonResponse({'data': 'Dado deletado com sucesso!'})


class OsProjeto(View):

    def get(self, request):
        list_os_project = [(osp.tb_osp_id, osp.tb_osp_id_projeto.projeto_nome, TbServiceOrder.objects.get(pk=osp.tb_osp_id_service_order).tb_so_num, osp.tb_osp_status, osp.tb_osp_status_validador) for osp in DocumentacaoTbosprojects.objects.all()]
        list_os_ativa = [(os.pk, os.tb_so_num) for os in TbServiceOrder.objects.filter(tb_so_status='Proposta Ativa', tb_so_type='OS')]
        projeto = [(proj.id, proj.projeto_nome) for proj in TbProjects.objects.filter(status='ATIVO')]
        return render(request, 'documentacao/tela_controle_os_projeto.html', context={'OsListaAtiva': list_os_ativa, 'Projeto': projeto, 'OSProject': list_os_project})

    def post(self, request):
        id_reg = request.POST['id']
        proj_id = request.POST['proj_id']
        service_order_id = request.POST['service_order_id']
        status_os = request.POST['status_os']
        status_valid = request.POST['status_valid']
        if (not status_os or not status_valid) or (not str(proj_id).isnumeric()) or (not str(service_order_id).isnumeric()):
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

