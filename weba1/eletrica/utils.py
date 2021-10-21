import pandas
from .models import TbFuncaoGeral, TbOsProjeto, TbArea, TbSubArea, TbEquipEletric, TbNetlist, TbFuncaoOs
from a1hub.models import TbServiceOrder
from pandas import DataFrame
from .models import (TbOsProjeto, TbArea, TbSubArea, TbTipoCabo, TbFuncaoOs, TbFuncaoGeral, TbStatus,
                     TbSinais, TbSinaisOs, TbAcessorios, TbAcessoriosOs, TbCarcaca, TbTipoPartida, TbGav,
                     TbSinalCarga, TbAcessorioCarga, TbIoTrafo, TbCub, TbInfoMotor, TbProblemStatusPro)
import pandas as pd
from os import path as ospath
from openpyxl import load_workbook

def return_list(tb, info=None):
    """
    Função que retorna as listas para completar os comboboxes com inputs no front-end.
    @param tb: str
        Tabela para pesquisa, enviado por AJAX diretamente do front-end em função da entrybox que o usuário selecionou
    @param info: str (opcional)
        String do item pré-selecionado para revisão completa dos dados
    @return: list
        Lista com os atributos da os em questão
    """
    # Houve a tentativa de estruturar em forma de dicionário, contudo ao criar com as queries, ele chamava as funções
    if tb == 'TbOsProjeto':
        return [str(os.tb_os_p_num) for os in TbOsProjeto.objects.all()]
    elif tb == 'TbArea':
        qr = TbArea.objects.filter(tb_area_id_os_p=TbOsProjeto.objects.filter(tb_os_p_num=info).first().pk)
        return [str(area.tb_area_nome) for area in qr]
    elif tb == 'TbSubArea':
        qr = TbSubArea.objects.filter(tb_sub_area_id_area=TbArea.objects.filter(tb_area_nome=info).first().pk)
        return [str(subarea.tb_sub_area_nome) for subarea in qr]
    elif tb == 'TbStatus':
        qr = TbStatus.objects.objects.all()
        return [str(status.tb_stt_nome) for status in qr]
    elif tb == 'TbTipoPartida':
        qr = TbTipoPartida.objects.objects.all()
        return [str(tipo.tb_tp_nome) for tipo in qr]
    else:
        return ['erro', f'A tabela {tb} não foi encontrada!']


def selected_opt(tb, val):
    """
    Função que realiza pesquisas em função do item selecionado pelo usuário no front-end
    @param tb: str
        Tabela para pesquisa, enviado por AJAX diretamente do front-end em função da entrybox que o usuário selecionou
    @param val: str
        Valor selecionado pelo usuário
    @return: list
        Lista com os atributos da os em questão
    """
    if tb == 'TbOsProjeto':
        return [os for os in TbOsProjeto.objects.filter(tb_os_p_num=val)]
    elif tb == '':
        return [os.tb_os_p_num for os in TbOsProjeto.objects.filter()]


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


def return_tb_funcao(tb_nome_func, tipo, register=True, only_data=False, **kwargs):  # alterar docstring posteriormente.
    """
    Função para retornar TbTipoCabo e/ou inserir um registro no banco de dados
    @param tb_tipo_cabo: obj() TbTipoCabo
    @param tipo: ''
    @param tb_nome_func: str() nome da função
    @param kwargs: {desc=dict()}
    @param register: Paramentro para deletar registro caso register for False
    @return: TbFuncaoGersal
    @param only_data:

    """
    tb_funcao = TbFuncaoGeral.objects.filter(tb_fg_nome=tb_nome_func)
    if register:
        if not tb_funcao:
            tb_funcao = TbFuncaoGeral(tb_fg_nome=tb_nome_func, tb_fg_tipo=tipo)
            if only_data:
                return None
        else:
            tb_funcao = tb_funcao[0]
            if only_data:
                return tb_funcao
        tb_funcao.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_funcao.tb_fg_desc = value
                if key == 'tipo_cabo':
                    tb_funcao.tb_fg_is_tc = value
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


def return_tb_funcao_os(tb_funcao: TbFuncaoGeral, tb_os_proj: TbOsProjeto, register=True,
                        only_data=False):  # aterar docstring
    """
    Função para inserir em tb_funcao_os as informações de tb_funcao_geral para uma determinada Os
    @param tb_funcao: obj() instancia de TbFuncaoGeral
    @param tb_os_proj: obj() instância de TbOsProjeto
    @param register: Bool() variavel para informar se é para inserir ou deletar False -> delete, True -> insert
    @param register: Paramentro para deletar registro caso register for False
    @return: retorna um objeto de TbFuncaoOs ou um None caso seja deletado o registro
    @param only_data:
    """
    if not tb_funcao:
        return None
    if not tb_os_proj:
        return None

    tb_funcao_os = TbFuncaoOs.objects.filter(tb_fos_id_fg=tb_funcao, tb_fos_id_os=tb_os_proj)
    if register:

        if tb_funcao_os:
            return tb_funcao_os[0]
        else:
            if only_data:
                return None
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


