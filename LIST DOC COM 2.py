# -*- coding: utf-8 -*-
"""
Created on Wed Jan 15 10:08:51 2020

@author: marcelo.filho
"""

# -*- coding: utf-8 -*-
"""
Created on Fri Jan 10 09:23:46 2020
    
Esse programa tem por intuito gerar LISTAS DE DOCUMENOS no padrão A1 para posterior cadastro no greendocs e suportar a API de UPLOAD!
    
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
    WESTROCK -----> 30083
    
    auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp')
    
@author: marcelo.filho, Luiz.Rocha
"""

from os import getcwd, listdir
import xlrd# Permite carregar excel
from pandas import DataFrame, np
from tkinter import (messagebox, Canvas, Button, Toplevel, LabelFrame, PhotoImage, Entry)
from tkinter.filedialog import askopenfilename
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
import requests
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
import base64

def GetMail():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    email = user[9:-8]+"@a1.ind.br" #Caso o e-mail seja requerido
    return email

def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    usuario = user[9:-8]#+"@a1.ind.br" #Caso o e-mail seja requerido
    return usuario

#Essa função utiliza a API do greendocs para realizar Upload dos documentos
def pload_ld():
    global dir_doc, ld1_gerada, ld2_gerada, lis_doc, ld_cad, ld_ncad, Mail
    if ld1_gerada == True or ld2_gerada == False:
        ld1_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas
        ld2_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas
        #REALIZAR CADASTRO DAS DUAS LD´s NO GREENDOCS
        
        
        if messagebox.askyesno("Aviso","Você tem certeza que o cadastro da LD foi realizado no Greendocs?"):
            arqs = listdir(dir_doc) #Lista todos os documentos da pasta
            liberar = DataFrame({}) #Cria um dataframe vazio que será preenchido com os documentos que devem ser liberados
            libere = False
            
            for arq in arqs: # Varre a pasta de arquivo em arquivo
                if ".xls" not in arq: # Caso não haja a extenção do excel, o upload é realizado
                    
                    upload_lista(ld_ncad,arq)
                    
                    upload_lista(ld_cad,arq)
                            
            if libere == True:
                messagebox.showwarning("Documentos Não Liberados: \n",liberar)
            
        else:
            messagebox.showinfo("Aviso","Cadastre no greendocs a Lista de Documentos para prosseguirmos (não encerre o programa)!")
    else:
        messagebox.showinfo("Aviso","Você deve gerar e cadastrar no Greendocs a Lista de Documentos antes de realizar o Upload!")

