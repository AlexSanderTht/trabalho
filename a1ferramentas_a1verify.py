# -*- coding: utf-8 -*-
"""
Created on Fri Jan 17 08:07:50 2020

@author: marcelo.filho
"""

import pytesseract as ocr
from PIL import Image
from numpy import array
from pdf2image import convert_from_path
from os import listdir, path as ospath, mkdir, remove
from tkinter.filedialog import askdirectory
from tkinter import (Canvas, Button, messagebox, LabelFrame, PhotoImage, Toplevel, Label)
from pytesseract import image_to_string
from shutil import move
from zipfile import ZipFile
from win32com.client import Dispatch
from time import sleep
from datetime import datetime
from a1ferramentas_a1listdoc import auth_gd
from requests import get
from weba1.settings import host_intra, password_intra, user_intra
import mariadb

try:
    ocr.pytesseract.tesseract_cmd = "P:/APL/SEA/Tesseract-OCR/tesseract.exe" #local onde o exe está
    poppler_path = "P:/APL/SEA/poppler-0.68.0/bin" #
except:
    messagebox.showinfo("Aviso","Não há conexão com o P:\APL\SEA, ou você não tem autorização")

def verify(**kwargs):
    """
    Essa função utiliza processmento de imagem para verificar se há algo do tipo "fail" nas páginas dos arquivos
    """
    
    label = kwargs.get("label")
    lbl = kwargs.get("lbl_p")
 
    dir_FILE = askdirectory() #Pede ao usuário a pasta desejada
    if dir_FILE == "":
        messagebox.showwarning("Aviso!","Selecione alguma pasta válida")
        return
    print(dir_FILE)
    arquivos = listdir(dir_FILE) #Cria lista dos arquivos
    #dir_FILE = 'C:/Users/marcelo.filho/Desktop/MARCELO F. FILHO/DOCS/Documentos_Stefany_Tortato'
    subs_path1 = [dir_FILE+"/"+x for x in arquivos]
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
    
    lbl.place(width=190)
    lbl.configure(text="ETAPA ÚNICA VER. FAIL",anchor="center")
    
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
        label.place(width=int(190*i/k))
        if 100*i/k > 25:
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
        label.update()
        
    label.place(width=190)
    label.configure(text="100%")
    label.update()
    
    txt = open(dir_FILE+"/lista_FAIL.txt", "w") #dir_FILE
    txt.write(f"Documentos que apresentam 'FAIL' no escopo = {fail}\n Documentos que apresentam ou CERTIFICADO: {cert}\n\n")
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

def verify_cod(**kwargs):
    """
    Essa função inicia a verificação de códigos nos PDFS, a partir da pasta descompactada 
    Aqui o txt do relatório é criado e toda não-conformidade é excrita nele. 
    A pasta é fornecida pelo usuário e as variáveis recebidas como argumentos chave:
        - lbl: Label que indica a etapa na qual a ferramenta está;
        - label: label que cresce a cada iteração, em forma de barra de progresso.

    """
    
    # Conexão a plataforma do maria db
    try:
        conn = mariadb.connect(
            user=user_intra,#"root",#
            password=password_intra, #"lembrei",##Melhor senha, essa é braba
            host=host_intra, #"localhost",#
            port=3306,
            database="db_a1verify")
        cur = conn.cursor() #Criando cursor
        #Se conseguiu conectar
    except mariadb.Error as e:
        onde = "todas as informações serão registradas em um arquivo txt"
        messagebox.showwarning("Aviso",f"A conexão com o banco de dados falhou devido ao erro: {e}, {onde}")
        
    pasta = askdirectory() #Pede a pasta ao usuário
    if pasta == "": #Se a pasta não foi escolhida, mostra o pop-up
        messagebox.showwarning("Aviso!","Selecione alguma pasta válida")
        return
    label = kwargs.get("label") #Extrai o label de progresso do argumento chave
    lbl = kwargs.get("lbl_p") #Extrai o label das etapas do argumento chave
    destino = pasta+"/PDFS/" #Cria a variável de destino
    
    try: #Tenta criar a pasta de destino onde ficam os pdfs
        mkdir(destino)
    except:
        pass #Se não deu é porque já foi criado

    #Txt com o relatório de erros de verificação de código    
    txt = open(destino+"Relatorio_verify_cod.txt","w") #Cria o txt de relatório na pasta de destino
    txt.write("Relatório da verificação:\n") #Escreve que esse é o relatório de verificação
    
    consulta_itens(pasta,destino,txt,cur,conn,label = label, lbl_p = lbl) #Chama a função que irá limpar a pasta e fazer triagem
    #Após terminar todos os processos, o pop-up deve ser mostrado
    messagebox.showinfo("Aviso","As Verificações foram Realizadas com Sucesso!")

