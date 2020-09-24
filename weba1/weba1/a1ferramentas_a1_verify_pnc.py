# -*- coding: utf-8 -*-
"""
Created on Tue Sep 22 09:29:07 2020

Rotina que roda às 23h59 todos os dias para verificar os PNC (Projetistas Não-Conformes)

@author: marcelo.filho
"""

import mariadb
from os import listdir
from datetime import datetime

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

def gera_df():
    path = "Q:/PRJ/SEA/HISTORY_LOG/"
    logs = listdir(path) #Carrega a lista de logs no diretório
    logs.remove("Total.csv")
    ti = datetime.now()
    for log in logs: #Para cada arquivo de log na pasta
        user = log
        data_log = open(path+log,"r")
        
        try:
            linhas = data_log.readlines()
            data_log.close()
            dados = [] #Lista com todos os dados já separados por ;
            for linha in linhas: #Trata as linhas corrompidas com ï»¿ e cria os dados
                if "ï»¿" in linha: #Remove o lixo de memória
                    linha = linha.replace("ï»¿","")#Troca lixo por nada
                
                linha = linha.replace("\n","")
                ln = linha.split(";") #Cria linha com os dados gerais
                dados.append(ln) #Acrescenta a linha obtida na lista de dados
            
            info = dados
            all_days = [dia[1] for dia in dados] #Lista com todos os dias, incluindo repetidos
            days = list(dict.fromkeys(all_days)) #Lista dos dias excluindo repetidos
            
            for day in days:
                
                batidas = [] #Cria lista de todas as batidas do dia
                for inf in info:
                    if day == inf[1]: #Se a data for igual o dia em questão
                        batidas.append(inf) #Insere a informação na batida
                        
                primeira_entrada = batidas[0] #Encontra a primeira entrada do dia
                if primeira_entrada[3] != "Entrada": #Se o primeiro não for uma entrada
                    for batida in batidas:
                        if batida[3] == "Entrada": #Se o primeiro não for uma entrada
                            entrada = batidas[batidas.index(batida)][2]
                            break
                else:
                    entrada = primeira_entrada[2]
                
                data = str(datetime.strptime(day, '%d %b %Y')).replace(" 00:00:00","").replace("-","/")
                ultima_saida = batidas[-1] #Encontra a ultima saida do dia
                if ultima_saida[3] != "Saida": #Se o primeiro não for uma entrada
                    for batida in batidas:
                        if batida[3] == "Saida": #Se o primeiro não for uma entrada
                            saida = batidas[batidas.index(batida)][2]
                            break
                else:
                    saida = ultima_saida[2]
            
                dt = datetime.strptime(saida, '%H:%M')-datetime.strptime(entrada, '%H:%M')
                hora = str(int(dt.seconds/3600))
                minu = str(round(60*(dt.seconds/3600-int(dt.seconds/3600))))
                if int(entrada[0:2]) < 12 and int(saida[0:2]) > 13: #Antes do meio dia - almoço
                    hora = str(int(hora) - 1) #Desconta 1h de almoço
                
                if int(minu) < 10:
                    minutos = "0" + minu
                else:
                    minutos = minu
                h_dia = hora+":"+minutos
            
                # Computa status
                if int(hora)+int(minutos)/60 < 8: #Trabalhou menos que 8h
                    status = "trabalhou menos de 8h no PDMS."
                elif int(hora)+int(minutos)/60 > 18 or batidas[-1] == "Entrada": #Não saiu
                    status = "não saiu do PDMS."
                else:
                    status = "trabalhou dentro do contrato."
                
                #print(f"""usuário = {user} , data = {data} , Entrou: {entrada},Saiu: {saida},Tempo Total: {h_dia}
                #      Status = {status}""")
                
                df = [user,data,entrada,saida,h_dia,status] #Quadro de dados para inserção no banco
                
                #Consulta o db para ver se não está cadastrado
                cadastrar = True
                cur.execute(f"""SELECT tb_pdms_users_user,tb_pdms_users_data,tb_pdms_users_status FROM 
                            tb_pdms_users WHERE tb_pdms_users_user = '{user}'""")
                cad = cur.fetchall()
                if cad: #Se o cursor não veio vazio
                    for c in cad: #Encontra a data especificada
                        if c[1].strftime("%Y/%m/%d") == data: #Se a data do cadastro for igual a data do dia
                            cadastrar = False
                
                if cadastrar: #Se o cursor voltou vazio, cadastra, senão próximo!
                    cur.execute("""INSERT INTO tb_pdms_users (tb_pdms_users_user,tb_pdms_users_data,
                                tb_pdms_users_entrada,tb_pdms_users_saida,tb_pdms_users_horas,
                                tb_pdms_users_status) VALUES (?,?,?,?,?,?)""",df)
        except:
            pass
        
    toc = datetime.now() - ti
    print(toc)

def t_h_mes(): #Soma as horas trabalhadas no mês pelo usuário, roda todo dia 16
    
    path = "Q:/PRJ/SEA/HISTORY_LOG/"
    logs = listdir(path) #Carrega a lista de logs no diretório
    logs.remove("Total.csv")
    
    for nome in logs:    
        cur.execute(f"SELECT * FROM tb_pdms_users WHERE tb_pdms_users_user = '{nome}'")
        dados = cur.fetchall() #Resgata todos os registros com o nome do usuário
        
        meses = [] #Lista de meses registrados
        for dado in dados:
            mes = str(dado[2].month)+"/"+str(dado[2].year)#Pega o mês
            if not(mes in meses): #Se o nome ainda não estiver no mês
                meses.append(mes)
        
        for mes in meses: #Calcula as horas daquele mes
            h_mes = 0 #Variável para soma de horas mensais, zera a cada mês computado
        
            #Verifica se o mês já fechou
            cur.execute(f"SELECT tb_verify_h_mes_mes FROM tb_verify_h_mes WHERE tb_verify_h_mes_user = '{nome}'")
            all_meses_user = cur.fetchall() #Registro com todos os meses
            
            if not(mes in all_meses_user) and not(int(mes.split("/")[0]) >= datetime.now().month): #Se não voltou vazio
            
                for dado in dados:
                    mes_cad = str(dado[2].month)+"/"+str(dado[2].year)#Pega o mês cadastrado
                    if mes == mes_cad: #Se o mês cadastrado no dado for igual ao mês do for, calcula as horas do mês
                        #Calcula horas daquele dia a soma as demais h do mês
                        h_mes += dado[3].hour + dado[3].minute/60
                        print(h_mes)
                    
                total = str(int(h_mes)) + ":" + str(int(60*(h_mes - int(h_mes))+.5)) 
                
                    