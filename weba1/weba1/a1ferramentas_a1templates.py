# -*- coding: utf-8 -*-
"""
☻
Created on Fri Jan 15 16:28:22 2021

@author: marcelo.filho
"""
from shutil import move
from .convertdocs import convert_pdf_jpeg
from .a1ferramentas_a1verify import converte
from os import path as ospath, mkdir
from celery import shared_task

@shared_task(bind=True)
def cria_template(self,path):
    """
    Função que realiza upload do template
    """
    if '.dwg' in path:
        pdf = converte(path)  # Converte o dwg enviado para pdf e depois para imagem
        img_template = convert_pdf_jpeg(pdf)  # Converte para arquivo jpeg
    elif '.pdf' in path:
        img_template = convert_pdf_jpeg.delay(path)  # Converte para arquivo jpeg
    elif '.jpeg' in path or '.PNG' in path or '.jpg' in path or '.png' in path:
        img_template = path
    temp_dir = ospath.dirname(img_template.replace('Temp', 'Templates'))  # Local de salvamento do template
    mkdir(temp_dir)  # Cria o diretório onde o template será armazenado para consulta
    move(img_template, ospath.join(temp_dir, ospath.basename(img_template)))
    return temp_dir #Retorna o diretório em que se encontra o template gerado em imagem
