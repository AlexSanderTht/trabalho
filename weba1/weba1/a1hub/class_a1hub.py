from ..a1hub.tables import Table
import numpy as np
import os

import pandas as pd
import os as os_lib
import csv
import sys
from pathlib import Path
from datetime import datetime
from datetime import date
from requests import get
from requests.auth import HTTPBasicAuth  # Permite realizar automaticamente a autenticação com o geendocs
from pytz import timezone as tmz
from datetime import datetime, timedelta

from pyodbc import connect
import pyodbc

def month_string_to_number(string):
    # função que converte o mes literal em numeral.
    m = {
        'jan': 1,
        'feb': 2,
        'mar': 3,
        'apr': 4,
        'may': 5,
        'jun': 6,
        'jul': 7,
        'aug': 8,
        'sep': 9,
        'oct': 10,
        'nov': 11,
        'dec': 12}
    s = string.strip()[:3].lower()
    try:
        out = m[s]
        return out
    except:
        raise ValueError('Not a month')

class Pipe:
    def __innit__(self,tag_str):

        if type(tag_str) == str:
            self.__list = tag_str.split('-')  # aqui splita a linha
            self.__len_tag = len(self.__list)
        else:
            #arc_error_report(arc.split('.')[0],TAG_STR + "/TAG inválido")  # se der algum erro no split eu nem continuo e coloco o erro em um log local
            return None
        if self.__len_tag<5:
            return None

        self.tag = tag_str
        self.__list = tag_str.split('-')
        self.__hav_t = 'T' in self.__list
        self.__position_area = 0
        self.__position_fluid = 1
        self.__position_sequential = 2

        if self.__hav_t:
            self.__position_diameter = 4
            self.__position_spec = 5
        else:
            self.__position_diameter = 3
            self.__position_spec = 4

        if (not tag_str[self.__position_area][1:].isdigit()) | (not tag_str[self.__position_sequential]):
            #arc_error_report(arc.split('.')[0], TAG_STR + "/ TAG inválido")
            return None
        if (len(tag_str[self.__position_fluid]) > 3):  # se o fluido não tiver um tamanho de até 3 caracteres então o tag não é válido
            #arc_error_report(arc.split('.')[0], TAG_STR + "/ Fluido inválido")
            return None
        if (len(tag_str[self.__position_spec]) > 10):  # se a spec for maior do que 10 caracteres então a tag é inválida
            #arc_error_report(arc.split('.')[0], TAG_STR + "/ Spec Inválida")
            return None






    def is_tag_valid(self, tag_str):

        pass

