# -*- coding: utf-8 -*-
"""
Created on Fri Dec 20 15:27:03 2019

@author: luiz.rocha
"""

import pytesseract as ocr
from PIL import Image, ImageDraw, ImageFont
from win32com.client import Dispatch
from numpy import array, rot90, NaN
from matplotlib.pyplot import imshow, show, figure
from pdf2image import convert_from_path
from scipy import ndimage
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
    acad = Dispatch("AutoCAD.Application")
    dwg = acad.Documents.Open(file)
    dwg.ActiveLayout.ConfigName = "DWG To PDF.pc3"
    dwg.ActiveLayout.CenterPlot = True
    dwg.ActiveLayout.PlotType = 1#acWindow
    dwg.ActiveLayout.StandardScale = 0#ac1_1  
    file = file.replace(".dwg", ".pdf")
    dwg.Plot.PlotToFile(file)
    path = file.replace("/"+file.split("/")[-1], "")    
    while True:
        if file.split("/")[-1] in listdir(path):
            break
    acad.Documents.Close()   
    sleep(5)
    file1_pgs = []
    pages = convert_from_path(file, poppler_path=poppler_path)
    arq = file.replace(".pdf", "")
    c = 0
    for page in pages:
        c+=1
        file = f"{arq}-p{c}.jpg"
        page.save(file, "JPEG")
        file1_pgs.append(file)
    
    img = Image.open(file).convert('L') # Para converter imagem em PB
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
    y = img.shape[0]-y
    x = img.shape[1]-x
    img = img[-755:-y, -1525:-x]
    
    #Filtros de realce
    img2 = ndimage.median_filter(img[-130:-85, -200:-85], size=2, mode='nearest')
    figure(figsize=(14.4, 10.8))
    imshow(img2, cmap='gray')
    ocr.image_to_string(img2, lang='por')
    
    #Numero_Revisao = Revisao_Projeto
    #Tag_Documento não tem no greendocs
    keys = ['Revisao_Fornecedor', 'Numero_Fornecedor', 'Subtitulo',
            'Titulo', 'Ilha', 'Revisao_Projeto',
            'Nome_Documento', 'Tipo_Documento', 'Tag_Documento',
            'Numero_Revisao']
    values = [img[-130:-85, -200:-85], img[-130:-80, -990:-660], img[-195:-140, -1000:-85], 
                  img[-240:-200, -1000:-90], img[-280:-240, -1050:-465], img[-370:-330, -365:-95], 
                  img[-430:-380, -650:-85], img[-430:-380, -1415:-760], rot90(img[-645:-295, -75:-1], k=3), 
                  img[-840:-435, -1415:-80]]
    text = {keys[i]:values[i] for i in range(len(keys))}
    for key in text:
        imshow(text[key], cmap="gray")
        show()
        text[key] = ocr.image_to_string(text[key], lang='por') #Convertendo imagem em texto
        if key == "Numero_Revisao":
            revisao_atual = [format_ind(x[0]) for x in text['Numero_Revisao'].split("\n") if x != ""]
            text[key] = str(max(revisao_atual))
        else:
            if ':' in text[key]:
                text[key] = text[key].split(":")[-1]
            text[key] = text[key].strip()
            if text[key] == "O":
                text[key] = "0"
            elif key == "Numero_Fornecedor":
                text[key] = text[key].replace(" ", "_")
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