# Importações do Django
from django.http import HttpResponse, JsonResponse, Http404
from django.shortcuts import render
from django.views import View
from pathlib import Path
# Importações de bibliotecas back-end
from datetime import datetime, timedelta
from json import loads, dumps
from celery.result import AsyncResult
from celery import current_app
import json
from .models import *
from intranet.models import *
from a1hist.defines import dir_path_htdocs
from weba1.settings import *
from geral.tasks import *
from .task_test import *
from geral.aniv import main, update_table_aniv_schedule
from weba1.settings import EMAIL_DEBUG
import mimetypes
from urllib.parse import unquote
# Importações de classes e objetos prórpios
from .a1_hub import task_wl_dash_p, task_consulta_dados
from .class_a1hub.class_work import Workload
from weba1.utils import verify_user, upload
from weba1.tasks import dump_db, backup_db
from .utils import *
from .glpi import send_reports_per_unit_to_managers
import qrcode
from django.http import FileResponse
import random
import subprocess
from django.db.models import Q


DIR_TEMP_QR = r'C:\A1Fer\htdocs\Temp\Qrcode'

class A1HubWorkload(View):
    @verify_user(tool='A1HubWorkload')
    def get(self, requests):
        user_info = requests.session['user_info']  # Recebe todas as informações do usuário em um dicionário
        dt, dados, list_os_gestor, rel_uid, rel_sub, id_gestores = task_consulta_dados()
        id_cg = rel_uid[user_info['initials']]  # Recebe o ID do usuário em questão
        if id_cg in id_gestores.keys():
            colabs = {'col': [(row["Colaborador"], row["Data_Fim"], row["Horas Contrato"]) if row["Data_Fim"]
                              else (row["Colaborador"], 'Fim de Contrato Indefinido', row["Horas Contrato"])
                              for i, row in dados[id_cg].iterrows()]}  # Lista de colaboradores daquele gestor
            id_colabs = {k: v for x in rel_sub for k, v in x.items()}
            lanc = Workload.consulta_horas()  # Faz a primeira consulta para o mês presente por padrão
            # Dicionário de todos os worloads lançados para aqueles colaboradores dentro de três loops for, aceite.
            dict_wl_lanc = {'workload': {
                wl[2]: {f'w{wk[7]}_{wk[2]}': [[os[1], os[4]] for os in lanc if wk[2] == os[2] and wk[3] == os[3]]
                        for wk in lanc if wl[2] == wk[2]} for wl in lanc if wl[2] in [l[0] for l in id_colabs[id_cg]]}}

            nw = datetime.now()  # Momento atual para apurar a data do dia do acesso
            if not (requests.session.get('context')):  # Se não houver registro da semana inicial
                week_init = {'wk': int(datetime.date(nw).strftime("%V"))}
                ano = nw.year
                requests.session['context'] = {'week_ini': week_init, 'ano_ini': ano}
            else:  # Caso haja
                ano = requests.session.get('context')['ano_ini']
                week_init = requests.session.get('context')['week_ini']  # Recebe a semana inicial gravada na sessão

            # Cria lista dos próximos sete domingos
            doming = datetime.strptime(f"{ano}-W{week_init['wk']}-1", "%Y-W%W-%w")
            domings = {'dom': [datetime.strftime(doming + timedelta(d), '%d/%m/%Y') for d in [0, 7, 14, 21]]}
            dt = {'pessoas': colabs['col'], 'list_os': list_os_gestor['gestores_os'], 'ids': id_colabs[id_cg],
                  'workload': dumps(dict_wl_lanc['workload']), 'ini_wk': week_init['wk'], 'domingos': domings['dom']}

            return render(requests, 'a1hub/a1hub_workload.html', dt)
        return render(requests, 'erros/error.html')


