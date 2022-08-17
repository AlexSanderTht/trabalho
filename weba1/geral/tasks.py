from __future__ import absolute_import, unicode_literals
from celery import shared_task
import json
from datetime import datetime, timedelta, date
from requests import get
from requests.auth import HTTPBasicAuth
import re
from a1hub.models import TbPerson, TbLogsPfsense
from weba1.password import username, password
import pytz


@shared_task(bind=True, name='geral.tasks.busca_api')
def busca_api(self, dias=1):
    """
    Função para puxar os dados do pfsense via graylog e inserir no banco do a1hub
    :param dias: int() quantidade de dias, menor 30, para puxar do banco
    :return: bool() True para inseriu corretamente
    """
    data_inicio = date.today() - timedelta(days=dias)
    data_fim = date.today()
    delta = data_fim - data_inicio
    lista_datas = []
    if delta.days > 30:
        raise "O período selecionado é maior que 30 dias."
    for days in range(delta.days + 1):  # cria uma lista de datas para pegar os logs dia a dia porque a quantidade limite é 10000
        day = data_inicio + timedelta(days=days)
        lista_datas.append(day)
    for datas in lista_datas:
        # url vinda do graylog, foi gerada através do api browser, foram feitas algumas modificações para alterar a quantidade de mensagens bem como a data
        url = fr"http://192.168.99.214:9000/api/search/universal/absolute?query=source%3A%22pfsense.a1.ind.br%22%20AND%20(message%3A%22*connected*%22%20OR%20message%3A%22*disconnected*%22%20OR%20message%3A%22*authenticated*%22)&from={datas}%2000%3A00%3A00&to={datas}%2023%3A59%3A59&limit=10000&decorate=true"
        my_api = get(url, auth=HTTPBasicAuth(username, password))
        try:
            logs = json.loads(my_api.text)
        except:
             continue
        jsondata = logs['messages']
        for x in jsondata:
            source = x['message']['source']
            message = x['message']['message']
            timestamp = x['message']['timestamp']
            regex_nome = re.search("'[a-zA-Z]{1,}.[a-zA-Z]{1,}'", message)  # regex para pegar 'nome.sobrenome'
            if regex_nome:
                nome_do_usuario = regex_nome.group()
                user = eval(nome_do_usuario)
            else:
                regex_nome = re.search("[a-zA-Z]{1,}.[a-zA-Z]{1,}@",
                                       message)  # regex para pegar 'nome.sobrenome' caso especial com @
                if regex_nome:
                    arroba = regex_nome.group()
                    user = arroba.replace('@', '')
                else:
                    continue
                    user = None
            regex_ip = re.search("'[0-9]{1,}.[0-9]{1,}.[0-9]{1,}.[0-9]{1,}'", message)  # regex para pegar IP
            if regex_ip:
                ip = regex_ip.group()
                aspas_ip = eval(ip)
            else:
                aspas_ip = None
            data, hora = timestamp.split('T')
            hora_correta = hora.replace('.000Z', '')
            data_final = datetime.strptime(data + ' ' + hora_correta, "%Y-%m-%d %H:%M:%S")
            hora_certa = data_final - timedelta(hours=6)
            data_with_tz = datetime.strptime(hora_certa.strftime("%Y-%m-%d %H:%M:%S"), "%Y-%m-%d %H:%M:%S").replace(
                tzinfo=pytz.UTC)
            tbper = TbPerson.objects.filter(tb_per_id_ldap=user)
            if tbper.exists():
                tbper = tbper[0]
            else:
                continue
            obj = None
            # insere no banco
            if ' connected' in message:
                obj = TbLogsPfsense(tb_log_pf_id_per=tbper, tb_log_pf_action='connected', tb_log_pf_ip=aspas_ip,
                                    tb_log_pf_time=data_with_tz)
            elif 'authenticated' in message:
                obj = TbLogsPfsense(tb_log_pf_id_per=tbper, tb_log_pf_action='authenticated', tb_log_pf_time=data_with_tz)
            elif 'disconnected' in message:
                obj = TbLogsPfsense(tb_log_pf_id_per=tbper, tb_log_pf_action='disconnected', tb_log_pf_ip=aspas_ip,
                                    tb_log_pf_time=data_with_tz)
            try:
                obj.save()
            except:
                continue
    return True
