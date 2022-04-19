# -*- coding: utf-8 -*-
"""
Created on Fri Jan 10 09:23:46 2020

Esse programa tem por intuito gerar LISTAS DE DOCUMENOS no padrão A1 para puterior cadastro no greendocs e suportar a API de UPLOAD!
https://greendocs.a1.ind.br/api/v2/items?NomeDocumento=C-07-835462-024-X-DRW-11621&TipoItem=30029

@author: marcelo.filho
"""
import os
from os import listdir, path as ospath, remove, mkdir
import xlrd  # Permite carregar excel
import numpy as np
from pandas import DataFrame, ExcelFile
from requests import put, get, post  # Importa a biblioteca para API´s
from requests.auth import HTTPBasicAuth  # Permite realizar automaticamente a autenticação com o greendocs
from zipfile import ZipFile
from datetime import date, timedelta, datetime
from time import strftime, sleep
from pytz import timezone as tmz

from shutil import move
from celery_progress.backend import ProgressRecorder  # Permite emular a barra de progresso
from django.utils import timezone
from celery import shared_task

from .utils import list_doc_cons, list_doc_cad, new_document, new_report, update_report, cons_week_err
from a1hub.utils import ProgressTask, env_mail
from documentacao.utils import log_documentacao_request
from .models import *
from weba1.password import grendocs_user, grendocs_password
from weba1.settings import DEVEL
versao = "ListDoc v2.9.8 - WEB"
fer_email = "listdoc@a1.ind.br"  # Email de automação da ferramenta
sea_email = 'sea@a1.ind.br'

