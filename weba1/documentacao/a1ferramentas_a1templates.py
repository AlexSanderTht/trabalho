# -*- coding: utf-8 -*-
"""
Created on Fri Jan 15 16:28:22 2021

@author: marcelo.filho
"""
from shutil import move
from os import path as ospath, mkdir
from celery import shared_task
from requests import get #Importa a biblioteca para API´s
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o greendocs
from ldap3 import Server, Connection

from a1hub.models import cad_templates
from a1hub.ferramentas import Ferramentas
from .a1ferramentas_a1verify import converte


@shared_task(bind=True)
def cria_template(self,ambiente, os, path, nome, user, tipo_item,disciplina):
    """
    Função que realiza upload do template
    """
    if '.dwg' in path:
        pdf = converte(path)  # Converte o dwg enviado para pdf e depois para imagem
        img_template = Ferramentas().convert_pdf_jpeg(pdf[0],True)  # Converte o primeiro arquivo para jpeg
    elif '.pdf' in path:
        img_template = Ferramentas().convert_pdf_jpeg(path,True)  # Converte para arquivo jpeg
    elif '.jpeg' in path or '.PNG' in path or '.jpg' in path or '.png' in path:
        img_template = path
    temp_dir = ospath.dirname(img_template.replace('Temp', r'a1ferramentas\weba1\media\templates'))  # Local de salvamento do template
    mkdir(temp_dir)  # Cria o diretório onde o template será armazenado para consulta
    temp_loc = ospath.join(temp_dir, ospath.basename(img_template))
    move(img_template, temp_loc)

    id = cad_templates(ambiente, os, temp_loc, nome, user, tipo_item, disciplina)
    return temp_loc,id #Retorna o caminho do template gerado em imagem e o ID para cadasto dos cortes


def get_campos(nome, tipo_item):
    gr_auth = 'login: api2@greendocs.net\nsenha: Greendocs@2020'
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),
                           str(gr_auth.split("\n")[1].split(":")[1].strip()))
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome}&TipoItem={tipo_item}'
    req = get(url, auth=authen)

    # Retorna os campos cadastrados no greendocs
    return [key for key in req.json().keys() if not('Metadados' in key)]


def verify_initials(initial):
    """
    Função que verifica as iniciais do usuário
    """
    server = Server('ad.a1.ind.br', 3268)
    conn = Connection(server, 'CN=A1 Ferramentas,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Jo2e5jhnzbgMzKSzN4rw')
    conn.bind()
    return conn.search(
        search_base='CN=Users,DC=ad,DC=a1,DC=ind,DC=br',
        search_filter=f'(&(initials={initial}))'
    )