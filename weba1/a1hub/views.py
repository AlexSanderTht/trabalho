# Importações do Django
from django.http import HttpResponse, FileResponse, JsonResponse
from django.shortcuts import render, redirect
from django_celery_results.models import TaskResult
from django.views import View
from django.core.files.storage import FileSystemStorage
# Importações de bibliotecas back-end
from datetime import datetime, timedelta
from json import loads, dumps
from os import path as ospath

# Importações de classes e objetos prórpios
from .a1_hub import task_wl_dash_p, task_consulta_dados
from .class_a1hub.class_work import Workload
from .task_test import go_to_sleep
from .utils import create_path, verify_user
from ldap3 import Server, Connection

from tubulacao.utils.class_tub import Tubulacao

class Test(View):

    def get(self, request):
        user_info = verify_user(request)
        t = Tubulacao(2121)
        t.import_reports(r"\\carvalho\eng\SEA\Reports\OS-2121")
        if user_info:
            return render(request, 'test.html')
        return HttpResponse('Sem permissão para utilizar essa ferramenta')

    def post(self, request):
        user_info = verify_user(request)
        if user_info:
            return JsonResponse({'test': 'abc'})
        return HttpResponse('Sem permissão para utilizar essa ferramenta')

def upload(path):

    """
    Realiza o upload dos arquivos para a pasta temporária.

    Parameters
    ----------
    path: list
        Lista com django files.

    Returns
    -------
    tmp : str
        Caminho da pasta temporária, ou caminho do arquivo se só existir 1.

    """
    if not path:
        return None
    elif type(path) != list:
        path = [path]
    if len(path) == 1:
        is_file = True
    else:
        is_file = False
    # Cria a pasta temporária.
    tmp = create_path()
    fs = FileSystemStorage(location=tmp)
    # Salva os arquivos localmente.
    for file in path:
        fs.save(file.name, file)
        if is_file:
            tmp = ospath.join(tmp, file.name)
    return tmp


