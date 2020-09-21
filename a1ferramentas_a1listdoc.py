
# -*- coding: utf-8 -*-
"""
Created on Fri Jan 10 09:23:46 2020

Esse programa tem por intuito gerar LISTAS DE DOCUMENOS no padrão A1 para puterior cadastro no greendocs e suportar a API de UPLOAD!
    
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
    
    api2@greendocs.net
    fwQ5vS2UZp

1. Ainda não consigo subir LD nem na produção, muito menos na homologação?
2. Como ficou a questão da pasta com a equipe W3K, alguma evolução?
3. Quando eu testar o upload de documentos, terei suporte para saber se está tudo cadastrado corretamente?

https://a1.hom.greendocs.net/api/v2/items?NomeDocumento=BLP-2121-120-M-ISO-7993&TipoItem=30029
https://greendocs.a1.ind.br/api/v2/items?NomeDocumento=BLP-2121-120-M-ISO-7993&TipoItem=30029

Endereço thunderbird:
https://live.thunderbird.net/thunderbird/start?locale=pt-BR&version=68.10.0&channel=release&os=WINNT&buildid=20200629235513

@author: marcelo.filho, Luiz.Rocha
"""

from os import listdir
import xlrd# Permite carregar excel
import numpy as np
from pandas import DataFrame, ExcelFile, ExcelWriter
from tkinter import (messagebox, Canvas, Button, LabelFrame, Toplevel, PhotoImage, IntVar, Label, ttk, Checkbutton)
from tkinter.filedialog import askopenfilename
from win32com.shell import shell, shellcon #Para verificar o nome do usuário
from requests import put, get, post #Importa a biblioteca para API´s
from requests.auth import HTTPBasicAuth #Permite realizar automaticamente a autenticação com o geendocs
from zipfile import ZipFile
from datetime import date, timedelta, datetime
from time import sleep, strftime
from openpyxl import load_workbook
import smtplib#ssl #Permite envio automágico de emails
#from email import encoders
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def GetMail():
    #Constroi o email A1 do usuário da máquina
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    mail = user[9:-8]+"@a1.ind.br" #Caso o e-mail seja requerido
    return mail

def GetUser(): #Constroi o usuário A1 da máquina
    user = shell.SHGetFolderPath(0, shellcon.CSIDL_DESKTOP, None, 0)
    usuario = user[9:-8] #+"@a1.ind.br" #Caso o e-mail seja requerido
    return usuario

def auth_gd(): #ESSA FUNÇÃO REALIZA A AUTENTICAÇÃO DO GREENDOCS
    #RETORNA UM FORMULÁRIO BASICAUTH ou sai da função caso o usuário não selecione corretamente um arquivo TXT com usuário e sehha
    try:
        with open('P:/APL/SEA/A1Ferramentas/greendocs.txt') as file:
            gr_auth = file.read()
    except:
        greendocs_log = askopenfilename("Selecione o TXT com apenas login: e senha: (deve ter ':') do Greendocs separados por linha!")
        if "greendocs.txt" in greendocs_log:
            with open(greendocs_log) as file:
                    gr_auth = file.read() 
        else:
            messagebox.showerror("Erro de Arquivo","Selecione um arquivo válido (NOME = greendocs.txt) com novo login/senha master do GD!")
            exit
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),str(gr_auth.split("\n")[1].split(":")[1].strip()))
    return authen

def m_rev(rev,rev_gd):
    """
    VERIFICA SE A REVISÃO DA gr É MAIOR OU IGUAL A REVISÃO 
    rev - Revisão vinda da GR
    rev_gd - Revisão vinda de requisição HTTP
    Retorna:
    rev_maior - Variável bool que diz se a revisão é maior ou não
    """
    rev_maior = False #Variável de controle, até que se prove o contrário
    rev_char = False # Controla se é char ou não
    rev_gd_char = False # Controla se é char ou não
    rev_com = False # Controle da variável 
    
    try:
        if "*" in rev or "*" in rev_gd:
            rev_com = True
            try:
                rev = rev.replace("*","") #Se não tem * no primeiro,
                try:
                    rev_gd = rev_gd.replace("*","") #Tem no segundo
                except:
                    pass
            except:
                rev_gd = rev_gd.replace("*","") #Tem no segundo
        
        if "+" in rev or "+" in rev_gd:
            rev_com = True
            try:
                rev = rev.replace("+","") #Se não tem * no primeiro,
                try:
                    rev_gd = rev_gd.replace("+","") #Tem no segundo
                except:
                    pass
            except:
                rev_gd = rev_gd.replace("+","") #Tem no segundo 
        if "_Comment" in rev or "_Comment" in rev_gd:
            rev_com = True
            try:
                rev = rev.replace("_Comment","") #Se não tem * no primeiro,
                try:
                    rev_gd = rev_gd.replace("_Comment","") #Tem no segundo
                except:
                    pass
            except:
                rev_gd = rev_gd.replace("_Comment","") #Tem no segundo
        
        if "_CMM" in rev or "_CMM" in rev_gd:
            rev_com = True
            
            try:
                rev = rev.replace("_CMM","") #Se não tem * no primeiro,
                try:
                    rev_gd = rev_gd.replace("_CMM","") #Tem no segundo
                except:
                    pass
            except:
                rev_gd = rev_gd.replace("_CMM","") #Tem no segundo
                
        if "%2B" in rev or "%2B" in rev_gd:
            rev_com = True
            try:
                rev = rev.replace("%2B","") #Se não tem * no primeiro,
                try:
                    rev_gd = rev_gd.replace("%2B","") #Tem no segundo
                except:
                    pass
            except:
                rev_gd = rev_gd.replace("%2B","") #Tem no segundo
        
    except:
        pass
    try:
        rev_conv = int(rev) #Tenta converter para inteiro
        rev_gd_conv = int(rev_gd) #Tenta converter para inteiro
        if rev_com:
            rev_maior = (rev_conv >= rev_gd_conv) # Verificação numérica
        else:
            rev_maior = (rev_conv > rev_gd_conv)
    except:
        
        if len(rev) == 10: #Se houver exatamente 10 dígitos na revisão é porque é uma data
            rev_gd_conv = rev_gd.split(".")
            rev_conv = rev.split(".")
            #rev_maior = (rev_gd_conv[2])
            m = [False,False,False]
            for i in range(2):
                m[i] = (int(rev_conv[i]) > int(rev_gd_conv[i]))
                
            if (m[2]): #Se o ano for maior, a revisão é maior, então
                rev_maior = True
            else: #Se não for maior
                if(m[1]): #Verifica se o mês é maior
                    rev_maior = True
                else: #Se o mês não for maior
                    if(m[0]): #Se o dia for maior
                        rev_maior = True
        elif (len(rev) == 1 or len(rev) == 2) and (len(rev_gd) == 1 or len(rev_gd) == 2): #Verificação não numérica
            # São três situações:ambos são letras, rev é levtra e rev_gd não ou rev_gd é letra e rev não
            try: #Verifica se rev é char
                int(rev)
            except:
                rev_char = True
            try: #Verifica se rev_gd é char
                int(rev_gd)
            except:
                rev_gd_char = True

            if rev_char and rev_gd_char: #Se ambas forem Char
                if (65 <= int(ord(rev)) <= 90): #Se a revisão for um char maiúsculo
                    if (65 <= int(ord(rev_gd)) <= 90): #Se a revisão do greendocs for char maiúsculo
                        if rev_com:
                            rev_maior = (rev >= rev_gd) #Verifica se a rev da gr é maior que a rev do gd
                        else:
                            rev_maior = (rev > rev_gd)
                    elif (97 <= int(ord(rev_gd)) <= 122): #Se for Minúsculo 
                        if rev_com:
                            rev_maior = (int(ord(rev)) >= int(ord(rev_gd))-30) # Um é minusculo e o outro maiusculo
                        else:
                            rev_maior = (int(ord(rev)) > int(ord(rev_gd))-30)
                elif (97 <= int(ord(rev)) <= 120): #Se a revisão for um char minúsculo
                    if (65 <= int(ord(rev_gd)) <= 90): #Se a revisão do greendocs for char maiúsculo
                        if rev_com:
                            rev_maior = (int(ord(rev))+30 >= int(ord(rev_gd))) #Verifica se a rev da gr é maior que a rev do gd
                        else:
                            rev_maior = (int(ord(rev))+30 > int(ord(rev_gd))) #Verifica se a rev da gr é maior que a rev do gd
                    elif (97 <= int(ord(rev_gd)) <= 122): #Se for Minúsculo 
                        if rev_com:
                            rev_maior = (int(ord(rev)) >= int(ord(rev_gd))) # Um é minusculo e o outro maiusculo  
                        else:
                            rev_maior = (int(ord(rev)) > int(ord(rev_gd))) # Um é minusculo e o outro maiusculo  
                        
            elif not(rev_char) and (rev_gd_char): # Rev não é char e Rev_Gd é
                if (65 <= int(ord(rev_gd)) <= 90): #Maiúsculo
                    if rev_com:
                        rev_maior = (int(rev) >= int(ord(rev_gd))-64)
                    else:
                        rev_maior = (int(rev) > int(ord(rev_gd))-64)
                elif (97 <= int(ord(rev_gd)) <= 122): # Minúsculo
                    if rev_com:
                        rev_maior = (int(rev) >= int(ord(rev_gd))-96)
                    else:
                        rev_maior = (int(rev) > int(ord(rev_gd))-96)
                    
            elif (rev_char) and not(rev_gd_char): # Rev_Gd não é char mas rev é
                if (65 <= int(ord(rev)) <= 90):#Maiúsculo
                    if rev_com:
                        rev_maior = (int(ord(rev))-64 >= int(rev_gd))
                    else:
                        rev_maior = (int(ord(rev))-64 > int(rev_gd))
                elif (95 <= int(ord(rev)) <= 122):# Minúsculo
                    if rev_com:
                        rev_maior = (int(ord(rev))-94 >= int(rev_gd))
                    else:
                        rev_maior = (int(ord(rev))-94 > int(rev_gd))
            else: # Ambas 
                if rev_com:
                    rev_maior = (int(rev) > int(rev_gd))
                else:
                    rev_maior = (int(rev) >= int(rev_gd))
        #else: #Vê quem é mais cumprido
        #    rev_maior = (len(rev) > len(rev_gd))
    return rev_maior
                
