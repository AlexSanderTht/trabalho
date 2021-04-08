from intranet.models import TbCadastroGeral
from a1hub.models import TbPerson
from django.db.models import Q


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
                    tb_person=tb_person[0]
                    return (tb_person,True)
            else:
                return (None ,None)
        else:
            tb_person = tb_person[0]

            return (tb_person, True)