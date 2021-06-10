from a1hub.models import TbServiceOrder
from .models import TbOsProjeto, TbArea, TbSubArea


class InputData:
    def __init__(self, num_os):
        pass


def return_tb_os(num_os, **kwargs):
    """
    Função para retornar TbServiceOrder e/ou atualizar a OS recebida, a atualização da OS só acontece se Kwargs é recebido
    @param num_os: Numero da Os
    @param kwargs: desc=str(), projeto=str(), cliente=str(), path=str(), uni_fabril=str(), caracter_tag=str(), cod_cliente=str()
    @return: Retorna TbServiceOrder
    """

    tb_os = TbServiceOrder.objects.filter(tb_so_num=num_os)  # pesquisa os no A1hub
    if tb_os:
        tb_os = tb_os[0]
        tb_os_pro = TbOsProjeto.objects.filter(tb_os_p_id_os=tb_os)  # pesquisa os no A1pro
        # caso não haja algum registro cria-se um registro com valores default
        if tb_os_pro:
            tb_os_pro = tb_os_pro[0]
        else:
            default = 'default'
            tb_os_pro = TbOsProjeto(tb_os_p_id_os=tb_os, tb_os_p_num=num_os, tb_os_p_desc=default,
                                    tb_os_p_projeto=default, tb_os_p_cliente=default, tb_os_p_path=default)
        tb_os_pro.save()
        # caso não haja kwargs retorna o tb_os_pro, se há kwargs atualiza os dados com os kwargs passados
        if not kwargs:
            return tb_os_pro
        else:
            for key, value in kwargs.items():

                if key == 'desc':
                    tb_os_pro.tb_os_p_desc = value
                elif key == 'projeto':
                    tb_os_pro.tb_os_p_projeto = value
                elif key == 'cliente':
                    tb_os_pro.tb_os_p_cliente = value
                elif key == 'path':
                    tb_os_pro.tb_os_p_path = value
                elif key == 'uni_fabril':
                    tb_os_pro.tb_os_p_uni_fabril = value
                elif key == 'caracter_tag':
                    tb_os_pro.tb_os_p_caracter_tag = value
                elif key == 'cod_cliente':
                    tb_os_pro.tb_os_p_cod_cliente = value
                elif key == 'uni_fabril':
                    tb_os_pro.tb_os_p_uni_fabril = value
            tb_os_pro.save()
            return tb_os_pro


def return_tb_area(tb_os_pro: TbOsProjeto, area, **kwargs):
    """
    Função para retornar a area TbArea e/ou criar um registro para aquela area
    @param tb_os_pro: objeto de TbOsProjeto
    @param area: str() nome da area
    @param kwargs: desc: str()
    @return: retorna TbArea
    """
    tb_area = TbArea.objects.filter(tb_area_id_os_p=tb_os_pro, tb_area_nome=area)
    if not tb_area:
        tb_area = TbArea(tb_area_id_os_p=tb_os_pro, tb_area_nome=area, tb_area_desc='default')
    else:
        tb_area = tb_area[0]
    tb_area.save()
    if kwargs:
        for key, value in kwargs.items():
            if key == 'desc':
                tb_area.tb_area_desc = value
        tb_area.save()
    return tb_area


def return_tb_sub_area(tb_area: TbArea, sub_area, **kwargs):
    """
    Função para retornar a area TbArea e/ou criar um registro para aquela area
    @param tb_os_pro: objeto de TbOsProjeto
    @param area: str() nome da area
    @param kwargs: desc: str()
    @return: retorna TbArea
    """
    tb_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area=tb_area, tb_sub_area_nome=sub_area)
    if not tb_sub_area:
        tb_sub_area = TbSubArea(tb_sub_area_id_area=tb_area, tb_sub_area_nome=sub_area, tb_sub_area_desc='default')
    else:
        tb_sub_area = tb_sub_area[0]
    tb_sub_area.save()
    if kwargs:
        for key, value in kwargs.items():
            if key == 'desc':
                tb_sub_area.tb_sub_area_desc = value
        tb_sub_area.save()
    return tb_sub_area

