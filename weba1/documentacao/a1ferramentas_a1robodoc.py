# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho

Pytesseract:   
https://stackoverflow.com/questions/44619077/pytesseract-ocr-multiple-config-options

"""
import os
import smtplib  # ssl #Permite envio automágico de emails
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from os import listdir, mkdir, remove, path as ospath
from shutil import copyfile, rmtree
from time import strftime, time
from zipfile import ZipFile
from PIL import Image
from PyPDF2 import PdfFileReader
from ezdxf import readfile
from numpy import array
from pandas import ExcelFile
from openpyxl import load_workbook
from pdf2image import convert_from_path
from pytesseract import image_to_string, pytesseract
from pythoncom import CoInitialize
from requests import get, put, post
from requests.auth import HTTPBasicAuth  # Permite realizar automaticamente a autenticação com o geendocs
from win32com.client import Dispatch
from celery import shared_task
from celery._state import _task_stack
from celery_progress.backend import ProgressRecorder
from django.utils import timezone
from .defines import *
from .a1ferramentas_a1verify import a1_verify
from engenharia.convertdocs import convert_pdf_jpeg, dwg_to_pdf, convert_docx_pdf, convert_xlsx_pdf
from .utils import new_report, new_document, update_report, verify_doc_version, block_robodoc_verify, copy_temp_path, convert_image_to_base64
from a1hub.utils import ProgressTask, create_path, save_task_user_id
from documentacao.utils import log_documentacao_request
from documentacao.a1ferramentas_a1templates import find_file_dimensions
from a1hub.models import TbPerson
from weba1.password import grendocs_user, grendocs_password, email_documentacao, password_email_documentacao
from weba1.settings import DEVEL
from .models import *
from time import sleep
from a1hub.models import TbServiceOrder
from .a1ferramentas_a1templates import file_to_image, file_to_pdf
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
import PIL, sys
from PyPDF2 import PdfFileWriter, PdfFileReader
import base64
from weba1.settings import EMAIL_DEBUG

#ambiente = 'a1.hom.greendocs.net'
#ambiente = 'greendocs.a1.ind.br'


class A1FerRobodoc(ProgressTask):
    """
    tipo_item : int
        id do tipo_item associado a OS.
    projeto : int
        Número do projeto associado ao ambiente do greendocs.
    path : str
        Caminho onde os arquivos estão.
    greendocs : int
        Endereço do ambiente, 1 para produção e 2 para homologação.
    put_info : bool
        Caso verdadeiro altera os campos do greendocs.
    send_email : bool
        Caso verdadeiro envia email para a documentação com o report.
    """
    tool_name = 'Robodoc'
    tool_version = '2.14.1'
    ambiente_map = {1: 'greendocs.a1.ind.br', 2: 'a1.hom.greendocs.net'}
    def __init__(self, *args, **kwargs):
        if kwargs:
            self.__task = False
            self.tipo_item = kwargs.get('tipo_item')  # pega tipo item  para tratar documento no greendocs
            self.os_doc = kwargs.get('os_doc')  # pega a OS para tratar o documento
            greendocs = kwargs.get('greendocs', 1)  # Ambiente de homologação
            self.projeto = kwargs.get('projeto')  # recebe o projeto (ambiente)
            self.path = kwargs.get('path', None)  # recebe caminho arquivo no servidor
            self.ambiente = self.ambiente_map.get(greendocs, 1)  # URL
            self.put_info = kwargs.get('put_info', True)  # atualiza informações
            self.send_email = kwargs.get('send_email', True)  # permite ou não envio de emails
            self.template_validation = kwargs.get('template_validation', False)  # valida os arquivos a partir dos templates
            self.observacao = kwargs.get('observacao')
            if not self.tipo_item:
                raise Exception('Erro 1')
            if not self.projeto:
                raise Exception('Erro 1')
            if not self.ambiente:
                raise Exception(f'Erro 3')
            # Variáveis do celery.

    def __call__(self, *args, **kwargs):
        """In celery task this function call the run method, here you can
        set some environment variable before the run of the task"""
        # Variavéis de ambiente.
        self.__task = True
        self.progress = ProgressRecorder(self)  # Inicia a barra de tarefas
        self.start_task()  # inicia a tarefa
        self.tipo_item = kwargs.get('tipo_item')  # pega tipo item  para tratar documento no greendocs
        self.os_doc = kwargs.get('os_doc')
        greendocs = kwargs.get('greendocs', 1)  # Ambiente de homologação
        self.projeto = kwargs.get('projeto')  # recebe o projeto (ambiente)
        self.path = kwargs.get('path', None)  # recebe caminho arquivo no servidor
        self.ambiente = self.ambiente_map.get(greendocs, 1)  #URL
        self.put_info = kwargs.get('put_info', True)  # atualiza informações
        self.send_email = kwargs.get('send_email', True)  # permite ou não envio de emails
        self.observacao = kwargs.get('observacao')
        if not self.tipo_item:
            raise Exception('Erro 1')
        if not self.projeto:
            raise Exception('Erro 1')
        if not self.ambiente:
            raise Exception(f'Erro 3')
        # Variáveis do celery.
        return self.run(*args, **kwargs)


    def gera_erro(self, erro_num, atividades=None):
        """
        Função que convet o erro em uma string que será enviada por email
        :param erro_num: str() numero do erro da exceção
        :return: str() string com o resultado do erro
        """

        text_error = ''
        text_actions = list()
        action_verificar_tipo_item = 'Verificar se o tipo de documento está correto'
        action_verificar_tamanho = 'Verificar o tamanho do arquivo enviado'
        action_eviar_o_arquivo_individual = 'Tentar novamente enviando o arquivo individualmente'
        action_inserir_tipo_item = 'Selecionar o tipo de documento correto'
        action_inserir_ambiente = 'Selecionar o ambiente correto'
        action_verificar_ambiente = 'Verificar se o ambiente está correto'
        action_ajustar_formato_arquivo = 'Ajustar o formato do arquivo enviado'
        action_verificar_numeracao = 'Verificar se o número do documento está cadastrado no ambiente selecionado'
        action_verificar_navegador = 'Verificar se o navegador é o Mozilla Firefox'
        action_verificar_aguardar = 'Aguardar alguns instantes e enviar novamente'
        action_contactar_setor_resposavel = 'Contactar o setor responsável pela ferramenta'
        action_contate_documentacao = 'Acessar o menu de Numerações Disponíveis e Reservar a Numeração'
        action_verifica_status = 'Sempre verificar se numeração no GED está em uma das seguintes atividades:' + ', '.join(atividades)
        erro_num = str(erro_num)
        if "Erro 1" == erro_num:
            text_error += ' O tipo de documento não foi informado'
            text_actions.append(action_inserir_tipo_item)
            text_actions.append(action_verificar_navegador)
        elif "Erro 2" in erro_num:
            text_error += ' O ambiente não foi informado'
            text_actions.append(action_inserir_ambiente)
            text_actions.append(action_verificar_navegador)
        elif ("Erro 3" in erro_num) or ("Erro 6" in erro_num) or ("Erro 11" in erro_num):
            text_error += ' O Documento não foi encontrado no Ambiente selecionado'
            text_actions.append(action_verificar_tipo_item)
            text_actions.append(action_verificar_ambiente)
            text_actions.append(action_verificar_numeracao)
            text_actions.append(action_verificar_navegador)
        elif "Erro 4" in erro_num:
            text_error += ' Falha na conexão com o greendocs'
            text_actions.append(action_verificar_aguardar)
        elif "Erro 5" in erro_num:
            text_error += ' Problema interno -> A pasta informada não é um diretório válido'
            text_actions.append(action_contactar_setor_resposavel)
        elif "Erro 7" in erro_num:
            text_error += ' O Documento não está em um Status que permita o Upload do documento'
            text_actions.append(action_contate_documentacao)
            text_actions.append(action_verifica_status)
        elif "Erro 8" in erro_num:
            text_error += ' Formato do arquivo não encontrado'
            text_actions.append(action_ajustar_formato_arquivo)
        elif "Erro 9" in erro_num:
            text_error += ' O status do documento não foi encontrado no ambiente'
            text_actions.append(action_contactar_setor_resposavel)
        elif ("Erro 10" in erro_num) or ("Erro 18" in erro_num):
            text_error += ' Falha ao alterar documento, o arquivo não foi alterado'
            text_actions.append(action_verificar_aguardar)
            text_actions.append(action_eviar_o_arquivo_individual)
        elif ("Erro 12" in erro_num) or ("Erro 13" in erro_num):
            text_error += ' Falha ao obter o número da revisão'
            text_actions.append(action_contactar_setor_resposavel)
        else:
            text_error += ' Falha de Comunicação com Greendocs!'
            text_actions.append(action_contactar_setor_resposavel)

        final_text = "<strong style='color:red'>" + text_error + '</strong><br><br>'
        final_text += "<strong style='color:#4b280a'> Ações Possíveis:</strong><br>"
        final_text += '<ul>' + "".join([f"<li>{i}</li>"for i in text_actions]) + '</ul>'

        return final_text


    def download_doc(self, nome_doc):
        """
        Faz o download do documento com base no nome e tipo.

        Parameters
        ----------
        nome_doc : str
            nome do documento pelo código A1.

        Raises
        ------
        Exception
            Caso o nome_doc seja inválido ou o ambiente esteja errado.

        Returns
        -------
        arq : str
            caminho onde o arquivo foi baixado.

        """
        #zip vaziu em alguns casos.
        url = f'https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={self.tipo_item}'
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        if request1.reason != 'OK':
            raise Exception(f'Erro 3')
        #Verificar possíveis erros.
        arq = ospath.join(self.path, request1.json()['Arquivos'][0]['Nome_Arquivo'])
        url2 = f'https://{self.ambiente}/api/v2/files?NomeDocumento={nome_doc}&TipoItem={self.tipo_item}'
        request2 = get(url2, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url2, 'GET', DEVEL)
        with open(arq, 'wb') as file:
            file.write(request2.content)
        return arq

    def get_docs(self, auto_check):
        """
        Verifica os documentos que estão em pendência e faz o download se necessário.

        auto_check : bool
            Opção para verificar automáticamente. caso True verifica os documentos em pendência,
            caso False verifica os documentos fornecidos.

        Raises
        ------
        Exception
            Caso o greendocs demore para responder, ou a pasta informada não seja um diretório.

        Returns
        -------
        list_docs : list
            Lista contendo a tupla (caminho do arquivo, nome do arquivo, ordem da observação).

        """

        #Carrega a lista de documentos
        list_dir = []
        if auto_check:
            # Verifica se o documento está em pendência.
            if self.__task:
                self.new_progress(2)
                self.update_progress(0, 'Verifica se tem documentos em pendência.')
            try:
                url = f"https://{self.ambiente}"
                request1 = get(url, timeout=15, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
                log_documentacao_request(url, 'GET', DEVEL)
            except:
                raise Exception('Erro 4')
            if self.__task:
                self.update_progress(1, 'Verifica se tem documentos em pendência.')
            if self.tipo_item == 30083:
                # Westrock
                url1 = (
                    f'https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}&camposPesquisa='
                    '{16:"0|_|Documentos - Verificação DH - Execução"}')
                url2 = (
                    f'https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}&camposPesquisa='
                    '{16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}')
                os1, os2 = 2094, 2094
            elif self.tipo_item == 30024:
                # Bracell
                os1, os2 = 2123, 2121
                url1 = (f"https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}&"
                        "camposPesquisa={" f"'Numero_da_OS':'{os1}',16:'0|_|Docs de Projeto - Verificação Documentação'"
                        "}&retornaMetadados=True")
                url2 = (f"https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}&"
                        "camposPesquisa={" f"'Numero_da_OS':'{os2}',16:'0|_|Docs de Projeto - Verificação Documentação'"
                        "}&retornaMetadados=True")
            if self.__task:
                self.update_progress(2, 'Verifica se tem documentos em pendência.')
            request1 = get(url1, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
            request2 = get(url2, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
            log_documentacao_request(url1, 'GET', DEVEL)
            log_documentacao_request(url2, 'GET', DEVEL)
            # Faz o download dos arquivos.
            self.path = create_path()
            for request in [request1, request2]:
                if request.reason == 'OK':
                    response = request.json()
                    c=0
                    if self.__task:
                        self.new_progress(len(response))
                        self.update_progress(c, 'Verificando as pendências.')
                    for x in response:
                        file = self.download_doc(x['Nome_Documento'])
                        base_name = ospath.basename(file)
                        #Checa se o arquivo em pendência já não foi verificado na versão atual do robodoc.
                        if self.__task:
                            if verify_doc_version(x['Nome_Documento'], self.tool_version):
                                list_dir.append(base_name)
                        c+=1
                        if self.__task:
                            self.update_progress(c, 'Verificando as pendências.')
        else:
            #Lista todos os documentos dentro da pasta.
            if ospath.isfile(self.path):
                list_dir = [ospath.basename(self.path)]
                self.path = ospath.dirname(self.path)
            elif ospath.isdir(self.path):
                list_dir = [x for x in listdir(self.path)]
            else:
                raise Exception('Erro 5')
        #Prepara a lista de documentos para a etapa de verificação.
        list_docs = []
        supported_ext = ('.xlsx', '.xls', '.dwg', '.DWG', '.docx', '.doc', '.pdf', '.zip')
        c = 0
        tam = len(list_dir)
        if self.__task:
            self.new_progress(tam)
            self.update_progress(c, 'Listando os documentos.')
        for x in list_dir:
            file = ospath.join(self.path, x)
            nome_doc = ospath.splitext(x)[0]
            ext = ospath.splitext(x)[-1]
            if '~$' not in file and ext in supported_ext:
                if '.zip' in file:
                    with ZipFile(file, 'r') as zip_file:
                        zip_list = {ospath.join(self.path, y) for y in zip_file.namelist()}
                        if zip_list:
                            first = True
                            for sub_file in zip_list:
                                # Adiciona na lista os arquivos que estão dentro do zip.
                                ext2 = ospath.splitext(sub_file)[-1]
                                if ext2 in supported_ext and '~$' not in sub_file:
                                    if first:
                                        #First substitui o campo observação pelo nome do arquivo e o status
                                        list_docs.append((sub_file, nome_doc, 'First'))
                                        first = False
                                    else:
                                        #Last concatena o campo observação com o nome do arquivo e o status
                                        list_docs.append((sub_file, nome_doc, 'Last'))
                            zip_file.extractall(self.path)
                else:
                    #Clear substitui o campo observação
                    list_docs.append((file, nome_doc,''))
            c += 1
            if self.__task:
                self.update_progress(c, 'Listando os documentos.')
        return list_docs


    def update_nome_doc(self, nome_doc):
        """
        Verifica se o nome do documento está correto, obtém o número da a1 se o número do cliente for fornecido.

        Parameters
        ----------
        nome_doc : str
            nome do documento pelo código A1 ou número do cliente.

        Raises
        ------
        Exception
            Caso o nome_doc/número do cliente seja inválido ou o ambiente esteja errado/não mapeado.

        Returns
        -------
        nome_doc : str
            nome do documento pelo código A1.
        """
        url = f"https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={self.tipo_item}"
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        if request1.reason != 'OK':
            campos = f'"Numero_do_cliente":"{nome_doc}"'
            url = (f"https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}&"
                            "camposPesquisa={" + campos + "}&retornaMetadados=1")
            request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
            log_documentacao_request(url, 'GET', DEVEL)
            response_doc = request1.json()
            if not response_doc:
                raise Exception(f'Erro 6')
            elif type(response_doc) == list:
                response_doc = response_doc[0]
            nome_doc = response_doc.get('Nome_Documento')
        return nome_doc

    def get_response(self, nome_doc, ext=None, template=None):
        """
        Pega as informações do greendocs para o documento informado.

        Parameters
        ----------
        nome_doc : str
            nome do documento pelo código A1 ou número do cliente.
        ext : str, optional
            extenção do arquivo, obrigatório para tipo_item=30024.
        template : str, optional
            Número do template que será utilizado para a verificação.

        Raises
        ------
        Exception
            Caso o nome_doc/número do cliente seja inválido ou o ambiente esteja errado/não mapeado.

        Returns
        -------
        greendocs_data : dict
            Dicionário contendo as informações do greendocs que serão comparadas com o documento.
        meta : dict
            Meta dados para cadastro no banco.
        """
        key_filter = lambda data, keys: {key:data.get(key, '') for key in keys}
        # Obtém as informações do documento.
        url = f"https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={self.tipo_item}"
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        response_doc = request1.json()
        # Obtém o número da revisão.
        url = f"https://{self.ambiente}/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}"
        request2 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        response_id = request2.json()
        response_doc.update({'Numero_Revisao': response_id.get('Numero_Revisao')})
        # Filta conforme o tipo de verificação.
        if template:
            # Busca no banco os campos que serão verificados conforme o número do template.
            # Obtém os dados que serão verificados.
            if ext in ('.dwg', '.docx', '.pdf'):
                crops = models.TbCrops.objects.filter(crop_id__template_nome=template)
                keys = {crop.crop_atributo for crop in crops}
            else:
                cells = models.TbCells.objects.filter(cells_id__template_nome=template)
                keys = {cell.cells_atributo for cell in cells}
            greendocs_data = key_filter(response_doc, keys)
        elif self.tipo_item == 30083:
            greendocs_data = key_filter(response_doc, ('Finalidade_de_Emissao', 'Ilha_AreaSubarea', 'Nome_Documento',
                                      'Numero_Fornecedor', 'Numero_Revisao', 'Revisao_do_Fornecedor',
                                      'Subtitulo', 'Tipo_de_Documento', 'Titulo', 'Unidade', 'NomeDownload'))
            greendocs_data['Unidade'] = 'Três Barras Expansion Project'
            greendocs_data['Emissao_Inicial'] = 'emissão inicial'
            greendocs_data['Finalidade_de_Emissao'] = 'x '+greendocs_data['Finalidade_de_Emissao']
        elif self.tipo_item == 30024 and ext:
            ilhas = {'3120': ('cozimento 2', 'cooking 2'), '3121': ('extrator de cavaco 2a', 'chip extractor 2a'),
                     '3122': ('extrator de cavabo 2b', 'chip extractor 2b'), '3123': ('cozimento 2a', 'cooking 2a'),
                     '3124': ('cozimento 2b', 'cooking 2b'),
                     '3130': ('depuração e deslig. 2', 'brown stock screening and delignification 2'),
                     '3131': ('depuração e deslig. 2a', 'brown stock screening and delignification 2a'),
                     '3132': ('depuração e deslig. 2b', 'brown stock screening and delignification 2b'),
                     '3140': ('branqueamento 2', 'bleaching 2'), '3141': ('branqueamento 2a', 'bleaching 2a'),
                     '3142': ('branqueamento 2b', 'bleaching 2b'), '3240': ('secagem de pasta 2', 'pulp drying 2'),
                     '3241': ('depuração 2a', 'bleached stock screening 2a'),
                     '3242': ('depuração 2b', 'bleached stock screening 2b'), '3243': ('secagem 2a', 'drying machine 2a'),
                     '3244': ('secagem 2b', 'drying machine 2b'), '3245': ('enfardamento', 'baling'),
                     '3246': ('depósito','bale storage'), '3247': ('depósito', 'wire and paper storage')}
            areas = {'312':'Cooking II', '313':'Brown Stock Screening and Delignification II',
                     '314':'Bleaching II'}
            revision = {'Preliminar':(' PR ', 'preliminary'), 'Para Aprovação':(' FA ', 'for approval'),
                        'Para Informação':(' FI ', 'for information'), 'Para Comentários':(' CO ', 'for comments'),
                        'Liberado para Execução':(' RE ','released for execution'),
                        'Liberado para Detalhamento':(' RD ', 'released for detailing'),
                        'Conforme Construído':(' AB ', 'as built'), 'Cancelado':(' CA ','canceled'),
                        'Certificado':(' ', 'certified')}
            greendocs_data = key_filter(response_doc, ('Nome_Documento', 'Numero_do_cliente', 'Numero_Revisao',
                                                       'Titulo_Doc_Projeto', 'TAG', 'Finalidade_do_documento'))
            greendocs_data['Numero_Revisao'] = f"{int(greendocs_data['Numero_Revisao'])}"
            if greendocs_data.get('Numero_do_cliente'):
                greendocs_data['Arquivos'] = greendocs_data['Numero_do_cliente']
                number = greendocs_data['Numero_do_cliente']
            else:
                #Só verifica Titulo e Titulo_Doc_Projeto se tiver número do cliente
                #Se não tem utiliza o numero padrão.
                greendocs_data['Arquivos'] = greendocs_data['Nome_Documento']
                number = '0000'
            greendocs_data['Emissao_Inicial'] = 'emissão inicial'
            if ext == '.dwg':
                #dwg não verifica o titulo do projeto no documento
                greendocs_data['Finalidade_do_documento'] = revision.get(greendocs_data['Finalidade_do_documento'], ('',''))[0]
                del greendocs_data['Titulo_Doc_Projeto']#response_doc['Tipo_de_documento']
                if 'ISO' in greendocs_data['Nome_Documento']:
                    greendocs_data['Titulo'] = ('projeto star - fiber line', 'projeto star - comum')
                else:
                    greendocs_data['Titulo'] = (f'projeto star - {ilhas.get(number[:4], ("", ""))[0]}', 'projeto star - comum')
            else:
                greendocs_data['Finalidade_do_documento'] = revision.get(greendocs_data['Finalidade_do_documento'], ('',''))[1]
                greendocs_data['Titulo_Doc_Projeto'] = f'{number[:3]} - {number[:3]} - {areas.get(number[:3], "")}'
                greendocs_data['Titulo'] = (f'{number[:4]} - {ilhas.get(number[:4], ("", ""))[1]}', f'{number[:4]} - common')
            if number == '0000':
                del greendocs_data['Titulo_Doc_Projeto']
                del greendocs_data['Titulo']
        #Utiliza caixa baixa em todos os textos.
        for key in greendocs_data:
            if not greendocs_data[key]:
                greendocs_data[key] = '-'
            elif type(greendocs_data[key]) == str:
                greendocs_data[key] = greendocs_data[key].lower().replace('  ', ' ')
            else:
                greendocs_data[key] = [x.lower().replace('  ', ' ') if x else '-' for x in greendocs_data[key]]
        # Campos para cadastro do documento.
        meta = {'nome_doc':response_doc['Nome_Documento'],
                'rev':response_doc['Numero_Revisao'],
                'os_doc':response_doc.get('Numero_da_OS', 'not found'),
                'disciplina':response_doc.get('Disciplina', '-'),
                'tipo_doc':response_doc.get('Tipo_de_documento', '-'),
                'nome_atividade':response_doc.get('NomeAtividade')}
        return greendocs_data, meta

    def text_from_file(self, file):
        """
        Converte o formato do arquivo para obter o texto.

        Parameters
        ----------
        file : str
            Caminho do arquivo.

        Raises
        ------
        Exception
            Em caso do formato do arquivo não seja suportado.

        Returns
        -------
        text_data : str
            Texto obtido.

        """
        CoInitialize()
        base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
        poppler_path = ospath.join(base_dir, 'poppler-0.68.0', 'bin')
        pytesseract.tesseract_cmd = ospath.join(base_dir, 'Tesseract-OCR', 'tesseract.exe')
        text_data = ''
        if '.dwg' in file.lower():
            base_name = ospath.splitext(ospath.basename(file))[0]
            file = copyfile(file,  file.replace(file[-4:], 'bk'+file[-4:]))
            try:
                dsapp = Dispatch('DraftSight.Application')
            except:
                pass
            #dsapp.AbortRunningCommand()
            #dsapp.Visible = False
            dsdoc = dsapp.OpenDocument2(file, 0, 0)#Default, Default.
            name_list = [x.Name for x in dsdoc.GetSheets()[:2]]
            for name in name_list:
                #Obtem o texto do layout se existir, se não obtem o texto do modelo.
                dsdoc.GetSheet(name).Activate()
                text_manager = dsdoc.GetTextStyleManager()
                # Aplica o estilo em todos os textos
                for text_type in text_manager.GetTextStyles():
                    text_type.Activate()
                    text_type.Height = 3.5
                    text_type.Spacing = 0.95
                    text_type.Font = 'Arial'
                # alterar todos os textos para o text_type
                settings = dsapp.GetPrintManager()
                settings.SetSheets([name])
                settings.Printer = 'PDF'
                settings.Quality = 2  # Normal 300dpi
                settings.PaperSize = 'ISO_expand_A1_(841.00_x_594.00_MM)'
                settings.SetPrintMargins(2, 2, 2, 2)#Pode dar problema na área de impressão
                settings.Orientation = 0  # Portrait
                settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
                # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
                settings.ScaleToFit = True
                settings.PrintOnCenter = True
                settings.PrintSheetLast = True
                settings.HideGeometryOnSheet = False
                pdf_file = file.replace(file[-4:], f"_{name}.pdf")
                settings.PrintOut(1, pdf_file)  # N copies.
                #Recupera os textos por OCR
                pages = convert_from_path(pdf_file, poppler_path=poppler_path)
                remove(pdf_file)
                for page in pages:
                    #Só utiliza a primeira página do pdf
                    jpg_file = pdf_file.replace('.pdf', '.jpg')
                    page.save(jpg_file, "JPEG")
                    break
                #Imagem com 4677x6622 (YxX), A1 Expandido com 300dpi
                img = Image.open(jpg_file).convert('L')  # Para converter imagem em PB
                img = array(img)
                remove(jpg_file)
                #Considera valor menor de 220 como zero e maior igual que 220 como 1
                #Faz a busca pela posição da segunda passagem por zero da direita para a esquerda.
                xf = 6622
                c = 0
                for i in range(6622, 3312, -1):
                    #Faz a verificação da passagem por zero em um vetor 5x1
                    if img[3505:3510, i].sum() < 220 * 5 and img[3505:3510, i - 1].sum() >= 220 * 5:
                        c += 1
                    if c == 2:
                        xf = i
                        break
                #Faz a busca pela posição da segunda passagem por zero de cima para baixo.
                yi = 4677
                c = 0
                for j in range(0, 2338, 1):
                    #Faz a verificação da passagem por zero em um vetor 1x5
                    if img[j, 4960:4965].sum() < 220 * 5 and img[j - 1, 4960:4965].sum() >= 220 * 5:
                        c += 1
                    if c == 2:
                        yi = j
                        break
                #Faz a busca pela posição da terceira passagem por zero da direita para a esquerda.
                xi = 0
                c = 0
                for value1, value2 in [(-15, -10), (10, 15)]:
                    for i in range(xf - 5, 3312, -1):
                        #Faz a verificação da passagem por zero em um vetor 5x1
                        if img[yi + value1:yi + value2, i].sum() < 220 * 5 and img[yi + value1:yi + value2, i - 1].sum() >= 220 * 5:
                            c += 1
                        if c == 1:
                            xi = i
                            break
                    if xi:
                        break
                yf = 4677
                # Seleção de área especial para isométrico
                if 'ISO' in file:
                    # Faz a busca de cima para baixo pela posição da parte superior da legenda.
                    a = 5#Área de busca
                    pct = 0.70#Porcentagem da área em branco.
                    yi = 4677
                    c = 0
                    for j in range(2338, 4677, 1):
                        # Faz a verificação da passagem por zero em torno de xi
                        if img[j-a:j+a+1, xi-a:xi+a+1].sum() < pct * 255 * (2*a+1)**2:
                            c += 1
                        if c == 1:
                            yi = j
                            break
                    xi = 0
                # print(xf, xi, yf, yi)
                img = img[yi:yf, xi:xf]
                try:
                    text_data = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '')
                except:
                    text_data = ''
                if text_data:
                    break
            #Fecha o documento que está aberto.
            dxf_file = file.replace(file[-4:], '.dxf')
            dsdoc.SaveAs2(dxf_file, 25, True)  # R2013_ASCII_DXF
            dsapp.CloseDocument(dxf_file, False)
            #Fecha todos os documentos que tem o mesmo nome básico.
            time_close = time()
            done = False
            while True:
                doc_list = dsapp.GetDocuments()
                dtime = time() - time_close
                if not doc_list or dtime > 30 or done:
                    break
                done = True
                if type(doc_list) != list:
                    doc_list = [doc_list]
                for close_this in doc_list:
                    close_this = close_this.GetPathName()
                    if close_this:
                        if base_name in close_this:
                            dsapp.CloseDocument(close_this, False)
                            done = False
            remove(file)
            text_data += '\n\n'
            #Recupera os textos pelo dxf
            doc = readfile(dxf_file)
            for block in doc.blocks:
                text_data += f'{block.name}\n'
                for search in block.query('TEXT'):
                    text_data += f'{search.dxf.text}\n'
                for search in block.query('ATTDEF'):
                    text_data += f'{search.dxf.tag} {search.dxf.text}\n'
                for search in block.query('ATTRIB'):
                    text_data += f'{search.dxf.tag} {search.dxf.text}\n'
                for attrib in block.query('INSERT'):
                    for search in attrib.attribs:
                        text_data += f'{search.dxf.tag} {search.dxf.text}\n'
            remove(dxf_file)
        elif '.xls' in file:
            #Texto do xlsx, xls.
            file = copyfile(file, file.replace('.xls', 'bk.xls'))
            pd_wb = ExcelFile(file)
            pd_sheet = pd_wb.parse(sheet_name=0).fillna('').astype(str)
            text_data = ''
            for index, row in pd_sheet.iterrows():
                sub_text = ''
                for ind, value in row.iteritems():
                    if value:
                        sub_text += f'{value} '
                if sub_text:
                    sub_text = sub_text.strip()+'\n'
                    text_data += sub_text
            pd_wb.close()
            remove(file)
        elif '.doc' in file:
            #Texto do doc, docx.
            file = copyfile(file, file.replace(file[-5:], '.zip'))
            path = file.replace('.zip', '')
            mkdir(path)
            with ZipFile(file) as myzip:
                myzip.extractall(path)
            remove(file)
            file = path
            for sub in ('word', 'embeddings', 'Microsoft_Excel_Worksheet.xlsx'):
                if sub in listdir(file):
                    file = ospath.join(file, sub)
            text_data = ''
            if '.xls' in file:
                pd_wb = ExcelFile(file)
                pd_sheet = pd_wb.parse(sheet_name=0).fillna('').astype(str)
                text_data = ''
                for index, row in pd_sheet.iterrows():
                    sub_text = ''
                    for ind, value in row.iteritems():
                        if value:
                            sub_text += f'{value} '
                    if sub_text:
                        sub_text = sub_text.strip()+'\n'
                        text_data += sub_text
                pd_wb.close()
            rmtree(path)
        elif '.pdf' in file:
            #Texto do pdf.
            file = copyfile(file, file.replace('.pdf', 'bk.pdf'))
            pdf_file = open(file, 'rb')
            read_pdf = PdfFileReader(pdf_file)
            page = read_pdf.getPage(0)
            text_data = page.extractText()
            pdf_file.close()
            remove(file)
        else:
            raise Exception('Erro 8')
        #Deixa todos os textos em caixa baixa.
        text_data = text_data.strip().lower()
        return text_data

    def data_from_file(self, file, templates):
        """
        Converte o formato do arquivo para obter o dicionário.

        Parameters
        ----------
        file : str
            Caminho do arquivo.
        template : list
            Lista de templates que serão utilizados para a verificação.

        Raises
        ------
        Exception
            Em caso do formato do arquivo não seja suportado.

        Returns
        -------
        data_file : dict
            Dicionário com os textos obtidos.
        template_out : str
            Número do template encontrado no documento.

        """
        base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
        pytesseract.tesseract_cmd = ospath.join(base_dir, 'Tesseract-OCR', 'tesseract.exe')
        template_out = None
        # Converte os arquivos.
        ext = ''
        if '.dwg' in file.lower():
            # Converte dwg em pdf.
            file = copyfile(file, file.replace(file[-4:], '_bk' + file[-4:]))
            file = dwg_to_pdf(file)[0]
            ext = 'dwg'
        elif '.docx' in file:
            # Converte doc e docx em pdf.
            file = copyfile(file, file.replace('.docx', '_bk.docx'))
            file = convert_docx_pdf(file)
            ext = 'docx'
        # Obtém os dados
        if '.xlsx' in file:
            # Busca as posições pelo nome do template.
            for template in templates:
                # Verifica se é um template de células.
                cells = models.TbCells.objects.filter(cells_id__template_nome=template)
                if cells:
                    # Verifica se o template tem o atributo de id template cadastrado.
                    template_atributo = cells.filter(cells_atributo='Id_Template')
                    if template_atributo:
                        file = copyfile(file, file.replace('.xlsx', '_bk.xlsx'))
                        pyxl_wb = load_workbook(file)
                        template_atributo = template_atributo[0]
                        pyxl_sheet = pyxl_wb[template_atributo.cells_plan]
                        text = pyxl_sheet[template_atributo.cells_cel].value.lower().replace('  ', ' ')
                        # Verifica se o número do template está correto.
                        if template.lower() in text:
                            template_out = template
                            file_data = {}
                            for cell in cells:
                                # Adiciona os dados obtidos no dicionário.
                                pyxl_sheet = pyxl_wb[cell.cells_plan]
                                text = pyxl_sheet[cell.cells_cel].value.lower().replace('  ', ' ')
                                if cell.cells_atributo == 'Elaborador_do_documento':
                                    # Converte as siglas no nome do usuário.
                                    person = TbPerson.objects.filter(tb_per_initials=text)
                                    if person:
                                        text = person[0].tb_per_name.lower()
                                if file_data.get(cell.cells_atributo):
                                    file_data[cell.cells_atributo].append((cell.id, text))
                                else:
                                    file_data[cell.cells_atributo] = [(cell.id, text)]
        elif '.pdf' in file:
            # Busca os cortes pelo nome do template.
            for template in templates:
                # Verifica se é um template de cortes.
                crops = models.TbCrops.objects.filter(crop_id__template_nome=template)
                if crops:
                    # Verifica se o template tem o atributo de id template cadastrado.
                    template_atributo = crops.filter(crop_atributo='Id_Template')
                    if template_atributo:
                        # obtém a imagem do pdf.
                        file = copyfile(file, file.replace('.pdf', '_bk.pdf'))
                        jpg_path = convert_pdf_jpeg(file, last_page=2)
                        for jpg_file in jpg_path:
                            img = Image.open(jpg_file).convert('L')  # Para converter imagem em PB
                            img = array(img)
                            max_y, max_x = img.shape
                            if ext == 'dwg':
                                # O dwg pode ter mais de uma aba, a aba é identificada pelo template.
                                for j in range(21):
                                    slice_sum = 1*(img[j, :] > 0).sum()
                                    # Verifica se a linha é 90% preta
                                    if slice_sum < max_x*0.1:
                                        # Para se a linha for 90% preta
                                        break
                                for i in range(21):
                                    slice_sum = 1*(img[:, i] > 0).sum()
                                    # Verifica se a linha é 90% preta
                                    if slice_sum < max_x*0.1:
                                        # Para se a linha for 90% preta
                                        break
                                # Se i e j forem menores que 20 então é um template.
                                if i < 20 and j < 20:
                                    break
                            else:
                                # se não for um dwg então pega a primeira imagem.
                                break
                        # Verifica se o número do template está correto.
                        template_atributo = template_atributo[0]
                        slice_img = img[template_atributo.crop_y1:template_atributo.crop_y2,
                                    template_atributo.crop_x1:template_atributo.crop_x2]
                        text = image_to_string(slice_img, lang='por',
                                               config='--psm 3 --oem 1').replace('\n', ' ').lower().replace('  ', ' ')
                        if template.lower() in text:
                            template_out = template
                            file_data = {}
                            for crop in crops:
                                # Adiciona os dados obtidos no dicionário.
                                slice_img = img[crop.crop_y1:crop.crop_y2, crop.crop_x1:crop.crop_x2]
                                text = image_to_string(slice_img, lang='por',
                                                       config='--psm 3 --oem 1').replace(' \n\n', '').lower().replace('  ', ' ')
                                if crop.crop_atributo == 'Elaborador_do_documento':
                                    # Converte as siglas no nome do usuário.
                                    person = TbPerson.objects.filter(tb_per_initials=text)
                                    if person:
                                        text = person[0].tb_per_name.lower()
                                if file_data.get(crop.crop_atributo):
                                    file_data[crop.crop_atributo].append((crop.id, text))
                                else:
                                    file_data[crop.crop_atributo] = [(crop.id, text)]
        else:
            raise Exception('Erro 8')
        return file_data, template_out

    def get_status(self, nome_doc):
        """
        Faz uma busca no greendocs pelo nome_doc e tipo_item, ao final retorna o status do documento.

        Parameters
        ----------
        nome_doc : str
            nome do documento pelo código A1.

        Returns
        -------
        status : str
            Ultimo status do robodoc para o documento
        text : str
            Ultima observação do robodoc para o documento

        """
        url = f"https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={self.tipo_item}"
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        if request1.reason != 'OK':
            raise Exception(f'Erro 9')
        response_doc = request1.json()
        key = 'Resumo_da_Critica'
        if self.tipo_item == 30024:
            key = 'Observacao'
        status = response_doc['Status']
        text = response_doc[key]
        return status, text

    def filter_str(self, text, sub):
        """
        Retorna o texto entre duas strings.

        Parameters
        ----------
        text : str
            Texto completo que será cortado.
        sub : list
            Lista contendo a primeira e a última substring. [(first, last)]

        Returns
        -------
        ftext : str
            Texto filtrado ou parte do texto original caso não encontre alguma substring.

        """
        ftext = text
        for first, last in sub:
            #Verifica a primeira sub.
            st= 0
            if first:
                if first in ftext:
                    st = ftext.index(first)+len(first)
            #Verifica a última sub.
            nd = None
            if last:
                if last in ftext:
                    nd = ftext.index(last)
            ftext = ftext[st:nd]
        return ftext

    def get_text_error(self, file_data, greendocs_data, file, template=None):
        """
        Faz uma varredura no dicionário fornecido verificando se cada valor está no texto,
        inclui o erro a lista caso o valor não seja encontrado.

        Parameters
        ----------
        file_data : str, dict
            Informações do documento em forma de string ou dicionário.
        greendocs_data : dict
            Dicionário com as informações do greendocs.
        file : str
            Caminho do arquivo.
        template : str, optional
            Número do template que será utilizado para a verificação.

        Raises
        ------
        Exception
            Caso o ambiente não tenha sido mapeado.

        Returns
        -------
        text_error : dict
            Dicionário contendo código do erro e texto.

        """
        #Erros fornecidos pela documentação
        erros = {
            30083:
                {'Numero_Fornecedor':(23, ('A numeração do projeto e do fornecedor deve ser a mesma '
                                           'no cadastro e no documento;')),
                 'Revisao_do_Fornecedor':(29, ('A revisão do projeto e do fornecedor deve ser a mesma '
                                               'no cadastro e no documento;')),
                 'Subtitulo':(34, 'O subtítulo no documento deve ser o mesmo da GRDT;'),
                 'Titulo':(44, 'O título no documento deve ser o mesmo previsto na LD e no cadastro do sistema;'),
                 'Ilha_AreaSubarea':(1, 'A codificação da área deve seguir conforme descrito na LD;'),
                 'Nome_Documento':(2, 'A nomenclatura da área deve seguir conforme descrito na LD;'),
                 'Tipo_de_Documento':(43, 'Preencher o tipo documental no documento conforme indicação na LD;'),
                 'Numero_Revisao':(29, 'A revisão do projeto e do fornecedor deve ser a mesma no cadastro e no documento;'),
                 'Unidade':(21, 'Em projeto na legenda preencher Três Barras Expansion Project;'),
                 'Finalidade_de_Emissao':(18, ('A finalidade do cadastro e no documento estão divergentes, '
                                               'verificar a correta e fazer alteração;')),
                 'NomeDownload':(14, 'Documento carregado não corresponde à numeração do cadastro;'),
                 'Emissao_Inicial':(13, ('O preenchimento padrão da descrição da revisão "0" é EMISSÃO INICIAL, '
                                         'outras informações devem ser inseridas nas notas;'))
                 },
            30024:
                {'Nome_Documento':(11, 'Documento carregado não corresponde à numeração do cadastro;'),
                 'Titulo_Doc_Projeto':(17, 'O subtítulo no documento deve ser o mesmo no greendocs;'),
                 'Numero_do_cliente':(13, 'A numeração deve ser a mesma no cadastro e no documento '),
                 'Arquivos':(4, 'O padrão do arquivo eletrônico não foi reconhecido;'),
                 'Numero_Revisao':(14, 'A revisão deve ser a mesma no cadastro e no documento;'),
                 'Emissao_Inicial':(10, ('O preenchimento padrão da descrição da revisão "0" é EMISSÃO INICIAL, '
                                         'outras informações devem ser inseridas nas notas;')),
                 'Titulo':(2, 'O campo área está divergente da área indicada na numeração;'),
                 'TAG':(21, 'A informação da TAG deve ser o mesmo no greendocs;'),
                 'Finalidade_do_documento':(5, 'Indicar a mesma finalidade documento e cadastro;')
                }
                }
        text_error = {}
        tipo_erros = erros.get(self.tipo_item)
        if template:
            #{id: (descrição, valor esperado, campo, valor encontrado)}
            # Verifica os campos encontrados do greendocs com os campos encontrados no documento,
            # utilizando o template informado.
            for key in greendocs_data:
                if file_data.get(key):
                    for index, text in file_data[key]:
                        if greendocs_data[key] not in text:
                            text_error.update({index:(f'{key} está diferente do cadastro.', greendocs_data[key], key, text)})
                            break
        elif tipo_erros:
            rev = int(greendocs_data.get('Numero_Revisao', 0))
            for key in greendocs_data:
                erro = False
                if self.tipo_item == 30083:
                    if key == 'NomeDownload':
                        #Verifica se o nome do arquivo está certo
                        if greendocs_data['NomeDownload'] not in file.lower():
                            erro = True
                    else:
                        #Verifica se o valor está no documento.
                        if greendocs_data[key] not in file_data:
                            erro = True
                elif self.tipo_item == 30024:
                    if key == 'Arquivos':
                        # Verifica se o nome do arquivo está certo
                        if greendocs_data[key] not in file.lower():
                            erro = True
                    elif key == 'Finalidade_do_documento':
                        #Seleciona o texto que contém a finalidade.
                        fin_str = self.filter_str(file_data.replace('\n', ' '),
                                             [('rev.', None), (f' {rev} ', None)])
                        ind_str = -1
                        for i in range(6):
                            ind_str = fin_str.index(' ', ind_str+1)
                        if greendocs_data[key] not in fin_str[:ind_str+1]:
                            erro = True
                    elif key == 'Numero_Revisao':
                        # Seleciona o texto que contém o número da revisão.
                        if '.dwg' in file:
                            rev_str = self.filter_str(file_data, [('review', None)])
                        else:
                            rev_str = self.filter_str(file_data, [('rev.', 'andritz')])
                        rev_str = [int(x) if x.isdigit() else x for x in rev_str.replace('\n', ' ').split(' ')]
                        if int(greendocs_data[key]) not in rev_str:
                            erro = True
                    elif key == 'Titulo' and greendocs_data['Numero_do_cliente']:
                        # Só verifica o titulo se tiver numero do cliente.
                        #Verifica se o titulo é comum ou outro.
                        if greendocs_data[key][0] not in file_data and greendocs_data[key][1] not in file_data:
                            erro = True
                    elif key == 'Titulo_Doc_Projeto' and greendocs_data['Numero_do_cliente']:
                        #Só verifica o titulo do documento do projeto se tiver numero do cliente.
                        if greendocs_data[key] not in file_data:
                            erro = True
                    else:
                        # Verifica se o valor está no documento.
                        if greendocs_data[key] not in file_data:
                            erro = True
                if erro:
                    #Tupla contendo o erro e o valor esperado conforme greendocs.
                    index, desc = tipo_erros.get(key)
                    text_error.update({index: (desc, greendocs_data[key], key, '-')})
        return text_error

    def put_text(self, text_error, nome_doc, rev, file_name, clear):
        """
        Atualiza o campo de revisão da crítica.

        Parameters
        ----------
        text_error : dict
            Dicionário contendo código do erro e texto.
        nome_doc : str
            nome do documento pelo código A1.
        rev : int
            Número da revisão atual.
        file_name : str
            Nome do documento para o campo observação.
        clear : str
            Opção para apagar o campo status e o campo observação.
            caso Clear apaga tudo, caso First apaga a primeira vez,
            caso Last concatena a observação e mantém o status de maior prioridade.

        Raises
        ------
        Exception
            Caso exista alguma falha no upload.

        Returns
        -------
        reason : str
            Resposta da requisição ao greendocs.
        status : str
            Status da verificação do documento.

        """
        text = ''
        if 0 not in text_error:
            #Agrupa todos os campos.
            for value in text_error.values():
                text += value[2]+'\n'
            #Se tem texto então tem erro. status = mensagem
            if text:
                status = "Não Conforme"
            else:
                status = "Verificação OK"
        else:
           status = 'Falhou'
           text = text_error[0][0]
        # Atualiza os dados do documento
        text = text.strip().replace('"', "'")
        if clear == 'First':
            text = f'{file_name} : {status}'
        elif clear == 'Last':
            # Pega o status e a descrição dos erros que estão no greendocs
            status_gdocs, desc_gdocs = self.get_status(nome_doc)
            # Concatena a descrição do erro
            text = f'{desc_gdocs}\n\n{file_name} : {status}'
            # Mantém o status de maior prioridade Falhou > Não Conforme > Verificação OK
            if status_gdocs == 'Falhou' or status == 'Falhou':
                status = 'Falhou'
            elif status_gdocs == 'Não Conforme' or status == 'Não Conforme':
                status = 'Não Conforme'
            else:
                status = 'Verificação OK'
        #Remove os espaços no inicio e no fim, substitui aspas duplas por aspas simples para conseguir inserir o texto.
        campos = f'"Observacao":"{text}","Status":"{status}","IA_VERIFICOU":"True"'
        url = (f'https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}'
               f'&TipoItem={self.tipo_item}&RevisaoDocumento={rev}&Campos=' '{'+campos+'}')
        request1 = put(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'PUT', DEVEL)
        if request1.reason != 'OK':
            raise Exception('Erro 10')
        reason = 'Campos do greendocs atualizados'
        if request1.reason == 'OK':
            reason = f'{reason} com sucesso.'
        else:
            reason = f'{reason} sem sucesso.'
        return reason, status

    def robodoc_emails(self, message_text, email_to, subject):
        """
        Envia o email para o endereço informado com o texto passado.

        Parameters
        ----------
        message_text : str
            Texto que será adicionado no corpo do email.
        email_to : list
            Lista com os endereços de email que receberão a mensagem.
        subject : str
            Mensagem que será exibida no título.
        """
        print(f'Está enviando email: \n\n{subject} \n\n {message_text}')
        message = MIMEMultipart()
        env_email = email_documentacao#'robodoc@a1.com.br'
        if self.send_email:
            message["To"] = ', '.join(email_to)
            email_to.append(env_email)
            emails = email_to
        else:
            emails = env_email
        message["From"] = env_email
        message["Subject"] = subject
        message['CC'] = env_email
        message['Organization'] = 'A1 Engenharia'
        message['Auto-Submitted'] = 'Yes'
        message['X-Auto-Response-Suppress'] = 'OOF, DR, NDR, RN, NRN'
        message['Precedence'] = 'bulk'
        message['X-A1-App'] = f'Robodoc v{self.tool_version}'
        message['Date'] = strftime("%a, %d %b %Y %H:%M:%S %z")
        message.attach(MIMEText(message_text, "html"))  # Anexa a mensagem ao e-mail
        corpo = message.as_string()

        s = smtplib.SMTP('smtp.office365.com', 587)
        s.ehlo()
        s.starttls()
        s.ehlo()
        s.login(email_documentacao, password_email_documentacao)
        try:
            s.send_message(message)
            s.close()
        except smtplib.SMTPRecipientsRefused:
            return

        # with smtplib.SMTP("smtp.a1.ind.br", 25) as server:
        #     server.sendmail(env_email, emails, corpo.encode('utf-8'))
        #     server.quit()

    def check_files(self, user, auto_check):
        """
        Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
        ao final retorna um relatório do que foi revisado.

        Parameters
        ----------
        user : dict
            Dicionário contendo as informações do usuário como username, name e initials
        auto_check : bool
            Opção para verificar automáticamente, caso True verifica os documentos me pendência.

        """
        elapsed_time0 = time()
        # Cria a lista de documentos
        list_docs = self.get_docs(auto_check)
        # Faz a verificação se existir documentos.
        ratio_ok, ratio_error, ratio_fail = 0, 0, 0
        report_list = list()
        if list_docs:
            # Inicia o relatório no banco de dados.
            if self.__task:
                report_id = new_report(self.tool_name, self.tool_version, self.ambiente, self.request.id, user['username'],
                                       f'verify {self.projeto} {self.tipo_item}')
                # Faz a verificação em cada documento.
            else:
                report_id = 0
            if auto_check:
                report_list.append('Verificação finalizada dos documentos que estavam na atividade '
                               f'verificação da documentação até {strftime("%H:%M:%S %d/%m/%Y")} '
                               'e que ainda não foram verificados em um intervalo de 20min '
                               'pela versão atual da ferramenta<br><br>')
            else:
                report_list.append('Verificação finalizada dos documentos carregados. <br><br>')
            tam = len(list_docs)
            arq = 1
            for file, nome_doc, clear in list_docs:
                print(f'[RoboDoc] Verificação do arquivo {file}')
                time0 = timezone.localtime(timezone.now())
                c = 0
                if self.__task:
                    self.new_progress(6)
                    # Busca os dados no documento.
                    c = self.update_progress(c, f'Arquivo {arq} de {tam}, obtendo as informações do documento.')
                nome_doc = self.update_nome_doc(nome_doc)
                # Obtém todos os nomes de templates com base no número a1.
                codes = nome_doc.split('-')
                template = f'{codes[0]}-{codes[1]}'
                templates = [x.template_nome for x in
                             models.TbTemplates.objects.filter(template_nome__startswith=template)]
                # Obtém o número do template pelo documento.
                template = None
                err = ''  # Erro padrão nulo
                try:
                    if templates:
                        file_data, template = self.data_from_file(file, templates)
                        text_error = {}
                        if not template:
                            raise Exception('O número do template não foi encontrado.')
                    else:
                        file_data, text_error = self.text_from_file(file), {}
                except Exception as err:
                    file_data, text_error = None, {0: (str(err), '', 'erro interno', '')}
                    msg_err = f'O RoboDoc não foi capaz de identificar informações dentro do arquivo {file} \n' \
                              f'E apresentou o seguinte erro: \n {err}.'
                    self.robodoc_emails(msg_err, ['ct@a1.com.br'], '[RoboDoc] Erro interno durante leitura de dados')

                # Busca os dados no greendocs.
                if self.__task:
                    c = self.update_progress(c, f'Arquivo {arq} de {tam}, obtendo as informações do greendocs.')
                ext = ospath.splitext(file)[-1].lower()
                greendocs_data, meta = self.get_response(nome_doc, ext, template)
                # Compara os dados do greendocs com o documento.
                if self.__task:
                    c = self.update_progress(c, f'Arquivo {arq} de {tam}, verificando se existem erros.')
                # Remove o id template.
                if type(file_data) is dict:
                    if file_data.get('Id_Template'):
                        file_data.pop('Id_Template')
                if greendocs_data.get('Id_Template'):
                    greendocs_data.pop('Id_Template')
                if not text_error:
                    if file_data:
                        text_error = self.get_text_error(file_data, greendocs_data, file, template)
                    else:
                        text_error = {0: ('Nenhuma informação foi encontrada dentro do arquivo.', '', 'erro interno', '')}
                        # Avisa por email que houve erro interno
                        msg_err = f'O RoboDoc não foi capaz de identificar informações dentro do arquivo {file} \n\n' \
                                  'E não apresentou erros de excessões durante o processo, verifique o log em:' \
                                  'C:/A1Fer/htdocs/a1ferramentas/weba1/logs'
                        self.robodoc_emails(msg_err, ['ct@a1.com.br'], '[RoboDoc] Erro interno na leitura de dados')
                if self.__task:
                    c = self.update_progress(c, f'Arquivo {arq} de {tam}, atualizando os campos do greendocs.')
                if self.put_info:
                    reason, status = self.put_text(text_error, meta['nome_doc'], meta['rev'], ospath.basename(file), clear)
                else:
                    if not text_error:
                        status = 'Verificação OK'
                    elif 0 in text_error:
                        status = 'Falhou'
                    else:
                        status = 'Não Conforme'
                    reason = 'Função para atualizar os campos do greendocs está desabilitada'
                if self.__task:
                    c = self.update_progress(c, f'Arquivo {arq} de {tam}, anexando os dados ao email.')
                report_text = ''
                # {id: (descrição, valor esperado, campo, valor encontrado)}
                for x in text_error:
                    report_text += f'   ● <strong> {x} </strong>: {text_error[x][2]} ' \
                                   f'<br> <strong> referência </strong>: {text_error[x][1]}<br>'
                report_text = f'<strong> Data </strong>: {strftime("%H:%M:%S %d/%m/%Y")}<br>'\
                               f'<strong> Nome Documento </strong>: {meta["nome_doc"]}<br>'\
                               f'<strong> Arquivo </strong>: {ospath.basename(file)}<br>'\
                               f'{report_text}' f'<br>'\
                               f'<strong> Info </strong>: {reason}<br>' f'<br>{"-"*150}<br><br>'
                report_list.append(report_text)
                if self.__task:
                    c = self.update_progress(c, f'Arquivo {arq} de {tam}, cadastrando os dados no banco.')
                # Cadastro no banco de dados.
                dtime = timezone.localtime(timezone.now()) - time0
                if self.__task:
                    print("meta dados ",meta['os_doc'])
                    new_document(report_id, ext, meta['nome_doc'], file, meta['os_doc'], status, reason, meta['disciplina'],
                                 meta['tipo_doc'], meta['nome_atividade'], meta['rev'], dtime, text_error)

                if status == 'Verificação OK':
                    ratio_ok += 1
                elif status == 'Não Conforme':
                    ratio_error += 1
                else:
                    ratio_fail += 1
                # Para o processo após 15min de verificação automática.
                elapsed_time = time() - elapsed_time0
                if elapsed_time > 900 and auto_check:
                    tam = arq
                    break
                arq += 1
            # Atualiza as informações do report.
            ratio_ok /= tam
            ratio_error /= tam
            ratio_fail /= tam
        else:
            return 'Done'

        if self.__task:
            update_report(report_id, tam, ratio_ok, ratio_error, ratio_fail)
        # Manda o email para a documentação com o report.
        self.robodoc_emails(report_list, ['documentos@a1.com.br'], '[RoboDoc] Verificação de Documentos')
        return 'Done'

    def doc_info(self, nome_doc, projeto_, tipo_item_):
        """
        Faz uma busca no greendocs pelo nome_doc e tipo_item, ao final retorna o número da última revisão e o nome da atividade.

        Parameters
        ----------
        nome_doc : str
            nome do documento pelo código A1.

        Returns
        -------
        nome_doc : str
            Atualiza o nome do documento.
        num_rev : int
            Número da última revisão.
        nome_atividade : str
            Nome externo da atividade.
        num_os : str
            Numero da OS do documento.
        disciplina : str
            Disciplina do documento.
        tipo_doc : str
            Tipo do documento.

        """
        str_requests = '=================================================================== NOVA REQUISIÇÃO DE DOCUMENTOS ===================================================================<BR>'
        # Verifica se o nome do documento está correto.
        url = f"https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item_}"
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        str_requests += 'GET -> '
        str_requests += url
        # Verifica se o nome do documento não está no numero do cliente, na tag ou no Nome original.
        if not request1.ok:
            str_requests += '<br>DOCUMENTO NÃO ENCONTRADO<br>'
            tipo_projeto = TbProjects.objects.filter(projeto_cod=projeto_)
            list_proj = []
            if tipo_projeto.exists():
                tipo_projeto = tipo_projeto[0]
                if tipo_projeto.tipo_pesquisa == 'NOME':
                    list_proj = [i.tb_idgreen_nome_campo for i in TbIdGreendocs.objects.filter(tb_idgreen_id_projeto=tipo_projeto) if i.tb_idgreen_nome_campo]
                elif tipo_projeto.tipo_pesquisa == 'ID':
                    list_proj = [i.tb_idgreen_number_id for i in TbIdGreendocs.objects.filter(tb_idgreen_id_projeto=tipo_projeto) if i.tb_idgreen_number_id]
            for key in list_proj:
                if str(key).isdigit():
                    campos = f'"L{key}":"0|_|{nome_doc}"'
                else:
                    campos = f'"{key}":"{nome_doc}"'
                url = (f"https://{self.ambiente}/api/v2/items?projeto={projeto_}&idTipoItem={tipo_item_}&"
                                "camposPesquisa={" + campos + "}")
                request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
                log_documentacao_request(url, 'GET', DEVEL)
                str_requests += 'GET -> '
                str_requests += url
                sleep(1)
                if request1.ok:
                    if request1.json():
                        response_doc = request1.json()
                        if type(response_doc) == list:
                            response_doc = response_doc[0]
                        nome_doc = response_doc.get('Nome_Documento')
                        str_requests += f'<br>REQUISICAO STATUS 200 Nome documento recebido {nome_doc}<br>'
                        str_requests += f'CORPO REQUISIÇÃO: {response_doc}<br><br>'
                        break
                    else:
                        str_requests += f'<br>REQUISICAO STATUS 200 MAS JSON VAZIO<br>'
                else:
                    str_requests += f'<br>REQUISICAO STATUS: {request1.status_code}<br>'
            str_requests += "AQUI TERMINOU AS REQUISIÇÕES COM OS IDS GREENDOCS<br>"
            url = f"https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item_}"
            request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
            log_documentacao_request(url, 'GET', DEVEL)
            str_requests += 'GET -> '
            str_requests += url
            print(request1.text)
        else:
            str_requests += '<br>DOCUMENTO ENCONTRADO<br>'
        # Falha na busca
        if not(request1.ok and request1.json()):
            str_requests += '<br>Requisição utilizando o nome documento foi feita porém não resultou em resultado -> ERRO 11!<br>'
            return '', '', '', '', '', '', False, 'Erro 11', str_requests
            # raise Exception('Erro 11')
        else:
            str_requests += f'<br>Body resposta: {request1.json()}<br>'
            str_requests += '<br>Requisição utilizando o nome documento DEU CERTO<br>'

        response_doc = request1.json()
        # Obtem o número da revisão pelo ID.
        url = f"https://{self.ambiente}/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}"
        request_id = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        str_requests += 'GET -> '
        str_requests += url
        if not request_id.ok:
            str_requests += F'<br>STATUS DA REQUISIÇÃO {request1.status_code} -> ERRO 12<br> '
            return '', '', '', '', '', '', False, 'Erro 12', str_requests
            # raise Exception('Erro 12')
        else:
            if not request_id.json():
                str_requests += F'<br>JSON VAZIO -> ERRO 12<br> '
                return '', '', '', '', '', '', False, 'Erro 12', str_requests
                # raise Exception('Erro 12')
        str_requests += '<br>Requisição utilizando ID REVISAO DEU CERTO<br>'
        num_rev = request_id.json()['Numero_Revisao']
        num_rev = str(num_rev).strip()
        if num_rev.isdigit():
            num_rev = int(num_rev)
            str_requests += f'<br>verifica a revisão que é numeral e converte para inteiro resultado : {num_rev}<br>'
        else:
            str_requests += f'<br>A revisão não estava como inteiro o que é problemático na hora de subir revisão: {num_rev}<br>'
            return '', '', '', '', '', '', False, 'Erro 13', str_requests
            # raise Exception('Erro 13')
        nome_doc = response_doc.get('Nome_Documento')
        nome_atividade = response_doc.get('NomeAtividade')
        num_os = response_doc.get('Numero_da_OS')
        disciplina = response_doc.get('Disciplina', '-')
        tipo_doc = response_doc.get('Tipo_de_documento', '-')
        str_requests += f'<br>Resultado FInal da função: NOME_DOC:{nome_doc}, NUM_REV:{num_rev}, NOME_ATIVIDADE:{nome_atividade}, NUM_OS:{num_os}, DISCIPLINA:{disciplina}, TIPO_DOC:{tipo_doc}<br>'
        return nome_doc, num_rev, nome_atividade, num_os, disciplina, tipo_doc, True, '-', str_requests

    def vefify_docs(self, user):
        obs = self.observacao
        dict_dir = self.return_dict_docs()
        dict_green_doc = self.get_info_docs()
        list_keys_docs = self.return_keys_search_docs_green()
        list_keys_docs.append('Nome_Documento')
        list_docs_green = list()
        tam = len(dict_dir)
        c = 0
        if self.__task:
            self.new_progress(tam)
            self.update_progress(c, 'Carregando arquivos')
        dict_docs_in_greendocs =dict()
        for key, nome_doc in dict_dir.items():
            name_file = key.split("\\")[-1]
            doc_is_in_green = False
            dict_docs_in_greendocs[name_file] = nome_doc
            for dict_doc in dict_green_doc:
                for key_doc in list_keys_docs:
                    if key_doc in dict_doc.keys():
                        print(dict_doc[key_greendocs_nome_documento])
                        if dict_doc[key_doc] == name_file:
                            list_docs_green.append((name_file, dict_doc, nome_doc, ))
                            dict_docs_in_greendocs.pop(name_file)
                            doc_is_in_green = True
                            break
                if doc_is_in_green:
                    break

        obj_req = create_new_request_doc(user['id_user'], self.projeto, self.tipo_item, obs)
        email_body = f'<strong>Requisição n° :{obj_req.pk}</strong><br>'
        for index_f, tuple_fil in enumerate(list_docs_green):
            name_file, dict_doc, list_files = tuple_fil
            if (key_greendocs_numero_os in dict_doc) and (key_greendocs_num_template in dict_doc):
                obj_so = TbServiceOrder.objects.filter(tb_so_num=dict_doc[key_greendocs_numero_os])
                obj_so = obj_so[first_element_queryset]
                obj_template = TbTemplates.objects.filter(template_os=obj_so.pk, template_nome=dict_doc[key_greendocs_num_template])
                if self.__task:
                    self.update_progress(index_f, f'Carregando arquivo {name_file}')
                if obj_template.exists():
                    obj_template = obj_template[first_element_queryset]
                    format_paper = obj_template.template_id_sheet.tmp_sheet_name
                    dict_config_printer = {'orientation': obj_template.template_id_sheet.tmp_sheet_land_prot,
                                           'x_len': obj_template.template_id_sheet.tmp_sheet_x_pdf_len,
                                           'y_len': obj_template.template_id_sheet.tmp_sheet_y_pdf_len,
                                           'paper_siz': obj_template.template_id_sheet.tmp_sheet_name_printer,
                                           'paper_name': obj_template.template_id_sheet.tmp_sheet_name,
                                           }
                    tx_conv_x = float(obj_template.template_id_sheet.tmp_sheet_x_pdf_len)/ float(obj_template.template_id_sheet.tmp_sheet_x_img_len)
                    tx_conv_y = float(obj_template.template_id_sheet.tmp_sheet_y_pdf_len)/ float(obj_template.template_id_sheet.tmp_sheet_y_img_len)
                    filter_all_crops = TbCrops.objects.filter(id_template=obj_template)
                    for index_files, file in enumerate(list_files):
                        #x_pdf_len, y_pdf_len, x_img_len, y_img_len = find_file_dimensions(file)
                        verification_body = list()
                        tmp_path = create_path()
                        temp_file = copy_temp_path(file)
                        path_pdf_file = file_to_pdf(temp_file, config_printer=dict_config_printer)
                        file_name_with_extention = str(file).split('\\')[-1]
                        if path_pdf_file != '':
                            file_pdf = open(path_pdf_file, 'rb')
                            input_pdf = PdfFileReader(file_pdf, strict=False)
                            input_pdf_x, input_pdf_y = input_pdf.getPage(0).cropBox.getUpperLeft()
                            verification_body = list()
                            img_file = path_for_error_img
                            for index_crops, obj_crop in enumerate(filter_all_crops):
                                output_pdf = PdfFileWriter()

                                try:
                                    p_x1, p_y1, p_x2, p_y2 = obj_crop.crop_x1, obj_crop.crop_y1, obj_crop.crop_x2, obj_crop.crop_y2
                                    new_pdf_upper_left = (float(input_pdf_x) + (p_x1 * tx_conv_x), float(input_pdf_y) - (p_y1 * tx_conv_y))
                                    new_pdf_lower_right = (float(input_pdf_x) + (p_x2 * tx_conv_x), float(input_pdf_y) - (p_y2 * tx_conv_y))
                                    page = input_pdf.getPage(0)
                                    page.mediaBox.setUpperLeft(new_pdf_upper_left)
                                    page.mediaBox.setLowerRight(new_pdf_lower_right)

                                    output_pdf.addPage(page)

                                    cropped_path_for_save = tmp_path + fr'\{index_crops}.pdf'
                                    with open(cropped_path_for_save, "wb") as out_f:
                                        output_pdf.write(out_f)
                                        output_pdf.removeLinks()
                                        output_pdf.removeText()

                                    img_file = file_to_image(cropped_path_for_save)
                                    #cropped_path_for_save = tmp_path + fr'\{index_crops}.jpeg'
                                    text = image_to_string(img_file, lang='por+eng',
                                                               config='--psm 12 --oem 1')
                                    if text == '':
                                        text = image_to_string(img_file, lang='por+eng',
                                                               config='--psm 6 --oem 1')
                                    if text == '':
                                        text = image_to_string(img_file,
                                                                   config='--psm 10 --oem 3 -c tessedit_char_whitelist=0123456789')
                                    greendocs_value = ''
                                    if obj_crop.id_campos_gren.tb_cmt_nome_green in dict_doc:
                                        greendocs_value = f'<strong style="color:green">{dict_doc[obj_crop.id_campos_gren.tb_cmt_nome_green]}</strong>'
                                    else:
                                        greendocs_value = f'<strong style="color:red">Não foi achado a chave {obj_crop.id_campos_gren.tb_cmt_nome_green}</strong>'

                                    verification_body.append((f""" 
                                                    <strong>Imagem:</strong><br>
                                                    <img src="data:image/png;base64, #&#" alt="Red dot" /><br>
                                                    <strong>Valor Lido da imagem </strong>: '{text}'<br>
                                                    <strong>Valor do Greendocs </strong>: '{greendocs_value}'<br>
                                                    """, img_file, obj_crop.id_campos_gren.tb_cmt_alias))
                                except:
                                    verification_body.append((f""" 
                                                    <strong>Status:</strong> <strong style="color:red">Não foi possivel ler o campo do documento! </strong>
                                                    <strong>Imagem:</strong><br>
                                                    <img src="data:image/png;base64, #&#" alt="Red dot" /><br>
                                                    <strong>Valor Lido da imagem </strong>: ''<br>
                                                    <strong>Valor do Greendocs </strong>: ''<br>
                                                    """, img_file, obj_crop.id_campos_gren.tb_cmt_alias))
                        create_new_doc_in_request(obj_req, file, file_name_with_extention, verification_body, pdf_file=path_pdf_file, format_paper=format_paper)
                        email_body += f"""
                                        <strong>Arquivo: {file_name_with_extention}</strong><br>
                                        <strong>Status:</strong> <strong style="color:green">Documento enviado!</strong> Agora ele passará por valiação da documentação<br>
                                        """
                else:
                    email_body += f"""
                                    <br><br>
                                    <strong>Arquivo: {name_file}</strong><br>
                                    <strong>Status:</strong> <strong style="color:red">Documento não enviado! </strong> Documentação não cadastrou um template para fazer a verificação<br>
                                    """
            else:
                email_body += f"""
                                <br><br>
                                <strong>Arquivo: {name_file}</strong><br>
                                <strong>Status:</strong> <strong style="color:red">Documento não enviado! </strong>Ausência das chaves '{key_greendocs_num_template}' e '{key_greendocs_numero_os}' no Greendocs <br>
                                """
                print("Enviar  email documentação da ausencia de chaves no Greendocs")

        for key, value in dict_dir.items():
            if key in dict_docs_in_greendocs:
                email_body += f"""
                                <br><br>
                                <strong>Arquivo: {key}</strong><br>
                                <strong>Status:</strong> <strong style="color:red">Documento não enviado! </strong> Não foi possivel achar esse documento no greendocs com a combinação fornecida<br>
                                """


        self.robodoc_emails(email_body, [f'{user["username"]}@a1.com.br', 'documentos@a1.com.br'],
                           'Ferramenta de Verificação de documentos')
        #self.robodoc_emails(email_body, ['doglas.anjos@a1.com.br, stefany.tortato@a1.com.br'], 'Teste da Ferramenta de verificação')

    def verify_if_doc_is_os(self, name_template, dict_info_doc, list_files):
        TbTemplates.objects.filter()
        TbCamposMapeadosTemplate.objects.filter()
        pass

    def return_keys_search_docs_green(self):
        list_objs_id_gd = TbIdGreendocs.objects.filter(tb_idgreen_id_projeto__projeto_cod=self.projeto)
        return [i.tb_idgreen_nome_campo for i in list_objs_id_gd]

    def return_keys_templates_maps(self):
        return [i.tb_cmt_nome_green for i in TbCamposMapeadosTemplate.objects.all()]

    def return_dict_docs(self):
        dict_dir = dict()
        if not self.path:
            raise Exception('Erro 14')
        elif ospath.isfile(self.path):
            basename = ospath.splitext(self.path)[0]
            dict_dir = {basename:[self.path]}
        else:
            dict_dir = {}
            for basename in listdir(self.path):
                basename = ospath.splitext(basename)[0]
                if basename not in dict_dir.keys():
                    dict_dir.update({basename: [ospath.join(self.path, file) for file in listdir(self.path) if basename == ospath.splitext(file)[0]]})
        return dict_dir

    def get_info_docs(self):
        #url = f"https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={self.tipo_item}"
        list_keys_search_docs_green = self.return_keys_search_docs_green()
        list_campos_mapeados_template = self.return_keys_templates_maps()
        url = f"https://{self.ambiente}/api/v2/items?projeto={self.projeto}&idTipoItem={self.tipo_item}&camposPesquisa=" + "{"+f'"Numero_da_OS":"{self.os_doc}"'+"}" + f"&colunasRetorno=Numero_da_OS,N_Template,Numero_do_cliente,Finalidade_do_documento,{','.join(list_keys_search_docs_green)},{','.join(list_campos_mapeados_template)}"
        request1 = get(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
        log_documentacao_request(url, 'GET', DEVEL)
        # Verifica se o nome do documento não está no numero do cliente, na tag ou no Nome original.
        if not request1.ok:
            return None
        else:
            if not request1.json():
                return None
            else:
                return request1.json()

    def upload_files(self, user):
        """
        Aumenta o número da revisão e faz o upload do documento.

        Parameters
        ----------
        user : dict
            Dicionário contendo as informações do usuário como username, name e initials
        observation: str
            Observação que será inserida no greendocs.

        """
        tipo_item_ = self.tipo_item
        projeto_ = self.projeto
        observation = self.observacao
        path_files = self.path
        list_arqs_recebidos = list()
        list_arqs_enviados = list()
        if block_robodoc_verify():
            raise Exception("Não é possivel subir o documento, limite de requisições atingidoi")
        if self.__task:
            report_id = new_report(self.tool_name, self.tool_version, self.ambiente, self.request.id, user['username'],
                                   f'upload {projeto_} {tipo_item_}')
        else:
            report_id = 0
        if not path_files:
            raise Exception('Erro 14')
        elif ospath.isfile(path_files):
            basename = ospath.splitext(path_files)[0]
            list_arqs_recebidos.append(basename)
            dict_dir = {basename:[path_files]}
        else:
            dict_dir = {}

            for basename in listdir(path_files):
                list_arqs_recebidos.append(basename)
                basename = ospath.splitext(basename)[0]
                if basename not in dict_dir.keys():

                    dict_dir.update({basename: [ospath.join(path_files, file) for file in listdir(path_files) if basename == ospath.splitext(file)[0]]})
        c = 0
        atividades = ('Upload Responsável', 'Upload Responsável EXT', 'Pendente Emissão [Aprovado COM Comentário]', 'Pendente Emissão [Reprovado pelo Cliente]', 'Disponível para informação',
                      'Finalizado', 'Finalizado EXT', 'Emitido Interno', 'Emitido Cliente', 'Cliente Aprovado SEM Comentário')
        tam = len(dict_dir)
        if self.__task:
            self.new_progress(tam)
            self.update_progress(c, 'Carregando arquivos')
        report_list = list()
        ratio_ok, ratio_error, ratio_fail = 0, 0, 0
        string_requests = ''

        for key in dict_dir:
            file = dict_dir[key][0]  # primeiro arquivo
            nome_doc, ext = ospath.splitext(ospath.basename(file))
            time0 = timezone.localtime(timezone.now())
            reason, status, text_error, error = '-', '-', {}, False

            # Obtem os dados do greendocs.
            ERROR_NUMBER = ''
            try:
                nome_doc, num_rev, nome_atividade, num_os, disciplina, tipo_doc, INTERNAL_STATUS, ERROR_NUMBER, STRING_ERRORS = self.doc_info(nome_doc, projeto_, tipo_item_)
                string_requests += STRING_ERRORS
                if not INTERNAL_STATUS:
                    raise ERROR_NUMBER
                else:
                    string_requests += '=================================================================== ACHOU O DOCUMENTO E AGORA VAI ADIANTE  ===================================================================<br>'
            except Exception as err:
                reason = 'sem sucesso'
                status = 'Falhou'
                ratio_fail += 1
                text_error = {0: ERROR_NUMBER}
                error = True
                num_rev, nome_atividade, num_os, disciplina, tipo_doc = '-', '-', '-', '-', '-'

            # Verifica se o documento não tem erros pelo A1Verify.
            a1verify_status = {}
            if num_os == '2121':
                for sub_file in dict_dir[key]:
                    if 'ISO' in sub_file and ('.dwg' in sub_file or '.pdf' in sub_file):
                        task = a1_verify.delay(sub_file)
                        # Espera a tarefa terminar.
                        save_task_user_id(task)
                        while True:
                            if task.status not in ('PROGRESS', 'PENDING'):
                                break
                        if task.status == 'SUCCESS':
                            a1verify_status = task.result
                        else:
                            a1verify_status = {0: (f'Tempo limite excedido', '')}
                    elif '.zip' in sub_file:  # Se for um arquivo zipado
                        zip_path = sub_file.replace('.zip', '')
                        mkdir(zip_path)  # Cria um diretório a parte exclusivo para descompactar esse zip
                        with ZipFile(sub_file) as myzip:  # Abre o arquivo .zip
                            myzip.extractall(zip_path)  # Extrai o arquivo no caminho geral
                        arqs = [ospath.join(zip_path, x) for x in listdir(zip_path) if 'ISO' in x and ('.dwg' in x or '.pdf' in x)] #Cria lista de arquivos descompactados
                        for arq in arqs:  # Verifica arquivo por arquivo
                            task = a1_verify.delay(arq)
                            # Espera a tarefa terminar.
                            save_task_user_id(task)
                            while True:
                                if task.status not in ('PROGRESS', 'PENDING'):
                                    break
                            if task.status == 'SUCCESS':
                                a1verify_status = task.result
                            else:
                                a1verify_status = {0: (f'Tempo limite excedido', '')}
                            if a1verify_status != {}:  # Se o status não for OK, reprova o zip INTEIRO
                                break  # Se um arquivo for reprovado, todos são.
                    if a1verify_status != {}:  # Se o status não for OK, reprova o upload
                        break  # Se um arquivo for reprovado, todos são.
            if num_os == None:
                report_list += f'<strong> Data </strong>: {strftime("%H:%M:%S %d/%m/%Y")}<br>' \
                               f'<strong> Arquivo </strong>: {ospath.basename(file)}<br>' \
                               f'<strong> Erro </strong>: Não há uma os <br>' \
                               f'<strong> OS </strong>: {num_os}<br>'\
                               f'<br>{"-" * 150}<br><br>'

                continue
            # Contabiliza o erro encontrado pelo A1Verify se houver.
            if a1verify_status:  # Se o status não for um dicionário vazio
                status = 'Não Conforme'
                reason = 'não foram alterados.'
                ratio_error += 1
                text_error = a1verify_status
                if a1verify_status.get(2):  # Caso o erro 2 seja retornado pelo status do verify
                    error = True

            # Realiza o upload e a atualização do documento no greendocs.
            if not error:
                try:
                    #Verifica se o documento foi encontrado.
                    if nome_atividade in atividades:
                        #Altera o fluxo
                        if 'EXT' in nome_atividade or nome_atividade == 'Disponível para informação':
                            flx = 'Verificacao_Documentacao_ext'
                        else:
                            flx = 'Verificacao_Documentacao'
                        status = 'OK'
                        text_error = {}
                        reason = 'atualizados com sucesso.'
                        url = (f'https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item_}'
                               f'&AtividadeDestino={flx}&RevisaoDocumento={num_rev}')
                        request1 = put(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
                        log_documentacao_request(url, 'PUT', DEVEL)
                        string_requests += f'<br>PUT -> {url}<br>'
                        string_requests += f'<br>ATUALIZA OS DADOS DE REVISÃO DO DOCUMENTO -> ATIVIDADE: {flx}, REVISAO: {num_rev}<br>'
                        if not request1.ok:
                            string_requests += 'HOUVE UM PROBLEMA NA ATUALIZAÇÃO DAS INFORMAÇÕES DO DOCUMENTO -> Erro 15 <br>'
                            raise Exception('Erro 15')
                        # Verifica se o documento já foi finalizado para subir revisão
                        campos = f'"Usuario_elaborador":"{user["name"]}", "Entrega_realizada":"{strftime("%d/%m/%Y %H:%M:%S")}", "Observacao":"{observation}"'
                        if nome_atividade in atividades[4:]:
                            #Cria nova revisão.
                            url = (f'https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}'
                                   f'&TipoItem={tipo_item_}&RevisaoDocumento={num_rev+1}&GerarRevisao=SIM'
                                   '&campos={'+campos+'}')
                            request1 = put(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
                            log_documentacao_request(url, 'PUT', DEVEL)
                            string_requests += f'<br>PUT -> {url}<br>'
                            string_requests += f'<br>ATUALIZA OS DADOS DE REVISÃO DO DOCUMENTO -> ATIVIDADE: {flx}, REVISAO: {num_rev} plus 1, campos: {campos}<br>'
                            if not request1.ok:
                                string_requests += f'HOUVE UM PROBLEMA AO ATUALIZAR O DOCUMENTO -> Erro 16<br>'
                                raise Exception('Erro 16')
                            method = post
                        else:
                            #Atualiza os campos.
                            url = (f'https://{self.ambiente}/api/v2/items?NomeDocumento={nome_doc}'
                                   f'&TipoItem={tipo_item_}&RevisaoDocumento={num_rev}' '&campos={'+campos+'}')
                            request1 = put(url, auth=HTTPBasicAuth(grendocs_user, grendocs_password))
                            string_requests += f'<br>PUT -> {url}<br>'
                            string_requests += f'<br>ATUALIZA OS DADOS DE REVISÃO DO DOCUMENTO -> ATIVIDADE: {flx}, REVISAO: {num_rev}, campos: {campos} NESSE LUGAR NÃO FAZ ATUALIZAÇÃO DO NUMERO DA REVISÃO<br>'
                            log_documentacao_request(url, 'PUT', DEVEL)
                            if not request1.ok:
                                string_requests += 'ERRO NA ATUALIZAÇÃO -> Erro 17 <br>'
                                raise Exception('Erro 17')
                            method = put
                        #Upload do arquivo.
                        up = {ospath.basename(files): open(files, 'rb') for files in dict_dir[key]}  # upload de multiplos arquivos
                        urlf = f'https://{self.ambiente}/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item_}'
                        request1 = method(urlf,files=up,auth=HTTPBasicAuth(grendocs_user, grendocs_password))
                        log_documentacao_request(urlf, 'POST', DEVEL)
                        string_requests += f'<br>POST -> {urlf}<br>'
                        string_requests += f'<br>ENVIA OS ARQUIVOS PARA O ROBODOC: {dict_dir[key]}<br>'

                        if not request1.ok:
                            string_requests += 'REQUISIÇÃO PROBLEMÁTICA, HOUVE UM ERRO ATUALIZANDO OS ARQUIVOS -> Erro 18'
                            raise Exception('Erro 18')
                        ratio_ok += 1
                        error = False
                    else:
                        status = 'Não Conforme'
                        reason = 'não foram alterados.'
                        ratio_error += 1
                        text_error = {1: f"'Erro 7'"}
                        error = True
                except Exception as err:
                    reason = 'podem conter dados incorretos.'
                    status = 'Falhou'
                    ratio_fail += 1
                    text_error = {0: (err, '')}
                    error = True
            # Atribui o erro na lista.
            if error:
                # Documento não conforme
                error_desc = ''
                for key_error in text_error:
                    error_desc += f'{self.gera_erro(text_error[key_error], atividades)} '
                report_text = f'<strong> Data </strong>: {strftime("%H:%M:%S %d/%m/%Y")}<br>'\
                               f'<strong> Arquivo </strong>: {nome_doc}<br>'\
                               f'<strong> Status Documento </strong>: {nome_atividade}<br>'\
                               f'<strong> OS </strong>: {num_os}<br>'\
                               f'<strong> Erro </strong> : {error_desc}<br>'\
                               f'<br>{"-" * 150}<br><br>'
                report_list.append(report_text)
            else:
                report_text = f"""<strong>Arquivo: {nome_doc}</strong><br>
                                  <strong>Status:</strong> <strong style="color:green">Documento enviado!</strong> Agora ele passará por verificação da documentação<br>
                              """
                list_arqs_enviados.append(report_text)

            c+=1
            if self.__task:
                self.update_progress(c, 'Carregando arquivos')
            #Insere os dados no banco.
            dtime = timezone.localtime(timezone.now()) - time0
            reason = f'Campos do greendocs {reason}'
            if self.__task:
                print("2 novo documento", num_os)
                new_document(report_id, ext, nome_doc, file, num_os, status, reason, disciplina, tipo_doc, nome_atividade, num_rev, dtime, text_error)
            string_requests += '=================================================================== ++++++++++++++++++++++++++++++++++ ===================================================================<br>'
            string_requests += '=================================================================== FIM REQUISIÇÃO PARA ESSE DOCUMENTO ===================================================================<br>'


        # Manda o email para o usuário com o report dos documentos que não deram certo.
        if report_list or list_arqs_enviados:

            report_list_docs_enviados = f"""<h3>Lista de documentos recebidos pelo Robodoc:</h3>
                            {', '.join(list_arqs_recebidos)}
                            <br>
                            ------------------------------------------------------------------------------------------------------------------------------------------------------
                            <br>
                            """
            body_email = report_list_docs_enviados
            if report_list:
                body_email += 'Olá!<br><br>' 'Segue abaixo os status de envio dos documentos para o Greendocs, ' \
                               'favor entrar em contato com a documentação para regularizar os documentos que ' \
                              ' <strong> não foram enviados</strong>.<br><br>' + ''.join(report_list)
            if list_arqs_enviados:
                body_email += """
                                Segue abaixo documentos que foram efetivamente enviados para o Greendocs: <br><br>
                            """ + ''.join(list_arqs_enviados)

            self.robodoc_emails(body_email, [f'{user["username"]}@a1.com.br', 'documentos@a1.com.br'],
                                '[RoboDoc] Status do envio de documentos')

            self.robodoc_emails(string_requests, [EMAIL_DEBUG],
                                '[RoboDoc] STATUS DAS REQUISIÇÕES E FLUXO DO ROBODOC')
        ratio_ok /= tam
        ratio_error /= tam
        ratio_fail /= tam
        if self.__task:
            update_report(report_id, tam, ratio_ok, ratio_error, ratio_fail)
        return 'Done'


def create_new_request_doc(user_id, projeto, tipo_item, obs):
    tb_per = TbPerson.objects.get(pk=user_id)
    obj_req = TbRequestDoc(tb_req_d_id_person=tb_per, tb_req_d_projeto=projeto, tb_req_d_tipo_item=tipo_item,
                           tb_req_d_tipo_obs=obs)
    obj_req.save()
    path_req = path_for_verified_docs + fr'\{obj_req.pk}'
    if not os.path.exists(path_req):
        os.makedirs(path_req)
    return obj_req


def create_new_doc_in_request(obj_req: TbRequestDoc, path_file, file_name, body_content: list, pdf_file=None, format_paper=None):

    obj_req_doc = TbDocsInRequest(tb_docs_in_req_id_req_d=obj_req, tb_docs_in_req_name_file=file_name,
                                  tb_docs_in_req_path_to_file=file_name,
                                  tb_docs_in_req_last_modified_id_person=obj_req.tb_req_d_id_person)

    obj_req_doc.save()
    path_req_doc = path_for_verified_docs + fr'\{obj_req.pk}' + fr'\{obj_req_doc.pk}'
    file_dest = path_req_doc + fr'\{file_name}'
    path_req_doc_to_img = path_req_doc + fr'\image'
    if not os.path.exists(path_req_doc):
        os.makedirs(path_req_doc)

    if pdf_file:
        file_dest_pdf_aux = ''.join(file_dest.split('.')[:-1]) + '.pdf'
        if not os.path.isfile(file_dest_pdf_aux):
            copyfile(pdf_file, file_dest_pdf_aux)

    copyfile(path_file, file_dest)

    obj_req_doc.tb_docs_in_req_path_to_file = file_dest
    obj_req_doc.tb_docs_in_req_path_to_file_pdf = pdf_file
    obj_req_doc.tb_docs_in_req_format = format_paper
    obj_req_doc.save()

    for content_tuple in body_content:
        content, img_path, field_green = content_tuple
        obj_req_field = TbDocsInRequestFields(tb_docs_in_req_fd_id_docs_in_req=obj_req_doc,
                                              tb_docs_in_req_fd_body=content,
                                              tb_docs_in_req_fd_path_to_image='###',
                                              tb_docs_in_req_fd_field_name=field_green)
        obj_req_field.save()
        img_path_new = path_req_doc_to_img + fr'\{obj_req_field.pk}'
        if not os.path.exists(img_path_new):
            os.makedirs(img_path_new)
        img_file_name = str(img_path).split("\\")[-1]
        img_path_new = img_path_new + fr'\{img_file_name}'
        copyfile(img_path, img_path_new)

        obj_req_field.tb_docs_in_req_fd_path_to_image = img_path_new
        obj_req_field.save()


def find_all_tags_documents(id_request):
    set_tags = set()
    for docs in TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_id=id_request):
        set_tags.add(str(docs.tb_docs_in_req_name_file).split('.')[0])
    list_unique_tags = list(set_tags)
    list_tags_ok = list()
    list_tags_nok = list()
    for tag in list_unique_tags:

        if TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_id=id_request,
                                          tb_docs_in_req_name_file__icontains=tag,
                                          tb_docs_in_req_status=status_documento_reprovado).exists():
            list_tags_nok.append(tag)
            continue
        list_n_ver = TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_id=id_request,
                                                    tb_docs_in_req_name_file__icontains=tag,
                                                    tb_docs_in_req_status=status_documento_nao_verificado)
        bool_doc_field_reprovado = False
        for doc in list_n_ver:
            if TbDocsInRequestFields.objects.filter(tb_docs_in_req_fd_id_docs_in_req=doc,
                                                    tb_docs_in_req_fd_status=status_documento_reprovado).exists():
                list_tags_nok.append(tag)
                bool_doc_field_reprovado = True
                break
        if bool_doc_field_reprovado:
            continue

        list_tags_ok.append(tag)

    return list_tags_ok, list_tags_nok


def alter_obs_and_status(status_aprovacao, id_request, id_person):
    list_n_ver = TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_id=id_request,
                                                tb_docs_in_req_status=status_documento_nao_verificado)

    for doc in list_n_ver:
        doc.tb_docs_in_req_status = status_documento_aprovado if status_aprovacao else status_documento_reprovado
        doc.tb_docs_in_req_last_modified_id_person = TbPerson.objects.get(pk=id_person)
        doc.tb_docs_in_req_obs += '<br> APROVAÇÃO AUTOMÁTICA ROBODOC!' if status_aprovacao else '<br> REPROVAÇÃO AUTOMÁTICA ROBODOC!'
        doc.save()
    if not status_aprovacao: # se caso a requisição for reprovada, até o que está aprovado é reprovado.
        list_docs_ok = TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_id=id_request,
                                                      tb_docs_in_req_status=status_documento_aprovado)
        for doc in list_docs_ok:
            doc.tb_docs_in_req_status = status_documento_reprovado
            doc.tb_docs_in_req_last_modified_id_person = TbPerson.objects.get(pk=id_person)
            doc.tb_docs_in_req_obs += '<br> REPROVAÇÃO AUTOMÁTICA ROBODOC!'
            doc.save()


@shared_task(bind=True, name='documentacao.a1ferramentas_a1robodoc.aprovacao_requested_docs', time_limit=14400)
def aprovacao_requested_docs(self, status_aprovacao, id_request, debug=False):

    obj_req = TbRequestDoc.objects.get(pk=id_request)
    if not debug:
        progress = ProgressRecorder(aprovacao_requested_docs)
        progress.set_progress(0, 3, 'APROVANDO/REPROVANDO documentos enviados')
    if obj_req.tb_req_d_status == status_documento_nao_verificado:
        list_tags_ok, list_tags_nok = find_all_tags_documents(id_request)

        tmp_path = create_path()
        list_all_file_path = list()
        id_person = 0
        req_aprovada = "<strong style='color:green'> APROVADO</strong><br><br>"
        req_reprovada = "<strong style='color:red'> REPROVADA</strong><br><br>"
        obj_person = obj_req.tb_req_d_id_person
        user_info = {'id_user': obj_person.tb_per_id, 'name': obj_person.tb_per_name,
                     'username': obj_person.tb_per_id_ldap}
        path = tmp_path
        tipo_item = obj_req.tb_req_d_tipo_item
        projeto = obj_req.tb_req_d_projeto
        observation = obj_req.tb_req_d_tipo_obs
        header_body_email = ''
        if not debug:
            progress = ProgressRecorder(aprovacao_requested_docs)
            progress.set_progress(1, 3, 'Enviando documentos!')
        rb = A1FerRobodoc(user_info, False, tipo_item=tipo_item, projeto=projeto, path=path)
        if status_aprovacao:
            if list_tags_ok:
                for tag in list_tags_ok:
                    for doc in TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_id=id_request,
                                                              tb_docs_in_req_name_file__icontains=tag):
                        list_all_file_path.append(doc.tb_docs_in_req_path_to_file)

                for path_file in list_all_file_path:
                    file_name = str(path_file).split('\\')[-1]
                    copyfile(path_file, tmp_path + '\\' + file_name)

                ask = rb.upload_files(user_info, observation)
                alter_obs_and_status(status_aprovacao, id_request, id_person)
                header_body_email = f"Requisição n°: {id_request}" + req_aprovada + '<br'
                obj_req.tb_req_d_status = status_documento_aprovado
                obj_req.save()
            else:
                header_body_email = f"Requisição n°: {id_request} <br> NÃO há documentos a serem aprovados! <Br>"
        else:
            alter_obs_and_status(status_aprovacao, id_request, id_person)
            header_body_email = f"Requisição n°: {id_request}" + req_reprovada + '<br'
            obj_req.tb_req_d_status = status_documento_reprovado
            obj_req.save()

        if not debug:
            progress.set_progress(2, 3, 'Enviando e-mail de retorno para usuário!')

        body_email = header_body_email
        for doc in TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_id=id_request):
            aprovacao_doc = req_aprovada if status_aprovacao else req_reprovada
            body_email += f"""<strong>Documento </strong>: {doc.tb_docs_in_req_name_file}  {aprovacao_doc}<br>
                              <strong>Observação do documento </strong>: '{doc.tb_docs_in_req_obs if doc.tb_docs_in_req_obs else '' }'<br>
                            """
            for field in TbDocsInRequestFields.objects.filter(tb_docs_in_req_fd_id_docs_in_req=doc,
                                                              tb_docs_in_req_fd_status=status_documento_reprovado):
                file = open(str(field.tb_docs_in_req_fd_path_to_image), 'rb')
                img = base64.b64encode(file.read()).decode()
                file.close()
                body = str(field.tb_docs_in_req_fd_body).replace('#&#', img)
                field_name_green = field.tb_docs_in_req_fd_field_name
                body_email += f'<strong>Campo do Greendocs </strong>: {field_name_green}<br>'
                body_email += f'<strong>Observação do Campo </strong>: {field.tb_docs_in_req_fd_obs if field.tb_docs_in_req_fd_obs else ""}<br>'
                body_email += body + '<br><br>'
        rb.robodoc_emails(body_email, [f'{user_info["username"]}@a1.com.br', 'documentos@a1.com.br'],
                           'Ferramenta de Verificação de documentos')

        if not debug:
            progress.set_progress(3, 3, 'Verificando os documentos enviados em outras requisições!')
        obj_req.tb_req_d_status = status_documento_aprovado if status_aprovacao else status_documento_reprovado
        obj_req.save()
        find_tags_others_request([*list_tags_ok, *list_tags_nok])


def find_tags_others_request(list_tags):

    for tag in list_tags:

        list_docs = TbDocsInRequest.objects.filter(tb_docs_in_req_id_req_d__tb_req_d_status=status_documento_nao_verificado,
                                                   tb_docs_in_req_name_file__icontains=tag)

        for obj_doc_req in list_docs:
            obj_doc_req.tb_docs_in_req_obs = '<br> REPROVAÇÃO AUTOMÁTICA ROBODOC!'
            obj_doc_req.tb_docs_in_req_status = status_documento_reprovado
            obj_doc_req.save()

@shared_task(bind=True, base=A1FerRobodoc, name='documentacao.a1ferramentas_a1robodoc.check_files', max_retries=2, default_retry_delay=5, time_limit=14400)
def task_check_files(self, user, auto_check, *args, **kwargs):
    return self.vefify_docs(user)


@shared_task(bind=True, base=A1FerRobodoc, name='documentacao.a1ferramentas_a1robodoc.upload_files', max_retries=2, default_retry_delay=5, time_limit=14400)
def task_upload_files(self, user, *args, **kwargs):
    return self.upload_files(user)

#
# @shared_task(bind=True, base=A1FerRobodoc, name='documentacao.a1ferramentas_a1robodoc.aprovacao_requested_docs', max_retries=2, default_retry_delay=5, time_limit=14400)
# def task_check_files(self, user, auto_check, *args, **kwargs):
#     return self.aprovacao_requested_docs(user, )