from weba1.weba1.a1hub.tables import Table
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

tub = Tubulacao()
tub.import_report(2121,r"E:\\importacao\\")

