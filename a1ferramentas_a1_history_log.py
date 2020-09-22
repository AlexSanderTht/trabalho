# -*- coding: utf-8 -*-
"""
Created on Tue Sep 22 09:29:07 2020

@author: marcelo.filho
"""

import mariadb
from os import listdir
from datetime import datetime

def gera_df():
    path = "Q:/PRJ/SEA/HISTORY_LOG/"
    logs = listdir(path) #Carrega a lista de logs no diretório
    
    for log in logs: #Para cada arquivo de log na pasta
        data_log = open(path+log,"r") #Abre o arquivo de texto com os dados do usuário
        linhas = data_log.readlines()
        
        for linha in linhas:
            if "ï»¿" in linha: #Remove o lixo de memória
                linha = linha.replace("ï»¿","") #Troca lixo por nada
            
                
try:
    conn = mariadb.connect(
        user="a1verify",#"root",#
        password="a1verifypw#", #"lembrei",##Melhor senha, essa é braba
        host="maria.a1.ind.br", #"localhost",#
        port=3306,
        database="db_a1verify")
    cur = conn.cursor() #Criando cursor
    #Se conseguiu conectar
except mariadb.Error as e:
    onde = f"todas as informações serão registradas em um arquivo txt. Com erro: {e}"
