# -*- coding: utf-8 -*-
"""
Created on Thu Nov 14 16:02:55 2019

@author: luiz.rocha
"""

from PIL import Image
from numpy import array
from os import listdir, mkdir


def compare_files(file1, file2, **kwargs):
    """
    Compara dois arquivos em jpg utilizando técnicas de processamento de imagem,
    ao final salva em azul onde as diferenças foram encontradas.
    """
    if ".jpg" not in file1 and ".jpg" not in file2:
        return
    img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
    img2 = array(Image.open(file2).convert("L"))#Revisão atual.
    img1 = 255*(img1 == 255)
    img2 = 255*(img2 == 255)
    if img1.shape != img2.shape:
        return
    img3_bk = img2 - img1
    img3 = 1*(img3_bk != 0)
    img4 = array(Image.open(file2).convert("RGB"))#Revisão atual.
    sz = 10#sz-2 = tamanho do menor objeto.
    pcg = 0.5#porcentagem de preenchimento do menor objeto.
    min_value = (sz-2)**2*pcg#Parte interna.
    max_i = img3.shape[0]-sz
    max_j = img3.shape[1]-sz
    pcs = int(sz/2)
    #Faz uma matriz sz*sz para encontrar os objetos.
    for i in range(0, max_i, pcs):
        for j in range(0, max_j, pcs):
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
        try:
            mkdir(saveas)
        except:
            pass
        im4.save(saveas+"/"+file2.split("/")[-1].replace(".jpg", "_rev.jpg"))
    else:
        im4.save(file2.replace(".jpg", "_rev.jpg"))
    

def compare_path(path1, path2, **kwargs):
    """
    Revisão entre dois diretórios.
    """
    #Busca dentro das subpastas todos os arquivos.
    subs_path1 = [path1+"/"+x for x in listdir(path1)]
    subs_path2 = [path2+"/"+x for x in listdir(path2)]
    i=0
    while i < len(subs_path1):
        try:
            listdir(subs_path1[i])
            for file in listdir(subs_path1[i]):
                subs_path1.append(subs_path1[i]+"/"+file)
        except:
            pass
        i+=1
    i=0
    while i < len(subs_path2):
        try:
            listdir(subs_path2[i])
            for file in listdir(subs_path2[i]):
                subs_path2.append(subs_path2[i]+"/"+file)
        except:
            pass
        i+=1
    #Seleciona somente os arquivos no formato jpg
    arq1_dict = {x.split("/")[-1]:x for x in subs_path1 if ".jpg" in x}
    arq2_dict = {x.split("/")[-1]:x for x in subs_path2 if ".jpg" in x}
    saveas = ""
    for sub_str in path2.split("/")[:-1]:
        saveas += sub_str+"/"
    saveas += "rev"
    label = kwargs.get("label")
    for key in arq1_dict: 
        arq1 = arq1_dict.get(key)
        arq2 = arq2_dict.get(key)
        if arq1 and arq2:
            if label:
                arq_list = list(arq1_dict.keys())
                label.configure(text=f"Processando: {key}\nStatus: {arq_list.index(key)+1}/{len(arq_list)}")
                label.update()
            try:
                compare_files(arq1, arq2, saveas=saveas)
            except:
                pass
    return saveas
    