def cons_it(pasta,destino,txt,cur,conn):
    tipo_item = "30024" #Tipo item dos isométricos de projeto
    num_os = "2121" #Os selecionada para os isométricos que se desejam obter
    campos = f'"Tipo_de_documento":"ISO - Desenho de Isométrico","Numero_da_OS":"{num_os}"' #Campos dos isométricos por os
    url = "https://greendocs.a1.ind.br/api/v2/items?projeto=30020&idTipoItem="+tipo_item+"&camposPesquisa={"+campos+"}&retornaMetadados=1" 
    
    while True:
        try:
            r = get(url, auth=auth_gd())
            list_docs = [(x['Nome_Documento'], x['NumeroRevisao'], x['Numero_do_cliente']) for x in r.json()] #Cria lista a partir do objeto json recebido
            revs_gd = [rev[1] for rev in list_docs] #Revisões do greendocs
            docs_gd = [doc[2] for doc in list_docs] #Nomes do arquivo vindos do greendocs
            cods_gd = [doc[0] for doc in list_docs]
            break #Se n deu ruim, é porque deu boa
        except:
            pass #Tenta de novo

    cur.execute("SELECT tb_verify_cod_doc,tb_verify_rev,tb_verify_arq,tb_verify_status FROM tb_verify where tb_verify_status = 'cod errado'")
    errados = cur.fetchall()# Recebe os documentos validados
    erros = list(dict.fromkeys([(er[0],er[1],er[2],er[3]) for er in errados])) #Lista os verificados com cod e extensão
    
    verifique = erros
    
    cur.execute("SELECT tb_verify_cod_doc,tb_verify_rev,tb_verify_arq,tb_verify_status FROM tb_verify where tb_verify_status = 'ok'")
    cad = cur.fetchall()# Recebe os documentos validados
    verificados = list(dict.fromkeys([(c[0],c[1],c[2],c[3]) for c in cad])) #Lista os verificados com cod e extensão
    ver_revs = [d[1] for d in verificados] #Revisões dos documentos verificados
    ver_docs = [d[2] for d in verificados] #Nomes dos documentos verificados
    ver_cods = [d[0] for d in verificados] #Códigos dos documentos verificados
    
    c = 0
    for cod in cods_gd: #Para cada código do greendocs
        try: #Tenta achar o código, se não houver é porque o doc é novo, então coloca na verificação
            if int(revs_gd[cods_gd.index(cod)]) > ver_revs[ver_cods.index(cod)]:
                verifique.append(cod)
        except Exception as ex:
            print(ex)
            c += 1
            verifique.append(cod)

    verify = list(dict.fromkeys(verifique)) #Lista final para verificação
    ver_doc = []
    for cod in verify:
            ver_doc.append(docs_gd[cods_gd.index(cod)])

