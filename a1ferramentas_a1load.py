# -*- coding: utf-8 -*-
"""
Created on Tue Oct 22 12:05:27 2019
@author: marcelo.filho
ID dos itens do SGQ:
    AC - AÇÃO CORRETIVA                  30049
    DQ - DOCUMENTO QUALIDADE             30047
    NO - NORMAS                          30050
    RNC - REGISTRO DE NÃO CONFORMIDADE   30048
    Documento de Projeto                 30024
    Documento Externo                    0029
    Documentos de Sub Contratada         30036
    GRE - GR Envio                       30027
    GRR - GR Recebimento                 30035
    LD Documento de Projeto              30030
    LD Documento SubContratada           30037
    LD Documento Externo                 30034
    OS                                   30032
    WESTROCK -----> 30083
    
    https://greendocs.docs.apiary.io/#reference/itens/atualizar-item/get-api/v2/items
    
Esse código tem o intuito de realizar o download de N arquivos pertencentes a um arquivo .XLSX
Dos documentos da qualidade SGQ do greendocs da A1.

login: ia@a1.ind.br
senha: A1engenharia*

"""
#Importando as bibliotecas e funções 
import webbrowser #Permite conexão com o Greendocs
import xlrd# Permite carregar excel
from tkinter import messagebox
from tkinter.filedialog import askopenfilename #Importa módulo para o usuário escolher o arquivo que deseja realizar donwload
from win32com.shell import shell, shellcon #Para verificar o nome do usuário

# Libera acesso apenas aos usuários especificados abaixo, futuramente pode-se consultador no banco de dados que pode ter acesso
def Autoriza(): 
    if ("marcelo.filho" or "silmara.pierdona" or "gabriel.seabra" or "luiz.assis" or "rudnei.paim" or "criziane.lima" or "samuel.carara" or "murilo.andreatto" or "mayron.ferreira" or 
        "joel.hoffman" or "rafael.silva" or "gelson.bieber" or "ronaldo.leite" or "orlando.junior") == GetUser():
        return True
    else:
        return False
    
# Essa função lê a planilha de excel e varre linha a linha para fazer download
def ler(Moz,Chr,Edge): 
    Ok = False
    if Autoriza() == True:
        if (Moz or Chr or Edge) and not(Moz and Chr or Chr and Edge or Edge and Moz):
            FILE = askopenfilename() #Pede ao usuário o arquivo desejado
            book = xlrd.open_workbook(FILE) #abre a workbook que contém o arquivo
            nomes = book.sheet_by_index(-1) #Encontra a primeira planilha
            Ok = True
            
            try:
                DCs = book.sheet_by_index(4)
            except:
                messagebox.showinfo("Aviso", "O arquivo não está no padrão do setor de Suportação!")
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
            if Ok:
                messagebox.showinfo("Aviso", "Download realizado com Sucesso!")
        elif (Moz and Chr) or (Chr and Edge) or (Edge and Moz): #Verifica se há caixas selecionadas simultâneamente
            messagebox.showinfo("Aviso", "Selecione apenas um navegador")
        else:
            messagebox.showinfo("Aviso", "Selecione um Navegador")
    else:
        messagebox.showinfo("Aviso", "Você não tem permissão para usar esse recurso, entre em contato com o SEA")
        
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

def download(Nome,V,Moz,Chr,Edge):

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
            #EdgeDir = 'C:/Windows/SystemApps/Microsoft.MicrosoftEdge_8wekyb3d8bbwe/MicrosoftEdge.exe'
            Url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+str(Nome)+"&TipoItem=30047"+"&Authorization"
            webbrowser.BaseBrowser.open(Url)  #Abre a API do greendocs e realiza o download no Explorer
        except:
            messagebox.showinfo("Aviso", "O Explorer não está instalado ou não está no caminho padrão!")
            return False
    else:
        try: 
            Url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+str(Nome)+"&TipoItem=30047"+"&Authorization"
            webbrowser.WindowsDefault.open(Url)  #Abre a API do greendocs e realiza o download no Explorer
        except:
            messagebox.showinfo("Aviso", "O Explorer não está instalado ou não está no caminho padrão!")
            return False
        
        messagebox.showinfo("Aviso", "Selecione um Navegador")
    return True

#A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    eMail = user[9:-8]     #+"@a1.ind.br" #Caso o e-mail seja requerido
    return eMail

'''
https://greendocs.a1.ind.br/api/v2/items?ID_Documento=365937&TipoItem=30047&LoginUsuario=marcelo.filho@a1.ind.br
https://greendocs.a1.ind.br/api/v2/items?ID_Documento=365937&TipoItem=30047&authorization
https://greendocs.a1.ind.br/api/v2/items?NomeDocumento=GPC-2017-160-C-CZZ-0001&TipoItem=30047&LoginUsuario=marcelo.filho@a1.ind.br
'''
