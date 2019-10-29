# -*- coding: utf-8 -*-
"""
Created on Tue Oct 22 12:05:27 2019
@author: marcelo.filho
ID dos itens do SGQ:
    AC - AÇÃO CORRETIVA = 30049
    DQ - DOCUMENTO QUALIDADE = 30047
    NO - NORMAS = 30050
    RNC - REGISTRO DE NÃO CONFORMIDADE = 30048
Esse código tem o intuito de realizar o download de N arquivos pertencentes a um arquivo .XLSX
Dos documentos da qualidade SGQ do greendocs da A1.
"""
#Importando as bibliotecas e funções 
import webbrowser #Permite conexão com o Greendocs
from os import getcwd # Pega o canhinho no qual o programa está rodando
import xlrd# Permite carregar excel
from tkinter import messagebox, Tk, Canvas, Button, Label, LabelFrame, Checkbutton, IntVar
from tkinter.filedialog import askopenfilename #Importa módulo para o usuário escolher o arquivo que deseja realizar donwload

# Essa função lê a planilha de excel e varre linha a linha para fazer download
def ler(Moz,Chr,Edge): 
    Ok = False
    #Moz = check1.get()
    #Chr = check2.get()
    #Edge = check3.get()
    if (Moz or Chr or Edge) and not(Moz and Chr or Chr and Edge or Edge and Moz):
        FILE = askopenfilename() #Pede ao usuário o arquivo desejado
        book = xlrd.open_workbook(FILE) #lê arquivo com nome "lista"
        nomes = book.sheet_by_index(-1) #Encontra a primeira planilha
        Ok = True
        
        try:
            DCs = book.sheet_by_index(4)
        except:
             DCs = book.sheet_by_index(-1)
        
        for i in range(nomes.nrows): #Esse for varre por linha a planilha selecionada
            if(i>1 and i<=nomes.nrows):
                nome = nomes.cell(rowx=i, colx=0).value #Pega apenas dados da primeira coluna
                nomef = formatar(nome,i) #Formata o nome inserido pelo usuário no excel para o formato padrão do Greendocs
                if Ok:
                    Ok = download(nomef,Ok,Moz,Chr,Edge) #Realiza o download do item da vez
                    Ok = download(nome,Ok,Moz,Chr,Edge) #Realiza o download do item da vez
        
        for i in range(DCs.nrows): #Esse for varre por linha a planilha selecionada
            if(i>10 and i<=DCs.nrows):
                DC = DCs.cell(rowx=i, colx=1).value #Pega apenas dados da primeira coluna
                if(DC.__len__()==5 or DC.__len__()==6): #Verifica se a célula não está vazia, contemplando DCXXX e DCEXXX
                    nomeDc = formatarDC(DC,i) #Formata o nome inserido pelo usuário no excel para o formato padrão do Greendocs
                    if Ok:
                        Ok = download(nomeDc,Ok,Moz,Chr,Edge) #Realiza o download do item da vez
                    
    elif Moz and Chr or Chr and Edge or Edge and Moz: #Verifica se há caixas selecionadas simultâneamente
        messagebox.showinfo("Aviso", "Selecione apenas um navegador")
    else:
        messagebox.showinfo("Aviso", "Selecione um Navegador")
        
    if Ok:
        messagebox.showinfo("Aviso", "Download realizado com Sucesso! (Salvo em C:\Downloads)")
    
def formatar(sup,n):

    strIni = str(sup)
    if(strIni.__len__()==6):
        strFim = "A1-002-"+strIni[0:3]+"-"+strIni[3:] #Converte ao padrão do Greendocs autoMÁGICAmente
        return strFim
    elif(strIni.__len__()==0):
        return False
    else:
        return messagebox.showinfo("Aviso", "Erro no formato do suporte localizado na linha "+str(n+1)+" do Excel")

def formatarDC(sup,n):

    strIni = str(sup)
    if(strIni.__len__()==5):
        strFim = "A1-002-L"+strIni[0:2]+"-"+strIni[2:] #Converte ao padrão do Greendocs autoMÁGICAmente
        return strFim
    elif(strIni.__len__()==5):
        strFim = "A1-002-L"+strIni[0:3]+"-"+strIni[3:] #Converte ao padrão do Greendocs autoMÁGICAmente
        return strFim
    elif(strIni.__len__()==0):
        return False
    else:
        return messagebox.showinfo("Aviso", "Erro no formato do suporte localizado na linha "+str(n+1)+" do Excel")

# A função Download envia o Url da vez ao chrome, por meio do qual os arquivos são baixados
# Nome = Nome convertido do suporte o Detalhe construtuvo (DC)
# V = Variável de controle para 
def download(Nome,V,Moz,Chr,Edge):
    
    #Moz = check1.get()
    #Chr = check2.get()
    #Edge = check3.get()
    
    if Moz: 
        try:
            MozDir= 'C:/Program Files/Mozilla Firefox/Firefox.exe %s' #Diretório padrão do Mozilla
            Url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+str(Nome)+"&TipoItem=30047"+"&Authorization"
            webbrowser.get(MozDir).open(Url) #Abre a API do greendocs e realiza o download no MozillaFirefox
        except:
            messagebox.showinfo("Aviso", "O Mozilla Firefox não está instalado ou não está no caminho padrão!")
            Chr = True
            return False
    elif Chr:
        try:
            chromeDir= 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe %s' #Diretório padrão do chrome
            Url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+str(Nome)+"&TipoItem=30047"+"&Authorization"
            webbrowser.get(chromeDir).open(Url) #Abre a API do greendocs e realiza o download no Chrome
        except:
            messagebox.showinfo("Aviso", "O Chrome não está instalado ou não está no caminho padrão!")
            Edge = True
            return False
    elif Edge:
        try: 
            EdgeDir = 'C:/Windows/SystemApps/Microsoft.MicrosoftEdge_8wekyb3d8bbwe/MicrosoftEdge.exe'
            Url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+str(Nome)+"&TipoItem=30047"+"&Authorization"
            webbrowser.get(EdgeDir).open(Url)  #Abre a API do greendocs e realiza o download no Explorer
        except:
            messagebox.showinfo("Aviso", "O Explorer não está instalado ou não está no caminho padrão!")
            return False
    else:
        messagebox.showinfo("Aviso", "Selecione um Navegador")
    return True
