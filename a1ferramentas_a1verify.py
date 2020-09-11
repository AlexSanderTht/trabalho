# -*- coding: utf-8 -*-
"""
Created on Fri Jan 17 08:07:50 2020

@author: marcelo.filho
"""

import pytesseract as ocr
from PIL import Image
from numpy import array
from pdf2image import convert_from_path
from os import listdir, path as ospath, mkdir, remove
from tkinter.filedialog import askdirectory
from tkinter import (Canvas, Button, messagebox, LabelFrame, PhotoImage, Toplevel, Label)
from pytesseract import image_to_string
from shutil import move
from zipfile import ZipFile
from win32com.client import Dispatch
from time import sleep
from a1ferramentas_a1listdoc import auth_gd
from requests import get
from pandas import DataFrame
import mariadb

try:
    ocr.pytesseract.tesseract_cmd = "P:/APL/SEA/Tesseract-OCR/tesseract.exe" #local onde o exe está
    poppler_path = "P:/APL/SEA/poppler-0.68.0/bin" #
except:
    messagebox.showinfo("Aviso","Não há conexão com o P:\APL\SEA, ou você não tem autorização")

def verify(**kwargs):
    """
    Essa função utiliza processmento de imagem para verificar se há algo do tipo "fail" nas páginas dos arquivos
    """
    
    label = kwargs.get("label")
    lbl = kwargs.get("lbl_p")
 
    dir_FILE = askdirectory() #Pede ao usuário a pasta desejada
    if dir_FILE == "":
        messagebox.showwarning("Aviso!","Selecione alguma pasta válida")
        return
    print(dir_FILE)
    arquivos = listdir(dir_FILE) #Cria lista dos arquivos
    #dir_FILE = 'C:/Users/marcelo.filho/Desktop/MARCELO F. FILHO/DOCS/Documentos_Stefany_Tortato'
    subs_path1 = [dir_FILE+"/"+x for x in arquivos]
    i=0
    while i < len(subs_path1):
        try:
            listdir(subs_path1[i])
            for file in listdir(subs_path1[i]):
                subs_path1.append(subs_path1[i]+"/"+file)
        except:
            pass
        i+=1
    files = [x for x in subs_path1 if ".pdf" in x]
    arqs = []
    arqse = []
        
    for txt in files:
        if "lista_FAIL.txt" in txt:
            messagebox.showinfo("Aviso","Lista de falhas já foi gerada nessa pasta! " + dir_FILE)
            return
    i = 0
    k = 0
    fail = 0
    cert = 0
    for file in files:
        k += 1 #Conta o0 número de PDF´s na pasta
    
    lbl.place(width=190)
    lbl.configure(text="ETAPA ÚNICA VER. FAIL",anchor="center")
    
    for file in files:
        print((files.index(file)+1)/len(files))
        #files2 = listdir(dir_FILE+"/"+file)
        #for file2 in files2:
        if ".pdf" in file:
            file1_pgs = []
            try:
                pages = convert_from_path(file, poppler_path=poppler_path)
                arq = file.replace(".pdf", "")
                c = 0
                for page in pages:
                    msg = ""
                    c+=1
                    fileimg = f"{arq}-p{c}.jpg"
                    file1_pgs.append(fileimg)
                    page.save(fileimg, "JPEG")
                    img = Image.open(fileimg).convert('L') #Para converter imagem em PB
                    img = array(img)
                    img = img[116:1160,163:2169]#Slice
                    msg = ocr.image_to_string(img, lang='eng', config='--psm 6')
                    img2 = Image.open(fileimg).convert('L') #Para converter imagem em PB
                    img2 = array(img2)
                    img2 = img2[2530:2691,3229:4575]
                    msg2 = ocr.image_to_string(img2, lang='eng', config='--psm 6')
                    if ("FAIL" in msg) or ("FAULT" in msg):
                            arqs.append("FAIL -> " + str(arq))
                            fail+=1
                            break
                    elif ("certificado" in msg2) or ("CERTIFICADO" in msg2):
                            arqs.append("CERTIFICADO -> " + str(arq))
                            cert+=1
                            break

            except:
                arqse.append(file)
                next
        i+=1
        label.place(width=int(190*i/k))
        if 100*i/k > 25:
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
        label.update()
        
    label.place(width=190)
    label.configure(text="100%")
    label.update()
    
    txt = open(dir_FILE+"/lista_FAIL.txt", "w") #dir_FILE
    txt.write(f"Documentos que apresentam 'FAIL' no escopo = {fail}\n Documentos que apresentam ou CERTIFICADO: {cert}\n\n")
    for i in range(0,len(arqs),1):
        txt.write(arqs[i]+"\n\n")
        next
    txt.close()
    
    if len(arqse)>0:
        txte = open(dir_FILE+"/lista_ERRO.txt", "w")
        txte.write("Documentos que não puderam ser lidos:\n\n")
        for j in range(0,len(arqs),1):
            txte.write(arqse[j])
        next
        txte.close()
    
    messagebox.showinfo("Aviso","txt com arquivos salvo em: " + dir_FILE)

