from .models import *
# **********************************************************************************************************************
#                          FUNÇÕES ATÓMICAS GERAL - Função atômica de uso recorrente.
# **********************************************************************************************************************
def search_type_equip_eletric(tag_equip, os_str):
    """
    Encontra o tipo de equipamento eletrico (origem ou destino)
    tipos: MO, PN, CA, TR, BR ou PNA.
    """
    return TbEquipEletric.objects.get(tb_eq_ele_tag=tag_equip, tb_eq_ele_id_os_p=search_id_area_os(os_str)).tb_eq_ele_tipo

def filter_type_equip_eletric(os_id, list_equip, filter_equip):
    """
    Função que filtra uma lista de destinos em termos de que tipo.
    """
    return [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id,
                                                                             tb_eq_ele_tag__in=list_equip,
                                                                             tb_eq_ele_tipo__in=filter_equip)]

def search_id_area_os(os_str, str_area=''):
    """
    Função que encontra o id da ordem de serviço e/ou da área.
    """
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os_str).tb_os_p_id
    if str_area:
        return os_id, TbArea.objects.filter(tb_area_nome=str_area, tb_area_id_os_p=os_id).first().tb_area_id
    else:
        return os_id

def search_major_review(tag_equip, os_id, area_id):
    """
    Função que encontra a maior revisão dado um equipamento elétrico.
    Args:
        tag_equip → String do tag do equipamento. (String)
        os_id → Inteiro primary-key da ordem de serviço. (Inteiro)
        area_id → Inteiro primary-key da área. (Inteiro)

    Returns:
        Retorna um inteiro que representa a maior revisão.
    """
    return TbRevisaoListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_id_area=area_id,
                                              tb_rev_lc_destino=tag_equip
                                              ).order_by('-tb_rev_lc_rev').values_list('tb_rev_lc_rev', flat=True).first()

def searh_choice_review():
    """
    Encontra a lista de equipamentos para uma revisão em específica.
    """
    pass

def search_ligacao_os(list_tuple_equip_id):
    """
    Função que verifica se uma lista de tuplas contém ligacões.
    Args:
        list_tuple_equip_id → Lista com elementos do tipo tupla, onde cada tupla é composta pelo id do equipamento
        e tag do equipamento. (Lista)
    Returns:
        list_equip_connected → Lista com elementos do tipo String apenas das tags. (String)
    """
    list_equip_connected = []
    for equip_id, equip_tag in list_tuple_equip_id:
        if TbLigacao.objects.filter(tb_lig_id_orig_eq_ele=equip_id):
            if equip_tag not in list_equip_connected:
                list_equip_connected.append(equip_tag)
    return list_equip_connected