def return_tb_sinais(nome_sinal, register=True, **kwargs):
    """
    Função para retornar TbSinais ou para deletar o status criado.
    @param nome_sinal: str() nome do sinal
    @param register: Bool() booleano para diferenciar a inserção da deleção
    @param kwargs: {desc: 'descrição dos sinais', tipo_cabo: 'instancia de TbTipoCabo'}
    @return: TbTipoCabo ou status da deleção, depende de register
    """
    tb_sinal = TbSinais.objects.filter(tb_sinais_nome=nome_sinal)
    if register:
        if not tb_sinal:
            tb_sinal = TbSinais(tb_sinais_nome=nome_sinal)
        else:
            tb_sinal = tb_sinal[0]
        tb_sinal.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_sinal.tb_sinais_desc = value
                if key == 'tipo_cabo':
                    if isinstance(value, TbTipoCabo):
                        tb_sinal.tb_sinais_id_tc = value
            tb_sinal.save()
        return tb_sinal
    else:
        if tb_sinal:
            tb_sinal = tb_sinal[0]
            try:
                tb_sinal.delete()
                return True
            except:
                return False
    return False


def return_tb_sinais_os(tb_sinais: TbSinais, tb_os: TbOsProjeto, register=True):
    """
    Função para retornar TbSinaisOs ou para deletar o status criado.
    @param tb_sinais: obj() TbSinais
    @param tb_os: obj() TbOsProjeto
    @param register: Bool() booleano para diferenciar a inserção da deleção
    @return: obj() TbSinaisOs
    """
    tb_sinal_os = TbSinaisOs.objects.filter(tb_sos_id_sinais=tb_sinais, tb_sos_id_os_p=tb_os)
    if register:

        if tb_sinal_os:
            return tb_sinal_os[0]
        else:
            tb_sinal_os = TbSinaisOs(tb_sos_id_sinais=tb_sinais, tb_sos_id_os_p=tb_os)
            tb_sinal_os.save(force_insert=True)
            return tb_sinal_os
    else:
        if tb_sinal_os:
            tb_sinal_os = tb_sinal_os[0]
            try:
                tb_sinal_os.delete()
                return True
            except:
                return False
    return False


def return_tb_acessorios(nome_acessorio, register=True, **kwargs):
    """
    Função para retornar TbAcessorio ou para deletar o status criado.
    @param nome_acessorio: str() nome do acessorio
    @param register: Bool() booleano para diferenciar a inserção da deleção
    @param kwargs: {desc: 'descrição dos sinais', tipo_cabo: 'instancia de TbTipoCabo'}
    @return: obj() TbAcessorios
    """
    tb_acessorios = TbAcessorios.objects.filter(tb_acess_nome=nome_acessorio)
    if register:
        if not tb_acessorios:
            tb_acessorios = TbAcessorios(tb_acess_nome=nome_acessorio)
        else:
            tb_acessorios = tb_acessorios[0]
        tb_acessorios.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_acessorios.tb_acess_desc = value
                if key == 'tipo_cabo':
                    if isinstance(value, TbTipoCabo):
                        tb_acessorios.tb_acess_id_tc = value
            tb_acessorios.save()
        return tb_acessorios
    else:
        if tb_acessorios:
            tb_acessorios = tb_acessorios[0]
            try:
                tb_acessorios.delete()
                return True
            except:
                return False
    return False


def return_tb_acessorios_os(tb_acessorios: TbAcessorios, tb_os: TbOsProjeto, register=True):
    """
    Função para retornar TbAcessorio ou para deletar o status criado.
    @param tb_acessorios: obj() TbAcessorios
    @param tb_os: ob() TbOsProjeto
    @param register: Bool() booleano para diferenciar a inserção da deleção
    @return: obj() TbAcessoriosOs
    """
    tb_acessorio_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_acess=tb_acessorios, tb_acess_os_id_os_p=tb_os)
    if register:

        if tb_acessorio_os:
            return tb_acessorio_os[0]
        else:
            tb_acessorio_os = TbAcessoriosOs(tb_acess_os_id_acess=tb_acessorios, tb_acess_os_id_os_p=tb_os)
            tb_acessorio_os.save(force_insert=True)
            return tb_acessorio_os
    else:
        if tb_acessorio_os:
            tb_acessorio_os = tb_acessorio_os[0]
            try:
                tb_acessorio_os.delete()
                return True
            except:
                return False
    return False


def return_tb_carcaca(desc_bsp, desc_metrica, register=True):
    """
    Função para retornar a TbCarcaca
    @param desc_bsp: str() descrição bps
    @param desc_metrica: str() descrição metrica
    @param register: bool(), padrão retorna uma instancia de TbCarcaca, caso False exclui o registro
    @return:
    """
    tb_carcaca = TbCarcaca.objects.filter(tb_carcaca_desc_bsp=desc_bsp, tb_carcaca_desc_metrica=desc_metrica)