def cons_nome(documento, rev, tipo_item, os, main_url): #Essa função consulta cadastro por meio do nome fornecido  
    """
    Existem seis possíveis retornos para essa função:
    True - Significa que a consulta funcionou e o arquivo já foi cadastrado e está apto a ser atualizado 
    False - Caso o documento não seja encontrado no sistema ou os parâmetros da requisição sejam incorretos
    conex - Retorna erro de conexão caso haja excessão na requisição e um pop-up informará o usuário com o erro
    Letra - Revisão com 'COM COMENTÁRIOS' que não pode ser subido na mesma GR
    OS ERRADA - Indica que a ultima revisão de documento foi cadastrada em outra OS, então o programa gera novo cadastro (POST)
    REV - Revisão da GR menor ou igual a revisão do greendocs, documento vai para LD r
    """
    
    authen = auth_gd()
    
    if type(documento) != str or ".0" in str(documento)[-2:]:
        try:
            documento = str(int(documento))
        except:
            pass
    
    re = "https://"+main_url+"/api/v2/items?NomeDocumento=" + str(documento) + "&TipoItem="+str(tipo_item)
    #print("\n\nCONSULTA DO DOCUMENTO:"  + str(documento))
    try: #Estava dando erro de DLL, nas seguintes: getcwd()+r"\DLL\libcrypto-1_1-x64.dll",getcwd()+r"\DLL\libssl-1_1-x64.dll aí deu boa
        req = get(re, auth=authen)
    except Exception as err:
        messagebox.showerror("Erro!",err)
        return "conex"
    
    if req.text == "":
        av = "O texto da requisição voltou vazia! Esse erro é faltal, entre em contato com a W3K, a requisição foi:"
        messagebox.showerror("Erro!",f"{av} {re}! O código de status é {req.status_code}!")
        exit
        
    # Atividades que indicam que o item encontra-se em revisão
    em_revi = ("Em Revisao" in req.text  or "Alterar sem Subir Revisão" in req.text or "Alterar sem Revisao" in req.text or "Aguardando Emissão" in req.text or
               "Em aprovação EXT" in req.text or "Aprovado EXT" in req.text or "Aguardando Emissão EXT" in req.text or
               "Upload Responsável EXT" in req.text or "Verificação Documentação EXT" in req.text or "Em Alteração EXT" in req.text or 
               "Em_Alteracao" in req.text or "Aprovado_EXT" in req.text or "Em_aprovacao" in req.text or "Verificacao_Documentacao" in req.text or
               "Upload_Responsavel" in req.text)
    
    req_certa = ((not("No document with Name" in req.text) or not("Incorrect Parameters" in req.text)) and not(req.status_code != 200))
    
    if req_certa and not("Com Comentários" in req.text) and not(em_revi): 
        #Se o documento estiver cadastrado e a resputa for 200 (online)
        if ("Finalizadoext" in req.text or "Disponível para informação" in req.text):
            #Se for nulo, o documento deve ser liberado pelo setor de documentação
            print('A OS É = ' + str(os))
            if (str(os) in req.text): #Resolve o problema com as OS 
                #Se chegou até aqui, tem tudo pra dar certo, correto? NÃO, TEM MAIS
                try: #Tenta consultar a revisão pelo ID da revisão 
                    id_rev = req.text.split('ID_Revisao":')[1].split(",")[0].strip('"')
                    req_rev = get("https://"+main_url+"/api/v2/items?ID_Revisao=" + str(id_rev) + "&TipoItem="+str(tipo_item), auth=authen)
                    if "No document with ID" in req_rev.text or "An error has occurred." in req_rev.text: #Se não encontrou usa num cliente mesmo
                        rev_gd = req.text.split('Revisao_do_cliente":')[1].split(",")[0].strip('"')
                    else: #Se por algum MILAGRE encontrar, então a revisão correta é retornada
                        rev_gd = req_rev.text.split('"Numero_Revisao":')[1].split(",")[0].strip('"')
                except:
                    rev_gd = req.text.split('Revisao_do_cliente":')[1].split(",")[0].strip('"')
                
                print("Rev GD = "+str(rev_gd))
                if m_rev(rev,rev_gd):
                    return True
                else:                
                    print("Revisão errada "+str(rev))
                    return "REV"
            else:
                return "OS ERRADA"
        else:
            return "nao" #Se não estiver disponível
    elif "Incorrect Parameters" in req.text and not("Com Comentários" in req.text) and not(em_revi):
        print(f"incorrect {req.text}")
        return False
    elif "Com Comentários" in req.text and not(em_revi):
        return "Letra"
    elif "No document with Name" in req.text:
        print(f"incorrect no document {req.text}")
        return False
    elif em_revi: 
        #Mais um caso, se o documento estiver em revisão então esse documento vai para lista de erros
        return "em_rev"
    else: # Qualquer situação não mapeada irá disparar falso + ncad no console
        #print("n cad")
        print(f"ELSE GERAL {req.text}")
        return False #Se não estiver cadastrado

def p_chave(tit, cadastro): # Essa função define a palavra chave do documento em função do título e da diciplina
    
    chaves = cadastro.parse(sheet_name=6)
    lista_conj = chaves["CONJ"]
    lista_bomba = chaves["BOMB"]
    des = ""
    
    # Tenta encontrar a lista de conjuntos no título fornecido
    for (k,con) in lista_conj.items():
        if str(con) in tit:
            des = "desenho de conjunto" # Define o desenho da bomba
            break

    if not(des): #Se não encontrou o tipo de desenho, procura na lista de bombas
        for (j,bom) in lista_bomba.items(): #Para cada probabilidade de bomba na lista das bombas
            if str(bom) in tit: # Se a sequencia de caracteres da bomba estiver no título
                des = "desenho da bomba" # Define o desenho da bomba
                break
    
    if not(des): #Se não encontrou em nenhuma das duas listas
        des = "desenho de detalhe" # Define o desenho da bomba
    
    return des
    
def rev_anterior(codigo,revis,tipo_item, main_url):    
    #Essa função determina a revisão anterior de um documento e pode retornar a revisão recebida caso não encontre anterior
    authen = auth_gd()
    try: #Estava dando erro de DLL, nas seguintes: getcwd()+r"\DLL\libcrypto-1_1-x64.dll",getcwd()+r"\DLL\libssl-1_1-x64.dll aí deu boa C-07-835462-024-K-DRW-0375
        #
        #codigo = "C-07-835462-743-P-LST-0002"
        req_sim = get("https://"+main_url+"/api/v2/items?NomeDocumento=" + str(codigo) + "&TipoItem="+str(tipo_item)+"&retornaMetadados=SIM", auth=authen)
        
    except Exception as err:
        messagebox.showerror("Erro!",err)
        return "conex"
    try:
        id_rev = req_sim.text.split('ID_Revisao":')[1].split(",")[0].strip('"')
        req_rev = get("https://"+main_url+"/api/v2/items?ID_Revisao=" + str(id_rev) + "&TipoItem="+str(tipo_item)+"&retornaMetadados=SIM", auth=authen)
        if "No document with ID" in req_rev.text: #Se não encontrou usa num cliente mesmo
            rev_gd = req_sim.text.split('Revisao_do_cliente":')[1].split(",")[0].strip('"')
        else: #Se por algum MILAGRE encontrar, então a revisão correta é retornada
            rev_gd = req_rev.text.split('"Numero_Revisao":')[1].split(",")[0].strip('"')
        slash = "-----------------ANT-----------------"
        print(f'\n{slash}\nREV DO GREENDOCS = {rev_gd}\nREV GR = {revis} \n{slash}')
        return rev_gd
    except Exception as erro:
        try:
            req_rev = int(revis) - 1
        except:
            req_rev = revis
        print(f'A revisão anterior do doc não foi encontrada, devido ao erro {erro}, retornando rev atual menos 1 se for int')
        return req_rev
    
def unzip(dir_doc,**kwargs):
    """
    Extrai todos os arquivos de todas as pastas zipadas
    saveas: str
        Onde salvar.
    path: str
        Diretório onde estão os arquivos
    Retorna True assim que descompacta dotos os arquivos,
    Se não for possível, a função retorna falso.
    """
    
    label = kwargs.get("label")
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
        if ".zip" in file and file[2] =="-":
            with ZipFile(dir_doc+"/"+file) as myzip:
                name_list = myzip.namelist()
                for name in name_list:
                    try:
                        myzip.extract(name, path=dir_doc+"/")
                    except Exception as Ex: 
                        messagebox.showerror("Erro!","Erro na descompactação do arquivo:"+ str(dir_doc+"/"+file +" \n") + str(Ex))
                        return False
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

def ver_pend(ldq,name_lis,dir_doc,tipo_item,authen,main_url):
    """
    Verifica os documentos que estão em pendência e assinala os correspondentes da LD em questão (ldq) 
    ao final retorna um relatório do que foi revisado.
    """

    url_cons = 'https://'+main_url+f'/api/v2/items?projeto=30020&idTipoItem={tipo_item}&camposPesquisa='
    url_cons += "{16:'0|_|Docs. Externos - Aguardando Emissão EXT'}"
    pend = get(url_cons,auth=auth_gd())
    
    #print("Status da pendência = " + str(pend.status_code))

    lista_pend = [] #Cria a variável com a lista de pendências
    
    for i in range(ldq.nrows):
        if ldq.cell(rowx=i,colx=0).value != "" and (ldq.cell(rowx=i,colx=0).value in pend.text):
            lista_pend.append(ldq.cell(rowx=i,colx=0).value)
        elif ldq.cell(rowx=i,colx=2).value != "" and (ldq.cell(rowx=i,colx=2).value in pend.text):
            lista_pend.append(ldq.cell(rowx=i,colx=2).value)
        elif ldq.cell(rowx=i,colx=4).value != "" and (ldq.cell(rowx=i,colx=4).value in pend.text):
            lista_pend.append(ldq.cell(rowx=i,colx=4).value)
            
    #print(pend.text)
    if len(lista_pend)>1: #Caso a lista tenha tamanho superior a 0, um txt é criado na mesma pasta
        txt = open(dir_doc+"/"+str(name_lis)+".txt", "w") #Abre o arquivo TXT ou cria um novo caso não esteja criado
        txt.write("Documentos que estão Pendentes no greendocs:\n\n") #Escreve essa frase no arquivo selecionado
        j = 0
        for i in range(0,len(lista_pend),1): #Varre o vetor de arquivos que não estão em nenhuma das linhas
            if len(lista_pend[i]) > 0: #Evita escrever valores inexistentes
                txt.write(lista_pend[i]+"\n\n") #Escreve o arquivo em uma nova linha e pula duas
                j += 1
            next
        if j>0: #Só dispara a mensagem se houver pelo menos um item na pendência
            messagebox.showwarning("Aviso","Foram encontrados "+str(j)+" Documentos da lista em pendência!")
        txt.close() #Fecha o arquivo TXT após escrever os itens

def Verifica(direc,os,tipo): #Essa função verifica se estão corretos os parâmetros informados no checkbox
    #Só retorna Tru se todas as informações estiverem preenchidas corretamente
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

def tuple_lista(dicio_col):
    """
    Essa função recebe a coluna de um dicionário (Tuple) e retorna uma lista, auxiliando
    o envio automágico de e-mails onde:
    dicio_col: é a coluna em forma de dicionário e
    return: Lista com os valores da coluna
    """
    #Coleta apenas a coluna com os codigos da GR
    lista = [] #Cria a lista final com os códigos da GR
    for cod in dicio_col.items():
        lista.append(cod[1])
    return lista
    
def envia_email(docs, cadastro, os, user_final):
    """
    Envia e-mail automático para documentação a cada GR que é cadastrada 
    docs: Dicionário com as informações dos documentos cadastrados
    Não retorna valor, apenas executa a ação de enviar e-mails como resultado.
    """
    us =  cadastro.parse(sheet_name=8) #Todos os e-mails x disciplina
    emails = [] #Cria lista que irá receber os e-mails selecionados
    
    #Configura e-mail padrão de envio e 
    port = 25 #Porta de envio dos emails automágicos
    smtp_server = "smtp.a1.ind.br" #Servidor A1
    env_email = "listdoc@a1.ind.br"#"documentos@a1.ind.br"  # E-mail da documentação
    #senha = "!Engenhariaa1ind.." # Senha da documentação KKKKKK
    nl = chr(10) #Permite pular linha em 'fstrings'
    bar = "------------------------------------------------------------------------------"
    
    for disciplina in docs["disciplina"].drop_duplicates(): #Varre os dados da mesma disciplina dentro do OF
        
        dict_disc = docs[docs["disciplina"]==disciplina] #Cria o dicionário da disciplina em questão
        emails = tuple_lista(us[us["Disciplina"] == disciplina]["Email"])
        
        #Quebra as colunas desse dicionário
        cods_gr = tuple_lista(dict_disc["codigo_gr"]) #Coleta apenas a coluna com os codigos da GR
        #datas_gr = tuple_lista(dict_disc["datas_gr"]) #Cria lista com as datas da GR
        cods = tuple_lista(dict_disc["codigo"]) #Cria lista dos códigos de mesma disciplina
        revs = tuple_lista(dict_disc["revisao"]) #Cria lista das revisões
        titulos = tuple_lista(dict_disc["titulo"]) #Cria lista dos títulos
        finalidades = tuple_lista(dict_disc["finalidade"]) #Cria lista das finalidades
        tags = tuple_lista(dict_disc["tag"]) #Cria lista de todas as tags
        
        # Cria assunto e texto de corpo do e-mail
        subject = f"DOCUMENTOS EXTERNOS DA OS {os} E DISCIPLINA {disciplina.split('- ')[1].upper()}, ENCONTRAM-SE CADASTRADOS!"
        
        texto = f"Os documentos externos foram cadastrados por {user_final}, cujos códigos são:\n\n"
        for i in range(0,len(cods),1):
            texto += f"Código do Documento: {cods[i]}{nl}Revisão: {revs[i]}{nl}Título do Documento: {titulos[i]}{nl}"
            texto += f"Finalidade: {finalidades[i]}{nl}Tag do Documento: {tags[i]}{nl}Código da GR: {cods_gr[i]}{nl}{bar}{nl}"
        
        texto += "\nE-mail automático enviado pela ferramenta A1_List_Doc."
        
        emails.append("documentos@a1.ind.br")
        
        if not(GetMail() in emails):
            emails.append(GetMail())
        
        env_mail(env_email,emails,subject,texto,smtp_server,port) #Envia o e-mail aos destinatários
        