def consulta_itens(pasta,destino,txt,cur,conn,**kwargs):
    """
    Essa função faz uma requisição ao greendocs que retorna todos os isométricos do projeto selecionado
    e compara esses documentos com os salvos no banco de dados db_a1verify
    
    Parameters
    ----------
    pasta : string
        É o caminho selecionado pelo usuário onde devem estar os documentos já descompactados.
    destino : string
        É a pasta PDFS criada dentro do diretório apontado pelo usuário.
    txt : file
        É o arquivo txt onde os dados são informados ao usuário.
    cur : MariaDb.cursor
        é o cursor de conexão com o banco de dados.
    conn : MariaDb Connector
        conexão com o banco de dados.
    **kwargs : Tkinter.label
        São dois labels do tkinter para avisar ao usuário o progresso do programa e as etapas.

    Returns
    -------
    None. Mas chama a função que irá 'limpar a pasta, realizando triagem dos documentos'

    """
    
    label = kwargs.get("label") #Extrai o label de progresso do argumento chave
    lbl = kwargs.get("lbl_p") #Extrai o label das etapas do argumento chave
    
    #Atualizando os labels
    lbl.place(width=190)
    lbl.configure(text="Início -> Consulta ao Greendocs",anchor="center")
    lbl.update()
    label.place(width=190)
    label.configure(text="Leva em torno de 20 segundos.",anchor="center")
    label.update()
    
    tipo_item = "30024" #Tipo item dos isométricos de projeto
    num_os = "2121" #Os selecionada para os isométricos que se desejam obter
    campos = f'"Tipo_de_documento":"ISO - Desenho de Isométrico","Numero_da_OS":"{num_os}"' #Campos dos isométricos por os
    url = "https://greendocs.a1.ind.br/api/v2/items?projeto=30020&idTipoItem="+tipo_item+"&camposPesquisa={"+campos+"}&retornaMetadados=1" 
    
    while True:
        try:
            r = get(url,auth=auth_gd())
            list_docs = [(x['Nome_Documento'], x['NumeroRevisao'], x['Numero_do_cliente']) for x in r.json()] #Cria lista a partir do objeto json recebido
            revs_gd = [rev[1] for rev in list_docs] #Revisões do greendocs
            docs_gd = [doc[2] for doc in list_docs] #Nomes do arquivo vindos do greendocs
            cods_gd = [doc[0] for doc in list_docs]
            break #Se n deu ruim, é porque deu boa
        except:
            pass #Tenta de novo

    cur.execute("SELECT tb_verify_cod_doc,tb_verify_rev,tb_verify_arq,tb_verify_status FROM tb_verify where tb_verify_status = 'cod errado'")
    errados = cur.fetchall()# Recebe os documentos validados
    erros = list(dict.fromkeys([(er[0],er[1],er[2],er[3]) for er in errados])) #Lista os verificados com cod e extensão
    
    verifique = erros
    #for erro in erros:
    #    if erro[1] <= int(revs_gd[cods_gd.index(erro[0])]): #Se a revisão for menor ou igual a do greendocs
    #        verifique.append(erro[0]) #Verifica o documento
                
    #Cria tuple com os documentos já verificados
    #Se for diferente de 'ok', 
    cur.execute("SELECT tb_verify_cod_doc,tb_verify_rev,tb_verify_arq,tb_verify_status FROM tb_verify where tb_verify_status = 'ok'")
    cad = cur.fetchall()# Recebe os documentos validados
    verificados = list(dict.fromkeys([(c[0],c[1],c[2],c[3]) for c in cad])) #Lista os verificados com cod e extensão
    ver_revs = [d[1] for d in verificados] #Revisões dos documentos verificados
    ver_docs = [d[2] for d in verificados] #Nomes dos documentos verificados
    folhas = [] #Lista das folhas dos documentos que foram verificados e estão no DB
    docs_ok = [] #Lista dos documentos já verificados
    
    for documento in ver_docs: #Cria a lista dos documentos que estão ok
        if "_F" in documento:
            folhas.append((documento,ver_revs[ver_docs.index(documento)]))
        else:
            docs_ok.append((documento,ver_revs[ver_docs.index(documento)]))
    
    docs_folha = [] #Documentos referentes as folhas
    for folha in folhas: #Separa as folhasdo mesmo documento
        doc_f = folha[0].replace(folha[0][-5:],"")
        if not(doc_f in docs_folha): #Se o documento não estiver na lista
            docs_folha.append((doc_f,folha[1])) #Coloca na lista os documentos da folha

    for arq_folha in docs_folha: #Insere na lista dos verificados os arquivos com n folhas
        docs_ok.append(arq_folha)

    verificar = [] #Cria lista dos arquivos que ainda devem ser verificados
    for gr_doc in docs_gd: #Cria os itens que devem ser verificados
        if gr_doc in ver_docs:
            rev_gd = revs_gd[docs_gd.index(gr_doc)] #Encontra a revisão do arquivo no greendocs
            if rev_gd.isdigit(): #Tenta verificar, se der qualquer erro, insere nos que devem ser verificados      
                if int(rev_gd) > int(ver_revs[ver_docs.index(gr_doc)]): #Se a revisão do greendocs for maior
                    verificar.append(list_docs[docs_gd.index(gr_doc)])
            else:
                verificar.append(list_docs[docs_gd.index(gr_doc)])
        elif gr_doc + "_F001" in ver_docs: #Se for do tipo folha
            gr_doc_fh = gr_doc + "_F001"
            rev_gd = revs_gd[docs_gd.index(gr_doc)] #Encontra a revisão do arquivo no greendocs
            if rev_gd.isdigit(): #Tenta verificar, se der qualquer erro, insere nos que devem ser verificados      
                if int(rev_gd) > int(ver_revs[ver_docs.index(gr_doc_fh)]): #Se a revisão do greendocs for maior
                    verificar.append(list_docs[docs_gd.index(gr_doc)])
            else:
                verificar.append(list_docs[docs_gd.index(gr_doc)])
        else:
            verificar.append(list_docs[docs_gd.index(gr_doc)])

    for doc in verificados: #Compara revisão e nome dos arquivos que ainda precisam ser verificados
        if "_F" in doc[2]: #Se o documento for uma folha e a folha estiver na lista para verificar, retira do _F para frente
            arq = doc[2].replace(doc[2][-5:],"")
        else:
            arq = doc[2]
        try:
            rev_gd = revs_gd[docs_gd.index(arq)] #Encontra a revisão do arquivo no greendocs
        except:
            pass
        if rev_gd.isdigit(): #Tenta verificar, se der qualquer erro, insere nos que devem ser verificados      
            if int(rev_gd) >= int(doc[1]) or doc[2]=="ok": #Se a revisão do greendocs for maior ou igual que a do banco de dados
                try:
                    verificar.remove(verificar[verificar.index(arq)])
                except:
                    pass
    
    verificar_arqs = [row[2] for row in verificar]
    cur.execute("SELECT tb_verify_cod_doc,tb_verify_rev,tb_verify_arq FROM tb_verify where tb_verify_status <> 'ok'")
    errados = cur.fetchall()# Recebe os documentos errados
    #arqs_errados = [err[2] for err in errados]
    
    for errado in errados:
        if not(errado[2] in verificar_arqs): #Se o arquivo errado não estiver na lista para verificar, olha a revisão
            arq_e = errado[2]
            if "_F" in arq_e:
                arq_e = arq_e.replace(arq_e[-5:],"")
        
            if errado[1] >= int(list_docs[docs_gd.index(arq_e)][1]):#Se a revisão do documento errado por maior ou igual a revisão do gdocs
                verificar.append(errado) #Insere na lista os docs errados
    
    print(f'Vai verificar: {len(verificar)} documentos')
    
    limpa_pasta(pasta,destino,txt,cur,verificar,conn, label = label, lbl_p = lbl) #Chama a função que irá limpar a pasta e fazer triagem
    
