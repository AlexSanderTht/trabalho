# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha, marcelo.filho
"""

import pytesseract as ocr
from PIL import Image, ImageDraw, ImageFont
from win32com.client import Dispatch
from numpy import array, rot90, NaN, float32
from matplotlib.pyplot import imshow, show, figure
from pdf2image import convert_from_path
from os import listdir
from time import sleep
ocr.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
poppler_path = r"U:\Programas\A1\a1ferramentas\poppler-0.68.0\bin"

def format_ind(ind):
    try:
        ind = int(ind)
    except:
        if ind == "O":
            ind = 0
        else:
            ind = NaN
    return ind


def get_text_from_dwg(file):
    #Abre o AutoCAD.
    acad = Dispatch("AutoCAD.Application")
    dwg = acad.Documents.Open(file)
    #Configuração de impressão.
    dwg.ActiveLayout.ConfigName = "DWG To PDF.pc3"
    dwg.ActiveLayout.CanonicalMediaName = 'ISO_expand_A1_(594.00_x_841.00_MM)'
    dwg.ActiveLayout.PlotRotation = 1#Landscape
    dwg.ActiveLayout.PaperUnits = 1#acMillimeters
    dwg.ActiveLayout.PlotType = 4#acWindow
    area = dwg.ModelSpace.Item(0).GetBoundingBox()#Área de impressão x,y,z
    dwg.Plot.
    point1 = (float32(area[0][0]+656), float32(area[0][1]))
    point2 = (float32(area[1][0]), float32(area[1][1]-484))
    dwg.ActiveLayout.SetWindowToPlot(point1, point2) 
    dwg.ActiveLayout.StandardScale = 0#acScaleToFit  
    dwg.ActiveLayout.CenterPlot = True
    #Converte de DWG para PDF.
    file = file.replace(".dwg", ".pdf")
    dwg.Plot.PlotToFile(file)
    path = file.replace("/"+file.split("/")[-1], "")    
    while True:
        if file.split("/")[-1] in listdir(path):
            break
    acad.Documents.Close()   
    sleep(5)
    #Converte de PDF para JPG.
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
    img = 255*(img >= 230)
    #Encontra o limite inferior
    for y in range(img.shape[0]-1, 0, -1):
        if img[y, int(img.shape[1]/2)] == 0:
            break
    #Encontra o limite a direita
    for x in range(img.shape[1]-1, 0, -1):
        if img[int(img.shape[0]/2), x] == 0:
            break
    #Reduz o tamanho da imagem.
    y = img.shape[0]-y#Limite inferior em y
    x = img.shape[1]-x#Limite inferior em x
    img = img[-4255:-y, -6540:-x]
    #Numero_Revisao = Revisao_Projeto
    #Tag_Documento não tem no greendocs
    #Chaves iguais do greendocs.
    keys = ['Revisao_Fornecedor', 'Numero_Fornecedor', 'Subtitulo',
            'Titulo', 'Ilha', 'Revisao_Projeto',
            'Nome_Documento', 'Tipo_Documento', 'Tag_Documento',
            'Numero_Revisao']
    #Lista de imagens.
    values = [(img[-600:-355, -930:-355],'10'), (img[-600:-360, -4495:-2975],'9'), (img[-900:-630, -4550:-370],'7'), 
                  (img[-1085:-905, -4725:-380],'7'), (img[-1265:-1095, -4805:-2070],'7'), (img[-1680:-1500, -1665:-390],'10'), 
                  (img[-1960:-1720, -2965:-370],'9'), (img[-1965:-1715, -6430:-3420],'9'), (rot90(img[-2930:-1345, -330:-5], k=3),'3'), 
                  (img[-2930:-1990, -6445:-360],'3')]
    #Dicionário que ira recber os textos.
    text = {keys[i]:values[i] for i in range(len(keys))}
    for key in text:
        #Mostra a imagem
        figure(figsize=(9.6, 7.2))
        imshow(text[key][0], cmap="gray")
        show()
        text[key] = ocr.image_to_string(text[key][0], lang='por', config='--psm '+text[key][1]) #Convertendo imagem em texto
        if key == "Numero_Revisao":
            revisao_atual = [format_ind(x[0]) for x in text['Numero_Revisao'].split("\n") if x != ""]
            text[key] = str(max(revisao_atual))
        else:
            text[key] = text[key].strip()
            if text[key] == "O":
                text[key] = "0"
            elif key == "Numero_Fornecedor":
                text[key] = text[key].replace(" ", "_")
            elif key == "Tipo_Documento" or key == "Titulo":
                 text[key] = text[key].title()
    return text

file = r'U:\Programas\A1RevPDF\dwg\Documentos_Manutenção_W3K\FTB-039-CIV-CPC-DE-0039\FTB-039-CIV-CPC-DE-0039_1.dwg'.replace("\\", "/")
text_data = get_text_from_dwg(file)

text = 'Hello'
font = ImageFont.truetype("arial.ttf", 40)
img = Image.new('L', (len(text)*20, 40))
d = ImageDraw.Draw(img)
d.text((0, 0), text, fill=255, font=font, align='center')
img = array(img)
img.show()