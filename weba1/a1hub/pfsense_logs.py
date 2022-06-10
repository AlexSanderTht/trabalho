import json
from datetime import datetime, timedelta, date
from requests import get
from requests.auth import HTTPBasicAuth
import re
from a1hub.models import TbPerson, TbLogsPfsense
from weba1.password import username, password


def busca_api():
    data_inicio = date.today() - timedelta(days=5)
    data_fim = date.today()
    delta = data_fim - data_inicio
    lista_datas = []
    if delta.days > 30:
        print("O período selecionado é maior que 30 dias.")
        return False
    for days in range(delta.days + 1):
        day = data_inicio + timedelta(days=days)
        lista_datas.append(day)
    pass
    url = fr"http://192.168.99.214:9000/api/search/universal/absolute?query=source%3A%22pfsense.a1.ind.br%22%20AND%20(message%3A%22*connected*%22%20OR%20message%3A%22*disconnected*%22%20OR%20message%3A%22*authenticated*%22)&from={data_inicio}%2000%3A00%3A00&to={data_fim}%2023%3A59%3A59&limit=10000&decorate=true"
    my_api = get(url, auth=HTTPBasicAuth(username, password))
    logs = json.loads(my_api.text)
    jsondata = logs['messages']
    for x in jsondata:
        source = x['message']['source']
        message = x['message']['message']
        timestamp = x['message']['timestamp']
        regex_nome = re.search("'[a-zA-Z]{1,}.[a-zA-Z]{1,}'", message)
        if regex_nome:
            nome_do_usuario = regex_nome.group()
            user = eval(nome_do_usuario)
        else:
            regex_nome = re.search("[a-zA-Z]{1,}.[a-zA-Z]{1,}@", message)
            if regex_nome:
                arroba = regex_nome.group()
                user = arroba.replace('@', '')
            else:
                user = None
        regex_ip = re.search("'[0-9]{1,}.[0-9]{1,}.[0-9]{1,}.[0-9]{1,}'", message)
        if regex_ip:
            ip = regex_ip.group()
            aspas_ip = eval(ip)
        else:
            aspas_ip = None
        data, hora = timestamp.split('T')
        hora_correta = hora.replace('.000Z', '')
        data_final = datetime.strptime(data + ' ' + hora_correta, "%Y-%m-%d %H:%M:%S")
        hora_certa = data_final - timedelta(hours=3)
        tbper = TbPerson.objects.filter(tb_per_id_ldap=user)
        if tbper.exists():
            tbper = tbper[0]
        else:
            continue
        obj = None
        if ' connected' in message:
            obj = TbLogsPfsense(tb_log_pf_id_per=tbper, tb_log_pf_action='connected', tb_log_pf_ip=aspas_ip, tb_log_pf_time=hora_certa)
            #print(Fore.GREEN + source, hora_certa, user, aspas_ip, '- connected')
        elif 'authenticated' in message:
            obj = TbLogsPfsense(tb_log_pf_id_per=tbper, tb_log_pf_action='authenticated', tb_log_pf_time=hora_certa)
            #print(Fore.YELLOW + source, hora_certa, user, '- authenticated')
        elif 'disconnected' in message:
            obj = TbLogsPfsense(tb_log_pf_id_per=tbper, tb_log_pf_action='disconnected', tb_log_pf_ip=aspas_ip, tb_log_pf_time=hora_certa)
            #print(Fore.RED + source, hora_certa, user, aspas_ip, '- disconnected')
        try:
            obj.save()
        except:
            continue