class A1HubWorkloadWL(View):
    @verify_user(tool='A1HubWorkloadWL')
    def post(self, requests):
        if requests.POST.getlist('limpar'):  # Se na lista do post temos o atribulo 'limpar', continua
            dados = loads(requests.POST.get('limpar'))['remover']  # Recebe os dados
            if not (requests.session.get('context')):  # Se não houver registro da semana inicial
                week_init = {'wk': int(datetime.date(datetime.now()).strftime("%V"))}
                requests.session['context'] = {'week_ini': week_init, 'ano_ini': datetime.now().year}
            else:  # Caso haja
                # Recebe a semana inicial gravada na sessão
                week_init = requests.session.get('context')['week_ini']['wk']
                ano_init = requests.session.get('context')['ano_ini']  # Recebe o ano da semana inicial

            Workload.limpa_horas(dados, week_init, ano_init)  # Limpa os dados enviados do banco de dados

        elif requests.POST.getlist('init'):
            dts = requests.POST.getlist('init')[0].split('-')
            sel_data = datetime.date(datetime(int(dts[0]), int(dts[1]), int(dts[2])))
            week_sel = {'wk': int(sel_data.strftime("%V"))}
            # Grava na sessão a semana inicial selecionada
            requests.session['context'] = {'week_ini': week_sel, 'ano_ini': sel_data.year}

        elif requests.POST.get('dict_wl'):
            dados = loads(requests.POST.get('dict_wl'))['id_cg']  # decodifica o json recebido em dict_wl
            Workload.insere_horas(dados[3], dados[0], dados[2], datetime.now().year,
                                  dados[1])  # Cadastra no banco de workloads

        return render(requests, 'a1hub/a1hub_workload.html')


class A1HubDash(View):
    @verify_user(tool='A1HubDash')
    def get(self, requests):
        user_info = requests.session['user_info']
        dt, dados, list_os_gestor, rel_uid, rel_sub, id_gestores = task_consulta_dados()
        id_pess = rel_uid[user_info['initials']]  # recebe o id da tb cadastro geral com o numero de ID do LDAP
        if id_pess in id_gestores.keys():  # Se o usuário que acessou é gestor
            u = {'t': [1, id_pess, id_gestores[id_pess]]}  # Dicionário de controle
            id_gestor = id_pess
        else:
            u = {'t': [0, id_pess]}  # Dicionário de controle
            for id_gestor in [[[k for p in sb if id_pess in p] for k, sb in sbs.items()] for sbs in rel_sub]:
                if id_gestor[0]: id_gestor = id_gestor[0][0]; break

        week = int(datetime.date(datetime.now()).strftime("%V"))  # Semana atual
        dict_dash = task_wl_dash_p(id_gestor, dt, week)
        contexto = {'serie': dict_dash['series'], 'pessoas': dict_dash['pess'], 'all_os': dict_dash['os_trab'],
                    'wl': dict_dash['s_wl'], 'wl_p': dict_dash['p_wl'], 'wl_os': dict_dash['wl_os'],
                    'rel_nome': dict_dash['dict_nomes'], 'usr': u['t']}

        return render(requests, 'a1hub/a1hub_dash.html', context=contexto)

    @verify_user(tool='A1HubDash')
    def post(self, requests):
        user_info = requests.session['user_info']
        dt, dados, list_os_gestor, rel_uid, rel_sub, id_gestores = task_consulta_dados()
        id_pess = rel_uid[user_info['initials']]  # recebe o id da tb cadastro geral com o numero de ID do LDAP
        if id_pess in id_gestores.keys():  # Se o usuário que acessou é gestor
            u = {'t': [1, id_pess, id_gestores[id_pess]]}  # Dicionário de controle
            id_gestor = id_pess
        else:
            u = {'t': [0, id_pess]}  # Dicionário de controle
            for id_gestor in [[[k for p in sb if id_pess in p] for k, sb in sbs.items()] for sbs in rel_sub]:
                if id_gestor[0]: id_gestor = id_gestor[0][0]; break

        dia_inicial = requests.POST.get('dia_inicial')
        dia_final = requests.POST.get('dia_final')
        dt, dados, list_os_gestor, rel_uid, rel_sub, id_ge = task_consulta_dados(dia_inicial, dia_final)

        week = int(datetime.date(datetime.now()).strftime("%V"))  # Semana atual
        dict_dash = task_wl_dash_p(id_gestor, dt, week)

        return render(requests, 'a1hub/a1hub_dash.html',
                      context={'serie': dict_dash['series'], 'pessoas': dict_dash['pess'],
                               'all_os': dict_dash['os_trab'], 'wl': dict_dash['s_wl'],
                               'wl_p': dict_dash['p_wl'], 'wl_os': dict_dash['wl_os'],
                               'rel_nome': dict_dash['dict_nomes'], 'usr': u['t']})


