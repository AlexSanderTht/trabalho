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

def form_h(h):
    return ar(h.split(':')[0])+':'+ar(h.split(':')[1])

def ar(m):
    if int(m) < 10:
        return "0" + str(int(m))
    else:
        return str(m)

def inter_h(entrada,saida):
    """
    Essa função calcula o intervalo entre duas horas dadas em str

    Parameters
    ----------
    e : STR
        É o primeiro instante que se deseja medir no dia.
    s : STR
        É o último instante que se deseja medir no dia.

    Returns
    -------
    h_dia : STR
        formato da hora:minutos totais trabalhadas no dia.
    hora : INT
        Número de horas trabalhadas no dia.
    minutos : INT
        Total de minutos inteiros trabalhados.

    """
    
    dt = datetime.strptime(saida, '%H:%M')-datetime.strptime(entrada, '%H:%M')
    hora = str(int(dt.seconds/3600))
    minu = str(round(60*(dt.seconds/3600-int(dt.seconds/3600))))
    if int(entrada[0:2].strip(':')) < 12 and int(saida[0:2].strip(':')) > 13: #Antes do meio dia - almoço
        hora = str(int(hora) - 1) #Desconta 1h de almoço
    
    h_dia = ar(hora)+":"+ar(minu)
    
    return h_dia,int(hora),int(minu)

