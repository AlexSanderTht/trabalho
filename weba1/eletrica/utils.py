import pandas
from .models import TbFuncaoGeral, TbOsProjeto, TbArea, TbSubArea
from a1hub.models import TbServiceOrder
from pandas import DataFrame

def return_tb_os(num_os, register=True, **kwargs):
    """
    Função para retornar TbServiceOrder e/ou atualizar a OS recebida, a atualização da OS só acontece se Kwargs é recebido
    @param num_os: Número da Os
    @param kwargs: desc=str(), projeto=str(), cliente=str(), path=str(), uni_fabril=str(), caracter_tag=str(), cod_cliente=str()
    @param register: Paramentro para deletar registro caso register for False
    @return: Retorna TbServiceOrder
    """

    tb_os = TbServiceOrder.objects.get(tb_so_num=num_os)  # pesquisa os no A1hub
    tb_os_pro = TbOsProjeto.objects.filter(tb_os_p_id_os=tb_os.pk)  # pesquisa os no A1pro
    # caso não haja algum registro cria-se um registro com valores default
    if register:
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
    else:
        if tb_os_pro:
            tb_os_pro = tb_os_pro[0]
            try:
                tb_os_pro.delete()
                return True
            except:
                return False

    return False


def return_tb_area(tb_os_pro: TbOsProjeto, area, register=True, **kwargs):
    """
    Função para retornar a area TbArea e/ou criar um registro para aquela area
    @param tb_os_pro: objeto de TbOsProjeto
    @param area: str() nome da area
    @param kwargs: desc: str()
    @param register: Paramentro para deletar registro caso register for False
    @return: retorna TbArea
    """
    tb_area = TbArea.objects.filter(tb_area_id_os_p=tb_os_pro, tb_area_nome=area)
    if register:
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
    else:
        if tb_area:
            tb_area = tb_area[0]
            try:
                tb_area.delete()
                return True
            except:
                return False
    return False


def return_tb_sub_area(tb_area: TbArea, sub_area, register=True, **kwargs):
    """
    Função para retornar a area TbArea e/ou criar um registro para aquela area
    @param tb_os_pro: objeto de TbOsProjeto
    @param area: str() nome da area
    @param kwargs: desc: str()
    @param register: Paramentro para deletar registro caso register for False
    @return: retorna TbArea
    """
    tb_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area=tb_area, tb_sub_area_nome=sub_area)
    if register:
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
    else:
        if tb_sub_area:
            tb_sub_area = tb_sub_area[0]
            try:
                tb_sub_area.delete()
                return True
            except:
                return False
    return False


header = ['id', 'area', "sub_area", 'tag_projeto', 'tag_cliente', 'tipo_carga', 'funcao', 'desc_pt', 'desc_en', 'fluxograma',
 'grau_protecao', 'detalhe_tipico', 'localizacao', 'status', 'pot_kw', 'pot_kva', 'pot_cv', 'corrente', 'tensao',
 'fp', 'n', 'rpm', 'n_polos', 'grau_protecao', 't_rotor', "carcaca", 'tipo_partida', 'tipo_motor', 'forma_constru',
 'fabricante', 'fornecedor', 'grau_protecao', 'tag_alimentador', 'tipo_alimentador', 'tensao_alimentador_trf',
 'cub_gav_saida', 'cub_gav_ent', 'tipo_sinal', 'acessorio', 'obs', 'ver']

def tipo_funcoes(funcao):
    ret_funcao = TbFuncaoGeral.objects.filter(tb_fg_nome=funcao)
    if ret_funcao:
        ret_funcao = ret_funcao[0]
        value = ret_funcao.tb_fg_tipo
    else:
        value = None
    return value

def import_cargas(diretorio, os):
    ob_os = TbOsProjeto.objects.filter(tb_os_p_num=os)

    if  ob_os:
        ob_os = ob_os[0]
    else:
        return False

    diretorio = r'C:\temp\import_eletrica_JJD_LMSC.xlsx'
    dataframe = pandas.read_excel(diretorio, header=6, names=header)
    dataframe = dataframe.drop([0,1,2], axis=0)
    dataframe['tipo_funcao'] = [tipo_funcoes(i) for i in dataframe['funcao']]
    dataframe['os'] = []
    dataframe_alim = dataframe[(dataframe['tipo_funcao']=='ALIMENTACAO')]
    dataframe_sina = dataframe[(dataframe['tipo_funcao']=='ACESSORIO')]
    dataframe_aces = dataframe[(dataframe['tipo_funcao']=='SINAL')]
    dataframe_no_func = dataframe[(dataframe['tipo_funcao'] == None)]
    check_limentacao(dataframe_alim)
    for index, row in dataframe.iterrows():
        pass

def check_conection():
    pass

def check_tag_id(row):

    print(row)
    pass

def check_limentacao(data_alim: DataFrame):

    for index, row in data_alim.iterrows():
        check_tag_id(row)
        pass

    pass