def return_tb_netlist(EquipOrig: TbEquipEletric, EquipDest: TbEquipEletric, Funcao: TbFuncaoOs, register=True, **kwargs):

    tb_netlist = TbNetlist.objects.filter(tb_net_id_orig_eq_ele=EquipOrig, tb_net_id_dest_eq_ele=EquipDest, tb_net_id_fos=Funcao)
    if register:
        if tb_netlist:
            tb_netlist = tb_netlist[0]
        else:
            tb_netlist = TbNetlist(tb_net_id_orig_eq_ele=EquipOrig, tb_net_id_dest_eq_ele=EquipDest, tb_net_id_fos=Funcao, tb_net_tipo='MO')
            tb_netlist.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc_pt':
                    tb_netlist.tb_net_desc_pt = value
                elif key == 'desc_en':
                    tb_netlist.tb_net_desc_en = value
                elif key == 'pot_kw':
                    tb_netlist.tb_net_porencia_kw = value
                elif key == 'pot_kva':
                    tb_netlist.tb_net_porencia_kva = value
                elif key == 'pot_cv':
                    tb_netlist.tb_net_porencia_cv = value
                elif key == 'corrente':
                    tb_netlist.tb_net_corrente = value
                elif key == 'tensao' and value:
                    tb_netlist.tb_net_tensao = value[0]
                elif key == 'fp':
                    tb_netlist.tb_net_fp = value
                elif key == 'tipo_carga':
                    tb_netlist.tb_net_tipo = value
                elif key == 'gav_orig':
                    if isinstance(value, TbGav):
                        tb_netlist.tb_net_id_orig_gav = value
                elif key == 'gav_dest':
                    if isinstance(value, TbGav):
                        tb_netlist.tb_net_id_dest_gav = value
                elif key == 'sinal_equip':
                    if isinstance(value, TbSinalCarga):
                        tb_netlist.tb_net_id_orig_sinal_c = value
                elif key == 'acessorio_equip':
                    if isinstance(value, TbAcessorioCarga):
                        tb_netlist.tb_net_id_orig_ace_c = value
            tb_netlist.save()

        return tb_netlist
    else:
        if tb_netlist:
            tb_netlist = tb_netlist[0]
            try:
                tb_netlist.delete()
                return True
            except:
                return False
    return False


def return_tb_acessorio_carga(EquipEle: TbEquipEletric, AcessOs: TbAcessoriosOs, register=True, **kwargs):

    tb_acessorio_carga = TbAcessorioCarga.objects.filter(tb_ace_c_id_eq_ele=EquipEle, tb_ace_c_id_acess_os=AcessOs)
    if register:
        if tb_acessorio_carga:
            tb_acessorio_carga = tb_acessorio_carga[0]
        else:
            tb_acessorio_carga = TbAcessorioCarga(tb_ace_c_id_eq_ele=EquipEle, tb_ace_c_id_acess_os=AcessOs)
            tb_acessorio_carga.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'pot_kw':
                    tb_acessorio_carga.tb_ace_c_porencia_kw = value
                elif key == 'pot_kva':
                    tb_acessorio_carga.tb_ace_c_porencia_kva = value
                elif key == 'pot_cv':
                    tb_acessorio_carga.tb_ace_c_porencia_cv = value
                elif key == 'corrente':
                    tb_acessorio_carga.tb_ace_c_corrente = value
                elif key == 'tensao':
                    tb_acessorio_carga.tb_ace_c_tensao = value
            tb_acessorio_carga.save()

            return tb_acessorio_carga
    else:
        if tb_acessorio_carga:
            tb_acessorio_carga = tb_acessorio_carga[0]
            try:
                tb_acessorio_carga.delete()
                return True
            except:
                return False
    return False


def return_tb_sinal_carga(EquipEle: TbEquipEletric, SinalOs: TbSinaisOs, register=True, **kwargs):

    tb_sinal_carga = TbSinalCarga.objects.filter(tb_sinal_c_id_eq_ele=EquipEle, tb_sinal_c_id_sos=SinalOs)
    if register:
        if tb_sinal_carga:
            return tb_sinal_carga[0]
        else:
            tb_sinal_carga = TbSinalCarga(tb_sinal_c_id_eq_ele=EquipEle, tb_sinal_c_id_sos=SinalOs)
            tb_sinal_carga.save()
            return tb_sinal_carga
    else:
        if tb_sinal_carga:
            tb_sinal_carga = tb_sinal_carga[0]
            try:
                tb_sinal_carga.delete()
                return True
            except:
                return False
    return False


