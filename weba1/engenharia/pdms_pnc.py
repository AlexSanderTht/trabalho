from a1hub.models import TbPdmsProject, TbPdmsStatus, TbPdmsPerson, TbPerson, TbPdmsRev
from os import path as ospath, listdir
import pandas as pd
from datetime import datetime, timedelta


class RegisterTbPdmsRev:
    def __init__(self, diretorio):
        self.dir = diretorio  # diretorio onde esta localizado a pasta "Workhist"

    def create_dataframe(self):
        datas = []
        person = []
        proj = []
        status = []
        for path in listdir(self.dir):
            search_id_proj = TbPdmsProject.objects.filter(tb_pdms_project_initials=path)
            if not search_id_proj:
                continue
            else:
                obj_tb_proj = search_id_proj[0]
                all_obj_person = TbPdmsPerson.objects.filter(tb_pdms_person_id_project=obj_tb_proj)
                if not all_obj_person:
                    continue
                else:
                    for obj in all_obj_person:
                        id_person = obj.tb_pdms_person_id_person
                        search_name_person = TbPerson.objects.filter(tb_per_id=id_person.tb_per_id)
                        if not search_name_person:
                            print("deu merda em")
                            continue
                        else:
                            obj_person = search_name_person[0]
                            name = obj_person.tb_per_name
                            data = str(obj.tb_pdms_person_data)
                            stt = obj.tb_pdms_person_id_status
                            status.append(stt.tb_pdms_status_nome)
                            datas.append(data)
                            person.append(name)
                            proj.append(path)
        df = pd.DataFrame({'Nomes': person, 'Status': status, 'Datas': datas, 'Projeto': proj})
        df_ordenado = df.sort_values(['Projeto', 'Nomes', 'Datas'])
        return df_ordenado

    def walk_dataframe(self):
        search_register_1 = TbPdmsRev.objects.filter(tb_pdms_rev_id=1)
        if not search_register_1:
            print("primeira vez executado encontra nada")
        else:
            obj = search_register_1[0]
            obj.delete()
            print("Objeto deletado antes de inicializar o for")
        guard_hour_start = []  # guarda a hora de inicio
        guard_subs = []  # guarda o tempo entre 2 sessoes entrada
        for row in self.create_dataframe().itertuples():
            nome_now = row[1]
            status_now = row[2]
            if status_now == 'Save Work':
                num_stt = 2
            else:
                num_stt = 1
            data_complet = row[3]
            data_complet = data_complet.replace('+00:00', '')
            data = data_complet[:10]
            hora = data_complet[11:]
            data_now = self.transform_data_hour(data, hora)
            proj_now = row[4]
            search_line_old = TbPdmsRev.objects.filter(tb_pdms_rev_id=1)
            if not search_line_old:
                print("A primeira linha nunca vai ter no banco")
            else:
                obj = search_line_old[0]
                date_old = obj.tb_pdms_rev_hour_start - timedelta(hours=3, minutes=0)
                obj_person = obj.tb_pdms_rev_id_person
                name_old_search = TbPerson.objects.filter(tb_per_id=obj_person.tb_per_id)
                name_old = name_old_search[0]
                name_old = name_old.tb_per_name  # nome
                obj_proj = obj.tb_pdms_rev_id_project
                search_proj_old = TbPdmsProject.objects.filter(tb_pdms_project_id=obj_proj.tb_pdms_project_id)
                proj_old = search_proj_old[0]
                proj_old = proj_old.tb_pdms_project_initials  # proj
                status_old = obj.tb_pdms_rev_reg  # status
                if status_now:
                    print(f"Linha antiga: Nome: {name_old}, Data: {date_old}, Proj: {proj_old}, Status: {status_old}")
                print(f"Linha atual: Nome: {nome_now}, Data: {data_now}, Projeto: {proj_now}, Status: {num_stt}")
                only_data_old = date_old.strftime('%Y/%m/%d')
                only_data_final = data_now.strftime('%Y/%m/%d')
                sub = data_now.replace(tzinfo=None) - date_old.replace(tzinfo=None)
                if status_old == 1:
                    if num_stt == 2:
                        if only_data_old == only_data_final or sub < timedelta(days=1, hours=0, minutes=0):  # verifica se as datas são iguais
                            if name_old == nome_now:  # verifica se os nomes são iguais
                                # aqui pega a hora de inicio
                                print("Aguardando o proximo Sessão entrada para salvar\n")
                                guard_hour_start.append(date_old)
                            else:
                                print("Cadastra somente aquela sessão entrada\n")  # cadastrar o old
                        else:
                            if name_old == nome_now:
                                sub = data_now.replace(tzinfo=None) - date_old.replace(tzinfo=None)
                                print(sub)
                                if sub > timedelta(days=1, hours=0, minutes=0):
                                    print("Dias trocados")
                                    print(f"Hora de inicio: {date_old}, hora de saida: {date_old}\n")
                                    guard_hour_start.append(data_now)
                                    # cadastra
                                else:
                                    print("Dias trocados")
                                    print(f"Cadastra somente o sessão entrada(old)\n")
                                    guard_hour_start.append(data_now)
                                    # cadastra
                            else:
                                print("Nomes trocados")
                                print(f"Cadastra somente o sessão entrada(old)\n")
                                guard_hour_start.append(data_now)
                    else:
                        sub = data_now.replace(tzinfo=None) - date_old.replace(tzinfo=None)
                        if only_data_old == only_data_final or sub < timedelta(days=1, hours=0, minutes=0):  # verifica se as datas são iguais
                            if name_old == nome_now:  # verifica se os nomes são iguais
                                print(f"Subtração entre horas: {sub}")
                                if sub < timedelta(hours=1, minutes=0):
                                    print("Menor que 1 hora\n")
                                    guard_subs.append(sub)
                                else:
                                    print("Maior que 1 hr")
                                    sum_hours = timedelta(hours=0, minutes=0)
                                    for k in guard_subs:
                                        print(k)
                                        sum_hours = sum_hours + k
                                    print(f"Horas somadas: {sum_hours}")
                                    package = sub + sum_hours + timedelta(minutes=20)
                                    print(f"tempo de pacotin: {package}")
                                    print(f"Hora de entrada: {(data_now + timedelta(minutes=20)) - package}")
                                    print(f"hora de saida: {data_now + timedelta(minutes=20)}\n")
                                    # cadastrar
                                    if guard_subs:
                                        guard_subs.clear()
                            else:
                                sum_hours = timedelta(hours=0, minutes=0)
                                for k in guard_subs:
                                    print(k)
                                    sum_hours = sum_hours + k
                                print("Trocou os nomes entre 2 Sessões entradas")
                                print(f"tempo de pacotin: {sum_hours}")
                                print(f"hora de saida: {data_now}\n")
                                # cadastrar
                                if guard_subs:
                                    guard_subs.clear()
                        else:
                            print("Trocou de dia, o pacote precisa ser fechado")
                            sum_hours = timedelta(hours=0, minutes=0)
                            if guard_subs:
                                for k in guard_subs:
                                    print(k)
                                    sum_hours = sum_hours + k
                                print(f"Tempo de pacote: {sum_hours}")
                                print(f"Hora de entrada: {date_old - sum_hours}")
                                print(f"hora de saida: {date_old}\n")
                                guard_subs.clear()
                                # cadastrar
                            else:
                                print("Cadastrar com a mesma hora de entrada e de saida(old)")
                                print(f"hora de saida: {date_old}\n")
                                # cadastrar
                else:
                    if num_stt == 2:
                        if only_data_old == only_data_final or sub < timedelta(days=1, hours=0, minutes=0):  # verifica se as datas são iguais
                            if name_old == nome_now:  # verifica se os nomes são iguais
                                print("Aguardando o proximo Sessão entrada para salvar\n")
                            else:
                                print("Cadastra o ultimo save work que for dado")  # no caso o old
                                print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                guard_hour_start.clear()
                                # cadastrar
                        else:
                            sub = data_now.replace(tzinfo=None) - date_old.replace(tzinfo=None)
                            if sub < timedelta(days=1, hours=0, minutes=0):
                                print(sub)
                                print("Aguardando o proximo Sessão entrada para salvar\n")
                            else:
                                print("Fecha o pacote aqui mesmo sem nem verificar o nome pois trocou a data")
                                print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                guard_hour_start.clear()
                                guard_hour_start.append(data_now)
                                print("Vai cabar")
                                # cadastrar
                    else:
                        if only_data_old == only_data_final or sub < timedelta(days=1, hours=0, minutes=0):  # verifica se as datas são iguais
                            if name_old == nome_now:  # verifica se os nomes são iguais
                                print("Aqui mesmo que fecha o pacote que precisamos")
                                print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                guard_hour_start.clear()
                                # cadastrar
                            else:
                                print("Não tem problema aqui se trocar o nome pois um pacote acabou de ser fechado")
                                print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                                guard_hour_start.clear()
                                # cadastrar
                        else:
                            print("Não tem problema aqui se trocar a data pois um pacote vai ser fechado")
                            print(f"Hora de Entrada: {guard_hour_start[0]}, Hora de saida:{date_old}\n")
                            guard_hour_start.clear()
                            # cadastrar

                obj.delete()
            search_id_path = TbPdmsProject.objects.filter(tb_pdms_project_initials=proj_now)
            fk_proj = search_id_path[0]
            search_id_person = TbPerson.objects.filter(tb_per_name=nome_now)
            fk_person = search_id_person[0]
            register_line_old = TbPdmsRev(tb_pdms_rev_id=1, tb_pdms_rev_id_project=fk_proj, tb_pdms_rev_id_person=fk_person,
                                          tb_pdms_rev_hour_start=data_now, tb_pdms_rev_hour_finish=data_now,
                                          tb_pdms_rev_reg=num_stt)
            register_line_old.save()

    def transform_data_hour(self, data, hora):
        ano, mes, dia = data.split('-')
        horas, minutos, segundos = hora.split(':')
        data_final = datetime(int(ano), int(mes), int(dia), int(horas), int(minutos), int(segundos))
        return data_final

