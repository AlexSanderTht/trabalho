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
from tkinter import messagebox
from tkinter.filedialog import askopenfilename, askdirectory
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
from requests import get #Importa a biblioteca para API´s
from zipfile import ZipFile
from a1ferramentas_a1listdoc import auth_gd
from PyPDF2 import PdfFileWriter, PdfFileReader
import shutil

def merge():
    #Função brabíssima que mescla os PDFs, gerando o book
    global book_path
    if not(book_path): #Se o cidadão n declarou o caminho antes porque não leu
        quest = "Você deseja apenas mesclar os PDFs já baixados? (não será feito download) Então selecione a pasta com todos"
        messagebox.askquestion("Aviso",quest)
        book_path = askdirectory() #Pede ao usuário o caminho dos arquivos do book
    book = PdfFileWriter() #Cria variável do book
    messagebox.showinfo("Aviso","Selecione o PDF da capa") 
    capa = askopenfilename() #Pede ao usuário o arquivo da capa do book
    if not ".pdf" in capa: # Se não tiver a extensão .pdf na capa, dá erro e o programa retorna ao menu
        messagebox.showerror("Erro","Selecione um arquivo pdf!")
        return
    pdfs = os.listdir(book_path) # Caminho dos pdfs
    capas = PdfFileReader(capa) # Folhas da capa 
    for page in range(capas.getNumPages()): # Coloca a capa no book
        book.addPage(capas.getPage(page))
    
    for pdf in pdfs: # Varre pdf por pdf e insere no book
        pdf_reader = PdfFileReader(book_path+pdf)
        for page in range(pdf_reader.getNumPages()): #Varre as páginas do pdf em questão
            book.addPage(pdf_reader.getPage(page))
    
    with open(book_path+"book_sup.pdf", 'wb') as fh: # Cria o book na pasta
        book.write(fh)
        
    messagebox.showinfo("Aviso","Book Gerado!") 
#from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs

# Libera acesso apenas aos usuários especificados abaixo, futuramente pode-se consultador no banco de dados que pode ter acesso
def Autoriza(): 
    #Função que verifica se o nome do usuário na máquina e autoriza ou não o uso do software
    global path, book_path
    users = open(r"P:\APL\SEA\A1Ferramentas\load.txt")
    usuarios = users.read() #Lê o txt e verifica 
    if GetUser() in usuarios: #Se o usuário está na lista de usuários
        
        return True
    else: #Se não for autorizado, retorna falso e já era
        return False
    
# Essa função lê a planilha de excel e varre linha a linha para fazer download
def ler(): 
    global NDown, path
    try:
        FILE = "P:/PRJ/OS/CC 060-314 Padrões_de_Suporte_de_Tubulação/05_Mecanica/01_CADERNO DE SUPORTE PADRÃO/DC POR SUPORTE.xlsx"
        book = xlrd.open_workbook(FILE) #abre a workbook que contém o arquivo
    except:
        FILE = askopenfilename("Selecione a Planilha DC POR SUPORTE.xlsx") #Pede ao usuário o arquivo desejado
        if not("DC" in FILE) or not(".xlsx" in FILE):    
            messagebox.showerror("ERRO FATAL!","A planilha padrão não se encontra no caminho: " + FILE + "Selecione a planilha")
            exit

    messagebox.showinfo("Aviso","SELECIONE A PASTA ONDE OS DOWNLOADS SERÃO REALIZADOS") 
    path = askdirectory() #Pede a pasta ao usuário
    loads = "/A1_LOAD_"+GetUser().replace(".","_")+"/" # Cria o caminho dos downloads
    book_path = path+loads #Cria o caminho do book
    try: #Tenta criar o diretório
        os.mkdir(book_path)
    except:
        pass

    NDown = [] # Cria lista dos suportes não baixados
    book = xlrd.open_workbook(FILE) #abre a workbook que contém o arquivo
    nomes = book.sheet_by_index(-1) #Encontra a primeira planilha
    Ok = True #Cria variável de controle sobre o sucesso de download ou n
    tipo_item = 30047
    try:
        DCs = book.sheet_by_index(4) #Tenta abrir a plan 4 
    except:
        messagebox.showinfo("Aviso", "O arquivo não está no padrão do setor de Suportação!")
        DCs = book.sheet_by_index(-1) #Seleciona a última planilha
        
    for i in range(nomes.nrows): #Esse for varre por linha a planilha selecionada
        if(i>1 and i<=nomes.nrows): #Enquanto i estiver entre a linha 2 e a última o ciclo continua
            
            nome = nomes.cell(rowx=i, colx=0).value #Pega apenas dados da primeira coluna
            nomef = formatar(nome,i) #Formata o nome inserido pelo usuário no excel para o formato padrão do Greendocs
            print(nomef)
            if nomef == "m" or nome == "": # Se o formato estiver uma M, ele interrompee segue ao próximo
                next
            
            dw = download(nome,path,tipo_item)
            if dw == nome: #Se o nome foi retornado no download, irá tentar com o nome formatado
                Ok = download(nomef,path,tipo_item) #Realiza o download do item da vez
                #Ok = download(nome,Ok,path) #Realiza o download do item da vez
                if not Ok and nome != "":
                    NDown.append(nome)
                    Ok = True
    
    for i in range(DCs.nrows): #Esse for varre por linha a planilha selecionada
        if(i>10 and i<=DCs.nrows):
            DC = DCs.cell(rowx=i, colx=1).value #Pega apenas dados da primeira coluna
            if(DC.__len__()==5 or DC.__len__()==6): #Verifica se a célula não está vazia, contemplando DCXXX e DCEXXX
                nomeDc = formatarDC(DC,i) #Formata o nome inserido pelo usuário no excel para o formato padrão do Greendocs
                Ok = download(nomeDc,path,tipo_item) #Realiza o download do item da vez
                if not Ok and DC != "":
                    NDown.append(DC) #Coloca o nome que n foi baixado na variável global para gerar o txt
        #if Ok == True:
    
    print(NDown)
    if len(NDown) > 0:
        salva_txt(path, NDown)
        messagebox.showwarning("Aviso","Alguns arquivos apresentaram erro e estão no txt localizado em: "+str(path))
    else:
        messagebox.showinfo("Aviso", "Downloads realizados com Sucesso! Na pasta: " + str(path))
    gerar_book(path) #Chama a função que gera o book na pasta, mas não o book final
