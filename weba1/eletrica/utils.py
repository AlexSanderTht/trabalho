from a1hub.models import TbServiceOrder
from .models import (TbOsProjeto, TbArea, TbSubArea, TbTipoCabo, TbFuncaoOs, TbFuncaoGeral, TbStatus, TbAlimentador,
                     TbCarga, TbMotor, TbCargaAuxiliar)


class InputData:
    def __init__(self, num_os):
        pass


def return_tb_os(num_os, register=True, **kwargs):
    """
    Função para retornar TbServiceOrder e/ou atualizar a OS recebida, a atualização da OS só acontece se Kwargs é recebido
    @param num_os: Numero da Os
    @param kwargs: desc=str(), projeto=str(), cliente=str(), path=str(), uni_fabril=str(), caracter_tag=str(), cod_cliente=str()
    @param register: Paramentro para deletar registro caso register for False
    @return: Retorna TbServiceOrder
    """
    tb_os = TbServiceOrder.objects.get(tb_so_num=num_os)  # pesquisa os no A1hub
    tb_os_pro = TbOsProjeto.objects.filter(tb_os_p_id_os=tb_os)  # pesquisa os no A1pro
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


def return_tb_tipo_cabo(tipo_cabo, register=True, **kwargs):
    """
    Função para retornar a area TbTipoCabo e/ou criar um registro para aquela area
    @param tipo_cabo: str() nomde do cabo.
    @param kwargs: desc: str()
    @param register: Paramentro para deletar registro caso register for False
    @return: retorna TbTipoCabo
    """
    tb_tipo_cabo = TbTipoCabo.objects.filter(tb_tc_nome=tipo_cabo)
    if register:
        if not tb_tipo_cabo:
            tb_tipo_cabo = TbTipoCabo(tb_tc_nome=tipo_cabo, tb_tc_desc='default')
        else:
            tb_tipo_cabo = tb_tipo_cabo[0]
        tb_tipo_cabo.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_tipo_cabo.tb_tc_desc = value
            tb_tipo_cabo.save()
        return tb_tipo_cabo
    else:
        if tb_tipo_cabo:
            tb_tipo_cabo = tb_tipo_cabo[0]
            try:
                tb_tipo_cabo.delete()
                return True
            except:
                return False
    return False


def return_tb_funcao(tb_tipo_cabo: TbTipoCabo, tb_nome_func, register=True, **kwargs):
    """
    Função para retornar TbTipoCabo e/ou inserir um registro no banco de dados
    @param tb_tipo_cabo: obj() TbTipoCabo
    @param tb_nome_func: str() nome da função
    @param kwargs: {desc=dict()}
    @param register: Paramentro para deletar registro caso register for False
    @return: TbFuncaoGersal
    """
    tb_funcao = TbFuncaoGeral.objects.filter(tb_fg_is_tc=tb_tipo_cabo, tb_fg_nome=tb_nome_func)
    if register:
        if not tb_funcao:
            tb_funcao = TbFuncaoGeral(tb_fg_is_tc=tb_tipo_cabo, tb_fg_nome=tb_nome_func)
        else:
            tb_funcao = tb_funcao[0]
        tb_funcao.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_funcao.tb_fg_desc = value
            tb_funcao.save()
        return tb_funcao
    else:
        if tb_funcao:
            tb_funcao = tb_funcao[0]
            try:
                tb_funcao.delete()
                return True
            except:
                return False
    return False


def return_tb_funcao_os(tb_funcao: TbFuncaoGeral, tb_os_proj: TbOsProjeto, register=True):
    """
    Função para inserir em tb_funcao_os as informações de tb_funcao_geral para uma determinada Os
    @param tb_funcao: obj() instancia de TbFuncaoGeral
    @param tb_os_proj: obj() instância de TbOsProjeto
    @param register: Bool() variavel para informar se é para inserir ou deletar False -> delete, True -> insert
    @param register: Paramentro para deletar registro caso register for False
    @return: retorna um objeto de TbFuncaoOs ou um None caso seja deletado o registro
    """
    tb_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_fg=tb_funcao, tb_fos_id_os=tb_os_proj)
    if register:

        if tb_funcao_os:
            return tb_funcao_os[0]
        else:
            tb_funcao_os = TbFuncaoOs(tb_fos_id_fg=tb_funcao, tb_fos_id_os=tb_os_proj)
            tb_funcao_os.save(force_insert=True)
            return tb_funcao_os
    else:
        if tb_funcao_os:
            tb_funcao_os = tb_funcao_os[0]
            try:
                tb_funcao_os.delete()
                return True
            except:
                return False
    return False


def return_tb_status(nome, register=True, **kwargs):
    """
    Função para retornar Tbstatus ou para deletar o status criado.
    @param nome: str() Nome do status para a criação ou a busca
    @param register: Bool() booleano para diferenciar a inserção da deleção
    @param kwargs: {desc=descrição}
    @return: Retorna instância de TbStatus ou (True/False) caso register=False
    """
    tb_status = TbStatus.objects.filter(tb_stt_nome=nome)
    if register:
        if not tb_status:
            tb_status = TbStatus(tb_stt_nome=nome, tb_stt_desc='')
        else:
            tb_status = tb_status[0]
        tb_status.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_status.tb_stt_desc = value
            tb_status.save()
        return tb_status
    else:
        if tb_status:
            tb_status = tb_status[0]
            try:
                tb_status.delete()
                return True
            except:
                return False
    return False

