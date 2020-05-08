# -*- coding: utf-8 -*-
"""
Created on Thu Nov 14 16:02:55 2019

@author: luiz.rocha
"""

from PIL import Image, ImageTk, ImageDraw, ImageFont
from numpy import array, maximum, minimum, zeros
from os import listdir, mkdir
from pdf2image import convert_from_path
from time import time

from a1ferramentas_a1rev import progress_bar

def text_to_image(text, x, y, RGB, B):
    """
    Recebe um texto e retorna uma imagem do texto.
    """
    size = (60, 80)
    y -= size[0]
    font = ImageFont.truetype("arial.ttf", size[0])
    img = Image.new('L', (len(text)*size[1], size[0]))
    d = ImageDraw.Draw(img)
    d.text((0, 0), text, fill=255, font=font, align='center')
    img = array(img)
    ty = img.shape[0]
    tx = img.shape[1]
    RGB[y:y+ty,x:x+tx,2] += img
    RGB[y:y+ty,x:x+tx,1] -= img
    RGB[y:y+ty,x:x+tx,0] -= img
    B[y:y+ty,x:x+tx,2] += img
    B[y:y+ty,x:x+tx,1] -= img
    B[y:y+ty,x:x+tx,0] -= img
    return RGB, B

def segmentation_files(file1, file2):
    img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
    img2 = array(Image.open(file2).convert("L"))#Revisão atual.
    if img1.shape != img2.shape:
        return (0, 0)
    min_sum = img2.shape[0]*img2.shape[1]
    max_seg = 0
    for seg in range(200, 255, 1):
        img1_sgmt = 255*(img1 > seg)#Imagem após a segmentação.
        img2_sgmt = 255*(img2 > seg)
        img3 = img2_sgmt - img1_sgmt
        img3 = 1*(img3 != 0)
        img3_sum = img3.sum()
        if img3_sum < min_sum:
            min_sum = img3_sum
            max_seg = seg
    return (min_sum, max_seg)


def switch_color(img, color):
    img2 = zeros((img.shape[0], img.shape[1], 3)).astype("float64")
    if color == "RGB":
        img2[:,:,0] = img[:,:,3]+img[:,:,0]-img[:,:,1]-img[:,:,2]
        img2[:,:,1] = img[:,:,3]-img[:,:,0]+img[:,:,1]-img[:,:,2]
        img2[:,:,2] = img[:,:,3]-img[:,:,0]-img[:,:,1]+img[:,:,2]
    elif color == "New":
        img2[:,:,0] = img[:,:,3]+img[:,:,0]-img[:,:,1]
        img2[:,:,1] = img[:,:,3]+img[:,:,0]+img[:,:,1]
        img2[:,:,2] = img[:,:,3]+img[:,:,0]-img[:,:,1]
    elif color == "Old":
        img2[:,:,0] = img[:,:,3]+img[:,:,0]+img[:,:,1]
        img2[:,:,1] = img[:,:,3]-img[:,:,0]+img[:,:,1]
        img2[:,:,2] = img[:,:,3]-img[:,:,0]+img[:,:,1]
    elif color == "Cmt":
        img2[:,:,0] = img[:,:,3]-img[:,:,2]
        img2[:,:,1] = img[:,:,3]-img[:,:,2]
        img2[:,:,2] = img[:,:,3]+img[:,:,2]
    img2 = maximum(img2, 0)
    img2 = minimum(img2, 255)
    img2 = img2.astype("uint8")
    return img2