class A1HubPowerbi(View):
    @verify_user('A1HubPowerbi')
    def get(self, requests):
        return render(requests, 'a1hub/a1hub_powerbi.html')


class A1HubControleAcessoUsuarios(View):
    @verify_user('A1HubControleUsuarios')
    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'UsuarioSelecionado' in request.POST:
                # Pega o valor do Usuário Selecionado no POST e passa o valor para o formato str.
                user_filtered = json.loads(request.POST.get('UsuarioSelecionado'))
                tool_access = TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id=user_filtered)
                dict_id_tool_name = {user_filtered: {
                    objs.tb_to_ac_id_tool.tb_tool_id: [objs.tb_to_ac_id_tool.tb_tool_name,
                                                       objs.tb_to_ac_id_acc.tb_acc_name] for objs in tool_access}}
                return HttpResponse(json.dumps(dict_id_tool_name), content_type="application/json")

    @verify_user('A1HubControleUsuarios')
    def get(self, requests):
        users = TbPerson.objects.filter(tb_per_status=True).order_by('tb_per_name')
        tools = TbTool.objects.all().order_by('tb_tool_name')
        level = TbAccess.objects.order_by('tb_acc_name')
        discipline = TbDiscipline.objects.order_by('tb_disc_name')
        full_dict_disc = {
            ObjDiscipline.tb_disc_name: [[ObjToolDisc.tb_td_id_tool.tb_tool_id, ObjToolDisc.tb_td_id_tool.tb_tool_name]
                                         for ObjToolDisc in TbToolDisc.objects.filter(tb_td_id_disc=ObjDiscipline)]
            for ObjDiscipline in TbDiscipline.objects.all()}

        context = {'Users': users, 'Tools': tools, 'Access': level, 'Disc': discipline, 'ToolDisc': full_dict_disc}
        return render(requests, 'a1hub/a1hub_controle_usuarios.html', context=context)


class A1HubCadUsr(View):
    """
    Tela para cadastro de permissões para usuários
    """

    @verify_user('A1HubCadUsr')
    def get(self, requests):
        return render(requests, 'a1hub/a1hub_powerbi.html')


class A1HubAlterarControleAcesso(View):
    @verify_user('A1HubControleUsuarios')
    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'DictAlterarAcesso' in request.POST:
                user_tool_access = json.loads(request.POST.get('DictAlterarAcesso'))
                all_id_user = [int(user) for user in user_tool_access['IDUsuario']]
                id_level = [int(level) for level in user_tool_access['NivelAcesso']]
                list_tool_name = []

                for item_user in all_id_user:
                    user_ldap = TbPerson.objects.get(tb_per_id=item_user).tb_per_id_ldap
                    for tool in user_tool_access['IDFerramenta']:
                        tool_name = TbTool.objects.get(tb_tool_id=tool).tb_tool_name
                        list_tool_name.append(tool_name)
                    for item_level in id_level:
                        cad_level = item_level
                        cadastra_tool_access = cad_tool_access([user_ldap], list_tool_name, cad_level)
                        atualiza_tool_access = update_tool_access([user_ldap], list_tool_name, cad_level)

                return JsonResponse({"CadastraTool": cadastra_tool_access, "AtualizaTool": atualiza_tool_access})


