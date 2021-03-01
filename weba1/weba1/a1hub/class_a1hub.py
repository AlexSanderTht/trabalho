from ..a1hub.tables import Table
import numpy as np
import os
import pandas as pd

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

    def import_report(self, os_num, diretorio):
        list_dir = os.listdir(diretorio)
        for arc in list_dir:
            df = pd.read_csv(diretorio + arc, encoding='latin-1', sep=";", header=0, error_bad_lines=False)
            df  = df.fillna(value='NULL')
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


if __name__ == '__main__':
    Workload.insere_horas(1, 1, 8.0, 2021, 16)
    tub = Tubulacao()
    tub.import_report(2121,r"E:\\importacao\\")

