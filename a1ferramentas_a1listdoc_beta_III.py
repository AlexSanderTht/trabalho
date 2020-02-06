# -*- coding: utf-8 -*-
"""
Created on Thu Jan 23 10:12:37 2020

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
    WESTROCK                             30083

    CONTATO Igor. +55 51 9 9158-0124
    igor.klafke@w3k.com.br

    greendocs@greendocs.net
    fwQ5vS2UZp

@author: marcelo.filho, Luiz.Rocha
"""

from os import listdir
import xlrd# Permite carregar excel
import numpy as np
from pandas import DataFrame, ExcelFile
from tkinter import (messagebox, Canvas, Button, LabelFrame, Toplevel, PhotoImage, Label, ttk)
from tkinter.filedialog import askopenfilename
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
from requests import put, get #Importa a biblioteca para API´s
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from zipfile import ZipFile

def GetMail():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    usuario = user[9:-8]+"@a1.ind.br" #Caso o e-mail seja requerido
    return usuario

def GetUser():
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    usuario = user[9:-8] #+"@a1.ind.br" #Caso o e-mail seja requerido
    return usuario

def config_put():
    """
    Essa função cria uma tela para perguntar ao usuário o tipo de item necessário
    """
    Usuario = GetUser()
    #GUI Principal.
    frame2 = Toplevel() #MUDAR QUANDO PASSAR PARA O A1 FERRAMENTAS
    frame2.resizable(False,False)
    frame2.title("A1_Fluxodoc, Olá "+ Usuario)
    frame2.focus_set()
    frame2.grab_set()
    frame2.iconbitmap("icons/A1Ferramentas.ico")
    w = 210 # Largura da tela da interface
    h = 230 # Altura da tela da interface
    bg = Canvas(frame2, bg="white", width=w, height=h)
    # Altura e largura da tela em que o programa está rodando
    ws = frame2.winfo_screenwidth() # largura da tela
    hs = frame2.winfo_screenheight() # altura da tela
    # Calcula o centro da tela
    x = (ws/2) - (w/2)
    y = (hs/2) - (h/2)
    # Posiciona o centro da interface no centro da tela
    frame2.geometry('%dx%d+%d+%d' % (w, h, x, y))
    lf0 = LabelFrame(frame2, text="")
    lf0.place(width=w,height=h,x=0,y=0)
    
    pload = PhotoImage(file = "icons/btnUpload.png") #Carrega o botão de Cadastrar da pasta icons
    
    l0 = Label(frame2, text="Barra de Progresso:", bg="#f0f0f0", anchor="center")
    l0.place(width=120, height=20, x=5, y=175)
    
    l0 = Label(frame2, bg="#f58c32", anchor="center")
    l0.place(width=200, height=20, x=5, y=200)
    
    b0 = Button(lf0)
    b0.config(image=pload, command=lambda: gera_ld(label = l0), width="150", height="60", bd=0)
    b0.place(x=30,y=20)
    
    bg.pack()
    frame2.mainloop()

def criar_item(nome_doc,tx,usuario):
    """
    Essa função permite criar um item no greendocs
    """
    campos = tx
    url = f'https://greendocs.a1.ind.br/api/v2/items?TipoItem=30029&NomeDocumento={nome_doc}&Usuario={usuario}&Campos={campos}'
    request_criar = put(url, auth=HTTPBasicAuth('greendocs@greendocs.net','fwQ5vS2UZp'))
    return request_criar.status_code
    
def put_text(tx, nome_doc, rev):
    """
    Altera os itens que já foram cadastrados, preparando o arquivo para upload
    """
    url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={nome_doc}&TipoItem=30029&RevisaoDocumento={rev}&Campos={tx}'
    request1 = put(url, auth=HTTPBasicAuth('greendocs@greendocs.net','fwQ5vS2UZp'))
    return request1.reason

