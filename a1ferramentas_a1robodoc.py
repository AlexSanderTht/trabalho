# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho

Pytesseract:   
https://stackoverflow.com/questions/44619077/pytesseract-ocr-multiple-config-options

"""
from pytesseract import image_to_string, pytesseract
from PIL import Image
from win32com.client import Dispatch
from numpy import array
from pdf2image import convert_from_path
from os import listdir, mkdir, remove
from os.path import dirname
from time import sleep, strftime
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from pythoncom import CoInitialize
from requests import get, put, post
from tempfile import NamedTemporaryFile
from zipfile import ZipFile
from difflib import SequenceMatcher

from a1ferramentas_a1rev import progress_bar
#a1.hom.greendocs.net
#greendocs.a1.ind.br


def check_path(path, label=None):
    """
    Verifica as pendências dentro da pasta.

    Parameters
    ----------
    path : list
        Lista com o caminho de cada arquivos.
    label : tkinter.Label, optional
        Objeto do tipo label do Tkinter, ou None para printar no console.

    Raises
    ------
    Exception
        Caso o tipo de dado de path não ser lista.

    Returns
    -------
    list_docs : list
        Lista com os documentos em pendência. (caminho, nome documento)

    """
    if type(path) != list:
        raise Exception('Erro 1: Tipo de dado não suportado.')
    list_docs = []
    bar = progress_bar(label, len(path), 'ETAPA 1/2 - Verificando Pendências')
    next(bar)
    for file in path:
        ext = file.split('.')[-1]
        nome_doc = file.split('/')[-1].replace('.'+ext, '')
        if ext in ('xlsx', 'xls', 'dwg', 'DWG', 'docx', 'doc', 'pdf'):
            list_docs.append((file, nome_doc))
        next(bar)
    return list_docs


def get_list_docs(tipo_item, label=None):
    """
    Verifica se o documento está em pendência e adiciona o nome do documento na lista de documentos para verificação.

    Parameters
    ----------
    tipo_item : int
        id do tipo_item, ambiente do greendocs..
    label : tkinter.Label, optional
        Objeto do tipo label do Tkinter, ou None para printar no console.

    Raises
    ------
    Exception
        Caso o tipo_item seja inválido.

    Returns
    -------
    list_docs : list
        Lista com os documentos em pendência. (caminho, nome documento)

    """
    if tipo_item == 30083:
        projeto = 30030
    else:
        raise Exception(f'As pendências não foram mapeadas para {tipo_item}')
    bar = progress_bar(label, 2, 'ETAPA 1/2 - Extraindo Pendências')
    next(bar)
    #Verifica se o documento está em pendência.
    url1 = (f'https://a1.hom.greendocs.net/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
    '{16:"0|_|Documentos - Verificação DH - Execução"}')
    request1 = get(url1, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    response1 = request1.json()
    next(bar)
    url2 = (f'https://a1.hom.greendocs.net/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
    '{16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}')
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    response2 = request2.json()
    next(bar)
    response = response1 + response2
    list_docs = [('', x['Nome_Documento']) for x in response]
    return list_docs


def download_doc(nome_doc, tipo_item, path):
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

    Raises
    ------
    Exception
        Caso o nome_doc seja inválido ou o ambiente esteja errado.

    Returns
    -------
    arq : str
        caminho onde o arquivo foi baixado.

    """
    url = f'https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception(f'O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    arq = f'{path}/'+request1.json()['Arquivos'][0]['Nome_Arquivo']
    url2 = f'https://a1.hom.greendocs.net/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    with open(arq, 'wb') as file:
        file.write(request2.content)
    return arq


