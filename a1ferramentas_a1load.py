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
    Documento Externo                    30029
    Documentos de Sub Contratada         30036
    GRE - GR Envio                       30027
    GRR - GR Recebimento                 30035
    LD Documento de Projeto              30030
    LD Documento SubContratada           30037
    LD Documento Externo                 30034
    OS                                   30032
    WESTROCK                             30083
    
    https://greendocs.docs.apiary.io/#reference/itens/atualizar-item/get-api/v2/items
    
Esse código tem o intuito de realizar o download de N arquivos pertencentes a um arquivo .XLSX
Dos documentos da qualidade SGQ do greendocs da A1.

login: ia@a1.ind.br
senha: A1engenharia*
"""

#Importando as bibliotecas e funções 
import xlrd# Permite carregar excel
import os
import webbrowser
from tkinter import messagebox
from tkinter.filedialog import askopenfilename, askdirectory #Importa módulo para o usuário escolher o arquivo que deseja realizar donwload
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
from requests import get #Importa a biblioteca para API´s
#from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from zipfile import ZipFile
from a1ferramentas_a1listdoc import auth_gd
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs

# Libera acesso apenas aos usuários especificados abaixo, futuramente pode-se consultador no banco de dados que pode ter acesso
def Autoriza(): 
    global path
    path = ""
    path = "C:/Users/"+GetUser()+"/Downloads/A1_LOAD_"+GetUser().replace(".","_")+"/"
    users = open(r"P:\APL\SEA\A1Ferramentas\load.txt")
    usuarios = users.read()
    if GetUser() in usuarios:
        try:
            os.mkdir(path)
        except:
            messagebox.showinfo("Aviso","SELECIONE A PASTA ONDE OS DOWNLOADS SERÃO REALIZADOS")
            path = askdirectory()
            try:
                os.mkdir(path)
            except:
                pass
        return True
    elif "luiz" in GetUser():
        try:
            os.mkdir(path)
        except:
            messagebox.showinfo("Aviso","SELECIONE A PASTA ONDE OS DOWNLOADS SERÃO REALIZADOS")
            path = askdirectory()
            os.mkdir(path)
            pass
        return True
    else:
        return False
    
# Essa função lê a planilha de excel e varre linha a linha para fazer download
def ler(): 
    global NDown, path
    try:
        FILE = "P:/PRJ/OS/CC 060-314 Padrões_de_Suporte_de_Tubulação/05_Mecanica/01_CADERNO DE SUPORTE PADRÃO/DC POR SUPORTE.xlsx" #askopenfilename() 
    except:
        FILE = askopenfilename("Selecione a Planilha DC POR SUPORTE.xlsx") #Pede ao usuário o arquivo desejado
        if not("DC" in FILE) or not(".xlsx" in FILE):    
            messagebox.showerror("ERRO FATAL!","A planilha padrão não se encontra no caminho: " + FILE + "Selecione a planilha")
            exit
    if Autoriza() == True:
        
        NDown = []
        #path = "C:/Users/"+GetUser()+"/Downloads/A1_LOAD_"+GetUser().replace(".","_")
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
                if nomef == "m":
                    break
                if Ok:
                    dw = download(nome,Ok,path)
                    if dw == nome:
                        Ok = download(nomef,Ok,path) #Realiza o download do item da vez
                    #Ok = download(nome,Ok,path) #Realiza o download do item da vez
                else:
                    NDown.append(Ok)
        for i in range(DCs.nrows): #Esse for varre por linha a planilha selecionada
            if(i>10 and i<=DCs.nrows):
                DC = DCs.cell(rowx=i, colx=1).value #Pega apenas dados da primeira coluna
                if(DC.__len__()==5 or DC.__len__()==6): #Verifica se a célula não está vazia, contemplando DCXXX e DCEXXX
                    nomeDc = formatarDC(DC,i) #Formata o nome inserido pelo usuário no excel para o formato padrão do Greendocs
                    if Ok:
                        Ok = download(nomeDc,Ok,path) #Realiza o download do item da vez
                    else:
                        NDown.append(Ok)
        #if Ok == True:
        messagebox.showinfo("Aviso", "Download realizado com Sucesso! Na pasta: " + path)#"P:/TRANSF/A1_LOAD_"+GetUser().replace(".","_")+"/")
        gerar_book(path)
    else:
        messagebox.showinfo("Aviso", "O seu usuário: "+ GetUser() +" não tem permissão para usar esse recurso no momento, entre em contato com o SEA")
    print(NDown)
    if NDown:
        try:
            salva_txt(path, NDown)
        except:
            salva_txt(path, NDown)
            
def salva_txt(dir_F, arqs): #Essa função salva em um TXT um vetor 
    txt = open(dir_F+"/Lista_Formato.txt", "w")
    txt.write("Documentos que não apresentam nome formatado ou não estão disponíveis para download:\n\n")
    for i in range(0,len(arqs),1):
        txt.write(arqs[i]+"\n\n")
        next
    txt.close()

def formatar(sup,n):

    strIni = str(sup)
    if(strIni.__len__()==6):
        strFim = "A1-002-"+strIni[0:3]+"-"+strIni[3:] #Converte ao padrão do Greendocs autoMÁGICAmente
        return strFim
    elif(strIni.__len__()==0):
        return False
    if(strIni.__len__()==5):
        if "TE" in strIni:
            strFim = "A1-002-S"+strIni[0:2]+"-"+strIni[2:] #Converte ao padrão do Greendocs autoMÁGICAmente
        else:
            strFim = "A1-002-"+strIni[0:3]+"-"+strIni[3:]
    else:
        messagebox.showinfo("Aviso", "Erro no formato do suporte localizado na linha "+str(n+1)+" do Excel")
        return "m"

def formatarDC(sup,n):

    strIni = str(sup)
    if(strIni.__len__()==5):
        if "TE" in strIni:
            strFim = "A1-002-S"+strIni[0:2]+"-"+strIni[2:] #Converte ao padrão do Greendocs autoMÁGICAmente
        else:
            strFim = "A1-002-L"+strIni[0:2]+"-"+strIni[2:] #Converte ao padrão do Greendocs autoMÁGICAmente
        return strFim
    elif(strIni.__len__()==5):
        strFim = "A1-002-L"+strIni[0:3]+"-"+strIni[3:] #Converte ao padrão do Greendocs autoMÁGICAmente
        return strFim
    elif(strIni.__len__()==0):
        return False
    elif(strIni.__len__()==6): #No caso dos TEs, eles são cadastrados com o próprio nome
        return strIni
    else:
        return messagebox.showinfo("Aviso", "Erro no formato do suporte localizado na linha "+str(n+1)+" do Excel")

def download(Nome,V,path):
    global nao_disp
    nao_disp = []
    if V:
        url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento="+str(Nome)+"&TipoItem=30047"
        auth_mar = HTTPBasicAuth("marcelo.filho@a1.ind.br","MA24_lu08")
        req = get(url,auth=auth_mar)
        print(req.status_code)
        try:
            chrome_path="C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe"
            #webbrowser.register('chrome', None,webbrowser.BackgroundBrowser(chrome_path))
            #webbrowser.get('chrome').open_new_tab(url)
        except Exception as ex:
            messagebox.showerror("Erro Faltal","Provavelmente você não tem o google chrome instalado, erro = " + str(ex))
            exit
        if req.status_code == 200 or req.status_code == 204:
            url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={Nome}&TipoItem=30047'
            request1 = get(url, auth=auth_mar)#auth_gd())
            arq = path+"/"+request1.json()['Arquivos'][0]['Nome_Arquivo']
            if (".pdf" in arq) or (".xls" in arq) or (".doc" in arq):
                with open(arq, 'wb') as f:
                    f.write(req.content)
                print("Nome do arquivo: " + str(arq))
                return True
            else:
                arq = path+"/"+str(Nome)+".pdf"#request1.json()['Arquivos'][1]['Nome_Arquivo']
                with open(arq, 'wb') as f:
                    f.write(req.content)
                print("Nome do arquivo: " + str(arq))
                return True
        else:
            print("Errado Code: " + Nome)
            nao_disp.append(Nome)
            return Nome
    else:
        print("Errado: " + Nome)
        return Nome

def gerar_book(down):
    
    files = os.listdir(down)
    try:
        os.mkdir(down+"/A1_LOAD_"+GetUser().replace(".","_")+"/")
    except:
        pass
    
    while True:
        
        if messagebox.askyesno("Aviso","Você tem certeza que todas as pastas zipadas na pasta escolhida são arquivos para o BOOK?"):
            for file in files:
                if ".zip" in file:
                    
                    with ZipFile(down+"/"+file) as myzip:
                        name_list = myzip.namelist()
                        for name in name_list:
                            myzip.extract(name, path=down+"/A1_LOAD_"+GetUser().replace(".","_")+"/")
            
            arqs = os.listdir(down+"/A1_LOAD_"+GetUser().replace(".","_")+"/")
            
            for arq in arqs:
                if ".pdf" not in arq:
                    try:
                        os.remove(down+"/A1_LOAD_"+GetUser().replace(".","_")+"/"+arq)
                    except Exception as Ex:
                        print(Ex)
            break
        else:
            next
    messagebox.showinfo("Aviso","Todas as pastas foram descompactadas em: " + down + " com sucesso!")
    return True

#A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    eMail = user[9:-8]     #+"@a1.ind.br" #Caso o e-mail seja requerido
    return eMail
