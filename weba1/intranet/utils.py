from .models import TbCadastroGeral, TbCgContrato
from a1hub.models import TbPerson
from django.db.models import Q
import pandas as pd
import  numpy as np
class Person:
  

    @staticmethod
    def initials_to_person(initials, login):

        tb_person = TbPerson.objects.filter(tb_per_initials=initials)
        len_person = len(tb_person)
        if not len_person:
            if '.' in login:
                login_split = login.split('.')

                tb_person = TbPerson.objects.filter(Q(tb_per_name__icontains=login_split[0]) & Q(tb_per_name__icontains=login_split[1]))
                len_person = len(tb_person)

                if not len_person:
                    return (None, login_split[0].capitalize() + ' ' + login_split[1].capitalize())
                else:
                    tb_person = tb_person[0]
                    return (tb_person, True)
            else:
                return (None ,None)
        else:
            tb_person = tb_person[0]

            return (tb_person, True)


    def get_list_person_all(self):
        """
        Função para retornar todas as pessoas ativas e com login na intranet
        @return: Dataframe() columns=[login, initials]
        """
        persons_intra = TbCgContrato.objects.filter(~Q(tb_cg_c_status=2))
        list_person_intra = persons_intra.values('tb_cg_c_id_cg__tb_cg_id')

        id_person_intra = [i['tb_cg_c_id_cg__tb_cg_id'] for i in list_person_intra]
        person_hub = TbPerson.objects.filter(tb_per_id_cg__in=id_person_intra)
        list_person_hub = person_hub.values('tb_per_id_ldap', 'tb_per_initials')
        dict_rename = {'tb_per_id_ldap': 'login', 'tb_per_initials': 'iniciais'}
        df = pd.DataFrame.from_records(list_person_hub)
        df = df.rename(columns=dict_rename)
        df = df.replace(to_replace='None', value=np.nan).dropna()
        return df