def verify_cod(**kwargs):
    """
    Essa função inicia a verificação de códigos nos PDFS, a partir da pasta descompactada 
    Aqui o txt do relatório é criado e toda não-conformidade é excrita nele. 
    A pasta é fornecida pelo usuário e as variáveis recebidas como argumentos chave:
        - lbl: Label que indica a etapa na qual a ferramenta está;
        - label: label que cresce a cada iteração, em forma de barra de progresso.
    com a pasta, o destino é criado e enviado como variável global para ser utilizado na etapa 3.
    """
    global txt, nl, destino, cur, con, df
    con = False
    df = DataFrame({}) #Cria o dataframe 
    
    # Conexão a plataforma do maria db
    try:
        conn = mariadb.connect(
            user="root",
            password="lembrei", #Melhor senha, essa é braba
            host="127.0.0.1",
            port=3306,
            database="db_a1_verify")
        con = True
        cur = conn.cursor() #Criando cursor
        #Se conseguiu conectar
    except mariadb.Error as e:
        messagebox.showwarning("Aviso",f"A conexão com o banco de dados falhou devido ao erro: {e}, todas as informações serão registradas em uma planilha Excel")
        
    pasta = askdirectory() #Pede a pasta ao usuário
    if pasta == "": #Se a pasta não foi escolhida, mostra o pop-up
        messagebox.showwarning("Aviso!","Selecione alguma pasta válida")
        return
    ext = ".dwg" #Cria a extensão do documento que deverá ser extraído dos zips
    label = kwargs.get("label") #Extrai o label de progresso do argumento chave
    lbl = kwargs.get("lbl_p") #Extrai o label das etapas do argumento chave
    nl = "\n"
    destino = pasta+"/PDFS/" #Cria a variável global de destino
    
    try: #Tenta criar a pasta de destino onde ficam os pdfs
        mkdir(destino)
    except:
        pass #Se não deu é porque já foi criado
    
    txt = open(destino+"Relatorio_verify2.txt","w") #Cria o txt de relatório na pasta de destino
    txt.write("Relatório da verificação:\n") #Escreve que esse é o relatório de verificação
    
    limpa_pasta(pasta,ext,label = label, lbl_p = lbl) #Chama a função que irá limpar a pasta e fazer triagem
    #Após terminar todos os processos, o pop-up deve ser mostrado
    messagebox.showinfo("Aviso","As Verificações foram Realizadas com Sucesso!")

