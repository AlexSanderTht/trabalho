from ldap3 import Server, Connection
from .ConfigsUser import *
from .models import UsuarioCadastroAtividades, UsuarioAdministrador, UsuarioRelatorios
def verify_usert(requests):
    # (fulano.tal, Fulano de Tal, geral)


    auth_ldap = UsuarioAD()
    pass_ldap = SenhaAD()
    username = requests.session.get('username')
    password = requests.session.get('password')
    print(username)
    if username and password:
            server = Server('ad.a1.ind.br', 3268)
            conn = Connection(server, f'CN={auth_ldap},OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', pass_ldap)
            conn.bind()
            # Obtém as informações da pessoa.
            conn.search(
                        search_base='DC=ad,DC=a1,DC=ind,DC=br',
                        search_filter=f'(&(objectClass=user)(!'
                                      f'(userAccountControl:1.2.840.113556.1.4.803:=2))(cn={username}))',
                        attributes=['cn', 'displayName', 'memberOf', 'DistinguishedName', 'initials'])
            dict_ldap = conn.entries[0].entry_attributes_as_dict
            user_info = (dict_ldap['cn'][0], dict_ldap['displayName'][0], dict_ldap['initials'][0], dict_ldap['memberOf'][0])
            conn.unbind()
            DN = conn.entries[0].distinguishedName
            conn = Connection(server, f'{DN}', password)
            if not conn.bind():
                conn.unbind()
                print("Dados Inválidos");
                return None
            else:
                 return user_info
    return ''



def RetornaUsuarios():
    auth_ldap = UsuarioAD()
    pass_ldap = SenhaAD()
    ArrRet = []
    server = Server('ad.a1.ind.br', 3268)
    conn = Connection(server, f'CN={auth_ldap},OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', pass_ldap)
    conn.bind()
    conn.search(
                search_base='DC=ad,DC=a1,DC=ind,DC=br',
                search_filter=f'(&(objectClass=user)(!'
                                      f'(userAccountControl:1.2.840.113556.1.4.803:=2)))',
                attributes=['cn', 'displayName', 'memberOf', 'DistinguishedName', 'initials', 'mail'])
    for us in conn.entries:
        dict_ldap = us.entry_attributes_as_dict
        if(dict_ldap['mail'] and dict_ldap['displayName'] and dict_ldap["cn"] and dict_ldap["initials"]):
            ArrRet.append({"Nome" : dict_ldap['displayName'][0], "Email" : dict_ldap['mail'][0], "Usuario":dict_ldap["cn"][0], "Iniciais": dict_ldap["initials"][0]})
    conn.unbind()
    ArrRet.sort(key=get_name)

    return ArrRet

def get_name(employee):
    return employee.get('Nome')

def PermissoesUser(user_info):
    context = {}
    context["UserName"] = user_info[1]
    context["UserA1"] = user_info[0]
    UsuariosConf = UsuarioCadastroAtividades.objects.all().filter(UsuarioLoginA1=user_info[0])
    if(len(UsuariosConf) > 0):
        context["UserCadastroAtividades"] = 1

    UsuariosADM = UsuarioAdministrador.objects.all().filter(UsuarioLoginA1=user_info[0])
    if (len(UsuariosADM) > 0):
        context["Admin"] = 1
        context["PermissaoRelatorios"] = 1
        context["UserCadastroAtividades"] = 1

    UsuariosRelat = UsuarioRelatorios.objects.all().filter(UsuarioLoginA1=user_info[0])
    if (len(UsuariosRelat) > 0):
        context["PermissaoRelatorios"] = 1

    context["Usuario"] = 1;
    return context