def upload_lista(ld,arq):
    global liberar, libere 
    nome = ld[ld["NÚMERO CLIENTE 1"] == arq.replace(".dwg","")]["CÓDIGO"] #Nome do documento Em forma de Tupple
    rev = ld[ld["NÚMERO CLIENTE 1"] == arq.replace(".dwg","")]["REV_DOC"] #Número da revisão Em forma de Tupple
    url = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento=" + nome + "&TipoItem=30029&RevisaoDocumento=" + rev
    urlf = url[url.index[0]] #Url Final em formato de string
    nome_ex = "" #Nome excluso
    
    if cons_nome(nome[nome.index[0]])==True: #Verifica se o nome principal já não está cadastrado e Faz uma requisição para validar se o documento está cadastrado
        nome_ex = nome[nome.index[0]] #Esse é o nome existente da primeira condição
        
    else: #Se o primeiro nome estiver cadastrado
        
        if cons_nome(arq.replace(".dwg",""))==True: #Verifica o cadastro do segundo nome
            nome_ex = arq.replace(".dwg","") #Se a frase não estiver na resposta da API, testa-se cadastro com o segundo nome
            
        else: 
            
            if cons_nome("OTZ." + arq.replace(".dwg",""))==True: #Observa o cadastro do terceiro nome
                nome_ex = "OTZ." + arq.replace(".dwg","") #Caso o segundo nome não esteja cadastrado, deve-se testar o último nome do cadastro, com 'OTZ.'
                
            else:   
                #SE NENHUM DOS TRÊS NOMES ESTIVER CADASTRADO, O DOCUMENTO É GENUINAMENTE NOVO! PORTANTO DEVE SER REALIZADO O UPLOAD SEM LIBERAÇÃO
                up = {'file': open(dir_doc + "/" + arq, 'rb')} #Informa arquivo para Upload
                r = requests.post(urlf, files=up,auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
                print(r.text)
                
    if nome_ex != "": #Se o nome excluso não for vazio
        
        try: #Tenta fazer Upload sem saber o que está liberado e o que não está kkkj
            up = {'file': open(dir_doc + "/" + arq, 'rb')} #Informa arquivo para Upload
            r = requests.post(urlf, files=up,auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
            print(r.text)
            if cons_nome(nome_ex) == "nao": #Caso a resposta da API não seja de disponibilidade
                liberar = liberar.append({"Liberar esses documentos":[nome[nome.index[0]]]},ignore_index=True)
                libere = True
        except: #Ou caso dê algum erro durante a execução
            liberar = liberar.append({"Liberar esses documentos:":[nome[nome.index[0]]]},ignore_index=True)
            libere = True
    
def codificar(doc_dir): #Função que codifica o arquivo para BASE64
    with open(doc_dir, 'rb') as binary_file:
        binary_file_data = binary_file.read()
        base64_e = base64.b64encode(binary_file_data)
        return base64_e
        
def cons_nome(documento): #Essa função consulta cadastro por meio do nome fornecido
    req = requests.get("https://greendocs.a1.ind.br/api/v2/items?NomeDocumento=" + documento + "&TipoItem=30029",)
    if not("No document with Name" in req.text) and req.status_code == 200: #Se o documento estiver cadastrado e a resposta da URL for 200 (online)
        print(req.text.split(",")[5].split(":")[-1].replace('"',"")) #O ID da revisão é consultado
        if req.text.split(",")[5].split(":")[-1].replace('"',"") != "Disponível para informação": #Se for nulo, o documento deve ser liberado pelo setor de documentação
            print(req.url + "\nREVISÃO NÃO LIBERADA AINDA")
            return True
        else:
            return "nao" #Se não estiver disponível
    else:
        return False #Se não estiver cadastrado

def gera_ld(): #Essa função gera uma LD com os dados provenientes da lista de documentos da ANDRITZ, com a formatação A1
    global dir_doc, ld_gerada, lis_doc, ld_ncad, Mail
    
    dir_FILE = askopenfilename() #Pede ao usuário o arquivo desejado
    FILE = dir_FILE.split("/")[-1]
    if ".xls" in FILE: #Só prossegue se houver pelo menos o .xls como extensão do documento
        dir_doc = dir_FILE.replace("/"+FILE,"") #Encontra apenas o diretório do documento, para posterior uso
        book = xlrd.open_workbook(dir_FILE) #abre a workbook que contém o arquivo
        nome_arq = FILE.split(".")[0] #Pega apenas o nome do arquivo
        lis_doc = book.sheet_by_index(0) #Encontra a primeira planilha
        ld_cad = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrada
        ld_ncad = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos não cadastrada
        for i in range(lis_doc.nrows): #Esse for varre por linha a planilha selecionada
            if(i>8 and i<=lis_doc.nrows): #Pula as linhas do cabeçalho
                #Gerando o DataFrame com as informações da linha, uma linha por vez
                df = DataFrame({"CÓDIGO":[lis_doc.cell(rowx=i,colx=3).value],"REV_DOC":[lis_doc.cell(rowx=i,colx=10).value],"NÚMERO CLIENTE 1":[lis_doc.cell(rowx=i,colx=1).value],
                                "REV CLIENTE 1":[np.nan],"NÚMERO CLIENTE 2":[lis_doc.cell(rowx=i,colx=2).value], "REV CLIENTE 2":[np.nan],
                                "NOME DOC":[lis_doc.cell(rowx=i,colx=6).value + " / " + lis_doc.cell(rowx=i,colx=7).value], "CATEGORIA":[np.nan],"DESC. CATEGORIA":[np.nan],
                                "DATA_GR":[lis_doc.cell(rowx=6,colx=1).value],"CÓDIGO GR":[lis_doc.cell(rowx=5,colx=1).value], "FINALIDADE DOC":[lis_doc.cell(rowx=i,colx=11).value],
                                "TAG":[lis_doc.cell(rowx=i,colx=8).value], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                
                if cons_nome([lis_doc.cell(rowx=i,colx=3).value]): #Verifica se foi cadastrado ou não para gerar duas lista de documento
                    ld_cad = ld_cad.append(df,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                else:
                    ld_ncad = ld_ncad.append(df,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                next
        
        if not(ld_cad.empty):
            ld1_gerada = salva_ld(ld_cad,nome_arq)
        if not(ld_ncad.empty):
            ld2_gerada = salva_ld(ld_ncad,nome_arq)
        if ld1_gerada:
            messagebox.showinfo("Sucesso!","A lista de documentos CADASTRADOS foi gerada com Sucesso na pasta: " + dir_doc)
        if ld2_gerada:
            messagebox.showinfo("Sucesso!","A lista de documentos NÃO CADASTRADOS foi gerada com Sucesso na pasta: " + dir_doc)
    else:
        messagebox.showinfo("Aviso","Você deve selecionar um arquivo do Excel (.xls ou .xlsx)!")

def salva_ld(ld,nome_arq):
        try: #Tenta salvar a LD de documentos
            ld.to_excel(dir_doc+"/Lista_Doc_"+nome_arq+".xlsx", sheet_name='Lista de Documentos', index=False) # Salva o Arquivo
            return True
        except: #Se não conseguir, dá uma sugestão ao usuário
            messagebox.showinfo("Aviso","Não foi possível salvar o documento na pasta selecionada, talvez você esteja com ele aberto, feche o excel e tente novamente!")
            return False
            
            
Mail = GetMail()
#GUI Principal.
frame1 = Toplevel()
frame1.resizable(False,False)
frame1.title("A1_Fluxodoc, Olá "+ GetUser())
frame1.focus_set()
frame1.grab_set()
frame1.iconbitmap(getcwd()+"/icons/A1Ferramentas.ico")
w = 210 # Largura da tela da interface
h = 200 # Altura da tela da interface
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

gerar_ld = PhotoImage(file = getcwd()+"/icons/btnGerarLD.png") #Carrega o botão de gerar LD da pasta icons
pload = PhotoImage(file = getcwd()+"/icons/btnUpload.png") #Carrega o botão de Cadastrar da pasta icons

b0 = Button(lf0)
b0.config(image=gerar_ld, command=gera_ld, width="150", height="60", bd=0)
b0.place(x=30,y=20)

b1 = Button(lf0)
b1.config(image=pload, command=pload_ld, width="150", height="60", bd=0)
b1.place(x=30,y=110)

bg.pack()
frame1.mainloop()