def cad_dia():
    """
    Legenda dos status:
        0 - Tudo certo
        1 - Usuário Trabalhou menos que o previsto
        2 - Usuário trabalhou dentro do previsto por saves
        3 - Usuario não saiu, usando horas do save
        4 - Usuario não salvou e não saiu
        5 - Usuario trabalho mais que 8h por dia

    FROM_UNIXTIME(tb_h_dia_ts_data,'%H:%i:%s')
    Returns
    -------
    None.

    """
    path = "Q:/PRJ/SEA/HISTORY_LOG/"
    logs = listdir(path) #Carrega a lista de logs no diretório
    logs.remove('ate_Setembro')
    ti = datetime.now()
    logs.sort()

    for log in logs: #Para cada arquivo de log na pasta
        data_log = open(path+log,"r",encoding="utf-8")
        linhas = data_log.readlines()
        data_log.close()
        dados = [] #Lista com todos os dados já separados por ;
        for linha in linhas: #Trata as linhas corrompidas com ï»¿ e cria os dados
            if "ï»¿" in linha: #Remove o lixo de memória
                linha = linha.replace("ï»¿","").replace('Ã£','a').replace('Ã­-','i')#Troca lixo por nada
            if linha[-1] == ';': #Se o último item for ;, salva
                linha = linha[0:-1] #Retira o ; do final
            if 'SaÃ\xadda' in linha:
                linha = linha.replace('SaÃ\xadda','Saída')
            
            linha = linha.replace('\ufeff','').replace("\n","")
            
            if not('  Oct ' in linha) and not('AAAAAAA' in linha):
                ln = linha.split(";") #Cria linha com os dados gerais
                dados.append(ln) #Acrescenta a linha corrigida na lista de dados
            
        info = [] #Vetor com a formatação mais simples de entradas e saídas
        all_days = []
        for dia in dados:
            if 'Entrada ' in dia[1]:
                if '/' in dia[1]:
                    df = datetime.fromtimestamp(datetime.timestamp((datetime.strptime(dia[1].split('Entrada ')[1],"%d/%m/%Y %H:%M"))))
                else:
                    df = datetime.fromtimestamp(datetime.timestamp(datetime.strptime(dia[1].split('Entrada ')[1],"%d %b %Y %H:%M")))
            else:
                df = datetime.fromtimestamp(datetime.timestamp(datetime.strptime(dia[1],"%d  %b %Y")))
            d = (df.strftime("%x").split("/")[1]+'/'+df.strftime("%x").split("/")[0]+'/20'+
                df.strftime("%x").split("/")[2]) #Dia em ptbr, vai funcionar até 2100, dps disso arrume para 21
            h = df.strftime("%X")
            all_days.append(d)
            info.append([log,d,h,dia[2]]) #Usuário, dia, hora de entrada e copia dado do array
            
        days = list(dict.fromkeys(all_days)) #Lista dos dias excluindo repetidos
        
        for day in days: #Varre os dias
            
            batidas = [] #Cria lista de todas as batidas do dia
            for inf in info:
                if inf[1] == day: #Se a data for igual o dia em questão
                    batidas.append(inf) #Insere a informação na batida
            
            #Por meio das batidas, encontra o horário da saída e contabiliza os saveworks
            saidas = [] #Lista com as saidas do dia em questão
            entradas = []
            saves = []
            inter = [] #vetor com os intervalos
            sv = 0
            for batida in batidas:
                if 'Saída' in batida[3]:
                    e = datetime.timestamp(datetime.strptime(batida[1]+' '+batida[2][0:-3],"%d/%m/%Y %H:%M"))
                    entradas.append(datetime.fromtimestamp(e).strftime('%X'))
                    s = datetime.timestamp(datetime.strptime(batida[3].split('Saída ')[1],"%d/%m/%Y %H:%M"))
                    saidas.append(datetime.fromtimestamp(s).strftime('%X'))
                    inter.append(s-e)
                    status = 0
                elif 'Save' in batida[3]:
                    sa = datetime.timestamp(datetime.strptime(batida[3].split('SaveWork ')[1],"%d/%m/%Y %H:%M"))
                    sv += 1
                    status = 2
                    saves.append(datetime.fromtimestamp(sa).strftime('%X'))
            
            entradas = list(dict.fromkeys(entradas)) #Remove entradas repetidas
            entrada = '00:00'
            saida = '00:00'
            try:
                entrada = batidas[0][2][0:-3] #Primeira entrada do dia
            except:
                entrada = '00:00'
            saidas = list(dict.fromkeys(saidas)) #Remove saidas repetidas
            if sv > 0: #Se houver savework
                f_save = min(saves)[0:-3]; l_save = max(saves)[0:-3]
            else:
                status = 3 # Usuário não salvou
                f_save = '00:00'; l_save = '00:00'
            
            h_dia = '00:00' #Zera as horas do dia
            if not(saidas): # Se o vetor de entradas estiver vazio, de saídas tb deve haver savework
                
                if not(sv):
                    status = 4 #O usuário não salvou e não saiu
                else:
                    if entrada != '00:00':
                        saida = l_save
                        status = 3 #O usuário não saiu
                        h_dia = inter_h(entrada,l_save)[0]
                    else:
                        h_dia = inter_h(f_save,l_save)[0]
            else:#Se o vetor de saídas for populado
                #Se a hora de entrada for > saida
                entrada = max(entradas)[0:-3]
                saida = max(saidas)[0:-3] 
                if int(entrada[0:2].strip(':')) < int(saida[0:2].strip(':')): 
                    h_dia = inter_h(entrada,saida)[0]
                else:
                    status = 3
                    h_dia = inter_h(f_save,l_save)[0]
                
            #Computando status em função das horas trabalhadas
            s_dia = 0 #Segundos trabalhados no dia
            for inte in inter:
                s_dia += inte
            
            sh_dia = 0
            if s_dia:
                hora = str(int(s_dia/3600))
                minu = str(round(60*(s_dia/3600-int(s_dia/3600)))+1)
                
                if int(minu) < 10:
                    minutos = "0" + str(int(minu))
                elif int(minu) >= 60:
                    hora = ar(int(hora)+1)
                else:
                    minutos = minu
                sh_dia = hora+":"+minutos
            
            if status == 4 and sh_dia:
                h_dia = sh_dia
                
            #Calcula o status 
            dtf = [log,datetime.strptime(day,"%d/%m/%Y"),datetime.strptime(form_h(entrada),'%H:%M'),
                   datetime.strptime(form_h(saida),'%H:%M'),datetime.strptime(form_h(f_save),'%H:%M'),
                   datetime.strptime(form_h(l_save),'%H:%M'),datetime.strptime(form_h(h_dia),'%H:%M'),status,sv]
            print(dtf)
            print(sh_dia)

            #Consulta o db para ver se não está cadastrado
            cadastrar = True
            cur.execute(f"""SELECT tb_h_dia_user,tb_h_dia_ts_data FROM tb_h_dia WHERE tb_h_dia_user = '{log}'""")
            cad = cur.fetchall()
            if cad: #Se o cursor não veio vazio
                for c in cad: #Encontra a data especificada
                    if c[1].strftime("%d/%m/%Y") == day: #Se a data do cadastro for igual a data do dia
                        cadastrar = False
            
            if cadastrar: #Se o cursor voltou vazio, cadastra, senão próximo!
                cur.execute("""INSERT INTO tb_h_dia (tb_h_dia_user,tb_h_dia_ts_data,tb_h_dia_ts_in,tb_h_dia_ts_out,tb_h_dia_ts_fsave,
                            tb_h_dia_ts_lsave,tb_h_dia_dt,tb_h_dia_status,tb_h_dia_nsaves) VALUES (?,?,?,?,?,?,?,?,?)""",dtf)
    
    toc = datetime.now() - ti
    print(toc)
    
