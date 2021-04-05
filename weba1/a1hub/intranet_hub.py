from intranet.models import TbOs, TbCadastroGeral
from a1hub.models import TbServiceOrder, TbPerson
from ldap3 import Server, Connection

def intranet_to_hub_os():
    os_intra = TbOs.objects.all()

    for os in os_intra:
        t_service_order = TbServiceOrder(tb_so_id_os=os.tb_os_id, tb_so_num=os.tb_os_num_os,
                                         tb_so_type=os.tb_os_tipo, tb_so_open_date =os.tb_os_data_abertura,
                                         tb_so_status=os.tb_os_status)
        t_service_order.save()
        print(t_service_order.pk)

def intranet_to_hub_cg():
    tb_cg = TbCadastroGeral.objects.all()
    server = Server('ad.a1.ind.br', 3268)
    conn = Connection(server, 'CN=intranet,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Intranet%..')
    conn.bind()
    for p in tb_cg:

        if not p.tb_cg_id_login:
            uidnumb = 0
        else:
            uidnumb = p.tb_cg_id_login

        conn.search(
            search_base='CN=Users,DC=ad,DC=a1,DC=ind,DC=br',
            search_filter=f'(&(uidNumber={uidnumb}))',
            attributes=['sAMAccountName']
        )
        if not conn.entries:
            conn.search(
                search_base='OU=UsersFab,OU=A1,DC=ad,DC=a1,DC=ind,DC=br',
                search_filter=f'(&(uidNumber={uidnumb}))',
                attributes=['sAMAccountName']
            )
        if not conn.entries:
            t_per = TbPerson(tb_per_id_cg=p.tb_cg_id, tb_per_id_proth= None, tb_per_status=0,
                             tb_per_name=p.tb_cg_nome, tb_per_initials=p.tb_cg_iniciais, tb_per_gender=p.tb_cg_sexo,
                             tb_per_birthday= p.tb_cg_nascimento,tb_per_cpf= p.tb_cg_cpf)
        else:
            sAMAccountName = None
            for result in conn.entries:
                sAMAccountName = result.sAMAccountName.values[0]

            t_per = TbPerson(tb_per_id_cg=p.tb_cg_id, tb_per_id_proth=None, tb_per_status=0, tb_per_id_ldap=sAMAccountName,
                             tb_per_name=p.tb_cg_nome, tb_per_initials=p.tb_cg_iniciais, tb_per_gender=p.tb_cg_sexo,
                             tb_per_birthday=p.tb_cg_nascimento, tb_per_cpf=p.tb_cg_cpf)
        try:
            t_per.save()
        except:
            continue