def compare_files3(arq1, arq2):
    """
    Compara dois arquivos em pdf utilizando técnicas de processamento de imagem,
    ao final retorna um array (img.shape, 4) para todas páginas.
    """
    #Salva todas as páginas do pdf como imagens.
    poppler_path = r'P:\APL\SEA\poppler-0.68.0\bin'
    file1_pgs = []
    img_seq = []
    pages = convert_from_path(arq1, poppler_path=poppler_path)
    arq1 = arq1.replace(".pdf", "")
    c = 0
    for page in pages:
        c+=1
        file = f"{arq1}-p{c}.jpg"
        page.save(file, "JPEG")
        file1_pgs.append(file)
    file2_pgs = []
    pages = convert_from_path(arq2, poppler_path=poppler_path)
    arq2 = arq2.replace(".pdf", "")
    c = 0
    for page in pages:
        c+=1
        file = f"{arq2}-p{c}.jpg"
        page.save(file, "JPEG")
        file2_pgs.append(file)
    #Faz uma varredura em todas as páginas criadas.
    for i in range(len(file2_pgs)):
        file1 = file1_pgs[i]
        file2 = file2_pgs[i]
        img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
        img2 = array(Image.open(file2).convert("L"))#Revisão atual.
        img1 = 255*(img1 > 220)#Considerando o ruído.
        img2 = 255*(img2 > 220)
        if img1.shape != img2.shape:
            return
        img3 = img2 - img1
        #Divide em vermelho e verde.
        img3_rev1 = 255*(img3 > 0)#Linhas removidas
        img3_rev2 = 255*(img3 < 0)#Linhhs novas
        img4 = zeros((img2.shape[0], img2.shape[1], 4)).astype("float64")
        img4[:,:,0] = img3_rev1
        img4[:,:,1] = img3_rev2
        img4[:,:,2] = 0.0
        img4[:,:,3] = img2
        img_seq.append(img4)
    return img_seq


def compare_files2(arq1, arq2, poppler_path, saveas):
    """
    Compara dois arquivos em jpg utilizando técnicas de processamento de imagem,
    ao final salva em azul onde as diferenças foram encontradas.
    """
    #Salva todas as páginas do pdf como imagens.
    #Tamanho 485,84*59,41 (cm) Altura do A1
    poppler_path = r'P:\APL\SEA\poppler-0.68.0\bin'
    path = saveas.replace(saveas.split('/')[-1], '')
    if saveas.split('/')[-1] not in listdir(path):
        mkdir(saveas)
    for value in [200, 175, 150, 125, 100]:
        pages1 = None
        pages2 = None
        try:
            pages1 = convert_from_path(arq1, dpi=value, poppler_path=poppler_path)
            pages2 = convert_from_path(arq2, dpi=value, poppler_path=poppler_path)
            if pages1 != None and pages2 != None:
                break
        except:
            pass
    file1_pgs = []
    arq1 = arq1.replace(".pdf", "")
    c = 0
    for page in pages1:
        c+=1
        file = f"{arq1}-p{c}.jpg"
        page.save(file, "JPEG")
        file1_pgs.append(file)
    file2_pgs = []
    arq2 = arq2.replace(".pdf", "")
    c = 0
    for page in pages2:
        c+=1
        file = f"{arq2}-p{c}.jpg"
        page.save(file, "JPEG")
        file2_pgs.append(file)
    #Faz uma varredura em todas as páginas criadas.
    for i in range(len(file2_pgs)):
        file1 = file1_pgs[i]
        file2 = file2_pgs[i]
        img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
        img2 = array(Image.open(file2).convert("L"))#Revisão atual.
        img1 = 255*(img1 > 220)#Considerando o ruído.
        img2 = 255*(img2 > 220)
        if img1.shape == img2.shape:
            """
            #Faz uma varredura para tratar as colisões.
            img3 = zeros(img2.shape)
            sz = 5
            max_i = img3.shape[0]-sz
            max_j = img3.shape[1]-sz
            pcs = sz
            for i in range(0, max_i, pcs):
                for j in range(0, max_j, pcs):
                    a = img1[i:i+sz, j:j+sz]
                    b = img2[i:i+sz, j:j+sz]
                    c = b - a
                    if 255 in c and -255 in c:
                        #Caso tenha alguma colisão apenas as novidades devem ser mostradas.
                        c *= 0 #melhor resultado.
                        #c = -255*(b == 0)
                        #c = -255*(c < 0)
                    img3[i:i+sz, j:j+sz] = c
            """
            img3 = img2 - img1
            #Divide em vermelho e verde.
            img3_rev1 = 255*(img3 > 0)#Linhas removidas
            img3_rev2 = 255*(img3 < 0)#Linhhs novas
            img4 = zeros((img2.shape[0], img2.shape[1], 3))
            #img4 recebe img2 nos três canais.
            img4[:,:,0] = img2
            img4[:,:,1] = img2
            img4[:,:,2] = img2
            #Pinta de vermelho o que saiu.
            img4[:,:,0] += img3_rev1
            img4[:,:,1] -= img3_rev1
            img4[:,:,2] -= img3_rev1
            #Pinta de verde o que entrou.
            img4[:,:,0] -= img3_rev2
            img4[:,:,1] += img3_rev2
            img4[:,:,2] -= img3_rev2
            img4 = maximum(img4, 0)
            img4 = minimum(img4, 255)
            #Salva como imagem.
            img4 = img4.astype("uint8")
            im4 = Image.fromarray(img4).convert("RGB")
            sub_path = saveas+'/'+arq2.split('/')[-1]
            if sub_path.split('/')[-1] not in listdir(saveas):
                mkdir(sub_path)
            im4.save(sub_path+"/"+file2.split("/")[-1].replace(".jpg", "_rev.jpg"))  


