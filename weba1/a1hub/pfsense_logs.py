import json
from datetime import datetime, timedelta, date
from requests import get
from requests.auth import HTTPBasicAuth
from colorama import Fore
import re


max_date = date.today()
min_date = max_date - timedelta(days=5)
url = fr"http://192.168.99.214:9000/api/search/universal/absolute?query=source%3A%22pfsense.a1.ind.br%22%20AND%20(message%3A%22*connected*%22%20OR%20message%3A%22*disconnected*%22%20OR%20message%3A%22*authenticated*%22)&from={min_date}%2000%3A00%3A00&to={max_date}%2023%3A59%3A59&limit=10000&decorate=true"
username = 'sea.systems'
password = '#sea1234'


def busca_api():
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
        hora_formatada = hora_certa.strftime('%d-%m-%Y %H:%M:%S')
        if ' connected' in message:
            print(Fore.GREEN + source, hora_formatada, user, aspas_ip, '- connected')
        if 'authenticated' in message:
            print(Fore.YELLOW + source, hora_formatada, user, '- authenticated')
        if 'disconnected' in message:
            print(Fore.RED + source, hora_formatada, user, aspas_ip, '- disconnected')


busca_api()
