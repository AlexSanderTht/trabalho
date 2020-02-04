# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho
"""
from tkinter.filedialog import askopenfilename
from tkinter import Tk
from pytesseract import image_to_string, pytesseract
from PIL import Image
from win32com.client import Dispatch
from numpy import array, rot90, NaN, float64
#from matplotlib.pyplot import imshow, show, figure
from pdf2image import convert_from_path
from os import listdir, mkdir, remove
from time import sleep, time
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from requests import get, put
from pandas import ExcelFile, isnull, DataFrame
from ezdxf import readfile, layouts
from docx import Document

from a1ferramentas_a1rev import progress_bar


def file_converter(file, ext='pdf'):
    """
    Converte o formato do arquivo para o arquivo indicado,
    o formato padrão final é em pdf.
    """
    poppler_path =  r'P:\APL\SEA\poppler-0.68.0\bin'
    if '.dwg' in file:
        pass
    elif '.xlsx' in file:
        excel = Dispatch("Excel.Application")
        win32_wb = excel.Workbooks.open(file)
        file = file.replace('.xlsx', '.pdf')
        win32_wb.Sheets(1).ExportAsFixedFormat(0, file)
        win32_wb.Close()
        #excel.Quit()
    elif '.docx' in file:
        docx = Dispatch('Word.Application')
        win32_docx = docx.Documents.Open(file)
        file = file.replace('.docx', '.pdf')
        win32_docx.ExportAsFixedFormat(file, 17)
        win32_docx.Close()
        #docx.Quit()
    elif '.pdf' in file:
        pass
    if ext == 'pdf':
        return file
    elif ext == 'jpg':
        pages = convert_from_path(file, poppler_path=poppler_path)
        remove(file)
        for page in pages:
            file = file.replace('.pdf', '.jpg')
            page.save(file, "JPEG")
            return file


def psm_test(img):
    """
    Retorna o texto para cada opção de psm
    """
    for j in range(14):
        try:
            text = image_to_string(img, lang='por', config=f'--psm {j}')
        except:
            text = ''
        print(f"{text}\n{j}\n")
        yield
          

def get_finalidade_emissao(tabela_finalidade):
    """
    Encontra a finalidade de emissão por meio da tabela de finalidade.
    """
    psm = '10'
    shape = tabela_finalidade.shape
    y, x = int(shape[0]/11), shape[1]
    finalidade_emissao = ""
    for k in range(11):
        img2 = tabela_finalidade[y*k+5:y*(k+1)-5, 10:x-10]
        #figure(figsize=(9.6, 7.2))
        #imshow(img2, cmap="gray")                              
        #show()
        msg = image_to_string(img2, lang='por', config='--psm '+psm)
        if msg.lower().strip() == 'x':
            finalidade_emissao = f"{k} {msg}"
            break
    return finalidade_emissao


def get_logo(img, rel=0.05):
    """
    Verifica se o preenchimento da área é maior que a relação fornecida,
    ao final retorna 
    """
    img = 1*(img < 220)
    size = img.shape[0]*img.shape[1]
    rel_size = img.sum()/size
    if rel_size > rel:
        return 'logo'
    else:
        return ''


def get_numero_revisao(img):
    """
    Pega o numero da revisão de uma imagem.
    """
    pytesseract.tesseract_cmd =  r'P:\APL\SEA\Tesseract-OCR\tesseract.exe'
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
    Encontra o valor da revisão atual.
    """
    revisao_atual = [format_ind(x[0]) for x in text.split("\n") if x != ""]
    text = str(max(revisao_atual))
    return text


def tipo_format(text):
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
        result_list.append(sub_result)
    #RVerifica se algum erro foi encontrado.
    if False in result_list:
        return True
    else:
        return False