def get_num_rev(nome_doc, tipo_item):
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

    """
    request1 = get(f"https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    if request1.reason != 'OK':
        raise Exception(f'O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    response_doc = request1.json()
    request2 = get(f"https://a1.hom.greendocs.net/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    response_id  = request2.json()
    num_rev = int(response_id['Numero_Revisao'])
    return num_rev


def get_response(nome_doc, tipo_item, ext=None):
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
        request1 = get(f"https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        if request1.reason != 'OK':
            raise Exception(f'O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
        response_doc = request1.json()
        request2 = get(f"https://a1.hom.greendocs.net/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}", 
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
        campos = f'"Numero_do_cliente":"{nome_doc}"'
        request1 = get(f"https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        if request1.reason != 'OK':
            request1 = get((f"https://a1.hom.greendocs.net/api/v2/items?projeto=30020&idTipoItem={tipo_item}&"
                           "camposPesquisa={"+campos+"}&retornaMetadados=1"), 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
            if request1.reason != 'OK':
                raise Exception(f'O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
        response_doc = request1.json()
        if type(response_doc) == list:
            response_doc = response_doc[0]
        greendocs_data = key_filter(response_doc, ('Nome_Documento', 'Numero_do_cliente', 'NumeroRevisao',
                                                   'Titulo_Doc_Projeto', 'TAG', 'Finalidade_do_documento'))
        if response_doc['NomeAtividade'] == 'Aprovado.':
            greendocs_data['NumeroRevisao'] = f"0{int(greendocs_data['NumeroRevisao'])+1}"
        else:
            greendocs_data['NumeroRevisao'] = f"0{int(greendocs_data['NumeroRevisao'])}"
        greendocs_data['Arquivos'] = greendocs_data['Numero_do_cliente']
        greendocs_data['Emissao_Inicial'] = 'emissão inicial'
        greendocs_data['Numero_Revisao'] = f" {greendocs_data.pop('NumeroRevisao')} "
        number = greendocs_data['Numero_do_cliente']
        if ext == 'dwg':
            greendocs_data['Finalidade_do_documento'] = revision.get(greendocs_data['Finalidade_do_documento'])[0]
            if 'comum' in greendocs_data['Titulo_Doc_Projeto'].lower():
                titulo_3 = 'comum'
            else:
                titulo_3 = ilhas[number[:4]][0]
            greendocs_data['Titulo_Doc_Projeto'] = response_doc['Tipo_de_documento']
            greendocs_data['Titulo'] = 'projeto star - '+titulo_3
        else:
            greendocs_data['Numero_Revisao'] = f'{int(greendocs_data["Numero_Revisao"])}'
            greendocs_data['Finalidade_do_documento'] = revision.get(greendocs_data['Finalidade_do_documento'])[1]
            if 'comum' in greendocs_data['Titulo_Doc_Projeto']:
                titulo_3 = 'common'
            else:
                titulo_3 = ilhas[number[:4]][1]
            greendocs_data['Titulo_Doc_Projeto'] = f'{number[:3]} - {number[:3]} - {areas[number[:3]]}'
            greendocs_data['Titulo'] = f'{number[:4]} - {titulo_3}'
        nome_doc = greendocs_data['Nome_Documento']
    else:
        raise Exception(f'A busca não foi mapeada para {tipo_item}')
    greendocs_data = {x:greendocs_data[x].lower() for x in greendocs_data}
    return greendocs_data, nome_doc


def file_converter(file):
    """
    Converte o formato do arquivo para pdf e depois jpg, retorna uma imagem.

    Parameters
    ----------
    file : str
        Caminho do arquivo.

    Raises
    ------
    Exception
        Em caso de falha da conversão para pdf.

    Returns
    -------
    img : array
        Imagem em forma de um array.

    """
    #Primeira conversão de tipo.
    poppler_path =  r'P:\APL\SEA\poppler-0.68.0\bin'
    CoInitialize()
    area = False
    if '.dwg' in file.lower():
        #Abre o DraftSight.
        dsapp = None
        for i in range(2):
            try:
                dsapp = Dispatch("DraftSight.Application")
                break
            except:
                sleep(10)
        dsapp.AbortRunningCommand()
        dsapp.Visible = False
        dsdoc = dsapp.OpenDocument2(file, 0, 0)#Default, Default.
        try:
            name = dsdoc.GetSheets()[1].Name#Layout
        except:
            name = dsdoc.GetSheets()[0].Name#Model
        dsdoc.GetSheet(name).Activate()
        text_manager = dsdoc.GetTextStyleManager()
        for text_type in text_manager.GetTextStyles():
            text_type.Activate()
            text_type.Font = 'Cambria'
            text_type.Height = 2.5
        settings = dsapp.GetPrintManager()
        settings.SetSheets([name])
        settings.Printer = 'PDF'
        settings.paperSize = 'ISO_expand_A1_(841.00_x_594.00_MM)'
        settings.Orientation = 0#Portrait
        settings.SetPrintMargins(0, 0, 0, 0)
        settings.PrintOnCenter = True
        settings.scaleToFit = True
        settings.SetPrintRange(1, '', False, 0, 0, 0, 0)
        #AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
        file = file.replace(".dwg", ".pdf")
        settings.PrintOut(1, file)#N copies.
        dsapp.CloseDocument(dsdoc.GetPathName(), True)
        area = True
    elif '.xls' in file:
        #Abre o Excel.
        excel = None
        for i in range(2):
            try:
                excel = Dispatch("Excel.Application")
                break
            except:
                sleep(10)
        win32_wb = excel.Workbooks.open(file)
        file = file.replace('.xlsx', '.pdf')
        win32_wb.Sheets(1).ExportAsFixedFormat(0, file)
        win32_wb.Close()
        #excel.Quit()
    elif '.doc' in file:
        #Abre o Word.
        docx = None
        for i in range(2):
            try:
                docx = Dispatch('Word.Application')
                break
            except:
                sleep(10)
        win32_docx = docx.Documents.Open(file)
        file = file.replace('.docx', '.pdf')
        win32_docx.ExportAsFixedFormat(file, 17)
        win32_docx.Close()
        #docx.Quit()
    elif '.pdf' not in file:
        raise Exception('Formato não suportado')
    #Segunda conversão de tipo.
    sleep(5)
    pages = convert_from_path(file, poppler_path=poppler_path)
    for page in pages:
        file = file.replace('.pdf', '.jpg')
        page.save(file, "JPEG")
        break
    sleep(5)
    img = Image.open(file).convert('L') #Para converter imagem em PB
    img = array(img)
    if area:
        #Procura a coluna com a menor soma do centro para a direita.
        xf=6623#Máximo de colunas.
        soma_f = 4678*255*6#Quantidade de linhas * Valor do pixel branco * quantidade de colunas
        #Encontra a posição da borda a direita.
        for i in range(3312, 6623, 3):
            soma = img[:, i:i+3].sum()
            if soma < soma_f:
                soma_f = soma
                xf = i
        #Encontra o início da legenda, quando não existem mais mudanças.
        xi = xf - 2000
        print(xi, xf)
        img = img[:, xi:xf]#[Yi:Yf, Xi:Xf]
    return img


def psm_test(img):
    """
    Retorna o texto para cada opção de psm.
    
    Parameters
    ----------
    img : array
        Imagem contendo um texto.

    yields
    ------
    text : str
        texto encontrado e opção de psm utilizada.

    """
    for j in range(14):
        try:
            text = image_to_string(img, lang='por', config=f'--psm {j} --oem 1').replace(' \n\n', '')
        except:
            text = ''
        text = f"{text}\n\npsm={j}\n"
        yield text


def text_from_file(file):
    """
    Extrai todos os textos de uma imagem.

    Parameters
    ----------
    file : str
        Caminho do arquivo.

    Returns
    -------
    text : str
        Texto encontrado com psm 4

    """
    pytesseract.tesseract_cmd =  'P:/APL/SEA/Tesseract-OCR/tesseract.exe'
    img = file_converter(file)
    try:
        text = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '').strip().lower()
    except:
        raise Exception('Tesseract parou de funcionar.')
    return text
    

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
    TYPE
        Texto encontrado ou vazio caso não encontre alguma substring.

    """
    for first, last in sub:
        #Verifica a primeira sub.
        if first:
            if first in text:
                st = text.index(first)+len(first)
            else:
                return ''
        else:
            st = 0
        #Verifica a última sub.
        if last:
            if last in text:
                nd = text.index(last)
            else:
                return ''
        else:
            nd = None
        text = text[st:nd]
    return text


