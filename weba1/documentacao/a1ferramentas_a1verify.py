# -*- coding: utf-8 -*-
"""
Created on Fri Jan 17 08:07:50 2020

@author: marcelo.filho
"""

from PIL import Image
from numpy import array
from pdf2image import convert_from_path
from os import path as ospath, remove
from win32com.client import Dispatch
from pytesseract import image_to_string, pytesseract
from celery import shared_task
from time import time

versao = '2.2.2'
base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
poppler_path = ospath.join(base_dir, 'poppler-0.68.0', 'bin')
pytesseract.tesseract_cmd = ospath.join(base_dir, 'Tesseract-OCR', 'tesseract.exe')

def verify_text(t,arquivo_pdf):
    """
    Executa a verificação completa no texto recebido da imagem de cada página
    Input: STR
        t: Texto completo do arquivo que foi verificado
    Returns: STR
        Status da verificação
    """
    # Lista das POUCAS exceções
    lista_ex = ["Valvula", "Válvula", "Valv", "valv", "válv", "Instrumento", "Medidor", "Placa", "handhebel","Vélvula",
                "Handhebel", "Manometro", "Carretel","Klappe", "Schieberventil","Needlevalve", "Alavanca","Purgador",
                "tomada", "manômetro", "Manômetro", "instrumento", "amostrador", "Amostrador", "placa", "klapppe",
                "schieberventil", "medidor", "Sight", "sight", "Indicador", "indicador", "Indicator", "indicator",
                "Pressure", " Air ", "TE, ", "Sifao", "CERLIC", "sifão", "sifao", "Sifão", "Temperature", "temperature",
                "Sampling,BTG", "Conexão", "140BW", "conexao", "conexão", "Conexão", "Amostrador,BTG", "Purgador,T",
                "Air_valve,FL,", "Purgador,FL,", "purgador,", "Filtro", "filtro", "Strainer,FL", "Strainer,T","vélvula",
                "strainer", "Dreiwegventil","HandhebeL", "Venda","Purgador,W", "Tomada","Sampling,NOVE", "Vvula",
                "Handratt,GS", "handrat", "dreiwegventil", "Vohuda", "Vélyula", "Véivula", "Vando", "Volvo", "Vhuda",
                "Dreiwegventil", "Vanda", "Vinda", "Wivula", "Votuda", "Vohnda", "Véhuda", " Retenção ", "Vobvula",
                "Vélvula", "Vólvula", "Volvda","Retenção", "Esfera", "Borboleta", "Alavanca", "vélvula", "Vólvua",
                "vélvulo","Vélvulo","Válvulo","válvulo","Vólvulo","volvulo","vélyulo","Vélyulo","Vályulo","vályulo",
                "Vólyulo","volyulo","Strainer","trainer","StrainerT","élv","elvu","alvu","álvu","ólvu","olvu"]
    try:
        with open(r'P:\APL\SEA\virtualenv\a1_verify_palavras.txt', 'r') as permitidos:
            for line in permitidos.readlines():
                if len(line) > 3:
                    lista_ex.append(line.replace('\n', ''))
    except:
        pass


    # Lista dos possiveis códigos zerados
    lista_z = ["000000000", "00000000", "0000000", "000000", "D00000", "0D000000", "00D00000", "0DOD000", "0DOOD00",
               "0O00DOO", "O00000", "00000","OD0000", "00000D", "D0O0D", "OOO0D"]
    linhas = t.split("\n")
    for linha in linhas:  # Varre as linhas da legenda

        for zero in lista_z:  # Verifica todos os zeros
            if zero in linha and linha != zero and len(linha) > 9:  #Se encontrou zeros na linha em qualquer um dos casos mapeados na lista Z
                # Verifica uma série de condições na linha, para então reprovar
                ln = linha

                for word in lista_ex:  # Para cada palavra na lista de exceções
                    if (word in linha) or linha[0:5] == 'unset':  # Se houver uma das palavras permitidas na mesma linha do zero
                        break  # Quebra o loop das palavras indo para a próxima linha
                    elif word == lista_ex[-1]:  # Se varreu tudo e não achou:
                        err = f"cod errado na linha: {ln}"
                        try:
                            remove(arquivo_pdf)  # remove o arquivo para a pasta dos reprovados
                        except Exception as ex:
                            err += f"Não foi possível remover o documento: {arquivo_pdf} pela falha: {ex}. Que apresentou erro na linha: {ln}"
                        return err

                    elif linha == "000000000":  # Se a linha for zerada, pode ser um falso positivo
                        err = "cod zerado, possível falso positivo"  # Código que será cadastrado no banco de dados

                        try:  # Tenta mover para a pasta de possíveis falsos positivos
                            remove(arquivo_pdf)  # Move o arquivo para a pasta dos reprovados
                        except Exception as Ex:
                            err += f"Não foi possível remover o documento: {arquivo_pdf} pela falha: {Ex}. Que apresentou erro na linha: {ln}"
                        return err
    return 'OK' #Se varreu tudo e não achou falha