def env_mail(env_email,emails,subject,texto,smtp_server,port):
    """
    Envia e-mail utilizando os seguintes argumentos, todos em formato de string, exceto 'port':
    1. env_email: Endereço de E-mail que irá disparar os e-mails aos receptores (emails);
    2. emails: São os endereços de e-mail dos receptores;
    3. subject: Assunto do e-mail, string de linha única;
    4. texto: Texto da mensagem que deseja ser disparada no email;
    5. smtp_server: Servidor que será utilizado para disparar os e-mails, padrão: smtp.a1.ind.br
    6. port: Porta do servidor, pode ser int e o padrão é na porta int(25) [25]
    Ao final, a função encerra o servidor, sem retornar valores.
    """
    
    # Cria uma mensagem com várias partes, assunto, etc...
    message = MIMEMultipart()
    message["From"] = env_email
    message["To"] = ", ".join(emails) # Cria lista de e-mails separada por vírgulas
    message["Subject"] = subject
    message["Organization"] = "A1 Engenharia"
    message["Auto-Submitted"] = "yes"
    message["X-Auto-Response-Suppress"] = "OOF, DR, NDR, RN, NRN"
    message["Procedence"]= "bulk"
    message["X-A1-App"] = "ListDoc v1.7.0"
    message.attach(MIMEText(texto, "plain")) #Anexa a mensagem ao e-mail
    
    #context = ssl.create_default_context()
    corpo = message.as_string()
    with smtplib.SMTP(smtp_server, port) as server:
        server.sendmail(env_email, emails, corpo.encode("utf-8"))
        server.quit() #Fecha o servidor após finalizar

def cadastra_LD(df):
    """
    Acrescenta o DataFrame [df] com os dados da LD processada e salva na planilha P:\APL\SEA\a1_list_doc.xlsx
    Parametros: df = dataframe que será salvo no arquivo excel
    """
    
    #Declara os valores de cadastro, só pode ser mudado após atualização do software
    sheet_name='ld_cad'
    startrow=None
    filename="P:/APL/SEA/a1_list_doc_t.xlsx"

    writer = ExcelWriter(filename, engine='openpyxl') #Cria um escritos de XLSX

    try: #Tenta abrir e coletar os dados da planilha LISTdoc
        writer.book = load_workbook(filename)
        startrow = writer.book[sheet_name].max_row #A linha de início é a ultima do documento, para acrescentar os dados

        writer.sheets = {ws.title:ws for ws in writer.book.worksheets} #COPIA PLANILHAS EXISTENTES
    except Exception as ex: #Se der errado, provavelmente é porque corromperam ou mataram o arquivo list_doc na pasta P:\APL\SEA
        messagebox.showwarning("Aviso","NÃO foi possível cadastrar a LD "+str(df[0])+" Devido ao erro: " + str(ex))
        pass

    startrow = writer.book[sheet_name].max_row #Tenta fazer mesmo em caso de excessão uma segunda vez

    df.to_excel(writer, sheet_name, startrow=startrow, index=False, header=False)# Formata os dados
    writer.save() # Salva nas planilhas
    
def pload_new(val_pasta,num_os,tipoitem,main_url,user_final,header,cadastro,**kwargs): #Essa função realiza upload dos arquivos novos
    
    tipos_item = cadastro.parse(sheet_name=2)
    tipo_itens = tipos_item[tipos_item["DESCRIÇÃO_TIPO_ITEM"] == tipoitem]["NUMERO"]
    tipo_item = tipo_itens[tipo_itens.index[0]]
    os = num_os
    pasta = val_pasta
    upload_lds("Lista_Doc_Novos_",pasta,os,tipo_item,main_url,user_final,header,cadastro,label = kwargs.get("label"))

def pload_com(pasta,num_os,tipo_item,main_url,user_final,header,cadastro,**kwargs): # Envia os dados e chama a função de upload respectiva
    os = num_os
    upload_lds("Lista_Doc_COMENTADOS_",pasta,os,tipo_item,main_url,user_final,header,cadastro,label = kwargs.get("label"))

