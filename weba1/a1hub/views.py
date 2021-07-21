# Importações do Django
from django.http import HttpResponse
from django.shortcuts import render
from django.views import View
# Importações de bibliotecas back-end
from datetime import datetime, timedelta
from json import loads, dumps
import json
from .models import TbTool, TbToolAccess, TbPerson, TbAccess

# Importações de classes e objetos prórpios
from .a1_hub import task_wl_dash_p, task_consulta_dados
from .class_a1hub.class_work import Workload
from weba1.utils import verify_user


class A1HubWorkload(View):
    @verify_user(tool='A1HubWorkload')
    def get(self, requests):
        user_info = requests.session['user_info']
        dt, dados, list_os_gestor, rel_uid, rel_sub, id_gestores = task_consulta_dados()
        id_cg = rel_uid[user_info['initials']]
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
        return HttpResponse('Sem permissão para utilizar essa ferramenta por não ser Gestor de Projeto! Consulte o Setor de RH')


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
            Workload.insere_horas(dados[3], dados[0], dados[2], datetime.now().year, dados[1])  # Cadastra no banco de workloads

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

        return render(requests, 'a1hub/a1hub_dash.html', context={'serie':dict_dash['series'],'pessoas':dict_dash['pess'],
                                                                  'all_os': dict_dash['os_trab'], 'wl': dict_dash['s_wl'],
                                                                  'wl_p': dict_dash['p_wl'], 'wl_os': dict_dash['wl_os'],
                                                                  'rel_nome': dict_dash['dict_nomes'], 'usr': u['t']})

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

        return render(requests, 'a1hub/a1hub_dash.html', context={'serie':dict_dash['series'],'pessoas':dict_dash['pess'],
                                                                  'all_os': dict_dash['os_trab'], 'wl': dict_dash['s_wl'],
                                                                  'wl_p': dict_dash['p_wl'], 'wl_os': dict_dash['wl_os'],
                                                                  'rel_nome': dict_dash['dict_nomes'], 'usr': u['t']})


class A1HubPowerbi(View):
    @verify_user('A1HubPowerbi')
    def get(self, requests):
        return render(requests, 'a1hub/a1hub_powerbi.html')

class A1HubControleAcessoUsuarios(View):
    @verify_user('A1HubControleUsuarios')
    def get(self, requests):
        return render(requests, 'a1hub/a1hub_controle_usuarios.html')

    @verify_user('A1HubControleUsuarios')
    def post(self, request):
        if request.is_ajax():
            if 'ItensCadastro' in request.POST:
                ItensCadastro = json.loads(request.POST.get('ItensCadastro'))
                UsuariosT = list(TbPerson.objects.all())
                for Item in ItensCadastro:
                    Ferramenta = TbTool.objects.get(tb_tool_id=Item['IDFerramenta'])
                    Person = None
                    for x in UsuariosT:
                        if (x.tb_per_id == int(Item['IDUsuario'])):
                            Person = x
                            break
                    if (Item['TemAcesso'] is False):
                        TbToolAccess.objects.filter(tb_to_ac_id_tool=Ferramenta, tb_to_ac_id_per=Person).delete()
                    else:
                        NivelAcesso = TbAccess.objects.get(tb_acc_id=Item['NivelAcesso'])
                        AcessoDB = TbToolAccess.objects.filter(tb_to_ac_id_tool=Ferramenta, tb_to_ac_id_per=Person).first()
                        if(AcessoDB):
                            AcessoDB.tb_to_ac_id_acc = NivelAcesso
                            AcessoDB.save()
                        elif Item['TemAcesso'] is True:
                            AcessoUser = TbToolAccess(tb_to_ac_id_per=Person, tb_to_ac_id_tool=Ferramenta, tb_to_ac_id_acc=NivelAcesso)
                            AcessoUser.save()
                response_data = {}
                return HttpResponse(json.dumps(response_data), content_type="application/json")

class A1HubCadUsr(View):
    """
    Tela para cadastro de permissões para usuários
    """
    @verify_user('A1HubCadUsr')
    def get(self, requests):
        return render(requests, 'a1hub/a1hub_powerbi.html')