def return_tb_alimentador(tb_subarea: TbSubArea, tb_func_os: TbFuncaoOs, nome_ali, tipo, register=True,  **kwargs):
    """
    Função para retornar Tbstatus ou para deletar o status criado.
    @param tb_subarea: instância de TbSubArea
    @param tb_func_os: instância de TbFuncaoOs
    @param nome_ali: str() é o nome do alimentador 'sequencial'
    @param tipo: str() 'TRAFO' ou 'PAINEL'
    @param register: bool(), padrão retorna uma instancia de TbAlimentador, caso False exclui o registro
    @param kwargs: {desc, fabricante, local_planta, rev, potencia, tensao, corrente, grau_protecao}
    @return: retorna uma instância de TbAlimentador ou (True/False) caso register=False
    """

    tb_ali = TbAlimentador.objects.filter(tb_ali_id_sub_area=tb_subarea, tb_ali_id_fos=tb_func_os, tb_ali_nome=nome_ali,
                                          tb_ali_tipo=tipo)
    if register:
        if not tb_ali:
            tb_ali = TbAlimentador(tb_ali_id_sub_area=tb_subarea, tb_ali_id_fos=tb_func_os, tb_ali_nome=nome_ali,
                                          tb_ali_tipo=tipo)
        else:
            tb_ali = tb_ali[0]
        tb_ali.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'status':
                    if isinstance(value, TbAlimentador):
                        tb_ali.tb_ali_id_stt = value
                elif key == 'desc':
                    tb_ali.tb_ali_desc = value
                elif key == 'fabricante':
                    tb_ali.tb_ali_fabricante = value
                elif key == 'local_planta':
                    tb_ali.tb_ali_local_planta = value
                elif key == 'rev':
                    tb_ali.tb_ali_rev = value
                elif key == 'potencia':
                    tb_ali.tb_ali_potencia = value
                elif key == 'tensao':
                    tb_ali.tb_ali_tensao = value
                elif key == 'corrente':
                    tb_ali.tb_ali_corrente = value
                elif key == 'grau_protecao':
                    tb_ali.tb_ali_grau_protecao = value
            tb_ali.save()
        return tb_ali
    else:
        if tb_ali:
            tb_ali = tb_ali[0]
            try:
                tb_ali.delete()
                return True
            except:
                return False
    return False


def return_tb_carga(tb_subarea: TbSubArea, tb_func_os: TbFuncaoOs, nome_carga, tipo, register=True,  **kwargs):
    """
    Função para retornar Tbstatus ou para deletar o status criado.
    @param tb_subarea: instância de TbSubArea
    @param tb_func_os: instância de TbFuncaoOs
    @param nome_ali: str() é o nome do alimentador 'sequencial'
    @param tipo: str() 'C-AUX' ou 'MOTOR'
    @param register: bool(), padrão retorna uma instancia de TbAlimentador, caso False exclui o registro
    @param kwargs: {fabricante, rev, potencia, tensao, corrente}
    @return: retorna uma instância de TbCarga ou (True/False) caso register=False
    """
    tb_carga = TbCarga.objects.filter(tb_carga_id_sub_area=tb_subarea, tb_carga_id_fos=tb_func_os, tb_carga_nome=nome_carga,
                                          tb_carga_tipo=tipo)
    if register:
        if not tb_carga:
            tb_carga = TbCarga(tb_carga_id_sub_area=tb_subarea, tb_carga_id_fos=tb_func_os, tb_carga_nome=nome_carga,
                                          tb_carga_tipo=tipo)
        else:
            tb_carga = tb_carga[0]
        tb_carga.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'status':
                    if isinstance(value, TbCarga):
                        tb_carga.tb_carga_id_stt = value
                elif key == 'fabricante':
                    tb_carga.tb_carga_fabricante = value
                elif key == 'rev':
                    tb_carga.tb_carga_rev = value
                elif key == 'potencia':
                    tb_carga.tb_carga_potencia = value
                elif key == 'tensao':
                    tb_carga.tb_carga_tensao = value
                elif key == 'corrente':
                    tb_carga.tb_carga_corrente = value
            tb_carga.save()
        return tb_carga
    else:
        if tb_carga:
            tb_carga = tb_carga[0]
            try:
                tb_carga.delete()
                return True
            except:
                return False
    return False


def return_carga_auxiliar(tb_carga: TbCarga, register=True, **kwargs):
    """
    Função para retornar Tbstatus ou para deletar o status criado.
    @param nome: str() Nome do status para a criação ou a busca
    @param register: Bool() booleano para diferenciar a inserção da deleção
    @param kwargs: {desc_en=descrição inglês, desc_pt = descrição português}
    @return: Retorna instância de TbStatus ou (True/False) caso register=False
    """
    tb_carga_aux = TbCargaAuxiliar.objects.filter(tb_ca_id_carga=tb_carga)
    if register:
        if not tb_carga_aux:
            tb_carga_aux = TbCargaAuxiliar(tb_ca_id_carga=tb_carga, tb_ca_desc='')
        else:
            tb_carga_aux = tb_carga_aux[0]
        tb_carga_aux.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_carga_aux.tb_ca_desc = value
            tb_carga_aux.save()
        return tb_carga_aux
    else:
        if tb_carga_aux:
            tb_carga_aux = tb_carga_aux[0]
            try:
                tb_carga_aux.delete()
                return True
            except:
                return False
    return False


def return_carcaca():
    pass


def return_tipo_partida():
    pass


def return_motor(tb_carga: TbCarga, register=True, **kwargs):
    pass