def return_tb_equip_eletric(SubArea: TbSubArea, TagEquip, TipoEquip, register=True, plan_inport=False, **kwargs):
    tb_status = TbStatus.objects.get(tb_stt_nome='PR')
    tb_equip = TbEquipEletric.objects.filter(tb_eq_ele_id_sub_area=SubArea, tb_eq_ele_tag=TagEquip)
    previo = 0
    if register:
        if tb_equip:
            previo = 1
            tb_equip = tb_equip[0]
        else:
            tb_equip = TbEquipEletric(tb_eq_ele_id_sub_area=SubArea, tb_eq_ele_tag=TagEquip, tb_eq_ele_id_stt=tb_status, tb_eq_ele_tipo=TipoEquip)
            tb_equip.save()

        if plan_inport and previo:
            tensao_previa = tb_equip.tb_eq_ele_tensao
            tensao_atual = kwargs['tensao']


            if tensao_atual:
                tensao_atual = tensao_atual[0]

            if tensao_previa:
                if tensao_atual:
                    if float(tensao_atual) < float(tensao_previa):
                        return tb_equip
                else:
                    return tb_equip

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc_pt':
                    tb_equip.tb_eq_ele_desc_pt = value
                elif key == 'desc_en':
                    tb_equip.tb_eq_ele_desc_en = value
                elif key == 'fluxograma':
                    tb_equip.tb_eq_ele_fluxograma = value
                elif key == 'localizacao':
                    tb_equip.tb_eq_ele_local_planta = value
                elif key == 'pot_kw':
                    tb_equip.tb_eq_ele_potencia_kw = value
                elif key == 'pot_kva':
                    tb_equip.tb_eq_ele_potencia_kva = value
                elif key == 'pot_cv':
                    tb_equip.tb_eq_ele_potencia_cv = value
                elif key == 'corrente':
                    tb_equip.tb_eq_ele_corrente = value
                elif key == 'tensao':
                    if TipoEquip == 'TR' and value:
                        for i, vl in enumerate(value):
                            if i == 0:
                                return_tb_io_trafo(tb_equip, vl, 'IN')
                            else:
                                return_tb_io_trafo(tb_equip, vl, 'OUT')
                        tb_equip.tb_eq_ele_tensao = value[0]
                elif key == 'fp':
                    tb_equip.tb_eq_ele_fp = value
                elif key == 'n':
                    tb_equip.tb_eq_ele_rendimento = value
                elif key == 'forma_constru':
                    tb_equip.tb_eq_ele_forma_construtiva = value
                elif key == 'fabricante':
                    tb_equip.tb_eq_ele_fabricante = value
                elif key == 'fornecedor':
                    tb_equip.tb_eq_ele_fornecedor = value
                elif key == 'grau_protecao':
                    tb_equip.tb_eq_ele_grau_protecao = value
                elif key == 'obs':
                    tb_equip.tb_eq_ele_obs = value
                elif key == 'rev':
                    tb_equip.tb_eq_ele_rev = value
                elif key == 'status':
                    if isinstance(value, TbStatus):
                        tb_equip.tb_eq_ele_id_stt = value
                elif key == 'tipo_carga':
                    if value=='MO' or  value == 'PN' or value == 'CA' or value=='TR':
                        print(tb_equip)
                        tb_equip.tb_eq_ele_tipo = value
                    else:
                        print(value)
            tb_equip.save()

        return tb_equip
    else:
        if tb_equip:
            tb_equip = tb_equip[0]
            try:
                tb_equip.delete()
                return True
            except:
                return False
    return False


def return_tb_io_trafo(Equip: TbEquipEletric, tensao, tipo_conexao, register=True):
    tb_io_trafo = TbIoTrafo.objects.filter(tb_io_trf_id_eq_ele=Equip, tb_io_trf_tensao=tensao, tb_io_trf_tipo=tipo_conexao)
    if register:
        if tb_io_trafo:
            return tb_io_trafo[0]
        else:
            tb_io_trafo = TbIoTrafo(tb_io_trf_id_eq_ele=Equip, tb_io_trf_tensao=tensao, tb_io_trf_tipo=tipo_conexao)
            tb_io_trafo.save()
            return tb_io_trafo
    else:
        if tb_io_trafo:
            tb_io_trafo = tb_io_trafo[0]
            try:
                tb_io_trafo.delete()
                return True
            except:
                return False
    return False

def return_tb_motor(Equip: TbEquipEletric, register=True, **kwargs):
    tb_motor = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=Equip)
    if register:
        if tb_motor:
            tb_motor = tb_motor[0]
        else:
            tb_motor = TbInfoMotor(tb_info_motor_id_eq_ele=Equip)
            tb_motor.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'tipo_partida':
                    if isinstance(value, TbTipoPartida):
                        tb_motor.tb_info_motor_id_tp = value
                elif key == 'n_polos':
                    tb_motor.tb_info_motor_npolos = value
                elif key == 'ip_in':
                    tb_motor.tb_info_motor_ip_in = value
                elif key == 't_rotor':
                    tb_motor.tb_info_motor_tipo_rotor = value
                elif key == 'tipo_motor':
                    tb_motor.tb_info_motor_tipo_motor = value
                elif key == 'carcaca':
                    if isinstance(value, TbTipoPartida):
                        tb_motor.tb_info_motor_id_carcaca = value
                elif key == 'rpm':
                    tb_motor.tb_info_motor_rotacao = value
            tb_motor.save()

        return tb_motor
    else:
        if tb_motor:
            tb_motor = tb_motor[0]
            try:
                tb_motor.delete()
                return True
            except:
                return False
    return False
    pass

