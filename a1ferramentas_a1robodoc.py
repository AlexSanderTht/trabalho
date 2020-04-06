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
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from requests import get, put
from pandas import ExcelFile, isnull, DataFrame
from docx import Document
from tkinter import messagebox

from a1ferramentas_a1rev import progress_bar


def get_list_docs(label=None):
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


def download_doc(nome_doc):
    """
    Faz o download do documento com base no nome.
    """
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083'
    request1 = get(url, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    arq = 'U:/greendocs_robodoc/'+request1.json()['Arquivos'][0]['Nome_Arquivo']
    url2 = f'https://greendocs.a1.ind.br/api/v2/files?NomeDocumento={nome_doc}&TipoItem=30083'
    request2 = get(url2, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    with open(arq, 'wb') as file:
        file.write(request2.content)
    return arq


def get_response(nome_doc):
    """
    Pega as informações do greendocs para o documento.
    """
    request1 = get(f"https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    response_doc = request1.json()
    request2 = get(f"https://greendocs.a1.ind.br/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}", 
                   auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    response_id  = request2.json()
    response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
    for key in response_doc:
        if type(response_doc[key]) == str:
            response_doc[key] = response_doc[key].lower()
        else:
            response_doc[key] = ''
    return response_doc


def psm_test(img):
    """
    Retorna o texto para cada opção de psm.
    """
    for j in range(14):
        try:
            text = image_to_string(img, lang='por', config=f'--psm 4 --oem {j}').replace(' \n\n', '')
        except:
            text = ''
        print(f"{text}\n\npsm={j}\n")
        yield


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


def get_finalidade_emissao(tabela_finalidade):
    """
    Encontra a finalidade de emissão por meio da tabela de finalidade.
    """
    psm = '10'
    shape = tabela_finalidade.shape
    y, x = int(shape[0]/11), shape[1]
    finalidade_emissao = ""
    finalidades = ('para comentários',
                   'para informação',
                   'para cotação',
                   'para compra',
                   'para detalhamento',
                   'para construção',
                   'para fabricação',
                   'certificado',
                   'conforme fornecido',
                   'conforme construído',
                   'cancelado')
    for k in range(11):
        img2 = tabela_finalidade[y*k+5:y*(k+1)-5, 10:x-10]
        #figure(figsize=(9.6, 7.2))
        #imshow(img2, cmap="gray")
        #show()
        msg = image_to_string(img2, lang='por', config='--psm '+psm)
        #print(msg)
        if msg.lower().strip() == 'x':
            finalidade_emissao = f"{msg}_{finalidades[k]}"
            break
    return finalidade_emissao


def fill_verify(img, rel=0.05):
    """
    Verifica se o preenchimento da área é maior que a relação fornecida.
    """
    img = 1*(img < 220)
    size = img.shape[0]*img.shape[1]
    rel_size = img.sum()/size
    if rel_size > rel:
        return 'Logo'
    else:
        return ''


def get_numero_revisao(img):
    """
    Pega parte do histórico de revisões para docx.
    """
    text = image_to_string(img, lang='por', config='--psm 6')
    format_text = ''
    for sub in text.split('\n'):
        if sub[0].isnumeric():
            format_text += '\n'+sub
        else:
            format_text += ' '+sub
    return format_text[1:]


def num_rev(text):
    """
    Encontra o valor da revisão atual pelo histórico de revisões.
    """
    revisao_atual = [format_ind(x[0]) for x in text.split("\n") if x != ""]
    return str(max(revisao_atual))


def tipo_format(text):
    """
    Encontra a sigla do tipo de documento.
    """
    words = text.split(' ')
    if len(words[0]) == 2:
        return words[0]
    else:
        tipo = ''
        for word in words:
            if word != 'de' and len(tipo) < 2:
                tipo += word[0]
        return tipo


def format_ind(ind):
    """
    Formata o índice.
    """
    try:
        ind = int(ind)
    except:
        if ind == "o":
            ind = 0
        else:
            ind = NaN
    return ind


def verify_string(text1, text2):
    """
    Input:
        text1: str
            Texto extraido da imagem.
        text2: str
            Texto extraido do greendocs.
    Output:
        result: bool
            True se os textos são diferentes e False se os textos são iguais.
    """
    #Quebra o texto por espaços ou por traço, cada caractere será comparado caso a quebra não funcione.
    result_list = []
    for i in range(len(text1)):
        #A lista de casos deve ser atualizada com as possíveis soluções.
        sub_result = False
        if i < len(text2):
            if text1[i] == text2[i]:
                sub_result = True
            elif text1[i].replace('l', '1') == text2[i]:
                sub_result = True
            elif text1[i].replace('|', '1') == text2[i]:
                sub_result = True
            elif text1[i].replace('o', '0') == text2[i]:
                sub_result = True
            elif text1[i].replace('e', 'é') == text2[i]:
                sub_result = True
            elif text1[i].replace('a', 'à') == text2[i]:
                sub_result = True
            elif text1[i].replace('6', 'g') == text2[i]:
                sub_result = True
        result_list.append(sub_result)
    #Verifica se algum erro foi encontrado.
    if False in result_list:
        return True
    else:
        return False


def dwg_template(file):
    """
    Verifica o tipo de arquivo e faz as converções necessárias para conseguir os textos,
    as posições precisam ser ajustadas para o correto funcionamento.
    file: str
        Arquivo que será verificado.
    """
    #Carrega o arquivo de imagem.
    #pytesseract.tesseract_cmd =  'P:/APL/SEA/Tesseract-OCR/tesseract.exe'
    jpg_file = file_converter(file, 'jpg')
    img = Image.open(jpg_file).convert('L') #Para converter imagem em PB
    img = array(img)
    #Numero_Revisao = Revisao_Projeto
    #Tag_Documento não tem no greendocs
    #Chaves iguais do greendocs.
    #Lista de imagens.
    tag_list = (rot90(img[4210:4460, 6565:6620], k=3), rot90(img[4010:4370, 6550:6620], k=3), rot90(img[3740:4245, 6520:6620], k=3),
                rot90(img[3350:4070, 6570:6620], k=3), img[4620:4670, 2000:2550], img[2070:2100, 150:420])
    #Verifica se a tag pode ser utilizada.
    dwg_template = {'WSR-1965-100-G-TEM-0006':'A0', 'WSR-1965-100-G-TEM-0007':'A1', 'WSR-1965-100-G-TEM-0008':'A2', 
                    'WSR-1965-100-G-TEM-0009':'A3', 'WSR-1965-100-G-TEM-0010':'A4', 'WSR-1965-100-G-TEM-0013':'A1', 
                    'WSR-1965-100-G-TEM-0025':'A3', 'WSR-1965-100-G-TEM-0026':'A3', 'WSR-1965-100-G-TEM-0028':'A1', 
                    'WSR-1965-100-G-TEM-0029':'A3', 'WSR-1965-100-G-TEM-0035':'A3', 'WSR-1965-100-G-TEM-0043':'A2'}
    paper_size = ''
    for tag_documento in tag_list:
        tag_documento = image_to_string(tag_documento, lang='por', config='--psm 6')
        if len(tag_documento) >= 23:
            tag_documento = tag_documento[:23]
            if tag_documento in dwg_template:
                paper_size = dwg_template[tag_documento]
                break
    if not paper_size:
        return {'Tag_Documento':''}
    keys = ['Revisao_do_Fornecedor', 'Numero_Fornecedor', 'Subtitulo',
            'Titulo', 'Ilha_AreaSubarea', 'Revisao_Projeto',
            'Nome_Documento', 'Tipo_de_Documento', 'Numero_Revisao',
            'Unidade', 'Finalidade_de_Emissao', 'Logo_Fornecedor',
            'Conteudo']
    #Lista de imagens.
    values = {'A0':#WSR-1965-100-G-TEM-0006
        [(img[4580:4615, 6405:6560],'6'), (img[4580:4620, 5810:6140],'6'), (img[4535:4580, 5810:6560],'4'),
         (img[4505:4540, 5810:6560],'8'), (img[4475:4505, 5810:6290],'6'), (img[4410:4435, 6290:6550],'6'),
         (img[4365:4405, 6080:6560],'6'), (img[4365:4405, 5590:6075],'4'), (img[4250:4340, 5590:6560],'4'),
         (img[4440:4470, 5810:6290],'6'), (img[3520:4005, 6230:6280],'10'), (img[4505:4620, 5590:5810],'10'),
         (img[60:4615, 150:5585],'3')],
         'A1':#WSR-1965-100-G-TEM-0007
        [(img[4540:4590, 6325:6540],'6'), (img[4540:4590, 5470:5950],'6'), (img[4475:4535, 5475:6535],'4'),
         (img[4430:4485, 5475:6535],'8'), (img[4380:4430, 5475:6150],'6'), (img[4300:4330, 6160:6535],'6'),
         (img[4230:4290, 5855:6540],'6'), (img[4230:4290, 5170:5850],'4'), (img[3800:4195, 5170:6540],'1'),
         (img[4330:4380, 5480:6150],'6'), (img[3035:3730, 6070:6150],'10'), (img[4430:4590, 5170:5470],'10'),
         (img[85:4595, 200:5160],'10')],
         'A2':#WSR-1965-100-G-TEM-0008
        [(img[4480:4560, 6200:6500],'6'), (img[4500:4560, 5000:5665],'6'), (img[4380:4480, 5000:6500],'4'),
         (img[4330:4405, 5000:6500],'8'), (img[4270:4325, 5000:5960],'6'), (img[4140:4200, 5955:6500],'6'),
         (img[4050:4125, 5530:6500],'6'), (img[4050:4130, 4560:5530],'4'), (img[3380:3995, 4560:6500],'4'),
         (img[4200:4260, 5000:5960],'6'), (img[2357:3330, 5840:5950],'10'), (img[4330:4550, 4560:4985],'10'),
         (img[120:4555, 295:4555],'10')],
         'A3':#WSR-1965-100-G-TEM-0009
        [(img[4400:4510, 6020:6450],'6'), (img[4400:4510, 4320:5275],'6'), (img[4280:4400, 4600:6450],'4'),
         (img[4190:4285, 4515:6450],'4'), (img[4075:4180, 4330:5680],'6'), (img[3915:4000, 5675:6450],'6'),
         (img[3780:3900, 5080:6450],'6'), (img[3785:3900, 3710:5070],'4'), (img[3345:3715, 3705:6450],'1'),
         (img[4000:4100, 4330:5680],'6'), (img[1400:2775, 5500:5670],'10'), (img[4190:4500, 3700:4310],'10'),
         (img[170:3400, 410:5515],'10')],
         'A4':#WSR-1965-100-G-TEM-0010
        [(img[4480:4590, 4445:4870],'6'), (img[4480:4590, 2690:3670],'12'), (img[4340:4470, 2700:4870],'7'),
         (img[4260:4360, 2700:4870],'12'), (img[4140:4250, 2700:4100],'6'), (img[3970:4060, 4095:4870],'6'),
         (img[3850:3960, 3475:4870],'12'), (img[3850:3960, 2060:3460],'4'), (img[3030:3745, 2060:4870],'4'),
         (img[4060:4160, 2690:4090],'6'), (img[1830:3000, 4080:4210],'10'), (img[4260:4580, 2060:2680],'10'),
         (img[90:3300, 2060:4080],'10')]}
    #Lista de ajustes comentada.
    if paper_size == 'A3' and tag_documento != 'WSR-1965-100-G-TEM-0009':
        #a tabela finalidade está em outro posição nos outros templates.
        values['A3'][10] = (img[1750:3135, 5515:5675],'10')
        if tag_documento != 'WSR-1965-100-G-TEM-0035':
            #A área de conteúdo é diferente, exceto tag 35.
            values['A3'][12] = (img[165:3770, 410:3690],'10')
    elif paper_size == 'A2' and tag_documento == 'WSR-1965-100-G-TEM-0043':
        #O documento 43 não tem a tabela finalidade, então a finalidade do documento deve ser utilizada
        values['A2'][10] = (img[3590:3820, 4565:6500], '6')
        #Área do conteúdo é diferente.
        values['A2'][12] = (img[385:3865, 675:4550], '6')
    #Dicionário que ira receber os textos.
    text_data = {keys[i]:values[paper_size][i] for i in range(len(keys))}
    for key in text_data:
        #Mostra a imagem
        #figure(figsize=(9.6, 7.2))
        #imshow(text_data[key][0], cmap="gray")
        #show()
        #psm_test(text_data[key][0])
        #Tratamento de imagem.
        if key == 'Finalidade_de_Emissao':
            if tag_documento == 'WSR-1965-100-G-TEM-0043':
                text_data['Finalidade_de_Emissao'] = 'x_'+image_to_string(text_data[key][0], lang='por', config='--psm '+text_data[key][1])
            else:
                text_data['Finalidade_de_Emissao'] = get_finalidade_emissao(text_data['Finalidade_de_Emissao'][0])
        elif key == 'Logo_Fornecedor':
            text_data['Logo_Fornecedor'] = fill_verify(text_data['Logo_Fornecedor'][0])
        elif key == 'Conteudo':
            text_data['Conteudo'] = fill_verify(text_data['Conteudo'][0], 0.005)#rel_size pode depender do documento.
        elif key == 'Numero_Revisao':
            text_psm1 = image_to_string(text_data[key][0], lang='por', config='--psm 1').strip()
            text_psm4 = image_to_string(text_data[key][0], lang='por', config='--psm 4').strip()
            if text_psm4[0].isnumeric():
                text_data[key] = text_psm4
            elif text_psm1[0].isnumeric():
                text_data[key] = text_psm1
            else:
                text_data[key] = ' '
        else:
            text_data[key] = image_to_string(text_data[key][0], lang='por', config='--psm '+text_data[key][1]) #Convertendo imagem em texto.
        #Tratameno de string.
        if ':' in text_data[key]:
            text_data[key] = text_data[key].split(':')[1]
        text_data[key] = text_data[key].strip().lower()
        if key == "Numero_Fornecedor":
            text_data[key] = text_data[key].replace(" ", "_")
        elif key == 'Numero_Revisao':
            text_data[key] = text_data[key].replace('|', '').replace(')', '').replace('(', '').replace('[', '').replace(']', '').replace('.', '')
        elif key == 'Revisao_Projeto' or key == 'Revisao_do_Fornecedor':
            if not text_data[key]:
                text_data[key] = '-'
    text_data.update({'File':file.split("/")[-1].split('.')[0].lower()})
    return text_data


def xlsx_template(file):
    """
    Extrai os textos do arquivo excel.
    """
    #Abre o arquivo de excel para converter de excel para pdf
    jpg_file = file_converter(file, 'jpg')
    img = Image.open(jpg_file).convert('L') #Para converter imagem em PB
    img = array(img)
    #Extrai as outras informações do excel.
    pd_wb = ExcelFile(file)
    pd_sheet = pd_wb.parse(header=None)
    keys = ['Revisao_do_Fornecedor', 'Numero_Fornecedor', 'Subtitulo',
            'Titulo', 'Ilha_AreaSubarea', 'Revisao_Projeto',
            'Nome_Documento', 'Tipo_de_Documento',
            'Numero_Revisao', 'Unidade', 'Finalidade_de_Emissao',
            'Logo_Fornecedor']
    xlsx_template_30 = ('WSR-1965-100-G-TEM-0030', 'WSR-1965-100-G-TEM-0015', 'WSR-1965-100-G-TEM-0016', 'WSR-1965-100-G-TEM-0017',
                        'WSR-1965-100-G-TEM-0018', 'WSR-1965-100-G-TEM-0019', 'WSR-1965-100-G-TEM-0020', 'WSR-1965-100-G-TEM-0022',
                        'WSR-1965-100-G-TEM-0023', 'WSR-1965-100-G-TEM-0024', 'WSR-1965-100-G-TEM-0037', 'WSR-1965-100-G-TEM-0046')
    xlsx_template_31 = ('WSR-1965-100-G-TEM-0031', 'WSR-1965-100-G-TEM-0021', 'WSR-1965-100-G-TEM-0042', 'WSR-1965-100-G-TEM-0045')
    xlsx_template_andritz = ('Andritz Brasil Ltda', )
    #Verifica qual é o template.
    tag_documento = ''
    for template in (xlsx_template_30, xlsx_template_31, xlsx_template_andritz):
        if template == xlsx_template_30:
            tag = pd_sheet[1].iloc[-1]
            if type(tag) == str:
                tag = tag[:23]
        elif template == xlsx_template_31:
            tag = pd_sheet[0].iloc[-1]
            if type(tag) == str:
                tag = tag[:23]
        elif template == xlsx_template_andritz:
            tag = pd_sheet[0].iloc[-2]
        if tag in template:
            tag_documento = tag
            break
    if not tag_documento:
        return {'Tag_Documento':''}
    if tag_documento in xlsx_template_30:
        Logo_Fornecedor = fill_verify(img[2040:2245, 1845:2155])
        Numero_Revisao = ''
        c = 0
        for j in range(20, 30):
            if not isnull(pd_sheet[j].iloc[2]):
                sub_str = f'{c} @ {pd_sheet[j].iloc[2].strftime("%d/%m/%Y")} '
                for i in range(3, 7):
                    sub_str += str(pd_sheet[j].iloc[i])+' '
                Numero_Revisao += sub_str+'\n'
                c+=1
        Finalidade_de_Emissao = get_finalidade_emissao(img[770:1630, 2720:2810])
        values = [pd_sheet[30].iloc[38], pd_sheet[22].iloc[38], pd_sheet[23].iloc[35],
                      pd_sheet[23].iloc[33], pd_sheet[22].iloc[32], pd_sheet[30].iloc[30],
                      pd_sheet[26].iloc[28], pd_sheet[19].iloc[28],
                      Numero_Revisao, pd_sheet[22].iloc[31], Finalidade_de_Emissao,
                      Logo_Fornecedor]
    elif tag_documento in xlsx_template_31:
        Logo_Fornecedor = fill_verify(img[340:480, 290:520])
        Numero_Revisao = ''
        c = 0
        for j in range(2, 17):
            if not isnull(pd_sheet[j].iloc[76]):
                sub_str = f'{pd_sheet[0].iloc[c+12]} {pd_sheet[1].iloc[c+12]} {pd_sheet[j].iloc[76].strftime("%d/%m/%Y")} '
                for i in range(77, 81):
                    sub_str += str(pd_sheet[j].iloc[i])+' '
                Numero_Revisao += sub_str+'\n'
            c+=1
        Finalidade_de_Emissao = ''
        c = 0
        for i in range(38, 60, 2):
            if not isnull(pd_sheet[13].iloc[i]):
                Finalidade_de_Emissao = f'{c}_{pd_sheet[13].iloc[i]}'
                break
            c+=1
        values = [pd_sheet[16].iloc[8], pd_sheet[5].iloc[8], pd_sheet[5].iloc[6],
                      pd_sheet[5].iloc[4], pd_sheet[5].iloc[3], pd_sheet[16].iloc[1],
                      pd_sheet[10].iloc[0], pd_sheet[0].iloc[0],
                      Numero_Revisao, pd_sheet[5].iloc[2], Finalidade_de_Emissao,
                      Logo_Fornecedor]
    elif  tag_documento in xlsx_template_andritz:
        Numero_Revisao = ''
        for i in range(33, 42):
            if not isnull(pd_sheet[0].iloc[i]):
                sub_str = (f'{pd_sheet[0].iloc[i]} {pd_sheet[1].iloc[i].strftime("%d/%m/%Y")} {pd_sheet[2].iloc[i]} '
                           f'{pd_sheet[3].iloc[i]} {pd_sheet[7].iloc[i]}')
                Numero_Revisao += sub_str+'\n'
        values = ['Revisao_do_Fornecedor', pd_sheet[6].iloc[5], pd_sheet[2].iloc[22], 
                  pd_sheet[2].iloc[20], pd_sheet[2].iloc[16], pd_sheet[6].iloc[6], 
                  pd_sheet[6].iloc[7], pd_sheet[2].iloc[22], 
                  Numero_Revisao, pd_sheet[2].iloc[18], 'x_'+pd_sheet[6].iloc[8], 
                  'Logo_Fornecedor']
    else:
        return {'Tag_Documento':''}
    #Dicionário que ira receber os textos.
    text_data = {keys[i]:str(values[i]).strip().lower() for i in range(len(keys))}
    text_data.update({'File':file.split("/")[-1].split('.')[0].lower()})
    return text_data


def docx_template(file):
    """
    Extrai os textos do arquivo word.
    """
    #Abre o arquivo de excel para converter de excel para pdf
    jpg_file = file_converter(file, 'jpg')
    img = Image.open(jpg_file).convert('L') #Para converter imagem em PB
    img = array(img)
    #Extrai as outras informações do word.
    docx = Document(file)
    table = docx.tables[0]
    table_values = [[cell.text for cell in row.cells] for row in table.rows]
    table = DataFrame(table_values)
    tag_documento = image_to_string(img[2070:2100, 150:420], lang='por', config='--psm 3')[:23]
    #verificar se a identificação do template foi encontrada.
    keys = ['Revisao_do_Fornecedor', 'Numero_Fornecedor', 'Subtitulo',
            'Titulo', 'Ilha_AreaSubarea', 'Revisao_Projeto',
            'Nome_Documento', 'Tipo_de_Documento', 'Numero_Revisao',
            'Unidade', 'Finalidade_de_Emissao', 'Logo_Fornecedor']
    docx_template = ('WSR-1965-100-G-TEM-0012', 'WSR-1965-100-G-TEM-0041')
    if tag_documento in docx_template:
        Numero_Revisao = ''
        indice_revisoes = get_numero_revisao(img[570:1060,160:1550]).split('\n')
        c = 0
        for j in [2, 5, 6, 7, 8, 10, 12, 15, 18]:
            if table[j].iloc[-7] != '':
                sub_str = indice_revisoes[c]+' '
                for i in [-6, -5, -4, -3]:
                    sub_str += str(table[j].iloc[i])+' '
                Numero_Revisao += sub_str.strip()+'\n'
            c+=1
        Finalidade_de_Emissao = get_finalidade_emissao(img[1095:1640, 1060:1150])
        Logo_Fornecedor = fill_verify(img[290:460, 160:290])
        values = [table[17].iloc[6], table[4].iloc[6], table[4].iloc[5],
                  table[4].iloc[4], table[3].iloc[3], table[16].iloc[1],
                  table[11].iloc[0], table[0].iloc[0], Numero_Revisao,
                  table[3].iloc[2], Finalidade_de_Emissao, Logo_Fornecedor]
    else:
        return {'Tag_Documento':''}
    #Dicionário que ira receber os textos.
    text_data = {keys[i]:str(values[i]).strip().lower() for i in range(len(keys))}
    text_data.update({'File':file.split("/")[-1].split('.')[0].lower()})
    return text_data


def templates(file):
    """
    Verifica o tipo de arquivo para selecionar o melhor template.
    """
    #as funções devem retornar o erro 25 caso a identificação do template não seja encontrada.
    pytesseract.tesseract_cmd =  'P:/APL/SEA/Tesseract-OCR/tesseract.exe'
    if '.pdf' in file:
        text_data = {'error':'pdf não pode ser revisado.'}
    elif '.dwg' in file.lower():
        text_data = dwg_template(file)
    elif '.xlsx' in file:
        text_data = xlsx_template(file)
    elif '.docx' in file:
        text_data = docx_template(file)
    return text_data


def text_from_file(file):
    """
    Extrai todos os textos de uma imagem.
    """
    jpg_file = file_converter(file, 'jpg')
    img = Image.open(jpg_file).convert('L') #Para converter imagem em PB
    img = array(img)
    text = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '').strip().lower()
    return text
    

def get_text_error(text_data, greendocs_data, ext, new):
    """
    Cria uma lista com os erros encontrados.
    """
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
    if new:
        ignore_ind = (39, )
    else:
        ignore_ind = ()
    error_list = []
    if text_data.get('Numero_Revisao'):
        rev = num_rev(text_data["Numero_Revisao"])
    else:
        if 'Numero_Revisao' in text_data:
            text_data.pop('Numero_Revisao')
        if 'Revisao_Projeto' in text_data:
            text_data.pop('Revisao_Projeto')
    for key in text_data:
        if key == "Revisao_do_Fornecedor":
            if not text_data["Numero_Fornecedor"] and text_data["Revisao_do_Fornecedor"]:
                error_list.append(32)
            if not text_data["Revisao_do_Fornecedor"]:
                error_list.append(31)
            if verify_string(text_data["Revisao_do_Fornecedor"], greendocs_data["Revisao_do_Fornecedor"]):
                error_list.append(29)
        elif key == "Numero_Fornecedor":
            if '_' not in greendocs_data["Numero_Fornecedor"]:
                text_data["Numero_Fornecedor"] = text_data["Numero_Fornecedor"].replace('_', ' ')
            if not text_data["Numero_Fornecedor"]:
                error_list.append(24)
            if verify_string(text_data["Numero_Fornecedor"], greendocs_data["Numero_Fornecedor"]):
                error_list.append(23)
        elif key == "Subtitulo":
            if text_data["Titulo"] in text_data["Subtitulo"]:
                error_list.append(28)
            if verify_string(text_data["Subtitulo"], greendocs_data["Subtitulo"]):
                error_list.append(34)
        elif key == "Titulo":
            if verify_string(text_data["Titulo"], greendocs_data["Titulo"]):
                error_list.append(44)
        elif key == "Ilha_AreaSubarea":
            if len(text_data["Ilha_AreaSubarea"]) >= 3 and len(text_data["Nome_Documento"]) >= 7:
                if verify_string(text_data["Ilha_AreaSubarea"][:3], greendocs_data["Ilha_AreaSubarea"][:3]):
                    error_list.append(1)
                if verify_string(text_data["Ilha_AreaSubarea"][:3], text_data["Nome_Documento"][4:7]):
                    error_list.append(3)
            else:    
                error_list.append(4)
        elif key == "Revisao_Projeto":
            if text_data["Revisao_Projeto"] != rev:
                error_list.append(39)
        elif key == "Nome_Documento":
            if verify_string(text_data["Nome_Documento"], greendocs_data["Nome_Documento"]):
                error_list.append(2)
        elif key == "Tipo_de_Documento":
            if len(text_data["Nome_Documento"].split("-")) >= 5:
                if verify_string(tipo_format(text_data["Tipo_de_Documento"]), text_data["Nome_Documento"].split("-")[4]):#Usar a abreviação
                    error_list.append(43)
        elif key == "Tag_Documento":
            if not text_data["Tag_Documento"]:
                return [(25, erros[25])]
        elif key == "Numero_Revisao":#
            if verify_string(rev, greendocs_data["Numero_Revisao"]):
                error_list.append(29)
            lines = text_data["Numero_Revisao"].split("\n")
            rev_value = lines[0][0].replace('o', '0').replace('l', '1')
            if rev_value.isnumeric():
                rev_value = int(rev_value)
            else:
                rev_value = 0
            for line in lines:
                if line.strip():
                    line = line[0].replace('o', '0').replace('l', '1')+line[1:]
                    if line[0] == "0" and line[2] != "@":
                        rev_value += 1
                        if "emissão inicial" not in line:
                            error_list.append(13)
                    elif line[0].isnumeric():
                        if int(line[0]) == rev_value:
                            if ext == 'dwg':
                                rev_value -= 1
                            else:
                                rev_value += 1
                        else:
                            error_list.append(11)
                        line_words = line.replace('  ', ' ').split(" ")
                        if not line_words[1]:
                            error_list.append(38)
                        if not line_words[-1] or not line_words[-2] or not line_words[-3]:
                            error_list.append(37)
                        if not line_words[-4]:
                            error_list.append(36)
                        if not line_words[-5]:
                            error_list.append(27)
                    elif line[0] != 'n':
                        #Erro ao obter o histórico de revisões, verificar a tratativa.
                        error_list.append(48)
        elif key == "Unidade":
            if verify_string(text_data["Unidade"], "três barras expansion project"):
                error_list.append(21)
        elif key == "Finalidade_de_Emissao":
            if text_data["Finalidade_de_Emissao"]:
                value, finalidade = text_data["Finalidade_de_Emissao"].split("_")
                if value != "x":
                    error_list.append(9)
                if finalidade != greendocs_data["Finalidade_de_Emissao"]:
                    error_list.append(18)
            else:
                error_list.append(16)
                error_list.append(35)
        elif key == "File":
            if text_data["File"]:
                len_str = (3, 3, 3, 3, 2, 6)
                c=0
                for sub_str in text_data["File"].split("-"):
                    if len(sub_str) != len_str[c]:
                        error_list.append(5)
                        break
                    if c==5:
                        if sub_str[-2] != "_":
                            error_list.append(5)
                            break
                    c+=1
                if verify_string(text_data["File"][:-2], text_data["Nome_Documento"]):
                    error_list.append(14)
            else:
                error_list.append(6)
        elif key == 'Logo':
            if not text_data["Logo"]:
                error_list.append(22)
        elif key == 'Conteudo':
            if not text_data['Conteudo']:
                error_list.append(10)
        elif key == 'error':
            if text_data['error']:
                error_list.append(0)
        if not text_data[key] and key != 'Finalidade_de_Emissao':
            error_list.append(41)
            error_list.append(42)
    error_list = set(error_list)
    text_error = {x:erros[x] for x in error_list if x not in ignore_ind}
    return text_error


def get_text_error2(text_data, greendocs_data, ext, new):
    """
    Cria uma lista com os erros encontrados.
    """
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
    if new:
        ignore_ind = (39, )
    else:
        ignore_ind = ()
    error_list = []
    if text_data.get('Numero_Revisao'):
        rev = num_rev(text_data["Numero_Revisao"])
    else:
        if 'Numero_Revisao' in text_data:
            text_data.pop('Numero_Revisao')
        if 'Revisao_Projeto' in text_data:
            text_data.pop('Revisao_Projeto')
    for key in greendocs_data:
        if key == "Revisao_do_Fornecedor":
            if not text_data["Numero_Fornecedor"] and text_data["Revisao_do_Fornecedor"]:
                error_list.append(32)
            if not text_data["Revisao_do_Fornecedor"]:
                error_list.append(31)
            if verify_string(text_data["Revisao_do_Fornecedor"], greendocs_data["Revisao_do_Fornecedor"]):
                error_list.append(29)
        elif key == "Numero_Fornecedor":
            if '_' not in greendocs_data["Numero_Fornecedor"]:
                text_data["Numero_Fornecedor"] = text_data["Numero_Fornecedor"].replace('_', ' ')
            if not text_data["Numero_Fornecedor"]:
                error_list.append(24)
            if verify_string(text_data["Numero_Fornecedor"], greendocs_data["Numero_Fornecedor"]):
                error_list.append(23)
        elif key == "Subtitulo":
            if text_data["Titulo"] in text_data["Subtitulo"]:
                error_list.append(28)
            if verify_string(text_data["Subtitulo"], greendocs_data["Subtitulo"]):
                error_list.append(34)
        elif key == "Titulo":
            if verify_string(text_data["Titulo"], greendocs_data["Titulo"]):
                error_list.append(44)
        elif key == "Ilha_AreaSubarea":
            if len(text_data["Ilha_AreaSubarea"]) >= 3 and len(text_data["Nome_Documento"]) >= 7:
                if verify_string(text_data["Ilha_AreaSubarea"][:3], greendocs_data["Ilha_AreaSubarea"][:3]):
                    error_list.append(1)
                if verify_string(text_data["Ilha_AreaSubarea"][:3], text_data["Nome_Documento"][4:7]):
                    error_list.append(3)
            else:    
                error_list.append(4)
        elif key == "Revisao_Projeto":
            if text_data["Revisao_Projeto"] != rev:
                error_list.append(39)
        elif key == "Nome_Documento":
            if verify_string(text_data["Nome_Documento"], greendocs_data["Nome_Documento"]):
                error_list.append(2)
        elif key == "Tipo_de_Documento":
            if len(text_data["Nome_Documento"].split("-")) >= 5:
                if verify_string(tipo_format(text_data["Tipo_de_Documento"]), text_data["Nome_Documento"].split("-")[4]):#Usar a abreviação
                    error_list.append(43)
        elif key == "Tag_Documento":
            if not text_data["Tag_Documento"]:
                return [(25, erros[25])]
        elif key == "Numero_Revisao":#
            if verify_string(rev, greendocs_data["Numero_Revisao"]):
                error_list.append(29)
            lines = text_data["Numero_Revisao"].split("\n")
            rev_value = lines[0][0].replace('o', '0').replace('l', '1')
            if rev_value.isnumeric():
                rev_value = int(rev_value)
            else:
                rev_value = 0
            for line in lines:
                if line.strip():
                    line = line[0].replace('o', '0').replace('l', '1')+line[1:]
                    if line[0] == "0" and line[2] != "@":
                        rev_value += 1
                        if "emissão inicial" not in line:
                            error_list.append(13)
                    elif line[0].isnumeric():
                        if int(line[0]) == rev_value:
                            if ext == 'dwg':
                                rev_value -= 1
                            else:
                                rev_value += 1
                        else:
                            error_list.append(11)
                        line_words = line.replace('  ', ' ').split(" ")
                        if not line_words[1]:
                            error_list.append(38)
                        if not line_words[-1] or not line_words[-2] or not line_words[-3]:
                            error_list.append(37)
                        if not line_words[-4]:
                            error_list.append(36)
                        if not line_words[-5]:
                            error_list.append(27)
                    elif line[0] != 'n':
                        #Erro ao obter o histórico de revisões, verificar a tratativa.
                        error_list.append(48)
        elif key == "Unidade":
            if verify_string(text_data["Unidade"], "três barras expansion project"):
                error_list.append(21)
        elif key == "Finalidade_de_Emissao":
            if text_data["Finalidade_de_Emissao"]:
                value, finalidade = text_data["Finalidade_de_Emissao"].split("_")
                if value != "x":
                    error_list.append(9)
                if finalidade != greendocs_data["Finalidade_de_Emissao"]:
                    error_list.append(18)
            else:
                error_list.append(16)
                error_list.append(35)
        elif key == "File":
            if text_data["File"]:
                len_str = (3, 3, 3, 3, 2, 6)
                c=0
                for sub_str in text_data["File"].split("-"):
                    if len(sub_str) != len_str[c]:
                        error_list.append(5)
                        break
                    if c==5:
                        if sub_str[-2] != "_":
                            error_list.append(5)
                            break
                    c+=1
                if verify_string(text_data["File"][:-2], text_data["Nome_Documento"]):
                    error_list.append(14)
            else:
                error_list.append(6)
        elif key == 'Logo':
            if not text_data["Logo"]:
                error_list.append(22)
        elif key == 'Conteudo':
            if not text_data['Conteudo']:
                error_list.append(10)
        elif key == 'error':
            if text_data['error']:
                error_list.append(0)
        if not text_data[key] and key != 'Finalidade_de_Emissao':
            error_list.append(41)
            error_list.append(42)
    error_list = set(error_list)
    text_error = {x:erros[x] for x in error_list if x not in ignore_ind}
    return text_error


def put_text(text_error, nome_doc, rev, file, new):
    """
    Atualiza o campo de revisão da crítica.
    """
    text = ""
    correct = False
    if 0 not in text_error:
        for sub_text in text_error.values():
            text += sub_text+"\n"
        if text:
            status = "IA Verificou e encontrou erros"
        else:
            status = "IA Verificou e não encontrou erros"
            correct = True
    else:
        status = "IA Falhou"
        text = text_error[0]
    text = text.strip().replace('"', "'")
    #Remove os espaços no inicio e no fim, substitui aspas duplas por aspas simples para conseguir inserir o texto.
    #Faz o upload de novos arquivos que estejam corretos.
    if correct and new:
        url = (f'https://greendocs.a1.ind.br/api/v2/files?NomeDocumento={nome_doc}&TipoItem=30083&RevisaoDocumento={rev}'
               '&GerarRevisao=SIM&Campos={"Resumo_da_Critica":"'+text+'","Status":"'+status+'","IA_VERIFICOU":"True"}')
        file = {'file': open(file, 'rb')}
        request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'), files=file)
    else:
        url = (f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083&RevisaoDocumento={rev}'
               '&Campos='+'{"Resumo_da_Critica":"'+text+'","Status":"'+status+'","IA_VERIFICOU":"True"}')
        request1 = put(url, auth=HTTPBasicAuth('api2@greendocs.net', 'fwQ5vS2UZp'))
    return request1.reason


def check_path(path, label=None):
    """
    Verifica as pendências dentro da pasta e verifica se as informações estão iguais do greendocs,
    sobe a revisão caso o documento esteja correto.
    """
    #Verifica as pendências.
    extensions = ('xlsx', 'docx', 'dwg')
    list_docs = {x:[] for x in extensions}
    files = listdir(path)
    bar = progress_bar(label, len(files), 'ETAPA 1/2 - Verificando Pendências')
    next(bar)  
    for file in files:
        doc = file.split('/')[-1]
        nome_doc = doc.split('_')[0]
        ext = doc.split('.')[-1]
        if ext in extensions:
            list_docs[ext].append((file, nome_doc))
        next(bar)
    return list_docs


def check_files(os, label=None, path=None):
    """
    Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
    ao final retorna um relatório do que foi revisado.
    """
    #time1 = time()
    if path:
        list_docs = check_path(path, label)
        new = False
    else:
        list_docs = get_list_docs(label)
        new = False
    #Cria a pasta dos reports
    if 'greendocs_robodoc' not in listdir('U:/'):
        mkdir('U:/greendocs_robodoc')
    total_len = 0
    for ext in list_docs:
        total_len += len(list_docs[ext])
    bar = progress_bar(label, total_len*5, 'ETAPA 2/2 - Verificando Arquivos')
    next(bar)
    for ext in list_docs:
        with open(f'U:/greendocs_robodoc/report_{ext}.txt', 'w') as new_file:
            for file, nome_doc in list_docs[ext]:
                code_error = ''
                if not file:
                    file = download_doc(nome_doc)
                next(bar)
                greendocs_data = get_response(nome_doc)
                next(bar)
                #Verifica o tipo de arquivo para obter os textos.
                try:
                    text_data = text_from_file(file)
                except Exception as error:
                    code_error = error
                    text_data = None
                next(bar)
                #Caso o template tenha a tag.
                if text_data:
                    text_error = get_text_error2(text_data, greendocs_data, ext, new)
                else:
                    text_error = {0: 'Verificar log de erro'}
                next(bar)
                rev = int(greendocs_data['Numero_Revisao'])
                reason = put_text(text_error, nome_doc, rev, file, new)
                next(bar)
                if code_error:
                    text_error = {0: code_error}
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
#check_files(['xlsx', 'docx', 'dwg'], None)
