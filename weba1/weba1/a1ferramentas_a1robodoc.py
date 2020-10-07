# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho

Pytesseract:   
https://stackoverflow.com/questions/44619077/pytesseract-ocr-multiple-config-options

"""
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
from pdf2image import convert_from_path
from pytesseract import image_to_string, pytesseract
from pythoncom import CoInitialize
from requests import get, put, post
from requests.auth import HTTPBasicAuth  # Permite realizar automaticamente a autenticação com o geendocs
from win32com.client import Dispatch, DispatchEx
from celery import shared_task
from celery_progress.backend import ProgressRecorder

from .a1ferramentas_a1rev import create_path
from .models import  new_report, new_document, update_report, verify_doc_version

#ambiente = 'a1.hom.greendocs.net'
#ambiente = 'greendocs.a1.ind.br'

def download_doc(nome_doc, tipo_item, path, ambiente):
    """
    Faz o download do documento com base no nome e tipo.

    Parameters
    ----------
    nome_doc : str
        nome do documento pelo código A1.
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    path : str
        Caminho onde os arquivos serão baixados.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.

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
    url = f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception(f'Erro 2: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    #Verificar possíveis erros.
    arq = ospath.join(path, request1.json()['Arquivos'][0]['Nome_Arquivo'])
    url2 = f'https://{ambiente}/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    with open(arq, 'wb') as file:
        file.write(request2.content)
    return arq


def get_docs(path, tipo_item, ambiente, progress_recorder):
    """
    Verifica os documentos que estão em pendência e faz o download.

    Parameters
    ----------
    path : str
        Caminho da pasta com os documentos
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.
    progress_recorder : ProgressRecorder
        Tarefa do celry para acompanhar o processo

    Raises
    ------
    Exception
        Caso o tipo item informado não tenha sido mapeado.

    Returns
    -------
    list_docs : list
        Lista com contendo a tupla (caminho do arquivo, nome do arquivo, OS).

    """
    progress_recorder.set_progress(0, 1, 'Verificando as pendências')
    try:
        request1 = get(f"https://{ambiente}", timeout=15, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    except:
        raise Exception('Erro 0: Falha na conexão com o greendocs')
    if tipo_item == 30083:
        #Westrock
        projeto = 30030
        url1 = (f'https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
                '{16:"0|_|Documentos - Verificação DH - Execução"}')
        url2 = (f'https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
                '{16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}')
        os1, os2 = 2094, 2094
    elif tipo_item == 30024:
        #Bracell
        projeto = 30020
        os1, os2 = 2123, 2121
        url1 = (f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&"
                "camposPesquisa={" f"'Numero_da_OS':'{os1}',16:'0|_|Docs de Projeto - Verificação Documentação'" 
                "}&retornaMetadados=True")
        url2 = (f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&"
                "camposPesquisa={" f"'Numero_da_OS':'{os2}',16:'0|_|Docs de Projeto - Verificação Documentação'"
                "}&retornaMetadados=True")
    else:
        raise Exception(f'Erro 1: As pendências não foram mapeadas para {tipo_item}')
    #Carrega a lista de documentos
    list_dir = []
    auto_check = False
    if not path:
        # Verifica se o documento está em pendência.
        auto_check = True
        request1 = get(url1, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        # Faz o download dos arquivos
        path = create_path()
        for request, os_doc in [(request1, os1), (request2, os2)]:
            if request.reason == 'OK':
                response = request.json()
                c=0
                for x in response:
                    file = download_doc(x['Nome_Documento'], tipo_item, path, ambiente)
                    base_name = ospath.basename(file)
                    #Checa se o arquivo em pendência já não foi verificado em um intervalo de 30min.
                    if verify_doc_version(x['Nome_Documento'], '2.5.0'):
                        list_dir.append((base_name, os_doc))
                    c+=1
                    progress_recorder.set_progress(c, len(response), 'Verificando as pendências')
    else:
        #Lista todos os documentos dentro da pasta.
        if ospath.isfile(path):
            list_dir = [(ospath.basename(path), os1)]
            path = ospath.dirname(path)
        elif ospath.isdir(path):
            list_dir = [(x, os1) for x in listdir(path)]
        else:
            raise Exception('Erro 3: A pasta informada não é um diretório válido.')
    #Prepara a lista de documentos para a etapa de verificação
    progress_recorder.set_progress(1, 1, 'Verificando as pendências')
    list_docs = []
    supported_ext = ('.xlsx', '.xls', '.dwg', '.DWG', '.docx', '.doc', '.pdf', '.zip')
    c = 0
    tam = len(list_dir)
    progress_recorder.set_progress(c, tam, 'Listando os documentos')
    for x, os_doc in list_dir:
        file = ospath.join(path, x)
        nome_doc = ospath.splitext(x)[0]
        ext = ospath.splitext(x)[-1]
        if '~$' not in file and ext in supported_ext:
            if '.zip' in file:
                with ZipFile(file, 'r') as zip_file:
                    zip_list = zip_file.namelist()
                    if zip_list:
                        for sub_file in zip_list:
                            # Adiciona na lista os arquivos que estão dentro do zip.
                            ext2 = ospath.splitext(sub_file)[-1]
                            if ext2 in supported_ext and '~$' not in sub_file:
                                if sub_file == zip_list[0]:
                                    #First substitui o campo observação pelo nome do arquivo e o status
                                    list_docs.append((ospath.join(path, sub_file), nome_doc, os_doc, 'First'))
                                else:
                                    #Last concatena o campo observação com o nome do arquivo e o status
                                    list_docs.append((ospath.join(path, sub_file), nome_doc, os_doc, 'Last'))
                        zip_file.extractall(path)
            else:
                #Clear substitui o campo observação
                list_docs.append((file, nome_doc, os_doc, ''))
        c += 1
        progress_recorder.set_progress(c, tam, 'Listando os documentos')
    return list_docs, auto_check


def get_response(nome_doc, tipo_item, ambiente, ext=None):
    """
    Pega as informações do greendocs para o documento informado.

    Parameters
    ----------
    nome_doc : str
        nome do documento pelo código A1 ou número do cliente.
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.
    ext : str, optional
        extenção do arquivo, obrigatório para tipo_item=30024.

    Raises
    ------
    Exception
        Caso o nome_doc/número do cliente seja inválido ou o ambiente esteja errado/não mapeado.

    Returns
    -------
    greendocs_data : dict
        Dicionário contendo as informações do greendocs que serão comparadas com o documento.
    nome_doc : str
        Atualização do nome do documento.

    """
    key_filter = lambda data, keys: {x:data[x] for x in data if x in keys}
    if tipo_item == 30083:
        request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}",
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        if request1.reason != 'OK':
            raise Exception(f'Erro 4: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
        response_doc = request1.json()
        request2 = get(f"https://{ambiente}/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}",
                       auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        response_id  = request2.json()
        response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
        greendocs_data = key_filter(response_doc, ('Finalidade_de_Emissao', 'Ilha_AreaSubarea', 'Nome_Documento',
                                  'Numero_Fornecedor', 'Numero_Revisao', 'Revisao_do_Fornecedor',
                                  'Subtitulo', 'Tipo_de_Documento', 'Titulo', 'Unidade', 'NomeDownload'))
        greendocs_data['Unidade'] = 'Três Barras Expansion Project'
        greendocs_data['Emissao_Inicial'] = 'emissão inicial'
        greendocs_data['Finalidade_de_Emissao'] = 'x '+greendocs_data['Finalidade_de_Emissao']
    elif tipo_item == 30024 and ext:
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
        request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}",
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        if request1.reason != 'OK':
            campos = f'"Numero_do_cliente":"{nome_doc}"'
            request1 = get((f"https://{ambiente}/api/v2/items?projeto=30020&idTipoItem={tipo_item}&"
                           "camposPesquisa={"+campos+"}&retornaMetadados=1"),
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            if request1.reason != 'OK':
                raise Exception(f'Erro 5: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
            else:
                response_doc = request1.json()
                if type(response_doc) == list:
                    #Pode dar problema
                    response_doc = response_doc[0]
                response_doc['Numero_Revisao'] = response_doc.pop('NumeroRevisao')
        else:
            response_doc = request1.json()
            if type(response_doc) == list:
                #Pode dar problema
                response_doc = response_doc[0]
            request2 = get(f"https://{ambiente}/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}",
                       auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            response_id  = request2.json()
            response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
        #Possibilidade de não ter alguma chave.
        greendocs_data = key_filter(response_doc, ('Nome_Documento', 'Numero_do_cliente', 'Numero_Revisao',
                                                   'Titulo_Doc_Projeto', 'TAG', 'Finalidade_do_documento'))
        greendocs_data['Numero_Revisao'] = f"{int(greendocs_data['Numero_Revisao'])}"
        if greendocs_data['Numero_do_cliente']:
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
        nome_doc = greendocs_data['Nome_Documento']
    else:
        raise Exception(f'Erro 6: A busca não foi mapeada para {tipo_item}')
    #Utiliza caixa baixa em todos os textos.
    for key in greendocs_data:
        if not greendocs_data[key]:
            greendocs_data[key] = '-'
        elif type(greendocs_data[key]) == str:
            greendocs_data[key] = greendocs_data[key].lower()
        else:
            greendocs_data[key] = [x.lower() if x else '-' for x in greendocs_data[key]]
    return greendocs_data, nome_doc


def text_from_file(file, dsapp):
    """
    Converte o formato do arquivo para obter o texto.

    Parameters
    ----------
    file : str
        Caminho do arquivo.
    dsapp : Dispatch('DraftSight.Application')
        Processo do draftsight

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
        file = copyfile(file, file.replace(file[-4:], 'bk'+file[-4:]))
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
            #remove(jpg_file)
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
        #Fecha o documentos que está aberto.
        dxf_file = file.replace(file[-4:], '.dxf')
        dsdoc.SaveAs2(dxf_file, 25, True)  # R2013_ASCII_DXF
        #Fecha todos os documentos que tem o mesmo nome básico.
        done_time0 = time()
        while True:
            done = True
            dsdoc_list = dsapp.GetDocuments()
            for dsdoc in dsdoc_list:
                path_name = dsdoc.GetPathName()
                if base_name in path_name:
                    dsapp.CloseDocument(path_name, False)
                    done = False
            if done or (time()-done_time0) > 15:
                break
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
        raise Exception('Erro 7: Formato não suportado')
    #Deixa todos os textos em caixa baixa.
    text_data = text_data.strip().lower()
    return text_data


def get_doc_info(nome_doc, tipo_item, ambiente):
    """
    Faz uma busca no greendocs pelo nome_doc e tipo_item, ao final retorna o número da última revisão.

    Parameters
    ----------
    nome_doc : str
        nome do documento pelo código A1.
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.

    Returns
    -------
    status : str
        Ultimo status do robodoc para o documento
    text : str
        Ultima observação do robodoc para o documento

    """
    request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}",
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception(f'Erro 8: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    response_doc = request1.json()
    key = 'Resumo_da_Critica'
    if tipo_item == 30024:
        key = 'Observacao'
    status = response_doc['Status']
    text = response_doc[key]
    return status, text


def filter_str(text, sub):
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


def get_text_error(text_data, greendocs_data, file, tipo_item):
    """
    Faz uma varredura no dicionário fornecido verificando se cada valor está no texto,
    inclui o erro a lista caso o valor não seja encontrado.

    Parameters
    ----------
    text_data : str
        Texto completo com as informações do arquivo.
    greendocs_data : dict
        Dicionário com as informações do greendocs.
    file : str
        Caminho do arquivo.
    tipo_item : int
        id do tipo_item, ambiente do greendocs.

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
    error_list = []
    tipo_erros = erros.get(tipo_item)
    rev = int(greendocs_data['Numero_Revisao'])
    if tipo_erros:
        for key in greendocs_data:
            erro = False
            if tipo_item == 30083:
                if key == 'NomeDownload':
                    #Verifica se o nome do arquivo está certo
                    if greendocs_data['NomeDownload'] not in file.lower():
                        erro = True
                else:
                    #Verifica se o valor está no documento.
                    if greendocs_data[key] not in text_data:
                        erro = True
            elif tipo_item == 30024:
                if key == 'Arquivos':
                    # Verifica se o nome do arquivo está certo
                    if greendocs_data[key] not in file.lower():
                        erro = True
                elif key == 'Finalidade_do_documento':
                    #Seleciona o texto que contém a finalidade.
                    fin_str = filter_str(text_data.replace('\n', ' '),
                                         [('rev.', None), (f' {rev} ', None)])
                    ind_str = -1
                    for i in range(6):
                        ind_str = fin_str.index(' ', ind_str+1)
                    if greendocs_data[key] not in fin_str[:ind_str+1]:
                        erro = True
                elif key == 'Numero_Revisao':
                    # Seleciona o texto que contém o número da revisão.
                    if '.dwg' in file:
                        rev_str = filter_str(text_data, [('review', None)])
                    else:
                        rev_str = filter_str(text_data, [('rev.', 'andritz')])
                    rev_str = [int(x) if x.isdigit() else x for x in rev_str.replace('\n', ' ').split(' ')]
                    if int(greendocs_data[key]) not in rev_str:
                        erro = True
                elif key == 'Titulo' and greendocs_data['Numero_do_cliente']:
                    # Só verifica o titulo se tiver numero do cliente.
                    #Verifica se o titulo é comum ou outro.
                    if greendocs_data[key][0] not in text_data and greendocs_data[key][1] not in text_data:
                        erro = True
                elif key == 'Titulo_Doc_Projeto' and greendocs_data['Numero_do_cliente']:
                    #Só verifica o titulo do documento do projeto se tiver numero do cliente.
                    if greendocs_data[key] not in text_data:
                        erro = True
                else:
                    # Verifica se o valor está no documento.
                    if greendocs_data[key] not in text_data:
                        erro = True
            if erro:
                #Tupla contendo o erro e o valor esperado conforme greendocs.
                error_list.append((tipo_erros.get(key), greendocs_data[key]))
    else:
        raise Exception('Erro 9: O ambiente não foi mapeado.')
    text_error = {x[0]:(x[1], y) for x, y in error_list}
    return text_error


def put_text(text_error, nome_doc, rev, tipo_item, file_name, ambiente, clear):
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
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    file_name : str
        Nome do documento para o campo observação.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.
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

    """
    text = ''
    if 0 not in text_error:
        #Agrupa todos os textos.
        for sub_text, green in text_error.values():
            text += sub_text+'\n'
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
    if tipo_item == 30083:
        campo_error = 'Resumo_da_Critica'
    elif tipo_item == 30024:
        campo_error = 'Observacao'
    if clear == 'First':
        text = f'{file_name} : {status}'
    elif clear == 'Last':
        # Pega o status e a descrição dos erros que estão no greendocs
        status_gdocs, desc_gdocs = get_doc_info(nome_doc, tipo_item, ambiente)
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
    campos = f'"{campo_error}":"{text}","Status":"{status}","IA_VERIFICOU":"True"'
    url = (f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}'
           f'&TipoItem={tipo_item}&RevisaoDocumento={rev}&Campos=' '{'+campos+'}')
    request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception('Erro 10: Falha ao alterar documento, o arquivo não foi alterado.')
    reason = 'Campos do greendocs atualizados'
    if request1.reason == 'OK':
        reason = f'{reason} com sucesso.'
    else:
        reason = f'{reason} sem sucesso.'
    return reason, status


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def check_files(self, os, path=None, teste=False, put_info=True):
    """
    Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
    ao final retorna um relatório do que foi revisado.

    Parameters
    ----------
    self : shared_task
        Acompanha o processo de modo assíncrono.
    os : int
        OS do documento.
    path : str, optional
        Caminho da pasta com os documentos
    teste: bool
        Caso verdadeiro utiliza o ambiente de homologação.
    put_info : bool, optional
        Caso verdadeiro insere as informações no greendocs.


    Raises
    ------
    Exception
        Caso o tipo item informado não tenha sido mapeado.

    Returns
    -------
    zip_file : str
        Caminho do arquivo zipado.

    """
    time0 = time()
    robodoc_version = '2.5.0'
    progress_recorder = ProgressRecorder(self)
    # Verifica o ambiente.
    if teste:
        ambiente = 'a1.hom.greendocs.net'
    else:
        ambiente = 'greendocs.a1.ind.br'
    #Cria a lista de documentos
    os_dict = {2094:30082, 2121:30024}
    tipo_item = os_dict.get(os)
    list_docs, auto_check = get_docs(path, tipo_item, ambiente, progress_recorder)
    #Faz a verificação se existir documentos.
    ratio_ok, ratio_error, ratio_fail = 0, 0, 0
    if list_docs:
        # Inicia o relatório no banco de dados.
        report_id = new_report('robodoc', robodoc_version, ambiente)
        # Faz a verificação em cada documento.
        report_list = ('Verificação finalizada dos documentos que estavam na atividade '
                       f'verificação da documentação até {strftime("%H:%M:%S %d/%m/%Y")} '
                       'e que ainda não foram verificados em um intervalo de 20min\n\n')
        tam = len(list_docs)
        c = 1
        try:
            dsapp = DispatchEx('DraftSight.Application')
        except:
            pass
        for file, nome_doc, os_doc, clear in list_docs:
            print(f'[RoboDoc] Verificação do arquivo {file}')
            progress_recorder.set_progress(0, 5, f'Arquivo {c} de {tam}')
            ext = ospath.splitext(file)[-1].lower()
            greendocs_data, nome_doc = get_response(nome_doc, tipo_item, ambiente, ext)#Corrigir para outros ambientes.
            progress_recorder.set_progress(1, 5, f'Arquivo {c} de {tam}')
            #Verifica o tipo de arquivo para obter os textos.
            try:
                text_data, text_error = text_from_file(file, dsapp), {}
            except Exception as err:
                text_data, text_error = None, {0: (str(err), '')}
            progress_recorder.set_progress(2, 5, f'Arquivo {c} de {tam}')
            #Caso o template tenha a tag.
            if not text_error:
                if text_data:
                    text_error = get_text_error(text_data, greendocs_data, file, tipo_item)#Corrigir para outros ambientes.
                else:
                    text_error = {0: ('Nenhuma informação foi encontrada dentro do arquivo.', '')}
            progress_recorder.set_progress(3, 5, f'Arquivo {c} de {tam}')
            rev = int(greendocs_data['Numero_Revisao'])
            if put_info:
                reason, status = put_text(text_error, nome_doc, rev, tipo_item, ospath.basename(file), ambiente, clear)#Corrigir para outros ambientes.
            else:
                if not text_error:
                    status = 'Verificação OK'
                elif 0 in text_error:
                    status = 'Falhou'
                else:
                    status = 'Não Conforme'
                reason = 'Função para atualizar os campos do greendocs está desabilitada'
            progress_recorder.set_progress(4, 5, f'Arquivo {c} de {tam}')
            report_text = ''
            for x in text_error:
                report_text += f'   ● {x}: {text_error[x][0]} referência: {text_error[x][1]}\n'
            report_text = (f'Data: {strftime("%H:%M:%S %d/%m/%Y")}\n'
                            f'Nome Documento: {nome_doc}\nArquivo: {ospath.basename(file)}\nAmbiente: {ambiente}\nOS: {os_doc}\n\n'
                            f'{report_text}' f'\nInfo: {reason}\n' f'\n{"-"*150}\n\n')
            report_list += report_text
            progress_recorder.set_progress(5, 5, f'Arquivo {c} de {tam}')
            c+=1
            #Cadastro no banco de dados.
            new_document(report_id, ext, nome_doc, file, os_doc, status, reason, text_error)
            if status == 'Verificação OK':
                ratio_ok += 1
            elif status == 'Não Conforme':
                ratio_error +=1
            else:
                ratio_fail += 1
            #Para o processo após 15min de verificação automática.
            dtime = time() - time0
            if dtime > 900 and auto_check:
                break
        #Atualiza as informações do report.
        ratio_ok /= tam
        ratio_error /= tam
        ratio_fail /= tam
    else:
        return 'Done'
    update_report(report_id, ratio_ok, ratio_error, ratio_fail)
    #Manda o email para a documentação com o report.
    env_email = 'robodoc@a1.ind.br'
    emails = ('documentos@a1.ind.br', 'robodoc@a1.ind.br')
    message = MIMEMultipart()
    message["From"] = env_email
    message["To"] = 'documentos@a1.ind.br'#', '.join(emails)  # Cria lista de e-mails separada por vírgulas
    message["Subject"] = '[RoboDoc] Verificação de Documentos'
    message['CC'] = 'robodoc@a1.ind.br'
    message['Organization'] = 'A1 Engenharia'
    message['Auto-Submitted'] = 'Yes'
    message['X-Auto-Response-Suppress'] = 'OOF, DR, NDR, RN, NRN'
    message['Precedence'] = 'bulk'
    message['X-A1-App'] = f'Robodoc v{robodoc_version}'
    message['Date'] = strftime("%a, %d %b %Y %H:%M:%S %z")
    message.attach(MIMEText(report_list, "plain"))  # Anexa a mensagem ao e-mail
    corpo = message.as_string()
    context = ssl.create_default_context()
    with smtplib.SMTP("smtp.a1.ind.br", 25) as server:
        server.starttls(context=context)  # Secure the connection
        server.sendmail(env_email, emails, corpo.encode('utf-8'))
    return 'Done'


def doc_info(nome_doc, os, ambiente):
    """
    Faz uma busca no greendocs pelo nome_doc e tipo_item, ao final retorna o número da última revisão e o nome da atividade.

    Parameters
    ----------
    nome_doc : str
        nome do documento pelo código A1.
    os : int
        OS do documento.
    ambiente: str
        Ambiente que a requisição será feita.

    Returns
    -------
    nome_doc : str
        Atualiza o nome do documento.
    tipo_item : int
        Tipo item do documento.
    num_rev : int
        Número da última revisão.
    nome_atividade : str
        Nome externo da atividade.

    """
    #Obtem o tipo_item e o número do projeto pelo número da OS
    #if os == 2121:
    tipo_item = 30024
    projeto = 30020
    #Verifica se o nome do documento está correto.
    request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}&retornaMetadados=1",
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    #Verifica se o nome do documento não está no numero do cliente ou na tag.
    if not request1.ok:
        for key in ('Numero_do_cliente', 'TAG'):
            campos = f'"{key}":"{nome_doc}"'
            request1 = get((f"https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&"
                            "camposPesquisa={" + campos + "}&retornaMetadados=1"),
                           auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            if request1.json():
                break
    #Falha na busca
    if not request1.json():
        return nome_doc, os, None, None
    response_doc = request1.json()
    if type(response_doc) == list:
        response_doc = response_doc[0]
    #Inclui o número da revisão no dicionário.
    request2 = get(f"https://{ambiente}/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}",
                       auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if not request2.ok:
        raise Exception('Erro 11: Falha ao obter o número da revisão.')
    response_id  = request2.json()
    response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
    nome_doc = response_doc['Nome_Documento']
    num_rev = int(response_doc['Numero_Revisao'])
    nome_atividade = response_doc['NomeAtividade']
    num_os = response_doc['Numero_da_OS']
    return nome_doc, tipo_item, num_rev, nome_atividade, num_os


@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def upload_files(self, os_doc, path, teste=False, user=('robodoc', 'A1 teste', 'sea')):
    """
    Aumenta o número da revisão e faz o upload do documento.

    Parameters
    ----------
    path : str
        Pasta onde estão os documentos
    """
    robodoc_version = '2.5.0'
    progress_recorder = ProgressRecorder(self)
    if teste:
        ambiente = 'a1.hom.greendocs.net'
    else:
        ambiente = 'greendocs.a1.ind.br'
    if not path:
        raise Exception('Erro 12: Nenhuma pasta foi informada.')
    elif ospath.isfile(path):
        list_dir = [path]
    else:
        list_dir = [ospath.join(path, basename) for basename in listdir(path)
                    if '~' not in basename and ospath.isfile(ospath.join(path, basename))]
    c=0
    report_list = ''
    for file in list_dir:
        nome_doc = ospath.splitext(ospath.basename(file))[0]
        nome_doc, tipo_item, num_rev, nome_atividade, num_os = doc_info(nome_doc, os_doc, ambiente)
        #Verifica se o documento foi encontrado.
        if nome_atividade in ('Finalizado', 'Upload Responsável'):
            #Altera o fluxo
            flx = 'Verificacao_Documentacao'
            url = (f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
                   f'&AtividadeDestino={flx}&RevisaoDocumento={num_rev}')
            request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            if not request1.ok:
                raise Exception('Erro 13: Falha ao alterar o fluxo.')
            campos = f'"Usuario_elaborador":"{user[1]}"'
            up = {'file': open(file, 'rb')} #Informa arquivo para Upload
            #Verifica se o documento já foi finalizado para subir revisão
            if nome_atividade == 'Finalizado':
                #Cria nova revisão.
                num_rev += 1
                url = (f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}'
                       f'&TipoItem={tipo_item}&RevisaoDocumento={num_rev}&GerarRevisao=SIM'
                       '&campos={'+campos+'}')
                request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
                if not request1.ok:
                    raise Exception('Erro 14: Falha ao subir revisão')
                #Insere arquivo na nova revisão.
                urlf = f'https://{ambiente}/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
                request1 = post(urlf,files=up,auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            else:
                #Atualiza os campos.
                url = (f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}'
                       f'&TipoItem={tipo_item}&RevisaoDocumento={num_rev}' '&campos={'+campos+'}')
                request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
                if not request1.ok:
                    raise Exception('Erro 15: Falha ao atualizar campo')
                #Atualiza o arquivo da revisão atual.
                urlf = f'https://{ambiente}/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
                request1 = put(urlf,files=up,auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            if not request1.ok:
                raise Exception('Erro 16: Falha ao realizar o upload do arquivo.')
        else:
            #Documento não conforme
            report_text = (f'Data: {strftime("%H:%M:%S %d/%m/%Y")}\n'
                           f'Arquivo: {ospath.basename(file)}\nAmbiente: {ambiente}\nOS: {num_os}\n'
                           f'\n{"-" * 150}\n\n')
            report_list += report_text
        c+=1
        progress_recorder.set_progress(c, len(list_dir), 'Carregando arquivos')
    # Manda o email para o usuário com o report dos documentos que não deram certo.
    if report_list:
        report_list = 'Arquivos listados não estão na atividade Finalizado ou Upload Responsável.\n\n'+report_list
        env_email = 'robodoc@a1.ind.br'
        emails = ('documentos@a1.ind.br', 'robodoc@a1.ind.br')
        to_emails = ('documentos@a1.ind.br', f'{user[0]}@a1.ind.br')
        message = MIMEMultipart()
        message["From"] = env_email
        message["To"] = ', '.join(to_emails)  # Cria lista de e-mails separada por vírgulas
        message["Subject"] = '[RoboDoc] Upload de Documentos'
        message['CC'] = 'robodoc@a1.ind.br'
        message['Organization'] = 'A1 Engenharia'
        message['Auto-Submitted'] = 'Yes'
        message['X-Auto-Response-Suppress'] = 'OOF, DR, NDR, RN, NRN'
        message['Precedence'] = 'bulk'
        message['X-A1-App'] = f'Robodoc v{robodoc_version}'
        message['Date'] = strftime("%a, %d %b %Y %H:%M:%S %z")
        message.attach(MIMEText(report_list, "plain"))  # Anexa a mensagem ao e-mail
        corpo = message.as_string()
        context = ssl.create_default_context()
        with smtplib.SMTP("smtp.a1.ind.br", 25) as server:
            server.starttls(context=context)  # Secure the connection
            server.sendmail(env_email, emails, corpo.encode('utf-8'))
    return 'Done'
            
            
            
            

            



