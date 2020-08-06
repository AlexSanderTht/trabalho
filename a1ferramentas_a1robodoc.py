# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho

Pytesseract:   
https://stackoverflow.com/questions/44619077/pytesseract-ocr-multiple-config-options

"""
from win32com.client import Dispatch
from os import listdir, mkdir, remove, path as ospath
from time import sleep, strftime, time
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from pythoncom import CoInitialize
from requests import get, put, post
from zipfile import ZipFile
from shutil import copyfile, rmtree
from PyPDF2 import PdfFileReader
from pandas import ExcelFile
from pytesseract import image_to_string, pytesseract
from pdf2image import convert_from_path
from PIL import Image
from numpy import array
from ezdxf import readfile
from celery import shared_task
from celery_progress.backend import ProgressRecorder


from a1ferramentas_a1rev import create_path, zip_path
#a1.hom.greendocs.net
#greendocs.a1.ind.br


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
    url = f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception(f'Erro 3: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    arq = ospath.join(path, request1.json()['Arquivos'][0]['Nome_Arquivo'])
    url2 = f'https://{ambiente}/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    with open(arq, 'wb') as file:
        file.write(request2.content)
    return arq


def get_docs(tipo_item, ambiente):
    """
    Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
    ao final retorna um relatório do que foi revisado.

    Parameters
    ----------
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.

    Raises
    ------
    Exception
        Caso o tipo item informado não tenha sido mapeado.

    Returns
    -------
    path : list
        Lista com o caminho de cada arquivo.

    """
    if tipo_item == 30083:
        projeto = 30030
    else:
        raise Exception(f'Erro 2: As pendências não foram mapeadas para {tipo_item}')
    tmp_download = create_path()
    # Verifica se o documento está em pendência.
    url1 = (f'https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
            '{16:"0|_|Documentos - Verificação DH - Execução"}')
    request1 = get(url1, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    response1 = request1.json()
    url2 = (f'https://{ambiente}/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
            '{16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}')
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    response2 = request2.json()
    response = response1 + response2
    path = [download_doc(x['Nome_Documento'], tipo_item, tmp_download, ambiente)
            for x in response]
    return path


def get_response(nome_doc, tipo_item, ambiente, ext=None):
    """
    Pega as informações do greendocs para o documento informado.

    Parameters
    ----------
    nome_doc : str
        nome do documento pelo código A1 ou número do cliente.
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    ext : str, optional
        extenção do arquivo, obrigatório para tipo_item=30024.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.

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
            raise Exception(f'Erro 5: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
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
                 '3142': ('branqueamento 2b', 'bleaching 2b')}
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
                raise Exception(f'Erro 6: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
            else:
                response_doc = request1.json()
                if type(response_doc) == list:
                    response_doc = response_doc[0]
                response_doc['Numero_Revisao'] = response_doc.pop('NumeroRevisao')
        else:
            response_doc = request1.json()
            if type(response_doc) == list:
                response_doc = response_doc[0]
            request2 = get(f"https://{ambiente}/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}",
                       auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            response_id  = request2.json()
            response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
        greendocs_data = key_filter(response_doc, ('Nome_Documento', 'Numero_do_cliente', 'Numero_Revisao',
                                                   'Titulo_Doc_Projeto', 'TAG', 'Finalidade_do_documento'))
        if response_doc['NomeAtividade'] == 'Aprovado.':
            greendocs_data['Numero_Revisao'] = f"{int(greendocs_data['Numero_Revisao'])+1}"
        else:
            greendocs_data['Numero_Revisao'] = f"{int(greendocs_data['Numero_Revisao'])}"
        if greendocs_data['Numero_do_cliente']:
            greendocs_data['Arquivos'] = greendocs_data['Numero_do_cliente']
            number = greendocs_data['Numero_do_cliente']
        else:
            greendocs_data['Arquivos'] = greendocs_data['Nome_Documento']
            number = '3120'
        greendocs_data['Emissao_Inicial'] = 'emissão inicial'
        if ext == 'dwg':
            greendocs_data['Finalidade_do_documento'] = revision.get(greendocs_data['Finalidade_do_documento'])[0]
            greendocs_data['Titulo_Doc_Projeto'] = ' '#response_doc['Tipo_de_documento']
            greendocs_data['Titulo'] = (f'projeto star - {ilhas[number[:4]][0]}', 'projeto star - comum')
        else:
            greendocs_data['Finalidade_do_documento'] = revision.get(greendocs_data['Finalidade_do_documento'])[1]
            greendocs_data['Titulo_Doc_Projeto'] = f'{number[:3]} - {number[:3]} - {areas[number[:3]]}'
            greendocs_data['Titulo'] = (f'{number[:4]} - {ilhas[number[:4]][1]}', f'{number[:4]} - common')
        nome_doc = greendocs_data['Nome_Documento']
    else:
        raise Exception(f'Erro 7: A busca não foi mapeada para {tipo_item}')
    for key in greendocs_data:
        if not greendocs_data[key]:
            greendocs_data[key] = '-'
        elif type(greendocs_data[key]) == str:
            greendocs_data[key] = greendocs_data[key].lower()
        else:
            greendocs_data[key] = [x.lower() if x else '-' for x in greendocs_data[key]]
    return greendocs_data, nome_doc


def text_from_file(file, font=None):
    """
    Converte o formato do arquivo para obter o texto.

    Parameters
    ----------
    file : str
        Caminho do arquivo.
    font : tuple
        Opção de fonte para (dwg, xls, doc)

    Raises
    ------
    Exception
        Em caso do formato do arquivo não seja suportado.

    Returns
    -------
    text_data : str
        Texto obtido.
    status : str
        Texto de erro caso houver.
        
    """
    if not font:
        font = ('Arial', 'Consolas', 'Consolas')#(dwg, xls, doc)
    CoInitialize()
    pytesseract.tesseract_cmd = 'P:/APL/SEA/Tesseract-OCR/tesseract.exe'
    poppler_path = r'P:\APL\SEA\poppler-0.68.0\bin'
    text_data = ''
    if '.dwg' in file.lower():
        file = copyfile(file, file.replace(file[-4:], 'bk'+file[-4:]))
        dsapp = Dispatch('DraftSight.Application')
        dsapp.AbortRunningCommand()
        dsapp.Visible = False
        dsdoc = dsapp.OpenDocument2(file, 0, 0)#Default, Default.
        try:
            name = dsdoc.GetSheets()[1].Name  # Layout
        except:
            name = dsdoc.GetSheets()[0].Name  # Model
        dsdoc.GetSheet(name).Activate()
        text_manager = dsdoc.GetTextStyleManager()
        # Aplica o estilo em todos os textos
        for text_type in text_manager.GetTextStyles():
            text_type.Activate()
            text_type.Height = 3.5
            text_type.Spacing = 0.95
            text_type.Font = font[0]
        # alterar todos os textos para o text_type
        settings = dsapp.GetPrintManager()
        settings.SetSheets([name])
        settings.Printer = 'PDF'
        settings.Quality = 2  # Normal 300dpi
        settings.PaperSize = 'ISO_expand_A1_(841.00_x_594.00_MM)'
        settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
        settings.Orientation = 0  # Portrait
        settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
        # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
        settings.scaleToFit = True
        settings.PrintOnCenter = True
        settings.PrintSheetLast = True
        pdf_file = file.replace(file[-4:], f"_{font[0]}.pdf")
        dxf_file = file.replace(file[-4:], '.dxf')
        settings.PrintOut(1, pdf_file)  # N copies.
        dsdoc.SaveAs2(dxf_file, 25, True)  # R2013_ASCII_DXF
        dsapp.CloseDocument(dsdoc.GetPathName(), True)
        remove(file)
        #Recupera os textos por OCR
        file = pdf_file
        pages = convert_from_path(file, poppler_path=poppler_path)
        remove(file)
        for page in pages:
            file = file.replace('.pdf', '.jpg')
            page.save(file, "JPEG")
            break
        #Imagem com 4677x6622 (YxX), A1 Expandido com 300dpi
        img = Image.open(file).convert('L')  # Para converter imagem em PB
        img = array(img)
        remove(file)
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
        #Faz a busca pela posição da segunda passagem por zero de baixo para cima.
        yf = 4677
        c = 0
        for j in range(4677, 2338, -1):
            #Faz a verificação da passagem por zero em um vetor 1x5
            if img[j, 4960:4965].sum() < 220 * 5 and img[j - 1, 4960:4965].sum() >= 220 * 5:
                c += 1
            if c == 2:
                yf = j
                break
        #Faz a busca pela posição da terceira passagem por zero da direita para a esquerda.
        xi = 0
        c = 0
        for value1, value2 in [(10, 15), (-15, -10)]:
            for i in range(xf - 5, 3312, -1):
                #Faz a verificação da passagem por zero em um vetor 5x1
                if img[yf + value1:yf + value2, i].sum() < 220 * 5 and img[yf + value1:yf + value2, i - 1].sum() >= 220 * 5:
                    c += 1
                if c == 1:
                    xi = i
                    break
        yi = 0
        # print(xf, xi, yf, yi)
        img = img[yi:yf, xi:xf]  # [yi:yf, xi:xf]
        try:
            text_data = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '')
        except:
            text_data = ''
        text_data += '\n\n'
        #Recupera os textos pelo dxf
        doc = readfile(dxf_file)
        for block in doc.blocks:
            text_data += f'{block.name}\n'
            for search in block.query('TEXT'):
                text_data += f'{search.dxf.text}\n'
            for search in block.query('ATTDEF'):
                text_data += f'{search.dxf.text} {search.dxf.tag}\n'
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
        raise Exception('Erro 8: Formato não suportado')
    #Segunda conversão de tipo.
    text_data = text_data.strip().lower()    
    return text_data


def get_num_rev(nome_doc, tipo_item, ambiente):
    """
    Faz uma busca no greendocs pelo nome_doc e tipo_item, ao final retorna o número da última revisão.

    Parameters
    ----------
    nome_doc : str
        nome do documento pelo código A1.
    tipo_item : int
        id do tipo_item, ambiente do greendocs.

    Returns
    -------
    num_rev : int
        Número da última revisão.
    nome_atividade : str
        Nome externo da atividade.
        
    """
    request1 = get(f"https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}",
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception(f'Erro 9: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    response_doc = request1.json()
    request2 = get(f"https://{ambiente}/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}",
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    response_id = request2.json()
    num_rev = int(response_id['Numero_Revisao'])
    nome_atividade = response_doc['NomeAtividade']
    return num_rev, nome_atividade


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


def get_text_error(text_data, greendocs_data, file, tipo_item, ambiente):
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
    ambiente: str
        Endereço do ambiente de homologação ou de produção.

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
                                       'no cadastro e no documento.')),
             'Revisao_do_Fornecedor':(29, ('A revisão do projeto e do fornecedor deve ser a mesma '
                                           'no cadastro e no documento.')),
             'Subtitulo':(34, 'O subtítulo no documento deve ser o mesmo da GRDT.'),
             'Titulo':(44, 'O título no documento deve ser o mesmo previsto na LD e no cadastro do sistema.'),
             'Ilha_AreaSubarea':(1, 'A codificação da área deve seguir conforme descrito na LD.'),
             'Nome_Documento':(2, 'A nomenclatura da área deve seguir conforme descrito na LD.'),
             'Tipo_de_Documento':(43, 'Preencher o tipo documental no documento conforme indicação na LD.'),
             'Numero_Revisao':(29, 'A revisão do projeto e do fornecedor deve ser a mesma no cadastro e no documento.'),
             'Unidade':(21, 'Em projeto na legenda preencher Três Barras Expansion Project.'),
             'Finalidade_de_Emissao':(18, ('A finalidade do cadastro e no documento estão divergentes, '
                                           'verificar a correta e fazer alteração.')),
             'NomeDownload':(14, 'Documento carregado não corresponde à numeração do cadastro.'),
             'Emissao_Inicial':(13, ('O preenchimento padrão da descrição da revisão "0" é EMISSÃO INICIAL, '
                                     'outras informações devem ser inseridas nas notas.'))
             },
        30024:
            {'Nome_Documento':(11, 'Documento carregado não corresponde à numeração do cadastro.'), 
             'Titulo_Doc_Projeto':(17, 'O subtítulo no documento deve ser o mesmo no greendocs.'), 
             'Numero_do_cliente':(13, ('A numeração do projeto e do fornecedor deve ser a mesma '
                                       'no cadastro e no documento ')),
             'Arquivos':(4, 'O padrão do arquivo eletrônico não foi reconhecido.'), 
             'Numero_Revisao':(14, 'A revisão do projeto e do fornecedor deve ser a mesma no cadastro e no documento.'), 
             'Emissao_Inicial':(10, ('O preenchimento padrão da descrição da revisão "0" é EMISSÃO INICIAL, '
                                     'outras informações devem ser inseridas nas notas.')), 
             'Titulo':(2, 'O campo área está divergente da área indicada na numeração.'), 
             'TAG':(21, 'A informação da TAG deve ser  o mesmo no greendocs.'),
             'Finalidade_do_documento':(5, 'Indicar a mesma finalidade do cadastro na GRDT e no documento.')
            }
            }
    error_list = []
    tipo_erros = erros.get(tipo_item)
    rev = int(greendocs_data['Numero_Revisao'])
    g_rev, atividade = get_num_rev(greendocs_data['Nome_Documento']
                , tipo_item, ambiente)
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
                    # Só verifica a finalidade do documento em alteração.
                    if rev == g_rev:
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
                error_list.append((tipo_erros.get(key),
                                   f' greendocs: {greendocs_data[key]}'))
    else:
        raise Exception('Erro 10: O ambiente não foi mapeado.')
    text_error = {x[0]:x[1]+y for x, y in error_list}
    return text_error