def limpa_pasta(pasta,destino,txt,cur,verificar,conn,**kwargs):
    """
    Essa função irá limpar a pasta, descompactando os ZIPS e fazendo triagem dos PDFS e DWGS
    recebe como argumento:
        - pasta: é a pasta fornecida pelo usuário na função verify_cod para que a triagem seja realizada
        - ext: indica a extenção dos arquivos que serão extraídos
        - lbl: Label que indica a etapa na qual a ferramenta está;
        - label: label que cresce a cada iteração, em forma de barra de progresso.
    Ao final, essa função chama a dwg_pdf que irá converter os documentos de DWG para PDF, não retorna valores
    """
    
    #Essa função limpa a pasta em questão, retirando os arquivos na extenção fornecida dos zips pasta
    docs = listdir(pasta)
    dwgs = f'{pasta}/DWGS/' #Cria a pasta onde os dwgs serão alocados e posteriormente convertidos
    exts = [] #Lista para reencontrar as extensões nos arquivos
    
    for item in docs: #Remove as extensões para poder comparar as listas
        ext = "."+str(item).split(".")[-1] #Encontra a extensão do arquivo
        not_ext = str(item).replace(ext,"") #Retira a extensão do arquivo
        exts.append([not_ext,ext]) #Salva nome e extensão em uma lista
    
    verif = [vf[2] for vf in verificar] #Cria lista dos docs que devem ser triados
    triar = list(set([n[0] for n in exts]).intersection(verif)) #Arquivos para verificar sem extensão
    
    files = [] #Lista de arquivos que serão verificados
    nomes = [ex[0] for ex in exts]
    exten = [ex[1] for ex in exts]
    for nome in triar: #Reencontra as extensões
        f = nome+str(exten[nomes.index(nome)]) #Reconstroi o nome
        files.append(f) #Adiciona o nome exato do arquivo que deve passar pela triagem
    
    lbl = kwargs.get("lbl_p")
    label = kwargs.get("label")
    try: #Cria a pasta dos arquivos
        mkdir(dwgs) #Cria a pasta onde ficarão os DWGS
    except:
        pass
    
    ext = ".dwg"
    if not "." in ext: #Corrige a extenção
        ext = "." + ext
    i = 0 #Cria indice para barra de progresso
    k = len(files) #Pega o número total de arquivos
    #Primeira fase, extração e triagem
    
    lbl.place(width=190)
    lbl.configure(text="ETAPA 1/3 - TRIAGEM/DESCOMP",anchor="center")
    
    for file in files:
        api = "Documentos_API_Integracao" in file #Variável que não permite pegar o zip geral pelo seu tamanho elevado
        zipa = ".zip" in file #Var de controle se o doc é zipado ou não
        exte = ext in file #Booleano que informa se a extenção é um dwg ou não
        pdf = ".pdf" in file #Verifica se o arquivo é um PDF
        if zipa and not(api or exte or pdf): # Pega apenas os zip's excruindo o zip geral
            with ZipFile(pasta+"/"+file) as myzip: # Abre o arquivo como zip
                name_list = myzip.namelist() # Lista os zips dentro do zip
                for name in name_list:
                    if ext in name: #Só extrai se for DWG
                        myzip.extract(name, path=dwgs) #Extrai um por um (Não, não deu certo extrair sé PDF)
        
        elif exte and not (api or zipa): #Se for da extensão solicitada move
            notzip = pasta+"/"+file #Arquivo que não é zip
            try: #Tenta descompactar e mover para pasta dos DWGS
                #Esse replace é dado pois às vezes o greendocs coloca arquivos com zip
                move(notzip.replace(".zip",""),dwgs+file.replace(".zip","")) 
            except: #Senão, insere a exceção no relatório
                #Escreve que esse é o relatório de verificação
                txt.write(f"\nO arquivo {file} não pôde ser movido para {pasta}\n")
        
        elif pdf and not(exte or zipa or api): #Se for um pdf
            try:
                notzip = pasta+"/"+file #Arquivo que não é zip
                move(notzip.replace(".zip",""),destino+file.replace(".zip",""))
            except:
                txt.write(f"\nO arquivo {file} não pôde ser movido para {pasta}\n")
                    
        elif api and not(exte or zipa or pdf):
            next

        i+=1
        #print(i)
        label.place(width=int(190*i/k))
        if 100*i/k > 25:
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
        else:
            label.configure(text="",anchor="center")
        label.update()
        
    label.place(width=190)
    label.configure(text="100%")
    label.update()
    
    dwg_pdf(dwgs,destino,txt,cur,verificar,conn, label = label, lbl_p = lbl)