def return_tb_cub(Equip: TbEquipEletric, nome_cubiculo, register=True):

    tb_cub = TbCub.objects.filter(tb_cub_id_eq_ele=Equip, tb_cub_nome=nome_cubiculo)
    if register:
        if tb_cub:
            return tb_cub[0]
        else:
            tb_cub = TbCub(tb_cub_id_eq_ele=Equip, tb_cub_nome=nome_cubiculo)
            tb_cub.save()
            return tb_cub
    else:
        if tb_cub:
            tb_cub = tb_cub[0]
            try:
                tb_cub.delete()
                return True
            except:
                return False
    return False


def return_tb_gav(Cub: TbCub, nome_gaveta, register=True):

    tb_gav = TbGav.objects.filter(tb_gav_id_cub=Cub, tb_gav_nome=nome_gaveta)
    if register:
        if tb_gav:
            return tb_gav[0]
        else:
            tb_gav = TbGav(tb_gav_id_cub=Cub, tb_gav_nome=nome_gaveta)
            tb_gav.save()
            return tb_gav
    else:
        if tb_gav:
            tb_gav = tb_gav[0]
            try:
                tb_gav.delete()
                return True
            except:
                return False
    return False

header = ['id', 'area', "sub_area", 'tag_projeto', 'tag_cliente', 'tipo_carga', 'funcao', 'desc_pt', 'desc_en',
          'fluxograma', 'detalhe_tipico', 'localizacao', 'status', 'pot_kw', 'pot_kva', 'pot_cv', 'corrente', 'tensao',
          'fp', 'n', 'rpm', 'n_polos', 'ip_in', 't_rotor', "carcaca", 'tipo_partida', 'tipo_motor', 'forma_constru',
          'fabricante', 'fornecedor', 'grau_protecao', 'tag_alimentador', 'tipo_alimentador', 'tensao_alimentador_trf',
          'cub_gav_saida', 'cub_gav_ent', 'tipo_sinal', 'acessorio', 'obs', 'ver']


def tipo_funcoes(funcao, os):
    ret_funcao = TbFuncaoGeral.objects.filter(tb_fg_nome=funcao)
    if ret_funcao:
        ret_funcao = ret_funcao[0]
        value = ret_funcao.tb_fg_tipo
    else:
        value = None
    return value


def import_cargas(diretorio, os):
    ob_os = TbOsProjeto.objects.filter(tb_os_p_num=os)

    if ob_os:
        ob_os = ob_os[0]
    else:
        return False

    diretorio = r'C:\temp\import_eletrica_JJD_LMSC.xlsx'
    dataframe = pandas.read_excel(diretorio, header=6, names=header)
    dataframe = dataframe.drop([0, 1, 2], axis=0)
    dataframe = dataframe.where(pd.notnull(dataframe), None)
    dataframe['tipo_funcao'] = [tipo_funcoes(i, ob_os) for i in dataframe['funcao']]
    dataframe['funcao'] = [return_tb_funcao(i['funcao'], 'ALIMENTACAO', only_data=True) for index, i in dataframe.iterrows()]
    dataframe['funcao_os'] = [return_tb_funcao_os(i['funcao'], ob_os) for index, i in dataframe.iterrows()]
    dataframe['os'] = [ob_os for i in dataframe['funcao']]
    dataframe['area'] = [return_tb_area(ob_os, i) for i in dataframe['area']]
    dataframe['sub_area'] = [return_tb_sub_area(i['area'], i['sub_area']) for index, i in dataframe.iterrows()]
    dataframe['status_ali'] = check_alimentacao(dataframe)

    ctrl = 1
    list_bad_status = TbProblemStatusPro.objects.filter(tb_psttp_status='ERROR')
    for i, row in dataframe.iterrows():
        status = row['status_ali']
        for stt in status:
            if stt in list_bad_status:
                ctrl = 0

    if ctrl:
        dataframe['pot_kw'] = [convert_to_num(vlr['pot_kw']) for i, vlr in dataframe.iterrows()]
        dataframe['pot_kva'] = [convert_to_num(vlr['pot_kva']) for i, vlr in dataframe.iterrows()]
        dataframe['pot_cv'] = [convert_to_num(vlr['pot_cv']) for i, vlr in dataframe.iterrows()]
        dataframe['corrente'] = [convert_to_num(vlr['corrente']) for i, vlr in dataframe.iterrows()]
        dataframe['tensao'] = [convert_to_num(vlr['tensao'], is_trafo=True) for i, vlr in dataframe.iterrows()]
        dataframe[['pot_kw', 'pot_kva', 'pot_cv', 'corrente', 'tensao']] = dataframe[['pot_kw', 'pot_kva', 'pot_cv', 'corrente', 'tensao']].fillna(0)
        input_dados(dataframe)
    else:
        show_problems(dataframe)

