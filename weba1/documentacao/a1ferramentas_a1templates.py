# -*- coding: utf-8 -*-
"""
Created on Fri Jan 15 16:28:22 2021

@author: marcelo.filho
"""
from shutil import move, copy
from os import path as ospath, mkdir, listdir
from celery import shared_task
from requests import get #Importa a biblioteca para API´s
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o greendocs
from ldap3 import Server, Connection
from pandas import ExcelFile
from datetime import datetime

from .utils import cad_templates
from engenharia.convertdocs import convert_pdf_jpeg, convert_pdf_jpeg_2, convert_pdf_jpeg_3, convert_docx_pdf, dwg_to_pdf, convert_xlsx_pdf
from weba1.password import grendocs_user, grendocs_password
from weba1.settings import DEVEL
from documentacao.utils import log_documentacao_request
from pathlib import Path
import os
from celery_progress.backend import ProgressRecorder
from time import sleep
from .models import *
from engenharia.convertdocs import convert_pdf_jpeg, dwg_to_pdf, convert_docx_pdf, convert_xlsx_pdf, dwg_to_pdf_without_scale
from .utils import new_report, new_document, update_report, verify_doc_version, block_robodoc_verify, copy_temp_path, convert_image_to_base64
from a1hub.utils import create_path
from PyPDF2 import PdfFileWriter, PdfFileReader
from PIL import Image
import base64


def file_to_image(file_path, config_printer=None):
    img_template = ''
    if '.dwg' in file_path:
        pdf = dwg_to_pdf_without_scale(file_path, config_printer)  # Converte o dwg enviado para pdf e depois para imagem
        img_template = convert_pdf_jpeg(pdf[0], True)  # Converte o primeiro arquivo para jpeg
    elif '.pdf' in file_path:
        img_template = convert_pdf_jpeg(file_path, True)  # Converte para arquivo jpeg
    elif '.jpeg' in file_path or '.PNG' in file_path or '.jpg' in file_path or '.png' in file_path:
        img_template = file_path
    elif '.docx' in file_path:
        pdf = convert_docx_pdf(file_path)
        img_template = convert_pdf_jpeg(pdf, True)
    elif '.xls' in file_path:  # Se for uma planilha
        img_template = file_path
        temp_type = 'plan'

    return img_template


def file_to_pdf(file_path, config_printer=None):
    img_template = ''
    pdf = ''
    if '.dwg' in file_path:
        pdf = dwg_to_pdf_without_scale(file_path, config_printer)  # Converte o dwg enviado para pdf e depois para imagem
        pdf = pdf[0]
        #img_template = convert_pdf_jpeg_3(pdf[0], True)  # Converte o primeiro arquivo para jpeg
    elif '.pdf' in file_path:
        pdf = file_path
    elif '.docx' in file_path:
        pdf = convert_docx_pdf(file_path)
    elif '.xlsx' in file_path:  # Se for uma planilha
        pdf = convert_xlsx_pdf(file=file_path)

    return pdf


@shared_task(bind=True, name='a1templates.criacao_template')
def cria_template(self, os_templates, path, sheet_length, debug=False):
    """
    Função que realiza upload do template
    """
    if not debug:
        progress = ProgressRecorder(cria_template)
        progress.set_progress(0, len(path), 'Criando templates')
        sleep(2)
    template_sheet = TbTemplatesSheet.objects.get(tmp_sheet_name=sheet_length)
    for index, file in enumerate(path):
        file_name = Path(file).stem
        if not debug:
            progress.set_progress(index + 1, len(path), f"Criando template do arquivo: {file_name}")
            sleep(2)
        temp_type = 'img'  # Tipo padrão é imagem
        config_printer = {'orientation': template_sheet.tmp_sheet_land_prot,
                          'x_len': template_sheet.tmp_sheet_x_pdf_len,
                          'y_len': template_sheet.tmp_sheet_y_pdf_len,
                          'paper_siz': template_sheet.tmp_sheet_name_printer,
                          'paper_name': template_sheet.tmp_sheet_name
                          }
        img_template = file_to_image(file, config_printer)
        index_temp = str(img_template).index('Temp')
        sub_dir_img_template = img_template[:index_temp]
        # Cria o caminho para armazenar o template em questão
        final_dir = sub_dir_img_template + f'a1ferramentas\\templates\\documentacao\\{os_templates}\\{file_name}\\'
        final_dir_crop = sub_dir_img_template + f'a1ferramentas\\templates\\documentacao\\{os_templates}\\{file_name}_crop\\'
        if not os.path.exists(final_dir):
            os.makedirs(final_dir) # Cria o diretório onde o template será armazenado para consulta
        if not os.path.exists(final_dir_crop):
            os.makedirs(final_dir_crop) # Cria o diretório onde o template será armazenado para consulta
        for i in os.listdir(final_dir_crop):
            os.remove(os.path.join(final_dir_crop, i))
        for i in os.listdir(final_dir):
            os.remove(os.path.join(final_dir, i))
        copy(img_template, final_dir)
        copy(img_template, final_dir_crop)
        for dir_ in os.listdir(final_dir):
            cad_templates(os_templates, os.path.join(final_dir, dir_), file_name, 'INATIVO', template_sheet, os.path.join(final_dir_crop, dir_))