class A1HubRemoveControleAcesso(View):
    @verify_user('A1HubControleUsuarios')
    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'DictRemoveAcesso' in request.POST:
                user_tool_access = json.loads(request.POST.get('DictRemoveAcesso'))
                id_tool = user_tool_access['IDtool']
                id_user = user_tool_access['IDUser']
                id_user_access = TbToolAccess.objects.filter(tb_to_ac_id_per=id_user, tb_to_ac_id_tool=id_tool)
                if id_user_access.exists():
                    id_user_access[0].delete()

                return JsonResponse({"UserAccess": id_user})


class A1HubTodosUsuariosNaFerramenta(View):
    @verify_user('A1HubControleUsuarios')
    def post(self, request):
        is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest'
        if is_ajax:
            if 'IDToolSelect' in request.POST:
                # Pega o valor da tool Selecionada no POST e passa o valor para o formato str.
                tool_filtered = json.loads(request.POST.get('IDToolSelect'))
                tool_access = TbToolAccess.objects.filter(tb_to_ac_id_tool__tb_tool_id=tool_filtered)
                list_user_acess = {tool_filtered: [(objs.tb_to_ac_id_per.tb_per_name,
                                                    objs.tb_to_ac_id_per.tb_per_id,
                                                    objs.tb_to_ac_id_acc.tb_acc_name)
                                                   for objs in tool_access]}

                return JsonResponse({"ToolUserAcess": list_user_acess})


class A1HubRemoveTodosAcessos(View):
    @verify_user('A1HubControleUsuarios')
    def post(self, request):
        if request.is_ajax():
            if 'DictRemoveAllAcessTool' in request.POST:
                # Pega o valor da tool Selecionada no POST e passa o valor para o formato str.
                tool_filtered = json.loads(request.POST.get('DictRemoveAllAcessTool'))
                id_tool = tool_filtered['IDtool']
                id_user = tool_filtered['IDUser']

                for item in id_user:
                    id_user_access = TbToolAccess.objects.filter(tb_to_ac_id_per=item, tb_to_ac_id_tool=id_tool[0])
                    if id_user_access.exists():
                        id_user_access[0].delete()
                result = []
                return JsonResponse({"UserAccess": result})


class A1QrCode(View):

    def get(self, request):

        return render(request, 'a1hub/a1geradorqr.html')

    @verify_user('A1QRCode')
    def post(self, request):

        nome = request.POST.get('nome_qr', None)# Nomeia o qrcode
        url = request.POST.get('link', None)# Coleta a url
        img = qrcode.make(url)# Cria o qrcode
        dir_img = ospath.join(dir_path_htdocs, 'qrcodes', f'{nome}.png') #caminho para salvar a imagem
        img.save(dir_img)

        response = FileResponse(open(dir_img, 'rb'), content_type='application/zip')# realiza o dowloand da imagem

        return response


