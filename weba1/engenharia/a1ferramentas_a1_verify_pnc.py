# -*- coding: utf-8 -*-
"""
Created on Tue Sep 22 09:29:07 2020

Rotina que roda às 23h59 todos os dias para verificar os PNC (Projetistas Não-Conformes)

@author: marcelo.filho
"""

import mariadb
from os import listdir
from datetime import datetime
from celery import shared_task, Task
from weba1.settings import host_intra, password_intra, user_intra

# commentario
class A1VerifyLog(Task):

    def __call__(self, *args, **kwargs):
        return self.run(*args, **kwargs)

    def form_h(self, h):
        return self.ar(h.split(':')[0]) + ':' + self.ar(h.split(':')[1])

    def ar(self, m):
        if int(m) < 10:
            return "0" + str(int(m))
        else:
            return str(m)

    def calc_diff(self, h1, h2):
        """
        Calcula a diferença entre as horas informadas em formato string
        @input h1: str
            Hora inicial do período a ser calculado.
        @input h2: str
            Hora final do período a ser calculado.
        @output: datetime
            diferença entre as horas em segundos
        """
        return datetime.strptime(h2, '%H:%M') - datetime.strptime(h1, '%H:%M')

    def inter_h(self, entrada, saida):
        """
        Essa função calcula o intervalo entre duas horas dadas em str

        Parameters
        ----------
        entrada : STR
            É o primeiro instante que se deseja medir no dia.
        saida : STR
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
        diff = self.calc_diff(entrada, saida)
        hora = str(int(diff.seconds / 3600))
        minu = str(round(60 * (diff.seconds / 3600 - int(diff.seconds / 3600))))
        if int(entrada[0:2].strip(':')) < 12 and int(saida[0:2].strip(':')) > 13:  # Antes do meio dia - almoço
            hora = str(int(hora) - 1)  # Desconta 1h de almoço

        h_dia = self.ar(hora) + ":" + self.ar(minu)
        return h_dia, int(hora), int(minu)

    def cad_dia(self):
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
        try:
            conn = mariadb.connect(
                user=user_intra,  # "root",#
                password=password_intra,  # "lembrei",##Melhor senha, essa é braba
                host=host_intra,  # "localhost",#
                port=3306,
                database="db_a1verify")
            cur = conn.cursor()  # Criando cursor
            # Se conseguiu conectar
        except mariadb.Error as e:
            raise Exception(f"Erro na cenexão com o DB: {e}")


        path = "Q:/PRJ/SEA/HISTORY_LOG/"
        logs = listdir(path)  # Carrega a lista de logs no diretório
        logs.remove('ate_Setembro')
        ti = datetime.now()
        logs.sort()

        for log in logs:  # Para cada arquivo de log na pasta
            data_log = open(path + log, "r", encoding="utf-8")
            linhas = data_log.readlines()
            data_log.close()
            dados = []  # Lista com todos os dados já separados por ;
            for linha in linhas:  # Trata as linhas corrompidas com ï»¿ e cria os dados
                if "ï»¿" in linha:  # Remove o lixo de memória
                    linha = linha.replace("ï»¿", "").replace('Ã£', 'a').replace('Ã­-', 'i')  # Troca lixo por nada
                if linha[-1] == ';':  # Se o último item for ;, salva
                    linha = linha[0:-1]  # Retira o ; do final
                if 'SaÃ\xadda' in linha:
                    linha = linha.replace('SaÃ\xadda', 'Saída')

                linha = linha.replace('\ufeff', '').replace("\n", "")

                if not ('  Oct ' in linha) and not ('AAAAAAA' in linha):
                    ln = linha.split(";")  # Cria linha com os dados gerais
                    dados.append(ln)  # Acrescenta a linha corrigida na lista de dados

            info = []  # Vetor com a formatação mais simples de entradas e saídas
            all_days = []
            for dia in dados:
                if 'Entrada ' in dia[1]:
                    if '/' in dia[1]:
                        df = datetime.fromtimestamp(
                            datetime.timestamp((datetime.strptime(dia[1].split('Entrada ')[1], "%d/%m/%Y %H:%M"))))
                    else:
                        df = datetime.fromtimestamp(
                            datetime.timestamp(datetime.strptime(dia[1].split('Entrada ')[1], "%d %b %Y %H:%M")))
                else:
                    df = datetime.fromtimestamp(datetime.timestamp(datetime.strptime(dia[1], "%d  %b %Y")))
                d = (df.strftime("%x").split("/")[1] + '/' + df.strftime("%x").split("/")[0] + '/20' +
                     df.strftime("%x").split("/")[2])  # Dia em ptbr, vai funcionar até 2100, dps disso arrume para 21
                h = df.strftime("%X")
                all_days.append(d)
                info.append([log, d, h, dia[2]])  # Usuário, dia, hora de entrada e copia dado do array

            days = list(dict.fromkeys(all_days))  # Lista dos dias excluindo repetidos

            for day in days:  # Varre os dias

                batidas = []  # Cria lista de todas as batidas do dia
                for inf in info:
                    if inf[1] == day:  # Se a data for igual o dia em questão
                        batidas.append(inf)  # Insere a informação na batida

                # Por meio das batidas, encontra o horário da saída e contabiliza os saveworks
                saidas = []  # Lista com as saidas do dia em questão
                entradas = []
                saves = []
                inter = []  # vetor com os intervalos
                sv = 0
                for batida in batidas:
                    if 'Saída' in batida[3]:
                        e = datetime.timestamp(
                            datetime.strptime(batida[1] + ' ' + batida[2][0:-3], "%d/%m/%Y %H:%M"))
                        entradas.append(datetime.fromtimestamp(e).strftime('%X'))
                        s = datetime.timestamp(datetime.strptime(batida[3].split('Saída ')[1], "%d/%m/%Y %H:%M"))
                        saidas.append(datetime.fromtimestamp(s).strftime('%X'))
                        inter.append(s - e)
                        status = 0
                    elif 'Save' in batida[3]:
                        sa = datetime.timestamp(
                            datetime.strptime(batida[3].split('SaveWork ')[1], "%d/%m/%Y %H:%M"))
                        sv += 1
                        status = 2
                        saves.append(datetime.fromtimestamp(sa).strftime('%X'))

                entradas = list(dict.fromkeys(entradas))  # Remove entradas repetidas
                entrada = '00:00'
                saida = '00:00'
                try:
                    entrada = batidas[0][2][0:-3]  # Primeira entrada do dia
                except:
                    entrada = '00:00'
                saidas = list(dict.fromkeys(saidas))  # Remove saidas repetidas
                if sv > 0:  # Se houver savework
                    f_save = min(saves)[0:-3];
                    l_save = max(saves)[0:-3]
                else:
                    status = 3  # Usuário não salvou
                    f_save = '00:00'; l_save = '00:00'

                h_dia = '00:00'  # Zera as horas do dia
                if not (saidas):  # Se o vetor de entradas estiver vazio, de saídas tb deve haver savework

                    if not (sv):
                        status = 4  # O usuário não salvou e não saiu
                    else:
                        if entrada != '00:00':
                            saida = l_save
                            status = 3  # O usuário não saiu
                            h_dia = self.inter_h(entrada, l_save)[0]
                        else:
                            h_dia = self.inter_h(f_save, l_save)[0]
                else:  # Se o vetor de saídas for populado
                    # Se a hora de entrada for > saida
                    entrada = max(entradas)[0:-3]
                    saida = max(saidas)[0:-3]
                    if int(entrada[0:2].strip(':')) < int(saida[0:2].strip(':')):
                        h_dia = self.inter_h(entrada, saida)[0]
                    else:
                        status = 3
                        h_dia = self.inter_h(f_save, l_save)[0]

                # Computando status em função das horas trabalhadas
                s_dia = 0  # Segundos trabalhados no dia
                for inte in inter:
                    s_dia += inte

                sh_dia = 0
                if s_dia:
                    hora = str(int(s_dia / 3600))
                    minu = str(round(60 * (s_dia / 3600 - int(s_dia / 3600))) + 1)

                    if int(minu) < 10:
                        minutos = "0" + str(int(minu))
                    elif int(minu) >= 60:
                        hora = self.ar(int(hora) + 1)
                    else:
                        minutos = minu
                    sh_dia = hora + ":" + minutos

                if status == 4 and sh_dia:
                    h_dia = sh_dia

                # Calcula o status
                dtf = [log, datetime.strptime(day, "%d/%m/%Y"), datetime.strptime(self.form_h(entrada), '%H:%M'),
                       datetime.strptime(self.form_h(saida), '%H:%M'), datetime.strptime(self.form_h(f_save), '%H:%M'),
                       datetime.strptime(self.form_h(l_save), '%H:%M'), datetime.strptime(self.form_h(h_dia), '%H:%M'),
                       status, sv]
                print(dtf)
                # print(sh_dia)

                # Consulta o db para ver se não está cadastrado
                cadastrar = True
                cur.execute(
                    f"""SELECT tb_h_dia_user,tb_h_dia_ts_data FROM tb_h_dia WHERE tb_h_dia_user = '{log}'""")
                cad = cur.fetchall()
                if cad:  # Se o cursor não veio vazio
                    for c in cad:  # Encontra a data especificada
                        if c[1].strftime("%d/%m/%Y") == day:  # Se a data do cadastro for igual a data do dia
                            cadastrar = False
                            print(f'Mesmo Dia {day}')
                if cadastrar:  # Se o cursor voltou vazio, cadastra, senão próximo!
                    cur.execute("""INSERT INTO tb_h_dia (tb_h_dia_user,tb_h_dia_ts_data,tb_h_dia_ts_in,tb_h_dia_ts_out,tb_h_dia_ts_fsave,
                                   tb_h_dia_ts_lsave,tb_h_dia_dt,tb_h_dia_status,tb_h_dia_nsaves) VALUES (?,?,?,?,?,?,?,?,?)""",dtf)

        toc = datetime.now() - ti
        print(f'tempo total de cadastro (A1Log): {toc}')  # Imprime no log do celery no servidor
        conn.commit()
        conn.close()


@shared_task(bind=True, base=A1VerifyLog, name='engenharia.a1ferramentas_a1_verify_pnc.task_verify_pnc')
def task_verify_pnc(self, *args, **kwargs):
    return self.cad_dia()