def consulta_itens():
    
    tipo_item = "30024"
    num_os = "2121"
    campos = f'"Tipo_de_documento":"ISO - Desenho de Isométrico","Numero_da_OS":"{num_os}"' #Cambos dos isométricos por os
    url = "https://greendocs.a1.ind.br/api/v2/items?projeto=30020&idTipoItem="+tipo_item+"&camposPesquisa={"+campos+"}&retornaMetadados=1" 
    r = get(url,auth=auth_gd())
    print(r.text)
    
    list_docs = [(x['Nome_Documento'], x['NumeroRevisao']) for x in r.json()] #Cria lista a partir do objeto json recebido
    list_ok = [] #Cria lista dos arquivos que devem ser processados
    
    for doc in list_docs:
        if doc[1] == '0':
            cur.execute("SELECT (tb_verify_cod_doc,tb_verify_rev,tb_verify_erro) FROM tb_verify")
            validados = cur.fetchall()# Recebe os documentos validados
            
            """
            PRIMEIRO CADASTRO
            verificado = [doc[0],doc[1],"Desconhecida: Verificado antes da v.1.7.0","Provavelmente sem erros","Estimado em 3.5 segundos"]
            cur.execute("INSERT INTO tb_verify (tb_verify_cod_doc,tb_verify_rev,tb_verify_linha,tb_verify_erro,tb_verify_tempo) VALUES (?,?,?,?,?)",verificado)
            """
            
            
def limpa_pasta(pasta,ext,**kwargs):
    """
    Essa função irá limpar a pasta, descompactando os ZIPS e fazendo triagem dos PDFS e DWGS
    recebe como argumento:
        - pasta: é a pasta fornecida pelo usuário na função verify_cod para que a triagem seja realizada
        - ext: indica a extenção dos arquivos que serão extraídos
        - lbl: Label que indica a etapa na qual a ferramenta está;
        - label: label que cresce a cada iteração, em forma de barra de progresso.
    Ao final, essa função chama a dwg_pdf que irá converter os documentos de DWG para PDF, não retorna valores
    """
    global destino, txt, nl
    #Essa função limpa a pasta em questão, retirando os arquivos na extenção fornecida dos zips pasta
    files = listdir(pasta)
    
    dwgs = f'{pasta}/DWGS/' #Cria a pasta onde os dwgs serão alocados e posteriormente convertidos
    
    lbl = kwargs.get("lbl_p")
    label = kwargs.get("label")
    try: #Cria a pasta dos arquivos
        mkdir(dwgs) #Cria a pasta onde ficarão os DWGS
    except:
        pass
    
    if not "." in ext: #Corrige a extenção
        ext = "." + ext
    i = 0 #Cria indice para barra de progresso
    k = len(files) #Pega o número total de arquivos
    #Primeira fase, extração e triagem
    
    lbl.place(width=190)
    lbl.configure(text="ETAPA 1/3 - TRIAGEM/DESCOMP",anchor="center")
        
    for file in files:
        api = "Documentos_API_Integracao" in file #Variável que não permite pegar o zip geral pelo seu tamanho elevado
        zipa = ".zip" in file #Var de controle se o doc é zipado ou não
        exte = ext in file #Booleano que informa se a extenção é um dwg ou não
        pdf = ".pdf" in file #Verifica se o arquivo é um PDF
        if zipa and not(api or exte or pdf): # Pega apenas os zip's excruindo o zip geral
            with ZipFile(pasta+"/"+file) as myzip: # Abre o arquivo como zip
                name_list = myzip.namelist() # Lista os zips dentro do zip
                for name in name_list:
                    if ext in name: #Só extrai se for DWG
                        myzip.extract(name, path=dwgs) #Extrai um por um (Não, não deu certo extrair sé PDF)
        
        elif exte and not (api or zipa): #Se for da extensão solicitada move
            notzip = pasta+"/"+file #Arquivo que não é zip
            try: #Tenta descompactar e mover para pasta dos DWGS
                #Esse replace é dado pois às vezes o greendocs coloca arquivos com zip
                move(notzip.replace(".zip",""),dwgs+file.replace(".zip","")) 
            except: #Senão, insere a exceção no relatório
                #Escreve que esse é o relatório de verificação
                txt.write(f"\nO arquivo {file} não pôde ser movido para {pasta}\n")
        
        elif pdf and not(exte or zipa or api): #Se for um pdf
            try:
                notzip = pasta+"/"+file #Arquivo que não é zip
                move(notzip.replace(".zip",""),destino+file.replace(".zip",""))
            except:
                txt.write(f"\nO arquivo {file} não pôde ser movido para {pasta}\n")
                    
        elif api and not(exte or zipa or pdf):
            next

        i+=1
        label.place(width=int(190*i/k))
        if 100*i/k > 25:
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
        else:
            label.configure(text="",anchor="center")
        label.update()
        
    label.place(width=190)
    label.configure(text="100%")
    label.update()
    
    dwg_pdf(dwgs, label = label, lbl_p = lbl)