class GerenciamentoTasks(View):
    def get(self, request):
        celery = CELERY_BEAT_SCHEDULE
        context = dict_gerenciamento_task_celery(celery)
        context['email_user'] = request.session['user_info']['username'] + '@a1.com.br'
        context['date_now'] = datetime.now().strftime('%Y-%m-%d')
        return render(request, 'a1hub/a1gerenciamento_tasks.html', context=context)

    def post(self, request):
        # Recebe o dicionário com a task selecionada
        name_task = json.loads(request.POST.get('Tarefa'))

        if name_task[0] == 'aniversario_rh':
            # Abre o arquivo no modo leitura e escrita (r+)
            with open(r"C:\A1fer\htdocs\rhdevel\data_db.txt", 'r+') as fp:
                # Le e armazena rodas as linhas como uma lista
                lines = fp.readlines()

                # Move o ponteiro do arquivo para o início do arquivo
                fp.seek(0)

                # Trunca o arquivo
                fp.truncate()

                # Reescreve todas as linhas exceto a última
                fp.writelines(lines[:-1])

            # Chama a função de aniversariantes
            debug = False if name_task[1]['checkbox'] else True
            data_set = name_task[1]['date_aniv']
            email = request.session['user_info']['username'] + '@a1.com.br'
            task = main.delay(data_set, debug, email)
            # task = main(data_set, debug, email)
            save_task_user_id(task)

        elif name_task[0] == 'logs_vpn':
            # Pega o valor da chave dias e converte para inteiro
            dias = int(name_task[1]['days'])

            # Chama a função de registro de Logs do pf-sense conforme o parâmetro
            # task = busca_api(dias)
            task = busca_api.delay(dias)
            save_task_user_id(task)

        elif name_task[0] == 'cg_to_per':
            # Chama a função de tb_cadastro_geral (db_intranet) para tb_person (db_a1hub)
            task = intranet_to_hub_cg.delay()
            # task = intranet_to_hub_cg()
            save_task_user_id(task)

        elif name_task[0] == 'os_to_so':
            # Chama a função de tb_os (db_intranet) para tb_service_order (db_a1hub)
            task = intranet_to_hub_os.delay()
            save_task_user_id(task)

        elif name_task[0] == 'backup_dbs':
            task = backup_db.delay(True)
            save_task_user_id(task)

        elif name_task[0] == 'dash_glpi':
            # Chama a função de aniversariantes
            debug = False if name_task[1]['checkbox'] else True
            # task = send_reports_per_unit_to_managers(debug)
            task = send_reports_per_unit_to_managers.delay(debug)
            save_task_user_id(task)

        elif name_task[0] == 'aniversario_sche':
            task = update_table_aniv_schedule.delay()
            save_task_user_id(task)
        else:
            max_size = int(name_task[1]['size']) # Pega o valor da chave size/tamanho e converte para inteiro
            max_days = int(name_task[1]['days']) # Pega o valor da chave dias e converte para inteiro

            # Chama a função de limpara a pasta temporária conforme os parâmetros
            task = clear_temp.delay(max_size, max_days)
            save_task_user_id(task)

        return JsonResponse({'id_task': task.task_id})


