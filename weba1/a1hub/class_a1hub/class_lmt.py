
from a1hub.models import TbServiceOrder, TbLmt
from tubulacao.utils import Pipe
import pandas as pd

class Lmt():

    def __init__(self, path, num_os):
        """
        Função para iniciar um objeto lmt, ele abre um arquivo de lmt e seleciona algumas colunas, cria um dataframe a
        partir desse excel
        @param path: str() uma string com o path do arquivo"c:\temp\arquivo.xml"
        @param num_os: str() string com o número da os desejada.
        """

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
        self.t_os = TbServiceOrder.objects.get(tb_so_num=num_os)

    def import_lmt(self):

        for index, row in self.__df.iterrows():
            try:
                p = Pipe(row[self.__LMT_pg4_pipe], self.t_os)
            except ValueError:
                continue
            tb_main, tb_part = p.select_id_pipe()
            if tb_part:
                lmt_data = TbLmt.objects.filter(tb_lmt_id_pp=tb_part, tb_lmt_code=row[self.__LMT_pg4_code], tb_lmt_description=row[self.__LMT_pg4_description],
                                                                       tb_lmt_un=row[self.__LMT_pg4_un], tb_lmt_dimension=row[self.__LMT_pg4_dimensions],
                                                                       tb_lmt_total_qty=row[self.__LMT_pg4_total_qly], tb_lmt_total_weght=row[self.__LMT_pg4_total_weight])
                if lmt_data:
                    lmt_data=lmt_data[0]
                    tb_lmt = TbLmt(tb_lmt_id=lmt_data.tb_lmt_id ,tb_lmt_id_pp=tb_part, tb_lmt_code=row[self.__LMT_pg4_code], tb_lmt_description=row[self.__LMT_pg4_description],
                                                                       tb_lmt_un=row[self.__LMT_pg4_un], tb_lmt_dimension=row[self.__LMT_pg4_dimensions],
                                                                       tb_lmt_total_qty=row[self.__LMT_pg4_total_qly], tb_lmt_total_weght=row[self.__LMT_pg4_total_weight])
                else:
                    tb_lmt = TbLmt(tb_lmt_id_pp=tb_part, tb_lmt_code=row[self.__LMT_pg4_code], tb_lmt_description=row[self.__LMT_pg4_description],
                                                                       tb_lmt_un=row[self.__LMT_pg4_un], tb_lmt_dimension=row[self.__LMT_pg4_dimensions],
                                                                       tb_lmt_total_qty=row[self.__LMT_pg4_total_qly], tb_lmt_total_weght=row[self.__LMT_pg4_total_weight])

                tb_lmt.save()