class A1FerListDoc(ProgressTask):

    def __init__(self, *args, **kwargs):
        if args:
            self.__task = False
            print(f'Argumentos recebidos: {args}')
            self.user_final = args[4]  # Declara o nome completo do usuário
            self.login = args[6]
            self.email = f'{self.login}@a1.ind.br'.lower()
            self.header = {
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"}  # Declara header para enviar acentos à URL
            self.relatorio = []  # Lista dos erros obtidos durante a execução RELATORIO GERAL
            self.auth_gd()  # Utiliza a função para retornar a request de autenticação no GD criando a var self.authen
            self.num_os = args[0]
            self.tipo_item = args[1]  # Converter para numero
            self.main_url = args[3]
            self.Relatorio_Erros_LD = []  # Relatório com todos os erros possíveis
            self.relatorio_verify = []  # Relatório com a verificação que a doc realiza verificação de pendências + dados dos docs
            self.relatorio_tempo = []  # Declara o array com o relatório de tempo de execução
            self.report_resume = []
            self.dir_FILE = args[2]  # Retira o .zip da extensão
            self.bar = "------------------------------------------------------------------------------"
            self.fx = args[5]
            self.dict_mail = {'C': 'civil@a1.ind.br', 'M': 'mecanica@a1.ind.br', 'I': 'instrumentacao@a1.ind.br',
                              'E': 'eletrica@a1.ind.br', 'G': 'documentacao@a1.ind.br'}
            self.path_rep = args[2].replace('Temp', 'Reports')
            self.dict_err = {'OK': (0, 'OK'), 'Up': (1, 'Erro no Upload'), 'Cod': (2, 'Sem código cadastrado'),
                             'Arq': (3, 'Arquivo faltante no Upload'), 'Size': (4, 'Arquivo maior que o limite de 100Mb'),
                             'OS': (5, 'Documento cadastrado em outra OS')}
            self.rev_and = False  # Revisão da andritz, é falso até que se torne verdadeiro
            abrv = [a[0] for a in self.user_final.split('.')]  # Lista das iniciais
            abr = ''  # Abreviatura de quem cadastrou
            for ab in abrv:
                abr += (ab.upper())
            self.ld_name = datetime.strftime(datetime.now(),
                                             '%Y_%b_%d_%Hh%Mm%Ss') + '_' + abr  # Nome único da LD em questão
            self.path_lds = ospath.join(args[2].replace('Temp', 'List_Doc'), self.ld_name)
            self.total_docs = 0  # Número total de documentos processados

            # Variáveis da barra de progresso
            self.total = 1
            self.sleep_duration = 1

            self.header_number_gr = 8
            self.num_column_name_file_0_gr = 0
            self.num_column_name_file_1_gr = 1
            self.num_column_name_file_2_gr = 2
            self.num_column_name_file_3_gr = 3
            self.num_column_discipline_gr = 4
            self.num_column_document_type_gr = 5
            self.num_column_document_sub_type_gr = 6
            self.num_column_title_local_language_gr = 7
            self.num_column_title_ingles_gr = 8
            self.num_column_position_number_gr = 9
            self.num_column_author_gr = 10
            self.num_colum_revision_gr = 11
            self.num_column_status_gr = 12
            self.num_column_purpose_gr = 13
            self.num_column_media = 14
            self.num_column_gr_number = 1
            self.num_column_gr_date = 1
            self.num_row_gr_number = 5
            self.num_row_gr_date = 6

    def __call__(self, *args, **kwargs):
        """In celery task this function call the run method, here you can
        set some environment variable before the run of the task
        Parameters
        ----------
        dentro de *args obtemos:
            os : int
                Código da ordem de serviço escolhido pelo usuário.
            tipo : int
                Código do greendocs para o tpo de item a ser cadastrado, por padrão é documento externo.
            ambiente : TYPE
                DESCRIPTION.
            user : TYPE
                DESCRIPTION.
            diretorio : str
                é o caminho em que os documentos se encontram no servidor
        Returns
        -------
        None. Mas carrega os dados fornecidos e constantes necessárias para execução do a1_list_doc, tais como:

        """
        # Variavéis de ambiente.
        self.__task = True
        self.total = kwargs.get('total')
        self.sleep_duration = kwargs.get('duration')
        self.progress = ProgressRecorder(self)
        print(f'Argumentos recebidos: {args}')
        self.user_final = args[4]  # Declara o nome completo do usuário
        self.login = args[6]
        self.email = f'{self.login}@a1.ind.br'.lower()
        self.header = {"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"} #Declara header para enviar acentos à URL
        self.relatorio = []  # Lista dos erros obtidos durante a execução RELATORIO GERAL
        self.auth_gd()  # Utiliza a função para retornar a request de autenticação no GD criando a var self.authen
        self.num_os = args[0]
        self.tipo_item = args[1]  # Converter para numero
        self.main_url = args[3]
        self.Relatorio_Erros_LD = []  # Relatório com todos os erros possíveis
        self.relatorio_verify = []  # Relatório com a verificação que a doc realiza verificação de pendências + dados dos docs
        self.relatorio_tempo = []  # Declara o array com o relatório de tempo de execução
        self.report_resume = []
        self.dir_FILE = args[2]  # Retira o .zip da extensão
        self.bar = "------------------------------------------------------------------------------"
        self.fx = args[5]
        self.dict_mail = {'C': 'civil@a1.ind.br', 'M': 'mecanica@a1.ind.br', 'I': 'instrumentacao@a1.ind.br',
                          'E': 'eletrica@a1.ind.br', 'G': 'gestores@a1.ind.br'}
        self.path_rep = args[2].replace('Temp', 'Reports')
        self.dict_err = {'OK': (0, 'OK'), 'Up': (1, 'Erro no Upload'), 'Cod': (2, 'Sem código cadastrado'),
                         'Arq': (3, 'Arquivo faltante no Upload'), 'Size': (4, 'Arquivo maior que o limite de 100Mb'),
                         'OS': (5, 'Documento cadastrado em outra OS')}
        self.rev_and = False  # Revisão da andritz, é falso até que se torne verdadeiro
        abrv = [a[0] for a in self.user_final.split('.')]  # Lista das iniciais
        abr = ''  # Abreviatura de quem cadastrou
        for ab in abrv:
            abr += (ab.upper())
        self.ld_name = datetime.strftime(datetime.now(), '%Y_%b_%d_%Hh%Mm%Ss')+'_'+abr  # Nome único da LD em questão
        self.path_lds = ospath.join(args[2].replace('Temp', 'List_Doc'), self.ld_name)
        self.total_docs = 0  # Número total de documentos processados
    
        # Variáveis da barra de progresso
        self.total = 1
        self.sleep_duration = 1
        self.progress = ProgressRecorder(self)
        # Variáveis do celery.
        self.start_task()
        self.header_number_gr = 8
        self.num_column_name_file_0_gr = 0
        self.num_column_name_file_1_gr = 1
        self.num_column_name_file_2_gr = 2
        self.num_column_name_file_3_gr = 3
        self.num_column_discipline_gr = 4
        self.num_column_document_type_gr = 5
        self.num_column_document_sub_type_gr = 6
        self.num_column_title_local_language_gr = 7
        self.num_column_title_ingles_gr = 8
        self.num_column_position_number_gr = 9
        self.num_column_author_gr = 10
        self.num_colum_revision_gr = 11
        self.num_column_status_gr = 12
        self.num_column_purpose_gr = 13
        self.num_column_media = 14
        self.num_column_gr_number = 1
        self.num_column_gr_date = 1
        self.num_row_gr_number = 5
        self.num_row_gr_date = 6
        return self.run(*args, **kwargs)

    def auth_gd(self):
        """
        ESSA FUNÇÃO REALIZA A AUTENTICAÇÃO DO GREENDOCS e RETORNA UM FORMULÁRIO BASICAUTH ou sai da função caso o
        usuário não selecione corretamente um arquivo TXT com usuário e senha.
        """
        gr_auth = f'login: {grendocs_user}\nsenha: {grendocs_password}'
        self.authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),str(gr_auth.split("\n")[1].split(":")[1].strip()))
        
    def m_rev(self,rev,rev_gd):
        """
        VERIFICA SE A REVISÃO DA gr É MAIOR OU IGUAL A REVISÃO 
        rev - Revisão vinda da GR
        rev_gd - Revisão vinda de requisição HTTP
        rev_and - Bool, indica se o item em questão é revisão andritz
        Retorna:
        rev_maior - Variável bool que diz se a revisão é maior ou não
        """
        if self.rev_and: #Se a revisão não for maior e for da andritz
            return True #Força ser 'maior' e cadastrar com o mesmo número de revisão para posterior correção manual

        rev_maior = False #Variável de controle, até que se prove o contrário
        rev_char = False # Controla se é char ou não
        rev_gd_char = False # Controla se é char ou não
        rev_com = False # Controle da variável 
        
        if rev == 0 and rev_gd == 0:
            return True
        
        try: #Tenta uma série de veirficações na revisão do documento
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
                m = [False,False,False]
                print("meio", rev_gd_conv, rev_conv)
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

        if not(rev_maior) and self.rev_and: #Se a revisão não for maior e for da andritz
            return True #Força ser 'maior' e cadastrar com o mesmo número de revisão para posterior correção manual

        return rev_maior
                    
    def cons_nome(self,documento,rev): #Essa função consulta cadastro por meio do nome fornecido  
        """
        documento: STR
            código do documento proveniente da GR
        rev: STR
            Número da revisão, pode ser 1, 1.1, A, A.1, 1_comm, 1*, etc...
        ------
        Return:
        Existem seis possíveis retornos para essa função:
        True - Significa que a consulta funcionou e o arquivo já foi cadastrado e está apto a ser atualizado 
        False - Caso o documento não seja encontrado no sistema ou os parâmetros da requisição sejam incorretos
        conex - Retorna erro de conexão caso haja excessão na requisição e um pop-up informará o usuário com o erro
        Letra - Revisão com 'COM COMENTÁRIOS' que não pode ser subido na mesma GR
        OS ERRADA - Indica que a ultima revisão de documento foi cadastrada em outra OS, então o programa gera novo cadastro (POST)
        REV - Revisão da GR menor ou igual a revisão do greendocs, documento vai para LD r
        """
        
        if type(documento) != str or ".0" in str(documento)[-2:]:
            try:
                documento = str(int(documento))
            except:
                pass
        
        re = f"https://{self.main_url}/api/v2/items?NomeDocumento={documento}&TipoItem={self.tipo_item}"
        try: #Estava dando erro de DLL, nas seguintes: getcwd()+r"\DLL\libcrypto-1_1-x64.dll",getcwd()+r"\DLL\libssl-1_1-x64.dll aí deu boa
            req = get(re, auth=self.authen)
            log_documentacao_request(re, 'GET', DEVEL)
        except Exception as err:
            raise Exception(f'Erro 1: {err}')
            return "conex"
        
        if req.text == "":
            av = "O texto da requisição voltou vazia! Esse erro é faltal, entre em contato com a W3K, a requisição foi:"
            raise Exception(f'Erro 2: {av} {re}! O código de status é {req.status_code}!')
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
                try:
                    os_gd = req.text.split('Numero_da_OS:')[1].split(',')[0]
                except:
                    os_gd = f'Não foi possível consultar a OS, utiizando a da GR: {self.num_os}'
                self.act = req.json()['NomeAtividade']  # Recebe atividade atual do documento que é utuilizada no cadastro 'new_document'

                self.relatorio.append(f"A OS cadastrada para esse documento é = {os_gd}")
                if (str(self.num_os) in req.text): #Resolve o problema com as OS 
                    #Se chegou até aqui, tem tudo pra dar certo, correto? NÃO, TEM MAIS
                    try: #Tenta consultar a revisão pelo ID da revisão 
                        id_rev = req.text.split('ID_Revisao":')[1].split(",")[0].strip('"')
                        url = f"https://{self.main_url}/api/v2/items?ID_Revisao={id_rev}&TipoItem={self.tipo_item}"
                        req_rev = get(url, auth=self.authen)
                        log_documentacao_request(url, 'GET', DEVEL)
                        if "No document with ID" in req_rev.text or "An error has occurred." in req_rev.text: #Se não encontrou usa num cliente mesmo
                            rev_gd = req.text.split('Revisao_do_cliente":')[1].split(",")[0].strip('"')
                        else: #Se por algum MILAGRE encontrar, então a revisão correta é retornada
                            rev_gd = req_rev.text.split('"Numero_Revisao":')[1].split(",")[0].strip('"')
                    except:
                        rev_gd = req.text.split('Revisao_do_cliente":')[1].split(",")[0].strip('"')
                    
                    self.relatorio.append(f"Revisão no greendocs GD = {rev_gd}")
                    if self.m_rev(rev,rev_gd):
                        return True
                    else:
                        self.relatorio.append(f"Revisão recebida na GR: {rev} é menor ou igual que a cadastrada no greendocs: {rev_gd}")
                        return "REV"
                else:
                    return "OS ERRADA"
            else:
                return "nao" #Se não estiver disponível
        elif "Incorrect Parameters" in req.text and not("Com Comentários" in req.text) and not(em_revi):
            self.relatorio.append(f"Parâmetros incorretors, resposta do greendocs: {req.text}")
            return False
        elif "Com Comentários" in req.text and not(em_revi):
            return "Letra"
        elif "No document with Name" in req.text:
            self.relatorio.append(f"Documento não cadastrado, resposta do greendocs: {req.text}")
            return False
        elif em_revi: 
            #Mais um caso, se o documento estiver em revisão então esse documento vai para lista de erros
            return "em_rev"
        else: # Qualquer situação não mapeada irá disparar falso + ncad no console
            self.relatorio.append(f"Exceção não mapeada: {req.text}")
            return False #Se não estiver cadastrado
    
    def p_chave(self,tit): # Essa função define a palavra chave do documento em função do título e da diciplina

        chaves = list_doc_cons('key','') #Recebe todos os registros na tabela
        des = ""
        
        # Tenta encontrar a lista de conjuntos no título fornecido
        for cj in chaves:
            if str(cj.conj) in tit:
                des = "desenho de conjunto" # Define o desenho da bomba
                break
    
        if not(des): #Se não encontrou o tipo de desenho, procura na lista de bombas
            for bb in chaves: #Para cada probabilidade de bomba na lista das bombas
                if str(bb.bomb) in tit: # Se a sequencia de caracteres da bomba estiver no título
                    des = "desenho da bomba" # Define o desenho da bomba
                    break
        
        if not(des): #Se não encontrou em nenhuma das duas listas
            des = "desenho de detalhe" # Define o desenho da bomba
        
        return des
        
    def rev_anterior(self,codigo,revis):    
        #Essa função determina a revisão anterior de um documento e pode retornar a revisão recebida caso não encontre anterior
        
        try: #Estava dando erro de DLL, nas seguintes: getcwd()+r"\DLL\libcrypto-1_1-x64.dll",getcwd()+r"\DLL\libssl-1_1-x64.dll aí deu boa C-07-835462-024-K-DRW-0375
            url = f"https://{self.main_url}/api/v2/items?NomeDocumento={codigo}&TipoItem={self.tipo_item}&retornaMetadados=SIM"
            req_sim = get(url, auth=self.authen)
            log_documentacao_request(url, 'GET', DEVEL)
        except Exception as err:
            raise Exception(f'Erro 0: Conexão com Greendocs: {err}')
            return "conex"
        try:
            id_rev = req_sim.text.split('ID_Revisao":')[1].split(",")[0].strip('"')
            url = f"https://{self.main_url}/api/v2/items?ID_Revisao={id_rev}&TipoItem={self.tipo_item}&retornaMetadados=SIM"
            req_rev = get(url, auth=self.authen)
            log_documentacao_request(url, 'GET', DEVEL)
            if "No document with ID" in req_rev.text: #Se não encontrou usa num cliente mesmo
                rev_gd = req_sim.text.split('Revisao_do_cliente":')[1].split(",")[0].strip('"').replace(' ', '')
            else: #Se por algum MILAGRE encontrar, então a revisão correta é retornada
                rev_gd = req_rev.text.split('"Numero_Revisao":')[1].split(",")[0].strip('"').replace(' ', '')
            slash = "-----------------ANT-----------------"
            self.relatorio.append(f'\n{slash}\nREV DO GREENDOCS = {rev_gd}\nREV GR = {revis} \n{slash}')
            return rev_gd
        except Exception as erro:
            try:
                req_rev = int(revis) - 1
            except:
                req_rev = revis
            exp = f"A revisão anterior do doc {codigo} não foi encontrada, devido ao erro {erro},"
            self.relatorio.append(f'{exp} retornando rev atual menos 1 se for int')
            return req_rev
        
    def unzip(self,dir_doc):
        """
        Extrai todos os arquivos de todas as pastas zipadas
        saveas: str
            Onde salvar.
        path: str
            Diretório onde estão os arquivos
        Retorna True assim que descompacta todos os arquivos,
        Se não for possível, a função retorna falso.
        """
        
        files = listdir(dir_doc) #Recebe todos os arquivos da pasta
        n_arq = 0; self.all_grs = [] #Cria a lista de quem deve ser estraído
        for file in files: #Calcula o número de zips no diretório
            if (".zip" in file) and ("-" in file): #Se for uma GR  em pasta compactada
                self.all_grs.append(file)

        self.total = len(self.all_grs)
        for gr in self.all_grs: #Varre o diretório arquivo por arquivo
            with ZipFile(ospath.join(dir_doc,gr)) as myzip:
                myzip.extractall(dir_doc)
            remove(ospath.join(dir_doc,gr)) #Remove o arquivo Zip 
            percent = round(100*n_arq/len(self.all_grs),2)
            if self.__task:
                n_arq += self.update_progress(n_arq, f'Descompactando GRs: {percent}%') #Atualiza a barra de progresso
        return True
    
    def ver_pend(self,ldq,dir_doc):
        """
        Verifica os documentos que estão em pendência e assinala os correspondentes da LD em questão (ldq) 
        ao final retorna um relatório do que foi revisado.
        """
        
        url_cons =f'https://{self.main_url}/api/v2/items?projeto=30020&idTipoItem={self.tipo_item}&camposPesquisa='
        url_cons += "{16:'0|_|Docs. Externos - Aguardando Emissão EXT'}"
        pend = get(url_cons, auth=self.authen)
        log_documentacao_request(url_cons, 'GET', DEVEL)
        self.relatorio_verify.append(f"Status da pendência = {pend.status_code}")
    
        for i in range(ldq.nrows):
            if ldq.cell(rowx=i,colx=0).value != "" and (ldq.cell(rowx=i,colx=0).value in pend.text):
                self.relatorio_verify.append(ldq.cell(rowx=i,colx=0).value)
            elif ldq.cell(rowx=i,colx=2).value != "" and (ldq.cell(rowx=i,colx=2).value in pend.text):
                self.relatorio_verify.append(ldq.cell(rowx=i,colx=2).value)
            elif ldq.cell(rowx=i,colx=4).value != "" and (ldq.cell(rowx=i,colx=4).value in pend.text):
                self.relatorio_verify.append(ldq.cell(rowx=i,colx=4).value)
                
        j = len(self.relatorio_verify)
        if j>1: #Caso a lista tenha tamanho superior a 0
            self.relatorio_verify.append(f"Foram encontrados {j} Documentos da lista dos processados em pendência!")
            
    def tuple_lista(self,dicio_col):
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
        
    def envia_email(self,docs):
        """
        Envia e-mail automático para documentação a cada GR que é cadastrada 
        docs: Dicionário com as informações dos documentos cadastrados
        Não retorna valor, apenas executa a ação de enviar e-mails como resultado.
        """
        #us =  self.cadastro.parse(sheet_name=8) #Todos os e-mails x disciplina
        emails = [] #Cria lista que irá receber os e-mails selecionados
        #senha = "!Engenhariaa1ind.." # Senha da documentação KKKKKK
        nl = chr(10) #Permite pular linha em 'fstrings'
        
        for disciplina in docs["disciplina"].drop_duplicates(): #Varre os dados da mesma disciplina dentro do OF
            
            dict_disc = docs[docs["disciplina"]==disciplina] #Cria o dicionário da disciplina em questão
            emails = [] #Cria ou limpa a Lista dos emails de grupos
            try:
                emails.append(self.dict_mail[disciplina[0]])
            except:
                emails.append(sea_email)

            #Quebra as colunas desse dicionário
            cods_gr = self.tuple_lista(dict_disc["codigo_gr"]) #Coleta apenas a coluna com os codigos da GR
            cods = self.tuple_lista(dict_disc["codigo"]) #Cria lista dos códigos de mesma disciplina
            revs = self.tuple_lista(dict_disc["revisao"]) #Cria lista das revisões
            titulos = self.tuple_lista(dict_disc["titulo"]) #Cria lista dos títulos
            finalidades = self.tuple_lista(dict_disc["finalidade"]) #Cria lista das finalidades
            tags = self.tuple_lista(dict_disc["tag"]) #Cria lista de todas as tags
            
            # Cria assunto e texto de corpo do e-mail
            subject = f"OS {self.num_os} - {disciplina.split('- ')[1].upper()} - DOCUMENTOS EXTERNOS CADASTRADOS!"

            texto = f"Os documentos externos foram cadastrados por {self.user_final}, cujos códigos são:\n\n"
            for i in range(0,len(cods),1):
                texto += f"Código do Documento: {cods[i]}{nl}Revisão: {revs[i]}{nl}Título do Documento: {titulos[i]}{nl}"
                texto += f"Finalidade: {finalidades[i]}{nl}Tag do Documento: {tags[i]}{nl}Código da GR: {cods_gr[i]}{nl}{self.bar}{nl}"
            
            texto += f"\nE-mail automático enviado pela ferramenta A1_{versao}"
            emails.append("documentos@a1.ind.br")

            email_os = Tbostipoitem.objects.filter(tb_os_listdoc_num_os=self.num_os)
            if email_os.exists():
                email_os = email_os[0]
                if email_os:
                    emails.append(email_os.tb_os_email_envio)
            emails.append(self.email)
            env_mail(emails, subject, texto, versao=versao) #Envia o e-mail aos destinatários
    
    def mail_reports(self,report_path):
        """
        Função que cria os emails de relatórios e anexa os relatórios para análise da documentação.
        Além de anexar ainda faz um breve resumo de tudo que foi feito.

        Parameters
        ----------
        report_path : STR
            Caminho para os relatórios que foram gerados.
        report_resume : TYPE
            Texto de resumo .

        Returns
        -------
        None.

        """
        nl = chr(10) #Permite pular linha em 'fstrings'
        resumo = [f'Os relatórios e listas de documentos do cadastro realizado em {datetime.now()} por {self.user_final} estão anexados nesse email!'] #Lista com as linhas do email
        if self.relatorio:
            resumo.append(f'{nl}O relatório geral está anexado, apresentando o cadastro de {self.total_docs} documentos e {len(self.all_grs)} Guias de Remessa (GRs).{nl}')
        if self.Relatorio_Erros_LD:
            resumo.append(f'{nl}O número de falhas identificadas durante a realização dos cadostros foi {len(self.Relatorio_Erros_LD)-1}{nl}')
        if self.relatorio_verify:
            resumo.append('\nForam encontradas pendências ativas no greendocs para os documentos cadastrados, todas são apresentadas em Relatorio_Pendencias\n')
        else:
            resumo.append('Não foram encontradas pendências!\n')
        
        if len(self.all_grs) > 1:
            resumo.append(f'{nl}{self.bar}{nl}Foram processadas {len(self.all_grs)} GRs! São elas: {self.all_grs}\n')
        elif len(self.all_grs) == 1:
            resumo.append(f'{nl}Apenas a GR {self.all_grs[0]} foi processada!{nl}')
        
        tx = ''
        for rem in resumo:
            tx += rem
        
        tx += f"{nl}{self.bar}{nl}E-mail automático enviado pela ferramenta A1_{versao}"
        env_mail(['documentos@a1.ind.br', self.email], 'ListDoc: Relatório de Geral cadastro', tx, path=report_path, versao=versao)
    
    def upload_lds(self): #Essa função gera uma LD com os dados provenientes da lista de documentos da ANDRITZ, com a formatação A1
        """
        Tal função realiza upload dos dois tipos de listas no greendocs, tanto as Novas quantos as com revisão letra em formato de LD.
        """
        lista_novos = ""
        disc_doc = DataFrame({})
        windup = True  # Variável de controle do tipo de LD
        is_doc_gera_ld_in_directory = False # Variável de controle, caso não seja enviado o documento gerado pela função gera_ld essa variável ficará falsa
        arqs = list()
        FILE = None
        for i in os.listdir(self.dir_FILE):
            if ("REV_MENOR" in i) and (".xlsx" in i):
                is_doc_gera_ld_in_directory = True
                FILE = self.dir_FILE + str(i)
            else:
                arqs.append(str(i))
        if not is_doc_gera_ld_in_directory:
            raise Exception("Arquivo Gerado por Gera LD não foi recebido, ele é necessário!")

        try:
           FILE = self.dir_FILE.split('/')[-1] #Recebe nome da LD com extensão
           dir_doc = self.dir_FILE
           self.relatorio_tempo.append("TEMPO DE CADASTRO: ")
           arqs = listdir(dir_doc)
           lista_novos = FILE
           if not(("REV_MENOR" in FILE) and (".xlsx" in FILE)) and not(("LD_COM" in FILE) and (".xlsx" in FILE)):
               raise Exception("Selecione Uma lista de documentos novos gerada pelo A1_List_Doc!")
        except:
           raise Exception("Selecione um arquivo válido!")
        lista_novos = str()
        if lista_novos and windup:
            try: #Tenta abrir o arquivo do excel com as ld´s NOVAS
                ld_nova = ExcelFile(FILE) #abre a workbook que contém o arquivo
                ld_new = ld_nova.parse(sheet_name="LD")
                ld_nova_xlrd = xlrd.open_workbook(FILE) #abre a workbook que contém o arquivo
                ld_new_xlrd = ld_nova_xlrd.sheet_by_index(0)
                lista_novos = ""
            except:
                raise Exception("Selecione um arquivo válido!")
            
            lista_novos = "" #Reinicia a variável da lista de novos documentos OU cadastrados com revisão letra
            n_doc = 1
            f = ld_new.shape[0]+1
            self.total = f
            ti = datetime.now() #Reeinicia a variável ti do tempo inicial da GR
            if self.__task:
                print(['A1_List_Doc',versao,self.main_url,self.request.id,self.user_final,f'Cadastro das LDs {self.path_lds}'])
                rep_id = new_report('A1_List_Doc',versao,self.main_url,self.request.id,self.user_final,f'Cadastro da LD {self.path_lds}',self.path_rep)
            else:
                rep_id = 0

            if 'COMENTADOS' in self.path_lds:
                status_listdoc = 3 #Status de documentos comentados
            elif 'REV_MENOR' in self.path_lds:
                status_listdoc = 4 #Status de documento de revisão menor
                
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
                            pass #Se for uma ld ou GR só passa
                        else:
                            arq_tx_new = arq_name #O arquivo não está na lista

                    try:
                        arqs.remove(arq_lin) #Remove o arquivo da lista de arquivos, impossibilitanto repetição
                    except:
                        pass
                    
                    if arq_lin: #Se o arquivo da linha não for vazio
                        self.relatorio.append(f"\n{self.bar}\nArquivo da linha {i+1} da LD: {arq_lin}")
                        #A disciplina é utilizado no método put dos metadados
                        ext_arq = arq_lin.split(".")[-1]
                        ext = "." + ext_arq
                        err = 'OK'
                        tdi = timezone.localtime(timezone.now()) #Tempo em que o documento começou a ser cadastrado
                        
                        nome_ex = "" #Nome existente
                        if ld_new["CÓDIGO"].isin([arq_lin.replace(ext,"")]).any(): #Verifica se o nome principal já não está cadastrado e valida se o doc é cad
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
                            err = 'Cod'
                            self.Relatorio_Erros_LD.append(f"nome ex da exception = {nome_ex}")
                            cod = ''
                        
                        for arqi in arqs:
                            if ".xls" in arqi and ld_new_xlrd.cell(rowx=i,colx=10).value in arqi[0:9]:
                                gr_book = xlrd.open_workbook(dir_doc + "/" + arqi) #abre a workbook que contém o arquivo da GR ORIGINAL
                                gr_or = gr_book.sheet_by_index(0)
                                for j in range(gr_or.nrows):
                                    if(j>8 and j<=gr_or.nrows): #Pula as linhas do cabeçalho
                                        if (cod in gr_or.cell(rowx=j,colx=1).value) or (cod in gr_or.cell(rowx=j,colx=2).value) or (cod in gr_or.cell(rowx=j,colx=3).value):
                                            autor = gr_or.cell(rowx=j,colx=9).value
                                            disp = gr_or.cell(rowx=j,colx=4).value #Recebe displicina proveniente da GR
                                            
                                            # Nova funcionalidade de palavra chave
                                            if disp == "K - Equipment" or disp == "T - Tank, Tower, Vessel":
                                                keyword = self.p_chave(str(ld_new_xlrd.cell(rowx=i,colx=6).value))
                                            else:
                                                keyword = ""
                                            
                                            discip = list_doc_cons('disp',disp) #Encontra correspondência entre as colunas
                                            if discip:
                                                disciplina = discip[0].disciplina_pt #Recebe a disciplina em PTBR
                                                aprov = discip[0].aprovador #Recebe o aprovador associado
                                            else:
                                                raise Exception(f"Disciplina {disp} Não cadastrada!")
                        
                        self.relatorio.append(f"O código do documento da linha em questão é: {cod}")
                        if len(cod)>0: #Se o nome excluso não for vazio    
                            #PLOAD dos documentos
                            revs = str(ld_new_xlrd.cell(rowx=i,colx=3).value).replace(' ', '')  # Remove espaços da rev
                            #Update da informação
                            hoje = str(date.today()).replace("-","/")+" 00:00:00"
                            hj = hoje[8:10]+hoje[4:8]+hoje[0:4]+hoje[10:]
                            prazo = str(date.today() + timedelta(days=7)).replace("-","/")+" 00:00:00"
                            pz = prazo[8:10]+prazo[4:8]+prazo[0:4]+prazo[10:]
                            rev_doc = str(ld_new_xlrd.cell(rowx=i,colx=1).value).replace(' ', '')  # Remove espaços da rev
                            rev_doc2 = str(ld_new_xlrd.cell(rowx=i,colx=5).value).replace(' ', '')  # Remove espaços da rev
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
                            
                            # Será cadastrado manualmente no sistema do GD
                            if autor == "A1":
                                autor = "A1 Engenharia"
                            elif autor == "AOY":
                                autor = "Andritz AOY"
                            # Inserir nos campos os INÚMEROS DADOS da LD escolhida e editada pela documentação
                            
                            campos_text = '{"Nome_Documento":"'+str(cod)+'","NomeAtividade":"Disponível para informação","Finalidade_do_documento":"'+str(finalidade_final)+'",'
                            campos_text += '"Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(revs.replace("+","*"))+'","Numero_do_Cliente_2":"'+str(n_cliente_2)+'",'
                            campos_text += '"Revisao_do_cliente_2":"'+str(rev_doc2.replace("+","*"))+'","Cadastrado_Por":"'+str(self.user_final)+'","GR_Cliente":"'+str(cod_gr)
                            campos_text += '","Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Prazo_de_Retorno":"'+str(pz)+'","Data_Revisao":"'+str(hj)+'","StatusEXT":"",'
                            campos_text += '"Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(titulo)+'","Aprovacao_do_Cliente_":"Não","Entrega_realizada":"'
                            campos_text += str(hj)+'","Status":"","Proprietario_do_documento":"'+str(autor)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'
                            campos_text += str(self.num_os)+'","Usuario_aprovador":"'+str(aprov)+'","AtividadeDestino":"Disponível para informação","PalavraChave":"'+str(keyword)+'"}'

                            rev_ant = self.rev_anterior(cod,rev_doc) #Determina a revisão anterior do documento

                            rev_url = f'''https://{self.main_url}/api/v2/items?NomeDocumento={cod}&Usuario={self.user_final}&TipoItem={self.tipo_item}&
                                          AtividadeDestino=Upload_Responsavel&RevisaoDocumento={rev_ant}'''
                            req_rev = put(rev_url, auth=self.authen)
                            log_documentacao_request(rev_url, 'PUT', DEVEL)
                            update_url = f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&Usuario={self.user_final}&TipoItem={self.tipo_item}'
                            update_url += f'&Campos={campos_text}&RevisaoDocumento={rev_doc}&GerarRevisao=SIM'
                            
                            #Requisição que envia somente as TAGS
                            campo_tag = '{"TAG":"'+str(tag)+'"}'
                            tag_url =f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Campos={campo_tag}'
                            req_tag = put(tag_url, auth = self.authen, headers = self.header)
                            log_documentacao_request(tag_url, 'PUT', DEVEL)
                            self.relatorio.append(f"Subida de Tag: {req_tag.status_code}")
                            
                            url =f'https://{self.main_url}/api/v2/files?NomeDocumento={cod}&Usuario={self.user_final}&TipoItem={self.tipo_item}'#&RevisaoDocumento={rev_doc}'
                            req_pdate = put(update_url, auth=self.authen, headers = self.header)
                            log_documentacao_request(update_url, 'PUT', DEVEL)
                            try:
                                up = {'file': open(dir_doc + "/" + arq_lin, 'rb')} #Informa arquivo para Upload
                                r = put(url,files=up,auth=self.authen)
                                log_documentacao_request(url, 'PUT', DEVEL)
                                if (r.status_code!=200 or r.reason != "OK" or not("0" in str(r.text))): #Se der erro de upload ele vai para o TXT
                                    err_ld = f"{self.bar}\nO arquivo {arq_lin} de código: {cod} Apresentou no Upload o status: \n{r.text} Cod.req = {r.status_code}\nGR: {cod_gr}"
                                    err = 'Up' #Código de erro no upload
                                    self.Relatorio_Erros_LD.append(err_ld)
                                else: #Se n deu erro, coloca codigo e disciplina na lista
                                    if self.main_url == "greendocs.a1.ind.br":
                                        data_doc = DataFrame(({"disciplina":[disciplina],"codigo":[cod],"revisao":[rev_doc],"titulo":[titulo],"finalidade":[finalidade_final],
                                                               "tag":[tag],"codigo_gr":[cod_gr],"datas_gr":[data_gr]}))
                                        disc_doc = disc_doc.append(data_doc,ignore_index=True)
                            except Exception as ex:
                                err = 'Arq'#Código de erro no arquivo
                                self.Relatorio_Erros_LD.append(f"Não foi possível carregar o arquivo: {arq_lin} De cod = {cod}\nDevido ao erro: {ex}\nGR = {cod_gr}")
                            
                            # Lança a disciplina individualmente
                            disc_campo = '{"Disciplina":"'+str(disciplina)+'"}'
                            url_disc =f'''https://{self.main_url}/api/v2/items?NomeDocumento={cod}&Usuario={self.user_final}
                                          &TipoItem={self.tipo_item}&RevisaoDocumento={rev_doc}&Campos={disc_campo}'''
                            put(url_disc, auth=self.authen) #Envia individualmente a disciplina
                            log_documentacao_request(url_disc, 'PUT', DEVEL)
                            #Após upadte e upload o documento é liberado para aprovação
                            url_lib =f'''https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&
                                         Usuario={self.user_final}&AtividadeDestino=Disponivel_para_informacao&RevisaoDocumento={rev_doc}'''
                            put(url_lib, auth = self.authen) #Requisição da liberação
                            log_documentacao_request(url_lib, 'PUT', DEVEL)
                            bar_cad = '\n------------------LD_CAD----------------\n'
                            self.relatorio.append(f'{bar_cad}\nCódigo do Documento: {cod}\n\nA URL para update foi: {update_url}\n\n')
                            self.relatorio.append(f'Status da Revisão: {req_rev.status_code}\nStatus de Update: {req_pdate.status_code}\n\n')
                            self.relatorio.append(f'Texto recebido após update: {r.text}\n\nStatus da requisição: {r.status_code}{bar_cad}')

                            doc_status = r.status_code
                            doc_reason = r.reason

                            if r.status_code == 401: #
                                raise Exception("Erro de Autenticação: Verifique se o login e senha mestres continuam os mesmos no caminho secreto!") 
                                #O CAMINHO SECRETO É = P:/APL/SEA/A1Ferramentas/greendocs.txt
                            elif r.status_code != 401 and r.status_code != 200:
                                raise Exception(f"ERRO NO GREENDOCS --> Status da Requisição: {r.status_code} \n Status: {r.raise_for_status()}")
                        if self.__task:
                            n_doc = self.update_progress(n_doc, f"Subindo documentos de {FILE}, {n_doc}/{f}") #Atualiza a barra de progresso
                    else:
                        self.Relatorio_Erros_LD.append(arq_tx_new) #Incrementa lista dos arquivos que não estão com nomes nas LDS
                
                    nw_id = new_document(rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',self.act,
                                         rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err])
                    print([rep_id,arq_lin.split('.')[-1],cod,rev_doc,arq_lin,self.num_os,doc_status,doc_reason,err])
                    print([nw_id,cod_gr,rev_doc,disciplina,status_listdoc,datetime.now()-tdi,self.path_lds])
                    list_doc_cad(nw_id,cod_gr,self.path_lds,data_gr,autor)
                
                #Cria um dataframe para cadastrar a LD cujo upload foi realizando no GD
                self.ver_pend(ld_new_xlrd,dir_doc) #Assim que termina de varrer a planilha verifica se está em pendência
                if disc_doc.size > 0: #Seo dataframe não estiver vazio, dispara e-mail
                    try: #Tenta enviar e-mail
                        self.total = 1 #Reseta o total para 1
                        if self.__task:
                            self.update_progress(1, "Enviando Emails")
                        self.envia_email(disc_doc)
                    except: #Caso falhe, informa por 5 segundos o usuário e acrescenta na lista de erros
                        if self.__task:
                            self.update_progress(1, "Erro ao enviar Emails")
            else:
                raise Exception("Aviso: Você deve gerar e cadastrar no Greendocs a Lista de Documentos antes de realizar o Upload!")
                return
        else:
            raise Exception("Aviso","Não foi gerada uma LD com novos documentos na pasta selecionada")
            return
        if len(self.Relatorio_Erros_LD) > 0: #Se a lista de documentos cagados for maior que zero, então:
            self.relatorio.append(f"Erro de preenchimento: Os arquivos a seguir não constam em nenhuma das LDs {self.Relatorio_Erros_LD}\nOs demais foram carregados com sucesso!")
            self.salva_txt(dir_doc, self.Relatorio_Erros_LD, "Arquivos_N_carregados_") #Salva na mesma pasta um TXt com os arquivos que não estão constando na LD
        else:
            self.relatorio.append("Aviso","Todos os Uploads foram realizados com Sucesso!")
        
        tf = datetime.now() #Reeinicia a variável tf do tempo final da GR
        dt = tf - ti #Recalcula o tempo que levou para fazer a GR
        mi = int(dt.total_seconds())
        if int(mi/60)>0: #Se deu pelo menos 1 minuto
            minu = f"{int(mi/60)} Minutos e "
        else: #Senão, deixa só os segundos
            minu = ""
        self.relatorio_tempo.append(f"A GR: {cod_gr} levou {minu}{int(mi%60)} segundos para ser cadastrada") #Escreve essa frase no arquivo selecionado

        lista_novos = ""

    def gera_ld(self): #Essa função gera uma LD com os dados provenientes da lista de documentos da ANDRITZ, com a formatação A1
    
        gera_novo = False; gera_cad = False; gera_rev = False # Variável de controle para gerar LD de docs cadastrados
        ld_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas

        dir_doc = self.dir_FILE #Encontra apenas o diretório do documento, para posterior uso

        if ospath.isfile(self.dir_FILE): #Se o usuário enviou apenas um arquivo
            dir_doc = ospath.dirname(self.dir_FILE) #Retira o arquivo do final do caminho enviado
            
        gera_letra = False #Variável de controle para gerar revisão comentada/letra
        qtd_gr = 0 # Armazena numero total de GRs na pasta
        gr_ok = 0 #Computa o numero de GRs já processadas
        ld = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de todos os documentos
        ld1 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos novos
        ld2 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrados
        ld3 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrados COM LETRA NA REVISÃO
        ld4 = DataFrame({}) #Cria um dataframe vazio para ser preenchido com a lista de documentos já cadastrados COM REVISÃO MENOR
        disc_doc = DataFrame({}) #Cria um dataframe vazio para ser preenchido com os dados de documentos para envio de e-mail
        fail_up = 0 #quantidade de falhas de upload
        
        try: #Tenta listar os arquivos do diretório, caso não consiga o programa volta ao menu anterior
            FILES = listdir(dir_doc)
        except:
            raise Exception("Selecione algum arquivo!")
            return
        
        if self.unzip(dir_doc): #Realiza Unzip de todos os arquivos
            
            try:
                FILES = listdir(dir_doc)
                FILES.sort()
            except Exception as ex:
                raise Exception(f"Erro Fatal: Status do Erro = {ex}")
            ld_gerada = False # Força que a variável de controle seja falsa para não afetar as próximas tarefas
            
            if not('.zip' in self.dir_FILE):
                mkdir(self.path_rep)
                mkdir(self.path_rep.replace('Reports','List_Doc'))
                mkdir(self.path_lds)
            else:
                print('\\'.join(self.path_rep.split('\\')[0:-1]))
                try:
                    mkdir('\\'.join(self.path_rep.split('\\')[0:-1]))
                    mkdir('\\'.join(self.path_rep.replace('Reports','List_Doc').split('\\')[0:-1]))
                    mkdir('\\'.join(self.path_lds.split('\\')[0:-1]))
                except:
                    raise Exception("Houve um problema no servidor com relação a criar um diretório")
                self.path_rep = dir_doc
            
            for FILE in FILES:
                if (".xls" in FILE) and (FILE[2]=="-") and (len(FILE) == 13): #Só prossegue se houver pelo menos o .xls como extensão do documento E UM TRAÇÕ PARA IDENTIFICAR A gr
                    qtd_gr +=1
            
            #Realiza o cadastro geral em questão tool_name, version, environment, task_id, user_name, desc
            if self.__task:
                print(['A1_List_Doc',versao,self.main_url,self.request.id,self.user_final,f'Cadastro das LDs {self.path_lds}'])
                rep_id = new_report('A1_List_Doc',versao,self.main_url,self.request.id,self.user_final,f'Cadastro das LDs {self.path_lds}',self.path_rep)
            else:
                rep_id = 0
            
            for FILE in FILES: #Encontra a GR dentro das GRs da pasta
                gr_sim = (".xls" in FILE) and (FILE[2]=="-") and (len(FILE) == 13) #Se é uma GR
                mto_sim = ".mto" in FILE# Se é lista de materias                
                
                if gr_sim and not(mto_sim): #Só prossegue se houver pelo menos o .xls como extensão do documento E UM TRAÇÕ PARA IDENTIFICAR A gr
                    book = xlrd.open_workbook(dir_doc + "/" + FILE) #abre a workbook que contém o arquivo da vez
                    #nome_arq = FILE.split(".")[0] #Pega apenas o nome do arquivo
                    lis_doc = book.sheet_by_index(0) #Encontra a primeira planilha
                    n_doc = 1 #Coloca 1 no número do documento processado
                    n_arqs = lis_doc.nrows - self.header_number_gr
                    self.total = n_arqs
                    ti = datetime.now() #Reeinicia a variável ti do tempo inicial da GR
                    
                    for i in range(lis_doc.nrows): #Esse for varre por linha a planilha selecionada
                        if(i>self.header_number_gr and i<=lis_doc.nrows): #Pula as linhas do cabeçalho

                            self.rev_and = False #Reseta para falsa a revisão andritz do documento
                            self.total_docs += 1
                            tdi = timezone.localtime(timezone.now()) #Tempo em que o documento começou a ser cadastrado
                            cadastrado = False #Reseta status para esse arquivo
                            arq_tx = ""
                            maior_100 = False #O arquivo é maior que 100Mb
                            novo_gerado = False #Reseta status para esse arquivo
                            arq_lin = "" #Variável do arquivo da linha em questão
                            comment = False #Variável de controle para documentos comentados
                            rev_menor = False # Variável de controle para revisão menor
                            doc_status,doc_reason = 0,'Doc Comentado ou Rev_Menor'
                            status_listdoc = 4
                            
                            for arq in FILES: #Loop responsável por encontrar o arquivo na linha da planilha
                                ext_arq = arq.split(".")[-1]
                                ext = "." + ext_arq
                                arq_name = arq.replace(ext,"")
                                if not((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) and ((arq_name in str(lis_doc.cell(rowx=i,colx=self.num_column_name_file_1_gr).value)) or
                                       (arq_name in str(lis_doc.cell(rowx=i,colx=self.num_column_name_file_2_gr).value)) or ((arq_name in str(lis_doc.cell(rowx=i,colx=self.num_column_name_file_3_gr).value))) and
                                        not(".zip" in arq and (arq[2]=="-") and (len(arq) < 15))):
                                    arq_lin = str(arq) #Arquivo da linha em questão
                                    FILES.remove(arq_lin) #Para não pegar duas vezes o mesmo arquivo
                                elif ((".xls" in arq) and (arq[2]=="-") and (len(arq) < 15)) or (".zip" in arq and (arq[2]=="-") and (len(arq) < 15)):
                                    continue
                                else:
                                    arq_tx = arq_name #O arquivo não está na lista
                                    
                            if arq_lin: #Se o arquivo da linha não for vazio
                                #A disciplina é utilizado no método put dos metadados
                                disciplina = str(lis_doc.cell(rowx=i,colx=self.num_column_discipline_gr).value) # Pega direto da GR a disciplina em ingles
                                cod = lis_doc.cell(rowx=i,colx=self.num_column_name_file_3_gr).value #Recebe o código do cliente
                                err = 'OK' #Se não há erro, talkei

                                # Nova funcionalidade de palavra chave
                                if disciplina == "K - Equipment" or disciplina == "T - Tank, Tower, Vessel":
                                    keyword = self.p_chave(str(lis_doc.cell(rowx=i, colx=self.num_column_document_type_gr).value))
                                else:
                                    keyword = ""
                                
                                discip = list_doc_cons('disp',disciplina) #Encontra correspondência entre as colunas
                                if discip:
                                    disciplina = discip[0].disciplina_pt #Recebe a disciplina em PTBR
                                    aprov = discip[0].aprovador #Recebe o aprovador associado
                                else:
                                    err_disciplina = f'''Durante o cadastro do documento {cod} A Disciplina {displicina} não foi encontrada no banco,
                                                       cadastrando conforme recebido do cliente e aprovador vazio'''
                                    self.Relatorio_Erros_LD.append(err_disciplina)
                                    aprov = ''
                                    disciplina = displicina
                                    
                                fin_gr = str(lis_doc.cell(rowx=i, colx=self.num_column_purpose_gr).value)
                                #Traduzindo as finalidades, por meio de querry
                                find = list_doc_cons('fin',fin_gr) #Encontra correspondência entre as colunas
                                if find:                                    
                                    finalidade_final = find[0].a1 #Finalidade 
                                else:
                                    self.Relatorio_Erros_LD.append(f'A Disciplina {fin_gr} não foi encontrada n banco, cadastrando conforme recebido do cliente')
                                    finalidade_final = fin_gr
                                
                                percent = round(100*n_doc/n_arqs,2)
                                if self.__task:
                                    n_doc = self.update_progress(n_doc, f"Barra de Progresso: {percent}%, Quantidade de GRs Processadas: {gr_ok}/{qtd_gr}") #Atualiza a barra de progresso
                                
                                #Tratando as revisões com formatação errônea
                                rev_doc = str(lis_doc.cell(rowx=i,colx=self.num_colum_revision_gr).value)
                                #Comentário na revisão que indica se é ou não comentado
                                comentado = (("Com" in rev_doc) or ("com" in rev_doc) or ("COMM" in rev_doc) or
                                             ("Comm" in rev_doc) or ("*" in rev_doc) or ("CMM" in rev_doc))
                                self.rev_and = ("_CMM" in rev_doc or "_APP" in rev_doc or "_CE_H" in rev_doc or "CE_A" in rev_doc)# Revisao com comentário da Andritz
                                if ("_" in rev_doc) and not(comentado) and not(self.rev_and):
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
                                if lis_doc.cell(rowx=i,colx=self.num_column_status_gr).value == "Certified":
                                    finalidade_final = "Certificado"
                                finalidade_final = finalidade_final.strip()
                                #Condições adversas de código dos clientes.....
                                
                                hj = strftime("%d/%m/%Y")
                                prazo = str(date.today() + timedelta(days=7)).replace("-","/")+" 00:00:00"
                                pz = prazo[8:10]+prazo[4:8]+prazo[0:4]+prazo[10:]
                                titulo = lis_doc.cell(rowx=i,colx=self.num_column_title_local_language_gr).value.replace("&","%26") + " / " + lis_doc.cell(rowx=i,colx=self.num_column_title_ingles_gr).value.replace("&","%26")
                                
                                #Tratativas do código
                                try:
                                    if type(cod) != str or ".0" in str(cod)[-2:]:
                                        cod = str(int(cod)).strip(".0")
                                except:
                                    pass
                                
                                cod_gr = str(lis_doc.cell(rowx=self.num_row_gr_number,colx=self.num_column_gr_number).value) #Recebe o código da GR
                                dt_gr = lis_doc.cell_value(rowx=self.num_row_gr_date,colx=self.num_column_gr_date) #.value #Recebe a data da GR
                                
                                try: #Tenta as conversões da data
                                    dt_gr1 = datetime(*xlrd.xldate_as_tuple(dt_gr, book.datemode))
                                    date_gr = str(dt_gr1).strip(" 00:00:00").replace("-","/")
                                    data_gr = date_gr[8:10]+date_gr[4:8]+date_gr[0:4]
                                except: #Se não conseguiu é porque já está formatado, então só assume o mesmo valor
                                    data_gr = dt_gr
                                    
                                #Xoncertando o tag
                                tg = lis_doc.cell(rowx=i,colx=self.num_column_position_number_gr).value #Recebe o TAG do documento em questão
                                if tg == " " or tg == "":
                                    tg = ""
                                if not(";" in tg) and not(tg == " " or tg == ""):
                                    tg = tg.replace(" ",";")
                                if ";;" in tg:
                                    tg = tg.replace(";;","")
                                if " " in tg:
                                    tg = tg.replace(" ","")
                                    
                                tag = tg
                                n_cliente_1 = lis_doc.cell(rowx=i,colx=self.num_column_name_file_1_gr).value #Recebe o número do cliente 1 proveniente da lista da GR
                                
                                #Tratativas do código de cliente 1
                                try:
                                    if type(n_cliente_1) != str or ".0" in str(n_cliente_1):
                                        n_cliente_1 = str(int(n_cliente_1))
                                except:
                                    pass
                                
                                n_cliente_2 = lis_doc.cell(rowx=i,colx=self.num_column_name_file_2_gr).value #Recebe o número do cliente 2 proveniente da lista da GR
                                
                                #Tratativas do código de cliente 2
                                try:
                                    if type(n_cliente_2) != str or ".0" in str(n_cliente_2):
                                        n_cliente_2 = str(int(n_cliente_2))
                                except:
                                    pass
                                
                                autor = lis_doc.cell(rowx=i,colx=self.num_column_author_gr).value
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
                                
                                if self.rev_and: #Se a revisão veio da Andritz, rev do cliente 1 vira a que veio da GR
                                    rev_doc1 = str(lis_doc.cell(rowx=i,colx=self.num_colum_revision_gr).value).replace("%2B","")
                                
                                cons_cod = self.cons_nome(cod,rev_doc); cons_cl1 = self.cons_nome(n_cliente_1,rev_doc); cons_cl2 = self.cons_nome(n_cliente_2,rev_doc)
                                #A condição em cascata verifica se, simultâneamente, nenhum dos três nomes estão cadastrados
                                if (cons_cod == False):
                                    
                                    if (cons_cl1 == False):
                                        
                                        if (cons_cl2 == False):
                                            
                                            status_listdoc = 1 #Status de documento novo
                                            #Gerando o DataFrame de documentos novos com as informações da linha, uma linha por vez
                                            df1 = DataFrame(({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                              "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                              "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                              "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                              "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]}))
                                            ld1 = ld1.append(df1,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                            gera_novo = True #Controle para geração de lista de novos documentos
                                            novo_gerado = True #Controle se o documento da linha em questão é novo ou não
                                            comentado = False #Se for novo não é comentado
                                            
                                            campos_text = '{"Nome_Documento":"'+str(cod)+'","NomeAtividade":"Disponível para informação","Finalidade_do_documento":"'+str(finalidade_final)+'",'
                                            campos_text += '"Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(rev_doc1)+'","Numero_do_Cliente_2":"'+str(n_cliente_2)+'",'
                                            campos_text += '"Revisao_do_cliente_2":"'+str(rev_doc2)+'","Cadastrado_Por":"'+str(self.user_final)+'","GR_Cliente":"'+str(cod_gr)
                                            campos_text += '","Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Prazo_de_Retorno":"'+str(pz)+'","Data_Revisao":"'+str(hj)
                                            campos_text += '","StatusEXT":"","Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(titulo)+'","Entrega_realizada":"'
                                            campos_text += str(hj)+'","Status":"","Proprietario_do_documento":"'+str(autor)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'
                                            campos_text += str(self.num_os)+'","Aprovacao_do_Cliente_":"Não","Usuario_aprovador":"'+str(aprov)+'","AtividadeDestino":"Disponível para informação",'
                                            campos_text += '"PalavraChave":"'+str(keyword)+'"}'
                                            
                                            update_url = f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Usuario={self.user_final}&RevisaoDocumento={rev_doc}'
                                            update_url +='&Campos='+str(campos_text)
                                            req_pdate = post(update_url, auth=self.authen, headers = self.header)
                                            log_documentacao_request(update_url, 'POST', DEVEL)
                                            #Requisição que envia somente as TAGS
                                            campo_tag = '{"TAG":"'+str(tag)+'"}'
                                            tag_url = f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Campos={campo_tag}'
                                            req_tag = put(tag_url, auth = self.authen, headers = self.header)
                                            log_documentacao_request(tag_url, 'PUT', DEVEL)
                                            self.relatorio.append(f"Subida de Tag: {req_tag.status_code}")
                                            
                                            #Upload do arquivo, como atualização do ultimo post
                                            urlf =f'https://{self.main_url}/api/v2/files?NomeDocumento={cod}&TipoItem={self.tipo_item}'#&RevisaoDocumento={rev_doc}'

                                            if ospath.getsize(ospath.join(dir_doc,arq_lin)) < 10e7: #Se o tamanho do documento for menor que 10 elevado à sétima potência
                                                try:
                                                    up = {'file': open(dir_doc + "/" + arq_lin, 'rb')} #Informa arquivo para Upload
                                                    r = put(urlf,files=up,auth=self.authen)
                                                    log_documentacao_request(urlf, 'PUT', DEVEL)
                                                    if "3" in r.text or "404" in r.text or ". Path " in r.text:
                                                        str_erro_sim = f'''{self.bar}\nO arquivo ({arq_lin}) NOVO de código: {cod} Retornou no Update os dados: {r.text}\n
                                                                         Cod.req = {r.status_code}\nGR: {FILE.strip(".xlsx")}'''
                                                        self.Relatorio_Erros_LD.append(str_erro_sim)
                                                    else: #Se n deu erro, coloca codigo e disciplina na lista
                                                        if self.main_url == "greendocs.a1.ind.br":
                                                            data_doc = DataFrame(({"disciplina":[disciplina],"codigo":[cod],"revisao":[rev_doc],"titulo":[titulo],
                                                                                   "finalidade":[finalidade_final],"tag":[tag],"codigo_gr":[cod_gr],"datas_gr":[data_gr]}))
                                                            disc_doc = disc_doc.append(data_doc,ignore_index=True)
                                                    #Se chegou até aqui, pode apagar o arquivo que já subiu
                                                    remove(ospath.join(dir_doc,arq_lin)) #Move o arquivo para outra pasta para uso posterior
                                                    
                                                except Exception as ex:
                                                    fail_up += 1 #Acrescenta uma falha
                                                    self.Relatorio_Erros_LD.append(f"Não foi possível carregar o arquivo: {arq_lin} De cod = {cod}, Devido ao erro: {ex}")
                                            else:
                                                self.Relatorio_Erros_LD.append(f"Não foi possível carregar o arquivo: {arq_lin} De cod = {cod}, Porque o arquivo tem mais de 100Mbits")
                                            
                                            # Lança a disciplina individualmente
                                            disc_campo = '{"Disciplina":"'+str(disciplina)+'"}'
                                            url_disc =f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&RevisaoDocumento={rev_doc}&Campos={disc_campo}'
                                            put(url_disc, auth=self.authen) #Envia individualmente a disciplina
                                            log_documentacao_request(url_disc, 'PUT', DEVEL)
                                            #Libera o documento
                                            for i in [0,1]: #Faz duas vezes
                                                sleep(.3) #Espera 300ms antes de chamar de novo
                                                dispo = 'AtividadeDestino=Disponivel_para_informacao'
                                                url_lib =f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&{dispo}&RevisaoDocumento={rev_doc}'
                                                req_lib = put(url_lib, auth = self.authen)
                                                log_documentacao_request(url_lib, 'PUT', DEVEL)
                                                self.act = req_lib.json()['NomeAtividade']
                                                
                                            bar_nw = "\n--------------------novo---------------------\n"
                                            self.relatorio.append(f'{bar_nw}\nCódigo do Documento: {cod}\n\n{update_url}')
                                            self.relatorio.append(f'O status de update de {cod} da disciplina {disciplina} é {req_pdate.status_code},')
                                            self.relatorio.append(f'Subida de Tag: {req_tag.status_code} e Upload = {req_pdate.text} {bar_nw}')
                                            
                                            doc_status,doc_reason = r.status_code,r.reason
                                            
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
                                    comentado = False
                                
                                #Gera o dataframe principal com todos os casos
                                df = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                 "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                 "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                 "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                 "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                ld = ld.append(df,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                
                                cons_cod = self.cons_nome(cod,rev_doc) #Nova consulta com código novo
                                if not(novo_gerado) and ((cons_cod == "Letra" or "Commented" in rev_doc or finalidade_final == "Com Comentários") and comentado): 
                                    #Testes realizados para para verificar se foi comentado,"Letra" para verificar se foi comentado,como está ele só vê se ta cad
                                    df3 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                     "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                     "NOME DOC":[titulo], "CATEGORIA":[np.nan],
                                                     "DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                     "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                    ld3 = ld3.append(df3,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                    gera_letra = True
                                    comment = True
                                    self.relatorio.append(f"O código: {cod} apresenta revisão com letra e ainda por cima com finalidade 'Com Comentários'.")
                                    status_listdoc = 3 #Status de documento comentado
                                    err = 'OK'
                                    nw_id = new_document(rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',self.act,
                                                         rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err])
                                    list_doc_cad(nw_id,cod_gr,self.path_lds,data_gr,autor)
                                    move(ospath.join(dir_doc,arq_lin),ospath.join(self.path_lds,arq_lin)) #Move o arquivo para outra pasta para uso posterior
                                    continue
                                
                                if (cons_cod == "conex"): #Se a função retornar conex, significa que houve algum problema de conexão, então o ciclo é interrompido
                                    raise Exception("Aviso: O servidor do greendocs provavelmente está fora do ar, tente novamente mais tarde!")
                                    break

                                if cons_cod == "REV" and not(novo_gerado):
                                    df4 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                     "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                     "NOME DOC":[titulo], "CATEGORIA":[np.nan],"DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                     "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                    ld4 = ld4.append(df4,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                    gera_rev = True
                                    self.relatorio.append(f"\nO doc de cod = {cod} apresenta revisão menor ou igual no greendocs e será gerado em outra LD\n\n")
                                    rev_menor = True
                                    status_listdoc = 4 #Status de documento de revisão menor
                                    err = 'OK'
                                    if self.__task:
                                        print([rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',self.act,
                                                             rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err]])
                                        nw_id = new_document(rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',self.act,
                                                             rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err])
                                        print([nw_id,cod_gr,self.path_lds,data_gr,autor])
                                        list_doc_cad(nw_id,cod_gr,self.path_lds,data_gr,autor)
                                    move(ospath.join(dir_doc,arq_lin),(ospath.join(ospath.dirname(self.path_lds),arq_lin))) #Move o arquivo para outra pasta para uso posterior
                                    continue #Vai ao próximo item do for e não realiza upload
                                
                                if ((cadastrado == True) and not(novo_gerado) and not(comment) and not(rev_menor)): #Documentos já cadastrados com revisão maior

                                    gera_cad = True
                                    prazo = str(date.today() + timedelta(days=7)).replace("-","/")+" 00:00:00"
                                    pz = prazo[8:10]+prazo[4:8]+prazo[0:4]+prazo[10:]
                                    campos_text = '{"Nome_Documento":"'+str(cod)+'","NomeAtividade":"Disponível para informação","Finalidade_do_documento":"'+str(finalidade_final)
                                    campos_text += '","Numero_do_cliente":"'+str(n_cliente_1)+'","Revisao_do_cliente":"'+str(rev_doc1)+'","Numero_do_Cliente_2":"'+str(n_cliente_2)
                                    campos_text += '","Revisao_do_cliente_2":"'+str(rev_doc2)+'","Cadastrado_Por":"'+str(self.user_final)+'","GR_Cliente":"'+str(cod_gr)
                                    campos_text += '","Data_GRC":"'+str(data_gr)+'","Cliente_Doc_Externo":"ANDRITZ","Prazo_de_Retorno":"'+str(pz)+'","Data_Revisao":"'+str(hj)
                                    campos_text += '","StatusEXT":"","Disciplina":"'+str(disciplina)+'","Titulo_do_Documento_Externo":"'+str(titulo)+'","Entrega_realizada":"'
                                    campos_text += str(hj)+'","Status":"","Proprietario_do_documento":"'+str(autor)+'","Codigo_do_Documento":"'+str(cod)+'","Numero_da_OS":"'
                                    campos_text += str(self.num_os)+'","Aprovacao_do_Cliente_":"Não","Usuario_aprovador":"'+str(aprov)+'","AtividadeDestino":"Disponível para'
                                    campos_text += 'informação","PalavraChave":"'+str(keyword)+'"}'
                                    update_url = f'''https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Usuario={self.user_final}
                                                     &Campos={campos_text}&RevisaoDocumento={rev_doc}'''
                                    self.relatorio.append(f"Campos da URL de Upload: {update_url}")
                                    nao_disp = "\nE não apresentou nome disponível, contudo foi cadastrada para análise em LD_TODOS e ld_cad. GR: "
                                    
                                    if cons_cod == "OS ERRADA": # Se o item estiver na OS errada, cria novo com método POST
                                        #verifica se o cliente 1 está vazio e associa ao cod se n estiver
                                        if n_cliente_1: # Só verifica cons_name se exister cliente 1
                                            if not(cons_cl1): # Se não estiver cadastrado
                                                new_gr_url = update_url.replace(cod,n_cliente_1)
                                                new_gr_url = new_gr_url.replace('Numero_do_cliente":"'+str(n_cliente_1)+'",','Numero_do_cliente":"'+str(cod)+'",')
                                                req_pdate = post(new_gr_url, auth=self.authen, headers = self.header)
                                                log_documentacao_request(new_gr_url, 'POST', DEVEL)
                                                # Atualiza o código
                                                cod = n_cliente_1
                                            else: # Tenta com o cliente 2 se existir
                                                if n_cliente_2: # Tenta com o cliente 2 se cliente 1 for vazio
                                                    if not(cons_cl2): # Se não estiver cadastrado
                                                        new_gr_url = update_url.replace(cod,n_cliente_2)
                                                        new_gr_url = new_gr_url.replace('Numero_do_cliente":"'+str(n_cliente_2)+'",','Numero_do_cliente":"'+str(cod)+'",')
                                                        req_pdate = post(new_gr_url, auth=self.authen, headers = self.header)
                                                        log_documentacao_request(new_gr_url, 'POST', DEVEL)
                                                        cod = n_cliente_2 # Atualiza o código
                                                    else: #Se os dois forem vazios, gera log de erro
                                                        err_void = f'O arquivo {arq_lin} de código: {cod} Não está cadastrada na OS: {self.num_os} {nao_disp} {FILE.strip(".xlsx")}'
                                                        self.Relatorio_Erros_LD.append(err_void)
                                                        fail_up += 1
                                                        err = 'OS'
                                                        try:
                                                            self.act = req_lib.json()['NomeAtividade']
                                                        except:
                                                            dispo = 'AtividadeDestino=Disponivel_para_informacao'
                                                            url_lib = f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&{dispo}&RevisaoDocumento={rev_doc}'
                                                            req_lib = put(url_lib, auth=self.authen)
                                                            log_documentacao_request(url_lib, 'PUT', DEVEL)
                                                            self.act = req_lib.json()['NomeAtividade']
                                                        print([rep_id, arq_lin.split('.')[-1], cod, arq_lin, self.num_os,status_listdoc, doc_reason, disciplina, '-', self.act,
                                                             rev_doc, timezone.localtime(timezone.now()) - tdi,self.dict_err[err]])
                                                        nw_id = new_document(rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',
                                                                                     self.act,rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err])

                                                        print([nw_id, cod_gr, self.path_lds, data_gr, autor])
                                                        list_doc_cad(nw_id,cod_gr,self.path_lds,data_gr,autor)
                                                        continue #Pula ao próximo arquivo sem fazer upload
                                                else:
                                                    err_void = f'O arquivo {arq_lin} de código: {cod} Não está cadastrada na OS: {self.num_os} {nao_disp} {FILE.strip(".xlsx")}, Esse arquivo já está em outra OS'
                                                    self.Relatorio_Erros_LD.append(err_void)
                                                    continue
                                        elif n_cliente_2: # Tenta com o cliente 2 se cliente 1 for vazio
                                            if not(cons_cl2): # Se não estiver cadastrado
                                                new_gr_url = update_url.replace(cod,n_cliente_2)
                                                new_gr_url = new_gr_url.replace('Numero_do_cliente":"'+str(n_cliente_2)+'",','Numero_do_cliente":"'+str(cod)+'",')
                                                req_pdate = post(new_gr_url, auth=self.authen, headers = self.header)
                                                log_documentacao_request(new_gr_url, 'POST', DEVEL)
                                                #Requisição que envia somente as TAGS
                                                campo_tag = '{"TAG":"'+str(tag)+'"}'
                                                tag_url = f'https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Campos={campo_tag}'
                                                req_tag = put(tag_url, auth=self.authen, headers=self.header)
                                                log_documentacao_request(tag_url, 'PUT', DEVEL)
                                                self.relatorio.append(f"Subida de Tag: {req_tag.status_code}")
                                                
                                                cod = n_cliente_2 # Atualiza o código
                                        else: #Se os dois forem vazios, gera log de erro
                                            self.Relatorio_Erros_LD.append(f'O arquivo {arq_lin} de código: {cod} Não está cadastrada na OS: {self.num_os} {nao_disp} {FILE.strip(".xlsx")}')
                                            fail_up += 1
                                            err = 'arq'
                                            nw_id = new_document(rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',
                                                                 self.act,rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err])
                                            print([rep_id, arq_lin.split('.')[-1], cod, arq_lin, self.num_os,status_listdoc, doc_reason, disciplina, '-', self.act,
                                                   rev_doc, timezone.localtime(timezone.now()) - tdi,self.dict_err[err]])
                                            print([nw_id, cod_gr, self.path_lds, data_gr, autor])
                                            list_doc_cad(nw_id,cod_gr,self.path_lds,data_gr,autor)
                                            continue #Pula ao próximo arquivo sem fazer upload
                                    else: # Atualiza com metodo put
                                        #Update dos campos do arquivo
                                        rev_url = f'''https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Usuario=
                                                     {self.user_final}&GerarRevisao=SIM&RevisaoDocumento={rev_doc}&AtividadeDestino=Upload_Responsavel'''
                                        put(rev_url, auth=self.authen) # Subindo revisão
                                        log_documentacao_request(rev_url, 'PUT', DEVEL)
                                        req_pdate = put(update_url, auth = self.authen, headers = self.header) #Update das informações do cadastro provenientes da GR
                                        log_documentacao_request(update_url, 'PUT', DEVEL)
                                    #Upload do arquivo
                                    urlf = f'https://{self.main_url}/api/v2/files?NomeDocumento={cod}&Usuario={self.user_final}&TipoItem={self.tipo_item}'#&RevisaoDocumento={rev_doc}'
                                    if ospath.getsize(ospath.join(dir_doc,arq_lin)) < 10e7: #Se o tamanho do documento for menor que 10 elevado à sétima potência
                                        try:
                                            up = {'file': open(ospath.join(dir_doc,arq_lin), 'rb')} #Informa arquivo para Upload
                                            r = put(urlf,files=up,auth = self.authen)
                                            log_documentacao_request(urlf, 'PUT', DEVEL)
                                        except Exception as ex:
                                            self.Relatorio_Erros_LD.append(f"Não foi possível carregar o arquivo: {arq_lin} De cod = {cod}\nDevido ao erro: {ex}\nGR: {FILE.strip('.xlsx')}")
                                        #next #Pula ao próximo arquivo sem fazer upload
                                    else:
                                        motivo = "Porque ele excede o limite de 100Mb, favor subir manualmente."
                                        self.Relatorio_Erros_LD.append(f"Não foi possível carregar o arquivo: {arq_lin} De cod = {cod}\n{motivo}")
                                        maior_100 = True
                                        err = 'Size'
                                        r = req_pdate

                                    # Lança a disciplina individualmente
                                    disc_campo = '{"Disciplina":"'+str(disciplina)+'"}'
                                    url_disc = f'''https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Usuario={self.user_final}
                                                   &RevisaoDocumento={rev_doc}&Campos={disc_campo}'''
                                    req_up = put(url_disc, auth=self.authen) #Envia individualmente a disciplina
                                    log_documentacao_request(url_disc, 'PUT', DEVEL)
                                    #Libera o documento se for o contrário da erro cod 3
                                    url_lib = f'''https://{self.main_url}/api/v2/items?NomeDocumento={cod}&TipoItem={self.tipo_item}&Usuario={self.user_final}
                                                &AtividadeDestino=Disponivel_para_informacao&RevisaoDocumento={rev_doc}'''
                                    req_lib = put(url_lib, auth=self.authen)
                                    log_documentacao_request(url_lib, 'PUT', DEVEL)
                                    bar_cad = "\n------------------------------------------CADASTRADO------------------------------------------\n"
                                    self.act = req_lib.json()['NomeAtividade']
                                    
                                    if not(maior_100):
                                        if (r.status_code!=200 or r.reason != "OK" or not("0" in str(r.text)) or "<head>" in req_pdate.text): #Se der erro de upload ele vai para o TXT
                                            arq_blank = f"O arquivo ({arq_lin}) de cod: {cod} Apresentou no Upload: \n\n{r.text}\n\n Cod.req = {r.status_code}\nGR: {FILE.strip('.xlsx')}"
                                            self.Relatorio_Erros_LD.append(arq_blank)
                                            err = 'Size'
                                            nw_id = new_document(rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',
                                                                 self.act,rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err])
                                            print([rep_id, arq_lin.split('.')[-1], cod, arq_lin, self.num_os,status_listdoc, doc_reason, disciplina, '-', self.act,
                                                   rev_doc, timezone.localtime(timezone.now()) - tdi,self.dict_err[err]])
                                            print([nw_id, cod_gr, self.path_lds, data_gr, autor])
                                            list_doc_cad(nw_id,cod_gr,self.path_lds,data_gr,autor)
                                            continue #Pula ao próximo arquivo sem fazer upload
                                        else: #Se n deu erro, coloca codigo e disciplina na lista
                                            if self.main_url == "greendocs.a1.ind.br": # se estiver na produção
                                                data_doc = DataFrame(({"disciplina":[disciplina],"codigo":[cod],"revisao":[rev_doc],"titulo":[titulo],"finalidade":[finalidade_final],
                                                                       "tag":[tag],"codigo_gr":[cod_gr],"datas_gr":[data_gr]}))
                                                disc_doc = disc_doc.append(data_doc, ignore_index=True)
                                    else:
                                        data_doc = DataFrame(({"disciplina":[disciplina],"codigo":[cod],"revisao":[rev_doc],"titulo":[titulo],"finalidade":[finalidade_final],
                                                               "tag":[tag],"codigo_gr":[cod_gr],"datas_gr":[data_gr]}))
                                        disc_doc = disc_doc.append(data_doc, ignore_index=True)
                                    
                                    self.relatorio.append(f'{bar_cad}\nCódigo do Documento: {cod}\n\n{update_url}\n\nO status de update de {cod} da disciplina {disciplina}')
                                    self.relatorio.append(f'é {req_pdate.status_code}.\nARQUIVO: {dir_doc} / {arq_lin}\n\nTexto Upload: {r.text}\n\n"Texto do Update: {req_up.text},')
                                    self.relatorio.append(f'\nStatus do Upload do arquivo: {r.status_code} e do Upadte = {req_pdate.text}\nStatus: {req_pdate.status_code}\n')
                                    self.relatorio.append(f'Status liberação: {req_lib.text}\n{req_lib.status_code}{bar_cad}\n')
                                    
                                    doc_status,doc_reason = r.status_code,r.reason
                                    status_listdoc = 2 #Status de documento cadastrado
                                    
                                    #Gerando o DataFrame com as informações da linha, uma linha por vez
                                    df2 = DataFrame({"CÓDIGO":[cod],"REV_DOC":[rev_doc],"NÚMERO CLIENTE 1":[n_cliente_1],
                                                     "REV CLIENTE 1":[rev_doc1],"NÚMERO CLIENTE 2":[n_cliente_2], "REV CLIENTE 2":[rev_doc2],
                                                     "NOME DOC":[titulo], "CATEGORIA":[np.nan],"DESC. CATEGORIA":[np.nan],"DATA_GR":[data_gr],"CÓDIGO GR":[cod_gr], 
                                                     "FINALIDADE DOC":[finalidade_final],"TAG":[tag], "Entrega prevista":[np.nan],"Pendências":[np.nan]})
                                    ld2 = ld2.append(df2,ignore_index=True) #Carrega a lista de documentos com as informações do dataframe
                                if self.__task:
                                    nw_id = new_document(rep_id,arq_lin.split('.')[-1],cod,arq_lin,self.num_os,status_listdoc,doc_reason,disciplina,'-',
                                                         self.act,rev_doc,timezone.localtime(timezone.now())-tdi,self.dict_err[err])
                                    print([rep_id, arq_lin.split('.')[-1], cod, arq_lin, self.num_os, status_listdoc,doc_reason, disciplina, '-', self.act,
                                           rev_doc, timezone.localtime(timezone.now()) - tdi, self.dict_err[err]])
                                    print([nw_id, cod_gr, self.path_lds, data_gr, autor])
                                    list_doc_cad(nw_id,cod_gr,self.path_lds,data_gr,autor)
                            else: #Se o propragama não encontrar correspondência, a linha é pulada para o próximo arquivo
                                self.Relatorio_Erros_LD.append(f"Não houve correspondência do arquivo ({arq_tx}) na GR = {FILE.strip('.xlsx')}")

                    try:
                        tf = datetime.now() #Reeinicia a variável tf do tempo final da GR
                        dt = tf - ti #Recalcula o tempo que levou para fazer a GR
                        mi = int(dt.total_seconds()) #Calcula os minutos
                        if int(mi/60)>0: #Se deu pelo menos 1 minuto
                            minu = f"{int(mi/60)} Minutos e "
                        else: #Senão, deixa só os segundos
                            minu = ""
                        self.relatorio_tempo.append(f"\nA GR: {cod_gr} levou {minu}{int(mi%60)} segundos para ser cadastrada\n") #Escreve essa frase no arquivo selecionado

                    except Exception as ex:
                        self.Relatorio_Erros_LD.append(f"Deu erro no cadastro do arquivo {cod_gr} de tempo: {ex}")
                    
                    gr_ok +=1 #Incrementa em 1 o número de GRs processadas
            
            self.total = 1 #
            try: #Tenta salvar
                p = 0
                if gera_novo == True: 
                    ld1.drop_duplicates() #Limpa as duplicatas na lista em questão
                    ld1.to_excel(f'{self.path_rep}/Lista_Doc_Novos_{self.ld_name}.xlsx', sheet_name='LD', index=False) # Salva o 
                    ld_gerada = True
                    p += 1
                if gera_cad == True:
                    ld2.drop_duplicates() #Limpa as duplicatas na lista em questão
                    ld2.to_excel(self.path_rep+f"/Lista_Doc_Cadastrados_{self.ld_name}.xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    ld_gerada = True
                    p += 1
                if gera_letra == True:
                    ld3.drop_duplicates() #Limpa as duplicatas na lista em questão
                    ld3.to_excel(self.path_rep+f"/Lista_Doc_COMENTADOS_{self.ld_name}.xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    ld_gerada = True
                    p += 1
                if gera_rev == True:
                    ld4.drop_duplicates() #Limpa as duplicatas na lista em questão
                    ld4.to_excel(self.path_rep+f"/Lista_Doc_REV_MENOR_{self.ld_name}.xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    ld_gerada = True
                    p += 1
                
                if p > 0:  # Se pelo menos duas listas foram geradas, deve ser gerada uma lista auxiliar com TODOS
                    ld.to_excel(self.path_rep+f"/Lista_Doc_Todos_{self.ld_name}.xlsx", sheet_name='LD', index=False) # Salva o Arquivo
                    ld_gerada = True
            except Exception as Exx: #Se não conseguir, dá uma sugestão ao usuário
                self.relatorio.append(f"Aviso: Não foi possível salvar o documento na pasta selecionada! Devido ao erro: {Exx}")
                ld_gerada = False
                if self.__task:
                    self.update_progress(1, "O envio de emails falhou!")
            if ld_gerada: 
                #Verifica pendência:
                try: #Tenta verificar as pendências da lista de todos
                    ld_todas_xlrd = xlrd.open_workbook(self.path_rep+f"/Lista_Doc_Todos_{self.ld_name}.xlsx") #abre a workbook que contém o arquivo
                    ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                    self.ver_pend(ld_todas_xlrd,dir_doc)
                except: #Se não conseguir,
                    try: #Tenta verificar na lista dos cadastrados
                        ld_todas_xlrd = xlrd.open_workbook(self.path_rep+f"/Lista_Doc_Cadastrados_{self.ld_name}.xlsx") #abre a workbook que contém o arquivo
                        ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                        self.ver_pend(ld_todas_xlrd,dir_doc) 
                    except: #Em caso de falha o ufalta de arquivo
                        try: #Tenta verificar na lista dos novos
                            ld_todas_xlrd = xlrd.open_workbook(self.path_rep+f"/Lista_Doc_Novos_{self.ld_name}.xlsx") #abre a workbook que contém o arquivo
                            ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                            self.ver_pend(ld_todas_xlrd,dir_doc)
                        except: #Se não conseguiu por qualquer razão,
                            try: #Verifica na dos comentados
                                ld_todas_xlrd = xlrd.open_workbook(self.path_rep+f"/Lista_Doc_COMENTADOS_{self.ld_name}.xlsx") #abre a workbook que contém o arquivo
                                ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                                self.ver_pend(ld_todas_xlrd,dir_doc) 
                            except: #Já sabe
                                try: #Sim,
                                    ld_todas_xlrd = xlrd.open_workbook(self.path_rep+f"/Lista_Doc_REV_MENOR_{self.ld_name}.xlsx") #abre a workbook que contém o arquivo
                                    ld_todas_xlrd = ld_todas_xlrd.sheet_by_index(0)
                                    self.ver_pend(ld_todas_xlrd,dir_doc)
                                except: #Se nada deu certo, então avisa o usuário para ele dizer 'SIM'
                                    self.relatorio.append("Aviso","Não foi possível verificar as pendências!")

                if disc_doc.size > 0: #Se o dataframe não estiver vazio, dispara e-mail
                    try: #Tenta enviar e-mail
                        if self.__task:
                            self.update_progress(1, "Enviando e-mails") #Atualiza a barra de progresso
                        self.envia_email(disc_doc)
                    except Exception as ex: #Caso falhe, informa por 5 segundos o usuário e acrescenta na lista de erros
                        if self.__task:
                            self.update_progress(1, f"Erro ao Enviar e-mails {ex}") #Atualiza a barra de progresso
                        print(f"Erro ao Enviar e-mails {ex}")
                        self.relatorio.append(f"O ERRO AO ENVIAR E-MAILS FOI: {ex}")
                #Informa o usuário
                if self.__task:
                    self.update_progress(1, "Processo finalizado! Para béns!") #Atualiza a barra de progresso
                self.relatorio.append("A lista de documentos foi gerada com Sucesso na pasta: " + dir_doc)
            else:
                self.relatorio.append("Nenhuma das LD´s foram geradas")
            
        if len(self.Relatorio_Erros_LD) > 0:  # Se a lista de documentos cagados for maior que zero, então:
            # Salva na mesma pasta um TXt com os arquivos que não estão constando na LD
            self.salva_txt(self.path_rep, self.Relatorio_Erros_LD, "Relatorio_Erros_LD")
        if len(self.relatorio) > 0:  # Se a lista de relatório geral estiver populada
            self.salva_txt(self.path_rep, self.relatorio, "Relatorio_Geral")
        if len(self.relatorio_verify) > 0:  # Se essa lista registrou mais de 0 pendências
            self.salva_txt(self.path_rep, self.relatorio_verify, "Relatorio_Pendencias")
        if len(self.relatorio_tempo) > 0:  # Se o tempo de registro foi corretamente resgistrado
            self.salva_txt(self.path_rep, self.relatorio_tempo, "Relatorio_Tempo")

        try:  # Tenta enviar os relatórios por email
            self.mail_reports(self.path_rep)
        except Exception as Ex:
            print(f'A exceção ao enviar os dados foi: {Ex}')
            
        sucess = "Todas as LDs foram cadastradas com sucesso! Os documentos que apresentam exceções serão nas suas LDs"
        print([rep_id, True, len(self.Relatorio_Erros_LD)-1,fail_up])
        if self.__task:
            update_report(rep_id, True, len(self.Relatorio_Erros_LD) - 1, fail_up)
            self.update_progress(1, sucess)  # Atualiza a barra de progresso
        
    def salva_txt(self, dir_f, relatorio, nome_arq):
        """
        Essa função salva em um TXT um vetor com os documentos que não constam nas LDs mas não estão nas pastas
        @input dir_f: (str)
            Caminho do arquivo que será salvo em txt como relatório
        @input relatorio: (DataFrame)
            DataFrame que contém o relatório em questão
        @input nome_arq: (str)
            Nome do relatóri oem questão
        """
        txt = open(ospath.join(dir_f, f'{nome_arq}_{self.ld_name}.txt'),"w",encoding="utf-8")
        txt.write(f'\nRelatório {nome_arq} gerado por {self.user_final}, em {datetime.now()}:\n{self.bar}')
        for line in relatorio:
            txt.write(f'\n{line}\n')
        txt.close()


@shared_task(bind=True, base=A1FerListDoc, name='a1_fer_list_doc.gera_LD')
def task_gera_ld(self, *args, **kwargs):
    return self.gera_ld()


@shared_task(bind=True, base=A1FerListDoc, name='a1_fer_list_docs.upload_lds')
def task_upload_lds(self, *args, **kwargs):
    return self.upload_lds()


@shared_task(bind=True, name='documentacao.a1ferramentas_a1listdoc.week_report')
def week_report(self):
    """
    Cria relatórios semanais de quantos documentos chegaram e
    """
    tipo_item = "30029"  # Tipo item dos isométricos de projeto
    num_os = "2121"  # Os selecionada para os isométricos que se desejam obter
    campos = f'"Numero_da_OS":"{num_os}"'  # Campos dos isométricos por os
    url = "https://greendocs.a1.ind.br/api/v2/items?projeto=30020&idTipoItem=" + tipo_item + "&camposPesquisa={" + campos + "}&retornaMetadados=1"
    gr_auth = f'login: {grendocs_user}\nsenha: {grendocs_password}'
    authen = HTTPBasicAuth(str(gr_auth.split("\n")[0].split(":")[1].strip()),str(gr_auth.split("\n")[1].split(":")[1].strip()))
    r = get(url, auth=authen)  # Recebe todos os documentos
    tz = tmz('America/Sao_Paulo')  # Declara a timezone
    date_f = (datetime.strftime(datetime.now(), "%Y-%m-%d")).split('-')  # A data final de consulta é hoje
    final = datetime(int(date_f[0]), int(date_f[1]), int(date_f[2]), tzinfo=tz)
    date_i = (datetime.strftime(final - timedelta(days=7), "%Y-%m-%d")).split('-')  # A data inicial é uma semana atrás
    date_range = [datetime(int(date_i[0]), int(date_i[1]), int(date_i[2]), tzinfo=tz), final]  # Intervalo entre as datas de início e fim
    codigos = cons_week_err('A1_List_Doc',date_range);cod = ''  # Realiza consulta à TB documents
    subject = f'Relatório semanal das falhas do ListDoc de {"/".join(date_i[::-1])} à {"/".join(date_f[::-1])}'
    solu = 0  # Variável de controle, o documento não foi cadastrado até que se prove que ele está cadastrado
    bar = '\n--------------------------------------------------------------------------------------\n'; mess = ''

    for cod in codigos:  # Para cada um dos códigos encontrados
        mess = ''; ctrl = 0
        for doc in r.json():  # Para cada documento obtido no Json (leva .7 segundos/código)
            if doc['Nome_Documento'] == cod.document_name:  # Se achou o código no Json
                disp = (doc['NomeAtividade'] == cod.document_act)  # Condição 1: Mesma atividade
                rev = (doc['NumeroRevisao'] == cod.document_rev)  # Condição 2: Mesma revisão nos documentos
                disc = (doc['Disciplina'] == cod.document_disciplina)  # Condição 3, mesma disciplina
                if not(disp) or not(rev) or not(disc):  # Tem algum problema
                    mess = f'\n{bar}\nO documento de código {cod} apresentou:\n'  # Mensagem sobre o erro em questão
                    if not(disp):
                        mess += f'\n- Atividade ("{doc["NomeAtividade"]}") diferente da cadastrada: {cod.document_act}\n'
                    if not(rev):
                        mess += f'\n- Revisão ("{doc["NumeroRevisao"]}") diferente da cadastrada: {cod.document_rev}\n'
                    if not(disc):
                        mess += f'\n- Disciplina ("{doc["Disciplina"]}") diferente da cadastrada: {cod.document_disciplina}\n'
                else:
                    solu += 1
                ctrl = 1  # Vai ao próximo código, não permitindo que haja falso positivo de código não cadastrado
            if ctrl == 1:  # Se achou o código no json, interrompe o loop e vai ao próximo
                break
            elif not(ctrl) and doc == r.json()[-1]:  # Se a var de controle for 0 e o documento for o último no json
                mess = f'O Documento {cod} não foi efetivamente cadastrado, favor verificar no greendocs'
        if mess and ctrl == 1:
            continue  # Vai para o próximo após acrescentar mensagem

    if not mess:
        if len(codigos) > 0 and solu == len(codigos):
            mess += f'Parabéns! Das {len(codigos)} falhas encontradas, {solu} (todas) foram solucionadas'
        else:
            mess += 'Parabéns! Não houve erro essa semana!'
    elif mess and len(codigos) > solu:
        mess += f'Das {len(codigos)} falhas encontradas, apenas {solu} foram solucionadas'
    mess += f"\n{bar}\n\nE-mail automático enviado pela ferramenta A1_{versao}"

    env_mail(['documentos@a1.ind.br', 'marcelo.filho@a1.ind.br'], subject, mess, versao=versao)