def dwg_pdf(dwgs,destino,txt,cur,verificar,conn,**kwargs):
    """
    A função objetiva converter DWG para PDF utilizando a API do Draft Sight
    recebe como argumento:
        - dwgs: a pasta onde estão os dwgs
        - lbl: Label que indica a etapa na qual a ferramenta está;
        - label: label que cresce a cada iteração, em forma de barra de progresso.
    Não retorna valores, mas insere os PDFS convertidos na pasta PDFS e deixa os DWGS intactos na pasta DWG
    """
    
    nl = "\n"
    #Recebe os labels dos argumentos chave
    label = kwargs.get("label")
    lbl = kwargs.get("lbl_p")
    
    #Atualiza o label de status
    lbl.place(width=190)
    lbl.configure(text="ETAPA 2/3 - CONV. DWG --> PDF",anchor="center")  
    
    lbl.update() # Atualiza o label de status
    done = listdir(dwgs.replace("DWGS","PDFS"))
    
    list_dwgs = listdir(dwgs) #Todos os arquivos da pasta
    feito = [str(item).replace(".pdf",".dwg") for item in done] #Troca o .pdf por .dwg para comparar as listas
    list_final = list_dwgs #Lista dos faltantes que serão convertidos
    
    for conv in feito: #Para cada arquivo convertido nos arquivos feitos
        if (str(conv) in list_dwgs): #Se o arquivo convertido estiver na lista dos dwgs
            list_final.remove(conv) #Remove para não converter novamente
    
    k = len(list_final) #Número de arquivos a processar
    
    if k > 0: #Se o número de arquivos para converter for maior que zero
        num_docs = 20 #15 documentos abertos por vez
        sleep_time = 1 #tempo de espera entre fechar os documentos e abrir o draftsight denovo
        dsapp = Dispatch('DraftSight.Application') #Abre o Draft Sight
        dsapp.AbortRunningCommand() # Aborta os comandos que estariam ocorrendo
        dsapp.Visible = True #Deixa invisível a aplicação
        i=0 #índice dos arquivos zerados
    
        last_file = "" #Último arquivo processado
    
        for file_name in list_final:#Faz verredura na pasta toda
            file = ospath.join(dwgs, file_name)
            if 'dwg' in file:
                try:
                    try:
                        dsdoc = dsapp.OpenDocument2(file, 0, 0)#Default, Default.
                    except:
                        txt.write(f"{nl}O arquivo {file_name} não pôde ser convertido para pdf{nl} e deu erro no dispatch")
                        dsapp.CloseDocument(last_file, False)
                        sleep(sleep_time) #Espera antes de abrir novamente o DROFTOSIGTH
                        dsapp = Dispatch('DraftSight.Application')
                        dsapp.Visible = True
                        next
                    name = dsdoc.GetSheets()[0].Name  # Model
                    dsdoc.GetSheet(name).Activate()
                    # alterar todos os textos para o text_type
                    settings = dsapp.GetPrintManager()
                    settings.SetSheets([name])
                    settings.Printer = 'PDF'
                    settings.Quality = 2  # Normal 300dpi
                    settings.PaperSize = 'ISO_expand_A3_(420.00_x_297.00_MM)'
                    settings.SetPrintMargins(0.5, 0.5, 0.5, 0.5)
                    settings.Orientation = 0  # Portrait
                    settings.SetPrintRange(1, '', False, 0.0, 0.0, 0.0, 0.0)
                    # AllGeometry, Named_View, Window, lower x, lower y, upper x, upper y.
                    settings.scaleToFit = True
                    settings.PrintOnCenter = True
                    settings.PrintSheetLast = True
                    pdf_file = ospath.join(destino, file_name.replace(file[-4:], ".pdf"))
                    settings.PrintOut(1, pdf_file)  # N copies.
                except:
                    try:
                        dsapp.CloseDocument(last_file, False)
                        sleep(sleep_time)
                        dsapp = Dispatch('DraftSight.Application')
                        dsapp.Visible = True
                    except:
                        txt.write(f"{nl}O arquivo {file_name} não pôde ser convertido para pdf{nl}")
                        pass
                
                last_file = file #Atualiza o último arquivo
                
                if not (i % num_docs): # A cada num_docs documentos o draft é fechado e novamente aberto
        
                    try:
                        dsapp.CloseDocument(last_file, False)
                        sleep(sleep_time)
                        dsapp = Dispatch('DraftSight.Application')
                        dsapp.Visible = True 
                        #dsdoc_list = dsapp.GetDocuments()
                        #for dsdoc in dsdoc_list:
                        #    path_name = dsdoc.GetPathName()
                        #    if path_name != 'NONAME_0.dwg':
                        #        dsapp.CloseDocument(path_name, False)  
                    except:  
                        txt.write(f"{nl}O arquivo {file_name} não pôde ser convertido para pdf{nl}")
                        print("Deu reuim ao fechar os drofto sigto")
                        next
                
            i+=1 #Atualiza a barra de progresso
            label.place(width=int(190*i/k))
            if 100*i/k > 20: #Mostra o texto a partir de 20%
                label.configure(text=str(round(100*i/k,2))+"%",anchor="center") #Calcula percentual
            else: #Se for menor que 20%, não mostra texto
                label.configure(text="",anchor="center")
            
            label.update()
        
        try:#Tenta fechar tudo + o draft
            dsdoc_list = dsapp.GetDocuments()
            for dsdoc in dsdoc_list:
                path_name = dsdoc.GetPathName()
                dsapp.CloseDocument(path_name, False)  
            
        except:
            pass
    
    label.place(width=190)
    label.configure(text="100%",anchor="center")
    label.update()
    
    #Indo para a etapa 3
    ver_zeros(destino,txt,cur,verificar,conn,label = label, lbl_p = lbl)
    