class TaskHitoric(View):
    def post(self, request):
        try:
            # Verifica o controle de filtro de tasks no front
            filter_tasks = request.POST.get('filter_tasks')
            user_info_id = request.session['user_info']['id_user']
            id_person = [user_info_id]
            tool_access = [j.tb_task_tool_r_id_task_name for j in TbTaskToolRelated.objects.filter(tb_task_tool_r_id_tool__in=[i.tb_to_ac_id_tool
                           for i in TbToolAccess.objects.filter(tb_to_ac_id_per__tb_per_id=request.session['user_info']['id_user'])])]

            # Caso o controle seja alterado para todos, busca todas as persons
            if not 'Minhas tasks' in filter_tasks:
                id_person = list(set(i.tb_hist_task_id_person for i in TbHistoricTask.objects.all().order_by('-tb_hist_task_id')))

            # Cria lista de histórico vazia e buscas as primeiras 15 tasks
            historic = []
            list_tasks = (
                TbHistoricTask.objects.filter(tb_hist_task_id_person__in=id_person)
                .order_by('-tb_hist_task_id')[:15]
            )

            # Itera sobre as tasks e armazena na lista historic
            for i in list_tasks:
                # Busca as informações auxiliares da task
                task_result = TaskResult.objects.filter(task_id=i.tb_hist_task_id_task, task_name__in=[i.tb_task_name_desc for i in tool_access]).first()

                if task_result is not None:

                    # Busca o nome da pessoa que solicitou a task
                    person_name = (TbPerson.objects.filter(tb_per_id=i.tb_hist_task_id_person).first().tb_per_id_ldap.replace('.', ' ')
                                   if user_info_id != i.tb_hist_task_id_person else 'Você')

                    # Busca tipos de arquivo compativel para downloada
                    type_file = any(ext in task_result.result for ext in ['.zip', '.xlsx', '.pdf', '.txt'])

                    # Adiciona as informações úteis a lista
                    historic.append(
                        (
                            TbTaskName.objects.filter(tb_task_name_desc=task_result.task_name).first().tb_task_name_desc_fantasy,
                            converter_time_task_user(task_result.date_created.strftime("%Y-%m-%d %H:%M:%S.%f")),
                            task_result.status,
                            task_result.result,
                            type_file,
                            task_result.task_id,
                            person_name,
                        )
                    )

            return JsonResponse({'data': historic})

        except Exception as e:
            return JsonResponse({'data': f"Erro: {str(e)}"})

    def get(self, request):
        try:
            # Verifica o controle de filtro de tasks no front
            filter_tasks = request.POST.get('filter_tasks')
            filter_tasks = filter_tasks if filter_tasks else 'Minhas tasks'
            id_person = request.session['user_info']['id_user']

            # Caso o controle seja alterado para todos, busca todas as persons
            if not 'Minhas tasks' in filter_tasks:
                id_person = TbHistoricTask.objects.all().order_by('-tb_hist_task_id').first().tb_hist_task_id_person

            # Verifica se existe histórico de tasks
            if len(TbHistoricTask.objects.filter(tb_hist_task_id_person=id_person)) > 0:
                try:
                    last_result = (TaskResult.objects.get(
                        task_id=TbHistoricTask.objects.filter(tb_hist_task_id_person=id_person).order_by('-tb_hist_task_id')[
                            0].tb_hist_task_id_task).date_created - timedelta(hours=3))

                    return JsonResponse({'last_result': last_result.strftime("%d/%m/%Y %H:%M:%S")})

                # Se a Task não existe na task_result retorna vazio
                except Exception as e:
                    return JsonResponse({'last_result': ''})
            return JsonResponse({'last_result': ''})

        except Exception as e:
            return JsonResponse({'last_result': f"Erro: {str(e)}"})


class TaskHitoricDownload(View):
    def get(self, request, task_id):
        ObjTaks = TaskResult.objects.get(task_id=task_id)
        if ObjTaks.status == "SUCCESS":
            try:
                dir_file = json.loads(ObjTaks.result)
                if isinstance(dir_file, list) or isinstance(dir_file, dict):
                    dir_file = dir_file['info'][0]
                    dir_file = str(dir_file).replace(r'"', '')
                else:
                    dir_file = ObjTaks.result.replace(r'"', '')
            except ValueError as e:
                print(e)
                dir_file = ObjTaks.result.replace(r'"', '')

            # Verifica se o arquivo existe
            if os.path.exists(dir_file):
                # Abre o arquivo de texto e retorna para download
                file_log = open(dir_file, 'rb')
                return FileResponse(file_log, content_type='application/zip')
                # return JsonResponse({'success': caminho_arquivo})

            else:
                return JsonResponse({'error': f"Arquivo - ({dir_file}) - Não encontrado!"})


class A1HubManageLogsFirewall(View):
    def get(self, request):
        # Caminho para logs blocked VPN
        path_firewall = 'C:\\A1fer\\htdocs\\firewall'
        arquivos = os.listdir(path_firewall)
        return render(request, 'a1hub/a1hub_statistics_firewall.html', context={'ArquivosLog': arquivos})

    def post(self, request):
        file = upload(request.FILES.get('fileTXT'))
        task = register_logs_blocked_in_firewall(file)
        return JsonResponse(task)


class A1HubManageLogsFirewallDownload(View):
    def get(self, request, name_file):
        # Caminho completo do arquivo de texto
        caminho_arquivo = "C:\\A1fer\\htdocs\\firewall\\" + name_file

        # Verifica se o arquivo existe
        if os.path.exists(caminho_arquivo):
            # Abre o arquivo de texto e retorna para download
            file_log = open(caminho_arquivo, 'rb')
            return FileResponse(file_log, content_type='application/zip')

        else:
            return JsonResponse({'error': f"Arquivo - ({name_file}) - Não encontrado!"})


