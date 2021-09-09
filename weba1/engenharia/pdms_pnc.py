from a1hub.models import TbPdmsProject, TbPdmsStatus, TbPdmsPerson, TbPerson, TbPdmsRev
from os import path as ospath, listdir
import pandas as pd
from datetime import datetime, time, timedelta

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
        print(df_ordenado)
        return df_ordenado

    def walk_dataframe(self):
        search_register_1 = TbPdmsRev.objects.filter(tb_pdms_rev_id=1)
        if not search_register_1:
            print("primeira vez executado encontra nada")
        else:
            obj = search_register_1[0]
            obj.delete()
            print("Objeto deletado antes de inicializar o for")
        for row in self.create_dataframe().itertuples():
            nome = row[1]
            status = row[2]
            if status == 'Save Work':
                num_stt = 2
            else:
                num_stt = 1
            data_complet = row[3]
            data_complet = data_complet.replace('+00:00', '')
            data = data_complet[:10]
            hora = data_complet[11:]
            data_final = self.transform_data_hour(data, hora)
            proj = row[4]
            search_line_old = TbPdmsRev.objects.filter(tb_pdms_rev_id=1)
            if not search_line_old:
                print("A primeira linha nunca vai ter no banco")
            else:
                obj = search_line_old[0]
                hora_old = obj.tb_pdms_rev_hour_start  # hora
                hour_old, minute_old, second_old = str(hora_old.split(':'))
                data_old = obj.tb_pdms_rev_date  # dia
                obj_person = obj.tb_pdms_rev_id_person
                name_old_search = TbPerson.objects.filter(tb_per_id=obj_person.tb_per_id)
                name_old = name_old_search[0]
                name_old = name_old.tb_per_name  # nome
                obj_proj = obj.tb_pdms_rev_id_path
                search_proj_old = TbPdmsProject.objects.filter(tb_pdms_project_id=obj_proj.tb_pdms_project_id)
                proj_old = search_proj_old[0]
                proj_old = proj_old.tb_pdms_project_initials  # proj
                status_old = obj.tb_pdms_rev_reg  # status
                print(f"Nome: {name_old}, Data: {data_old}, Hora: {hora_old}, Projeto: {proj_old}, Status: {status_old}")
                if status_old == 1:
                    if status == 1:
                        sub = timedelta(hours=int(hour), minutes=int(minutos), seconds=int(segundos)) - \
                                  timedelta(hours=int(hour_old), minutes=int(minute_old), seconds=int(second_old))
                        print(f"Tempo de distancia: {sub}")
                        continue
                    else:
                        print("Cadatra direto")
                else:
                    print("Cadastra")
                obj.delete()
            search_id_path = TbPdmsProject.objects.filter(tb_pdms_project_initials=proj)
            fk_proj = search_id_path[0]
            search_id_person = TbPerson.objects.filter(tb_per_name=nome)
            fk_person = search_id_person[0]
            register_line_old = TbPdmsRev(tb_pdms_rev_id=1, tb_pdms_rev_id_project=fk_proj, tb_pdms_rev_id_person=fk_person,
                                          tb_pdms_rev_hour_start=data_final, tb_pdms_rev_hour_finish=data_final,
                                          tb_pdms_rev_reg=num_stt)
            register_line_old.save()

    def transform_data_hour(self, data, hora):
        ano, mes, dia = data.split('-')
        horas, minutos, segundos = hora.split(':')
        data_final = datetime(int(ano), int(mes), int(dia), int(horas), int(minutos), int(segundos))
        return data_final