def put_text(text_error, nome_doc, rev, tipo_item, file, text_data, ambiente):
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
    file : str
        Caminho do arquivo.
    text_data : str
        Texto extraido do arquivo.
    ambiente: str
        Endereço do ambiente de homologação ou de produção.
        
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
    new = (False, '}')
    if 0 not in text_error:
        #Agrupa todos os textos.
        for sub_text in text_error.values():
            text += sub_text+"\n"
        #Se tem texto então tem erro. status = (Documento correto?, mensagem)
        if text:
            status = (False, "IA Verificou e encontrou erros")
        else:
            status = (True, "IA Verificou e não encontrou erros")
    else:
       status = (None, 'IA Falhou')
       text = text_error[0]
    g_rev, atividade_destino = get_num_rev(nome_doc, tipo_item, ambiente)
    campo_error = 'Resumo_da_Critica'
    #Casos especiais.
    if tipo_item == 30024:
        campo_error = 'Observacao'
        #Faz a mudançã de fluxo se necessário.
        if status[0]:
            #AtividadeDestino=Nome_interno
            #if rev == 0:
            #    flx = f'RevisaoDocumento={rev}&AtividadeDestino=Aguardando_emissao'#Aguardando emissão
            if rev == g_rev:
                atividade_destino = 'Em_revisao' 
                flx = f'RevisaoDocumento={rev}&AtividadeDestino={atividade_destino}'#Em Alteração, mesmo arquivo
                new = (True, '}')
            else:
                revision = {'Preliminar':(' pr ', 'preliminary'), 'Para Aprovação':(' fa ', 'for approval'), 
                    'Para Informação':(' fi ', 'for information'), 'Para Comentários':(' co ', 'for comments'), 
                    'Liberado para Execução':(' re ','released for execution'), 
                    'Liberado para Detalhamento':(' rd ', 'released for detailing'),
                    'Conforme Construído':(' ab ', 'as built'), 'Cancelado':(' ca ','cancelled'),
                    'Certificado':(' ', 'certified')}
                fin_str = filter_str(text_data.replace('\n', ' '),
                                             [('rev.', None), (f' {rev} ', None)])
                ind_str = -1
                for i in range(6):
                    ind_str = fin_str.index(' ', ind_str+1)
                fin_str = fin_str[:ind_str+1]   
                finalidade = ''
                for key in revision:
                    if revision[key][0] in fin_str or revision[key][1] in fin_str:
                        finalidade = key     
                        break                                    
                #Caso a finalidade não seja encontrada no dwg.
                if 'dwg' in file[-4:].lower() and finalidade == 'Certificado':
                    finalidade = ''
                atividade_destino = 'Em_Revisao'
                flx = f'RevisaoDocumento={rev-1}&AtividadeDestino={atividade_destino}'#Em Revisão, novo arquivo
                new = (True, f',"Finalidade_do_documento":"{finalidade}","Revisao_do_cliente":{rev}'+'}&GerarRevisao=sim')
            url = (f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
            f'&{flx}')
            request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            if request1.reason != 'OK':
                raise Exception('Erro 11: Falha ao alterar o fluxo.')
        else:
            #Caso seja um arquivo de nova revisão e não esteja em conformidade.
            if rev != g_rev:
                return 'Falha ao gerar nova revisão.'
    # Atualiza os dados do documento
    text = text.strip().replace('"', "'")
    #Remove os espaços no inicio e no fim, substitui aspas duplas por aspas simples para conseguir inserir o texto.
    campos = f'"{campo_error}":"{text}","Status":"{status[1]}","IA_VERIFICOU":"True"{new[1]}'#Insere a var. FLX
    url = (f'https://{ambiente}/api/v2/items?NomeDocumento={nome_doc}'
           f'&TipoItem={tipo_item}&RevisaoDocumento={rev}&Campos=' '{'+campos)
    request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception('Erro 12: Falha ao alterar documento, o arquivo não foi alterado.')
    #elif atividade != 'Aprovado.' or atividade != ''
    reason = 'campos do greendocs atualizados'
    if new[0]:
        #Realiza Upload do arquivo na revisão atual.
        urlf = f'https://{ambiente}/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
        up = {'file': open(file, 'rb')} #Informa arquivo para Upload
        if new[1] == '}':
            #Atualiza o arquivo.
            request1 = put(urlf,files=up,auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            reason = 'Arquivo atualizado'
        else:
            #Insere novo arquivo.
            request1 = post(urlf,files=up,auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            reason = 'Arquivo inserido'
    if request1.reason == 'OK':
        reason = f'{reason} com sucesso.'
    else:
        reason = f'{reason} sem sucesso.'
    return reason

@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def check_files(self, tipo_item, teste=False, path=None):
    """
    Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
    ao final retorna um relatório do que foi revisado.

    Parameters
    ----------
    self: shared_task
        Acompanha o processo de modo assíncrono.
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    teste: bool
        Caso verdadeiro utiliza o ambiente de homologação.
    path : str, optional
        Caminho da pasta.

    Raises
    ------
    Exception
        Caso o tipo item informado não tenha sido mapeado.

    Returns
    -------
    zip_file : str
        Caminho do arquivo zipado.

    """
    # Verifica o ambiente.
    if teste:
        ambiente = 'a1.hom.greendocs.net'
    else:
        ambiente = 'greendocs.a1.ind.br'
    if tipo_item not in (30083, 30024):
        raise Exception('Erro 1: tipo_item {tipo_item} fornecido não foi mapeado.')
    if not path:
        path = get_docs(tipo_item, ambiente)
    else:
        if ospath.isfile(path):
            path = ospath.dirname(path)
        path = [ospath.join(path, x) for x in listdir(path)]
    if type(path) != list:
        raise Exception('Erro 4: path deve ser uma lista.')
    list_docs = []
    tmp = create_path()
    progress_recorder = ProgressRecorder(self)
    tam = len(path)
    progress_recorder.set_progress(0, tam, 'Listando arquivos')
    c = 1
    for file in path:
        ext = file.split('.')[-1]
        nome_doc = ospath.basename(file).replace('.' + ext, '')
        if ext in ('xlsx', 'xls', 'dwg', 'DWG', 'docx', 'doc', 'pdf') and '~$' not in file:
            list_docs.append((file, nome_doc))
        progress_recorder.set_progress(c, tam, 'Listando arquivos')
        c+=1
    #Faz a verificação em cada documento.
    tam = len(list_docs)
    c=1
    for file, nome_doc in list_docs:
        print(file, nome_doc)
        progress_recorder.set_progress(0, 5, f'Arquivo {c} de {tam}')
        ext = file.split('.')[-1].lower()
        greendocs_data, nome_doc = get_response(nome_doc, tipo_item, ambiente, ext)#Corrigir para outros ambientes.
        progress_recorder.set_progress(1, 5, f'Arquivo {c} de {tam}')
        #Verifica o tipo de arquivo para obter os textos.
        text_data = text_from_file(file)
        progress_recorder.set_progress(2, 5, f'Arquivo {c} de {tam}')
        #Caso o template tenha a tag.
        if text_data:
            text_error = get_text_error(text_data, greendocs_data, file, tipo_item, ambiente)#Corrigir para outros ambientes.
        else:
            text_error = {0: 'Nenhuma informação foi encontrada dentro do arquivo.'}
        progress_recorder.set_progress(3, 5, f'Arquivo {c} de {tam}')
        rev = int(greendocs_data['Numero_Revisao'])
        reason = put_text(text_error, nome_doc, rev, tipo_item, file, text_data, ambiente)#Corrigir para outros ambientes.
        progress_recorder.set_progress(4, 5, f'Arquivo {c} de {tam}')
        with open(f'{tmp}/report_{ext}.txt', 'a+') as new_file:
            file_name = ospath.basename(file)
            new_file.write(f'Data: {strftime("%H:%M:%S %d/%m/%Y")}\n')
            new_file.write(f'Nome Documento: {nome_doc} File: {file_name} Ambiente: {ambiente}\n')
            new_file.writelines([f'{x}: {text_error[x]}\n' for x in text_error])
            new_file.write(f'Reason: {reason}\n')
            new_file.write(f'\n{"-"*200}\n\n')
        progress_recorder.set_progress(5, 5, f'Arquivo {c} de {tam}')
        c+=1
    #Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file