def ver_zeros(path,txt,cur,verificar,conn,**kwargs):
    
    try:
        mkdir(path+"Reprovados")
        mkdir(path+"Reprovados/P_Falso_Positivo")
    except:
        pass
    
    nl = "\n"
    lbl = kwargs.get("lbl_p")
    label = kwargs.get("label")
    i = 0
    pasta_list = listdir(path) #Obtem os arquivos da pasta
    docs_list = [pdf.replace(".pdf","") for pdf in pasta_list] #Retira o .pdf do final do arquivo
    ver_arqs = [row[2] for row in verificar] #Lista geral de arquivos que devem ser verificados
    arqs_ft = [] #Lista dos arquivos que devem ser verificados naquela pasta sem extensão
    arqs_son = [] #Nomes das folhas (Filhos) sem extensão
    
    #Primeira verificação para os nomes pais
    for doc in docs_list: #Compara revisão e nome dos arquivos que ainda precisam ser verificados
        if "_F001" in doc: #Se o arquivo for uma folha, então ele herdou do pai
            #arqs_ft.append(doc.replace(doc[-5:],""))
            c_doc = doc.replace(doc[-5:],"")
            if c_doc in ver_arqs and not(c_doc in arqs_ft):
                arqs_ft.append(doc) #Nesse caso específico acrescenta com o 1 na frente
                next #E pula o resto
        elif "_F" in doc and not ("_F001" in doc): #Se não for a primeira folha, então ele herdou do pai (F_001) o nome
            arqs_son.append(doc)#Documento com nome corrigido para comparação do arquivo pai
            next
        else: #Senão, usa apenas o nome base
            c_doc = doc
            #Se o documento estiver na lista dos que devem ser verificados e não estiver ainda na lista de arquivos pai, append
            if c_doc in ver_arqs and not(c_doc in arqs_ft) and not("_F" in doc): 
                arqs_ft.append(c_doc)
    
    arqis = [] #Lista final dos arquivos que devem ser verificados
    #Segunda verificação para os nomes filhos
    for son in arqs_son:
        filho = son.replace(son[-5:],"") #Nome do arquivo filho sem o _F00x
        if filho in ver_arqs:
            arqis.append(son)
            
    for ft in arqs_ft:
        if ft in ver_arqs: #Se o arquivo pai em questão está em ver_arqs
            arqis.append(ft) 
        elif ft.replace(ft[-5:],"") in ver_arqs: #Verifica os arquivos da folha 1
            arqis.append(ft)
    
    arqs = [str(iso)+".pdf" for iso in arqis]
    print(arqs)
    
    lbl.place(width=190)
    lbl.configure(text="ETAPA 3/3 - VERIFICANDO COD",anchor="center")
    k = len(arqs)
    feito = []
    #Lista das POUCAS exceções
    lista_ex = ["Valvula","Válvula","Valv","valv","válv","Instrumento","Medidor","Placa","handhebel","Handhebel","Manometro","Carretel",
                "tomada","manômetro","Manômetro","instrumento","amostrador","Amostrador","placa","klapppe","Klappe","Schieberventil",
                "schieberventil","medidor","Sight","sight","Indicador","indicador","Indicator","indicator","Needlevalve","Alavanca",
                "Pressure"," Air ","TE, ","Sifao","CERLIC","sifão","sifao","Sifão","Temperature","temperature","Sampling,NOVE","Vvula",
                "Sampling,BTG","Conexão","140BW","conexao","conexão","Conexão","Amostrador,BTG","Purgador,T","Purgador,W","Tomada",
                "Air_valve,FL,","Purgador,FL,","purgador,","Filtro","filtro","Strainer,FL","Strainer,T","strainer","Dreiwegventil",
                "Handratt,GS","handrat","dreiwegventil","Vohuda","Vélyula","Véivula","Vando","Volvo","Vhuda","HandhebeL","Venda",
                "Dreiwegventil","Vanda","Vinda","Wivula","Votuda","Vohnda","Véhuda"," Retenção ","Vobvula","Vélvula","Vólvula","Volvda",
                "Retenção","Esfera","Borboleta","Alavanca","vélvula","Vólvua"]
    #Lista dos possiveis códigos zerados
    lista_z = ["000000000","00000000","0000000","000000","D00000","0D000000","00D00000","0DOD000","0DOOD00","0O00DOO","O00000","00000",
               "OD0000","00000D","D0O0D","OOO0D","DDD0","OD0OD","00O0O","D0D00","00D0D","0OD00","D00OD","00DO0","D00DO","D0D0","O0O00"]
       
    for arq in arqs[::-1]: #Varre toda pasta na ordem inversa
        print(arq)
        tic = datetime.now()# Inicia timer
        arqi = arq.replace(".pdf", "") #Nome do PDF fonte sem extenção
        verify = True #Variável de controle para verificação, resetado para true a cada ciclo

        if "_F" in arqi:
            #Verifica se o arquivo já foi verificado com sucesso
            arq_f = arqi.replace(arqi[-5:],"")
            
            cur.execute(f"SELECT tb_verify_rev,tb_verify_status FROM tb_verify where tb_verify_arq = '{arqi}'")
            ver_status = cur.fetchall()
            
            revs_arqi = [rw[0] for rw in ver_status] #Revisões cadastradas do documento em questão
            status_arqi = [rw[1] for rw in ver_status] #Status do documento
            rev_at = verificar[ver_arqs.index(arq_f)][1] #Revisão atual do arquivo folha
            
            if len(revs_arqi) > 0: #Se não veio vazio, verifica status e revisão
                
                if int(rev_at) > max(revs_arqi): #Se a revisão atual for maior que a do banco para arquivo folha
                    
                    verify = True #Variável de controle para verificação
    
                else: #Se for menor ou igual, verifica o status
                    if status_arqi[revs_arqi.index(max(revs_arqi))] == "ok":
                        verify = False #Variável de controle para verificação
            else: #Verifica tudo e cadastra, se não veio vazio
                verify = True

        if ".pdf" in arq and verify:
            try:
                pages = convert_from_path(path+arq, poppler_path=poppler_path) #Converte pdf para imagem
            except:
                next
            
            ln = "Sem Cod. Zero"
            err = "ok" #Zera o erro para a próxima iteração
            verificado = []
            
            #Encontrar código e revisão do arquivo na lista que veio greendocs
            try: #Se tentou e não achou, com certeza é folha tal, então as folhas também serão cadastradas
                ix = ver_arqs.index(arqi) #Índice onde estão código+revisão do documento
                dt = verificar[ix] #dados do código + revisão
            except:
                arq_base = "_"+arqi.split("_")[-1] #Formata os arquivos do tipo F_xx
                cr = verificar[ver_arqs.index(arqi.replace(arq_base,""))] #Código e revisão
                dt = [cr[0],cr[1],arqi] #Cria cadastro das folhas
                
            pg = 0
            arq_pgs = [] #lista das páginas do arquivo
            done = False #Variável de controle para documentos já movidos
            for page in pages:
                pg+=1 #Incrementa a página
                fileimg = f"{path+arqi}-p{pg}.jpg" #Cria a imagem da página 'c'
                arq_pgs.append(fileimg) #Adiciona página às páginas do arquivo
                page.save(fileimg, "JPEG")
                mv = path+"reprovados/"+arq
                mvf = path+"reprovados/P_Falso_Positivo/"+arq
                #try: #Tenta ler o texto da imagem
                try:
                    t = text_img(fileimg)
                except:
                    t = "Erro de conversão do texto 000000000"
                
                linhas = t.split("\n")
                
                for linha in linhas: #Varre as linhas da legenda
                
                    for zero in lista_z: #Verifica todos os zeros
                        if zero in linha: #and not(zerado): #Se encontrou zeros na linha em qualquer um dos casos mapeados na lista Z
                            #Verifica uma série de condições na linha, para então reprovar
                            ln = linha
                            
                            for word in lista_ex: #Para cada palavra na lista de exceções
                                if (word in linha): #Se houver uma das palavras permitidas na mesma linha do zero
                                    print(word)
                                    break #Quebra o loop das palavras indo para a próxima linha
                                elif word == lista_ex[-1]: #Se varreu tudo e não achou:
                                    err = "cod errado"
                                    print(f'Achou {linha}')
                                    txt.write(f"{nl}O documento: {arq} apresentou código equivocado na linha: {linha}")
                                    try:
                                        move(path+arq,mv) #Move o arquivo para a pasta dos reprovados
                                    except:
                                        err += f"Não foi possível mover o documento {arq}."
                                        txt.write(f"{nl}{err}")
                                        
                                    done = True #Foi feito
                                    break #Quebra o loop das palavras
                            
                                elif linha == "000000000": #Se a linha for zerada, pode ser um falso positivo
                                    err = "cod zerado, possível falso positivo" #Código que será cadastrado no banco de dados
                                    txt.write(f"{nl}O documento: {arq} apresentou código equivocado na linha: {linha}")
                                    try: #Tenta mover para a pasta de possíveis falsos positivos
                                        move(path+arq,mvf) #Move o arquivo para a pasta dos reprovados
                                    except:
                                        err += f"Não foi possível mover o documento {arq}."
                                        txt.write(f"{nl}{err}")
                                        
                                    done = True #Foi feito
                                    break #Quebra o loop das palavras
                            
                            if done: #Quebra o for dos zeros se o arquivo foi movido
                                break
                        
                    if done: #Quebra o loop das linhas
                        break
                    
                if done: #Se o arquivo foi movido, então quebra o loop das páginas
                    break
            feito.append(arq)
            
            toc = datetime.now() - tic 
            #Insere no banco de dados
            verificado = [dt[0],dt[1],dt[2],ln,err,round(toc.total_seconds(),2)]
            cur.execute("""INSERT INTO tb_verify (tb_verify_cod_doc,tb_verify_rev,tb_verify_arq,tb_verify_linha,
                        tb_verify_status,tb_verify_tempo) VALUES (?,?,?,?,?,?)""",verificado)

        i+=1
        print(round(100*i/k,2))
        label.place(width=int(190*i/k))
        if 100*i/k > 25:
            label.configure(text=str(round(100*i/k,2))+"%",anchor="center")
        else:
            label.configure(text="",anchor="center")
        label.update()
    
    cur.close() #Fecha o cursor
    conn.commit() #Dá um commit nas alterações
    conn.close() #Fecha o canal de comunicação com o Maria DB
    
    txt.close() #Fecha o arquivo TXT
    lbl.place(width=190)
    lbl.configure(text="Verificações Finalizadas!",anchor="center")