def find_string(find_this, in_text):
    best_result = ''
    best_value = 0
    i=0
    for i in range(len(in_text)-1, 0, -1):
        for j in range(1, len(find_this)+1):
            find_that = find_this[:j]
            sub_text = in_text[i:i+len(find_that)]
            len(sub_text)
            rate = SequenceMatcher(None, find_that, sub_text).ratio()*j/len(find_this)
            if rate > best_value:
                best_value = rate
                best_result = sub_text
                if len(find_this) > len(best_result):
                    first_index = 0
                    last_index = None
                    for m in range(i, 0, -1):
                        if in_text[m] == ' ':
                            first_index = m
                            break
                    for n in range(i, len(in_text)):
                        if in_text[n] == ' ':
                            last_index = n
                            break
                    best_result = in_text[first_index:last_index]
    return best_result, round(best_value, 3)


def get_text_error(text_data, greendocs_data, file, tipo_item):
    """
    Cria uma lista com os erros encontrados.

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
    g_rev = get_num_rev(greendocs_data['Nome_Documento']
                , tipo_item)
    if tipo_erros:
        for key in greendocs_data:
            erro = False
            if tipo_item == 30083:
                if key == 'NomeDownload':
                    if greendocs_data['NomeDownload'] not in file.lower():
                        erro = True
                else:
                    if greendocs_data[key] not in text_data:
                        erro = True
            elif tipo_item == 30024:
                if key == 'Arquivos':
                    if greendocs_data['Arquivos'] not in file.lower():
                        erro = True
                elif key == 'Finalidade_do_documento':
                    # Só verifica a finalidade do documento em alteração.!
                    if rev == g_rev:
                        if greendocs_data[key] not in filter_str(text_data, [('rev.', 'reference'), (f'{rev} ', None)]):
                            erro = True
                elif key == 'Numero_Revisao':
                    if greendocs_data[key] not in filter_str(text_data, [('review', None)]):
                        erro = True
                elif key == 'Titulo_Doc_Projeto':
                    pass
                else:
                    if greendocs_data[key] not in text_data:
                        if key == 'TAG' and '3141.C.ESM.0009' in file:
                            pass
                        else:
                            erro = True
            if erro:
                result = find_string(greendocs_data[key], text_data)
                error_list.append((tipo_erros.get(key),
                                   f' greendocs: {greendocs_data[key]}; documento: {result[0]}; ratio: {result[1]}'))
    else:
        raise Exception('O ambiente não foi mapeado.')
    text_error = {x[0]:x[1]+y for x, y in error_list}
    #text_error.update({55: text_data})
    return text_error


def put_text(text_error, nome_doc, rev, tipo_item, file):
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
            status = (False, 'IA Verificou e encontrou erros')
        else:
            status = (True, 'IA Verificou e não encontrou erros')
    else:
       status = (None, 'IA Falhou')
       text = text_error[0]
    #Casos especiais.
    if tipo_item == 30024:
        #Faz a mudançã de fluxo se necessário.
        g_rev = get_num_rev(nome_doc, tipo_item)
        if status[0]:
            #AtividadeDestino=Nome_interno
            #if rev == 0:
            #    flx = f'RevisaoDocumento={rev}&AtividadeDestino=Aguardando_emissao'#Aguardando emissão
            if rev == g_rev:
                flx = f'RevisaoDocumento={rev}&AtividadeDestino=Em_revisao'#Em Alteração
                new = (True, '}')
            else:
                flx = f'RevisaoDocumento={rev-1}&AtividadeDestino=Em_Revisao'#Em Revisão
                new = (True, '}&GerarRevisao=sim')
            url = (f'https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
            f'&{flx}')
            request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        else:
            #Caso seja um arquivo de nova revisão e não esteja em conformidade.
            if rev != g_rev:
                return 'Falha ao gerar nova revisão.'
    # Atualiza os dados do documento
    text = text.strip().replace('"', "'")
    #Remove os espaços no inicio e no fim, substitui aspas duplas por aspas simples para conseguir inserir o texto.
    campos = f'"Resumo_da_Critica":"{text}","Status":"{status[1]}","IA_VERIFICOU":"True"{new[1]}'#Insere a var. FLX
    url = (f'https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}'
           f'&TipoItem={tipo_item}&RevisaoDocumento={rev}&Campos=' '{'+campos)
    #a1.hom.greendocs.net
    #greendocs.a1.ind.br
    request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    #Verifica se a revisão está correta antes de fazer o upload.
    if rev != get_num_rev(nome_doc, tipo_item):
        raise Exception('Falha ao subir revisão, o arquivo não foi alterado.')
    reason = 'dados inseridos'
    if new[0]:
        #Realiza Upload do arquivo na revisão atual.
        urlf = f'https://a1.hom.greendocs.net/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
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


def check_files(tipo_item, path=None, label=None):
    """
    Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
    ao final retorna um relatório do que foi revisado.

    Parameters
    ----------
    tipo_item : int
        id do tipo_item, ambiente do greendocs.
    label : tkinter.Label, optional
        Objeto do tipo label do Tkinter, ou None para printar no console.
    path : list, optional
        Lista com o caminho de cada arquivo.

    Raises
    ------
    Exception
        Caso o tipo item informado não tenha sido mapeado.

    Returns
    -------
    tmp : str
        Caminho onde os arquivos de report foram salvos.

    """
    list_docs = []
    if tipo_item not in (30083, 30024):
        raise Exception('tipo_item {tipo_item} fornecido não foi mapeado.')
    elif path:
        if type(path) != list:
            raise Exception('Erro 1: Tipo de dado não suportado.')
        c=0
        for file in path:
            ext = file.split('.')[-1]
            nome_doc = file.split('/')[-1].replace('.' + ext, '')
            if ext in ('xlsx', 'xls', 'dwg', 'DWG', 'docx', 'doc', 'pdf'):
                list_docs.append((file, nome_doc))
            c+=1
            yield 50*c/(len(path))
    else:
        if tipo_item == 30083:
            projeto = 30030
        else:
            raise Exception(f'As pendências não foram mapeadas para {tipo_item}')
        # Verifica se o documento está em pendência.
        url1 = (f'https://a1.hom.greendocs.net/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
                '{16:"0|_|Documentos - Verificação DH - Execução"}')
        request1 = get(url1, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        response1 = request1.json()
        yield 25.0
        url2 = (f'https://a1.hom.greendocs.net/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
                '{16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}')
        request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        response2 = request2.json()
        response = response1 + response2
        list_docs = [('', x['Nome_Documento']) for x in response]
        yield 50.0
    yield 50.0
    #Cria a pasta dos reports.
    while True:
        tmp = NamedTemporaryFile().name
        if tmp.split('\\')[-1] not in listdir(dirname(tmp)):
            break
    mkdir(tmp)
    tam = len(list_docs)*5
    c=0
    for file, nome_doc in list_docs:
        code_error = ''
        if not file:
            file = download_doc(nome_doc, tipo_item, tmp)
        ext = file.split('.')[-1].lower()
        c += 1
        yield 50*c/tam+50
        greendocs_data, nome_doc = get_response(nome_doc, tipo_item, ext)#Corrigir para outros ambientes.
        c += 1
        yield 50*c/tam+50
        #Verifica o tipo de arquivo para obter os textos.
        try:
            text_data = text_from_file(file)
        except Exception as error:
            code_error = error
            text_data = None
        c += 1
        yield 50*c/tam+50
        #Caso o template tenha a tag.
        if code_error:
            text_error = {0: code_error}
        elif text_data:
            text_error = get_text_error(text_data, greendocs_data, file, tipo_item)#Corrigir para outros ambientes.
        else:
            text_error = {0: 'Nenhuma informação foi encontrada dentro do arquivo.'}
        c += 1
        yield 50*c/tam+50
        rev = int(greendocs_data['Numero_Revisao'])
        reason = put_text(text_error, nome_doc, rev, tipo_item, file)
        c += 1
        yield 50*c/tam+50
        with open(f'{tmp}/report_{ext}.txt', 'a+') as new_file:
            new_file.write(f'Data: {strftime("%H:%M:%S %d/%m/%Y")}\n')
            new_file.write(f'Nome Documento: {nome_doc}\n')
            new_file.writelines([f'{x}: {text_error[x]}\n' for x in text_error])
            new_file.write(f'Reason: {reason}\n')
            new_file.write(f'---------------------------------------------\n\n')
    with ZipFile(f'{tmp}.zip', 'w') as zip:
        for file in listdir(tmp):
            if '.txt' in file:
                zip.write(tmp+'/'+file, arcname=file)
    yield tmp+'.zip'
