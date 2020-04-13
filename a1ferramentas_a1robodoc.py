# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho

Pytesseract:   
https://stackoverflow.com/questions/44619077/pytesseract-ocr-multiple-config-options

"""
#1.2.1
from pytesseract import image_to_string, pytesseract
from PIL import Image
from win32com.client import Dispatch
from numpy import array, rot90, NaN
#from matplotlib.pyplot import imshow, show, figure
from pdf2image import convert_from_path
from os import listdir, mkdir, remove
from time import sleep, time, strftime
from tkinter.filedialog import askopenfilename
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from requests import get, put
from pandas import ExcelFile, isnull, DataFrame
from docx import Document
from tkinter import messagebox

from a1ferramentas_a1rev import progress_bar


def check_path(path, label=None):
    """
    Verifica as pendências dentro da pasta e verifica se as informações estão iguais do greendocs,
    sobe a revisão caso o documento esteja correto.
    """
    #Verifica as pendências.
    list_docs = []
    files = listdir(path)
    bar = progress_bar(label, len(files), 'ETAPA 1/2 - Verificando Pendências')
    next(bar)  
    for file in files:
        nome_doc = file.split('_')[0]
        ext = file.split('.')[-1].lower()
        if ext in ('xlsx', 'dwg', 'docx', 'pdf'):
            list_docs.append((path+'/'+file, nome_doc))
        next(bar)
    return list_docs


def get_list_docs(tipo_item, label=None):
    """
    Verifica se o documento está em pendência e adiciona o nome do documento na lista de documentos para verificação.
    """
    bar = progress_bar(label, 2, 'ETAPA 1/2 - Extraindo Pendências')
    next(bar)
    #Verifica se o documento está em pendência.
    url1 = '''https://greendocs.a1.ind.br/api/v2/items?projeto=30030&idTipoItem=30083&camposPesquisa=
    {16:"0|_|Documentos - Verificação DH - Execução"}'''.replace('\n','')
    request1 = get(url1, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    response1 = request1.json()
    next(bar)
    url2 = '''https://greendocs.a1.ind.br/api/v2/items?projeto=30030&idTipoItem=30083&camposPesquisa=
    {16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}'''.replace('\n', '')
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    response2 = request2.json()
    next(bar)
    response = response1 + response2
    list_docs = [('', x['Nome_Documento']) for x in response]
    return list_docs


def download_doc(nome_doc, tipo_item):
    """
    Faz o download do documento com base no nome.
    """
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    arq = 'U:/greendocs_robodoc/'+request1.json()['Arquivos'][0]['Nome_Arquivo']
    url2 = f'https://greendocs.a1.ind.br/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    with open(arq, 'wb') as file:
        file.write(request2.content)
    return arq


def get_response(nome_doc, tipo_item):
    """
    Pega as informações do greendocs para o documento.
    """
    request1 = get(f"https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    response_doc = request1.json()
    request2 = get(f"https://greendocs.a1.ind.br/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    response_id  = request2.json()
    response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
    key_filter = lambda data, keys: {x:data[x].lower() for x in data if x in keys}
    if tipo_item == 30083:
        response_doc = key_filter(response_doc, ('Finalidade_de_Emissao', 'Ilha_AreaSubarea', 'Nome_Documento', 
                                  'Numero_Fornecedor', 'Numero_Revisao', 'Revisao_do_Fornecedor', 
                                  'Subtitulo', 'Tipo_de_Documento', 'Titulo', 'Unidade', 'NomeDownload'))    
    elif tipo_item == 30024:
        response_doc = key_filter(response_doc, ('Nome_Documento', 'Numero_do_cliente', 'Finalidade_do_documento', 
                                                 'Disciplina', 'Tipo_de_documento', 'Numero_Revisao'))    
    return response_doc


def file_converter(file, ext='pdf'):
    """
    Converte o formato do arquivo para o arquivo indicado,
    o formato padrão final é em pdf.
    """
    #Primeira conversão de tipo.
    poppler_path =  r'P:\APL\SEA\poppler-0.68.0\bin'
    if '.dwg' in file:
        #Abre o AutoCAD.
        for i in range(2):
            try:
                dsapp = Dispatch("DraftSight.Application")
                break
            except:
                sleep(10)
        dsapp.AbortRunningCommand()
        dsapp.Visible = False
        dsdoc = dsapp.OpenDocument2(file, 2, 0)#Default, Default.
        name = dsdoc.GetSheets()[1].Name#Layout
        dsdoc.GetSheet(name).Activate()
        settings = dsapp.GetPrintManager()
        settings.SetSheets([name])
        settings.Printer = 'PDF'
        settings.paperSize = 'ISO_expand_A1_(594.00_x_841.00_MM)'
        settings.Orientation = 0#Portrait
        settings.SetPrintRange(5, '', True, 656.17, 10.31, 831.14, 212.20)
        #dsPrintRange_SpecifyWindow, Named_View, Window, lower x, lower y, upper x, upper y.
        settings.SetPrintMargins(0, 0, 0, 0)
        settings.PrintOnCenter = True
        settings.scaleToFit = True
        file = file.replace(".dwg", ".pdf")
        settings.PrintOut(1, file)
        dsapp.CloseDocument(dsdoc.GetPathName(), True)
        path = file.replace("/"+file.split("/")[-1], "")
        while True:
            if file.split("/")[-1] in listdir(path):
                break
        sleep(5)
    elif '.xlsx' in file:
        #Abre o Excel.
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
    elif '.docx' in file:
        #Abre o Word.
        docx = Dispatch('Word.Application')
        win32_docx = docx.Documents.Open(file)
        file = file.replace('.docx', '.pdf')
        win32_docx.ExportAsFixedFormat(file, 17)
        win32_docx.Close()
        #docx.Quit()
    #Segunda conversão de tipo.
    if ext == 'pdf':
        return file
    elif ext == 'jpg':
        pages = convert_from_path(file, poppler_path=poppler_path)
        for page in pages:
            file = file.replace('.pdf', '.jpg')
            page.save(file, "JPEG")
            return file


def psm_test(img):
    """
    Retorna o texto para cada opção de psm.
    """
    for j in range(14):
        try:
            text = image_to_string(img, lang='por', config=f'--psm {j} --oem 1').replace(' \n\n', '')
        except:
            text = ''
        print(f"{text}\n\npsm={j}\n")
        yield


def text_from_file(file):
    """
    Extrai todos os textos de uma imagem.
    """
    pytesseract.tesseract_cmd =  'P:/APL/SEA/Tesseract-OCR/tesseract.exe'
    jpg_file = file_converter(file, 'jpg')
    img = Image.open(jpg_file).convert('L') #Para converter imagem em PB
    img = array(img)
    text = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '').strip().lower()
    return text
    

def filter_str(text, first, last):
    """
    Retorna o texto entre duas strings.
    """
    if first in text:
        st = text.index(first)+len(first)
    else:
        st = 0
    if last in text:
        nd = text.index(last)
    else:
        nd = None
    return text[st:nd]
        


def get_text_error(text_data, greendocs_data, file, tipo_item):
    """
    Cria uma lista com os erros encontrados.
    """
    erros = {
        30083:
            {'Numero_Fornecedor':(23, 'A numeração do projeto e do fornecedor deve ser a mesma no cadastro e no documento.'),
             }
             }
    erros = ('O formato do arquivo não pode ser revisado.',
            'A codificação da área deve seguir conforme descrito na LD.',
            'A nomenclatura da área deve seguir conforme descrito na LD.',
            'O campo área está divergente da área indicada na numeração.',
            'Campo área não preenchido.',
            'O padrão do arquivo eletrônico não foi reconhecido, seguir GRDT a FTB-NNN-LLL-LLL-LL-NNNM_N.',
            'Arquivo eletrônico em branco.',
            '''1 - Favor corrigir a linha X da capa do arquivo e nas demais folhas linha X e inserir a informação conforme template. 
            Este campo é destinado para a revisão do fornecedor, que condiz com o número ao lado. A página do documento é gerada 
            automaticamente na hora da impressão do documento, está configurada no rodapé.'''.replace('\n', ''),
            'Indicar a mesma finalidade do cadastro na GRDT e no documento.',
            'Marca com um "X" a finalidade do documento.',
            'O documento está com seu conteúdo incompleto.',
            'O histórico de descrição das revisões deve ser mantido.',
            'Favor preencher a descrição da revisão com as alterações feitas no documento.',
            'O preenchimento padrão da descrição da revisão "0" é EMISSÃO INICIAL, outras informações devem ser inseridas nas notas.',
            'Documento carregado não corresponde à numeração do cadastro.',
            'Finalidade não aceita para esta fase de fluxo.',
            'Tabela de Finalidade não encontrada.',
            'Líder da Ilha, favor verificar se a finalidade indicada atende esta etapa do processo.',
            'A finalidade do cadastro e no documento estão divergentes, verificar a correta e fazer alteração.',
            'A finalidade do documento deve ser a mesma do cadastro, ou deve ser atualizada na GRDT.',
            'O documento deve seguir a fonte padrão indicado no template.',
            'Em projeto na legenda preencher Três Barras Expansion Project.',
            'Não preenchida logo do fornecedor.',
            'A numeração do projeto e do fornecedor deve ser a mesma no cadastro e no documento.',
            'Quando não houver numeração do fornecedor preencher com "N/A".',
            'A numeração da lateral direita corresponde ao template, portanto não deve ser alterada.',
            'Verificar quantidade total de páginas e preencher corretamente na capa do documento.',
            'A data deve seguir o padrão DD/MM/AA.',
            '''Corrigir o subtítulo para que o que esta descrito no título não se repita, lembrando que na migração eles vão se unir. 
            (Exemplo: Título-Lista Subtítulo- Lista de Materiais).'''.replace('\n', ''),
            'A revisão do projeto e do fornecedor deve ser a mesma no cadastro e no documento.',
            'A cada reprovação do documento é necessário subir a revisão e preencher corretamente no documento e na GRDT.',
            'Revisão do Fornecedor: Preencher a revisão do fornecedor no cadastro/documento/GRDT.',
            'Preencher a revisão do fornecedor somente se houver a numeração do fornecedor, caso contrário preencher com "-".',
            'Verificar subtítulo do cabeçalho, deve ser igual da capa.',
            'O subtítulo no documento deve ser o mesmo da GRDT.',
            'A posição da tabela de finalidade não deve ser alterada.',
            'Em Projeto preencher: TBEP na tabela de revisões.',
            'Em Execução, Verificador, Aprovador preencher com sigla.',
            'Indicar o motivo da revisão N.',
            'Subir revisão do documento e indicar o motivo da revisão N.',
            'A informação da TAG deve ser preenchida no campo específico na GRDT.',
            'O template não deve ser modificado.',
            'Utilizar template/formato padrão do projeto.',
            'Preencher o tipo documental no documento conforme indicação na LD.',
            'O título no documento deve ser o mesmo previsto na LD e no cadastro do sistema.',
            'Versão do documento deve ser a padrão estipulada no WSR-1965-100-G-GZZ-0006 (Versão AutoCAD 2000).',
            'ÁREA - Diminuir o tamanho da fonte da descrição da área. De acordo com as orientações do Manual. Não Abreviar.',
            'NÚMERO DO PROJETO - Preencher o número do projeto no cadastro/documento/GRDT.',
            'Erro ao verificar tabela de revisão.')
    error_list = []
    for key in greendocs_data:
        if key == "Numero_Fornecedor":
            if greendocs_data["Numero_Fornecedor"] not in text_data:
                error_list.append(23)
            else:
                if greendocs_data["Revisao_do_Fornecedor"] not in text_data.split(greendocs_data["Numero_Fornecedor"])[-1]:
                    error_list.append(29)
        elif key == "Subtitulo":
            if greendocs_data["Subtitulo"] not in text_data:
                error_list.append(34)
        elif key == "Titulo":
            if greendocs_data["Titulo"] not in text_data:
                error_list.append(44)
        elif key == "Ilha_AreaSubarea":
            if greendocs_data["Ilha_AreaSubarea"] in text_data:
                error_list.append(1)
        elif key == "Nome_Documento":
            if greendocs_data["Nome_Documento"] not in text_data:
                error_list.append(2)
        elif key == "Tipo_de_Documento":
            if greendocs_data["Tipo_de_Documento"].split('-')[-1] not in text_data:
                error_list.append(43)
        elif key == "Numero_Revisao":
            rev = int(greendocs_data["Numero_Revisao"])
            if f'revisão: {rev}' not in text_data:
                error_list.append(29)
            if 'emissão inicial' in text_data:
                sub_text = filter_str(text_data, 'cancelled', 'emissão inicial')
                for i in range(rev, -1, -1):
                    if f'\n{i}' not in sub_text:
                        error_list.append(11)
                        break
            else:
                error_list.append(13)
        elif key == "Unidade":
            if greendocs_data["Unidade"].split('-')[-1] not in text_data:
                error_list.append(21)
        elif key == "Finalidade_de_Emissao":
            if 'x '+greendocs_data["Finalidade_de_Emissao"] not in text_data:
                error_list.append(18)
        elif key == "NomeDownload":
            if greendocs_data['NomeDownload'] not in file:
                error_list.append(14)
    error_list = set(error_list)
    text_error = {x:erros[x] for x in error_list}
    return text_error


def put_text(text_error, nome_doc, rev, tipo_item, arq):
    """
    Atualiza o campo de revisão da crítica.
    """
    text = ''
    flx = ''
    if 0 not in text_error:
        for sub_text in text_error.values():
            text += sub_text+"\n"
        if text:
            status = "IA Verificou e encontrou erros"
        else:
            if tipo_item == 30024:
                #Função fluxo
                if rev == 0: #A única excessão é a revisão 0
                    flx = '"AtividadeDestino":"Aguardando emissão"'
                else:
                    flx = '"AtividadeDestino":"Em Alteração"'
            status = "IA Verificou e não encontrou erros"
    else:
        status = "IA Falhou"
        text = text_error[0]
    # Atualiza os dados do documento
    text = text.strip().replace('"', "'")#Remove os espaços no inicio e no fim, substitui aspas duplas por aspas simples para conseguir inserir o texto.
    campos = '{"Resumo_da_Critica":"'+text+'","Status":"'+status+'","IA_VERIFICOU":"True"'+flx+'}'#Insere a var. FLX
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem={tipo_item}&RevisaoDocumento={rev}&Campos={campos}'
    request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    if flx:
        #Realiza Upload do arquivo
        urlf = f'https://greendocs.a1.ind.br/api/v2/files?NomeDocumento={nome_doc}&TipoItem={tipo_item}'#&RevisaoDocumento={rev_doc}'
        up = {'file': open(arq, 'rb')} #Informa arquivo para Upload
        r = put(urlf,files=up,auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
        print(r.status_code)
    return request1.reason


def check_files(tipo_item, label=None, path=None):
    """
    Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
    ao final retorna um relatório do que foi revisado.
    """
    #time1 = time()
    if path and tipo_item == 30024:
        list_docs = check_path(path, label)
    else:
        list_docs = get_list_docs(tipo_item, label)
    #Cria a pasta dos reports
    if 'greendocs_robodoc' not in listdir('U:/'):
        mkdir('U:/greendocs_robodoc')
    bar = progress_bar(label, len(list_docs)*5, 'ETAPA 2/2 - Verificando Arquivos')
    next(bar)
    for file, nome_doc in list_docs:
        code_error = ''
        if not file:
            file = download_doc(nome_doc, tipo_item)
        ext = file.split('.')[-1]
        next(bar)
        greendocs_data = get_response(nome_doc, tipo_item)#Corrigir para outros ambientes.
        next(bar)
        #Verifica o tipo de arquivo para obter os textos.
        try:
            text_data = text_from_file(file)
        except Exception as error:
            code_error = error
            text_data = None
        next(bar)
        #Caso o template tenha a tag.
        if code_error:
            text_error = {0: code_error}
        elif text_data:
            text_error = get_text_error(text_data, greendocs_data, file, tipo_item)#Corrigir para outros ambientes.
        else:
            text_error = {0: 'Nenhuma informação foi encontrada dentro do arquivo.'}
        next(bar)
        rev = int(greendocs_data['Numero_Revisao'])
        reason = put_text(text_error, nome_doc, rev, file, tipo_item)
        next(bar)
        with open(f'U:/greendocs_robodoc/report_{ext}.txt', 'a+') as new_file:
            new_file.write(f'Data: {strftime("%H:%M:%S %d/%m/%Y")}\n')
            new_file.write(f'Nome Documento: {nome_doc}\n')
            new_file.writelines([f'{x}: {text_error[x]}\n' for x in text_error])
            new_file.write(f'Reason: {reason}\n\n')
    #dtime = time() - time1
    #print(dtime)
    for file in listdir('U:/greendocs_robodoc'):
        if 'report' not in file:
            remove('U:/greendocs_robodoc/'+file)
    return 'U:/greendocs_robodoc'
