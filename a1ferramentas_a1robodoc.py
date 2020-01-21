# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho
"""

from pytesseract import image_to_string, pytesseract
from PIL import Image
from win32com.client import Dispatch
from numpy import array, rot90, NaN, float64
from matplotlib.pyplot import imshow, show, figure
from pdf2image import convert_from_path
from os import listdir
from time import sleep
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from requests import get, put
from tkinter.filedialog import askopenfilename
from tkinter import Tk
pytesseract.tesseract_cmd =  r'C:\Program Files\Tesseract-OCR\tesseract.exe'
poppler_path = r'C:\Program Files\poppler-0.68.0\bin'

def get_text_error(text_data, greendocs_data):
    """
    Cria uma lista com os erros encontrados.
    """
    erros = ('Falta de dados para comparação.',
            'A codificação da área deve seguir conforme descrito na LD.',
            'A nomenclatura da área deve seguir conforme descrito na LD.',
            'O campo área está divergente da área indicada na numeração.',
            'Campo área não preenchido.',
            'O padrão do arquivo eletrônico não foi reconhecido. Seguir GRDT a FTB-NNN-LLL-LLL-LL-NNNM_N.',
            'Arquivo eletrônico em branco.', 
            '1 - Favor corrigir a linha X da capa do arquivo e nas demais folhas linha X e inserir a informação conforme template. Este campo é destinado para a revisão do fornecedor, que condiz com o número ao lado. A página do documento é gerada automaticamente na hora da impressão do documento, está configurada no rodapé.',
            'Indicar a mesma finalidade do cadastro na GRDT e no documento.',
            'Marca com um "X" a finalidade do documento.',
            'O documento está com seu conteúdo incompleto.',
            ' histórico de descrição das revisões deve ser mantido.',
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
            'Corrigir o subtítulo para que o que esta descrito no título não se repita, lembrando que na migração eles vão se unir. (Exemplo: Título-Lista Subtítulo- Lista de Materiais)',
            'A revisão do projeto e do fornecedor deve ser a mesma no cadastro e no documento.',
            'A cada reprovação do documento é necessário subir a revisão e preencher corretamente no documento e na GRDT.',
            'Revisão do Fornecedor: Preencher a revisão do fornecedor no cadastro/documento/GRDT.',
            'Preencher a revisão do fornecedor somente se houver a numeração do fornecedor, caso contrário preencher com "-".',
            'Verificar subtítulo do cabeçalho, deve ser igual da capa.',
            'O subtítulo no documento deve ser o mesmo da GRDT',
            'A posição da tabela de finalidade não deve ser alterada.',
            'Em Projeto preencher: TBEP na tabela de revisões',
            'Em Execução, Verificador, Aprovador preencher com sigla',
            'Indicar o motivo da revisão N',
            'Subir revisão do documento e indicar o motivo da revisão N',
            'A informação da TAG deve ser preenchida no campo específico na GRDT.',
            'O template não deve ser modificado.',
            'Utilizar template/formato padrão do projeto.',
            'Preencher o tipo documental no documento conforme indicação na LD',
            'O título no documento deve ser o mesmo previsto na LD e no cadastro do sistema',
            'Versão do documento deve ser a padrão estipulada no WSR-1965-100-G-GZZ-0006 (Versão AutoCAD 2000)',
            'ÁREA - Diminuir o tamanho da fonte da descrição da área. De acordo com as orientações do Manual. Não Abreviar.',
            'NÚMERO DO PROJETO - Preencher o número do proejto no cadastro/documento/GRDT')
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
            if text_data["Revisao_do_Fornecedor"] != greendocs_data["Revisao_do_Fornecedor"]:
                error_list.append(29)
        elif key == "Numero_Fornecedor":
            if '_' not in greendocs_data["Numero_Fornecedor"]:
                text_data["Numero_Fornecedor"] = text_data["Numero_Fornecedor"].replace('_', ' ')
            if not text_data["Numero_Fornecedor"]:
                error_list.append(24)
            if text_data["Numero_Fornecedor"] != greendocs_data["Numero_Fornecedor"]:
                error_list.append(23)
        elif key == "Subtitulo":
            if text_data["Titulo"] in text_data["Subtitulo"]:
                error_list.append(28)
            if text_data["Subtitulo"] != greendocs_data["Subtitulo"]:
                error_list.append(34)
        elif key == "Titulo":
            if text_data["Titulo"] != greendocs_data["Titulo"]:
                error_list.append(44)
        elif key == "Ilha_AreaSubarea":
            if not text_data["Ilha_AreaSubarea"]:
                error_list.append(4)
            if text_data["Ilha_AreaSubarea"][:3] != greendocs_data["Ilha_AreaSubarea"][:3]:
                error_list.append(1)
            if text_data["Ilha_AreaSubarea"][:3] != text_data["Nome_Documento"][4:7]:
                error_list.append(3)
        elif key == "Revisao_Projeto":
            if text_data["Revisao_Projeto"] != rev:
                error_list.append(39)
        elif key == "Nome_Documento":
            if text_data["Nome_Documento"] != greendocs_data["Nome_Documento"]:
                error_list.append(2)
            if not text_data["Nome_Documento"]:
                error_list.append(47)
        elif key == "Tipo_de_Documento":
            if text_data["Tipo_de_Documento"][:2] != text_data["Nome_Documento"].split("-")[4]:
                error_list.append(43)
        elif key == "Tag_Documento":
            if not text_data["Tag_Documento"]:
                error_list.append(25)
        elif key == "Numero_Revisao":
            if rev != greendocs_data["Numero_Revisao"]:
                error_list.append(29)
            lines = text_data["Numero_Revisao"].split("\n")
            rev_value = int(lines[0][0])
            for line in lines:
                if line[0] == "0" or line[0] == "o":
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
                    if not line_words[-4]:
                        error_list.append(36)
                    if not line_words[-5]:
                        error_list.append(27)
        elif key == "Unidade":
            if text_data["Unidade"] != "três barras expansion project":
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
                    c+=1
                if text_data["File"][:-2] != text_data["Nome_Documento"]:
                    error_list.append(14)
            else:
                error_list.append(6)
        elif key == 'Logo':
            if not text_data["Logo"]:
                error_list.append(22)
        elif key == 'Conteudo':
            if not text_data['Conteudo']:
                error_list.append(10)
        if not text_data[key]:
            error_list.append(41)
            error_list.append(42)
    error_list = set(error_list)
    text_error = []
    for ind in error_list:
        text_error.append((ind, erros[ind]))
    return text_error
          
            
def num_rev(text):
    """
    Encontra o valor da revisão atual.
    """
    revisao_atual = [format_ind(x[0]) for x in text.split("\n") if x != ""]
    text = str(max(revisao_atual))
    return text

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


def psm_test(img):
    """
    Retorna o texto para cada opção de psm
    """
    for j in range(14):
        try:
            text = image_to_string(img, lang='por', config=f'--psm {j}')
            print(f"{text}\n{j}\n")
        except:
            pass

def get_text_data(file, file2=False):
    """
    Verifica o tipo de arquivo e faz as converções necessárias para conseguir os textos,
    as posições precisam ser ajustadas para o correto funcionamento.
    file: str
        Arquivo que os textos serão extraidos da legenda.
    file2: bool
        Caso seja necessário utilizar o arquivo com desenho.
    """
    #Abre o AutoCAD.
    if ".dwg" in file:
        acad = Dispatch("AutoCAD.Application")
        dwg = acad.Documents.Open(file)
        #Configuração de impressão.
        dwg.ActiveLayout.ConfigName = "DWG To PDF.pc3"
        dwg.ActiveLayout.CanonicalMediaName = 'ISO_expand_A1_(594.00_x_841.00_MM)'
        dwg.ActiveLayout.PlotRotation = 0#Portrait
        dwg.ActiveLayout.PaperUnits = 1#acMillimeters
        dwg.ActiveLayout.PlotType = 4#acWindow
        #Shade plot = As displayed
        area = dwg.ModelSpace.Item(0).GetBoundingBox()#Área de impressão x,y,z
        dwg.ActiveLayout.StandardScale = 0#acScaleToFit  
        dwg.ActiveLayout.CenterPlot = True
        point1 = (float64(area[0][0]+656), float64(area[0][1]))
        point2 = (float64(area[1][0]), float64(area[1][1]-384))
        dwg.ActiveLayout.SetWindowToPlot(point1, point2) 
        #Converte de DWG para PDF.
        file = file.replace(".dwg", ".pdf")
        dwg.Plot.PlotToFile(file)
        #Área de impressão do desenho
        if file2:
            point1 = (float64(area[0][0]), float64(area[0][1]))#Ajustar
            point2 = (float64(area[1][0]+656), float64(area[1][1]))#Ajustar
            dwg.ActiveLayout.SetWindowToPlot(point1, point2)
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
    #Dicionário que ira recber os textos.
    text_data = {keys[i]:values[i] for i in range(len(keys))}
    for key in text_data:
        #Mostra a imagem
        figure(figsize=(9.6, 7.2))
        imshow(text_data[key][0], cmap="gray")
        show()
        #psm_test(text_data[key][0])
        if key == 'Finalidade_de_Emissao':
            tabela_finalidade, psm = text_data['Finalidade_de_Emissao'][0], text_data['Finalidade_de_Emissao'][1]
            text_data['Finalidade_de_Emissao'] = ""
            for k in range(11):
                img2 = tabela_finalidade[200*k+10:200*(k+1)-20, 10:250]
                figure(figsize=(9.6, 7.2))
                imshow(img2, cmap="gray")                              
                show()
                msg = image_to_string(img2, lang='por', config='--psm '+psm)
                if msg.lower() == "x":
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
        text_data[key] = text_data[key].strip()
        if text_data[key] == "O":
            text_data[key] = '0'
        elif text_data[key] == "l":
            text_data[key] = "1"
        elif text_data[key] == "|":
            text_data[key] = "1"
        elif key == "Numero_Fornecedor":
            text_data[key] = text_data[key].replace(" ", "_")
        text_data[key] = text_data[key].lower()
    text_data.update({'File':file.split("/")[-1][:-7].lower()})
    return text_data


def format_greendocs_data(dict_data):
    """
    Formata a string criando um dicionário.
    """
    greendocs_data = []
    greendocs_data.append(("Nome_Documento", dict_data["Nome_Documento"]))
    greendocs_data.append(("Numero_Revisao", dict_data["Numero_Revisao"]))
    Valores_Metadados = dict_data["Valores_Metadados"]
    name_list = {"Número Fornecedor":"Numero_Fornecedor", 
                 "Revisão do Fornecedor":"Revisao_Fornecedor",
                 "Tipo de Documento":"Tipo_Documento",
                 "Título.":"Titulo",
                 "Subtítulo":"Subtitulo",
                 "Ilha (Área/Subárea)":"Ilha",
                 "Unidade":"Unidade",
                 "Finalidade de Emissão":"Finalidade_de_Emissao"}
    for dados in Valores_Metadados:
        if dados["Nome"] in list(name_list.keys()):
            greendocs_data.append((name_list[dados["Nome"]], dados["Valor"].lower()))
    greendocs_data = {x[0]:x[1] for x in greendocs_data}
    return greendocs_data


def lista_val(nome_doc):
    """
    nome_doc é o cnome do documento no greendocs, com a mesma formatação
    """
    request1 = get(f"https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083", auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    response_doc = request1.json()
    request2 = get(f"https://greendocs.a1.ind.br/api/v2/items?ID_Revisao={response_doc['ID_Revisao']}", auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    response_id  = request2.json()
    response_doc.update({'Numero_Revisao':response_id['Numero_Revisao']})
    for key in response_doc:
        if type(response_doc[key]) == str:#Verificar se a revisão já foi liberada
            response_doc[key] = response_doc[key].lower()
    return response_doc


def put_text(text_error, nome_doc, rev):
    """
    Atualiza o campo de revisão da crítica.
    """
    text = ""
    if type(text_error) == list:
        text_error = [x[1] for x in text_error]
        for sub_text in text_error:
            text += sub_text+"\n"
        if text:
            status = "IA Verificou e encontrou erros"
        else:
            status = "IA Verificou e não encontrou erros"
    else:
        status = "IA Falhou"                 
    text = text.strip().replace('"', "'")#Remove os espaços no inicio e no fim, substitui aspas duplas por aspas simples para conseguir inserir o texto.
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30083&GerarRevisao=True&RevisaoDocumento={rev}&Campos='+'{"Resumo_da_Critica":"'+text+'","Status":"'+status+'","IA_VERIFICOU":"True"}'
    request1 = put(url, auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
    return request1.reason


def check_file(file):
    """
    Verifica os erros do arquivo.
    """
    text_data = get_text_data(file)
    nome_doc = file.split('/')[-1][:23].upper()
    greendocs_data = lista_val(nome_doc)
    if text_data:
        text_error = get_text_error(text_data, greendocs_data)
    else:
        text_error = [(25, 'A numeração da lateral direita corresponde ao template, portanto não deve ser alterada.')]
    rev = int(greendocs_data['Numero_Revisao']) + 1
    return put_text(text_error, nome_doc, rev)

root = Tk()
file = askopenfilename()
root.mainloop()
#text_error = check_file(file)