def compare_files(arq1, arq2, **kwargs):
    """
    Compara dois arquivos em jpg utilizando técnicas de processamento de imagem,
    ao final salva em azul onde as diferenças foram encontradas.
    """
    poppler_path = r'P:\APL\SEA\poppler-0.68.0\bin'
    pages = convert_from_path(arq1, poppler_path=poppler_path)
    file1 = arq1.replace(".pdf", "")
    c = 0
    for page in pages:
        c+=1
        page.save(f"{file1}-p{c}.jpg", "JPEG")
    pages = convert_from_path(arq2, poppler_path=poppler_path)
    file2 = arq2.replace(".pdf", "")
    c = 0
    for page in pages:
        c+=1
        page.save(f"{file2}-p{c}.jpg", "JPEG")
    if ".jpg" not in file1 and ".jpg" not in file2:
        return
    img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
    img2 = array(Image.open(file2).convert("L"))#Revisão atual.
    img1 = 255*(img1 > 220)#Considerando o ruído.
    img2 = 255*(img2 > 220)
    if img1.shape != img2.shape:
        return
    img3_bk = img2 - img1
    img3 = 1*(img3_bk != 0)
    img4 = array(Image.open(file2).convert("RGB"))#Revisão atual.
    sz = 30#sz-2 = tamanho do menor objeto.
    pcg = 0.12#porcentagem de preenchimento do menor objeto.
    min_value = (sz-2)**2*pcg#Parte interna.
    max_i = img3.shape[0]-sz
    max_j = img3.shape[1]-sz
    pcs = 5
    values = []
    for i in range(10):
        for j in range(10):
            for k in range(10):
                values.append([(0, 25*i), (1, 25*j), (2, 25*k)])
    #Faz uma matriz sz*sz para encontrar os objetos.
    for i in range(0, max_i, pcs):
        for j in range(0, max_j, pcs):
            a = img3[i+1:i+sz-1, j+1:j+sz-1]
            max_value = round(a.sum(), 2)
            if max_value >= min_value:#Se o preenchimento for maior que 17%
                #Pinta as bordas de azul.
                for idx, value in [(0,255), (1,127), (2,39)]:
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
        im4.save(file2.replace(".jpg", "_color.jpg"))
    

def compare_path(path1, path2, poppler_path, **kwargs):
    """
    Revisão entre dois diretórios.
    """
    time1 = time()
    #img_seq = []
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
    arq1_dict = {x.split("/")[-1]:x for x in subs_path1 if ".pdf" in x}
    arq2_dict = {x.split("/")[-1]:x for x in subs_path2 if ".pdf" in x}
    saveas = ""
    for sub_str in path2.split("/")[:-1]:
        saveas += sub_str+"/"
    saveas += "rev"
    file_count = 0
    label = kwargs.get('label')
    bar = progress_bar(label, len(arq1_dict))
    next(bar)
    #arq_list = list(arq1_dict.keys())
    for key in arq1_dict: 
        arq1 = arq1_dict.get(key)
        arq2 = arq2_dict.get(key)
        if arq1 and arq2:
            """
            if label:
                stats = arq_list.index(key)/len(arq_list)
                label.place(width=335*stats+60)
                label.configure(text=f"Processando: {key}\nStatus: {100*stats}%")
                label.update()
            """
            try:
                #img_seq.append(compare_files3(arq1, arq2))
                compare_files2(arq1, arq2, poppler_path, saveas)
                file_count += 1
            except:
                pass
        else:
            print("Nomes diferentes")
        next(bar)
    time2 = time() - time1
    print(time2)
    return file_count, saveas
    