class A1HubNameTasks(View):
    def get(self, requests):
        tasks = TbTaskName.objects.all().order_by('tb_task_name_desc')
        tasks_result = sorted(list(set(i.task_name for i in TaskResult.objects.all() if i.task_name is not None)))
        tools = TbTool.objects.all().order_by('tb_tool_name')
        context = {'TaskResult': tasks_result, 'Tasks': tasks, 'Tools': tools}
        # O Código comentado abaixo apenas cadastra novas tasks
        # for i in tasks_result:
        #     name_task = TbTaskName.objects.filter(tb_task_name_desc=i)
        #     if not name_task.exists():
        #         name_task = TbTaskName(tb_task_name_desc=i,tb_task_name_desc_fantasy='Atualizar')
        #         name_task.save()
        return render(requests, 'a1hub/a1name_tasks.html', context=context)

    def post(self, request):
        dict_request = json.loads(request.POST.get('dict_select'))
        if dict_request['select'] == 'tool':
            filter_tool_task = TbTaskToolRelated.objects.filter(tb_task_tool_r_id_tool=dict_request['id_element'])
        elif dict_request['select'] == 'exclude':
            filter_tool_task = [i for i in TbTaskName.objects.all()
                                if not TbTaskToolRelated.objects.filter(tb_task_tool_r_id_task_name=i).exists()]
        else:
            filter_tool_task = TbTaskToolRelated.objects.filter(tb_task_tool_r_id_task_name=dict_request['id_element'])

        dict_response = []

        for i in filter_tool_task:
            if dict_request['select'] == 'exclude':
                dict_response.append({
                    'tool_id': 0,
                    'tool_name': i.tb_task_name_desc,
                    'task_id': i.pk,
                    'task_name': i.tb_task_name_desc_fantasy})
            else:
                dict_response.append({
                    'tool_id': i.tb_task_tool_r_id_tool.pk,
                    'tool_name': i.tb_task_tool_r_id_tool.tb_tool_name,
                    'task_id': i.tb_task_tool_r_id_task_name.pk,
                    'task_name': i.tb_task_tool_r_id_task_name.tb_task_name_desc_fantasy})

        return JsonResponse({'response': dict_response})


