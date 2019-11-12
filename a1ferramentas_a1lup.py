# -*- coding: utf-8 -*-
"""
Created on Mon Nov 11 11:58:14 2019

@author: marcelo.filho
"""
import webbrowser #Permite conexão com o Greendocs
import requests #Adiciona os métodos get e POST possibilitando download e upload de dados
from tkinter import messagebox #Importa a biblioteca que libera o uso de messageboxes para o usuário
from tkinter.filedialog import askdirectory #Importa módulo para o usuário escolher o arquivo que deseja realizar donwload
from os import listdir #Lista os diretórios de uma pasta que fora selecionada
from win32com.shell import shell, shellcon

#A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    eMail = user[9:-8]+"@a1.ind.br"
    return eMail
    
#Essa função pede ao usuário uma pasta com arquivos necessários para realizar um upload
def ArquivosUp():
    d = askdirectory() #Pergunta ao usuário a pasta na qual os arquivos que se deseja fazer upload estão e armazena em 'd' o diretório em forma de tupple
    diretorio = listdir(d) #Lista os nomes dos arquivos no diretório escolhido
    print(diretorio)
    for file in diretorio:
        print(file)
        if ".pdf" or ".dwg" or ".doc" or ".docx" or ".xlsx" or ".zip" or ".7z" in file:
            Upload(d+"/"+file,file)
            Up =+1
        else:
            cont=+1
    if Up>0:
        messagebox.showinfo("Aviso", "Upload de " + str(Up) + " Arquivos Finalizado!")
    else: 
        messagebox.showinfo("Aviso", "Nenhum Upload realizado, foram encontrados " + str(cont) + " Arquivos com formato inválido")

#Por meio dessa função, o upload é realizado
def Upload(Arquivo,File):
    url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+str(File[0:-4])+"&TipoItem=30047"+"&Authorization"
    myInput = {'email':GetUser()}
    x = requests.post(url, data = myInput)
    webbrowser.open("https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+"A1-002-SGL-505"+"&TipoItem=30047"+"&Authorization")

ArquivosUp()