def upload_lds(nome_lista,pasta,num_os,tipoitem,main_url,user_final,header,cadastro,**kwargs): #Essa função gera uma LD com os dados provenientes da lista de documentos da ANDRITZ, com a formatação A1
    """
    Tal função realiza upload dos dois tipos de listas no greendocs, tanto as Novas quantos as com revisão letra em formato de LD.
    """
    #globa tipo_item, authen, user_final, os, cadastro, pasta, main_url, header, hj
    
    authen = auth_gd() #Utiliza a função para ler um txt e retorna a request de autenticação no GD
    
    area_os,tipos_item,unidades,usuarios = load_cad(cadastro)
    try:
        usuario = usuarios[usuarios["LOGIN_USUARIO"] == GetUser()]["NOME_COMPLETO_USUARIO"] #Encontra correspondência entre as colunas
        user_final = usuario[usuario.index[0]]
    except:
        messagebox.showwarning("Aviso","Cadastre o nome completo associado ao login: " + GetUser() + "\nNa planilha de usuários do caminho: \nP:\APL\SEA\a1_list_doc.xlsx")
        #user_final = GetUser()
        user_final = ""
    
    lista_novos = ""
    arq_blank_new = []
    disc_doc = DataFrame({})
    label = kwargs.get("label") # Carrega label pa
    windup = True  # Variável de controle do tipo de LD
    disciplinas = cadastro.parse(sheet_name=1) #Carrega o book das disciplinas
    os = num_os

    # Extrai os tiipos de item da planilha de cadastro 
    tipos_item = cadastro.parse(sheet_name=2)
    tipo_item = tipos_item[tipos_item["DESCRIÇÃO_TIPO_ITEM"] == tipoitem]["NUMERO"]
    tipo_item = tipo_item[tipo_item.index[0]]

    dir_FILE = askopenfilename()
    try:
        FILE = dir_FILE.split("/")[-1]
        dir_doc = dir_FILE.replace("/"+FILE,"")
        txt_dt = open(dir_doc+"/Relatorio_tempo.txt", "w") #Abre o arquivo TXT ou cria um novo caso não esteja criado
        txt_dt.write("TEMPO DE CADASTRO: ")
        arqs = listdir(dir_doc)
        lista_novos = FILE
        #print(lista_novos)
        if not((nome_lista in FILE or "REV_MENOR" in FILE) and (".xls" in FILE)):
            messagebox.showerror("ERRO!","Selecione Uma lista de documentos novos gerada pelo A1_List_Doc!")
            windup = False
            return
    except:
        messagebox.showerror("ERRO!","Selecione um arquivo válido!")
        return
    #1tab
    if lista_novos and windup:
        try: #Tenta abrir o arquivo do excel com as ld´s NOVAS
            ld_nova = ExcelFile(dir_doc + "/" + lista_novos) #abre a workbook que contém o arquivo
            ld_new = ld_nova.parse(sheet_name = "LD")
            ld_nova_xlrd = xlrd.open_workbook(dir_doc + "/" + lista_novos) #abre a workbook que contém o arquivo
            ld_new_xlrd = ld_nova_xlrd.sheet_by_index(0)
            lista_novos = ""
        except:
            messagebox.showwarning("Aviso","Gere uma Lista de Documentos para prosseguirmos (não encerre o programa)!")
            return #Quebra a função e o fluxo do programa, avisando o usuário
        
        lista_novos = "" #Reinicia a variável da lista de novos documentos OU cadastrados com revisão letra
        if messagebox.askyesno("Aviso","Você tem certeza que os itens da LD "+str(lista_novos)+" estão corretos e devem ser atualizados (nova rev)?"):
            n_doc = 1
            n_arqs = ld_new.shape[0]
            
            if nome_lista == "Lista_Doc_COMENTADOS_":
                label.place(width=400)
                label.configure(text="Iniciando Upload dos comentados")
                label.update()
            else: #Senão, com certeza será de documentos novos
                label.place(width=400)
                label.configure(text="Iniciando Upload dos novos")
                label.update()
            f = ld_new.shape[0]+1
            
            ti = datetime.now() #Reeinicia a variável ti do tempo inicial da GR
            
            for i in range(f): #Esse for varre por linha a planilha selecionada
                if(i>0 and i<=ld_new.shape[0]): #Pula as linhas do cabeçalho
                    
                    arq_tx_new = ""
                    arq_lin = "" #Variável do arquivo da linha em questão
                    
                    for arq in arqs: #Loop responsável por encontrar o arquivo na linha da planilha
                        ext_arq = arq.split(".")[-1]
                        ext = "." + ext_arq
                        arq_name = arq.replace(ext,"")
                        if (not((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) and ((arq_name in ld_new_xlrd.cell(rowx=i,colx=0).value) or 
                               (arq_name in ld_new_xlrd.cell(rowx=i,colx=2).value) or (arq_name in ld_new_xlrd.cell(rowx=i,colx=4).value)) and 
                               not(".zip" in arq and (arq[2]=="-") and (len(arq) < 15))):
                            arq_lin = arq #Arquivo da linha em questão
                        elif ((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) or (".zip" in arq):
                            print(arq)
                        else:
                            arq_tx_new = arq_name #O arquivo não está na lista
                        next
                    try:
                        arqs.remove(arq_lin) #Remove o arquivo da lista de arquivos, impossibilitanto repetição
                    except:
                        pass
                    
                    print("Arquivo da linha: "+str(arq_lin))
                    if arq_lin: #Se o arquivo da linha não for vazio
                        #A disciplina é utilizado no método put dos metadados
                        ext_arq = arq_lin.split(".")[-1]
                        ext = "." + ext_arq
                        
                        nome_ex = "" #Nome existente
                        if ld_new["CÓDIGO"].isin([arq_lin.replace(ext,"")]).any(): #Verifica se o nome principal já não está cadastrado e Faz uma requisição para validar se o doc é cad
                            nome_ex = ld_new[ld_new["CÓDIGO"] == arq_lin.replace(ext,"")]["CÓDIGO"] #Esse é o nome existente da primeira condição
                        elif ld_new["NÚMERO CLIENTE 1"].isin([arq_lin.replace(ext,"")]).any():
                            nome_ex = ld_new[ld_new["NÚMERO CLIENTE 1"] == arq_lin.replace(ext,"")]["CÓDIGO"]
                        elif ld_new["NÚMERO CLIENTE 2"].isin([arq_lin.replace(ext,"")]).any():
                            nome_ex = ld_new[ld_new["NÚMERO CLIENTE 2"] == arq_lin.replace(ext,"")]["CÓDIGO"]
                        else: #Se o primeiro nome estiver cadastrado
                            nome_ex = ""
                        
                        # Tenta converter o nome existente para string
                        try:
                            cod = nome_ex[nome_ex.index[0]]
                        except:
                            print("nome ex da exception = " + str(nome_ex))
                            cod = ''
                        
                        #try: #Tenta extrair os dados, se der errado, catch ex as ex
                        for arqi in arqs:
                            if ".xls" in arqi and ld_new_xlrd.cell(rowx=i,colx=10).value in arqi[0:9]:
                                gr_book = xlrd.open_workbook(dir_doc + "/" + arqi) #abre a workbook que contém o arquivo da GR ORIGINAL
                                gr_or = gr_book.sheet_by_index(0)
                                for j in range(gr_or.nrows):
                                    if(j>8 and j<=gr_or.nrows): #Pula as linhas do cabeçalho
                                        if (cod in gr_or.cell(rowx=j,colx=1).value) or (cod in gr_or.cell(rowx=j,colx=2).value) or (cod in gr_or.cell(rowx=j,colx=3).value):
                                            autor = gr_or.cell(rowx=j,colx=9).value
                                            print("\nO Autor:\n"+str(autor)+"\n")
                                            disp = gr_or.cell(rowx=j,colx=4).value #Pega displicina
                                            print("\nA Disciplina:\n"+str(disp)+"\n")
                                            
                                            # Nova funcionalidade de palavra chave
                                            if disp == "K - Equipment" or disp == "T - Tank, Tower, Vessel":
                                                keyword = p_chave(str(ld_new_xlrd.cell(rowx=i,colx=6).value),dir_doc,tipo_item,authen,main_url)
                                            else:
                                                keyword = ""
                                            
                                            discip = disciplinas[disciplinas["Discipline"] == disp]["Disciplina"] #Encontra correspondência entre as colunas
                                            print('DISICPLINA N CONV = ' + str(discip))
                                            try: #Escolhe disciplina
                                                disciplina = discip[discip.index[0]]
                                            except:
                                                print(disciplina)
                                                disciplina = ""
                                            #Aprovador
                                            try:
                                                aprov = disciplinas[disciplinas["Discipline"] == disp]["Aprovador"]
                                                print("Aprovador = " + str(aprov))
                                                aprov = aprov[aprov.index[0]]
                                            except Exception as ex:
                                                print("\nDeu erro no aprovador:"+str(aprov)+" da displicina: "+str(disciplina)+"\nRuim = "+str(ex)+"\n")
                                                aprov = ""
                                            break
                        #except Exception as ex:
                        #    print("O arquivo de código: "+ str(cod) + " Apresentou: \n" + str(ex))
                            
                        print("nome ex = " + str(cod))
                        if len(cod)>0: #Se o nome excluso não for vazio    
                            #PLOAD dos documentos
                            revs = str(ld_new_xlrd.cell(rowx=i,colx=3).value)
                            #Update da informação
                            #Datas de hoje e de prazo
                            hoje = str(date.today()).replace("-","/")+" 00:00:00"
                            hj = hoje[8:10]+hoje[4:8]+hoje[0:4]+hoje[10:]
                            prazo = str(date.today() + timedelta(days=7)).replace("-","/")+" 00:00:00"
                            pz = prazo[8:10]+prazo[4:8]+prazo[0:4]+prazo[10:]
                            rev_doc = str(ld_new_xlrd.cell(rowx=i,colx=1).value)
                            rev_doc2 = str(ld_new_xlrd.cell(rowx=i,colx=5).value)
                            data_gr = str(ld_new_xlrd.cell(rowx=i,colx=9).value)
                            n_cliente_1 = str(ld_new_xlrd.cell(rowx=i,colx=2).value)
                            n_cliente_2 = str(ld_new_xlrd.cell(rowx=i,colx=4).value)
                            titulo = str(ld_new_xlrd.cell(rowx=i,colx=6).value)
                            finalidade_final = str(ld_new_xlrd.cell(rowx=i,colx=11).value)
                            cod_gr = str(ld_new_xlrd.cell(rowx=i,colx=10).value)
                            tg = str(ld_new_xlrd.cell(rowx=i,colx=12).value).strip(" ")

                            if tg == " " or tg == "":
                                tg = ""
                            if not(";" in tg) and not(tg == " " or tg == ""):
                                tg = tg.replace(" ",";")
                            if ";;" in tg:
                                tg = tg.replace(";;","")
                            tag = tg.replace(";",",")
                            
                            """
                            if ".0" in rev_doc:
                                rev_doc = rev_doc.replace(".0","")
                            
                            if "_CMM" in rev_doc:
                                rev_doc = rev_doc.replace("_CMM","")
                            """
                            # Será cadastrado manualmente no sistema do GD
                            if autor == "A1":
                                autor = "A1 Engenharia"
                            elif autor == "AOY":
                                autor = "Andritz AOY"
                            # Inserir nos campos os INÚMEROS DADOS da LD escolhida e editada pela documentação
                            
                            if "+" in rev_doc or "+" in revs or "+" in rev_doc2:
                                campos_text = '{"Nome_Documento":"'+str(cod)+'","NomeAtividade":"Disponível para informação","Finalidade_do_documento":"'+str(finalidade_final)+'",'
                                campos_text += '"Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(revs.replace("+","*"))+'","Numero_do_Cliente_2":"'+str(n_cliente_2)+'",'
                                campos_text += '"Revisao_do_cliente_2":"'+str(rev_doc2.replace("+","*"))+'","Cadastrado_Por":"'+str(user_final)+'","Pastas":"'+str(pasta)+'","GR_Cliente":"'+str(cod_gr)
                                campos_text += '","Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Prazo_de_Retorno":"'+str(pz)+'","Data_Revisao":"'+str(hj)+'","StatusEXT":"",'
                                campos_text += '"Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(titulo)+'","Entrega_realizada":"'
                                campos_text += str(hj)+'","Status":"","Proprietario_do_documento":"'+str(autor)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'
                                campos_text += str(os)+'","Aprovacao_do_Cliente_":"Não","Usuario_aprovador":"'+str(aprov)+'","AtividadeDestino":"Disponível para informação","PalavraChave":"'+str(keyword)+'"}'
                            #Campos para update de datas
                            else:
                                campos_text = '{"Nome_Documento":"'+str(cod)+'","NomeAtividade":"Disponível para informação","Finalidade_do_documento":"'+str(finalidade_final)+'",'
                                campos_text += '"Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(revs)+'","Numero_do_Cliente_2":"'+str(n_cliente_2)+'",'
                                campos_text += '"Revisao_do_cliente_2":"'+str(rev_doc2)+'","Cadastrado_Por":"'+str(user_final)+'","Pastas":"'+str(pasta)+'","GR_Cliente":"'+str(cod_gr)
                                campos_text += '","Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Prazo_de_Retorno":"'+str(pz)+'","Data_Revisao":"'+str(hj)+'","StatusEXT":"",'
                                campos_text += '"Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(titulo)+'","Entrega_realizada":"'
                                campos_text += str(hj)+'","Status":"","Proprietario_do_documento":"'+str(autor)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'
                                campos_text += str(os)+'","Aprovacao_do_Cliente_":"Não","Usuario_aprovador":"'+str(aprov)+'","AtividadeDestino":"Disponível para informação","PalavraChave":"'+str(keyword)+'"}'
                            
                            rev_ant = rev_anterior(cod,rev_doc,tipo_item) #Determina a revisão anterior do documento
                            
                            print(campos_text)
                            
                            # ,"Pastas":"Externos"
                            rev_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&Usuario={user_final}&TipoItem={tipo_item}&AtividadeDestino=Upload_Responsavel&RevisaoDocumento={rev_ant}'
                            req_rev = put(rev_url, auth=authen)
                            update_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&Usuario={user_final}&TipoItem={tipo_item}&Usuario={user_final}'
                            update_url += f'&Campos={campos_text}&RevisaoDocumento={rev_doc}&GerarRevisao=SIM'
                            
                            #Requisição que envia somente as TAGS
                            campo_tag = '{"TAG":"'+str(tag)+'"}'
                            tag_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Campos={campo_tag}'
                            req_tag = put(tag_url, auth = authen, headers = header)
                            print(f"Subida de Tag: {req_tag.status_code}")
                            
                            url = 'https://'+main_url+f'/api/v2/files?NomeDocumento={cod}&Usuario={user_final}&TipoItem={tipo_item}'#&RevisaoDocumento={rev_doc}'
                            req_pdate = put(update_url, auth=authen, headers = header)
                            print(dir_doc + "/" + arq_lin)
                            
                            print("A REVISÃO É EXATAMENTE: "+str(rev_doc))
                            
                            try:
                                up = {'file': open(dir_doc + "/" + arq_lin, 'rb')} #Informa arquivo para Upload
                                r = put(url,files=up,auth=authen)
                                if (r.status_code!=200 or r.reason != "OK" or not("0" in str(r.text))): #Se der erro de upload ele vai para o TXT
                                    arq_blank_new.append("O arquivo ("+str(arq_lin)+") de código: " +str(cod)+ " Apresentou no Upload o status: \n" +str(r.text)+" Cod.req = "+str(r.status_code)+"\nGR: " + str(cod_gr))
                                else: #Se n deu erro, coloca codigo e disciplina na lista
                                    if main_url == "greendocs.a1.ind.br":
                                        data_doc = DataFrame(({"disciplina":[disciplina],"codigo":[cod],"revisao":[rev_doc],"titulo":[titulo],"finalidade":[finalidade_final],
                                                                           "tag":[tag],"codigo_gr":[cod_gr],"datas_gr":[data_gr]}))
                                        disc_doc = disc_doc.append(data_doc,ignore_index=True)
                            except Exception as ex:
                                arq_blank_new.append("Não foi possível carregar o arquivo: "+str(arq_lin)+" De cod = "+str(cod)+"\nDevido ao erro: "+str(ex)+"\nGR = "+str(cod_gr))
                            
                            # Lança a disciplina individualmente
                            disc_campo = '{"Disciplina":"'+str(disciplina)+'"}'
                            url_disc = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&Usuario={user_final}&TipoItem={tipo_item}&RevisaoDocumento={rev_doc}&Campos='+str(disc_campo)
                            put(url_disc, auth=authen) #Envia individualmente a disciplina
                            #Após upadte e upload o documento é liberado para aprovação 
                            url_lib = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&AtividadeDestino=Disponivel_para_informacao&RevisaoDocumento={rev_doc}'
                            put(url_lib, auth = authen) #Requisição da liberação
                            print("\n------------------LD_CAD----------------\n")
                            print("CÓDIGO = " + str(cod))
                            print("\n\n")
                            print(update_url)
                            print("\n\n")
                            #Update dos campos do arquivo
                            print("Status Rev = "+str(req_rev.status_code))
                            #print("Texto do pDate: " + req_pdate.text)
                            print("Pdate Status: ",req_pdate.status_code)
                            
                            print(r.text)
                            print(r.status_code)
                            print("\n------------------LD_CAD----------------\n\n")
                            if r.status_code == 401: #
                                messagebox.showerror("Erro de Autenticação","Verifique se o login e senha mestres continuam os mesmos no caminho secreto!") 
                                #O CAMINHO SECRETO É = P:/APL/SEA/A1Ferramentas/greendocs.txt
                            elif r.status_code != 401 and r.status_code != 200:
                                messagebox.showerror("ERRO GERAL","Erro número: " + str(r.status_code) + "\n Status: " + str(r.raise_for_status())) 
                                #P:/APL/SEA/A1Ferramentas/greendocs.txt
                            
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
                    else:
                        arq_blank_new.append(arq_tx_new) #Incrementa lista dos arquivos que não estão com nomes nas LDS
                    
            #Cria um dataframe para cadastrar a LD cujo upload foi realizando no GD
            #ldcad = DataFrame({"COD":[dir_doc+"/"+nome_lista+".xlsx"],"DATA":[hj],"USER":[user_final]})
            #cadastra_LD(ldcad) # Realiza cadastro da LD em um banco de dados
            ver_pend(ld_new_xlrd,nome_lista) #Assim que termina de varrer a planilha verifica se está em pendência
            if disc_doc.size > 0: #Seo dataframe não estiver vazio, dispara e-mail
                try: #Tenta enviar e-mail
                    label.place(width=400)
                    label.configure(text="Enviando e-mails")
                    label.update()
                    envia_email(disc_doc, cadastro, os, user_final)
                except: #Caso falhe, informa por 5 segundos o usuário e acrescenta na lista de erros
                    label.place(width=400)
                    label.configure(text="Erro ao Enviar e-mails")
                    label.update()
                    sleep(2)
        else:
            messagebox.showinfo("Aviso","Você deve gerar e cadastrar no Greendocs a Lista de Documentos antes de realizar o Upload!")
            return
    else:
        messagebox.showwarning("Aviso","Não foi gerada uma LD com novos documentos na pasta selecionada")
        return
    #print("ARQUIVOS EM BRANCO: \n",arq_blank_new)
    if len(arq_blank_new) > 0: #Se a lista de documentos cagados for maior que zero, então:
        messagebox.showerror("Erro de preenchimento","Os arquivos a seguir não constam em nenhuma das LDs" + str(arq_blank_new) + "\nOs demais foram carregados com sucesso!")
        salva_txt(dir_doc, arq_blank_new, "Arquivos_N_carregados_") #Salva na mesma pasta um TXt com os arquivos que não estão constando na LD
        return
    else:
        messagebox.showinfo("Aviso","Todos os Uploads foram realizados com Sucesso!")
    
    try:
        tf = datetime.now() #Reeinicia a variável tf do tempo final da GR
        dt = tf - ti #Recalcula o tempo que levou para fazer a GR
        mi = int(dt.total_seconds())
        if int(mi/60)>0: #Se deu pelo menos 1 minuto
            minu = f"{int(mi/60)} Minutos e "
        else: #Senão, deixa só os segundos
            minu = ""
        txt_dt.write(f"A GR: {cod_gr} levou {minu}{int(mi%60)} segundos para ser cadastrada") #Escreve essa frase no arquivo selecionado
        #txt_dt.close()
    except Exception as ex:
        print(f"Deu erro no cadastro desso arquivo de tempo: {ex}")
    
    lista_novos = ""
    label.place(width=400)
    label.configure(text="100%") #Atualiza os labels para 100%
    label.update()
    txt_dt.close() #Fecha o txt de relatório do tempo
    
def gera_ld(val_pasta,num_os,tipoitem,main_url,user_final,header,cadastro,**kwargs): #Essa função gera uma LD com os dados provenientes da lista de documentos da ANDRITZ, com a formatação A1
    
    area_os,tipos_item,unidades,usuarios = load_cad(cadastro) 
    try:
        usuario = usuarios[usuarios["LOGIN_USUARIO"] == GetUser()]["NOME_COMPLETO_USUARIO"] #Encontra correspondência entre as colunas
        user_final = usuario[usuario.index[0]]
    except:
        messagebox.showwarning("Aviso","Cadastre o nome completo associado ao login: " + GetUser() + "\nNa planilha de usuários do caminho: \nP:\APL\SEA\a1_list_doc.xlsx")
        #user_final = GetUser()
        user_final = ""

    authen = auth_gd()
    tipos_item = cadastro.parse(sheet_name=2)
    tipo_itens = tipos_item[tipos_item["DESCRIÇÃO_TIPO_ITEM"] == tipoitem]["NUMERO"]
    tipo_item = tipo_itens[tipo_itens.index[0]]
    pasta = val_pasta
    os = num_os
    
    if Verifica(pasta,num_os,tipoitem): #Caso a verificação dos comboboxes estejam corretamente selecionadas, 
        
        disciplinas = cadastro.parse(sheet_name=1)
        finalidades = cadastro.parse(sheet_name=3)
        usuarios = cadastro.parse(sheet_name=4)
        gera_novo = False
        gera_cad = False
        gera_rev = False # Variável de controle para gerar LD de docs cadastrados

        # Extrai os tiipos de item da planilha de cadastro 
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
        lb_qtd = kwargs.get("lbl")
        ld_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas
        dir_FILE = askopenfilename(title="Escolha o caminho do arquivo .xls/xlsx desejado:")
        FILE = dir_FILE.split("/")[-1]
        dir_doc = dir_FILE.replace("/"+FILE,"") #Encontra apenas o diretório do documento, para puterior uso
        arq_blank = [] #Lista de arquivos não cadastrados nas GR´s
        gera_letra = False #Variável de controle para gerar revisão comentada/letra
        qtd_gr = 0 # Armazena numero total de GRs na pasta
        gr_ok = 0 #Computa o numero de GRs já processadas
        ld = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de todos os documentos
        ld1 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos novos
        ld2 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrados
        ld3 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrados COM LETRA NA REVISÃO
        ld4 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrados COM REVISÃO MENOR
        disc_doc = DataFrame({}) #Cria um dataframe vazio para ser preenchido com os dados de documentos para envio de e-mail
        
        try: #Tenta listar os arquivos do diretório, caso não consiga o programa volta ao menu anterior
            FILES = listdir(dir_doc)
        except:
            messagebox.showerror("Erro","Selecione algum arquivo!")#+str(os)+str(pasta)+str(tipo_item))
            return
        
        if unzip(dir_doc,label = label): #Realiza Unzip de todos os arquivos
            
            try:
                FILES = listdir(dir_doc)
            except Exception as ex:
                messagebox.showerror("Erro Fatal","Status do Erro = " + str(ex))

            ld_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas
            txt_dt = open(dir_doc+"/Relatorio_tempo.txt", "w") #Abre o arquivo TXT ou cria um novo caso não esteja criado
            txt_dt.write("TEMPO DE CADASTRO:\n")
            
            for FILE in FILES:
                if (".xls" in FILE) and (FILE[2]=="-") and (len(FILE) == 13): #Só prossegue se houver pelo menos o .xls como extensão do documento E UM TRAÇÕ PARA IDENTIFICAR A gr
                    qtd_gr +=1
                    
            for FILE in FILES: #Encontra a GR dentro das GRs da pasta
                
                gr_sim = (".xls" in FILE) and (FILE[2]=="-") and (len(FILE) == 13) #Se é uma GR
                mto_sim = ".mto" in FILE# Se é lista de materias                
                
                if gr_sim and not(mto_sim): #Só prossegue se houver pelo menos o .xls como extensão do documento E UM TRAÇÕ PARA IDENTIFICAR A gr
                    book = xlrd.open_workbook(dir_doc + "/" + FILE) #abre a workbook que contém o arquivo da vez
                    nome_arq = FILE.split(".")[0] #Pega apenas o nome do arquivo
                    lis_doc = book.sheet_by_index(0) #Encontra a primeira planilha
                    label = kwargs.get("label")
                    
                    # Atualiza quantidade de GRs processadas
                    if lb_qtd: #Cria barra de progresso
                        lb_qtd.configure(text="Barra de Progresso: "+str(gr_ok)+"/"+str(qtd_gr),anchor="center")
                        label.update()
                    
                    n_doc = 1
                    n_arqs = lis_doc.nrows - 8
                    ti = datetime.now() #Reeinicia a variável ti do tempo inicial da GR
                    
                    for i in range(lis_doc.nrows): #Esse for varre por linha a planilha selecionada
                        if(i>8 and i<=lis_doc.nrows): #Pula as linhas do cabeçalho
                            
                            cadastrado = False #Reseta status para esse arquivo
                            arq_tx = ""
                            novo_gerado = False #Reseta status para esse arquivo
                            arq_lin = "" #Variável do arquivo da linha em questão
                            comment = False #Variável de controle para documentos comentados
                            rev_menor = False # Variável de controle para revisão menor
                            
                            for arq in FILES: #Loop responsável por encontrar o arquivo na linha da planilha
                                ext_arq = arq.split(".")[-1]
                                ext = "." + ext_arq
                                arq_name = arq.replace(ext,"")
                                if not((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) and ((arq_name in str(lis_doc.cell(rowx=i,colx=1).value)) or 
                                       (arq_name in str(lis_doc.cell(rowx=i,colx=2).value)) or (arq_name in str(lis_doc.cell(rowx=i,colx=3).value))) and not(".zip" in arq and (arq[2]=="-") and 
                                       (len(arq) < 15)):
                                    arq_lin = str(arq) #Arquivo da linha em questão
                                    FILES.remove(arq_lin) #Para não pegar duas vezes o mesmo arquivo
                                elif ((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) or (".zip" in arq and (arq[2]=="-") and (len(arq) < 15)):
                                    #print(arq)
                                    next
                                else:
                                    arq_tx = arq_name #O arquivo não está na lista
                                    
                            if arq_lin: #Se o arquivo da linha não for vazio
                                #A disciplina é utilizado no método put dos metadados
                                displicina = str(lis_doc.cell(rowx=i,colx=4).value) # Pega direto da GR a disciplina em ingles
                                
                                # Nova funcionalidade de palavra chave
                                if displicina == "K - Equipment" or displicina == "T - Tank, Tower, Vessel":
                                    keyword = p_chave(str(lis_doc.cell(rowx=i,colx=6).value),dir_doc,tipo_item,authen,main_url)
                                else:
                                    keyword = ""
                                    
                                disciplina = disciplinas[disciplinas["Discipline"] == displicina]["Disciplina"] #Encontra correspondência entre as colunas
                                #print("\nOlha a displicina ai talkei = "+str(disciplina)+"\n")
                                try:
                                    disciplina = disciplina[disciplina.index[0]]
                                except Exception as ex:
                                    print("disciplina = " + str(disciplina) + "Erro = " + str(ex))
                                    disciplina = ""
                                #print("A disciplina sem correção é = " + str(lis_doc.cell(rowx=i,colx=4).value)+"\n Corrigida = "+str(disciplina))
                                #Aprovador
                                try:
                                    aprov = disciplinas[disciplinas["Discipline"] == lis_doc.cell(rowx=i,colx=4).value]["Aprovador"]
                                    aprov = aprov[aprov.index[0]]
                                except:
                                    #print(aprov)
                                    aprov = ""
                                
                                #Traduzindo as finalidades
                                finalidade = finalidades[finalidades["ANDRITZ"] == lis_doc.cell(rowx=i,colx=12).value]["A1"] #Encontra correspondência entre as colunas
                                try:
                                    finalidade_final = finalidade[finalidade.index[0]]
                                except: 
                                    #print("Finalizade errada = " + str(arq_lin))
                                    finalidade_final = ""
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
                                rev_doc = str(lis_doc.cell(rowx=i,colx=10).value)
                                #Comentário na revisão que indica se é ou não comentado
                                comentado = (("Commented" in rev_doc) or ("comment" in rev_doc) or ("commented" in rev_doc) or
                                             ("Comment" in rev_doc) or ("*" in rev_doc) or ("CMM" in rev_doc))
                                rev_and = ("_CMM" in rev_doc or "_APP" in rev_doc or "_CE_H" in rev_doc or "CE_A" in rev_doc)# Revisao com comentário da Andritz
                                if ("_" in rev_doc) and not(comentado): 
                                    rev_doc = rev_doc.split("_")[0] #Pega o número ou letra e continua normalmente
                                    
                                elif (not("_" in rev_doc) and comentado): #Se não tiver _ e for comentado 
                                    rev_doc = f'{rev_doc[0]}'+"*"
                                    finalidade_final = "Com Comentários"
                                elif "**" in rev_doc: # Se houver dois asteriscos na revisão da GR, trocar por .0
                                    rev_doc = f'{rev_doc[0]}'+".0"
                                    finalidade_final = "Com Comentários"
                                elif ".0" in rev_doc and not(rev_doc.count(".")>1) and (len(rev_doc)<5): #Bizarrices da data, tem revisão com data MEEEEEEE
                                    rev_doc = rev_doc.replace(".0","")
                                elif "+" in rev_doc:
                                    rev_doc = rev_doc.replace("+","%2B")
                                elif "&" in rev_doc:
                                    rev_doc = rev_doc.replace("&","%26")
                                #Tratativa da finalidade do documento
                                if lis_doc.cell(rowx=i,colx=11).value == "Certified":
                                    finalidade_final = "Certificado"
                                finalidade_final = finalidade_final.strip()
                                #Condições adversas de código dos clientes.....
                                
                                hj = strftime("%d/%m/%Y")
                                prazo = str(date.today() + timedelta(days=7)).replace("-","/")+" 00:00:00"
                                pz = prazo[8:10]+prazo[4:8]+prazo[0:4]+prazo[10:]
                                titulo = lis_doc.cell(rowx=i,colx=6).value.replace("&","%26") + " / " + lis_doc.cell(rowx=i,colx=7).value.replace("&","%26")
                                cod = lis_doc.cell(rowx=i,colx=3).value #Recebe o código do cliente
                                
                                #Tratativas do código
                                try:
                                    if type(cod) != str or ".0" in str(cod)[-2:]:
                                        cod = str(int(cod)).strip(".0")
                                except:
                                    pass
                                
                                cod_gr = str(lis_doc.cell(rowx=5,colx=1).value) #Recebe o código da GR
                                dt_gr = lis_doc.cell_value(rowx=6,colx=1)#.value #Recebe a data da GR 
                                
                                try: #Tenta as conversões da data
                                    dt_gr1 = datetime(*xlrd.xldate_as_tuple(dt_gr, book.datemode))
                                    date_gr = str(dt_gr1).strip(" 00:00:00").replace("-","/")
                                    data_gr = date_gr[8:10]+date_gr[4:8]+date_gr[0:4]
                                except: #Se não conseguiu é porque já está formatado, então só assume o mesmo valor
                                    data_gr = dt_gr
                                tg = lis_doc.cell(rowx=i,colx=8).value #Recebe o TAG do documento em questão
                                
                                if tg == " " or tg == "":
                                    tg = ""
                                if not(";" in tg) and not(tg == " " or tg == ""):
                                    tg = tg.replace(" ",";")
                                if ";;" in tg:
                                    tg = tg.replace(";;","")
                                    
                                if " " in tg:
                                    tg = tg.replace(" ","")
                                    
                                tag = tg
                                n_cliente_1 = lis_doc.cell(rowx=i,colx=1).value #Recebe o número do cliente 1 proveniente da lista da GR
                                
                                #Tratativas do código de cliente 1
                                try:
                                    if type(n_cliente_1) != str or ".0" in str(n_cliente_1):
                                        n_cliente_1 = str(int(n_cliente_1))
                                except:
                                    pass
                                
                                n_cliente_2 = lis_doc.cell(rowx=i,colx=2).value #Recebe o número do cliente 2 proveniente da lista da GR
                                
                                #Tratativas do código de cliente 2
                                try:
                                    if type(n_cliente_2) != str or ".0" in str(n_cliente_2):
                                        n_cliente_2 = str(int(n_cliente_2))
                                except:
                                    pass
                                
                                autor = lis_doc.cell(rowx=i,colx=9).value
                                rev_doc2 = ""
                                if autor == "A1": #Corrige o autor no caso deste ser nomeado como A1
                                    autor = "A1 Engenharia"
                                if not(n_cliente_1) and not(n_cliente_2): #Se ambos não forem preenchidos o n_cliente_1 recebe o código do negocio
                                    n_cliente_1 = cod
                                    rev_doc1 = rev_doc
                                elif not(n_cliente_1) and (n_cliente_2): #se número do cliente 2 estiver vazio, copiar código e rev do cliente 1
                                    n_cliente_1 = n_cliente_2
                                    n_cliente_2 = ""
                                    rev_doc1 = rev_doc
                                    rev_doc2 = ""
                                elif (n_cliente_1) and not(n_cliente_2): #se número do cliente 2 estiver vazio, deixar rev cliente 2 vazio 
                                    rev_doc1 = rev_doc
                                    rev_doc2 = ""
                                elif n_cliente_1 == n_cliente_2: #Caso os nomes sejam  iguais, o segundo é excluido
                                    n_cliente_2 = ""
                                    rev_doc2 = ""
                                else: # Se nenhum dos dois for nulo, ou nenhum for igual carrega-se a revisão do documento nas revisões dos clientes
                                    rev_doc1 = rev_doc
                                    rev_doc2 = rev_doc
                                
                                if rev_and: #Se a revisão veio da Andritz, rev do cliente 1 vira a que veio da GR
                                    rev_doc1 = str(lis_doc.cell(rowx=i,colx=10).value).replace("%2B","")
                                
                                #Gera o dataframe principal com todos os casos
                                df = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                 "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                 "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                 "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                 "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                ld = ld.append(df,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                
                                
                                if cons_nome(cod,rev_doc,tipo_item,os,main_url) == "em_rev" or comentado: #Tb vaoi pros comentados
                                    #arq_blank.append("Não foi possível carregar o arquivo: "+str(arq_lin)+" De cod = "+str(cod)+"\nDevido a este estar 'EM REVISÃO' no sistema, será alocado em LIST_DOC_TODOS \nGR: " + str(FILE.strip(".xlsx")))
                                    #df3 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                    #                 "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                    #                 "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                    #                 "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                    #                 "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                    #ld3 = ld3.append(df3,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                    gera_rev = True
                                    next # Vai direto ao próximo, não faz nada
                                
                                #A condição abaixo verifica se, simultâneamente, nenhum dos três nomes estão cadastrados
                                # and not(cons_nome(cod,rev_doc,tipo_item,os,main_url) == "em_rev" or comentado or comment)
                                if (cons_nome(cod,rev_doc,tipo_item,os,main_url) == False):
                                    
                                    if (cons_nome(n_cliente_1,rev_doc,tipo_item,os,main_url) == False):
                                        
                                        if (cons_nome(n_cliente_2,rev_doc,tipo_item,os,main_url) == False):
                                            
                                            #Gerando o DataFrame de documentos novos com as informações da linha, uma linha por vez
                                            df1 = DataFrame(({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                              "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                              "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                              "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                              "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]}))
                                            ld1 = ld1.append(df1,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                            #print(str(cod) + " É novo!")
                                            gera_novo = True #Controle para geração de lista de novos documentos
                                            novo_gerado = True #Controle se o documento da linha em questão é novo ou não
                                            comentado = False #Se for novo não é comentado
                                            
                                            campos_text = '{"Nome_Documento":"'+str(cod)+'","NomeAtividade":"Disponível para informação","Finalidade_do_documento":"'+str(finalidade_final)+'",'
                                            campos_text += '"Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(rev_doc1)+'","Numero_do_Cliente_2":"'+str(n_cliente_2)+'",'
                                            campos_text += '"Revisao_do_cliente_2":"'+str(rev_doc2)+'","Cadastrado_Por":"'+str(user_final)+'","Pastas":"'+str(pasta)+'","GR_Cliente":"'+str(cod_gr)
                                            campos_text += '","Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Prazo_de_Retorno":"'+str(pz)+'","Data_Revisao":"'+str(hj)+'","StatusEXT":"",'
                                            campos_text += '"Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(titulo)+'","Entrega_realizada":"'
                                            campos_text += str(hj)+'","Status":"","Proprietario_do_documento":"'+str(autor)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'
                                            campos_text += str(num_os)+'","Aprovacao_do_Cliente_":"Não","Usuario_aprovador":"'+str(aprov)+'","AtividadeDestino":"Disponível para informação","PalavraChave":"'+str(keyword)+'"}'
                                            
                                            update_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&RevisaoDocumento={rev_doc}'
                                            update_url +='&Campos='+str(campos_text)#+'&GerarRevisao=SIM'#&AtividadeDestino=Em_Revisao
                                            #Em_Revisao
                                            req_pdate = post(update_url, auth=authen, headers = header)
                                            
                                            #Requisição que envia somente as TAGS
                                            campo_tag = '{"TAG":"'+str(tag)+'"}'
                                            tag_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Campos={campo_tag}'
                                            req_tag = put(tag_url, auth = authen, headers = header)
                                            print(f"Subida de Tag: {req_tag.status_code}")
                                            
                                            #Upload do arquivo, como atualização do ultimo post
                                            urlf = 'https://'+main_url+f'/api/v2/files?NomeDocumento={cod}&TipoItem={tipo_item}'#&RevisaoDocumento={rev_doc}'

                                            try:
                                                up = {'file': open(dir_doc + "/" + arq_lin, 'rb')} #Informa arquivo para Upload
                                                r = put(urlf,files=up,auth=authen)
                                                if "3" in r.text or "404" in r.text or ". Path " in r.text:
                                                    arq_blank.append("O arquivo ("+str(arq_lin)+") NOVO de código: " +str(cod)+ " Apresentou no Upload o status: \n" +str(r.text)+" Cod.req = "+str(r.status_code)+"\nGR: " + str(FILE.strip(".xlsx")))
                                                else: #Se n deu erro, coloca codigo e disciplina na lista
                                                    if main_url == "greendocs.a1.ind.br":
                                                        data_doc = DataFrame(({"disciplina":[disciplina],"codigo":[cod],"revisao":[rev_doc],"titulo":[titulo],"finalidade":[finalidade_final],
                                                                           "tag":[tag],"codigo_gr":[cod_gr],"datas_gr":[data_gr]}))
                                                        disc_doc = disc_doc.append(data_doc,ignore_index=True)
                                            except Exception as ex:
                                                arq_blank.append("Não foi possível carregar o arquivo: "+str(arq_lin)+" De cod = "+str(cod)+"\nDevido ao erro: "+str(ex))
                                            
                                            # Lança a disciplina individualmente
                                            disc_campo = '{"Disciplina":"'+str(disciplina)+'"}'
                                            url_disc = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&RevisaoDocumento={rev_doc}&Campos='+str(disc_campo)
                                            put(url_disc, auth=authen) #Envia individualmente a disciplina
                                            #Libera o documento
                                            url_lib = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&AtividadeDestino=Disponivel_para_informacao&RevisaoDocumento={rev_doc}'
                                            req_lib = put(url_lib, auth = authen)
                                            #Disponivel_para_informacao
                                            #print("\n\nUrl do Update:\n"+update_url)
                                            
                                            #print("\n\nTexto do Update:\n"+req_pdate.text)
                                            print("\n--------------------novo---------------------\n")
                                            print(urlf)
                                            print("\n\n")
                                            print(update_url)
                                            print("O status de update de "+str(cod)+" da disp = "+str(disciplina)+" é "+str(req_pdate.status_code)+" e Upload = "+str(req_pdate.text))
                                            print("\n--------------------novo---------------------\n")
                                            next
                                            
                                        else: #Caso não seja encontrado, o código cadastrado recebe o nome encontrado no GD
                                            cadastrado = True
                                            cod = n_cliente_2
                                            comentado = False
                                            
                                    else: #Caso não seja encontrado, o código cadastrado recebe o nome encontrado no GD
                                        cadastrado = True
                                        cod = n_cliente_1
                                        comentado = False
                                        
                                else: #Caso não seja encontrado, o código cadastrado recebe o nome encontrado no GD
                                    cadastrado = True
                                    #cod = lis_doc.cell(rowx=i,colx=3).value
                                    comentado = False
                                
                                
                                try: #Se a revisão do arquivo não for numérica, um dataframe é gerado para ser salvo depois em .xls
                                    int(rev_doc)
                                except:
                                    if((cons_nome(cod,rev_doc,tipo_item,os,main_url)== "Letra" or cons_nome(n_cliente_1,rev_doc,tipo_item,os,main_url)== "Letra" or 
                                       cons_nome(n_cliente_2,rev_doc,tipo_item,os,main_url)== "Letra" or "Commented" in rev_doc or finalidade_final == "Com Comentários") and
                                       comentado): 
                                        #== "Letra" para verificar se foi comentado,
                                        # como está ele só vê se ta cad
                                        df3 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                         "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                         "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                         "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                         "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                        ld3 = ld3.append(df3,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                        gera_letra = True
                                        comment = True
                                        print(str(cod) + " Revisão com letra e ainda por cima comentado...")
                                        next
                                
                                #Tratativas do código, sim, uma segunda vez pois se o código 
                                try:
                                    if type(cod) != str or ".0" in str(cod)[-2:]:
                                        cod = str(int(cod)).strip(".0")
                                except:
                                    pass
                                
                                if (cons_nome(cod,rev_doc,tipo_item,os,main_url) == "conex"): 
                                    #Se a função retornar conex, significa que houve algum problema de conexão, então o ciclo é interrompido
                                    messagebox.showinfo("Aviso","O servidor do greendocs provavelmente está fora do ar, tente novamente mais tarde!")
                                    break
                                #A condição abaixo verifica se, simultâneamente, nenhum dos três nomes estão cadastrados
                                #if cons_nome(cod,rev_doc) == "OS ERRADA":
                                #    arq_blank.append("O arquivo: "+ str(arq_lin)+" está presente em outra OS. Com isso, o cod = "+str(cod)+" Foi recriado em paralelo.")
                                #    next
                                if cons_nome(cod,rev_doc,tipo_item,os,main_url) == "REV":
                                    rev_menor = True
                                #print("Cadastro: ", (cadastrado == True) and not(gera_novo))
                                if ((cadastrado == True) and not(novo_gerado) and not(comment) and not(rev_menor)): #Documentos já cadastrados com revisão maior
                                        #Gerando o DataFrame com as informações da linha, uma linha por vez
                                        #cod = lis_doc.cell(rowx=i,colx=3).value
                                        df2 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                         "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                         "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                         "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                         "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                        ld2 = ld2.append(df2,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                        gera_cad = True
                                        #print("\nFinalidade = " + str(finalidade_final) + "\n")
                                        
                                        prazo = str(date.today() + timedelta(days=7)).replace("-","/")+" 00:00:00"
                                        pz = prazo[8:10]+prazo[4:8]+prazo[0:4]+prazo[10:]
                                        campos_text = '{"Nome_Documento":"'+str(cod)+'","NomeAtividade":"Disponível para informação","Finalidade_do_documento":"'+str(finalidade_final)+'",'
                                        campos_text += '"Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(rev_doc1)+'","Numero_do_Cliente_2":"'+str(n_cliente_2)+'",'
                                        campos_text += '"Revisao_do_cliente_2":"'+str(rev_doc2)+'","Cadastrado_Por":"'+str(user_final)+'","Pastas":"'+str(pasta)+'","GR_Cliente":"'+str(cod_gr)
                                        campos_text += '","Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Prazo_de_Retorno":"'+str(pz)+'","Data_Revisao":"'+str(hj)+'","StatusEXT":"",'
                                        campos_text += '"Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(titulo)+'","Entrega_realizada":"'
                                        campos_text += str(hj)+'","Status":"","Proprietario_do_documento":"'+str(autor)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'
                                        campos_text += str(num_os)+'","Aprovacao_do_Cliente_":"Não","Usuario_aprovador":"'+str(aprov)+'","AtividadeDestino":"Disponível para informação","PalavraChave":"'+str(keyword)+'"}'
                                        update_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&Campos={campos_text}&RevisaoDocumento={rev_doc}'
                                        print("Campos de texto ==== "+str(update_url))
                                        nao_disp = "\nE não apresentou nome disponível, contudo foi cadastrada para análise em LD_TODOS e ld_cad. GR: "
                                        
                                        if cons_nome(cod,rev_doc,tipo_item,os,main_url)=="OS ERRADA": # Se o item estiver na OS errada, cria novo com método POST
                                            
                                            #verifica se o cliente 1 está vazio e associa ao cod se n estiver
                                            if n_cliente_1: # Só verifica cons_name se exister cliente 1
                                                if not(cons_nome(n_cliente_1,rev_doc,tipo_item,os,main_url)): # Se não estiver cadastrado
                                                    new_gr_url = update_url.replace(cod,n_cliente_1)
                                                    new_gr_url = new_gr_url.replace('Numero_do_cliente":"'+str(n_cliente_1)+'",','Numero_do_cliente":"'+str(cod)+'",')
                                                    req_pdate = post(new_gr_url, auth=authen, headers = header)
                                                    # Atualiza o código
                                                    cod = n_cliente_1
                                                else: # Tenta com o cliente 2 se existir
                                                    if n_cliente_2: # Tenta com o cliente 2 se cliente 1 for vazio
                                                        if not(cons_nome(n_cliente_2,rev_doc,tipo_item,os,main_url)): # Se não estiver cadastrado
                                                            new_gr_url = update_url.replace(cod,n_cliente_2)
                                                            new_gr_url = new_gr_url.replace('Numero_do_cliente":"'+str(n_cliente_2)+'",','Numero_do_cliente":"'+str(cod)+'",')
                                                            req_pdate = post(new_gr_url, auth=authen, headers = header)
                                                            cod = n_cliente_2 # Atualiza o código
                                                        else: #Se os dois forem vazios, gera log de erro
                                                            arq_blank.append('O arquivo {arq_lin} de código: {cod} Não está cadastrada na OS: {num_os} {nao_disp} {FILE.strip(".xlsx")}')
                                                            next #Pula ao próximo arquivo sem fazer upload
                                            elif n_cliente_2: # Tenta com o cliente 2 se cliente 1 for vazio
                                                if not(cons_nome(n_cliente_2,rev_doc,tipo_item,os,main_url)): # Se não estiver cadastrado
                                                    new_gr_url = update_url.replace(cod,n_cliente_2)
                                                    new_gr_url = new_gr_url.replace('Numero_do_cliente":"'+str(n_cliente_2)+'",','Numero_do_cliente":"'+str(cod)+'",')
                                                    req_pdate = post(new_gr_url, auth=authen, headers = header)
                                                    
                                                    #Requisição que envia somente as TAGS
                                                    campo_tag = '{"TAG":"'+str(tag)+'"}'
                                                    tag_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Campos={campo_tag}'
                                                    req_tag = put(tag_url, auth = authen, headers = header)
                                                    print(f"Subida de Tag: {req_tag.status_code}")
                                                    
                                                    cod = n_cliente_2 # Atualiza o código
                                            else: #Se os dois forem vazios, gera log de erro
                                                arq_blank.append(f'O arquivo {arq_lin} de código: {cod} Não está cadastrada na OS: {num_os} {nao_disp} {FILE.strip(".xlsx")}')
                                                next #Pula ao próximo arquivo sem fazer upload
                                        else: # Atualiza com metodo put
                                            #Update dos campos do arquivo
                                            #rev_ant = rev_anterior(cod,rev_doc) #Determina a revisão anterior do documento
                                            rev_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&GerarRevisao=SIM&RevisaoDocumento={rev_doc}&AtividadeDestino=Upload_Responsavel'
                                            put(rev_url, auth=authen) # Subindo revisão 
                                            #resp_url = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&AtividadeDestino=Upload_Responsavel'
                                            #put(resp_url, auth=authen) # Muda atividade destino
                                            req_pdate = put(update_url, auth=authen, headers = header) #Update das informações do cadastro provenientes da GR
                                        
                                        # Lança a disciplina individualmente
                                        disc_campo = '{"Disciplina":"'+str(disciplina)+'"}'
                                        url_disc = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&RevisaoDocumento={rev_doc}&Campos='+str(disc_campo)
                                        req_up = put(url_disc, auth=authen) #Envia individualmente a disciplina
                                        
                                        #Upload do arquivo
                                        urlf = 'https://'+main_url+f'/api/v2/files?NomeDocumento={cod}&Usuario={user_final}&TipoItem={tipo_item}'#&RevisaoDocumento={rev_doc}'
                                        try:
                                            up = {'file': open(dir_doc + "/" + arq_lin, 'rb')} #Informa arquivo para Upload
                                            r = put(urlf,files=up,auth=authen)

                                            #Libera o documento após realizar upload, s for o contrário da erro cod 3
                                            url_lib = 'https://'+main_url+f'/api/v2/items?NomeDocumento={cod}&TipoItem={tipo_item}&Usuario={user_final}&AtividadeDestino=Disponivel_para_informacao&RevisaoDocumento={rev_doc}'
                                            req_lib = put(url_lib, auth = authen)
                                            
                                            # Imprime no log dados importantes na debugação
                                            print("\n\n")
                                            #print("Status em rev = " + str(req_rev.status_code))
                                            
                                            print("\n---------------------cad---------------------\n")
                                            #print("Texto do pDate: " + req_pdate.text)
                                            print("CÓDIGO = " + str(cod))
                                            #print("Pdate Status: ",req_pdate.status_code)
                                            print("\n ARQUIVO: " + dir_doc + "/" + arq_lin + "\n")
                                            print("Texto Upload: "+r.text)
                                            print("Texto do Update: "+req_up.text)
                                            print("Status: ",r.status_code)
                                            print("Pdate Status: ",req_pdate.status_code)
                                            print("Status liberação: "+str(req_lib.status_code))
                                            print("\n---------------------cad---------------------\n")
                                            
                                            if (r.status_code!=200 or r.reason != "OK" or not("0" in str(r.text)) or "<head>" in req_pdate.text): #Se der erro de upload ele vai para o TXT
                                                arq_blank.append("O arquivo ("+str(arq_lin)+") de código: " +str(cod)+ " Apresentou no Upload o status: \n" +str(r.text)+" Cod.req = "+str(r.status_code)+"\nGR: " + str(FILE.strip(".xlsx")))
                                                next #Pula ao próximo arquivo sem fazer upload
                                            else: #Se n deu erro, coloca codigo e disciplina na lista
                                                if main_url == "greendocs.a1.ind.br": # se estiver na produção
                                                    data_doc = DataFrame(({"disciplina":[disciplina],"codigo":[cod],"revisao":[rev_doc],"titulo":[titulo],"finalidade":[finalidade_final],
                                                                           "tag":[tag],"codigo_gr":[cod_gr],"datas_gr":[data_gr]}))
                                                    disc_doc = disc_doc.append(data_doc,ignore_index=True)
                                                
                                        except Exception as ex:
                                            arq_blank.append("Não foi possível carregar o arquivo: "+str(arq_lin)+" De cod = "+str(cod)+"\nDevido ao erro: "+str(ex)+"\nGR: " + str(FILE.strip(".xlsx")))
                                            next #Pula ao próximo arquivo sem fazer upload
                                elif rev_menor: #Se a revisão for menor ou igual, append no dataframe
                                    df4 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                     "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                     "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                     "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                     "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                    ld4 = ld4.append(df4,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                    gera_rev = True
                                    print("\n\nO doc de cod = " + str(cod) + " É revisão menor e será gerado em outra LD\n\n")
                            else: #Se o propragama não encontrar correspondência, a linha é pulada para o próximo arquivo
                                arq_blank.append("Não houve correspondência do arquivo ("+ str(arq_tx)+") de código "+str(lis_doc.cell(rowx=i,colx=3).value)+" na GR = " + str(FILE.strip(".xlsx")))
                                next
                        
                        next
                    
                    try:
                        tf = datetime.now() #Reeinicia a variável tf do tempo final da GR
                        dt = tf - ti #Recalcula o tempo que levou para fazer a GR
                        mi = int(dt.total_seconds()) #Calcula os minutos
                        if int(mi/60)>0: #Se deu pelo menos 1 minuto
                            minu = f"{int(mi/60)} Minutos e "
                        else: #Senão, deixa só os segundos
                            minu = ""
                        txt_dt.write(f"\nA GR: {cod_gr} levou {minu}{int(mi%60)} segundos para ser cadastrada\n") #Escreve essa frase no arquivo selecionado
                        #txt_dt.close()
                    except Exception as ex:
                        print(f"Deu erro no cadastro desso arquivo de tempo: {ex}")
                    
                    gr_ok += 1
                elif ".mto" in FILE:
                    print("MTO")
            
            lb_qtd.configure(text="Barra de Progresso: "+str(gr_ok)+"/"+str(qtd_gr),anchor="center") #Atualiza progresso total
            label.update()
            txt_dt.close()
            try: #Tenta salvar
                p = 0
                if gera_novo == True: 
                    ld1.drop_duplicates()
                    ld1.to_excel(dir_doc+"/Lista_Doc_Novos_"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o 
                    #Cria um dataframe para cadastrar a LD cujo upload foi realizando no GD
                    #ldcad = DataFrame({"COD":[dir_doc+"/Lista_Doc_Novos_"+nome_arq+".xlsx"],"DATA":[hj],"USER":[user_final]})
                    #cadastra_LD(ldcad)
                    ld_gerada = True
                    p += 1
                if gera_cad == True:
                    ld2.drop_duplicates()
                    ld2.to_excel(dir_doc+"/Lista_Doc_Cadastrados_"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    #ldcad = DataFrame({"COD":[dir_doc+"/Lista_Doc_Cadastrados_"+nome_arq+".xlsx"],"DATA":[hj],"USER":[user_final]})
                    #cadastra_LD(ldcad)
                    ld_gerada = True
                    p += 1
                if gera_letra == True:
                    ld3.drop_duplicates()
                    ld3.to_excel(dir_doc+"/Lista_Doc_COMENTADOS_"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    ld_gerada = True
                    p += 1
                if gera_rev == True:
                    ld4.drop_duplicates()
                    ld4.to_excel(dir_doc+"/Lista_Doc_REV_MENOR_"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    ld_gerada = True
                    p += 1
                
                if p > 1: #Se pelo menos duas listas foram geradas, deve ser gerada uma lista auxiliar com TODOS
                    ld.to_excel(dir_doc+"/Lista_Doc_Todos_"+nome_arq+".xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    #ldcad = DataFrame({"COD":[dir_doc+"/Lista_Doc_Todos_"+nome_arq+".xlsx"],"DATA":[hj],"USER":[user_final]})
                    #cadastra_LD(ldcad)
                    ld_gerada = True
            except Exception as Exx: #Se não conseguir, dá uma sugestão ao usuário
                messagebox.showinfo("Aviso","Não foi possível salvar o documento na pasta selecionada! Devido ao erro: " + str(Exx))
                ld_gerada = False
                label.place(width=400)
                label.configure(text="FAIL")
                label.update()
            if ld_gerada: 
                #Verifica pendência:
                try: #Tenta verificar as pendências da lista de todos
                    ld_todas_xlrd = xlrd.open_workbook(dir_doc+"/Lista_Doc_Todos_"+nome_arq+".xlsx") #abre a workbook que contém o arquivo
                    ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                    ver_pend(ld_todas_xlrd,"Lista_Pend_Todos_") 
                except: #Se não conseguir,
                    try: #Tenta verificar na lista dos cadastrados
                        ld_todas_xlrd = xlrd.open_workbook(dir_doc+"/Lista_Doc_Cadastrados_"+nome_arq+".xlsx") #abre a workbook que contém o arquivo
                        ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                        ver_pend(ld_todas_xlrd,"Lista_Pend_Cadastrados_") 
                    except: #Em caso de falha o ufalta de arquivo
                        try: #Tenta verificar na lista dos novos
                            ld_todas_xlrd = xlrd.open_workbook(dir_doc+"/Lista_Doc_Novos_"+nome_arq+".xlsx") #abre a workbook que contém o arquivo
                            ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                            ver_pend(ld_todas_xlrd,"Lista_Pend_Novos_") 
                        except: #Se não conseguiu por qualquer razão,
                            try: #Verifica na dos comentados
                                ld_todas_xlrd = xlrd.open_workbook(dir_doc+"/Lista_Doc_COMENTADOS_"+nome_arq+".xlsx") #abre a workbook que contém o arquivo
                                ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                                ver_pend(ld_todas_xlrd,"Lista_Pend_Comentados_") 
                            except: #Já sabe
                                try: #Sim,
                                    ld_todas_xlrd = xlrd.open_workbook(dir_doc+"/Lista_Doc_REV_MENOR_"+nome_arq+".xlsx") #abre a workbook que contém o arquivo
                                    ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                                    ver_pend(ld_todas_xlrd,"Lista_Pend_REV_MENOR_")
                                except: #Se nada deu certo, então avisa o usuário para ele dizer 'SIM'
                                    messagebox.showinfo("Aviso","Não foi possível verificar as pendências!")

                if disc_doc.size > 0: #Se o dataframe não estiver vazio, dispara e-mail
                    try: #Tenta enviar e-mail
                        label.place(width=400)
                        label.configure(text="Enviando e-mails")
                        label.update()
                        envia_email(disc_doc, cadastro, os, user_final)
                    except Exception as ex: #Caso falhe, informa por 5 segundos o usuário e acrescenta na lista de erros
                        label.place(width=400)
                        label.configure(text="Erro ao Enviar e-mails")
                        label.update()
                        sleep(2)
                        if not("connect" in str(ex)):
                            messagebox.showwarning("Erro ao enviar E-mails",f"O ERRO AO ENVIAR E-MAILS FOI: {ex}")
                        
                #Informa o usuário
                label.place(width=400)
                label.configure(text="100%")
                label.update()
                messagebox.showinfo("Sucesso!","A lista de documentos foi gerada com Sucesso na pasta: " + dir_doc)
            else:
                messagebox.showinfo("Erro!","Nenhuma das LD´s foram geradas")
        #print("ARQUIVOS EM BRANCO: \n",arq_blank)
        
        if len(arq_blank) > 0: #Se a lista de documentos cagados for maior que zero, então:
            messagebox.showerror("Erro de preenchimento","Os arquivos a seguir não constam em nenhuma das LDs ou não foram carregados corretamente" + str(arq_blank))
            salva_txt(dir_doc, arq_blank, "Relatorio_Erros_LD") #Salva na mesma pasta um TXt com os arquivos que não estão constando na LD
        label.place(width=400)
        label.configure(text="100%")
        label.update()

def salva_txt(dir_F, arqs, nome_arq): #Essa função salva em um TXT um vetor com os documentos que não constam nas LDs ou constam mas não estão nas pastas
    txt = open(dir_F+"/" + nome_arq + ".txt", "w") #Abre o arquivo TXT ou cria um novo caso não esteja criado
    txt.write("Documentos que apresentaram erros:\n\n") #Escreve essa frase no arquivo selecionado
    for i in range(0,len(arqs),1): #Varre o vetor de arquivos que não estão em nenhuma das linhas
        if not((".zip" in arqs[i] and not arqs[i][2] == "-") or (".xls" in arqs[i] and arqs[i][2] == "-")): #Verifica novamente se o arquivo não encontrado não é uma LD
            txt.write(arqs[i]+"\n\n") #Escreve o arquivo em uma nova linha e pula uma
        next
    txt.close() #Fecha o arquivo TXT após escrever os itens

def m_url(selec): #Função que seleciona a URL principal com base no checkbutton
    
    if selec == 0:
        main_url = "greendocs.a1.ind.br" # Produção
    else:
        main_url = "a1.hom.greendocs.net" # Testes
    print(main_url)
    return main_url

def load_cad(cadastro):
    try: #tENTA CARREGAR A PLANILHA COM O BD
        cadastro = ExcelFile("P:/APL/SEA/a1_list_doc.xlsx") #abre a workbook que contém o arquivo
    except: #Se não conseguir pede ao usuário fechar
        messagebox.showerror("Excel aberto!","Feche a planilha do excel no caminho: P:/APL/SEA/a1_list_doc.xlsx ou solicite para que o façam e tente novamente")
    area_os = cadastro.parse()["NUMERO_OS"].to_list()
    tipos_item = cadastro.parse(sheet_name=2)["DESCRIÇÃO_TIPO_ITEM"].to_list()
    unidades = cadastro.parse(sheet_name=5)['unidade'].to_list()
    usuarios = cadastro.parse(sheet_name=4)
    
    return area_os,tipos_item,unidades,usuarios

def a1_list_doc(): #Essa função abre o A1_LIST_DOC
    """
    Além de carregar diversas informações globais como:
        - email: É o e-mail do usuário para uso posterior;
        - cadastro: É uma planilha do Excel com os cadastros importantes de OS, Usuários, Áreas, Traduções, finalidades e disciplinas 
        - tipo_item: É o tipo de item que será inserido no greendocs por meio da API, tais tipos estão mapeados no header deste programa
        - authen: É um protocolo de autenticação básica com login e senha do greendocs anotados em um TXT proveniente da função auth_gd()
        - user_final: É o nome do usuário que irá como cadastrante do item no greendocs;
        - os: é a ordem de serviço na qual o item será cadastrado,
        - pasta: A pasta é a unidade principal onde a GR será alocada.
    """
    
    #global Email, cadastro, authen, user_final, main_url, header#, os, pasta, tipo_item #Tais variáveis globais são utlizadas para saber quem é o usuário, carregar a base de dados do Excel para o List_Doc 
    
    try: #tENTA CARREGAR A PLANILHA COM O BD
        cadastro = ExcelFile("P:/APL/SEA/a1_list_doc.xlsx") #abre a workbook que contém o arquivo
    except: #Se não conseguir pede ao usuário fechar
        messagebox.showerror("Excel aberto!","Feche a planilha do excel no caminho: P:/APL/SEA/a1_list_doc.xlsx ou solicite para que o façam e tente novamente")
    
    area_os,tipos_item,unidades,usuarios = load_cad(cadastro)
    try:
        usuario = usuarios[usuarios["LOGIN_USUARIO"] == GetUser()]["NOME_COMPLETO_USUARIO"] #Encontra correspondência entre as colunas
        user_final = usuario[usuario.index[0]]
    except:
        messagebox.showwarning("Aviso","Cadastre o nome completo associado ao login: " + GetUser() + "\nNa planilha de usuários do caminho: \nP:\APL\SEA\a1_list_doc.xlsx")
        #user_final = GetUser()
        user_final = ""
    
    with open('P:/APL/SEA/A1Ferramentas/exe_path.txt') as file:
        exe_path = file.readline()
    
    Usuario = GetUser()
    header = {"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"} #Declara header para enviar acentos à URL
    #GUI Principal.
    frame1 = Toplevel() #MUDAR QUANDO PASSAR PARA O A1 FERRAMENTAS
    frame1.resizable(False,False)
    frame1.title("A1_List_Doc, Olá "+ Usuario)
    frame1.focus_set()
    frame1.grab_set()
    frame1.iconbitmap(exe_path+"icons/A1Ferramentas.ico")
    w = 410 # Largura da tela da interface
    h = 280 # Altura da tela da interface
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
    
    #Carrega as imagens dos botões da ferramenta
    gerar_ld = PhotoImage(file = exe_path+"icons/btnGerarLD.png") #Carrega o botão de gerar LD da pasta icons
    pload = PhotoImage(file = exe_path+"icons/btnUploadNew.png") #Carrega o botão de Upload da pasta icons
    ploadcom = PhotoImage(file = exe_path+"icons/btnUploadLetra.png") #Carrega o botão de Upload da pasta icons
    
    # Cria o combo para seleção da pasta na qual as GR´s serão cadastradas
    lpasta = Label(frame1, text="Pasta:",anchor="center")
    lpasta.place(width=30, height=20, x=5, y=32)
    cmb_pasta = ttk.Combobox(frame1, values = [row for row in unidades], state = "readonly") #readonly
    cmb_pasta.current(0)
    cmb_pasta.place(width=180, height=20, x=40, y=32)
    
    # Cria o combo de seleção da OS na qual o item será cadastrado
    los = Label(frame1, text="OS:",anchor="center")
    los.place(width=30, height=20, x=5, y=103)
    cmb_os = ttk.Combobox(frame1, values = [row for row in area_os], state = "readonly") #readonly
    cmb_os.current(0)
    cmb_os.place(width=180, height=20, x=40, y=103)
    
    # Cria a combobox com o tipo e descrição do item 
    ltipo = Label(frame1, text="Tipo:",anchor="center")
    ltipo.place(width=30, height=20, x=5, y=174)
    cmb_tipo = ttk.Combobox(frame1, values = [row for row in tipos_item], state = "readonly") #readonly
    cmb_tipo.current(0)
    cmb_tipo.place(width=180, height=20, x=40, y=174)
    
    #Geração dos LABELS da barra de progresso
    l1 = Label(frame1, text="Barra de Progresso:", bg="#f0f0f0", anchor="center")
    l1.place(width=140, height=20, x=5, y=225)
    l2 = Label(frame1, bg="#c8c8c8", anchor="center")
    l2.place(width=400, height=20, x=5, y=250)
    l0 = Label(frame1, bg="#f58c32", anchor="center")
    l0.place(width=400, height=20, x=5, y=250)

    # Seleção do ambiente a ser utilizado
    murl = IntVar() #Cria variável de controle para selecionar a URL principal
    f1_c1 = Checkbutton(frame1, text="HOMOLOGAÇÃO", variable=murl, onvalue=True, offvalue=False, command=lambda: m_url(murl.get()))
    f1_c1.select() # Inicia selecionando homologação
    f1_c1.place(width=120, height=20, x=240, y=220)
    #main_url = m_url(murl.get()) #iNICIA NA HOMOLOGAÇÃO
    
    # Criando os botões da aplicação
    b0 = Button(lf0)
    b0.config(image=gerar_ld, command=lambda: gera_ld(cmb_pasta.get(),cmb_os.get(),cmb_tipo.get(),m_url(murl.get()),user_final,header,cadastro,
                                                      label = l0, lbl=l1), width="150", height="60", bd=0)
    b0.place(x=240,y=10)
    b1 = Button(lf0)
    b1.config(image=pload, command=lambda: pload_new(cmb_pasta.get(),cmb_os.get(),cmb_tipo.get(),m_url(murl.get()),user_final,header,cadastro,
                                                     label = l0),width="150", height="60", bd=0)
    b1.place(x=240,y=80)
    b2 = Button(lf0)
    b2.config(image=ploadcom, command=lambda: pload_com(cmb_pasta.get(),cmb_os.get(),cmb_tipo.get(),m_url(murl.get()),user_final,header,cadastro,
                                                        label = l0),width="150", height="60", bd=0)
    b2.place(x=240,y=150)
    
    #Fecha a malha de exibição da interface do A1FLUXODOC
    bg.pack()
    frame1.mainloop()