# -*- coding: utf-8 -*-
"""
Created on Thu Nov 14 16:02:55 2019

@author: luiz.rocha
"""

from PIL import Image
from numpy import array
#from pdf2image import convert_from_path

def compare_files(arq1, arq2):
    #pdf1 = convert_from_path(arq1, 500)
    #pdf2 = convert_from_path(arq2, 500)
    file1 = arq1
    file2 = arq2
    img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
    img2 = array(Image.open(file2).convert("L"))#Revisão atual.
    img3_bk = img2 - img1
    img3 = 1*(img3_bk != 0)
    img4 = array(Image.open(file2).convert("RGB"))#Revisão atual.
    sz = 10#sz-2 = tamanho do menor objeto.
    pcg = 0.35#porcentagem de preenchimento do menor objeto.
    min_value = (sz-2)**2*pcg#Parte interna.
    #Faz uma matriz sz*sz para encontrar os objetos.
    for i in range(0, img3.shape[0]-sz, int(sz/2)):
        for j in range(0, img3.shape[1]-sz, int(sz/2)):
            a = img3[i+1:i+sz-1, j+1:j+sz-1]
            max_value = a.sum()
            if max_value > min_value:
                #Pinta as bordas de azul.
                for idx, value in [(0, 0), (1, 0), (2, 255)]:
                    img4[i, j:j+sz, idx] = value#Cima.
                    img4[i+sz, j:j+sz, idx] = value#Baixo.
                    img4[i:i+sz, j, idx] = value#Esquerda.
                    img4[i:i+sz, j+sz, idx] = value#Direita
    im = Image.fromarray(img4).convert("RGB")
    im.save(arq2.replace(".pdf", "_rev.jpg"))

#file1 = r"U:\Programas\A1RevPDF\teste1\rev0.jpg"
#file2 = r"U:\Programas\A1RevPDF\teste1\revA.jpg"
#arq1 = r"U:\Programas\A1RevPDF\teste1\3120.P.FLX.0009-Pre Hydrolysis Commo_rev0.pdf"
#arq2 = r"U:\Programas\A1RevPDF\teste1\3120.P.FLX.0009_revA.pdf
#compare_files(arq1, arq2)