class A1HubInsertOrUpdateNameTasks(View):
    def get(self, request):
        dict_request = json.loads(request.GET.get('dict_task'))
        dict_message = {}
        try:
            tb_task = TbTaskName.objects.filter(tb_task_name_desc=dict_request['name_task'])

            # Verifica se o bloco existe
            if tb_task.exists():
                tb_task = tb_task[0]
                tb_task.tb_task_name_desc = dict_request['name_task']
                tb_task.tb_task_name_desc_fantasy = dict_request['name_task_fantasy']
                tb_task.save()

                dict_message['success'] = f"Ferramenta ({dict_request['name_task']}) atualizada com sucesso!"

            else:
                tb_task = TbTaskName(tb_task_name_desc=dict_request['name_task'],
                                     tb_task_name_desc_fantasy=dict_request['name_task_fantasy'])
                tb_task.save()

                dict_message['success'] = f"Nova ferramenta adicionada ({dict_request['name_task_fantasy']}')!"

        except Exception as e:
            dict_message['error'] = f"Falha ao criar task. Erro: {str(e)}"

        return JsonResponse({'message': dict_message})

    def post(self, request):
        dict_request = json.loads(request.POST.get('dict_save_task'))
        dict_request = [json.loads(i) for i in dict_request]
        list_message = []
        dict_message = {}
        try:
            for task_name in dict_request:
                tb_task = TbTaskName.objects.get(tb_task_name_id=task_name['id_task'])
                tb_tool = TbTool.objects.get(tb_tool_id=task_name['id_tool'])
                tb_task_related = TbTaskToolRelated.objects.filter(tb_task_tool_r_id_task_name=tb_task,
                                                                   tb_task_tool_r_id_tool=tb_tool)

                # Verifica se o bloco existe
                if tb_task_related.exists():
                    tb_task_related = tb_task_related[0]
                    tb_task_related.tb_task_tool_r_id_task_name = tb_task
                    tb_task_related.tb_task_tool_r_id_tool = tb_tool
                    tb_task_related.save()

                    list_message.append(f"Acesso a aplicação ({tb_tool.tb_tool_name}) atualizado para ({tb_task.tb_task_name_desc})!")

                else:
                    tb_task_related = TbTaskToolRelated(tb_task_tool_r_id_task_name=tb_task,
                                                        tb_task_tool_r_id_tool=tb_tool)
                    tb_task_related.save()

                    list_message.append(f"Acesso a aplicação ({tb_tool.tb_tool_name}) criado para ({tb_task.tb_task_name_desc})!")

            dict_message['success'] = list_message

        except Exception as e:
            dict_message['error'] = f"Falha ao criar ferramenta. Erro: {str(e)}"

        return JsonResponse({'message': dict_message})

    def delete(self, request):
        # A string fornecida
        string_encoded = request.body.decode('utf-8')

        # Converter a string JSON para um objeto Python
        dict_request = json.loads(string_encoded.replace("\\", "").strip('"'))
        list_message = []
        dict_message = {}
        try:
            tb_task = TbTaskName.objects.get(tb_task_name_id=dict_request['id_task'])
            tb_tool = TbTool.objects.get(tb_tool_id=dict_request['id_tool'])
            tb_task_related = TbTaskToolRelated.objects.filter(tb_task_tool_r_id_task_name=tb_task,
                                                               tb_task_tool_r_id_tool=tb_tool)

            # Verifica se o bloco existe
            if tb_task_related.exists():
                list_message.append(
                    f"Acesso a aplicação ({tb_tool.tb_tool_name}) removido para ({tb_task.tb_task_name_desc})!")
                tb_task_related[0].delete()

            else:
                list_message.append(f"Acesso a aplicação ({tb_tool.tb_tool_name}) não encontrado para ({tb_task.tb_task_name_desc})!")
            dict_message['success'] = list_message

        except Exception as e:
            dict_message['error'] = f"Falha ao criar ferramenta. Erro: {str(e)}"

        return JsonResponse({'message': dict_message})


class DownloadTaskFileView(View):
    def get(self, request, task_id):
        try:
            # Retrieve the task result
            task = TaskResult.objects.get(task_id=task_id)
            file_path = task.result  # The result field where the file path is stored
            file_path = str(file_path).replace('\\\\', '\\').replace('"', '')
            # Check if the result is a valid file path and exists
            if os.path.isfile(file_path):
                # Serve the file as a download
                with open(file_path, 'rb') as f:
                    response = HttpResponse(f.read(), content_type="application/octet-stream")
                    response['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                    return response
            else:
                return Http404("Arquivo não encotrado ou caminho inválido")

        except TaskResult.DoesNotExist:
            return Http404("Tarefa não encontrada.")


class RevokeAnyTaskView(View):
    def get(self, request, task_id):
        try:
            # Initialize the task result using task_id
            task = AsyncResult(task_id)

            # Check if task is in a revocable state
            if task.state in ['PENDING', 'STARTED', 'PROGRESS']:
                current_app.control.revoke(task_id, terminate=True)
                # current_app.control.revoke(task_id, terminate=True)
                TaskResult.objects.filter(task_id=task_id).update(status='REVOKED', result='REVOKED')
                current_app.control.purge()
                return JsonResponse({"status": "success", "message": "Task revoked."})
            else:
                return JsonResponse({"status": "error", "message": f"Task está finalizada, a Task não pode ser cancelada."}, status=400)

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)}, status=500)
