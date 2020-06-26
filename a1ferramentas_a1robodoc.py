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
from pandas import DataFrame
from pdf2image import convert_from_path
from os import listdir, mkdir, remove
from os.path import dirname
from time import sleep, strftime, time
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from pythoncom import CoInitialize
from requests import get, put, post
from tempfile import NamedTemporaryFile
from zipfile import ZipFile
from shutil import copyfile

#a1.hom.greendocs.net
#greendocs.a1.ind.br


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
        raise Exception(f'Erro 4: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    arq = f'{path}/'+request1.json()['Arquivos'][0]['Nome_Arquivo']
    url2 = f'https://a1.hom.greendocs.net/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    with open(arq, 'wb') as file:
        file.write(request2.content)
    return arq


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
            raise Exception(f'Erro 5: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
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
        request1 = get(f"https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        if request1.reason != 'OK':
            campos = f'"Numero_do_cliente":"{nome_doc}"'
            request1 = get((f"https://a1.hom.greendocs.net/api/v2/items?projeto=30020&idTipoItem={tipo_item}&"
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
            request2 = get(f"https://a1.hom.greendocs.net/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}", 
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


def wait_for_file(file, delay):
    time1 = time()
    path = dirname(file)
    while time() - time1 < delay:
        if file.split('\\')[-1] in listdir(path):
            break
        

def file_converter(file, font):
    """
    Converte o formato do arquivo para pdf e depois jpg, retorna uma imagem.

    Parameters
    ----------
    file : str
        Caminho do arquivo.
    font : tuple
        Opção de fonte para (dwg, xls, doc)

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
    if not font:
        font = ('Cambria Math', 'Times New Roman', 'Constantia')#(dwg, xls, doc)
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
            try:
                name = dsdoc.GetSheets()[1].Name#Layout
            except:
                name = dsdoc.GetSheets()[0].Name#Model
            dsdoc.GetSheet(name).Activate()
            text_manager = dsdoc.GetTextStyleManager()
            #Aplica o estilo em todos os textos
            for text_type in text_manager.GetTextStyles():
                text_type.Activate()
                text_type.Height = 3.5
                text_type.Spacing = 0.95
                text_type.Font = font[0]
            #alterar todos os textos para o text_type
            settings = dsapp.GetPrintManager()
            settings.SetSheets([name])
            settings.Printer = 'PDF'
            settings.Quality = 2#Normal 300dpi
            settings.PaperSize = 'ISO_expand_A1_(841.00_x_594.00_MM)'
            settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
            settings.Orientation = 0#Portrait
            settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
            #AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
            settings.scaleToFit = True
            settings.PrintOnCenter = True
            settings.PrintSheetLast = True
            file = file.replace(".dwg", f"_{font[0]}.pdf")
            settings.PrintOut(1, file)#N copies.
            dsapp.CloseDocument(dsdoc.GetPathName(), True)
        except Exception as err:
            dsapp.CloseDocument(dsdoc.GetPathName(), True)
            return None, str(err)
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
        excel.DisplayAlerts = False
        win32_wb = excel.Workbooks.open(file)
        try:
            file = file.replace('.xlsx', f'_{font[1]}.pdf')
            sheet = win32_wb.Sheets(1)
            sheet.Cells.Font.Name = font[1]
            sheet.Cells.Font.Size = 10
            sheet.Cells.Borders.LineStyle = None
            sheet.ExportAsFixedFormat(0, file)
            win32_wb.Close()
        except Exception as err:
            win32_wb.Close()
            return None, str(err)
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
        docx.DisplayAlerts = False
        win32_docx = docx.Documents.Open(file)
        try:
            file = file.replace('.docx', f'_{font[2]}.pdf')
            table = win32_docx.InlineShapes(1)
            table.OLEFormat.Edit()
            obj = table.OLEFormat.Object#Workbook
            sheet = obj.Sheets(1)#Worksheet
            sheet.Cells.Font.Name = font[2]
            sheet.Cells.Font.Size = 10
            sheet.Cells.Borders.LineStyle = None
            sheet.ExportAsFixedFormat(0, file)
            #obj.Close()
            win32_docx.Close()
        except Exception as err:
            win32_docx.Close()
            return None, str(err)
        #docx.Quit()
    elif '.pdf' not in file:
        raise Exception('Erro 8: Formato não suportado')
    #Segunda conversão de tipo.
    wait_for_file(file, 5)
    pages = convert_from_path(file, poppler_path=poppler_path)
    remove(file)
    for page in pages:
        file = file.replace('.pdf', '.jpg')
        page.save(file, "JPEG")
        break
    wait_for_file(file, 5)
    img = Image.open(file).convert('L') #Para converter imagem em PB
    img = array(img)
    remove(file)
    if area:
        xf = 6622
        c=0
        for i in range(6622, 3312, -1):
            if img[3505:3510, i].sum() < 220*5 and img[3505:3510, i-1].sum() > 220*5:
                c+=1
            if c==2:
                xf = i
                break
        yf = 4677
        c=0
        for j in range(4677, 2338, -1):
            if img[j, 4960:4965].sum() < 220*5 and img[j-1, 4960:4965].sum() > 220*5:
                c+=1
            if c==2:
                yf = j
                break
        xi = 0
        c=0
        for value1, value2 in [(10, 15), (-15, -10)]:
            if xi:
                break
            for i in range(xf-5, 3312, -1):
                if img[yf+value1:yf+value2, i].sum() < 220*5 and img[yf+value1:yf+value2, i-1].sum() > 220*5:
                    c+=1
                if c==1:
                    xi = i
                    break
        yi=0
        #print(xf, xi, yf, yi)
        img = img[yi:yf, xi:xf]#[yi:yf, xi:xf]
    return img, ''


def text_from_file(file, font=None):
    """
    Extrai todos os textos de uma imagem.

    Parameters
    ----------
    file : str
        Caminho do arquivo.
    font : tuple
        Opção de fonte para (dwg, xls, doc)

    Returns
    -------
    text : str
        Texto encontrado com psm 4

    """
    pytesseract.tesseract_cmd =  'P:/APL/SEA/Tesseract-OCR/tesseract.exe'
    bk_file = copyfile(file, file.replace(file[-5:], 'bk'+file[-5:]))
    img, status = file_converter(bk_file, font)
    remove(bk_file)
    if status:
        return None, status
    try:
        text_data = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '').strip().lower()
    except:
        text_data = ''
        #raise Exception('Erro 7: Tesseract parou de funcionar.')
    return text_data, ''


def mult_test(tipo_item, path, fonts=None, list_docs=None):
    #Lista as fontes
    if not fonts:
        docx = Dispatch('Word.Application')
        fonts = []
        for font in docx.FontNames:
            fonts.append(font)
        docx.Quit()
        df_fonts = []
        for font in fonts:
            split_font = font.split(' ')
            split_font[0] = split_font[0].replace('@', '')
            tam = len(split_font)
            if tam <= 3:
                split_font += ['' for i in range(3-tam)]
                df_fonts.append(split_font)
        df_fonts = DataFrame(df_fonts)
        df_fonts.drop_duplicates([0], keep='first', inplace=True)
        fonts = []
        for index, row in df_fonts.iterrows():
            font = f'{row[0]} {row[1]} {row[2]}'
            font = font.strip()
            fonts.append(font) 
    #Lista os documentos
    if not list_docs:
        list_docs = []
        path = [path+'/'+x for x in listdir(path)]
        for file in path:
            ext = file.split('.')[-1]
            nome_doc = file.split('/')[-1].replace('.' + ext, '')
            ext = ext.lower()[:3]
            if ext in ('xls', 'dwg', 'doc', 'pdf') and '~$' not in file:
                greendocs_data, nome_doc = get_response(nome_doc, tipo_item, ext)#Corrigir para outros ambientes.
                list_docs.append((file, nome_doc, ext, greendocs_data))
    #Teste
    fonts = fonts[115:]
    dados = DataFrame({})
    c=0
    for fname in fonts:
        dados_font = DataFrame({}) 
        for file, nome_doc, ext, greendocs_data in list_docs:
            #sleep(1)
            text_data, status = text_from_file(file, (fname, fname, fname))
            if not text_data:
                text_data = ''
            if not status:
                status = 'ok'
            text_error = get_text_error(text_data, greendocs_data, file, tipo_item)
            rate = 1*(len(text_error) >= 1)
            df = DataFrame({'file':[file], 'font':[fname], f'{ext}_ratio':[rate]})
            dados_font = dados_font.append(df, ignore_index=True)
            c+=1
            print(f'Progress {round((100*c)/(len(fonts)*len(list_docs)),3)}% File {file.split("/")[-1]} Status {status}\n')
        dados_font = dados_font.groupby(['font']).sum()/20
        dados_font.to_excel(f'U:/greendocs_robodoc/bk/{fname}.xlsx')
        dados = dados.append(dados_font)
        #Encerra se todos os documentos estã com 80% de precisão
        if (dados <= 0.2).any().all():
            break
    return dados
    """
    path2 = r'U:\greendocs_robodoc\bk'
    dados_bk = DataFrame({})
    for file2 in listdir(path2):
        if '.xlsx' in file2:
            pd_wb = ExcelFile(path2+'\\'+file2)
            pd_sheet = pd_wb.parse(sheet_name=0)
            dados_bk = dados_bk.append(pd_sheet)
    """
        
"""
path = 'U:/greendocs_robodoc/teste_180620'
tipo_item = 30024
time1 = time()
dados =  mult_test(tipo_item, path, fonts[85:], list_docs)
time1 = time() - time1
"""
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
        raise Exception(f'Erro 9: O documento {nome_doc} não foi encontrado no ambiente {tipo_item}')
    response_doc = request1.json()
    request2 = get(f"https://a1.hom.greendocs.net/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}",
                   auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    response_id = request2.json()
    num_rev = int(response_id['Numero_Revisao'])
    return num_rev, response_doc['NomeAtividade']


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
        st= 0
        if first:
            if first in text:
                st = text.index(first)+len(first)
        #Verifica a última sub.
        nd = None
        if last:
            if last in text:
                nd = text.index(last)
        text = text[st:nd]
    return text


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
    g_rev = rev - 1
    #g_rev, atividade = get_num_rev(greendocs_data['Nome_Documento']
    #            , tipo_item)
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
                        if greendocs_data[key] not in filter_str(text_data.replace('\n', ' '), 
                                                                 [('rev.', 'reference'), (f' {rev} ', None)]):
                            erro = True
                elif key == 'Numero_Revisao':
                    if '.dwg' in file:
                        rev_str = filter_str(text_data, [('review', None)])
                    else:
                        rev_str = filter_str(text_data, [('rev.', 'andritz')])
                    rev_str = [int(x) if x.isdigit() else x for x in rev_str.replace('\n', ' ').split(' ')]
                    if int(greendocs_data[key]) not in rev_str:
                        erro = True
                elif key == 'Titulo' and greendocs_data['Numero_do_cliente']:
                    if greendocs_data[key][0] not in text_data and greendocs_data[key][1] not in text_data:
                        erro = True
                elif key == 'Titulo_Doc_Projeto' and greendocs_data['Numero_do_cliente']:
                    if greendocs_data[key] not in text_data:
                        erro = True
                else:
                    if greendocs_data[key] not in text_data:
                        if key == 'TAG' and '3141.C.ESM.0009' in file:
                            pass
                        else:
                            erro = True
            if erro:
                error_list.append((tipo_erros.get(key),
                                   f' greendocs: {greendocs_data[key]}'))
    else:
        raise Exception('Erro 10: O ambiente não foi mapeado.')
    text_error = {x[0]:x[1]+y for x, y in error_list}
    return text_error


def put_text(text_error, nome_doc, rev, tipo_item, file, text_data):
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
    g_rev, atividade_destino = get_num_rev(nome_doc, tipo_item)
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
                revision = {'Preliminar':(' PR ', 'preliminary'), 'Para Aprovação':(' FA ', 'for approval'), 
                    'Para Informação':(' FI ', 'for information'), 'Para Comentários':(' CO ', 'for comments'), 
                    'Liberado para Execução':(' RE ','released for execution'), 
                    'Liberado para Detalhamento':(' RD ', 'released for detailing'),
                    'Conforme Construído':(' AB ', 'as built'), 'Cancelado':(' CA ','canceled'),
                    'Certificado':(' ', 'certified')}
                f_str = filter_str(text_data.replace('\n', ' '), [('rev.', 'reference'), (f' {rev} ', None)])
                finalidade = ''
                for key in revision:
                    if revision[key][0] in f_str or revision[key][1] in f_str:
                        finalidade = key     
                        break                                    
                atividade_destino = 'Em_Revisao'
                flx = f'RevisaoDocumento={rev-1}&AtividadeDestino={atividade_destino}'#Em Revisão, novo arquivo
                new = (True, f',"Finalidade_do_documento":"{finalidade}","Revisao_do_cliente":{rev}'+'}&GerarRevisao=sim')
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
    campos = f'"{campo_error}":"{text}","Status":"{status[1]}","IA_VERIFICOU":"True"{new[1]}'#Insere a var. FLX
    url = (f'https://a1.hom.greendocs.net/api/v2/items?NomeDocumento={nome_doc}'
           f'&TipoItem={tipo_item}&RevisaoDocumento={rev}&Campos=' '{'+campos)
    #a1.hom.greendocs.net
    #greendocs.a1.ind.br
    request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
    #Verifica se a revisão está correta antes de fazer o upload.
    g_rev, atividade = get_num_rev(nome_doc, tipo_item)
    if rev != g_rev:
        raise Exception('Erro 11: Falha ao alterar documento, o arquivo não foi alterado.')
    #elif atividade != 'Aprovado.' or atividade != ''
    reason = 'campos do greendocs atualizados'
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
    yield_dict = {'tipo_item': [(30083, '2094'), (30024, '2121')], 'percent': 0, 'files': ''}
    if tipo_item not in (30083, 30024):
        raise Exception('Erro 0: tipo_item {tipo_item} fornecido não foi mapeado.')
    elif path:
        if type(path) != list:
            raise Exception('Erro 1: path deve ser uma lista.')
        c=0
        for file in path:
            ext = file.split('.')[-1]
            nome_doc = file.split('/')[-1].replace('.' + ext, '')
            if ext in ('xlsx', 'xls', 'dwg', 'DWG', 'docx', 'doc', 'pdf') and '~$' not in file:
                list_docs.append((file, nome_doc))
            c+=1
            yield_dict['percent'] = round(50*c/(len(path)), 2)
            yield yield_dict
    else:
        if tipo_item == 30083:
            projeto = 30030
        else:
            raise Exception(f'Erro 3: As pendências não foram mapeadas para {tipo_item}')
        # Verifica se o documento está em pendência.
        url1 = (f'https://a1.hom.greendocs.net/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
                '{16:"0|_|Documentos - Verificação DH - Execução"}')
        request1 = get(url1, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        response1 = request1.json()
        yield_dict['percent'] = 25.0
        yield yield_dict
        url2 = (f'https://a1.hom.greendocs.net/api/v2/items?projeto={projeto}&idTipoItem={tipo_item}&camposPesquisa='
                '{16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}')
        request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'Greendocs@2020'))
        response2 = request2.json()
        response = response1 + response2
        list_docs = [('', x['Nome_Documento']) for x in response]
        yield_dict['percent'] = 50.0
        yield yield_dict
    yield_dict['percent'] = 50.0
    yield yield_dict
    #Cria a pasta dos reports.
    while True:
        tmp = NamedTemporaryFile().name
        if tmp.split('\\')[-1] not in listdir(dirname(tmp)):
            break
    mkdir(tmp)
    tam = len(list_docs)*5
    c=0
    for file, nome_doc in list_docs:
        if not file:
            file = download_doc(nome_doc, tipo_item, tmp)
        ext = file.split('.')[-1].lower()
        c += 1
        yield_dict['percent'] = round(50*c/tam+50, 2)
        yield yield_dict
        print(nome_doc)
        greendocs_data, nome_doc = get_response(nome_doc, tipo_item, ext)#Corrigir para outros ambientes.
        c += 1
        yield_dict['percent'] = round(50*c/tam+50, 2)
        yield yield_dict
        #Verifica o tipo de arquivo para obter os textos.
        text_data, code_error = text_from_file(file)
        c += 1
        yield_dict['percent'] = round(50*c/tam+50, 2)
        yield yield_dict
        #Caso o template tenha a tag.
        if code_error:
            text_error = {0: code_error}
        elif text_data:
            text_error = get_text_error(text_data, greendocs_data, file, tipo_item)#Corrigir para outros ambientes.
        else:
            text_error = {0: 'Nenhuma informação foi encontrada dentro do arquivo.'}
        c += 1
        yield_dict['percent'] = round(50*c/tam+50, 2)
        yield yield_dict
        rev = int(greendocs_data['Numero_Revisao'])
        reason = put_text(text_error, nome_doc, rev, tipo_item, file, text_data)#Corrigir para outros ambientes.
        c += 1
        yield_dict['percent'] = round(50*c/tam+50, 2)
        yield yield_dict
        with open(f'{tmp}/report_{ext}.txt', 'a+') as new_file:
            new_file.write(f'Data: {strftime("%H:%M:%S %d/%m/%Y")}\n')
            new_file.write(f'Nome Documento: {nome_doc} File: {file.split("/")[-1]}\n')
            new_file.writelines([f'{x}: {text_error[x]}\n' for x in text_error])
            new_file.write(f'Reason: {reason}\n')
            new_file.write(f'\n{text_data}\n')
            new_file.write(f'\n{"-"*200}\n\n')
    with ZipFile(f'{tmp}.zip', 'w') as zip:
        for file in listdir(tmp):
            if '.txt' in file:
                zip.write(tmp+'/'+file, arcname=file)
    yield_dict['files'] = tmp+'.zip'
    yield yield_dict
