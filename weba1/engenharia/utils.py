# CLASSE QUE EXECUTA O CADASTRO NA TB_PDMS_PERSON
# AO EXECUTAR ELA SEU DIRETORIO PADRÃO É \\peroba\pdms\workhist
from os import path as ospath, listdir
from datetime import datetime
from a1hub.models import TbPdmsProject, TbPdmsStatus, TbPdmsPerson, TbPerson
from a1hub.defines import path_to_Y
from django.db import IntegrityError
from .pdms_pnc import RegisterTbPdmsRev
from celery import shared_task


class DatasPdms:
    def __init__(self, diretorio):
        self.dir = diretorio  # diretorio onde esta localizado a pasta "Workhist"

    def open_arch(self):
        for paths in listdir(self.dir):  # percorre as pastas
            for arq in listdir(self.dir + '\\' + paths):  # percorre os arquivos
                if arq != 'sea.systems':
                    arquivo = open(self.dir + '\\' + paths + '\\' + arq)  # abre cada arquivo
                    for lines in arquivo.readlines():  # percorre cada linha de cada arquivo
                        name, data_enter, save_work = lines.split(';')  # separação dos dados no arquivo
                        if name == 'a1' or name == 'A1' or 'curso' in name:
                            continue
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
                            print(paths)
                            print(data_session_enter)
                            # transforma a data pra datetime
                            if name != 'sea.systems':  # não contem "sea.systems" no banco entao nao tem pq pesquisar
                                search_id_person = TbPerson.objects.filter(
                                    tb_per_id_ldap__contains=name)  # primeira pesquisa do id_person
                                if not search_id_person:  # se não encontrar nada faz a segunda pesquisa
                                    try:
                                        print(name)
                                        nome, sobrenome = name.split('.')
                                        nome = nome.capitalize() + ' ' + sobrenome.capitalize()
                                        search_again = TbPerson.objects.filter(
                                            tb_per_name__contains=nome)  # faz a pesquisa pelo campo nome
                                        if not search_again:  # se não achar acaba
                                            print("Não achamos nada")
                                            continue
                                        else:
                                            id_person = search_again[0]
                                            search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                            fk_status = search_fk_status[0]
                                            search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                            if not search_fk_project:
                                                print("Projeto não encontrado")
                                                continue
                                            else:
                                                fk_project = search_fk_project[0]
                                                try:  # cadastrar dados na tabela
                                                    register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                                      tb_pdms_person_id_project=fk_project,
                                                                                      tb_pdms_person_data=data_session_enter,
                                                                                      tb_pdms_person_id_person=id_person)
                                                    register_tb_person.save()
                                                    print("Dados cadastrados com sucesso")
                                                except IntegrityError:  # quando da erro
                                                    continue
                                    except ValueError:
                                        print("Nome mt invalido")
                                        continue
                                else:
                                    id_person = search_id_person[0]
                                    search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                    fk_status = search_fk_status[0]
                                    search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                    if not search_fk_project:
                                        print("Pasta não encontrada")
                                        continue
                                    else:
                                        fk_project = search_fk_project[0]
                                        try:  # cadastrar dados na tabela
                                            register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                              tb_pdms_person_id_project=fk_project,
                                                                              tb_pdms_person_data=data_session_enter,
                                                                              tb_pdms_person_id_person=id_person)
                                            register_tb_person.save()
                                            print("Dados cadastrados com sucesso")
                                        except IntegrityError:  # quando da erro
                                            continue

                        # entra nessa condição quando existe o save work
                        else:
                            data_save_work = self.transform_datetime_save_work(
                                data_save_work)  # metodo que transforma a data pra datetime
                            print(paths)
                            print(data_save_work)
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
                                    else:
                                        id_person = search_again[0]
                                        search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                        fk_status = search_fk_status[0]
                                        search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                        if not search_fk_project:
                                            print("Projeto não encontrado")
                                            continue
                                        else:
                                            fk_project = search_fk_project[0]
                                            try:  # cadastrar dados na tabela
                                                register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                                  tb_pdms_person_id_project=fk_project,
                                                                                  tb_pdms_person_data=data_save_work,
                                                                                  tb_pdms_person_id_person=id_person)
                                                register_tb_person.save()
                                                print("Dados cadastrados com sucesso")
                                            except IntegrityError:  # quando da erro
                                                continue
                                else:
                                    id_person = search_id_person[0]
                                    search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                    fk_status = search_fk_status[0]
                                    search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                    if not search_fk_project:
                                        print("Projeto não encontrado")
                                        continue
                                    else:
                                        fk_project = search_fk_project[0]
                                        try:  # cadastrar dados na tabela
                                            register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                              tb_pdms_person_id_project=fk_project,
                                                                              tb_pdms_person_data=data_save_work,
                                                                              tb_pdms_person_id_person=id_person)
                                            register_tb_person.save()
                                            print("Dados cadastrados com sucesso")
                                        except IntegrityError:  # quando da erro
                                            continue

    def transform_datetime_session_enter(self, data_session_enter):
        """
        Método que transforma a data de entrada em datetime
        param data_session_enter: sessão entrada sem a formatação
        """
        dia_session_enter, mes_session_enter, ano_session_enter = data_session_enter.split('/')
        ano_session_enter, hora_session_enter = ano_session_enter.split(' ')
        hora_session_enter, minutos_session_enter = hora_session_enter.split(':')
        data_session_enter_final = datetime(int(ano_session_enter), int(mes_session_enter), int(dia_session_enter),
                                            int(hora_session_enter), int(minutos_session_enter))
        return data_session_enter_final

    def transform_datetime_save_work(self, data_save_work):
        """
        Método que transforma a data do save work em datetime
        param data_save_work: save work sem a formatação
        """
        dia_save_work, mes_save_work, ano_save_work = data_save_work.split('/')
        ano_save_work, hora_save_work = ano_save_work.split(' ')
        hora_save_work, minutos_save_work = hora_save_work.split(':')
        data_save_work_final = datetime(int(ano_save_work), int(mes_save_work), int(dia_save_work),
                                        int(hora_save_work), int(minutos_save_work))
        return data_save_work_final


@shared_task(bind=True, name='engenharia.exec_pdms_pnc')
def exec_pdms_pnc(self, *args, **kwargs):
    """
    Função que executa tudo que precisa ser executado para os dados do pdms pnc
    """
    obj_env_workhist = DatasPdms(path_to_Y)
    obj_env_workhist.open_arch()  # mandando pro banco todos os dados dos arquivos
    obj_exec_pnc = RegisterTbPdmsRev(path_to_Y)
    obj_exec_pnc.walk_dataframe()  # faz toda a magica de controlar as licenças
    return f'Cadastrado com sucesso Data: {datetime.now()}'
