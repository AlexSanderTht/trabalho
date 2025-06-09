from __future__ import absolute_import, unicode_literals
from celery import shared_task
import json
from datetime import datetime, timedelta, date
from requests import get
from requests.auth import HTTPBasicAuth
import re
from a1hub.models import TbPerson, TbLogsVpn
from weba1.password import username, password
import pytz


@shared_task(bind=True, name='geral.tasks.busca_api')
def busca_api(self, dias=1):
    """
    Função para puxar os dados do Fortigate via graylog e inserir no banco do a1hub
    :param dias: int() quantidade de dias, menor 30, para puxar do banco
    :return: bool() True para inseriu corretamente
    """
    data_inicio = date.today() - timedelta(days=dias)
    data_fim = date.today()
    delta = data_fim - data_inicio
    lista_datas = []
    if delta.days > 90:
        raise "O período selecionado é maior que 90 dias."
    for days in range(delta.days + 1):  # cria uma lista de datas para pegar os logs dia a dia porque a quantidade limite é 10000
        day = data_inicio + timedelta(days=days)
        lista_datas.append(day)
    for datas in lista_datas:
        # url vinda do graylog, foi gerada através do api browser, foram feitas algumas modificações para alterar a quantidade de mensagens bem como a data
        # url = fr"http://192.168.99.214:9000/api/search/universal/absolute?query=source%3A%22192.168.101.1%22%20AND%20(message%3A%22*SSL%20VPN*%22%20OR%20message%3A%22*Authentication*%22)&from={datas}%2000%3A00%3A00&to={datas}%2023%3A59%3A59&limit=10000&decorate=true"
        # url = fr"http://192.168.99.214:9000/api/search/universal/absolute?query=source%3A%22192.168.101.1%22%20AND%20(message%3A%22VPN-WAN-ALGAR%22%20AND%20(message%3A%22*SSL%20VPN*%22%20OR%20message%3A%22*Authentication*%22))&from={datas}T00%3A00%3A00.000Z&to={datas}T23%3A59%3A59.000Z&limit=10000&decorate=true"
        # URL DO ROBS:
        url = fr"http://192.168.99.214:9000/api/search/universal/absolute?query=source%3A%22192.168.101.1%22%20AND%20(message%3A%22*SSO_Azure*%22%20OR%20message%3A%22*VPNA1*%22%20)&from={datas}T00%3A00%3A00.000Z&to={datas}T23%3A59%3A59.000Z&limit=10000&decorate=true"
        my_api = get(url, auth=HTTPBasicAuth(username, password))
        try:
            logs = json.loads(my_api.text)
        except Exception as e:
            print(f"Falha ao buscar dados. Erro: {str(e)}")
        jsondata = logs['messages']
        for x in jsondata:
            message = x['message']['message']
            timestamp = x['message']['timestamp']

            # Extrai Usuário usando expressão REGEX
            user_match = re.search(r'user="([^"]+)"', message)
            if user_match:
                user = user_match.group(1)
            else:
                user = None

            # Extrai IP usando expressão REGEX e verifica o tipo
            ip_match = re.search(r'srcip=([^ ]+)', message)
            if ip_match:
                ip = str(ip_match.group(1))
            else:
                ip_match = re.search(r'tunnelip=([^ ]+)', message)
                if ip_match:
                    ip = str(ip_match.group(1))
                else:
                    ip = None

            # Extrai Evento usando expressão REGEX
            event_match = re.search(r'logdesc="([^"]+)"', message)
            if event_match:
                event = event_match.group(1)
            else:
                event = None

            # Verifica o evento para pegar troca de dados
            if event == 'SSL VPN tunnel down' or event == 'SSL VPN statistics':
                enviado_match = re.search(r'sentbyte=([^ ]+)', message)
                recebido_match = re.search(r'rcvdbyte=([^ ]+)', message)
                enviado = enviado_match.group(1) if enviado_match else 0
                recebido = recebido_match.group(1) if recebido_match else 0
            else:
                enviado = 0
                recebido = 0

            # Converte a string para datetime e subtrai 6 horas
            datetime_obj = datetime.strptime(timestamp, '%Y-%m-%dT%H:%M:%S.%fZ') - timedelta(hours=6)

            # Formata o datetime para o formato '%Y-%m-%d %H:%M:%S'
            formatted_datetime = datetime_obj.strftime('%Y-%m-%d %H:%M:%S')

            # Veirifica o evento para atribuir o status da conexão
            if event == 'SSL VPN tunnel up':
                status = 'connected'
            elif event == 'SSL VPN tunnel down':
                status = 'disconnected'
            elif event == 'SSL VPN statistics':
                status = 'statistics'
            else:
                status = 'authenticated'

            # Busca Person no banco
            ObjPer = TbPerson.objects.filter(tb_per_id_ldap=user[:user.find('@')]) # Como tb_person não está atualizando o tb_per_id_ldap, gera problema nessa query.

            if ObjPer.exists():
                ObjPer = ObjPer[0]
            else:
                continue

            # Cadastra dados no banco
            obj = TbLogsVpn.objects.filter(tb_log_vpn_id_per=ObjPer,
                                           tb_log_vpn_action=status,
                                           tb_log_vpn_time=formatted_datetime)
            if not obj.exists():
                obj = TbLogsVpn(tb_log_vpn_id_per=ObjPer,
                                tb_log_vpn_action=status,
                                tb_log_vpn_ip=ip,
                                tb_log_vpn_time=formatted_datetime,
                                tb_log_vpn_receive=enviado,
                                tb_log_vpn_sent=recebido)

                try:
                    obj.save()
                except:
                    continue
    return True

