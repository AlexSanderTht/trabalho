import weba1.intranet.models as Table_int
from django.db.models import Q

class Person:

    def __init__(self, cpf):
        self.__data = {'tb_cg_cpf': cpf, 'tb_cg_nome':'NULL', 'tb_cg_iniciais':'NULL', 'tb_cg_id_login':'NULL'}
        self.__cg = Table_int.TbCadastroGeral(tb_cg_cpf=cpf)
        self.id = self.__cg.tb_cg_id
        self.cpf = cpf

        self.name = self.__cg.tb_cg_nome
        self.initials = self.__cg.tb_cg_iniciais
        self.uid = self.__cg.tb_cg_id_login

    def __str__(self):
        return self.name + '-' + self.initials + '-' + str(self.uid)

    def __eq__(self, Other_person):
        return self.cpf == Other_person.cpf

    @staticmethod
    def initials_to_cpf(initials, login):

        tb_cadastro_geral = Table_int.TbCadastroGeral.objects.filter(tb_cg_initials=initials)
        cpf = tb_cadastro_geral.tb_cg_cpf
        if not cpf:
            if '.' in login:
                login_split = login.split('.')

                tb_cadastro_geral = Table_int.TbCadastroGeral.objects.filter(Q(tb_cg_nome__contains=login_split[0]) & Q(tb_cg_nome__contains=login_split[1]))
                cpf = tb_cadastro_geral.tb_cg_cpf
                if not cpf:
                    return (login_split[0].capitalize() + ' ' + login_split[1].capitalize(),False)
                else:
                    return (cpf,True)
            else:
                return (None ,False)
        else:
            return (cpf, True)