def dwg_pdf(dwgs,**kwargs):
    """
    A função objetiva converter DWG para PDF utilizando a API do Draft Sight
    recebe como argumento:
        - dwgs: a pasta onde estão os dwgs
        - lbl: Label que indica a etapa na qual a ferramenta está;
        - label: label que cresce a cada iteração, em forma de barra de progresso.
    Não retorna valores, mas insere os PDFS convertidos na pasta PDFS e deixa os DWGS intactos na pasta DWG
    """
    
    global destino, txt, nl #Variáveis globais de onde é o destino, o txt dpo relatório e nl é a nova linha em str
    
    #Recebe os labels dos argumentos chave
    label = kwargs.get("label")
    lbl = kwargs.get("lbl_p")
    
    #Atualiza o label de status
    lbl.place(width=190)
    lbl.configure(text="ETAPA 2/3 - CONV. DWG --> PDF",anchor="center")  
    
    lbl.update() # Atualiza o label de status
    
    feito = listdir(dwgs.replace("DWGS","PDFS"))
    
    num_docs = 15 #15 documentos abertos por vez
    sleep_time = 10 #tempo de espera entre fechar os documentos e abrir o draftsight denovo
    list_dwgs = listdir(dwgs) #Todos os arquivos da pasta
    dsapp = Dispatch('DraftSight.Application') #Abre o Draft Sight
    dsapp.AbortRunningCommand() # Aborta os comandos que estariam ocorrendo
    dsapp.Visible = False #Deixa invisível a aplicação
    i=0 #índice dos arquivos zerado
    
    for item in feito: #Troca o .pdf por .dwg para comparar as listas
        feito.remove(item)
        feito.append(str(item).replace(".pdf",".dwg"))
        
        
    
    list_final = set(list_dwgs)-set(feito) #Lista dos faltantes
    
    k = len(list_final) #Número de arquivos a processar
    last_file = "" #Último arquivo processado

    for file_name in list_final:#Faz verredura na pasta toda
        file = ospath.join(dwgs, file_name)
        if 'dwg' in file:
            try:
                try:
                    dsdoc = dsapp.OpenDocument2(file, 0, 0)#Default, Default.
                except:
                    txt.write(f"{nl}O arquivo {file_name} não pôde ser convertido para pdf{nl} e deu erro no dispatch")
                    dsapp.CloseDocument(last_file, False)
                    sleep(sleep_time)
                    dsapp = Dispatch('DraftSight.Application')
                    dsapp.Visible = False
                    next
                name = dsdoc.GetSheets()[0].Name  # Model
                dsdoc.GetSheet(name).Activate()
                # alterar todos os textos para o text_type
                settings = dsapp.GetPrintManager()
                settings.SetSheets([name])
                settings.Printer = 'PDF'
                settings.Quality = 2  # Normal 300dpi
                settings.PaperSize = 'ISO_expand_A4_(297.00_x_210.00_MM)'
                settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
                settings.Orientation = 0  # Portrait
                settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
                # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
                settings.scaleToFit = True
                settings.PrintOnCenter = True
                settings.PrintSheetLast = True
                pdf_file = ospath.join(destino, file_name.replace(file[-4:], ".pdf"))
                settings.PrintOut(1, pdf_file)  # N copies.
            except:
                try:
                    dsapp.CloseDocument(last_file, False)
                    sleep(sleep_time)
                    dsapp = Dispatch('DraftSight.Application')
                    dsapp.Visible = False
                except:
                    txt.write(f"{nl}O arquivo {file_name} não pôde ser convertido para pdf{nl}")
                    pass
            
            last_file = file #Atualiza o último arquivo
            
            if not (i % num_docs): # A cada num_docs documentos o draft é fechado e novamente aberto
                try:
                    dsapp.CloseDocument(file, False)
                    sleep(sleep_time)
                    dsapp = Dispatch('DraftSight.Application')
                    dsapp.Visible = False
                except:
                    txt.write(f"{nl}O arquivo {file_name} não pôde ser convertido para pdf{nl}")
                    next
            
        i+=1 #Atualiza a barra de progresso
        label.place(width=int(190*i/k))
        if 100*i/k > 20: #Mostra o texto a partir de 20%
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center") #Calcula percentual
        else: #Se for menor que 20%, não mostra texto
            label.configure(text="",anchor="center")
        
        label.update()
  
    label.place(width=190)
    label.configure(text="100%")
    label.update()
    
    #Indo para a etapa 3
    ver_zeros(destino,**kwargs)
    
