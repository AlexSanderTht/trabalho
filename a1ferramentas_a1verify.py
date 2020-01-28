# -*- coding: utf-8 -*-
"""
Created on Fri Jan 17 08:07:50 2020

@author: marcelo.filho
"""

import pytesseract as ocr
from PIL import Image
from numpy import array
from pdf2image import convert_from_path
from os import getcwd, listdir 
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
    files = listdir(dir_FILE) #Lista todos os documentos da pasta
    arqs = []
    arqse = []
        
    for txt in files:
        if "lista_FAIL.txt" in txt:
            messagebox.showinfo("Aviso","Lista de falhas já foi gerada nessa pasta! " + dir_FILE)
            return
    i = 0
    k = 0
    for file in files:
        if ".pdf" in file:
                k += 1 #Conta o0 número de PDF´s na pasta
    for file in files:
        if ".pdf" in file:
                file1_pgs = []
                try:
                    pages = convert_from_path(dir_FILE+"/"+file, poppler_path=poppler_path)
                    arq = file.replace(".pdf", "")
                    c = 0
                    for page in pages:
                        msg = ""
                        c+=1
                        fileimg = f"{arq}-p{c}.jpg"
                        file1_pgs.append(fileimg)
                        page.save(dir_FILE+"/"+fileimg, "JPEG")
                        img = Image.open(dir_FILE+"/"+fileimg).convert('L') #Para converter imagem em PB
                        img = array(img)
                        img = img[116:1160,163:2169]#Slice
                        msg = ocr.image_to_string(dir_FILE+"/"+fileimg, lang='eng', config='--psm 6')
                        
                        if ("FAIL" in msg) or ("FAULT" in msg):
                                arqs.append(file)
                                break
                except:
                    arqse.append(file)
                    next

        label = kwargs.get("label")
        label.place(width=int(190*i/k))
        if 100*i/k > 25:
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
        label.update()
        i+=1
    
    label.place(width=160)
    label.configure(text="100%")
    label.update()
    
    txt = open(dir_FILE+"/lista_FAIL.txt", "w")
    txt.write("Documentos que apresentam 'FAIL' no escopo:\n\n")
    for i in range(0,len(arqs),1):
        txt.write(arqs[i]+"\n\n")
        next
    txt.close()
    
    if arqse:
        txte = open(dir_FILE+"/lista_ERRO.txt", "w")
        txte.write("Documentos que não puderam ser lidos:\n\n")
        for j in range(0,len(arqs),1):
            txte.write(arqse[i])
        next
        txte.close()
    
    messagebox.showinfo("Aviso","txt com arquivos salvo em: " + dir_FILE)
    
def a1_verify():
    frame1 = Toplevel() 
    frame1.resizable(False,False)
    frame1.title("A1_Verify, Olá")
    frame1.focus_set()
    frame1.grab_set()
    frame1.iconbitmap(getcwd()+"/icons/A1Ferramentas.ico")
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
    
    VerFail = PhotoImage(file = getcwd()+"/icons/btnVerFail.png") #Carrega o botão de gerar LD da pasta icons  
    
    l2 = Label(frame1, bg="#c8c8c8", anchor="center")
    l2.place(width=160, height=20, x=10, y=85)
    
    l0 = Label(frame1,text="Barra de progresso:",anchor="nw")
    l0.place(width=160, height=20, x=10, y=85)       
        
    l1 = Label(frame1,bg="#f58c32",anchor="nw")
    l1.place(width=1, height=15, x=10, y=110)  
    l1.update()

    b0 = Button(frame1)
    b0.config(image=VerFail, command=lambda: verify(label = l1), width="150", height="60", bd=0)
    b0.place(x=30,y=20) 
    
    bg.pack()
    frame1.mainloop()

