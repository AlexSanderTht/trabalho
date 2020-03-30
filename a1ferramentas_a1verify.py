# -*- coding: utf-8 -*-
"""
Created on Fri Jan 17 08:07:50 2020

@author: marcelo.filho
"""

import pytesseract as ocr
from PIL import Image
from numpy import array
from pdf2image import convert_from_path
from os import listdir 
from tkinter.filedialog import askdirectory
from tkinter import (Canvas, Button, messagebox, LabelFrame, PhotoImage, Toplevel, Label)

try:
    ocr.pytesseract.tesseract_cmd = "P:/APL/SEA/Tesseract-OCR/tesseract.exe" #local onde o exe está
    poppler_path = "P:/APL/SEA/poppler-0.68.0/bin" #
except:
    messagebox.showinfo("Aviso",f"Não há conexão com o P:\APL\SEA, ou você não tem autorização")


def verify(**kwargs):
    """
    Essa função utiliza processmento de imagem para verificar se há algo do tipo "fail" nas páginas dos arquivos
    """
    dir_FILE = askdirectory() #Pede ao usuário o arquivo desejado
    
    #dir_FILE = 'C:/Users/marcelo.filho/Desktop/MARCELO F. FILHO/DOCS/Documentos_Stefany_Tortato'
    subs_path1 = [dir_FILE+"/"+x for x in listdir(dir_FILE)]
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
    #files = listdir(dir_FILE) #Lista todos os documentos da pasta
    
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
        label = kwargs.get("label")
        label.place(width=int(190*i/k))
        if 100*i/k > 25:
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
        label.update()
        
    label.place(width=190)
    label.configure(text="100%")
    label.update()
    
    txt = open(dir_FILE+"/lista_FAIL.txt", "w") #dir_FILE
    txt.write("Documentos que apresentam 'FAIL' no escopo = "+ fail +"\n Documentos que apresentam ou CERTIFICADO: "+cert+"\n\n")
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
    
    VerFail = PhotoImage(file = exe_path + "icons/btnVerFail.png") #Carrega o botão de gerar LD da pasta icons  
    
    l0 = Label(frame1,text="Barra de progresso:",anchor="nw")
    l0.place(width=160, height=20, x=10, y=85)       
    
    l2 = Label(frame1,bg="#c8c8c8",anchor="nw")
    l2.place(width=190, height=15, x=10, y=110)  
    
    l1 = Label(frame1,bg="#f58c32",anchor="nw")
    l1.place(width=190, height=15, x=10, y=110)  
    l1.update()

    b0 = Button(frame1)
    b0.config(image=VerFail, command=lambda: verify(label = l1), width="150", height="60", bd=0)
    b0.place(x=30,y=20) 
    
    bg.pack()
    frame1.mainloop()

