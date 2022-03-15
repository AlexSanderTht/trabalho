# -*- coding: utf-8 -*-
"""
Created on Mon Aug 23 16:54:28 2021

Updated on Wed Sep 9 11:00 2021

@author: mathe
"""

import mysql.connector
from mysql.connector import Error
import pandas as pd
import calendar
from datetime import date, datetime, timedelta

import time

start_time = time.time()


# Funções ____________________________________________________________________

def efetivo():
    connection = mysql.connector.connect(host='mysql.a1.ind.br', database='db_intranet', user='powerbi',
                                         password='pbia12021')  # conecta no banco usando as credenciais
    if connection.is_connected():
        # db_Info = connection.get_server_info() #retorna a informação do servidor conectado
        # print("Funcionários - Conectado ao SQL. Versão:", db_Info)
        cursor = connection.cursor()  # Cria um cursor de conexão com o banco db_intranet
        cursor.execute("""
                        SELECT
                        ct.tb_cg_c_id_cg AS id_Funcionario,

                        CASE 
                        	WHEN ct.tb_cg_c_data_inicio IS NULL THEN CURRENT_DATE() - INTERVAL 1 YEAR
                        	WHEN ct.tb_cg_c_data_inicio = '0000-00-00' THEN CURRENT_DATE() - INTERVAL 1 YEAR
                        	WHEN ct.tb_cg_c_data_inicio < CURRENT_DATE() - INTERVAL 1 YEAR THEN CURRENT_DATE() - INTERVAL 1 YEAR
                        	ELSE ct.tb_cg_c_data_inicio
                        	END AS Start_Date,
                        CASE
                        	WHEN ct.tb_cg_c_data_fim IS NULL THEN CURRENT_DATE() + INTERVAL 2 YEAR
                        	ELSE ct.tb_cg_c_data_fim
                        	END AS End_Date,

                        ct.tb_cg_c_id_un_neg AS id_Unidade,
                        ct.tb_cg_c_id_area id_Disciplina, #Area e grupo area
                        ct.tb_cg_c_id_funcao AS id_Funcao,

                        CASE 
                        	WHEN fu.tb_func_descricao LIKE '%ESTAG%' THEN 6
                        	ELSE 8 END AS Horas,
                        CASE 
                        	WHEN fu.tb_func_descricao LIKE '%ESTAG%' THEN 5.4
                        	ELSE 7.2 END AS Horas_Produtivas

                        FROM db_intranet.tb_cg_contrato ct
                        JOIN db_intranet.tb_funcoes fu ON ct.tb_cg_c_id_funcao=fu.tb_func_id

                        WHERE (ct.tb_cg_c_id_un_neg = 2 OR ct.tb_cg_c_id_un_neg = 5)
                        AND (ct.tb_cg_c_data_fim > CURRENT_DATE() - INTERVAL 1 YEAR OR ct.tb_cg_c_data_fim IS NULL)
                        """)
        disp = cursor.fetchall()  # Recebe os dados após execução da query
        disp = pd.DataFrame(disp, columns=["id_Funcionario", "Start_Date", "End_Date", "id_Unidade", "id_Disciplina",
                                           "id_Funcao", "Horas", "Horas_Produtivas"])
        disp['Start_Date'] = pd.to_datetime(disp['Start_Date'], format='%Y-%m-%d', errors="coerce")
        disp['End_Date'] = pd.to_datetime(disp['End_Date'], format='%Y-%m-%d', errors="coerce")

        return disp


def feriados():
    connection = mysql.connector.connect(host='mysql.a1.ind.br', database='db_intranet', user='powerbi',
                                         password='pbia12021')  # conecta no banco usando as credenciais
    if connection.is_connected():
        # db_Info = connection.get_server_info() #retorna a informação do servidor conectado
        # print("Feriados - Conectado ao SQL. Versão:", db_Info)
        cursor = connection.cursor()  # Cria um cursor de conexão com o banco db_intranet
        cursor.execute("""
        SELECT * 
        FROM db_intranet.tb_feriados
        """)
        feriados = cursor.fetchall()  # Recebe os dados após execução da query
        feriados = pd.DataFrame(feriados, columns=['ID', 'Data', 'Descricao'])
        feriados['Data'] = pd.to_datetime(feriados['Data'], format='%Y-%m-%d', errors="coerce")

        return feriados


def daterange(date1, date2):
    for n in range(int((date2 - date1).days) + 1):
        yield date1 + timedelta(n)


# Execução ___________________________________________________________________

try:
    func = efetivo()
    feriados = feriados()
    total = len(func)
    disp = pd.DataFrame()
    weekenddays = [5, 6]

    # print("--- %s seconds to QUERY ---" % (time.time() - start_time))

    for index in range(len(func)):  # cria uma linha para cada dia que o colaborador está ativo na empresa

        # print("{:0.1f}%".format(100*index/total))

        for dt in daterange(func.loc[index, 'Start_Date'], func.loc[index, 'End_Date']):
            if dt.weekday() not in weekenddays and dt not in feriados[
                'Data'].values:  # verifica se é dia da semana e se não é feriado
                disp = disp.append({'id_Funcionario': func.loc[index, 'id_Funcionario'],
                                    'id_Funcao': func.loc[index, 'id_Funcao'],
                                    'id_Unidade': func.loc[index, 'id_Unidade'],
                                    'id_Disciplina': func.loc[index, 'id_Disciplina'],
                                    'Data': dt,
                                    'Horas': func.loc[index, 'Horas'],
                                    'Horas Produtivas': func.loc[index, 'Horas_Produtivas']},
                                   ignore_index=True)  # append no df com o nome do funcionario

    print(disp)

except Error:
    print("Error while connecting to MySQL", Error)

# print("--- %s seconds to COMPLETE ---" % (time.time() - start_time))