def get_list_docs(docs=[], extensions=[], label=None):
    """
    Verifica se o documento está em pendência e adiciona o nome do documento na lista de documentos para verificação.
    """
    list_docs = []
    if extensions:
        url1 = 'https://greendocs.a1.ind.br/api/v2/items?projeto=30030&idTipoItem=30083&camposPesquisa={16:"0|_|Documentos - Verificação DH - Execução"}'
        request1 = get(url1, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
        response1 = request1.json()
        url2 = 'https://greendocs.a1.ind.br/api/v2/items?projeto=30030&idTipoItem=30083&camposPesquisa={16:"0|_|Documentos - Verificação DH - Classificação do grupo OI"}'
        request2 = get(url2, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
        response2 = request2.json()
        response = response1 + response2
        bar = progress_bar(label, len(response), 'ETAPA 1/2')
        next(bar)
        for doc in response:
            nome_doc = doc['Nome_Documento']
            if nome_doc in docs or not docs:           
                url3 = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083'
                request3 = get(url3, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
                response3 = request3.json()
                ext = response3['Arquivos'][0]['Nome_Arquivo'].split('.')[-1]
                list_docs.append((nome_doc, ext))
            next(bar)
    return list_docs    


def verify_doc(nome_doc):
    """
    Verifica se o documento está no greendocs.
    """
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083'
    request= get(url, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    if request.reason == 'OK':
        return True
    else:
        return False


def download_doc(nome_doc):
    """
    Faz o download do documento com base no nome.
    """
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30047'#30083
    request1 = get(url, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    arq = 'P:/APL/SEA/greendocs_robodoc/'+request1.json()['Arquivos'][0]['Nome_Arquivo']
    url2 = f'https://greendocs.a1.ind.br/api/v2/files?NomeDocumento={nome_doc}&TipoItem=30047'#30083
    request2 = get(url2, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    with open(arq, 'wb') as file:
        file.write(request2.content)
    return arq


def get_response(nome_doc):
    """
    nome_doc é o nome do documento no greendocs.
    """
    request1 = get(f"https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083", auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    response_doc = request1.json()
    request2 = get(f"https://greendocs.a1.ind.br/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}", auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    response_id  = request2.json()
    response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
    for key in response_doc:
        if type(response_doc[key]) == str:#Verificar se a revisão já foi liberada
            response_doc[key] = response_doc[key].lower()
        else:
            response_doc[key] = ''
    return response_doc


def templates(file):
    """
    Verifica o tipo de arquivo para selecionar o melhor template.
    """
    #as funções devem retornar o erro 25 caso a identificação do template não seja encontrada.
    if '.dwg' in file:
        text_data = dwg_template(file)
    elif '.xlsx' in file:
        text_data = xlsx_template(file)
    elif '.docx' in file:
        text_data = docx_template(file)
    return text_data
    

def dwg_template(file, file2=False):
    """
    Verifica o tipo de arquivo e faz as converções necessárias para conseguir os textos,
    as posições precisam ser ajustadas para o correto funcionamento.
    file: str
        Arquivo que os textos serão extraidos da legenda.
    file2: bool
        Caso seja necessário utilizar o arquivo com desenho.
    """
    for i in range(2):
        try:
            acad = Dispatch("AutoCAD.Application")
            break
        except:
            sleep(10)
    dwg = acad.Documents.Open(file)
    file = file.replace('.dwg', '.dxf')
    dwg.SaveAs(file, 13)
    dwg.Close()
    dxf = readfile(file)
    layouts.Layout.set_plot_type(dxf.modelspace(), 4)#window
    layouts.Layout.set_plot_window(point1, point2)#lower left -> upper_right
    layouts.Layout.plot_centered(dxf.modelspace(), True)
    layouts.Layout.use_standard_scale(dxf.modelspace(), True)
    layouts.Paperspace.page_setup(dxf.active_layout(), units='mm', rotation=0, name='ISO_expand_A1_(594.00_x_841.00_MM)', device='DWG To PDF.pc3')
    layouts.Paperspace.get_paper_limits(dxf)
 

    
    
    
    
    #Abre o AutoCAD.
    for i in range(2):
        try:
            acad = Dispatch("AutoCAD.Application")
            break
        except:
            sleep(10)
    dwg = acad.Documents.Open(file)        
    
    #Configuração de impressão.
    #dwg.ActiveLayout.ConfigName = "DWG To PDF.pc3"
    #dwg.ActiveLayout.CanonicalMediaName = 'ISO_expand_A1_(594.00_x_841.00_MM)'
    #dwg.ActiveLayout.PlotRotation = 0#Portrait
    #dwg.ActiveLayout.PaperUnits = 1#acMillimeters
    #dwg.ActiveLayout.PlotType = 4#acWindow
    #dwg.ActiveLayout.StandardScale = 0#acScaleToFit  
    #dwg.ActiveLayout.CenterPlot = True
    #Shade plot = As displayed
    area = dwg.ModelSpace.Item(0).GetBoundingBox()#Área de impressão x,y,z
    point1 = (float64(area[0][0]+656), float64(area[0][1]))
    point2 = (float64(area[1][0]), float64(area[1][1]-384))
    #dwg.ActiveLayout.SetWindowToPlot(point1, point2)#Comando não está funcionando. 
    #dwg.ActiveLayout.GetWindowToPlot()
    #dwg.ActiveLayout.SetWindowToPlot(float64(dwg.Utility.GetPoint())[:2], float64(dwg.Utility.GetPoint())[:2])
    #Converte de DWG para PDF.
    file = file.replace(".dwg", ".pdf")
    dwg.Plot.PlotToFile(file)
    #Área de impressão do desenho
    
    if file2:
        point1 = (float64(area[0][0]), float64(area[0][1]))
        point2 = (float64(area[1][0]+656), float64(area[1][1]))
        dwg.ActiveLayout.SetWindowToPlot(point1, point2)#Comando não está funcionando. 
        file2 = file.replace('.pdf', '-draw.pdf')
        dwg.Plot.PlotToFile(file2)          
    path = file.replace("/"+file.split("/")[-1], "")    
    while True:
        if file.split("/")[-1] in listdir(path):
            break
    acad.Documents.Close()  
    sleep(5)
    #Converte de PDF para JPG.
    if ".pdf" in file:
        file1_pgs = []
        pages = convert_from_path(file, poppler_path=poppler_path)
        arq = file.replace(".pdf", "")
        c = 0
        for page in pages:
            c+=1
            file = f"{arq}-p{c}.jpg"
            page.save(file, "JPEG")
            file1_pgs.append(file)
    #Carrega o arquivo de imagem.
    img = Image.open(file).convert('L') #Para converter imagem em PB
    img = array(img)
    #Reduz o tamanho da imagem.
    img = img[-5915:-710, -4635:-50]
    #Opção para conteúdo.
    img2 = array([[0,0],[0,0]])
    if file2:
        if ".pdf" in file2:
            file2_pgs = []
            pages2 = convert_from_path(file2, poppler_path=poppler_path)
            arq2 = file2.replace(".pdf", "")
            c = 0
            for page2 in pages2:
                c+=1
                file2 = f"{arq2}-p{c}.jpg"
                page2.save(file2, "JPEG")
                file2_pgs.append(file2)
        if '.jpg' in file2:
            img2 = Image.open(file2).convert('L') #Para converter imagem em PB
            img2 = array(img2)
    #Numero_Revisao = Revisao_Projeto
    #Tag_Documento não tem no greendocs
    #Chaves iguais do greendocs.
    keys = ['Revisao_do_Fornecedor', 'Numero_Fornecedor', 'Subtitulo',
            'Titulo', 'Ilha_AreaSubarea', 'Revisao_Projeto',
            'Nome_Documento', 'Tipo_de_Documento',
            'Numero_Revisao', 'Unidade', 'Finalidade_de_Emissao',
            'Logo_Fornecedor', 'Conteudo']
    #Lista de imagens.
    tag_documento = (rot90(img[-2085:-953, -235:-5], k=3),'3')
    tag_documento = image_to_string(tag_documento[0], lang='por', config='--psm '+tag_documento[1])
    if not tag_documento:
        return 
    values = [(img[-430:-250, -925:-250],'12'), (img[-425:-260, -3600:-2110],'11'), (img[-645:-450, -3600:-270],'10'), 
                  (img[-770:-600, -3610:-300],'6'), (img[-920:-800, -3600:-1452],'7'), (img[-1200:-1075, -1485:-270],'6'), 
                  (img[-1395:-1220, -2410:-265],'13'), (img[-1370:-1225, -4470:-2450],'9'), 
                  (img[-2720:-1420, -4575:-260],'4'), (img[-1060:-930, -3610:-1490],'1'), (img[-5170:-2990, -1740:-1490],'10'),
                  (img[-760:-255, -4580:-3625],'10'), (img2,'3')]
    #keys = ['Conteudo']
    #values = [(img2, '3')]
    #Dicionário que ira receber os textos.
    text_data = {keys[i]:values[i] for i in range(len(keys))}
    for key in text_data:
        #Mostra a imagem
        #figure(figsize=(9.6, 7.2))
        #imshow(text_data[key][0], cmap="gray")
        #show()
        #psm_test(text_data[key][0])
        if key == 'Finalidade_de_Emissao':           
            tabela_finalidade, psm = text_data['Finalidade_de_Emissao'][0], text_data['Finalidade_de_Emissao'][1]
            text_data['Finalidade_de_Emissao'] = ""
            for k in range(11):
                img2 = tabela_finalidade[200*k+10:200*(k+1)-20, 10:250]
                #figure(figsize=(9.6, 7.2))
                #imshow(img2, cmap="gray")                              
                #show()
                msg = image_to_string(img2, lang='por', config='--psm '+psm)
                if msg.lower().replace(' ','') != '':
                    text_data['Finalidade_de_Emissao'] = f"{k} {msg}"
                    break        
        elif key == 'Logo_Fornecedor':
            img2 = 1*(text_data['Logo_Fornecedor'][0] < 220)
            size = img2.shape[0]*img2.shape[1]
            rel_size = img2.sum()/size
            if rel_size > 0.05:
                text_data['Logo_Fornecedor'] = 'logo'
            else:
                text_data['Logo_Fornecedor'] = ''
        elif key == 'Conteudo':
            img2 = 1*(text_data['Conteudo'][0] < 220)
            size = img2.shape[0]*img2.shape[1]
            rel_size = img2.sum()/size
            if rel_size > 0.005:
                text_data['Conteudo'] = 'conteudo'
            else:
                text_data['Conteudo'] = ''            
        else:
            text_data[key] = image_to_string(text_data[key][0], lang='por', config='--psm '+text_data[key][1]) #Convertendo imagem em texto
        if ':' in text_data[key]:
            text_data[key] = text_data[key].split(':')[1]
        text_data[key] = text_data[key].strip().lower()
        if key == "Numero_Fornecedor":
            text_data[key] = text_data[key].replace(" ", "_")
    text_data.update({'File':file.split("/")[-1].split('.')[0].lower()})
    return text_data  


def xlsx_template(file):
    """
    Extrai os textos do arquivo excel.
    """
    #Abre o arquivo de excel para converter de excel para pdf
    pytesseract.tesseract_cmd =  r'P:\APL\SEA\Tesseract-OCR\tesseract.exe'
    jpg_file = file_converter(file, 'jpg')[0]
    img = Image.open(jpg_file).convert('L') #Para converter imagem em PB
    img = array(img)    
    #Extrai as outras informações do excel.
    pd_wb = ExcelFile(file)
    pd_sheet = pd_wb.parse(header=None)
    tag_documento = ''
    for j in range(pd_sheet.shape[1]):
        if not isnull(pd_sheet[j].iloc[-1]):
            tag_documento = pd_sheet[j].iloc[-1][:23]
            break
    if not tag_documento:
        return
    keys = ['Revisao_do_Fornecedor', 'Numero_Fornecedor', 'Subtitulo',
            'Titulo', 'Ilha_AreaSubarea', 'Revisao_Projeto',
            'Nome_Documento', 'Tipo_de_Documento',
            'Numero_Revisao', 'Unidade', 'Finalidade_de_Emissao',
            'Logo_Fornecedor']
    xlsx_template_30 = ('WSR-1965-100-G-TEM-0030', 'WSR-1965-100-G-TEM-0015', 'WSR-1965-100-G-TEM-0016', 'WSR-1965-100-G-TEM-0017', 
                        'WSR-1965-100-G-TEM-0018', 'WSR-1965-100-G-TEM-0019', 'WSR-1965-100-G-TEM-0020', 'WSR-1965-100-G-TEM-0022', 
                        'WSR-1965-100-G-TEM-0023', 'WSR-1965-100-G-TEM-0024', 'WSR-1965-100-G-TEM-0037')
    xlsx_template_31 = ('WSR-1965-100-G-TEM-0031', 'WSR-1965-100-G-TEM-0021', 'WSR-1965-100-G-TEM-0042')
    if tag_documento in xlsx_template_31: 
        Logo_Fornecedor = get_logo(img[340:480, 290:520])
        Numero_Revisao = ''
        c = 0
        for j in range(2, 17):
            if not isnull(pd_sheet[j].iloc[76]):
                sub_str = f'{pd_sheet[0].iloc[c+12]} {pd_sheet[1].iloc[c+12]} {pd_sheet[j].iloc[76].strftime("%d/%m/%Y")} '           
                for i in range(77, 81):
                    sub_str += str(pd_sheet[j].iloc[i])+' '
                Numero_Revisao += sub_str+'\n'
        Finalidade_de_Emissao = ''
        c = 0                              
        for i in range(38, 60, 2):
            if not isnull(pd_sheet[13].iloc[i]):
                Finalidade_de_Emissao = f'{c} {pd_sheet[13].iloc[i]}'
            c+=1       
        values = [pd_sheet[16].iloc[8], pd_sheet[5].iloc[8], pd_sheet[5].iloc[6], 
                      pd_sheet[5].iloc[4], pd_sheet[5].iloc[3], pd_sheet[16].iloc[1], 
                      pd_sheet[10].iloc[0], pd_sheet[0].iloc[0], 
                      Numero_Revisao, pd_sheet[5].iloc[2], Finalidade_de_Emissao,
                      Logo_Fornecedor]
    elif tag_documento in xlsx_template_30: 
        Logo_Fornecedor = get_logo(img[2040:2245, 1845:2155])
        Numero_Revisao = ''
        c = 0
        for j in range(20, 30):
            if not isnull(pd_sheet[j].iloc[2]):
                sub_str = f'{c} @ {pd_sheet[j].iloc[2].strftime("%d/%m/%Y")} '           
                for i in range(3, 7):
                    sub_str += str(pd_sheet[j].iloc[i])+' '
                Numero_Revisao += sub_str+'\n'
        Finalidade_de_Emissao = get_finalidade_emissao(img[770:1630, 2720:2810])
        values = [pd_sheet[30].iloc[38], pd_sheet[22].iloc[38], pd_sheet[23].iloc[35], 
                      pd_sheet[23].iloc[33], pd_sheet[22].iloc[32], pd_sheet[30].iloc[30], 
                      pd_sheet[26].iloc[28], pd_sheet[19].iloc[28], 
                      Numero_Revisao, pd_sheet[22].iloc[31], Finalidade_de_Emissao,
                      Logo_Fornecedor]
    else:
        return
    #Dicionário que ira receber os textos.
    text_data = {keys[i]:str(values[i]).strip().lower() for i in range(len(keys))}
    text_data.update({'File':file.split("/")[-1].split('.')[0].lower()})
    return text_data


def docx_template(file):
    """
    Extrai os textos do arquivo word.
    """
    pytesseract.tesseract_cmd =  r'P:\APL\SEA\Tesseract-OCR\tesseract.exe'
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
        Logo_Fornecedor = get_logo(img[290:460, 160:290])
        values = [table[17].iloc[6], table[4].iloc[6], table[4].iloc[5],
                  table[4].iloc[4], table[3].iloc[3], table[16].iloc[1],
                  table[11].iloc[0], table[0].iloc[0], Numero_Revisao,
                  table[3].iloc[2], Finalidade_de_Emissao, Logo_Fornecedor]
    else:
        return
    #Dicionário que ira receber os textos.
    text_data = {keys[i]:str(values[i]).strip().lower() for i in range(len(keys))}
    text_data.update({'File':file.split("/")[-1].split('.')[0].lower()})
    remove(file)
    remove(jpg_file)
    return text_data


def get_text_error(text_data, greendocs_data):
    """
    Cria uma lista com os erros encontrados.
    """
    erros = ('Falta de dados para comparação.',
            'A codificação da área deve seguir conforme descrito na LD.',
            'A nomenclatura da área deve seguir conforme descrito na LD.',
            'O campo área está divergente da área indicada na numeração.',
            'Campo área não preenchido.',
            'O padrão do arquivo eletrônico não foi reconhecido, seguir GRDT a FTB-NNN-LLL-LLL-LL-NNNM_N.',
            'Arquivo eletrônico em branco.', 
            '1 - Favor corrigir a linha X da capa do arquivo e nas demais folhas linha X e inserir a informação conforme template. Este campo é destinado para a revisão do fornecedor, que condiz com o número ao lado. A página do documento é gerada automaticamente na hora da impressão do documento, está configurada no rodapé.',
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
            'Corrigir o subtítulo para que o que esta descrito no título não se repita, lembrando que na migração eles vão se unir. (Exemplo: Título-Lista Subtítulo- Lista de Materiais).',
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
            'NÚMERO DO PROJETO - Preencher o número do proejto no cadastro/documento/GRDT.')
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
    error_list = []
    rev = num_rev(text_data["Numero_Revisao"])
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
            if not text_data["Ilha_AreaSubarea"]:
                error_list.append(4)
            if verify_string(text_data["Ilha_AreaSubarea"][:3], greendocs_data["Ilha_AreaSubarea"][:3]):
                error_list.append(1)
            if verify_string(text_data["Ilha_AreaSubarea"][:3], text_data["Nome_Documento"][4:7]):
                error_list.append(3)
        elif key == "Revisao_Projeto":
            if text_data["Revisao_Projeto"] != rev:
                error_list.append(39)
        elif key == "Nome_Documento":
            if verify_string(text_data["Nome_Documento"], greendocs_data["Nome_Documento"]):
                error_list.append(2)
            if not text_data["Nome_Documento"]:
                error_list.append(47)
        elif key == "Tipo_de_Documento":
            if verify_string(tipo_format(text_data["Tipo_de_Documento"]), text_data["Nome_Documento"].split("-")[4]):#Usar a abreviação
                error_list.append(43)
        elif key == "Tag_Documento":
            if not text_data["Tag_Documento"]:
                return [(25, erros[25])]
        elif key == "Numero_Revisao":
            if verify_string(rev, greendocs_data["Numero_Revisao"]):
                error_list.append(29)
            lines = text_data["Numero_Revisao"].split("\n")
            rev_value = int(lines[0][0].replace('o', '0').replace('l', '1'))
            for line in lines:
                if line:
                    if line[0] == "0" and line[2] != "@":
                        rev_value += 1
                        if "emissão inicial" not in line:
                            error_list.append(13)
                    elif line[0] != "n":
                        if int(line[0]) == rev_value: 
                            rev_value += 1
                        else:
                            error_list.append(11)
                        line_words = line.split(" ")
                        if not line_words[1]:
                            error_list.append(38)
                        if not line_words[-1] or not line_words[-2] or not line_words[-3]:
                            error_list.append(37)
                            print(line)
                        if not line_words[-4]:
                            error_list.append(36)
                        if not line_words[-5]:
                            error_list.append(27)
        elif key == "Unidade":
            if verify_string(text_data["Unidade"], "três barras expansion project"):
                error_list.append(21)
        elif key == "Finalidade_de_Emissao":
            if text_data["Finalidade_de_Emissao"]:
                ind, value = text_data["Finalidade_de_Emissao"].split(" ")
                finalidade = finalidades[int(ind)]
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
        if not text_data[key] and key != 'Finalidade_de_Emissao':
            error_list.append(41)
            error_list.append(42)
    error_list = set(error_list)
    text_error = []
    for ind in error_list:
        text_error.append((ind, erros[ind]))
    return text_error


def put_text(text_error, nome_doc, rev):
    """
    Atualiza o campo de revisão da crítica.
    """
    text = ""
    dict_error = {x[0]:x[1] for x in text_error}
    if 0 not in dict_error:
        text_error = [x[1] for x in text_error]
        for sub_text in text_error:
            text += sub_text+"\n"
        if text:
            status = "IA Verificou e encontrou erros"
        else:
            status = "IA Verificou e não encontrou erros"
    else:
        status = "IA Falhou" 
        text = 'Verificar log de erro'                
    text = text.strip().replace('"', "'")#Remove os espaços no inicio e no fim, substitui aspas duplas por aspas simples para conseguir inserir o texto.
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083&RevisaoDocumento={rev}&Campos='+'{"Resumo_da_Critica":"'+text+'","Status":"'+status+'","IA_VERIFICOU":"True"}'
    request1 = put(url, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    return request1.reason


def check_file(nome_doc, file):
    """
    Verifica os erros do arquivo.
    nome_doc: str
        Nome do arquivo para consulta no greendocs
    file: str
        Local onde está o arquivo.
    """
    greendocs_data = get_response(nome_doc)
    #Verifica o tipo de arquivo para obter os textos.
    text_data = templates(file)
    if '.dwg' in file:
        text_data = dwg_template(file)
    elif '.xlsx' in file:
        text_data = xlsx_template(file)
    elif '.docx' in file:
        text_data = docx_template(file)
    #Caso o template tenha a tag.
    if text_data:
        text_error = get_text_error(text_data, greendocs_data)
    else:
        text_error = [(25, 'A numeração da lateral direita corresponde ao template, portanto não deve ser alterada.')]
    rev = int(greendocs_data['Numero_Revisao'])
    return put_text(text_error, nome_doc, rev)


def check_files(list_docs=None, label=None, extensions=['xlsx', 'docx', 'dwg']):
    """
    Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas,
    ao final retorna um relatório do que foi revisado.
    """
    time1 = time()
    #Verifica se o relatório de pendências foi fornecido, se não gera o relatório.
    if not list_docs:
        list_docs = get_list_docs([], extensions, label)
    elif '.xlsx' in list_docs:
        pd_wb = ExcelFile(list_docs)
        pd_sheet = pd_wb.parse(header=None)
        list_docs = get_list_docs(list(pd_sheet[0].values), extensions, label)
    elif type(list_docs) == list:
        list_docs = get_list_docs(list_docs, extensions, label)
    if not list_docs:
        return
    #Faz o download do documento e em seguida faz a verificação.
    if 'greendocs_robodoc' not in listdir(r'P:\APL\SEA'):
        mkdir(r'P:\APL\SEA\greendocs_robodoc')
    bar = progress_bar(label, len(list_docs)*5, 'ETAPA 2/2')
    next(bar)
    with open(r'P:\APL\SEA\greendocs_robodoc\report.txt', 'w') as new_file:
        for nome_doc, ext in list_docs:
            if ext in extensions and verify_doc(nome_doc):
                file = download_doc(nome_doc)
                next(bar)
                greendocs_data = get_response(nome_doc)
                next(bar)
                #Verifica o tipo de arquivo para obter os textos, 
                code_error = ''
                try:
                    text_data = templates(file)
                except Exception as error:
                    code_error = error
                    text_data = None
                next(bar)
                #Caso o template tenha a tag.
                if text_data:
                    text_error = get_text_error(text_data, greendocs_data)
                    next(bar)
                    rev = int(greendocs_data['Numero_Revisao'])
                    reason = put_text(text_error, nome_doc, rev)
                    next(bar)
                else:
                    text_error = [(0, code_error)]
                    next(bar)
                    reason = 'Document Not Found'
                    next(bar)
            else:
                text_error = [(0,'O documento não está cadastrado no greendocs ou a extensão não está habilitada para verificação.')]
                reason = 'Document Not Found'
                for k in range(5):
                    next(bar)
            new_file.write(f'Nome Documento: {nome_doc}\n')
            new_file.writelines([f'{text[0]}: {text[1]}\n' for text in text_error])
            new_file.write(f'Reason: {reason}\n\n')
    dtime = time() - time1
    print(dtime)
    return r'P:\APL\SEA\greendocs_robodoc\report.txt'    
"""       
root = Tk()
file = askopenfilename()
root.mainloop()
#"""
#text_error = check_file(file)