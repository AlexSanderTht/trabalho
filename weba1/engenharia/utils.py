from weba1.a1hub.models import TbServiceOrder, TbPdmsPerson, TbPdmsProject, TbPdmsStatus
from os import path as ospath, listdir


class DatasPdms:
    def __init__(self, diretorio):
        self.dir = diretorio

    def open_arch(self):
        for paths in listdir(self.dir):
            for arq in listdir(self.dir + '\\' + paths):
                arquivo = open(self.dir + '\\' + paths + '\\' + arq)
                for lines in arquivo.readlines():
                    name, data_enter, save_work = lines.split(';')
                    num_so = ''
                    if paths == 'PDG':
                        num_so = 2211
                    if paths == 'WET':
                        num_so = 2094
                    if paths == 'CIR':
                        num_so = 2202
                    if paths == 'APG':
                        num_so = 2180
                    if paths == 'BAR':
                        num_so = 2113
                    if paths == 'BCI':
                        num_so = 2202
                    if paths == 'CBL':
                        num_so = 2193
                    if paths == 'MAA':
                        num_so = 2093
                    if paths == 'MTR':
                        num_so = 'SEA'
                    if paths == 'RCB':
                        num_so = 2121
                    if paths == 'KPA':
                        num_so = 'COMERCIAL'
                    if paths == 'KLA':
                        num_so = 'SEA'
                    if paths == 'AEC' or name == 'sea.systems':
                        num_so = 'SEA'
                    if paths == 'XYZ':
                        num_so = 'SEA'
                    print(data_enter)
                    print(save_work)
                    self.register_datas_tb_project(num_so, paths)

    def register_datas_tb_project(self, d2, d3):
        if type(d2) == str:
            reg_tb_proj = TbPdmsProject(tb_pdms_project_nome=d2, tb_pdms_project_initials=d3)
            reg_tb_proj.save()
            print("Dados salvos com sucesso")
        else:
            search_fk = TbServiceOrder.objects.filter(tb_so_num=d2)
            if not search_fk:
                print("Não encontramos uma OS com esse numero")
            else:
                obj = search_fk[0]
                reg_tb_proj = TbPdmsProject(tb_pdms_project_id_so=obj, tb_pdms_project_initials=d3)
                reg_tb_proj.save()
                print("Dados salvos com sucesso")





