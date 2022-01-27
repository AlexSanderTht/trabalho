# -*- coding: utf-8 -*-
"""
Created on Thu Nov 14 16:02:55 2019

@author: luiz.rocha
"""

from PIL import Image, ImageDraw, ImageFont
from numpy import array, maximum, minimum, zeros
from os import listdir, mkdir, path as ospath
from pdf2image import convert_from_path
from celery import shared_task
from celery_progress.backend import ProgressRecorder

from .a1ferramentas_a1rev import create_path, zip_path


def text_to_image(text, x, y, img):
    """
    Aplica um texto na imagem utilizando a posição fornecida.
    Canto superior esquerdo.

    Parameters
    ----------
    text : str
        Texto de entrada.
    x : int
        Posição x que representa a coluna, x aumenta da esquerda para a direita.
    y : int
        Posição y que representa a linha, y aumenta de cima para baixo.
    img : Image
        Matriz de 4 canais.

    Returns
    -------
    img : Image
        Matriz de 4 canais com o texto inserido.

    """
    size = (60, 80)
    y -= size[0]
    font = ImageFont.truetype("arial.ttf", size[0])
    img2 = Image.new('L', (len(text)*size[1], size[0]))
    d = ImageDraw.Draw(img2)
    d.text((0, 0), text, fill=255, font=font, align='center')
    img2 = array(img2)
    ty = img2.shape[0]
    tx = img2.shape[1]
    img[y:y+ty,x:x+tx,2] += img2
    return img