def ver_zeros(path,**kwargs):
    global txt, nl
    try:
        mkdir(path+"Reprovados")
    except:
        pass
    
    lbl = kwargs.get("lbl_p")
    label = kwargs.get("label")
    i = 0
    arqs = listdir(path)
    print(arqs)
    lbl.place(width=190)
    lbl.configure(text="ETAPA 3/3 - VERIFICANDO COD",anchor="center")
    k = len(arqs)-2
    feito = []
    #Lista das POUCAS exceções
    lista_ex = ["Valvula","Válvula","Valv","valv","válv","Instrumento","Medidor","Placa","handhebel","Handhebel","Manometro",
                "tomada","manômetro","Manômetro","instrumento","amostrador","Amostrador","placa","klapppe","Klappe","Schieberventil",
                "schieberventil","medidor","Sight","sight","Indicador","indicador","Indicator","indicator","Needlevalve","Alavanca",
                "Pressure"," Air ","TE, ","Sifao","CERLIC","sifão","sifao","Sifão","Temperature","temperature","Sampling,NOVE",
                "Sampling,BTG","Conexão","140BW","conexao","conexão","Conexão","Amostrador,BTG","Purgador,T","Purgador,W","Tomada",
                "Air_valve,FL,","Purgador,FL,","purgador,","Filtro","filtro","Strainer,FL","Strainer,T","strainer","Dreiwegventil",
                "Handratt,GS","handrat","dreiwegventil","Vohuda","Vélyula","Véivula","Vando","Volvo","Vhuda","HandhebeL",
                "Dreiwegventil"]
    #Lista dos possiveis códigos zerados
    lista_z = ["000000000","00000000","0000000","000000","D00000","0D000000","00D00000","0DOD000","0DOOD00","0O00DOO","O00000",
               "OD0000","00000D","D0O0D","OOO0D","DDD0","OD0OD","00O0O","D0D00","00D0D","0OD00","D00OD","00DO0","D00DO","D0D0","O0O00"]
    
    for arq in arqs[::-1]: #Varre toda pasta na ordem inversa
        print(arq)
        if ".pdf" in arq:
            try:
                pages = convert_from_path(path+arq, poppler_path=poppler_path) #Converte pdf para imagem
            except:
                next
                
            arqi = arq.replace(".pdf", "") #Caminho do PDF fonte sem extenção
            pg = 0
            arq_pgs = [] #lista das páginas do arquivo
            done = False #Variável de controle para documentos já movidos
            for page in pages:
                pg+=1 #Incrementa a página
                fileimg = f"{path+arqi}-p{pg}.jpg" #Cria a imagem da página 'c'
                arq_pgs.append(fileimg) #Adiciona página às páginas do arquivo
                page.save(fileimg, "JPEG")
                mv = path+"reprovados/"+arq
                #try: #Tenta ler o texto da imagem
                try:
                    t = text_img(fileimg)
                except:
                    t = "Erro de conversão do texto 000000000"
                    
                for linha in t.split("\n"): #Varre as linhas da legenda
                    for zero in lista_z:
                        if zero in linha: #Se encontrou zeros na linha em qualquer um dos casos mapeados na lista Z
                            #Verifica uma série de condições na linha, para então reprovar
                            for word in lista_ex: #Para cada palavra na lista de exceções
                                if not(word in linha): #Se não houver uma das palavras permitidas na mesma linha do zero
                                    txt.write(f"{nl}O documento: {arq} apresentou código equivocado na linha: {linha}")
                                    try:
                                        move(path+arq,mv) #Move o arquivo para a pasta dos reprovados
                                    except:
                                        txt.write(f"{nl}Não foi possível mover o documento acima.")
                                    
                                    done = True #Foi feito
                                    break #Quebra o loop das palavras
                    if done: #Quebra o loop das linhas
                        break
                if done: #Se o arquivo foi movido, então quebra o loop das páginas
                    break
            feito.append(arq)
            if done: #Se o arquivo foi movido, então vai para o próximo arquivo
                next 
            
            i+=1
            print(round(100*i/k,2))
            label.place(width=int(190*i/k))
            if 100*i/k > 25:
                label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
            else:
                label.configure(text="",anchor="center")
            label.update()
    
    
    txt.close()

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

