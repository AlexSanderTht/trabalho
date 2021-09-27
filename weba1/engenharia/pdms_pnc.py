# SCRIPT QUE CONTROLA OS HORARIOS DE ENTRADA E DE SAIDA DAS PESSOAS NO PDMS E CADASTRA NO BANCO
# AO EXECUTAR ELA SEU DIRETORIO PADRÃO É \\peroba\pdms\workhist
# SÓ É PRECISO INSTANCIAR AONDE QUER QUE EXECUTE, EXECUTAR O METODO "walk_dataframe" QUE VAI FAZER TUDO O QUE PRECISA SER FEITO
from a1hub.models import TbPdmsProject, TbPdmsStatus, TbPdmsPerson, TbPerson, TbPdmsRev
from os import path as ospath, listdir
import pandas as pd
from datetime import datetime, timedelta
from django.db import IntegrityError
import pytz

class RegisterTbPdmsRev:
    def __init__(self, diretorio):
        self.dir = diretorio  # diretorio onde esta localizado a pasta "Workhist"

    def create_dataframe(self):
        """
        Método que cria um dataframe com todos os dados que precisamos para fazer o controlador de licenças
        return: O dataframe prontinho
        """
        datas = []  # lista que guarda todas as datas para fazer o dataframe
        person = []  # lista que guarda todas as pessoas para fazer o dataframe
        proj = []  # lista que guarda todos os projetos para fazer o dataframe
        status = []  # lista que guarda todos os status para fazer o dataframe
        for path in listdir(self.dir):  # for que percorre o nome de todas as pastas
            search_id_proj = TbPdmsProject.objects.filter(tb_pdms_project_initials=path)  # pesquisa o projeto
            if not search_id_proj:  # não encontrar nenhum projeto no banco
                print("Nenhum projeto com essa inicial foi encontrado")
                continue
            else:  # se encontrar o projeto no banco
                obj_tb_proj = search_id_proj[0]
                all_obj_person = TbPdmsPerson.objects.filter(tb_pdms_person_id_project=obj_tb_proj)  # pesquisa todos
                # os registros com o nome do projeto
                if not all_obj_person:  # se não encontrar nada
                    continue
                else:
                    for obj in all_obj_person:  # percorre todos os objetos encontrados na pesquisa
                        id_person = obj.tb_pdms_person_id_person  # pega o id da pessoa
                        search_name_person = TbPerson.objects.filter(tb_per_id=id_person.tb_per_id)  # pesquisa o objeto
                        # da pessoa de acordo com o ID dela
                        if not search_name_person:  # se não encontrar nenhum nome
                            print("Nada foi encontrado")
                            continue
                        else:
                            obj_person = search_name_person[0]
                            name = obj_person.tb_per_name  # pega o nome
                            data = str(obj.tb_pdms_person_data)  # pega a data
                            stt = obj.tb_pdms_person_id_status  # pega o status
                            status.append(stt.tb_pdms_status_nome)  # manda o status pra lista do inicio
                            datas.append(data)  # manda a data pra lista do inicio
                            person.append(name)  # manda o nome pra lista do inicio
                            proj.append(path)  # manda a pasta pra lista do inicio
        df = pd.DataFrame({'Nomes': person, 'Status': status, 'Datas': datas, 'Projeto': proj}) # transforma em data frame
        df_ordenado = df.sort_values(['Projeto', 'Nomes', 'Datas'])  # ordena o dataframe
        return df_ordenado

    def walk_dataframe(self):
        """
        Método que percorre o dataframe e trata todos os casos para cadastrar os dados no banco
        """
        search_register_1 = TbPdmsRev.objects.filter(tb_pdms_rev_id=1)  # pesquisa a linha antiga
        if not search_register_1:  # se não encontrar é pq é a primeira vez executando o script
            print("primeira vez executado encontra nada")
        else:  # se encontrar deleta ele para não ter perigo de dado antigo
            obj = search_register_1[0]
            obj.delete()
            print("Objeto deletado antes de inicializar o for")
        date_line_final = []  # lista que guarda as datas da ultima linha
        proj_line_final = []  # lista que guarda o projeto da ultima linha
        name_line_final = []  # lista que guarda o nome da ultima linha
        status_line_final = []  # lista que guarda o status da ultima linha
        guard_hour_start = []  # guarda a hora de inicio
        guard_subs = []  # guarda o tempo entre 2 sessoes entrada
        for row in self.create_dataframe().itertuples():  # percorre linha por linha do dataframe
            date_line_final.clear()
            proj_line_final.clear()
            name_line_final.clear()
            status_line_final.clear()
            nome_now = row[1]  # nome da linha atual
            status_now = row[2]  # status da linha atual
            if status_now == 'Save Work':  # se for save work o num é 2
                status_now = 2
            else:  # se não é 1
                status_now = 1
            # formata a data
            data_complet = row[3]
            data_complet = data_complet.replace('+00:00', '')
            data = data_complet[:10]
            hora = data_complet[11:]
            # termina de formatar a data
            data_now = self.transform_data_hour(data, hora)  # manda as datas formatadas para transforma-las em datframe
            data_now = data_now - timedelta(hours=3)
            proj_now = row[4]  # projeto da linha atual
            date_line_final.append(data_now)  # adiciona na lista para poder utilizar essa data na ultima linha
            proj_line_final.append(proj_now)  # adiciona na lista para poder utilizar esse proj na ultima linha
            name_line_final.append(nome_now)  # adiciona na lista para poder utilizar esse nome na ultima linha
            status_line_final.append(status_now)  # adiciona na lista para poder utilizar esse status na ultima linha
            only_data_final = data_now.strftime('%Y/%m/%d')  # transforma a data now em str
            only_hour_final = data_now.strftime('%H:%M:%S')  # transforma a hora now em str
            date_line_final.append(only_data_final)  # joga pra lista para trabalhar com ela fora do for
            date_line_final.append(only_hour_final)  # joga pra lista para trabalhar com ela fora do for
            search_line_old = TbPdmsRev.objects.filter(tb_pdms_rev_id=1)  # pesquisa a linha antiga
            if not search_line_old:  # só cai nessa condição quando está na primeira linha do dataframe
                print("A primeira linha nunca vai ter no banco")
            else:
                obj = search_line_old[0]  # objeto da pesquisa de linha anterior
                date_old = obj.tb_pdms_rev_hour_start  # tira 3 hrs pq o banco trola
                obj_person = obj.tb_pdms_rev_id_person  # pega o id da pessoa que esta no objeto
                name_old_search = TbPerson.objects.filter(tb_per_id=obj_person.tb_per_id)  # pesquisa o nome pelo id
                name_old = name_old_search[0]
                name_old = name_old.tb_per_name  # nome
                obj_proj = obj.tb_pdms_rev_id_project
                search_proj_old = TbPdmsProject.objects.filter(tb_pdms_project_id=obj_proj.tb_pdms_project_id)  # pesqu-
                # isa o projeto de acordo com o id dele
                proj_old = search_proj_old[0]
                proj_old = proj_old.tb_pdms_project_initials  # projeto que veio da pesquisa
                status_old = obj.tb_pdms_rev_reg  # numero do status
                if status_now:  # só não cai nessa condição quando esta na primeira linha do dataframe
                    print(f"Linha antiga: Nome: {name_old}, Data: {date_old}, Proj: {proj_old}, Status: {status_old}")
                print(f"Linha atual: Nome: {nome_now}, Data: {data_now}, Projeto: {proj_now}, Status: {status_now}")
                sub = data_now.replace(tzinfo=None) - date_old.replace(tzinfo=None)  # subtração entre as datas
                only_data_old = date_old.strftime('%Y/%m/%d')  # transforma a data old em str
                only_hour_old = date_old.strftime('%H:%M:%S')  # transforma a hora old em str
                hour_old, minute_old, seconds_old = only_hour_old.split(':')  # separa a hora old
                year, month, day = only_data_old.split('/')  # separa a data old
                if date_old == data_now:
                    continue
                if proj_old == proj_now:
                    if status_old == 1:  # caso status old seja 1
                        if status_now == 2:  # caso status atual seja 2
                            if only_data_old == only_data_final:  # verifica se as datas são iguais
                                if name_old == nome_now:  # verifica se os nomes são iguais
                                    # aqui pega a hora de inicio
                                    if not guard_subs:  # se não tiver nenhuma sessão entrada anteriormente
                                        print("Aguardando o proximo Sessão entrada para salvar\n")
                                        guard_hour_start.append(date_old)  # adiciona a hora de inicio
                                    else:  # se tiver alguma sessão entrada anteriormente
                                        sum_hours = timedelta(hours=0, minutes=0)
                                        if guard_subs:
                                            for k in guard_subs:  # percorre cada subtração de tempo
                                                sum_hours = sum_hours + k  # soma as subs
                                        guard_hour_start.append(date_old - sum_hours)  # guarda a hora de inicio
                                        print("Tinhamos sessão entrada anteriormente\n")
                                        guard_subs.clear()  # limpa a lista de subtrações de horarios

                                else:  # se os nomes forem diferentes
                                    print("Cadastra somente a sessão entrada")
                                    if timedelta(hours=int(hour_old), minutes=int(minute_old), seconds=int(seconds_old)) < timedelta(hours=23,minutes=40):  # verifica se o horario é menor que 23:40
                                        print(f"Horario de entrada: {date_old}, Horario de saida {date_old + timedelta(minutes=20)}\n")
                                        # cadastra
                                        sum_hours = timedelta(hours=0, minutes=0)
                                        if guard_subs:
                                            for k in guard_subs:  # percorre cada subtração de tempo
                                                sum_hours = sum_hours + k  # soma as subs
                                        try:
                                            self.register_database(proj_old, name_old, date_old - sum_hours, date_old + timedelta(minutes=20), 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                                        guard_hour_start.append(data_now)
                                    else:  # se for maior que 23:40 fecha o pacote as 00:00
                                        mid_night = datetime(int(year), int(month), int(day), 00, 00, 00)
                                        print(f"Horario de entrada: {date_old}, Horario de saida {mid_night}\n")
                                        sum_hours = timedelta(hours=0, minutes=0)
                                        if guard_subs:
                                            for k in guard_subs:  # percorre cada subtração de tempo
                                                sum_hours = sum_hours + k  # soma as subs
                                        try:
                                            self.register_database(proj_old, name_old, date_old - sum_hours, mid_night, 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                                        guard_hour_start.append(data_now)

                            else:  # se trocar os dias
                                if name_old == nome_now:  # verifica se os nomes são iguais
                                    if timedelta(hours=int(hour_old), minutes=int(minute_old),
                                                 seconds=int(seconds_old)) < timedelta(hours=23, minutes=40):  # verifica se o horario é menor que 23:40
                                        print(f"Horario de entrada: {date_old}, Horario de saida {date_old + timedelta(minutes=20)}\n")
                                        # cadastra
                                        sum_hours = timedelta(hours=0, minutes=0)
                                        if guard_subs:
                                            for k in guard_subs:  # percorre cada subtração de tempo
                                                sum_hours = sum_hours + k  # soma as subs
                                        try:
                                            self.register_database(proj_old, name_old, date_old - sum_hours,
                                                                   date_old + timedelta(minutes=20), 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                                        guard_hour_start.append(data_now)
                                    else:  # se for maior que 23:40 fecha o pacote as 00:00
                                        mid_night = datetime(int(year), int(month), int(day), 00, 00, 00)
                                        print(f"Horario de entrada: {date_old}, Horario de saida {mid_night}\n")
                                        sum_hours = timedelta(hours=0, minutes=0)
                                        if guard_subs:
                                            for k in guard_subs:  # percorre cada subtração de tempo
                                                sum_hours = sum_hours + k  # soma as subs
                                        try:
                                            self.register_database(proj_old, name_old, date_old - sum_hours, mid_night, 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                                        guard_hour_start.append(data_now)

                                else:  # caso os nomes sejam diferentes
                                    print("Nomes trocados")
                                    print(f"Cadastra somente o sessão entrada(old)")
                                    if timedelta(hours=int(hour_old), minutes=int(minute_old), seconds=int(seconds_old)) < timedelta(hours=23, minutes=40):
                                        # verifica se o horario é menor que 23:40
                                        print(f"Horario de entrada: {date_old}, Horario de saida {date_old + timedelta(minutes=20)}\n")
                                        sum_hours = timedelta(hours=0, minutes=0)
                                        if guard_subs:
                                            for k in guard_subs:  # percorre cada subtração de tempo
                                                sum_hours = sum_hours + k  # soma as subs
                                        try:
                                            self.register_database(proj_old, name_old, date_old - sum_hours,
                                                                   date_old + timedelta(minutes=20), 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                                        guard_hour_start.append(data_now)
                                    else:  # se for maior que 23:40 fecha o pacote as 00:00
                                        mid_night = datetime(int(year), int(month), int(day), 00, 00, 00)
                                        print(f"Horario de entrada: {date_old}, Horario de saida {mid_night}\n")
                                        sum_hours = timedelta(hours=0, minutes=0)
                                        if guard_subs:
                                            for k in guard_subs:  # percorre cada subtração de tempo
                                                sum_hours = sum_hours + k  # soma as subs
                                        try:
                                            self.register_database(proj_old, name_old, date_old - sum_hours, mid_night, 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                                        guard_hour_start.append(data_now)

                        else:  # caso o status atual seja 1 também
                            if only_data_old == only_data_final:  # verifica se as datas são iguais
                                if name_old == nome_now:  # verifica se os nomes são iguais
                                    print(f"Subtração entre horas: {sub}")
                                    if sub < timedelta(hours=1, minutes=0):  # se a subtração entre as horas for menor que 1 hr
                                        print("Menor que 1 hora\n")
                                        guard_subs.append(sub)  # guarda as subs na lista
                                    else:  # se a subtração entre as horas for maior que 1 hr
                                        print("Maior que 1 hr")
                                        sum_hours = timedelta(hours=0, minutes=0)  # inicializa a soma das horas em 0
                                        if guard_subs:
                                            for k in guard_subs:  # percorre todas as subtrações entre horas
                                                print(k)
                                                sum_hours = sum_hours + k  # guarda as somas das horas subtraidas
                                        print(f"Horas somadas: {sum_hours}")
                                        package = sub + sum_hours + timedelta(minutes=20)  # formação do pacote
                                        print(f"tempo de pacotin: {package}")
                                        print(f"Hora de entrada: {(data_now + timedelta(minutes=20)) - package}")
                                        print(f"hora de saida: {data_now + timedelta(minutes=20)}\n")
                                        try:
                                            self.register_database(proj_old, name_old, ((data_now + timedelta(minutes=20)) -
                                                                   package), data_now + timedelta(minutes=20), 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:  # se tiver algum horario salvo nessa lista limpa ela
                                            guard_subs.clear()
                                else:  # se os nomes forem diferentes
                                    sum_hours = timedelta(hours=0, minutes=0)  # inicializa a soma das horas em 0
                                    if guard_subs:
                                        for k in guard_subs:  # percorre todas as subtrações entre as horas
                                            print(k)
                                            sum_hours = sum_hours + k  # guarda as somas das horas subtraidas
                                    print("Trocou os nomes entre 2 Sessões entradas")
                                    print(f"tempo de pacotin: {sum_hours}")
                                    print(f"Hora de entrada: {date_old - sum_hours}")
                                    print(f"hora de saida: {date_old}\n")
                                    # cadastrar
                                    try:
                                        self.register_database(proj_old, name_old, date_old - sum_hours, date_old, 1)
                                    except IntegrityError:
                                        print("Ja temos no banco\n")
                                    guard_hour_start.append(data_now)
                                    if guard_subs:  # se tiver algum horario salvo nessa lista limpa ela
                                        guard_subs.clear()

                            else:  # se as datas forem diferentes
                                print("Trocou de dia, o pacote precisa ser fechado")
                                sum_hours = timedelta(hours=0, minutes=0)  # inicializa a soma das horas em 0
                                if guard_subs:  # se tiver subtração de horas percorre elas
                                    for k in guard_subs:  # percorre cada hr
                                        print(k)
                                        sum_hours = sum_hours + k  # guarda a soma das subtrações
                                    print(f"Tempo de pacote: {sum_hours}")
                                    print(f"Hora de entrada: {date_old - sum_hours}")
                                    print(f"hora de saida: {date_old}\n")
                                    try:
                                        self.register_database(proj_old, name_old, date_old - sum_hours, date_old, 1)
                                    except IntegrityError:
                                        print("Ja temos no banco\n")
                                    guard_subs.clear()  # limpa as subtrações
                                else:
                                    print("Cadastrar com a mesma hora de entrada e de saida(old)")
                                    if timedelta(hours=int(hour_old), minutes=int(minute_old), seconds=int(seconds_old)) < timedelta(hours=23, minutes=40):
                                    # verifica se a hora é menor que 23:40
                                        print(f"Horario de entrada: {date_old}, Horario de saida {date_old + timedelta(minutes=20)}\n")
                                        try:
                                            self.register_database(proj_old, name_old, date_old, date_old + timedelta(minutes=20), 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                                    else:  # se for maior que 23:40 a hora de saida fica meia noite
                                        mid_night = datetime(int(year), int(month), int(day), 00, 00, 00)
                                        print(f"Horario de entrada: {date_old}, Horario de saida {mid_night}\n")
                                        try:
                                            self.register_database(proj_old, name_old, date_old, mid_night, 1)
                                        except IntegrityError:
                                            print("Ja temos no banco\n")
                                        if guard_subs:
                                            guard_subs.clear()
                    else:  # quando o status old é 2
                        if status_now == 2:  # quando o status atual é 2 tbm
                            if only_data_old == only_data_final:  # verifica se as datas são iguais
                                if name_old == nome_now:  # verifica se os nomes são iguais
                                    if guard_hour_start:
                                        print("Aguardando o proximo Sessão entrada para salvar\n")
                                    else:
                                        print("Não tinhamos sessão entrada anteriormente, portanto começa com o save work\n")
                                        guard_hour_start.append(date_old)
                                else:  # se os nomes forem diferentes
                                    print("Cadastra o ultimo save work que for dado")  # no caso o old
                                    print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                    try:
                                        self.register_database(proj_old, name_old, guard_hour_start[0], date_old, 1)
                                    except IntegrityError:
                                        print("Ja temos no banco\n")
                                    guard_hour_start.clear()
                                    guard_hour_start.append(data_now)  # guarda a hora do ultimo save work como hora inicial
                                    # cadastrar
                            else:  # se as datas forem diferentes
                                if sub < timedelta(days=1, hours=0, minutes=0):  # verifica se a diferença entre as horas é
                                    # menor que 1 dia
                                    print(sub)
                                    print("Aguardando o proximo Sessão entrada para salvar\n")
                                else:  # se for maior que 1 dia
                                    print("Fecha o pacote aqui mesmo sem nem verificar o nome pois trocou a data")
                                    print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                    try:
                                        self.register_database(proj_old, name_old, guard_hour_start[0], date_old, 1)
                                    except IntegrityError:
                                        print("Ja temos no banco\n")
                                    guard_hour_start.clear()  # limpa as horas de inicio
                                    guard_hour_start.append(data_now)  # adiciona hora de inicio
                                    # cadastrar
                        else:  # quando o status atual é 1
                            if only_data_old == only_data_final:  # verifica se as datas são iguais
                                if name_old == nome_now:  # verifica se os nomes são iguais
                                    print("Aqui mesmo que fecha o pacote que precisamos")
                                    print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                    try:
                                        self.register_database(proj_old, name_old, guard_hour_start[0], date_old, 1)
                                    except IntegrityError:
                                        print("Ja temos no banco\n")
                                    guard_hour_start.clear()  # limpa as horas de inicio
                                    # cadastrar
                                else:  # se os nomes forem diferentes
                                    print("Não tem problema aqui se trocar o nome pois um pacote acabou de ser fechado")
                                    print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                    try:
                                        self.register_database(proj_old, name_old, guard_hour_start[0], date_old, 1)
                                    except IntegrityError:
                                        print("Ja temos no banco\n")
                                    guard_hour_start.clear()  # limpa as horas de inicio
                                    # cadastrar
                            else:  # se as datas forem diferentes
                                print("Não tem problema aqui se trocar a data pois um pacote vai ser fechado")
                                print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                try:
                                    self.register_database(proj_old, name_old, guard_hour_start[0], date_old, 1)
                                except IntegrityError:
                                    print("Ja temos no banco\n")
                                guard_hour_start.clear()  # limpa as horas de inicio
                else:  # quando tem troca de projetos
                    print("Trocou os projetos")
                    if guard_hour_start:  # se tiver tido uma hora de inicio cadastra com ela
                        print(f"Hora de entrada: {guard_hour_start[0]}, Hora de saida: {date_old}\n")
                        try:
                            self.register_database(proj_old, name_old, guard_hour_start[0], date_old, 1)
                        except IntegrityError:
                            print("Ja temos no banco\n")
                        guard_hour_start.clear()  # limpa as horas de inicio
                    else:  # se não tiver, verifica se tem alguma subtração que ja foi feita
                        if guard_subs:
                            sum_hours = timedelta(hours=0, minutes=0)
                            for k in guard_subs:
                                print(k)
                                sum_hours = k + sum_hours
                            print(f"Hora de entrada:{date_old - sum_hours}, Hora de saida: {date_old}")
                            guard_subs.clear()
                        else:  # se não tiver nenhuma subtração verifica se a hora é menor que 23:40
                            if timedelta(hours=int(hour_old), minutes=int(minute_old),
                                         seconds=int(seconds_old)) < timedelta(hours=23, minutes=40):
                                print(F"Hora de entrada: {date_old}, Hora de saida: {date_old + timedelta(minutes=20)}")
                                try:
                                    self.register_database(proj_old, name_old, date_old, date_old + timedelta(minutes=20), 1)
                                except IntegrityError:
                                    print("Ja temos no banco\n")
                            else:  # se for maior fecha o pacote as 00:00
                                mid_night = datetime(int(year), int(month), int(day), 00, 00, 00)
                                print(f"Horario de entrada: {date_old}, Horario de saida {mid_night}\n")
                                try:
                                    self.register_database(proj_old, name_old, date_old, mid_night, 1)
                                except IntegrityError:
                                    print("Ja temos no banco\n")
                obj.delete()  # dps de pegar os dados e manipular eles temos que excluir o objeto
            search_id_path = TbPdmsProject.objects.filter(tb_pdms_project_initials=proj_now)  # pega o id do projeto
            fk_proj = search_id_path[0]
            search_id_person = TbPerson.objects.filter(tb_per_name=nome_now)  # pega id da pessoa pelo nome
            fk_person = search_id_person[0]
            register_line_old = TbPdmsRev(tb_pdms_rev_id=1, tb_pdms_rev_id_project=fk_proj, tb_pdms_rev_id_person=fk_person,
                                          tb_pdms_rev_hour_start=data_now, tb_pdms_rev_hour_finish=data_now,
                                          tb_pdms_rev_reg=status_now)
            register_line_old.save()  # cadastra a linha para ela virar antiga

        print("Hora de mexer com a ultima linha")
        year, month, day = date_line_final[1].split('/')
        hours, minutes, seconds = date_line_final[2].split(':')
        # CAI NESSAS CONDIÇÕES ABAIXO QUANDO CHEGA NA ULTIMA LINHA DO PROGRAMA
        # Essa estrutura é a mesma de quando troca o projeto, só muda os dados
        if guard_hour_start:  # se tiver tido uma hora de inicio cadastra com ela
            print(f"Hora de entrada: {guard_hour_start[0]}, Hora de saida: {date_line_final[0]}\n")
            try:
                self.register_database(proj_line_final[0], name_line_final[0], guard_hour_start[0], date_line_final[0], 1)
            except IntegrityError:
                print("Ja temos no banco\n")
            guard_hour_start.clear()  # limpa as horas de inicio
        else:  # se não tiver, verifica se tem alguma subtração que ja foi feita
            if guard_subs:
                sum_hours = timedelta(hours=0, minutes=0)
                for k in guard_subs:
                    print(k)
                    sum_hours = k + sum_hours
                print(f"Hora de entrada:{date_line_final[0] - sum_hours}, Hora de saida: {date_line_final[0]}")
                guard_subs.clear()
            else:  # se não tiver nenhuma subtração verifica se a hora é menor que 23:40
                if timedelta(hours=int(hours), minutes=int(minutes),
                             seconds=int(seconds)) < timedelta(hours=23, minutes=40):
                    print(F"Hora de entrada: {date_line_final[0]}, Hora de saida: {date_line_final[0] +timedelta(minutes=20)}")
                    try:
                        self.register_database(proj_line_final[0], name_line_final[0], date_line_final[0],
                                               date_line_final[0] + timedelta(minutes=20), 1)
                    except IntegrityError:
                        print("Ja temos no banco\n")
                else:  # se for maior fecha o pacote as 00:00
                    mid_night = datetime(int(year), int(month), int(day), 00, 00, 00)
                    print(f"Horario de entrada: {date_line_final[0]}, Horario de saida {mid_night}\n")
                    try:
                        self.register_database(proj_line_final[0], name_line_final[0], date_line_final[0], mid_night, 1)
                    except IntegrityError:
                        print("Ja temos no banco\n")
        search_register_old = TbPdmsRev.objects.filter(tb_pdms_rev_id=1)  # pesquisa a linha antiga
        if not search_register_old:  # se não encontrar
            print("Não ficou ultima linha como lixo")
        else:  # se encontrar deleta ele para não ter perigo de dado antigo
            obj = search_register_old[0]
            obj.delete()
            print("Objeto deletado assim que o programa finaliza")

    def transform_data_hour(self, data, hora):
        """
        Método que transforma a data em datetime
        return: Data transformada
        """
        ano, mes, dia = data.split('-')  # desmonta a data para jogar ela pra datetime
        horas, minutos, segundos = hora.split(':')  # desmonta a hora para jogar ela pra datetime
        data_final = datetime(int(ano), int(mes), int(dia), int(horas), int(minutos), int(segundos), tzinfo=pytz.UTC)  # transforma em datetime
        return data_final

    def register_database(self, proj, person, hour_start, hour_finish, reg):
        """
        Método que registra os dados no banco
        """
        search_fk_proj = TbPdmsProject.objects.filter(tb_pdms_project_initials=proj) # pesquisa a fk de acordo com o projeto
        search_fk_proj = search_fk_proj[0]

        search_fk_person = TbPerson.objects.filter(tb_per_name=person)  # pesquisa a fk da pessoa de acordo com o nome
        search_fk_person = search_fk_person[0]
        register = TbPdmsRev(tb_pdms_rev_id_project=search_fk_proj, tb_pdms_rev_id_person=search_fk_person,
                             tb_pdms_rev_hour_start=hour_start, tb_pdms_rev_hour_finish=hour_finish,
                             tb_pdms_rev_reg=reg)s
        register.save()
