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
def cria_template(self,path):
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
    temp_dir = ospath.dirname(img_template.replace('Temp', 'a1ferramentas/weba1/media/Templates'))  # Local de salvamento do template
    mkdir(temp_dir)  # Cria o diretório onde o template será armazenado para consulta
    move(img_template, ospath.join(temp_dir, ospath.basename(img_template)))
    return ospath.join(temp_dir, ospath.basename(img_template)) #Retorna o caminho do template gerado em imagem

@shared_task(bind=True)
def info_template(self,img_path,ambiente,tipo_item,nome,user,cortes):
    """
    Função que informatiza o template em questão, por meio do caminho recebido
    """

    gr_auth = 'login: api2@greendocs.net\nsenha: Greendocs@2020'
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),
                           str(gr_auth.split("\n")[1].split(":")[1].strip()))
    campo = {'Numero_do_cliente':ospath.basename(img_path).replace('.jpeg','')}
    #url = f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&"+"camposPesquisa={" + campo + "}"
    #req = get(url,auth=authen)


    #cad_templates(ambiente, os, img_path, nome, user, tipo_item, cortes)


def get_campos(img_path,ambiente,tipo_item,nome):
    gr_auth = 'login: api2@greendocs.net\nsenha: Greendocs@2020'
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),
                           str(gr_auth.split("\n")[1].split(":")[1].strip()))
    campo = {'Numero_do_cliente': ospath.basename(img_path).replace('.jpeg', '')}
    url = f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&" + "camposPesquisa={" + campo + "}"
    req = get(url, auth=authen)