def text_img(file,ilha=None): #Função que extrai texto da imagem 
    img = Image.open(file).convert('L')  # Para converter imagem em PB
    xf, yf = img.size
    imag = array(img)
    remove(file)
    if ilha:
        yi = 2795#int(0.12*yf)
        yff = 2845#int(0.81*yf)
        xi = 1780#int(0.687*xf)
        xf = 2380
    else:
        yi = int(0.12*yf)
        yff = int(0.81*yf)
        xi = int(0.687*xf)
    img = imag[yi:yff, xi:xf]
    text_data = image_to_string(img, lang='por', config='--psm 4 --oem 1').replace(' \n\n', '')
    return text_data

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

def verify_ilha(path,ilha):
    arqs = [file for file in listdir(path) if ('.pdf' in file) and not('.jpg' in file)] #Recebe apenas PDFS
    try:
        mkdir(ospath.join(path,'Reprovados')) #Cria pasta dos reprovados
    except:
        pass
    for arq in arqs: #Varre todos os arquivos
        try:
            pages = convert_from_path(ospath.join(path,arq), poppler_path=poppler_path)
        except:
            continue
        
        pg = 0
        for page in pages: #Varre as páginas do PDF
            pg+=1 #Incrementa a página
            fileimg = f"{ospath.join(path,arq)}-p{pg}.jpg" #Cria a imagem da página 'c'
            page.save(fileimg, "JPEG")
            try:
                t = text_img(fileimg,True)
            except:
                t = str(ilha)
            if str(ilha) in t:
                move(ospath.join(path,arq),ospath.join(path,"reprovados",arq))
                break #Quebra o loop das página e vai ao proximo arquivo
        print(arqs.index(arq)/len(arqs))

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
    
    Ver_Fail = PhotoImage(file = exe_path + "icons/btnVerFail.png") #Carrega o botão de gerar LD da pasta icons  
    Ver_Cod = PhotoImage(file = exe_path + "icons/btnVerCod.png") #Carrega o botão de gerar LD da pasta icons  
    
    l0 = Label(frame1,text="Barra de progresso:",anchor="nw")
    l0.place(width=160, height=20, x=10, y=85)      
    
    l2 = Label(frame1,bg="#c8c8c8",anchor="nw")
    l2.place(width=190, height=15, x=10, y=110)
    
    l1 = Label(frame1,bg="#f58c32",anchor="nw")
    l1.place(width=190, height=15, x=10, y=110)  
    l1.update()

    b0 = Button(frame1)
    b0.config(image=Ver_Fail, command=lambda: verify(label = l1, lbl_p = l0), width="80", height="60", bd=0)
    b0.place(x=20,y=20) 
    
    b0 = Button(frame1)
    b0.config(image=Ver_Cod, command=lambda: verify_cod(label = l1, lbl_p = l0), width="80", height="60", bd=0)
    b0.place(x=110,y=20)
    
    bg.pack()
    frame1.mainloop()