def find_file_dimensions(file_path):

    temp_file = copy_temp_path(file_path)
    path_pdf_file = file_to_pdf(temp_file)
    file_pdf = open(path_pdf_file, 'rb')
    input_pdf = PdfFileReader(file_pdf)
    input_pdf_x_l, input_pdf_y_l = input_pdf.getPage(0).cropBox.getUpperLeft()
    input_pdf_x_r, input_pdf_y_r = input_pdf.getPage(0).cropBox.getLowerRight()
    x_pdf_len = max(input_pdf_x_l, input_pdf_x_r)
    y_pdf_len = max(input_pdf_y_l, input_pdf_y_r)
    img_template = file_to_image(path_pdf_file)  # Nome vazio para o documento
    img = Image.open(img_template)
    # get width and height
    x_img_len = img.width
    y_img_len = img.height
    return x_pdf_len, y_pdf_len, x_img_len, y_img_len


def get_campos(nome, tipo_item):
    gr_auth = f'login: {grendocs_user}\nsenha: {grendocs_password}'
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),
                           str(gr_auth.split("\n")[1].split(":")[1].strip()))
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome}&TipoItem={tipo_item}'
    req = get(url, auth=authen)
    log_documentacao_request(url, 'GET', DEVEL)
    # Retorna os campos cadastrados no greendocs
    return [key for key in req.json().keys() if not('Metadados' in key)]


def verify_initials(initial):
    """
    Função que verifica as iniciais do usuário
    """
    server = Server('ad.a1.ind.br', 3268)
    conn = Connection(server, 'CN=A1 Ferramentas,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Jo2e5jhnzbgMzKSzN4rw')
    conn.bind()
    return conn.search(search_base='CN=Users,DC=ad,DC=a1,DC=ind,DC=br', search_filter=f'(&(initials={initial}))')


def excel_to_dict(arq):
    """
    Essa função transforma uma planilha em um dicionário com todas as planilhas em forma de listas para leitura
    """
    dict_plan = dict()  # Dicionário com as planilhas do arquivo excel informado formatadas em HTML
    root = ospath.dirname(ospath.dirname(ospath.abspath(__file__)))
    plans = ExcelFile(root + arq.replace('/', '\\'))  # Encontra a planilha na pasta de models
    #for plan in plans.sheet_names:  # Varre todas as planilhas do arquivo excel
    dt = plans.parse(0)  #
    plan = plans.sheet_names[0]
    plan = plan.lower().replace('ó', 'o').replace('á', 'a').replace('é', 'e').replace('ú', 'u').replace('í', 'i').replace('(', '').replace(')', '')
    list_df = [[rw if (type(rw) != datetime) else datetime.strftime(rw, '%d/%m/%y') for rw in row.tolist()] for i, row in dt.iterrows()]
    list_df.insert(0, [h.replace('(', '').replace(')', '') if not('Unnamed:' in h) else '' for h in dt.columns.to_list()])
    dict_plan[plan] = list_df

    return dict_plan