def check_equip(row):
    DeParaEquip = {'tag_cliente': 'tb_eq_ele_tag_cliente', 'tipo_carga': 'tb_eq_ele_tipo',
                   'desc_pt': "tb_eq_ele_desc_pt",
                   'desc_en': 'tb_eq_ele_desc_en', 'fluxograma': 'tb_eq_ele_fluxograma',
                   'localizacao': 'tb_eq_ele_local_planta',
                   'status': 'tb_eq_ele_id_stt__tb_stt_nome', 'pot_kw': 'tb_eq_ele_potencia_kw',
                   'pot_kva': 'tb_eq_ele_potencia_kva', 'pot_cv': 'tb_eq_ele_potencia_cv',
                   'corrente': 'tb_eq_ele_corrente', 'tensao': 'tb_eq_ele_tensao',
                   'fp': 'tb_eq_ele_fp', 'n': 'tb_eq_ele_rendimento', 'forma_constru': 'tb_eq_ele_forma_construtiva',
                   'fabricante': 'tb_eq_ele_fabricante', 'fornecedor': 'tb_eq_ele_fornecedor',
                   'grau_protecao': 'tb_eq_ele_grau_protecao', 'obs': 'tb_eq_ele_obs', 'ver': 'tb_eq_ele_rev'}
    DeparaMotor = {'rpm', 'n_polos', 'grau_protecao', 't_rotor', "carcaca", 'tipo_partida', 'tipo_motor'}

    QSetEquip = TbEquipEletric.objects.filter(tb_eq_ele_id_sub_area=row['sub_area'], tb_eq_ele_tag=row['tag_projeto'])
    if QSetEquip:
        Equip = QSetEquip[0]
        if Equip.tb_eq_ele_id != row['id']:
            return TbProblemStatusPro.objects.get(tb_psttp_cod='IDDIF')
        else:
            if Equip.change_tipo(row['tipo_carga']):
                return TbProblemStatusPro.objects.get(tb_psttp_cod='DIFDBPLAN')

            for key, value in DeParaEquip.items():
                old_value = getattr(Equip, value, 'Problema  com a inserção')
                new_value = row[key]
                if old_value != new_value:
                    return TbProblemStatusPro.objects.get(tb_psttp_cod='CHANGE')
            return TbProblemStatusPro.objects.get(tb_psttp_cod='NOCHANGE')
    else:
        return TbProblemStatusPro.objects.get(tb_psttp_cod='NCAD')


def check_conection(row):
    DeParaLigacao = {'pot_kw': 'tb_net_porencia_kw', 'pot_kva': 'tb_net_porencia_kva', 'pot_cv': 'tb_net_porencia_cv',
                     'corrente': 'tb_net_corrente', 'tensao': 'tb_net_tensao', 'tipo_carga': 'tb_net_tipo',
                     'fp': 'tb_net_fp', 'desc_pt': "tb_net_desc_pt", 'desc_en': 'tb_net_desc_en'}

    EquipDest = TbEquipEletric.objects.filter(tb_eq_ele_tag_cliente=row['tag_projeto'])
    EquipOrig = TbEquipEletric.objects.filter(tb_eq_ele_tag_cliente=row['tag_alimentador'])
    if EquipOrig:
        EquipOrig = EquipOrig[0]
    else:
        return TbProblemStatusPro.objects.get(tb_psttp_cod='NOLINK')

    if EquipDest:
        EquipDest = EquipDest[0]
    else:
        return TbProblemStatusPro.objects.get(tb_psttp_cod='NOLINK')

    QSetNetL = TbNetlist.objects.filter(tb_net_id_orig_eq_ele=EquipOrig, tb_net_id_fos=row['funcao_os'],
                                        tb_net_id_dest_eq_ele=EquipDest)
    if QSetNetL:

        Ligacao = QSetNetL[0]
        for key, value in DeParaLigacao.items():
            old_value = getattr(Ligacao, value, 'Problema  com a inserção')
            new_value = row[key]
            if old_value != new_value:
                return TbProblemStatusPro.objects.get(tb_psttp_cod='NOCHANGELINK')
    return TbProblemStatusPro.objects.get(tb_psttp_cod='NOLINKINDB')


def check_tipo_equip(row):
    t_eq = row['tipo_carga']
    t_al = row['tipo_alimentador']
    if not(t_eq == 'MO' or t_eq == 'PN' or t_eq == 'CA' or t_eq == 'TR'):
        return TbProblemStatusPro.objects.get(tb_psttp_cod='LOADPROBLEM')
    if not(t_al == 'MO' or t_al == 'PN' or t_al == 'CA' or t_al == 'TR'):
        return TbProblemStatusPro.objects.get(tb_psttp_cod='LOADPROBLEM')

"""
header = ['id', 'area', "sub_area", 'tag_projeto', 'tag_cliente', 'tipo_carga', 'funcao', 'desc_pt', 'desc_en',
          'fluxograma', 'detalhe_tipico', 'localizacao', 'status', 'pot_kw', 'pot_kva', 'pot_cv', 'corrente', 'tensao',
          'fp', 'n', 'rpm', 'n_polos', 'ip_in', 't_rotor', "carcaca", 'tipo_partida', 'tipo_motor', 'forma_constru',
          'fabricante', 'fornecedor', 'grau_protecao', 'tag_alimentador', 'tipo_alimentador', 'tensao_alimentador_trf',
          'cub_gav_saida', 'cub_gav_ent', 'tipo_sinal', 'acessorio', 'obs', 'ver']
"""


