from weba1.weba1.a1hub.tables import Table
from weba1.weba1.a1hub.class_a1hub.class_tub import Pipe
import pandas as pd

class Lmt():

    def __init__(self, path, num_os):

        self.__LMT_pg4_pipe = 0
        self.__LMT_pg4_code = 1
        self.__LMT_pg4_description = 2
        self.__LMT_pg4_un = 3
        self.__LMT_pg4_dimensions = 4
        self.__LMT_pg4_total_qly = 5
        self.__LMT_pg4_total_weight = 6
        df = pd.ExcelFile(path)
        Data_Frame = df.parse(4, skiprows=10)
        Data_Frame.fillna('NULL', inplace=True)
        self.__df = Data_Frame
        self.os_id = Table.create_table({'tb_os_num_os': num_os}, 'TbOsIntranet').id

    def import_lmt(self):

        for index, row in self.__df.iterrows():
            try:
                p = Pipe(row[self.__LMT_pg4_pipe], self.os_id)
            except ValueError:
                continue
            id_main, id_part = p.select_id_pipe()
            if id_part:
                lmt_data = Table.create_table({}, 'TbLmt').create_dict(id_part, row[self.__LMT_pg4_code], row[self.__LMT_pg4_description],
                                                                       row[self.__LMT_pg4_un], row[self.__LMT_pg4_dimensions],
                                                                       row[self.__LMT_pg4_total_qly], row[self.__LMT_pg4_total_weight])
                lmt = Table.create_table(lmt_data, 'TbLmt')
                lmt.create_insert()

if __name__ == '__main__':
    l = Lmt(r"E:\LMT\LMT-30-11-2020.xlsx", 2121)
    l.import_lmt()
