from eletrica.models import TbTipoPartida, TbArea, TbStatus

def return_html_equips():
    """
    Função que retorna o template html do ambiente de equipamentos.
    Args:
        Não tem.
    Returns:
        template_name → Nome do template html. (String)
    """
    template_name = 'eletrica/equips.html'
    return template_name


def context_equips(os_str, area_str):
    """
    Função que retorna o contexto para o ambiente de equipamentos.
    Args:
        os_str → Número da ordem de serviço. (String)
        area_str → Número da área. (String)
    Returns:
        context → Dicionário com as seguintes chaves:
    """
    list_tipo_partida = [(i.tb_tp_nome, i.tb_tp_desc, i.tb_tp_tipo, i.pk) for i in TbTipoPartida.objects.all()]
    list_area_os = [obj_area.tb_area_nome for obj_area in TbArea.objects.filter(tb_area_id_os_p__tb_os_p_num=os_str)]
    list_all_status = {obj.pk: obj.tb_stt_nome for obj in TbStatus.objects.all()}
    context = {'OS': os_str, 'Area': area_str, 'TiposPartida': list_tipo_partida, 'List_Areas': list_all_status, 'AllStatus': list_area_os}
    return context