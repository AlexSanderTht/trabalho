# -*- coding: utf-8 -*-
"""
Created on Thu Nov 14 16:02:55 2019

@author: luiz.rocha
"""

from PIL import Image
from numpy import array
from pdf2image import convert_from_path
from os import listdir
import poppler


def compare_files(arq1, arq2, **kwargs):
    """
    Compara dois arquivos em pdf utilizando técnicas de processamento de imagem,
    ao final salva em azul onde as diferenças foram encontradas.
    """
    pdf1 = convert_from_path(arq1, 500)
    pdf2 = convert_from_path(arq2, 500)
    file1 = arq1.replace(".pdf", ".jpg")
    file2 = arq2.replace(".pdf", ".jpg")
    pdf1.save(file1)
    pdf2.save(file2)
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
    im4 = Image.fromarray(img4).convert("RGB")
    saveas = kwargs.get("saveas")
    if saveas:
        im4.save(saveas)
    else:
        im4.save(file2.replace(".jpg", "_rev.jpg"))


def compare_path(path1, path2, **kwargs):
    """
    Cria dois dicionários para revisar duas pastas.
    """
    arq1_dict = {x.split("-")[0]:x for x in listdir(path1) if ".pdf" in x}
    arq2_dict = {x.split("-")[0]:x for x in listdir(path2) if ".pdf" in x}
    saveas = ""
    for sub_str in path2.split("/")[:-1]:
        saveas += sub_str+"/"
    saveas += "rev"
    label = kwargs.get("label")
    for key in arq1_dict:
        if label:
            label.configure(text=f"Processando: {key}")
            label.update()
        arq1 = arq1_dict.get(key)
        arq2 = arq2_dict.get(key)
        if arq1 and arq2:
            compare_files(path1+"/"+arq1, path2+"/"+arq2, saveas=saveas+"/"+arq2.replace(".pdf", "_rev.jpg"))
    return saveas
    