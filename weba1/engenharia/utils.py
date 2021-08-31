from os import path as ospath, listdir
from django.db import IntegrityError
from datetime import datetime
from a1hub.models import TbPdmsProject, TbPdmsStatus, TbPdmsPerson, TbPerson


class DatasPdms:
    def __init__(self, diretorio):
        self.dir = diretorio  # diretorio onde esta localizado a pasta "Workhist"

    def open_arch(self):
        all_ids_tb_person = []  # lista para ir adicinando os objetos que ja foram encontrados
        for paths in listdir(self.dir):  # percorre as pastas
            for arq in listdir(self.dir + '\\' + paths):  # percorre os arquivos
                arquivo = open(self.dir + '\\' + paths + '\\' + arq)  # abre cada arquivo
                for lines in arquivo.readlines():  # percorre cada linha de cada arquivo
                    name, data_enter, save_work = lines.split(';')  # separação dos dados no arquivo
                    data_session_enter = data_enter[15:]  # pega so da data da sesão entrada
                    data_save_work = save_work[9:]  # pega so da data da save work

                    #  Condição que define qual o id da tabela tb_pdms_status que vai ser
                    if save_work == '\n':
                        id_status = 1
                    else:
                        id_status = 2

                    # entra nessa condição quando save work n tem nada
                    if save_work == '\n':
                        data_session_enter = self.transform_datetime_session_enter(data_session_enter)  # metodo que
                        # transforma a data pra datetime
                        if name != 'sea.systems':  # não contem "sea.systems" no banco entao nao tem pq pesquisar
                            search_id_person = TbPerson.objects.filter(
                                tb_per_id_ldap__contains=name)  # primeira pesquisa do id_person
                            if not search_id_person:  # se não encontrar nada faz a segunda pesquisa
                                nome, sobrenome = name.split('.')
                                nome = nome.capitalize() + ' ' + sobrenome.capitalize()
                                search_again = TbPerson.objects.filter(
                                    tb_per_name__contains=nome)  # faz a pesquisa pelo campo nome
                                if not search_again:  # se não achar acaba
                                    continue
                                else:  # se achar guarda na lista para não se repetir a busca novamente
                                    id_person = search_again[0]
                                    if id_person in all_ids_tb_person:
                                        break  # se ja existir id cadastrado cancela
                                    else:
                                        all_ids_tb_person.append(id_person)
                                        search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                        fk_status = search_fk_status[0]
                                        search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                        fk_project = search_fk_project[0]
                                        try:  # tenta cadastrar direto
                                            register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                              tb_pdms_person_id_project=fk_project,
                                                                              tb_pdms_person_data=data_session_enter,
                                                                              tb_pdms_person_id_person=id_person)
                                            register_tb_person.save()
                                            print("Dados cadastrados com sucesso")
                                        except IntegrityError:  # se der erro atualiza o objeto ja existente
                                            search = TbPdmsPerson.objects.filter(tb_pdms_person_data=data_session_enter)
                                            obj = search[0]
                                            obj.tb_pdms_person_data = data_session_enter
                                            obj.tb_pdms_person_id_status = fk_status
                                            obj.tb_pdms_person_id_project = fk_project
                                            obj.tb_pdms_person_id_person = id_person
                                            obj.save()
                                            print("Dados atualizados com sucesso")

                            else:  # se encontrar na primeira pesquisa feita adiciona na lista
                                id_person = search_id_person[0]
                                if id_person in all_ids_tb_person:
                                    break  # se ja existir id cadastrado cancela
                                else:
                                    all_ids_tb_person.append(id_person)
                                    search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                    fk_status = search_fk_status[0]
                                    search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                    fk_project = search_fk_project[0]
                                    try:  # tenta cadastrar direto
                                        register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                          tb_pdms_person_id_project=fk_project,
                                                                          tb_pdms_person_data=data_session_enter,
                                                                          tb_pdms_person_id_person=id_person)
                                        register_tb_person.save()
                                        print("Dados cadastrados com sucesso")
                                    except IntegrityError:  # se der erro atualiaza onde ja existe
                                        search = TbPdmsPerson.objects.filter(tb_pdms_person_data=data_session_enter)
                                        obj = search[0]
                                        obj.tb_pdms_person_data = data_session_enter
                                        obj.tb_pdms_person_id_status = fk_status
                                        obj.tb_pdms_person_id_project = fk_project
                                        obj.tb_pdms_person_id_person = id_person
                                        obj.save()
                                        print("Dados atualizados com sucesso")

                    # entra nessa condição quando existe o save work
                    else:
                        data_save_work = self.transform_datetime_save_work(
                            data_save_work)  # metodo que transforma a data pra datetime
                        if name != 'sea.systems':  # não contem "sea.systems" no banco entao nao tem pq pesquisar
                            search_id_person = TbPerson.objects.filter(
                                tb_per_id_ldap__contains=name)  # primeira pesquisa do id_person
                            if not search_id_person:  # se não encontrar nada faz a segunda pesquisa
                                nome, sobrenome = name.split('.')
                                nome = nome.capitalize() + ' ' + sobrenome.capitalize()
                                search_again = TbPerson.objects.filter(
                                    tb_per_name__contains=nome)  # faz a pesquisa pelo campo nome
                                if not search_again:  # se não achar acaba
                                    continue
                                else:  # se achar guarda na lista para não se repetir a busca novamente
                                    id_person = search_again[0]
                                    if id_person in all_ids_tb_person:
                                        break  # se ja existir id cadastrado cancela
                                    else:
                                        all_ids_tb_person.append(id_person)
                                        search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                        fk_status = search_fk_status[0]
                                        search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                        fk_project = search_fk_project[0]
                                        try:  # tenta cadastrar direto
                                            register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                              tb_pdms_person_id_project=fk_project,
                                                                              tb_pdms_person_data=data_save_work,
                                                                              tb_pdms_person_id_person=id_person)
                                            register_tb_person.save()
                                            print("Dados cadastrados com sucesso")
                                        except IntegrityError:  # se der errado atualiza o objeto ja existente
                                            search = TbPdmsPerson.objects.filter(tb_pdms_person_data=data_save_work)
                                            obj = search[0]
                                            obj.tb_pdms_person_data = data_save_work
                                            obj.tb_pdms_person_id_status = fk_status
                                            obj.tb_pdms_person_id_project = fk_project
                                            obj.tb_pdms_person_id_person = id_person
                                            obj.save()
                                            print("Dados atualizados com sucesso")
                            else:  # se encontrar na primeira pesquisa feita adiciona na lista
                                id_person = search_id_person[0]
                                if id_person in all_ids_tb_person:
                                    break  # se ja existir id cadastrado cancela
                                else:
                                    all_ids_tb_person.append(id_person)
                                    search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                    fk_status = search_fk_status[0]
                                    search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                    fk_project = search_fk_project[0]
                                    try:  # tenta cadastrar direto
                                        register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                          tb_pdms_person_id_project=fk_project,
                                                                          tb_pdms_person_data=data_save_work,
                                                                          tb_pdms_person_id_person=id_person)
                                        register_tb_person.save()
                                        print("Dados cadastrados com sucesso")
                                    except IntegrityError:  # quando der erro atualiza o objeto ja existente
                                        search = TbPdmsPerson.objects.filter(tb_pdms_person_data=data_save_work)
                                        obj = search[0]
                                        obj.tb_pdms_person_data = data_save_work
                                        obj.tb_pdms_person_id_status = fk_status
                                        obj.tb_pdms_person_id_project = fk_project
                                        obj.tb_pdms_person_id_person = id_person
                                        obj.save()
                                        print("Dados atualizados com sucesso")

    def transform_datetime_session_enter(self, data_session_enter):
        dia_session_enter, mes_session_enter, ano_session_enter = data_session_enter.split('/')
        ano_session_enter, hora_session_enter = ano_session_enter.split(' ')
        hora_session_enter, minutos_session_enter = hora_session_enter.split(':')
        data_session_enter_final = datetime(int(ano_session_enter), int(mes_session_enter), int(dia_session_enter),
                                            int(hora_session_enter), int(minutos_session_enter))
        return data_session_enter_final

    def transform_datetime_save_work(self, data_save_work):
        dia_save_work, mes_save_work, ano_save_work = data_save_work.split('/')
        ano_save_work, hora_save_work = ano_save_work.split(' ')
        hora_save_work, minutos_save_work = hora_save_work.split(':')
        data_save_work_final = datetime(int(ano_save_work), int(mes_save_work), int(dia_save_work),
                                        int(hora_save_work), int(minutos_save_work))
        return data_save_work_final