def segmentation_files(file1, file2):
    """
    Teste para remover o ruído e tornar a imagem binária.

    Parameters
    ----------
    file1 : str
        Caminho do arquivo da revisão anterior.
    file2 : str
        Caminho do arquivo da revisão atual.

    Returns
    -------
    Tuple
        Tupla contendo a menor soma e seu respectivo valor de segmentação.
        
    """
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
    """
    Com base na matriz com 4 canais é possivel criar uma imagem somente com
    a cor selecionada, para selecionar uma cor é necessário substrair a cor
    nos canais complementares e somar no canal selecionado.

    Parameters
    ----------
    img : Image
        Matriz de imagem com 4 canais.
    color : str
        Opção de cor.

    Returns
    -------
    img2 : Image
        Matriz de imagem com 3 canais.

    """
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

    Parameters
    ----------
    arq1 : str
        Caminho do arquivo da revisão anterior.
    arq2 : str
        Caminho do arquvio da revisão atual.

    Returns
    -------
    img_seq : list
        Lista com a imagem de cada página que foi comparada.

    """
    #Salva todas as páginas do pdf como imagens.
    poppler_path = r'P:\APL\SEA\poppler-0.68.0\bin'
    file1_pgs = []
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
    img_seq = []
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
        img4[:,:,0] = img3_rev1#Parte em vermelho
        img4[:,:,1] = img3_rev2#Parte em verde
        img4[:,:,2] = 0.0#Parte em azul
        img4[:,:,3] = img2#Fundo da imagem
        img_seq.append(img4)
    return img_seq


def convert_files(arq1, arq2):
    """
    Compara dois arquivos em jpg utilizando técnicas de processamento de imagem,
    ao final salva em vermelho o que saiu e em verde o que entrou.   

    Parameters
    ----------
    arq1 : str
        Caminho do arquivo .pdf da revisão anterior.
    arq2 : str
        Caminho do arquivo .pdf da revisão atual.

    Returns
    -------
    file_pgs : list
        Lista contendo a tupla (pagina rev1, pagina rev2, pasta base)

    """
    #Salva todas as páginas do pdf como imagens.
    #Tamanho 485,84*59,41 (cm) Altura do A1
    base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
    poppler_path = ospath.join(base_dir, 'poppler-0.68.0', 'bin')
    for value in [200, 175, 150, 125, 100]:
        try:
            pages1 = convert_from_path(arq1, dpi=value, poppler_path=poppler_path)
            pages2 = convert_from_path(arq2, dpi=value, poppler_path=poppler_path)
        except:
            pages1 = None
            pages2 = None
        if pages1 != None and pages2 != None:
            break
    #Salva os documentos na mesma pasta do arquivo
    file1_pgs = []
    base_arq1 = arq1.replace(".pdf", "")
    c = 0
    for page in pages1:
        c+=1
        file = f"{base_arq1}-p{c}.jpg"
        page.save(file, "JPEG")
        file1_pgs.append(file)
    file2_pgs = []
    base_arq2 = arq2.replace(".pdf", "")
    c = 0
    for page in pages2:
        c+=1
        file = f"{base_arq2}-p{c}.jpg"
        page.save(file, "JPEG")
        file2_pgs.append(file)
    mensage = ''
    if len(file2_pgs) <= len(file1_pgs):
        file_pgs = [(file1_pgs[x], file2_pgs[x], ospath.splitext(ospath.basename(arq2))[0]) for x in
                    range(len(file2_pgs))]
    else:
        file_pgs = [(file1_pgs[x], file2_pgs[x], ospath.splitext(ospath.basename(arq2))[0]) for x in
                    range(len(file1_pgs))]

    if len(file2_pgs) != len(file1_pgs):
        if len(file2_pgs) > len(file1_pgs):
            mensage = f'arquivo atual possui {len(file2_pgs) - len(file1_pgs)} pagina(s) a mais que a revisão anterior!'
        else:
            mensage = f'arquivo atual possui {len(file1_pgs) - len(file2_pgs)} pagina(s) a menos que a revisão anterior!'

    return (file_pgs, mensage)


def compare_files2(file1, file2, saveas):
    """
    Compara dois arquivos em jpg utilizando técnicas de processamento de imagem,
    ao final salva em vermelho o que saiu e em verde o que entrou.

    Parameters
    ----------
    file1 : str
        Caminho do arquivo .jpg da revisão anterior.
    file2 : str
        Caminho do arquivo .jpg da revisão atual.
    saveas : str
        Caminho onde os documentos serão salvos.

    Returns
    -------
    None.

    """
    img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
    img2 = array(Image.open(file2).convert("L"))#Revisão atual.
    img1 = 255*(img1 > 220)#Considerando o ruído.
    img2 = 255*(img2 > 220)
    if img1.shape == img2.shape:
        img3 = img2 - img1
        #Divide em vermelho e verde.
        img3_rev1 = 255*(img3 > 0)#Linhas removidas
        img3_rev2 = 255*(img3 < 0)#Linhas novas
        #trata as colisões.
        sz = 20
        min_value = sz**2*255*0.20#20% de preenchimento novo
        max_i = img3.shape[0]
        max_j = img3.shape[1]
        for i in range(0, max_i-sz, int(sz/2)):
            for j in range(0, max_j-sz, int(sz/2)):
                new_sum = img3_rev2[i:i+sz, j:j+sz].sum()
                if new_sum >= min_value:
                    img3_rev1[i:i+sz, j:j+sz] = 0
                    img3_rev2[i:i+sz, j:j+sz] += 255*(img2[i:i+sz, j:j+sz] == 0)
        img3_rev2[i:i + sz, j:j + sz]
        img4 = zeros((max_i, max_j, 3))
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
        im4.save(ospath.join(saveas, ospath.basename(file2).replace(".jpg", "_rev.jpg")))


def compare_files(arq1, arq2, saveas):
    """
    Compara dois arquivos em jpg utilizando técnicas de processamento de imagem,
    ao final salva em azul onde as diferenças foram encontradas.

    Parameters
    ----------
    arq1 : str
        Caminho do arquivo .pdf da revisão anterior.
    arq2 : str
        Caminho do arquivo .pdf da revisão atual.
    saveas : str
        Caminho onde a revisão deverá ser salva.

    Returns
    -------
    None.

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
    #convert("L") -> transforma a imagem em escala de cinza
    img1 = array(Image.open(file1).convert("L"))#Revisão anterior.
    img2 = array(Image.open(file2).convert("L"))#Revisão atual.
    img1 = 255*(img1 > 220)#Considerando o ruído.
    img2 = 255*(img2 > 220)
    if img1.shape != img2.shape:
        return
    img3_bk = img2 - img1
    img3 = 1*(img3_bk != 0)  # inverte a imagem que foi subtraida na linha anterior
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
    im4.save(ospath.join(saveas, ospath.basename(file2).replace(".jpg", "_rev.jpg")))

    