class Tubulacao:
    def __init__(self):

        # nome cabeçalho da lista de linhas que é recebida pelo cliente, essa lista de linha é recebida e convertida em um template que o programa vai ler
        # esse template tem esses 5 campos abaixo.
        self.PID_NO = "PID_NO"
        self.TAG_PIPE = "TAG_PIPE"
        self.MATERIAL = "MATERIAL"
        self.PRESSURE_OPER = "PRESSURE_OPER"
        self.PRESSURE_DESIGN = "PRESSURE_DESIGN"
        self.TEMPERATURE_DESIGN = "TEMPERATURE_DESIGN"
        self.TEMPERATURE_OPER = "TEMPERATURE_OPER"
        self.TYPE = "TYPE"
        self.SUB_DIV_1 = "SUB_DIV_1"
        self.SUB_DIV_2 = "SUB_DIV_2"
        self.SUB_DIV_3 = "SUB_DIV_3"
        self.REV = "REV"

        # nome dos campos que são usados para importar dos reports no pdms#
        self.LINE = "LINHA"
        self.STATUS = ":ABL STATUS DESCRIPTION"
        self.STATUS_2 = "ABL DESCRIPTION"
        self.STATUS_3 = "ABL %"
        self.PERSON = ":DESIGN"
        self.N_ISO_A1 = ":NUMA1"
        self.LAST_USER = "LAST USER MODIFIED STATUS"
        self.REF = "REF"

    def import_list(self, os_num, diretorio):

        list_dir = os_lib.listdir(diretorio)
        for arc in list_dir:
            df = pd.read_csv(diretorio + arc, encoding='latin-1', sep=";", header=0, error_bad_lines=False)
            df = df.fillna(value='NULL')
            rows = df[[self.PID_NO, self.TAG_PIPE, self.MATERIAL, self.PRESSURE_OPER, self.TEMPERATURE_OPER,
                       self.TEMPERATURE_DESIGN, self.PRESSURE_DESIGN, self.TYPE, self.SUB_DIV_1, self.SUB_DIV_2,
                       self.SUB_DIV_3, self.REV]]

            data = {'tb_os_num_os': os_num}
            tb_os = Table.create_table(data, "TbOsIntranet")

            id_os = tb_os.id

            for index, row in rows.iterrows():
                data_list = (Table.create_table({}, 'TbListPipe')).create_dict(
                    id_os, row[self.PID_NO], row[self.TAG_PIPE], row[self.MATERIAL],
                    row[self.TEMPERATURE_OPER], row[self.PRESSURE_OPER], row[self.TEMPERATURE_DESIGN],
                    row[self.PRESSURE_DESIGN], row[self.TYPE], row[self.REV],'NULL', row[self.SUB_DIV_1],
                    row[self.SUB_DIV_2], row[self.SUB_DIV_3])
                table_list_pipe = Table.create_table(data_list, 'TbListPipe')
                try:
                    table_list_pipe.create_insert()
                except:
                    continue

    def import_reports(self, os_num, diretorio):
        #dirt = "P:\\SEA\\Reports\\OS-2121"

        list_dirt = (sorted(Path(diretorio).iterdir(), key=os_lib.path.getmtime))
        list_dirt_sort = list()
        len_dir = len(diretorio) + 1  # faço isso para ordernar o a lista pela data
        # ordenamento pela data.
        os = Table.create_table({'tb_os_num_os':os_num},'TbOsIntranet')

        for i in range(len(list_dirt)):
            try:
                list_dirt_sort.append(
                    str(list_dirt[i])[
                    len_dir:])  # list_dirt_sort.append(list_dirt[i].replace("C:\\Planejamento\\", ''))
            except:
                continue

        for arc in list_dirt_sort:  # pego a lista que foi ordenada la em cima e faço um for em cima dela
            pipe_part_empty = Table.create_table({},'TbPipePart')
            pipe_part_empty.update_status_pipe_zero(os.id)
            try:
                item = arc.split('-')[0]  # faço um split no nome do arquivo para verificar a data que ele foi gerado
            except:
                continue
            arquivo_dict = (Table.create_table({}, 'TbNameArc')).create_dict(os.id, arc)
            arquivo = Table.create_table(arquivo_dict, 'TbNameArc')
            if (item == 'RELATORIO_TUB') & (not arquivo.id):  # se o arquivo do report é de tubulação e ele ainda não foi inserido no banco então eu insiro
                print(arc)

                day = (arc.split('-')[-1]).split('.')[0]
                month = month_string_to_number(arc.split('-')[-2])
                year = arc.split('-')[-3]
                date = datetime(int(year), int(month), int(day), 0, 0, 0)
                date_initial = datetime(2020, 1, 3, 0, 0, 0)
                if (date > date_initial):
                    print((diretorio + "\\" + arc))  # "C:\Planejamento\RELATORIO_TUB-STAR-3-2020-Jan-7-.csv" RELATORIO_TUB-STAR-3-2020-Apr-1-

                    df = pd.read_csv((diretorio + "\\" + arc), encoding='latin-1', sep=";", header=0,
                                     error_bad_lines=False)
                    try:
                        mat = df[[self.STATUS, self.LINE, self.N_ISO_A1, self.PERSON, self.LAST_USER,
                                  self.REF]]  # seleciono so os campos que vou utilizar no arquivo
                        STT = self.STATUS
                    except KeyError:
                        try:
                            mat = df[[self.STATUS_2, self.LINE, self.N_ISO_A1, self.PERSON, self.LAST_USER, self.REF]]
                            STT = self.STATUS_2
                        except KeyError:
                            try:
                                mat = df[[self.STATUS_3, self.LINE, self.N_ISO_A1, self.PERSON, self.LAST_USER, self.REF]]
                                STT = self.STATUS_3
                            except:
                                continue
                    for index, row in mat.iterrows():
                        status = row[STT]  # seleciono o status
                        try:
                            N_A1 = str(row[self.N_ISO_A1].translate(
                                {ord(i): None for i in '\''}))  # função para tirar possiveis aspas que tenham
                        except AttributeError:
                            #arc_error_report(arc.split('.')[0], "/Linha corrompida")
                            continue
                        #TAG = line_2_tag(row[LINE], initials_To_name(row[PERSON], row[LAST_USER]), arc, status, date)

        #Select_id_from_os(2121)

class Workload:

    @staticmethod
    def insere_horas(id_num_os, id_cadastro_geral, horas, ano, semana):
        """
        Função para inserir o workload
        @param id_num_os: Numero do id da tabela  tb_os na intranet
        @param id_cadastro_geral: Numero do id da tabela tb_cadastro geral na intranet
        @param horas: Quantidade de horas em float
        @param ano: informação do ano INT
        @param semana: Informação da semana do numero da semana do ano INT
        """

        tb_period_data = (Table.create_table({},'TbPeriod')).create_dict(semana, ano)
        tb_period = Table.create_table(tb_period_data, 'TbPeriod')
        if not tb_period.id:
            tb_period.create_insert()
        tb_workload_data = (Table.create_table({},'TbWorkload')).create_dict(id_num_os, id_cadastro_geral, tb_period.id, horas)
        tb_workload = Table.create_table(tb_workload_data, 'TbWorkload')
        if not tb_workload.id:
            tb_workload.create_insert()

    @staticmethod
    def consulta_horas(id_num_os, id_cadastro_geral, horas, ano, semana):


        tb_period_data = (Table.create_table({}, 'TbPeriod')).create_dict(semana, ano)
        tb_period = Table.create_table(tb_period_data, 'TbPeriod')

        tb_workload_data = (Table.create_table({}, 'TbWorkload')).create_dict(id_num_os, id_cadastro_geral, tb_period.id, horas)
        tb_workload = Table.create_table(tb_workload_data, 'TbWorkload')
        print(tb_workload.id)
        return tb_workload.create_select()

if __name__ == '__main__':

    print(Workload.consulta_horas(1, 1, 8.0, 2021, 16))
    #tub = Tubulacao()
    #tub.import_reports(2121,r"\\192.168.1.249\eng\SEA\Reports\OS-2121")
    #tub.import_list(2121,r"E:\importacao\")

