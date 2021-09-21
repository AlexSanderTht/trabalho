from __future__ import absolute_import, unicode_literals
from celery import shared_task, Task

from .models import Usuario
from a1hub.models import TbPerson, TbTool, TbToolAccess

@shared_task(bind=True, name='A1Flex.update_users')
def update_user_civil(self):
    """
    Task para atualizar a tabela Usuario da civil a partir da TbUser
    :return: str() -> resposta final
    """
    #  filtrando usuários do a1hub e da flexibilidade
    dict_user = TbToolAccess.objects.filter(tb_to_ac_id_tool__tb_tool_name='A1CIVAtividades').values(
        'tb_to_ac_id_per__tb_per_name'
        , 'tb_to_ac_id_per__tb_per_id_ldap').distinct()
    dict_person_civil = Usuario.objects.all().values('UsuarioLoginA1')
    #  criando listas auxiliares para ajudar no processo
    list_user_a1hub = list()
    list_user_civil = list()
    dict_user_a1hub = dict()
    #  tranformando o que foi buscado na civil em lista para posterior comparação
    for index, value in enumerate(dict_person_civil):
        list_user_civil.append(value['UsuarioLoginA1'])
    #  tranformando o que foi buscado na civil em lista para posterior comparação
    for index, value in enumerate(dict_user):
        list_user_a1hub.append(value['tb_to_ac_id_per__tb_per_id_ldap'])
        dict_user_a1hub[value['tb_to_ac_id_per__tb_per_id_ldap']] = value['tb_to_ac_id_per__tb_per_name']
    # criando função para tirar nulos das listas
    remove_null = lambda v: list(filter(lambda z: z is not None, v))
    set_civil = set(remove_null(list_user_civil)) #criando set da civil
    set_hub = set(remove_null(list_user_a1hub))# criando set do a1hub

    delete_items = set_civil.difference(set_hub) # achando itens para deletar
    add_items = set_hub.difference(set_civil) # achando itens para adicionar

    if add_items:# se a lista não estiver vazia então adiciona os itens
        for items in add_items:
            user = Usuario(Nome=dict_user_a1hub[items], UsuarioLoginA1=items)
            user.save()

    if delete_items:# se a lista não estiver vazia então exclui os itens
        for items in delete_items:
            user = Usuario.objects.get(UsuarioLoginA1=items)
            user.delete()

    return "Lista atualizada!"