def verify_user(requests):
    # (fulano.tal, Fulano de Tal, geral)
    username = requests.session.get('username')
    password = requests.session.get('password')
    if username and password:
        server = Server('ad.a1.ind.br', 3268)
        conn = Connection(server, f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', password)
        if not conn.bind():
            conn.unbind()
            return None
        else:
            # user:a1ferramentas
            conn = Connection(server, 'CN=A1 Ferramentas,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br',
                              'Jo2e5jhnzbgMzKSzN4rw')
            conn.bind()
            # Verifica qual o grupo do usuário.
            for group in ('sea', 'doc', 'geral'):
                if conn.search(
                        search_base='DC=ad,DC=a1,DC=ind,DC=br',
                        search_filter=f'(&(objectClass=user)(cn={username})(memberOf=CN={group},CN=Users,DC=ad,DC=a1,DC=ind,DC=br))',
                        attributes=['cn', 'displayName', 'memberOf']
                ):
                    break
            # Obtém as informações da pessoa.
            conn.search(f'CN={username},CN=Users,DC=ad,DC=a1,DC=ind,DC=br', '(objectClass=*)',
                        attributes=['cn', 'displayName', 'memberOf', 'initials', 'uidNumber'])
            dict_ldap = conn.entries[0].entry_attributes_as_dict
            user_info = (
            username, dict_ldap['displayName'][0], group, dict_ldap['initials'][0], dict_ldap['uidNumber'][0])
            conn.unbind()
            return user_info
    return ''

def bar(requests):
    task = go_to_sleep.delay(5,2)
    requests.session['task_id'] = task.task_id
    return render(requests, 'bar.html', {'task_id': task.task_id})


def render_task(requests):
    #POST com ajax o render não funciona, tem q utilizar window.location.href = '/render_task/' dentro do javascript.
    task_id = requests.session.get('task_id')
    if task_id:
        return render(requests, 'bar.html', {'task_id': task_id})
    return HttpResponse('Nenhuma tarefa na sessão.')


class DownLoad(View):
    def get(self, request):
        # Verifica o usuário
        user_info = verify_user(request)
        if user_info:
            task_id = request.session.get('task_id')
            #Ao final do progresso fornece o arquivo para download.
            file = ospath.normpath(TaskResult.objects.get(task_id=task_id).result).replace('"', '')
            del request.session['task_id']
            if ospath.isfile(file):
                report = open(file, 'rb')
                return FileResponse(report, content_type='application/zip')
            return HttpResponse('Sem arquivos para download.')
        return HttpResponse('Sem permissão para utilizar essa ferramenta.')

# Só acessa elementos com o atributo name.
def home(requests):
    if requests.method == 'POST':
        requests.session['username'] = requests.POST.get('username')
        requests.session['password'] = requests.POST.get('password')
        user_info = verify_user(requests)
        if user_info:
            return redirect('/app')
    else:
        if requests.session.get('username'):
            del requests.session['username']
        if requests.session.get('password'):
            del requests.session['password']
    return render(requests, 'login.html')


def app(requests):
    user_info = verify_user(requests)
    if user_info:
        return render(requests, 'index.html')
    return HttpResponse('Sem permissão para utilizar essa ferramenta')


def manual(requests):
    user_info = verify_user(requests)
    if user_info:
        file = ospath.join(ospath.dirname(ospath.dirname(ospath.abspath(__file__))), 'static',
                            'A1-001-MUT-004 Manual A1 Ferramentas.pdf')
        return FileResponse(open(file, 'rb'), content_type='application/pdf')
    return HttpResponse('Sem permissão para utilizar essa ferramenta ')


class A1HubWorkload(View):
    def get(self, requests):
        user_info = verify_user(requests)
        if user_info[2] in ('sea', 'doc', 'gestores'): #Autoriza por grupo
            dt, dados, list_os_gestor, rel_uid, rel_sub, id_gestores = task_consulta_dados()

            id_cg = rel_uid[user_info[4]]

            if id_cg in id_gestores.keys():
                colabs = {'col': [(row["Colaborador"], row["Data_Fim"], row["Horas Contrato"]) if row["Data_Fim"]
                                  else (row["Colaborador"], 'Fim de Contrato Indefinido', row["Horas Contrato"])
                                  for i, row in dados[id_cg].iterrows()]}  # Lista de colaboradores daquele gestor
                id_colabs = {k: v for x in rel_sub for k, v in x.items()}
                lanc = Workload.consulta_horas()  # Faz a primeira consulta para o mês presente por padrão
                # Dicionário de todos os worloads lançados para aqueles colaboradores dentro de três loops for, aceite.
                dict_wl_lanc = {'workload':{wl[2]:{f'w{wk[7]}_{wk[2]}':[[os[1],os[4]] for os in lanc if wk[2] == os[2] and wk[3] == os[3]]
                                            for wk in lanc if wl[2] == wk[2]} for wl in lanc if wl[2] in [l[0] for l in id_colabs[id_cg]]}}

                nw = datetime.now()
                if not('week_ini' in requests.session.get('context').keys()):  # Se não houver registro da semana inicial
                    week_init = {'wk': int(datetime.date(nw).strftime("%V"))}
                    ano = nw.year
                    requests.session['context'] = {'week_ini': week_init, 'ano_ini': ano}
                else:  # Caso haja
                    ano = requests.session.get('context')['ano_ini']
                    week_init = requests.session.get('context')['week_ini']  # Recebe a semana inicial gravada na sessão

                # Cria lista dos próximos sete domingos
                doming = datetime.strptime(f"{ano}-W{week_init['wk']}-1", "%Y-W%W-%w")
                domings = {'dom': [datetime.strftime(doming+timedelta(d), '%d/%m/%Y') for d in [0, 7, 14, 21]]}

                return render(requests, 'a1hub/a1hub_workload.html', {'pessoas': colabs['col'], 'list_os': list_os_gestor['gestores_os'],
                                                                'ids': id_colabs[id_cg], 'workload': dumps(dict_wl_lanc['workload']),
                                                                'ini_wk': week_init['wk'], 'domingos': domings['dom']})

            else:
                n_gt = 'Sem permissão para utilizar essa ferramenta por não ser Gestor de Projeto! Consulte o Setor de RH'
                return HttpResponse(n_gt)

        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')


class A1HubWorkloadWL(View):
    def post(self, requests):
        user_info = verify_user(requests)
        if user_info[2] in ('sea', 'doc', 'gestores', 'geral'):  # Autoriza por grupo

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
                Workload.insere_horas(dados[3], dados[0], dados[2], datetime.now().year, dados[1])  # Cadastra no banco de workloads

        return render(requests, 'a1hub/a1hub_workload.html')


class A1HubDash(View):
    def get(self, requests):
        user_info = verify_user(requests)
        if user_info[2] in ('sea', 'doc', 'gestores', 'geral'):
            dt, dados, list_os_gestor, rel_uid, rel_sub, id_gestores = task_consulta_dados()
            id_pess = rel_uid[int(user_info[4])]  # recebe o id da tb cadatro geral com o numero de ID do LDAP

            if id_pess:
                if id_pess in id_gestores.keys():  # Se o usuário que acessou é gestor
                    u = {'t': [1, id_pess, id_gestores[id_pess]]}  # Dicionário de controle
                    id_gestor = id_pess
                else:
                    u = {'t': [0, id_pess]}  # Dicionário de controle
                    for id_gestor in [[[k for p in sb if id_pess in p] for k, sb in sbs.items()] for sbs in rel_sub]:
                        if id_gestor[0]: id_gestor = id_gestor[0][0]; break

                if requests.method == 'POST':
                    dia_inicial = requests.POST.get('dia_inicial')
                    dia_final = requests.POST.get('dia_final')
                    dt, dados, list_os_gestor, rel_uid, rel_sub, id_ge = task_consulta_dados(dia_inicial, dia_final)

                week = int(datetime.date(datetime.now()).strftime("%V"))  # Semana atual
                dict_dash = task_wl_dash_p(id_gestor, dt, week)

                return render(requests, 'a1hub/a1hub_dash.html', context={'serie':dict_dash['series'],'pessoas':dict_dash['pess'],
                                                                    'all_os': dict_dash['os_trab'], 'wl': dict_dash['s_wl'],
                                                                    'wl_p': dict_dash['p_wl'], 'wl_os': dict_dash['wl_os'],
                                                                    'rel_nome': dict_dash['dict_nomes'], 'usr': u['t']})
            else:
                n_gt = 'Sem permissão para utilizar essa ferramenta por não ter id cadastrado! Consulte o Setor de RH'
                return HttpResponse(n_gt)

        return HttpResponse(f'Sem permissão para utilizar essa ferramenta pois seu grupo no LDAP é: {user_info[2]}')


class A1HubPowerbi(View):
    def get(self, requests):
        user_info = verify_user(requests)
        if user_info[2] in ('sea', 'doc', 'gestores'):
            return render(requests, 'a1hub/a1hub_powerbi.html')
        return HttpResponse('Sem permissão para utilizar essa ferramenta')