@shared_task(bind=True, max_retries=2, default_retry_delay=5)
def compare_path(self, path1, path2, debug=False):
    """
    Realiza a comparação entre pares de documentos com o mesmo, que
    estejam em pastas diferentes.

    Parameters
    ----------
    self: shared_task
        Acompanha o processo de modo assíncrono.
    path1 : str
        Caminho da pasta contendo os arquivos da revisão anterior.
    path2 : str
        Caminho da pasta contendo os arquivos da revisão atual.

    Returns
    -------
    zip_file : str
        Caminho do arquivo zipado.

    """
    #Busca dentro das subpastas todos os arquivos.
    if ospath.isfile(path1):
        path1 = ospath.dirname(path1)
    if ospath.isfile(path2):
        path2 = ospath.dirname(path2)
    subs_path1 = [ospath.join(path1, x) for x in listdir(path1)]
    subs_path2 = [ospath.join(path2, x) for x in listdir(path2)]
    tmp = create_path()
    if not debug:
        progress_recorder = ProgressRecorder(self)
        progress_recorder.set_progress(0, 1, 'Listando arquivos da revisão anterior')
    i=0
    while i < len(subs_path1):
        if ospath.isdir(subs_path1[i]):
            for file in listdir(subs_path1[i]):
                subs_path1.append(ospath.join(subs_path1[i], file))
        i+=1
        if not debug:
            progress_recorder.set_progress(i, len(subs_path1), 'Listando arquivos da revisão anterior')
    if not debug:
        progress_recorder.set_progress(0, 1, 'Listando arquivos da revisão atual')
    i=0
    while i < len(subs_path2):
        if ospath.isdir(subs_path2[i]):
            for file in listdir(subs_path2[i]):
                subs_path2.append(ospath.join(subs_path2[i], file))
        i+=1
        if not debug:
            progress_recorder.set_progress(i, len(subs_path2), 'Listando arquivos da revisão atual')
    #Seleciona somente os arquivos no formato jpg
    print(subs_path1)
    arq1_dict = {ospath.basename(x):x for x in subs_path1 if ".pdf" in x}
    print(arq1_dict)
    arq2_dict = {ospath.basename(x):x for x in subs_path2 if ".pdf" in x}
    tam = len(arq2_dict)
    if not debug:
        progress_recorder.set_progress(0, tam, 'Convertendo arquivos')
    c = 0
    file_pgs = []
    file_mensages = []
    #Converte todos os aruivos para jpg
    for key in arq2_dict:
        arq1 = arq1_dict.get(key)
        arq2 = arq2_dict.get(key)
        try:
            tuple_file_mensagem = convert_files(arq1, arq2)

            file_pgs += tuple_file_mensagem[0]
            file_mensages.append(tuple_file_mensagem[1] + f'-> Arquivo: {key}')
        except Exception as ex:
            raise Exception(f'Os documentos para revisão devem ter exatamente os mesmos nomes! {ex}')
        c += 1
        if not debug:
            progress_recorder.set_progress(c, tam, 'Convertendo arquivos')
    # Faz uma varredura em todas as páginas criadas.
    c = 0
    tam = len(file_pgs)
    try:
        f = open(tmp + r'\report_compara_pdf.txt', 'w+')
        for info in file_mensages:
            f.write(info + '\n')
        f.close()
    except:
        pass
    if not debug:
        progress_recorder.set_progress(0, tam, 'Revisando arquivos')
    for file1, file2, sub_path in file_pgs:
        # Verifica se a pasta já existe
        saveas = ospath.join(tmp, sub_path)
        if sub_path not in listdir(tmp):
            mkdir(saveas)

        compare_files2(file1, file2, saveas)
        c += 1
        if not debug:
            progress_recorder.set_progress(c, tam, 'Revisando arquivos')
    # Faz um zip da pasta com os reports
    zip_file = zip_path(tmp)
    return zip_file
    