def check_signal(row):
    if row['tipo_funcao'] == 'SINAL':
        if not row['tipo_sinal']:
            return TbProblemStatusPro.objects.get(tb_psttp_cod='SINALPROBLEM')

def check_acessorios(row):
    if row['tipo_funcao'] == 'ACESSORIO':
        if not row['acessorio']:
            return TbProblemStatusPro.objects.get(tb_psttp_cod='ACESSORIOPROBLEM')

def check_alimentacao(data_alim: DataFrame):

    list_status = list()
    for index, row in data_alim.iterrows():
        status = list()
        if not row['tipo_funcao']:
            status.append(TbProblemStatusPro.objects.filter(tb_psttp_cod='NOFUNC'))
        result = check_equip(row)
        if result:
            status.append(result)
        result = check_conection(row)
        if result:
            status.append(result)
        result = check_tipo_equip(row)
        if result:
            status.append(result)
        result = check_signal(row)
        if result:
            status.append(result)
        result = check_acessorios(row)
        if result:
            status.append(result)

        list_status.append(status)
    return list_status


def convert_to_num(string, is_trafo=False):
    vec_num = list()
    if string:
        try:
            if is_trafo:
                vec_str = str(string).split(';')
                for value in vec_str:
                    vec_num.append(float(value))
                return vec_num
            else:
                return float(string)
        except:
            return None
    else:
        return None


def gav_in_equip(Equip: TbEquipEletric, cub_gav):
    split_cub_gav = str(cub_gav).split('/')
    Cub, Gav = None, None
    if len(split_cub_gav) == 2:
        CubOr = return_tb_cub(Equip, split_cub_gav[0])
        Gav = return_tb_gav(CubOr, split_cub_gav[1])
    return Gav

def input_dados(dataframe: DataFrame):

    # é necessário implementar ainda a questão de editar a Tag a partir do Id,
    # implementar o tratamento dos dados para quando tenha funções de sinais e acessorios mas não haja um correspondende para eles
    for i, row in dataframe.iterrows():
        try:
            EquipOrig = return_tb_equip_eletric(row['sub_area'], row['tag_projeto'], None)
            EquipDest = return_tb_equip_eletric(row['sub_area'], row['tag_alimentador'], None)
        except:
            EquipDest = None
            EquipOrig = None
        sinal_equip = None
        acessorio_equip = None

        if row['tipo_funcao'] == 'ALIMENTACAO':
            EquipOrig = return_tb_equip_eletric(row['sub_area'], row['tag_projeto'], row['tipo_carga'],plan_inport=True, **row)
            EquipDest = return_tb_equip_eletric(row['sub_area'], row['tag_alimentador'], row['tipo_alimentador'])
            if row['tipo_carga'] == 'MO':
                Motor = return_tb_motor(EquipOrig, **row)
        if row['tipo_funcao'] == 'SINAL':
            if EquipOrig:
                if not EquipDest:
                    EquipDest = return_tb_equip_eletric(row['sub_area'], row['tag_alimentador'],
                                                        row['tipo_alimentador'])
                sinal = return_tb_sinais(row['tipo_sinal'])
                sinal_os = return_tb_sinais_os(sinal, row['os'])
                sinal_equip = return_tb_sinal_carga(EquipOrig, sinal_os)

        if row['tipo_funcao'] == 'ACESSORIO':
            if EquipOrig:
                if not EquipDest:
                    EquipDest = return_tb_equip_eletric(row['sub_area'], row['tag_alimentador'],
                                                        row['tipo_alimentador'])
                acessorio = return_tb_acessorios(row['acessorio'])
                acessorio_os = return_tb_acessorios_os(acessorio, row['os'])
                acessorio_equip = return_tb_acessorio_carga(EquipOrig, acessorio_os)

        if EquipOrig and EquipDest:
            GavOr = gav_in_equip(EquipOrig, row['cub_gav_saida'])
            GavDt = gav_in_equip(EquipDest, row['cub_gav_ent'])
            ItenNetList = return_tb_netlist(EquipOrig, EquipDest, row['funcao_os'], gav_orig=GavOr,
                                            gav_dest=GavDt, sinal_equip=sinal_equip, acessorio_equip=acessorio_equip, **row)


def show_problems(dataframe: DataFrame):
    pass


