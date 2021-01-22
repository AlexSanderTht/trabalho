# -*- coding: utf-8 -*-
"""
Created on Fri Jan 15 16:28:22 2021

@author: marcelo.filho
"""
from shutil import move
from .convertdocs import convert_pdf_jpeg
from .a1ferramentas_a1verify import converte
from os import path as ospath, mkdir
from celery import shared_task
from .models import cad_templates, cad_crop
from requests import get #Importa a biblioteca para API´s
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o greendocs

@shared_task(bind=True)
def cria_template(self,ambiente, os, path, nome, user, tipo_item,disciplina):
    """
    Função que realiza upload do template
    """
    if '.dwg' in path:
        pdf = converte(path)  # Converte o dwg enviado para pdf e depois para imagem
        img_template = convert_pdf_jpeg(pdf[0],True)  # Converte o primeiro arquivo para jpeg
    elif '.pdf' in path:
        img_template = convert_pdf_jpeg(path)  # Converte para arquivo jpeg
    elif '.jpeg' in path or '.PNG' in path or '.jpg' in path or '.png' in path:
        img_template = path
    temp_dir = ospath.dirname(img_template.replace('Temp', r'a1ferramentas\weba1\static\templates'))  # Local de salvamento do template
    mkdir(temp_dir)  # Cria o diretório onde o template será armazenado para consulta
    temp_loc = ospath.join(temp_dir, ospath.basename(img_template))
    move(img_template, temp_loc)

    id = cad_templates(ambiente, os, temp_loc, nome, user, tipo_item, disciplina)
    return temp_loc,id #Retorna o caminho do template gerado em imagem e o ID para cadasto dos cortes

@shared_task(bind=True)
def info_template(self,img_path,ambiente,tipo_item,nome,user,cortes):
    """
    Função que informatiza o template em questão, por meio do caminho recebido
    """


    cad_templates(ambiente, os, img_path, nome, user, tipo_item, cortes)


def get_campos(img_path,ambiente,tipo_item):
    gr_auth = 'login: api2@greendocs.net\nsenha: Greendocs@2020'
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),
                           str(gr_auth.split("\n")[1].split(":")[1].strip()))
    campo = {'Numero_do_cliente': ospath.basename(img_path).replace('.jpeg', '')}
    url = f"https://greendocs.a1.ind.br/api/v2/items?projeto={ambiente}&idTipoItem={tipo_item}&"+\
          f"camposPesquisa={campo}&retornaMetadados=True"
    req = get(url, auth=authen)
    #Retorna os campos cadastrados no greendocs
    return [key for key in req.json()[0].keys() if not('Metadados' in key)]