def cons_nome(documento): #Essa função consulta cadastro por meio do nome fornecido  
    try: #Estava dando erro de DLL, nas seguintes: getcwd()+r"\DLL\libcrypto-1_1-x64.dll",getcwd()+r"\DLL\libssl-1_1-x64.dll aí deu boa C-07-835462-024-K-DRW-0375
        #https://greendocs.a1.ind.br/api/v2/items?NomeDocumento=C-07-835462-024-C-DRW-0051&TipoItem=30029
        req = get("https://greendocs.a1.ind.br/api/v2/items?NomeDocumento=" + documento + "&TipoItem=30029", auth=HTTPBasicAuth('greendocs@greendocs.net','fwQ5vS2UZp'))
    except Exception as err:
        messagebox.showerror("Erro!",err)
        return "conex"    
    
    try:
        atividade = req.text.split(",")[5].split(":")[-1].replace('"',"")
    except:
        return False
        
    if (not("No document with Name" in req.text) or not("Incorrect Parameters" in req.text)) or not(req.status_code != 200): #Se o documento estiver cadastrado e a resposta for 200 (online)
        if atividade == "Disponível para informação" or atividade == "Criado/Em alteração": #Se for nulo, o documento deve ser liberado pelo setor de documentação
            return True
        else:
            return "nao" #Se não estiver disponível
    elif "Incorrect Parameters" in req.text:
        return False
    else:
        return False #Se não estiver cadastrado
    
def unzip(dir_doc):
    """
    Extrai todos os arquivos de todas as pastas zipadas
    saveas: str
        Onde salvar.
    path: str
        Diretório onde estão os arquivos
    """
    global label
    #try:
    files = listdir(dir_doc)
    n_arq = 1
    n_arqs = 1
    
    for file in files:
        if ".zip" in file:
            n_arqs += 1
    
    label.place(width=400)
    label.configure(text="DESCOMPACTANDO, AGUARDE")
    label.update()
    
    for file in files:
        if ".zip" in file:
            with ZipFile(dir_doc+"/"+file) as myzip:
                name_list = myzip.namelist()
                for name in name_list:
                    try:
                        myzip.extract(name, path=dir_doc+"/")
                    except Exception as Ex: 
                        messagebox.showerror("Erro!","Erro na descompactação do arquivo:"+ dir_doc+"/"+file +" \n"+Ex)

            if label: #Cria barra de progresso
                label.place(width=int(400*n_arq/n_arqs))
                if 100*n_arq/n_arqs > 12 and not(100*n_arq/n_arqs > 100):
                    label.configure(text=str(round(100*n_arq/n_arqs,2))+"%",anchor="center")
                elif 100*n_arq/n_arqs > 100: #eASTER eGG
                    label.configure(text="STONK$%",anchor="center")
                label.update()
                n_arq += 1  
                
    messagebox.showinfo("Aviso","Todas as pastas foram descompactadas em: " + dir_doc + " com sucesso!")
    label.place(width=400)
    label.configure(text="100%")
    label.update()
    return True

def Verifica(direc,os,tipo):
    try:
        str(direc)
        str(os)
        str(tipo)
    except:
        messagebox.showerror("ERRO!","Selecione as três informações")
        return False
    
    if type(direc) == str and direc:
        if type(os) == str and os:
            if type(tipo) == str and tipo:
                
                return True
            else:
                messagebox.showerror("ERRO!","Selecione corretamente o tipo do item!")
                return False
        else:
            messagebox.showerror("ERRO!","Selecione corretamente a OS!")
            return False
    else:
        messagebox.showerror("ERRO!","Selecione corretamente o diretório do GreenDocs!")
        return False
        