def export_plan(TbSO: TbOsProjeto):
    #QSetSubArea = TbSubArea.objects.filter(tb_sub_area_id_area__tb_area_id_os_p=TbSO)
    QSetNetList = TbNetlist.objects.filter(tb_net_id_orig_eq_ele__tb_eq_ele_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbSO)
    df = pd.DataFrame()

    df['id'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_id for i in QSetNetList]
    df['area'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_id_sub_area.tb_sub_area_id_area.tb_area_nome for i in QSetNetList]
    df['sub_area'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_id_sub_area.tb_sub_area_nome for i in QSetNetList]
    df['tag_projeto'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_tag for i in QSetNetList]
    df['tag_cliente'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_tag_cliente for i in QSetNetList]
    df['tipo_carga'] = [i.tb_net_tipo for i in QSetNetList]
    df['funcao'] = [i.tb_net_id_fos.tb_fos_id_fg.tb_fg_nome for i in QSetNetList]
    df['desc_pt'] = [i.tb_net_desc_pt for i in QSetNetList]
    df['desc_en'] = [i.tb_net_desc_en for i in QSetNetList]
    df['fluxograma'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_fluxograma for i in QSetNetList]
    df['detalhe_tipico'] = [None for i in QSetNetList]  # falta ajuste
    df['localizacao'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_local_planta for i in QSetNetList]
    df['status'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_id_stt.tb_stt_nome for i in QSetNetList]
    df['pot_kw'] = [i.tb_net_porencia_kw for i in QSetNetList]
    df['pot_kva'] = [i.tb_net_porencia_kva for i in QSetNetList]
    df['pot_cv'] = [i.tb_net_porencia_cv for i in QSetNetList]
    df['corrente'] = [i.tb_net_corrente for i in QSetNetList]
    df['tensao'] = [i.tb_net_tensao for i in QSetNetList]
    df['fp'] = [i.tb_net_fp for i in QSetNetList]
    df['n'] = [None for i in QSetNetList]  # falta ajuste
    df['rpm'] = [TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_info_motor_rotacao if TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele) else None for i in QSetNetList]
    df['n_polos'] = [TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_info_motor_npolos if TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele) else None for i in QSetNetList]
    df['ip_in'] = [TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_info_motor_ip_in if TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele) else None for i in QSetNetList]
    df['t_rotor'] = [TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_info_motor_tipo_rotor if TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele) else None for i in QSetNetList]
    df['carcaca'] = [None for i in QSetNetList]  # falta ajuste
    df['tipo_partida'] = [None for i in QSetNetList]
    df['tipo_motor'] = [TbInfoMotor.objects.get(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_info_motor_tipo_motor if TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=i.tb_net_id_orig_eq_ele) else None for i in QSetNetList]
    df['forma_constru'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_forma_construtiva for i in QSetNetList]
    df['fabricante'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_fabricante for i in QSetNetList]
    df['fornecedor'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_fornecedor for i in QSetNetList]
    df['grau_protecao'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_grau_protecao for i in QSetNetList]
    df['tag_alimentador'] = [i.tb_net_id_dest_eq_ele.tb_eq_ele_tag for i in QSetNetList]
    df['tipo_alimentador'] = [i.tb_net_id_dest_eq_ele.tb_eq_ele_tipo for i in QSetNetList]
    df['tensao_alimentador_trf'] = [None for i in QSetNetList]
    df['cub_gav_saida'] = [f'{TbCub.objects.get(tb_cub_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_cub_nome}/{TbGav.objects.get(tb_gav_id_cub__tb_cub_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_gav_nome}' if TbGav.objects.filter(tb_gav_id_cub__tb_cub_id_eq_ele=i.tb_net_id_orig_eq_ele) else f'{TbCub.objects.get(tb_cub_id_eq_ele=i.tb_net_id_orig_eq_ele).tb_cub_nome}/' if TbCub.objects.filter(tb_cub_id_eq_ele=i.tb_net_id_orig_eq_ele) else None for i in QSetNetList]
    df['cub_gav_ent'] = [f'{TbCub.objects.get(tb_cub_id_eq_ele=i.tb_net_id_dest_eq_ele).tb_cub_nome}/{TbGav.objects.get(tb_gav_id_cub__tb_cub_id_eq_ele=i.tb_net_id_dest_eq_ele).tb_gav_nome}' if TbGav.objects.filter(tb_gav_id_cub__tb_cub_id_eq_ele=i.tb_net_id_dest_eq_ele) else f'{TbCub.objects.get(tb_cub_id_eq_ele=i.tb_net_id_dest_eq_ele).tb_cub_nome}/' if TbCub.objects.filter(tb_cub_id_eq_ele=i.tb_net_id_dest_eq_ele) else None for i in QSetNetList]
    df['tipo_sinal'] = [i.tb_net_id_orig_sinal_c.tb_sinal_c_id_sos.tb_sos_id_sinais.tb_sinais_nome if i.tb_net_id_orig_sinal_c else None for i in QSetNetList]
    df['acessorio'] = [i.tb_net_id_orig_ace_c.tb_ace_c_id_acess_os.tb_acess_os_id_acess.tb_acess_nome if i.tb_net_id_orig_ace_c else None for i in QSetNetList]
    df['obs'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_obs for i in QSetNetList]
    df['ver'] = [i.tb_net_id_orig_eq_ele.tb_eq_ele_rev for i in QSetNetList]

    file_path = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates', 'eletrica',
                       'import_carga.xlsx')
    Wrt = pd.ExcelWriter(file_path, engine='openpyxl')
    df.to_excel(Wrt, index=False, header=header, startrow=10)
    Wrt.close()
    for item in QSetNetList:
        print(item)