def gera_df():
    path = "Q:/PRJ/SEA/HISTORY_LOG/"
    logs = listdir(path) #Carrega a lista de logs no diretório
    logs.remove('ate_Setembro')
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
                    linha = linha.replace("ï»¿","").replace('Ã£','a').replace('Ã­-','i')#Troca lixo por nada
                if linha[-1] == ';': #Se o último item for ;, salva
                    linha = linha[0:-1] #Retira o ; do final
                
                linha = linha.replace("\n","")
                ln = linha.split(";") #Cria linha com os dados gerais
                dados.append(ln) #Acrescenta a linha corrigida na lista de dados
            
            info = dados
            all_days = [dia[1].split('ada ')[1] for dia in dados] #Lista com todos os dias, incluindo repetidos
            days = list(dict.fromkeys(all_days)) #Lista dos dias excluindo repetidos
            
            for day in days: #Varre todos os dias do usuário
                
                batidas = [] #Cria lista de todas as batidas do dia
                for inf in info:
                    if day == inf[1]: #Se a data for igual o dia em questão
                        batidas.append(inf) #Insere a informação na batida
                        
                primeira_entrada = batidas[0] #Encontra a primeira entrada do dia
                if primeira_entrada[3] == "Saida": #Se o primeiro não for uma entrada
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
                h_dia,hora,minutos = inter_h(entrada,saida) #Computa o número de horas do dia
                
                #Saves
                n_saves = 0 #Pela entrada ser considerada um save, subtrai 1
                first_save = entrada
                last_save = saida #Vazio
                for batida in batidas: #Varre todos os registros do dia
                    if batida[3] == "SaveWork":
                        n_saves += 1
                        
                        if first_save == entrada: #Encontra o último save
                            first_save = batida[2] #Horário do primeiro save
                            
                        elif first_save and n_saves > 1: #Encontra o último save
                            last_save = batida[2] #Horário do último save
                
                # Computa status
                if int(hora)+int(minutos)/60 < 8: #Trabalhou menos que 8h
                    status = "trabalhou menos de 8h no PDMS."
                elif int(hora)+int(minutos)/60 >= 16: #Não saiu
                    
                    if last_save != saida: #Se houver mais de um save, ele contabiliza, senão
                        status = "não saiu do PDMS, contabilizando horas do save."
            
                        if batidas[-1][3] == "Saida": #Se a ultima ação for um save ou entrada
                            h_dia = inter_h(entrada,last_save)[0] #Recebe apenas as horas do dia
                            ht = int(h_dia.split(":")[0]) + (int(h_dia.split(":")[0])/60)
                            
                            if ht < 8: #Se o total trabalhado for menor que 8h
                                status = "Trabalhou menos de 8h e não saiu do PDMS!"
                            elif ht >= 8:
                                status = "Trabalhou mais de 8h e não saiu do PDMS!"
                                
                        elif batidas[-1][3] == "Entrada":
                            #Contabiliza horas dos saves:
                            if n_saves > 1: #Se o cidadão salvou mais de 1 vez, calcula, senão é zero
                                h_dia = inter_h(entrada,last_save)[0] #Recebe apenas as horas do dia
                            else:
                                status = "Salvou menos de 1x, contabilizando diferença entre entrada e saída"
                                h_dia = inter_h(entrada,saida)[0]
                    else:
                        status = "O usuário não saiu do PDMS e não salvou, contabilizando 00:00h"
                        h_dia = "00:00"
                else:
                    status = "Trabalhou 8h ou mais."                

                df = [user,data,entrada,saida,first_save,last_save,datetime.strptime(h_dia,"%H:%M"),status,n_saves]
            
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
                                tb_pdms_users_entrada,tb_pdms_users_saida,tb_pdms_users_fsave,
                                tb_pdms_users_lsave,tb_pdms_users_horas,tb_pdms_users_status,
                                tb_pdms_users_saves) VALUES (?,?,?,?,?,?,?,?,?)""",df)

        except Exception as ex:
            print(ex)
            pass
        
    toc = datetime.now() - ti
    print(toc)

def t_h_mes(): #Soma as horas trabalhadas no mês pelo usuário, roda todo dia último dos meses
    
    path = "Q:/PRJ/SEA/HISTORY_LOG/"
    logs = listdir(path) #Carrega a lista de logs no diretório
    logs.remove("Total.csv")
    all_h = []
    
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
                        
                total = str(int(h_mes)) + ":" + str(int(60*(h_mes - int(h_mes))+.5))
                all_h.append([dado[2].strftime("%b/%Y"),nome,total])
                cur.execute(f"""SELECT tb_verify_h_mes_mes,tb_verify_h_mes_user FROM tb_verify_h_mes 
                            WHERE tb_verify_h_mes_user = '{nome}'""")
                pass_cad = cur.fetchall() #Carrega cadastro dos meses passados
                if pass_cad: #Se não voltou vazio
                    for cad in pass_cad:
                        if int(mes.split("/")[0]) > datetime.strptime(pass_cad[0][0],"%b/%Y").month: #Se o mês for maior cadastra
                            cur.execute("""INSERT INTO tb_verify_h_mes (tb_verify_h_mes_mes,tb_verify_h_mes_user,
                                        tb_verify_h_mes_horas) VALUES (?,?,?)""",([dado[2].strftime("%b/%Y"),nome,total]))
                            
                else: #Se voltou vazio, cadastra sem verificar o mês
                    cur.execute("""INSERT INTO tb_verify_h_mes (tb_verify_h_mes_mes,tb_verify_h_mes_user,
                                    tb_verify_h_mes_horas) VALUES (?,?,?)""",([dado[2].strftime("%b/%Y"),nome,total]))