def a1_verify(exe_path):  
    frame1 = Toplevel() 
    frame1.resizable(False,False)
    frame1.title("A1_Verify, Olá")
    frame1.focus_set()
    frame1.grab_set()
    frame1.iconbitmap(exe_path + "icons/A1Ferramentas.ico")
    w = 210 # Largura da tela da interface
    h = 135 # Altura da tela da interface
    bg = Canvas(frame1, bg="white", width=w, height=h)
    # Altura e largura da tela em que o programa está rodando
    ws = frame1.winfo_screenwidth() # largura da tela
    hs = frame1.winfo_screenheight() # altura da tela
    # Calcula o centro da tela
    x = (ws/2) - (w/2)
    y = (hs/2) - (h/2)
    # Posiciona o centro da interface no centro da tela
    frame1.geometry('%dx%d+%d+%d' % (w, h, x, y))
    lf0 = LabelFrame(frame1, text="")
    lf0.place(width=w,height=h,x=0,y=0)
    
    Ver_Fail = PhotoImage(file = exe_path + "icons/btnVerFail.png") #Carrega o botão de gerar LD da pasta icons  
    Ver_Cod = PhotoImage(file = exe_path + "icons/btnVerCod.png") #Carrega o botão de gerar LD da pasta icons  
    
    l0 = Label(frame1,text="Barra de progresso:",anchor="nw")
    l0.place(width=160, height=20, x=10, y=85)      
    
    l2 = Label(frame1,bg="#c8c8c8",anchor="nw")
    l2.place(width=190, height=15, x=10, y=110)
    
    l1 = Label(frame1,bg="#f58c32",anchor="nw")
    l1.place(width=190, height=15, x=10, y=110)  
    l1.update()

    b0 = Button(frame1)
    b0.config(image=Ver_Fail, command=lambda: verify(label = l1, lbl_p = l0), width="80", height="60", bd=0)
    b0.place(x=20,y=20) 
    
    b0 = Button(frame1)
    b0.config(image=Ver_Cod, command=lambda: verify_cod(label = l1, lbl_p = l0), width="80", height="60", bd=0)
    b0.place(x=110,y=20)
    
    bg.pack()
    frame1.mainloop()

