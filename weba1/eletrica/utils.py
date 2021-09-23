import pandas
from .models import TbFuncaoGeral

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

def import_cargas(diretorio):
    diretorio = r'C:\temp\import_eletrica_JJD_LMSC.xlsx'
    dataframe = pandas.read_excel(diretorio, header=6, names=header)
    dataframe = dataframe.drop([0,1,2], axis=0)
    dataframe['tipo_funcao'] = [tipo_funcoes(i) for i in dataframe['funcao']]
    dataframe_alim = dataframe[(dataframe['tipo_funcao']=='ALIMENTACAO')]
    dataframe_sina = dataframe[(dataframe['tipo_funcao']=='ACESSORIO')]
    dataframe_aces = dataframe[(dataframe['tipo_funcao']=='SINAL')]
    for index, row in dataframe.iterrows():
        pass
        