def converte(dwg):
    """
    Função de conversão de DWG para PDF
    Input: STR
        arq: Caminho completo do arquivo que será verificado
    Returns: STR
        path: caminho do arquivo convertido
        '': Erro de conversão
    """
    pdfs = [] #Lista dos PDFS convertidos para o arquivo
    dsapp = Dispatch('DraftSight.Application') #Abre o Draft Sight
    pdf = dwg.replace(dwg[-4:], ".pdf")
    dsdoc = dsapp.OpenDocument2(dwg, 0, 0)  # Default, Default.
    name = [x.Name for x in dsdoc.GetSheets()[:2]][0] #Pega apenas o primeiro
    # Obtem o texto do layout se existir, se não obtem o texto do modelo.
    dsdoc.GetSheet(name).Activate()
    # alterar todos os textos para o text_type
    settings = dsapp.GetPrintManager()
    settings.SetSheets([name])
    settings.Printer = 'PDF'
    settings.Quality = 2  # Normal 300dpi
    settings.PaperSize = 'ISO_expand_A3_(420.00_x_297.00_MM)'
    settings.SetPrintMargins(2, 2, 2, 2)  # Pode dar problema na área de impressão
    settings.Orientation = 0  # Portrait
    settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
    # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
    settings.ScaleToFit = True
    settings.PrintOnCenter = True
    settings.PrintSheetLast = True
    settings.HideGeometryOnSheet = False
    pdf_file = dwg.replace(dwg[-4:], ".pdf")
    settings.PrintOut(1, pdf_file)  # N copies.
    pdfs.append(pdf.replace(pdf[-4:], f".pdf"))

    # Fecha todos os documentos que tem o mesmo nome básico.
    time_close = time()
    done = False

    while True:
        doc_list = dsapp.GetDocuments()
        dtime = time() - time_close
        if not doc_list or dtime > 30 or done:
            break

        if type(doc_list) != list:
            doc_list = [doc_list]
        for close_this in doc_list:
            for c in close_this[::-1]:
                print(c.GetPathName())
                if c.GetPathName():
                    if ospath.basename(dwg) in c.GetPathName():
                        dsapp.CloseDocument(c.GetPathName(), False)
                        done = False
                    elif 'NONAME_0' in c.GetPathName():
                        done = True
                        break
            if done:
                break

    return pdfs


def verifica(arquivos_pdf):

    for arquivo_pdf in arquivos_pdf:
        pages = convert_from_path(arquivo_pdf, poppler_path=poppler_path) #Converte pdf para imagem
        ln = "Sem Cod. Zero";err = "OK";pg = 0;arq_pgs = [] #lista das páginas do arquivo
        done = False #Variável de controle para documentos já movidos
        for page in pages:
            pg+=1 #Incrementa a página
            fileimg = f"{arquivo_pdf}-p{pg}.jpg" #Cria a imagem da página 'c'
            arq_pgs.append(fileimg) #Adiciona página às páginas do arquivo
            page.save(fileimg, "JPEG")
            #try: #Tenta ler o texto da imagem
            try:
                t = text_img(fileimg) #Recebe o texto total da imagem fornecida
            except Exception as err:
                t = "Erro de conversão do texto 000000000"
                return {0: (f'{t}: {err}', '')}

            status = verify_text(t,arquivo_pdf)
            if status == 'OK':
                continue #Verifica o próximo
            elif 'cod errado na linha:' in status:
                return {2: (f'Erro no isométrico {arquivo_pdf}: {status}', '')}
            else: #Senão retorna o erro
                return {0: (f'Falha na ferramenta: {status}, arquivo emitido', '')}
    return {} #Retorna dicionário vazio indicando que não há erro

def text_img(file): #Função que extrai texto da imagem
    img = Image.open(file).convert('L')  # Para converter imagem em PB
    xf, yf = img.size
    imag = array(img)
    remove(file)
    yi = int(0.12*yf)
    yff = int(0.81*yf)
    xi = int(0.687*xf)
    img = imag[yi:yff, xi:xf]
    text_data = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '')
    return text_data

@shared_task(bind=True, time_limit=60)
def a1_verify(self, arq):
    '''
    Função de verificação dos códigos de materiais em isométricos
    Input: STR
        arq: Caminho completo do arquivo que será verificado
    Returns: STR
        'OK': Arquivo verificado sem apresentar falhas
        'FALHA NA LINHA {LINHA}': Foi encontrado código zerado
    '''
    if '.dwg' in arq: #Se for DWG
        try:
            pdfs = converte(arq)
        except Exception as Ex:
            return {0: (f'erro de conversão: {Ex}', '')}
    else: #Se não for DWG, com certeza é PDF
        pdfs = []
        pdfs.append(arq)

    return verifica(pdfs) #Retorna o resultado da verificação