def salva_txt(dir_F, arqs): #Essa função salva em um TXT um vetor 
    txt = open(dir_F+"/Lista_Formato.txt", "w") #Cria txt na pasta escolhida no inicio
    txt.write("Documentos que não apresentam nome formatado ou não estão disponíveis para download:\n\n")
    for i in range(0,len(arqs),1): #Varre os valores da lista arqs e escreve em cada linha do txt
        txt.write(str(arqs[i])+"\n\n") #Escreve e pula uma linha
        next
    txt.close() #Fecha o arquivo txt

def formatar(sup,n): #Essa função formata o suporte conforme greendocs
 
    strIni = str(sup)
    if(strIni.__len__()==6): 
        strFim = "A1-002-"+strIni[0:3]+"-"+strIni[3:] #Converte ao padrão do Greendocs autoMÁGICAmente
        return strFim #Retorna string formatada
    elif(strIni.__len__()==0):
        return False #Se for vazio, retorna nada
    if(strIni.__len__()==5):
        if "TE" in strIni:
            strFim = "A1-002-S"+strIni[0:2]+"-"+strIni[2:] #Converte ao padrão do Greendocs autoMÁGICAmente
        else:
            strFim = "A1-002-"+strIni[0:3]+"-"+strIni[3:]  #Converte ao padrão do Greendocs autoMÁGICAmente se n for TE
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

def download(Nome,path,tipo_item): # Realiza o download dos documentos compactados
    
    url = f"https://greendocs.a1.ind.br/api/v2/files?NomeDocumento={Nome}&TipoItem={tipo_item}"
    req = get(url,auth=auth_gd()) # Tenta download do item no greendocs qualidade
    #print(req.text) #Imprime no console o status
    
    if req.status_code == 200 or req.status_code == 204: #Se deu boa, faz download
        url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={Nome}&TipoItem={tipo_item}'
        request1 = get(url, auth=auth_gd()) #Requisição para consulta do nome do documento
        
        if ".zip" in request1.json()['Arquivos'][0]['Nome_Arquivo']:
            arq = path+"/"+request1.json()['Arquivos'][0]['Nome_Arquivo']
        else:
            arq = path+"/"+request1.json()['Arquivos'][0]['Nome_Arquivo']+".zip"
        try:
            with open(arq, 'wb') as f:
                f.write(req.content) #Escreve o conteúdo do arquivo no zip selecionado
        except:
            with open(arq.replace(".zip",""), 'wb') as f: 
                f.write(req.content) #Escreve o conteúdo do arquivo no zip selecionado
        print("Nome do arquivo: " + str(arq))
        return True #Encerra e retorna que deu certo
    
    else: #Se não funcionou o download retorna o nome e a função é chamada novamente para tentar com nome diferente
        print(f"Errado Code: {Nome} e status: {req.status_code}")
        return Nome

def gerar_book(down): #Função que cria o book em PDF
    global book_path
    
    try: #Tenta listar os itens na pasta de download
        files = os.listdir(down) 
    except: # pede ao usuário o diretório do book
        down = askdirectory("Selecione o diretório do book")
        files = os.listdir(down)
    loads = "/A1_LOAD_"+GetUser().replace(".","_")+"/" 
    book_path = down+loads # Cria caminho do book
    
    try:
        os.mkdir(book_path) #Tenta criar o diretório do book, e já não foi criado
    except:
        pass
    
    if messagebox.askyesno("Aviso","Você tem certeza que todas as pastas zipadas na pasta escolhida são arquivos para o BOOK?"):
        for file in files: #Varre os arquivos nos arquivos
            if ".zip" in file: # Pega apenas os zip's
                try:
                    with ZipFile(down+"/"+file) as myzip: # Abre o arquivo como zip
                        name_list = myzip.namelist() # Lista os zips dentro do zip
                        for name in name_list:
                            myzip.extract(name, path=book_path) #Extrai um por um (Não, não deu certo extrair sé PDF)
                except: 
                    try:
                        notzip = down+"/"+file
                        #shutil.move(notzip,notzip.replace(".zip",""))
                        os.rename(notzip,notzip.replace(".zip",""))
                        shutil.move(notzip.replace(".zip",""),down+loads+file.replace(".zip",""))
                        os.replace(notzip.replace(".zip",""),down+loads+file.replace(".zip",""))
                    except Exception as exx:
                        print(exx)
        arqs = os.listdir(book_path) # Lista dos arquivos
        
        for arqi in arqs: # Loop para apagar os não-pdfs
            if not(".pdf" in arqi or ".txt" in arqi):
                try:
                    os.remove(down+loads+arqi) #Comando para remoção dos arquivos
                except:
                    try:
                        os.removedirs(down+loads+arqi)
                    except Exception as Ex:
                        print(Ex)

    messagebox.showinfo("Aviso","Todas as pastas foram descompactadas em: " + down + " com sucesso!")
    return True

#A seguinte função pega o nome do usuário e gera o e-mail para posterior uso
def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    eMail = user[9:-8]     #+"@a1.ind.br" #Caso o e-mail seja requerido
    return eMail