def gera_ld(pasta,num_os,tipoitem,**kwargs): #Essa função gera uma LD com os dados provenientes da lista de documentos da ANDRITZ, com a formatação A1
    global dir_doc, ld_gerada, ld, label, cadastro

    if Verifica(pasta,num_os,tipoitem):
        
        disciplinas = cadastro.parse(sheet_name=1)
        finalidades = cadastro.parse(sheet_name=3)
        usuarios = cadastro.parse(sheet_name=4)
        gera_novo = False
        gera_cad = False
        #Encontra o nome completo do usuário da máquina
    
        tipos_item = cadastro.parse(sheet_name=2)
        tipo_item = tipos_item[tipos_item["DESCRIÇÃO_TIPO_ITEM"] == tipoitem]["NUMERO"]
        tipo_item = tipo_item[tipo_item.index[0]]
        
        try:
            usuario = usuarios[usuarios["LOGIN_USUARIO"] == GetUser()]["NOME_COMPLETO_USUARIO"] #Encontra correspondência entre as colunas
            user_final = usuario[usuario.index[0]]
        except:
            messagebox.showwarning("Aviso","Cadastre o nome completo associado ao login: " + GetUser() + "\nNa planilha de usuários do caminho: \nP:\APL\SEA\a1_list_doc.xlsx")
            #user_final = GetUser()
            user_final = ""
        label = kwargs.get("label")
        ld_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas
        dir_FILE = askopenfilename(title="Escolha o caminho do arquivo .xls/xlsx desejado:")
        FILE = dir_FILE.split("/")[-1]
        dir_doc = dir_FILE.replace("/"+FILE,"") #Encontra apenas o diretório do documento, para posterior uso
        arq_blank = [] #Lista de arquivos não cadastrados nas GR´s
        
        ld = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de todos os documentos
        ld1 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos novos
        ld2 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrados
        
        try:
            FILES = listdir(dir_doc)
        except:
            messagebox.showerror("Erro","Selecione algum arquivo!")
            return        
        
        if unzip(dir_doc): #Realiza Unzip de todos os arquivos
            
            FILES = listdir(dir_doc)
            ld_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas
            for FILE in FILES:
                 
                if (".xls" in FILE) and (FILE[2]=="-") and (len(FILE) == 13): #Só prossegue se houver pelo menos o .xls como extensão do documento E UM TRAÇÕ PARA IDENTIFICAR A gr
                    book = xlrd.open_workbook(dir_doc + "/" + FILE) #abre a workbook que contém o arquivo da vez
                    nome_arq = FILE.split(".")[0] #Pega apenas o nome do arquivo
                    lis_doc = book.sheet_by_index(0) #Encontra a primeira planilha
                    label = kwargs.get("label")
                    
                    n_doc = 1
                    n_arqs = lis_doc.nrows - 8
                    
                    for i in range(lis_doc.nrows): #Esse for varre por linha a planilha selecionada
                        if(i>8 and i<=lis_doc.nrows): #Pula as linhas do cabeçalho
                            
                            arq_tx = ""
                            cadastrado = False # Variável para upload de documentos cadastrados
                            arq_lin = "" #Variável do arquivo da linha em questão
                            
                            for arq in FILES: #Loop responsável por encontrar o arquivo na linha da planilha
                                ext_arq = arq.split(".")[-1]
                                ext = "." + ext_arq
                                arq_name = arq.replace(ext,"")
                                if not((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) and ((arq_name in lis_doc.cell(rowx=i,colx=1).value) or 
                                       (arq_name in lis_doc.cell(rowx=i,colx=2).value) or (arq_name in lis_doc.cell(rowx=i,colx=3).value)) and not(".zip" in arq):
                                    arq_lin = arq #Arquivo da linha em questão
                                elif ((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) or (".zip" in arq):
                                    print(arq)
                                else:
                                    arq_tx = arq_name #O arquivo não está na lista
                                    
                            if arq_lin: #Se o arquivo da linha não for vazio
                                #A disciplina é utilizado no método PUT dos metadados
                                disciplina = disciplinas[disciplinas["Discipline"] == lis_doc.cell(rowx=i,colx=4).value]["Disciplina"] #Encontra correspondência entre as colunas
                                try:
                                    disciplina = disciplina[disciplina.index[0]]
                                except:
                                    print(disciplina)
                                    disciplina = ""
                                    
                                #Traduzindo as finalidades
                                finalidade = finalidades[finalidades["ANDRITZ"] == lis_doc.cell(rowx=i,colx=12).value]["A1"] #Encontra correspondência entre as colunas
                                finalidade = finalidade[finalidade.index[0]]
                                
                                if label: #Cria barra de progresso
                                    label.place(width=int(400*n_doc/n_arqs))
                                    if 100*n_doc/n_arqs > 10 and 100*n_doc/n_arqs <= 100:
                                        label.configure(text=str(round(100*n_doc/n_arqs,2))+"%",anchor="center")
                                    elif 100*n_doc/n_arqs > 100: #eASTER eGG
                                        label.configure(text="STONK$%",anchor="center")
                                    else:
                                        label.configure(text="",anchor="center")
                                    label.update()
                                    n_doc += 1
                                    
                                #Tratando as revisões com formatação errônea
                                rev_doc = lis_doc.cell(rowx=i,colx=10).value
                                if "_" in rev_doc:
                                    rev_doc = rev_doc.split("_")[0] #Pega o número
                                
                                #Tratativa da finalidade do documento
                                if lis_doc.cell(rowx=i,colx=11).value == "Certified":
                                    finalidade = "Certificado"
                                
                                #Condições adversas de código dos clientes.....
                                cod = lis_doc.cell(rowx=i,colx=3).value #Recebe o código do cliente
                                cod_gr = lis_doc.cell(rowx=5,colx=1).value #Recebe o código da GR
                                data_gr = lis_doc.cell(rowx=6,colx=1).value #Recebe a data da GR 
                                tag = lis_doc.cell(rowx=i,colx=8).value #Recebe o TAG do documento em questão
                                n_cliente_1 = lis_doc.cell(rowx=i,colx=1).value #Recebe o número do cliente 1 proveniente da lista da GR
                                n_cliente_2 = lis_doc.cell(rowx=i,colx=2).value #Recebe o número do cliente 2 proveniente da lista da GR
                                if not(n_cliente_1) and not(n_cliente_2): #Se ambos não forem preenchidos o n_cliente_1 recebe o código do negocio
                                    n_cliente_1 = cod
                                    rev_doc1 = rev_doc
                                elif not(n_cliente_1) and (n_cliente_2): #se número do cliente 2 estiver vazio, copiar código e rev do cliente 1
                                    n_cliente_1 = n_cliente_2
                                    n_cliente_2 = np.nan
                                    rev_doc1 = rev_doc
                                    rev_doc2 = np.nan
                                elif (n_cliente_1) and not(n_cliente_2): #se número do cliente 2 estiver vazio, deixar rev cliente 2 vazio 
                                    rev_doc1 = rev_doc
                                    rev_doc2 = np.nan
                                elif n_cliente_1 == n_cliente_2: #Caso os nomes sejam  iguais, o segundo é excluido
                                    n_cliente_2 = np.null
                                    rev_doc2 = np.nan
                                else: # Se nenhum dos dois for nulo, ou nenhum for igual carrega-se a revisão do documento nas revisões dos clientes
                                    rev_doc1 = rev_doc
                                    rev_doc2 = rev_doc
                                
                                df = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                 "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                 "NOME DOC":[lis_doc.cell(rowx=i,colx=6).value + " / " + lis_doc.cell(rowx=i,colx=7).value], "CATEGORIA":[np.nan],
                                                 "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                 "FINALIDADE DOC":[finalidade],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                ld = ld.append(df,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                print(lis_doc.cell(rowx=i,colx=3).value)
                                
                                #criar_tx(arq_lin,user_final,disciplina)
    
                                if (cons_nome(lis_doc.cell(rowx=i,colx=3).value) == "conex"): #Se a função retornar conex, significa que houve algum problema de conexão, então o ciclo é interrompido
                                    messagebox.showinfo("Aviso","O servidor do greendocs provavelmente está fora do ar, tente novamente mais tarde!")
                                    break
                                #A condição abaixo verifica se, simultâneamente, nenhum dos três nomes estão cadastrados
                                if (cons_nome(lis_doc.cell(rowx=i,colx=3).value) == False):
                                    
                                    if (cons_nome(lis_doc.cell(rowx=i,colx=2).value) == False):
                                        
                                        if (cons_nome(lis_doc.cell(rowx=i,colx=1).value) == False):
                                            
                                            #Gerando o DataFrame de documentos novos com as informações da linha, uma linha por vez
    
                                            df1 = DataFrame(({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                              "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                              "NOME DOC":[lis_doc.cell(rowx=i,colx=6).value + " / " + lis_doc.cell(rowx=i,colx=7).value], "CATEGORIA":[np.nan],
                                                              "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                              "FINALIDADE DOC":[finalidade],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]}))
                                            ld1 = ld1.append(df1,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                            gera_novo = True
                                            #disp = '{"NomeAtividade":"Disponível para informação"}'
                                            #update_url2 = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&RevisaoDocumento={rev_doc}&GerarRevisao=SIM&Campos='+str(disp)
                                            #pdate2 = put(update_url2, auth=HTTPBasicAuth('greendocs@greendocs.net','fwQ5vS2UZp'))
                                            #print("Texto do Update DE DOC NOVO: " + pdate2.text)
                                            #print("Status: ",pdate2.status_code)
                                    
                                            #Criar - SPRINT IV
                                            #Realizar Upload
                                        else:
                                            cadastrado = True
                                            cod = lis_doc.cell(rowx=i,colx=1).value
                                    else:
                                        cadastrado = True
                                else:
                                    cadastrado = True
                                    cod = lis_doc.cell(rowx=i,colx=2).value
                                
                                #print("Cadastro: ", (cadastrado == True) and not(gera_novo))
                                if (cadastrado == True) and not(gera_novo): #Documentos já cadastrados
                                    #Gerando o DataFrame com as informações da linha, uma linha por vez
                                    cod = cod = lis_doc.cell(rowx=i,colx=3).value
                                    df2 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                     "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                     "NOME DOC":[lis_doc.cell(rowx=i,colx=6).value + " / " + lis_doc.cell(rowx=i,colx=7).value], "CATEGORIA":[np.nan],
                                                     "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                     "FINALIDADE DOC":[finalidade],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                    ld2 = ld2.append(df2,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                    gera_cad = True
                                    
                                    #Update da informação
                                    campos_text = '{"Nome_Documento":"'+cod+'","NomeAtividade":"Criado/Em alteração","Finalidade_do_documento":"'+finalidade+'",'
                                    campos_text += '"Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(rev_doc)+'","Numero_do_Cliente_2":"'+str(n_cliente_2)+'",'
                                    campos_text += '"Revisao_do_cliente_2":"'+str(rev_doc2)+'","Cadastrado_Por":"'+str(user_final)+'","Pastas":"'+str(pasta)+'","GR_Cliente":"'+str(cod_gr)+'",'
                                    campos_text += '"Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(arq_name)+'",'
                                    campos_text += '"TAG":"'+str(tag)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'+str(num_os)+'"}'
                                    update_url = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&RevisaoDocumento={rev_doc}&GerarRevisao=SIM&Campos='+str(campos_text)
                                    
                                    print("\n\n")
                                    print(campos_text)
                                    print("\n\n")
                                    print(update_url)
                                    print("\n\n")
                                    #Update dos campos do arquivo
                                    req_pdate = put(update_url, auth=HTTPBasicAuth('greendocs@greendocs.net','fwQ5vS2UZp'))
                                    print("Texto do pDate: " + req_pdate.text)
                                    print("Pdate Status: ",req_pdate.status_code)
                                    #Upload do arquivo
                                    urlf = "https://greendocs.a1.ind.br/api/v2/files?NomeDocumento=" + cod + "&TipoItem=30029"
                                    up = {'file': open(dir_doc + "/" + arq_lin, 'rb')} #Informa arquivo para Upload
                                    r = put(urlf,files=up,auth=HTTPBasicAuth('greendocs@greendocs.net', 'fwQ5vS2UZp'))
                                    print("Texto Upload: "+r.text)
                                    print("Status: ",r.status_code)
                                    #Liberação para disponível para informação
                                    disp = '{"NomeAtividade":"Disponível para informação"}'
                                    update_url2 = f'https://greendocs.a1.ind.br/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&RevisaoDocumento={rev_doc}&GerarRevisao=SIM&Campos='+str(disp)
                                    pdate2 = put(update_url2, auth=HTTPBasicAuth('greendocs@greendocs.net','fwQ5vS2UZp'))
                                    print("Texto do Update: " + pdate2.text)
                                    print("Status: ",pdate2.status_code)
                                    
                            else: #Se o propragama não encontrar correspondência, a linha é pulada para o próximo arquivo
                                arq_blank.append(arq_tx)
                                next
                        next
    
            try: #Tenta salvar
                if gera_novo == True and gera_cad == True:
                    ld.to_excel(dir_doc+"/Lista_Doc_Todos"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    ld1.to_excel(dir_doc+"/Lista_Doc_Novos_"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                ld2.to_excel(dir_doc+"/Lista_Doc_Cadastrados"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                ld_gerada = True
            except: #Se não conseguir, dá uma sugestão ao usuário
                messagebox.showinfo("Aviso","Não foi possível salvar o documento na pasta selecionada!")
                ld_gerada = False
                label.place(width=400)
                label.configure(text="FAIL")
                label.update()
            if ld_gerada:
                label.place(width=400)
                label.configure(text="100%")
                label.update()
                messagebox.showinfo("Sucesso!","A lista de documentos foi gerada com Sucesso na pasta: " + dir_doc)
    
        print("ARQUIVOS EM BRANCO: \n",arq_blank)
        if arq_blank.__len__() > 0: #Se a lista de documentos cagados for maior que zero, então:
            messagebox.showerror("Erro de preenchimento","Os arquivos a seguir não constam em nenhuma das LDs" + str(arq_blank))
            salva_txt(dir_doc, arq_blank) #Salva na mesma pasta um TXt com os arquivos que não estão constando na LD
        label.place(width=400)
        label.configure(text="100%")
        label.update()

def salva_txt(dir_F, arqs): #Essa função salva em um TXT um vetor 
    txt = open(dir_F+"/lista_Faltante.txt", "w")
    txt.write("Documentos que não estão em nenhuma das LD´s:\n\n")
    for i in range(0,len(arqs),1):
        if not(".zip" in arqs[i] or (".xls" in arqs[i] and arqs[i][2] == "-")):
            txt.write(arqs[i]+"\n\n")
        next
    txt.close()

def a1_list_doc():
    global Email,cadastro
    
    try:
        cadastro = ExcelFile("P:/APL/SEA/a1_list_doc.xlsx") #abre a workbook que contém o arquivo
    except:
        messagebox.showerror("Excel aberto!","Feche a planilha do excel no caminho: P:\APL\SEA\a1_list_doc.xlsx ou solicite para que o façam e tente novamente")
    area_os = cadastro.parse()
    tipos_item = cadastro.parse(sheet_name=2)
    unidades = cadastro.parse(sheet_name=5)
    
    Usuario = GetUser()
    Email = GetMail()
    #GUI Principal.
    frame1 = Toplevel() #MUDAR QUANDO PASSAR PARA O A1 FERRAMENTAS
    frame1.resizable(False,False)
    frame1.title("A1_Fluxodoc, Olá "+ Usuario)
    frame1.focus_set()
    frame1.grab_set()
    frame1.iconbitmap("icons/A1Ferramentas.ico")
    w = 410 # Largura da tela da interface
    h = 180 # Altura da tela da interface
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
    
    gerar_ld = PhotoImage(file = "icons/btnGerarLD.png") #Carrega o botão de gerar LD da pasta icons
    
    lpasta = Label(frame1, text="Pasta:",anchor="center")
    lpasta.place(width=30, height=20, x=5, y=10)
    cmb_pasta = ttk.Combobox(frame1, values = [row for row in unidades['unidade']], state = "disabled") #readonly
    cmb_pasta.current(0)
    cmb_pasta.place(width=180, height=20, x=40, y=10)
    
    los = Label(frame1, text="OS:",anchor="center")
    los.place(width=30, height=20, x=5, y=50)
    cmb_os = ttk.Combobox(frame1, values = [row for row in area_os['NUMERO_OS']], state = "disabled") #readonly
    cmb_os.current(0)
    cmb_os.place(width=180, height=20, x=40, y=50)
    
    ltipo = Label(frame1, text="Tipo:",anchor="center")
    ltipo.place(width=30, height=20, x=5, y=90)
    cmb_tipo = ttk.Combobox(frame1, values = [row for row in tipos_item['DESCRIÇÃO_TIPO_ITEM']], state = "disabled") #readonly
    cmb_tipo.current(0)
    cmb_tipo.place(width=180, height=20, x=40, y=90)
    
    l1 = Label(frame1, text="Barra de Progresso:", bg="#f0f0f0", anchor="center")
    l1.place(width=120, height=20, x=1, y=125)
    
    l2 = Label(frame1, bg="#c8c8c8", anchor="center")
    l2.place(width=400, height=20, x=5, y=150)
        
    l0 = Label(frame1, bg="#f58c32", anchor="center")
    l0.place(width=400, height=20, x=5, y=150)

    b0 = Button(lf0)
    b0.config(image=gerar_ld, command=lambda: gera_ld(cmb_pasta.get(),cmb_os.get(),cmb_tipo.get(),label = l0), width="150", height="60", bd=0)
    b0.place(x=240,y=30)
    
    bg.pack()
    frame1.mainloop()
