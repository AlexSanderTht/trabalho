from a1hub.models import TbServiceOrder
from .models import (TbOsProjeto, TbArea, TbSubArea, TbTipoCabo, TbFuncaoOs, TbFuncaoGeral, TbStatus, TbAlimentador,
                     TbCarga, TbMotor, TbSinais, TbSinaisOs, TbAcessorios, TbAcessoriosOs, TbCarcaca, TbTipoPartida)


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
        return [os.tb_os_p_num for os in TbOsProjeto.objects.all()]
    elif tb == 'TbArea':
        qr = TbArea.objects.filter(tb_area_id_os_p=TbOsProjeto.objects.filter(tb_os_p_num=info).first().pk)
        return [area.tb_area_nome for area in qr]
    elif tb == 'TbSubArea':
        qr = TbSubArea.objects.filter(tb_sub_area_id_area=TbArea.objects.filter(tb_area_nome=info).first().pk)
        return [subarea.tb_sub_area_nome for subarea in qr]
    elif tb == 'TbStatus':
        qr = TbStatus.objects.objects.all()
        return [status.tb_stt_nome for status in qr]
    elif tb == 'TbTipoPartida':
        qr = TbTipoPartida.objects.objects.all()
        return [tipo.tb_tp_nome for tipo in qr]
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
        return [os.tb_os_p_num for os in TbOsProjeto.objects.filter()]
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


def selected_opt(opt, tb):
    """
    Função acionada assim que
    @param opt: objeto de TbOsProjeto
    @param tb: str() nome da area
    @return: lista com os objetos pesquisados
    """
    dict_opt = {'TbOsProjeto': TbOsProjeto, 'TbArea': TbArea, 'TbSubArea': TbSubArea, 'TbStatus': TbStatus,
                'TbTipoPartida': TbTipoPartida}
    search = dict_opt(tb).objects.filter(opt)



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
            tb_acessorios = TbSinais(tb_acess_nome=nome_acessorio)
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


def return_tb_alimentador(tb_subarea: TbSubArea, TAG, tipo, register=True,  **kwargs):
    """
    Função para retornar Tbstatus ou para deletar o status criado.
    @param tb_subarea: instância de TbSubArea
    @param TAG: str() é o nome do alimentador 'sequencial'
    @param tipo: str() 'TRAFO' ou 'PAINEL'
    @param register: bool(), padrão retorna uma instancia de TbAlimentador, caso False exclui o registro
    @param kwargs: {desc, fabricante, local_planta, rev, potencia, tensao, corrente, grau_protecao}
    @return: retorna uma instância de TbAlimentador ou (True/False) caso register=False
    """

    tb_ali = TbAlimentador.objects.filter(tb_ali_id_sub_area=tb_subarea, tb_ali_tag=TAG, tb_ali_tipo=tipo)
    if register:
        if not tb_ali:
            tb_ali = TbAlimentador(tb_ali_id_sub_area=tb_subarea, tb_ali_tag=TAG, tb_ali_tipo=tipo)
        else:
            tb_ali = tb_ali[0]
        tb_ali.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'status':
                    if isinstance(value, TbStatus):
                        tb_ali.tb_ali_id_stt = value
                elif key == 'desc_pt':
                    tb_ali.tb_ali_desc_pt = value
                elif key == 'desc_en':
                    tb_ali.tb_ali_desc_en = value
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
                elif key == 'fluxograma':
                    tb_ali.tb_ali_fluxograma = value
                elif key == 'tag_cliente':
                    tb_ali.tb_ali_tag_cliente = value
                elif key == 'obs':
                    tb_ali.tb_ali_obs = value
                elif key == 'forma_construtiva':
                    tb_ali.tb_ali_forma_construtiva = value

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


def return_tb_carga(tb_subarea: TbSubArea, TAG, tipo, register=True,  **kwargs):
    """
    Função para retornar Tbstatus ou para deletar o status criado.
    @param tb_subarea: instância de TbSubArea
    @param tb_func_os: instância de TbFuncaoOs
    @param TAG: str() é o nome do alimentador 'sequencial'
    @param tipo: str() 'C-AUX' ou 'MOTOR'
    @param register: bool(), padrão retorna uma instancia de TbAlimentador, caso False exclui o registro
    @param kwargs: {fabricante, rev, potencia, tensao, corrente}
    @return: retorna uma instância de TbCarga ou (True/False) caso register=False
    """
    tb_carga = TbCarga.objects.filter(tb_carga_id_sub_area=tb_subarea, tb_carga_nome=TAG, tb_carga_tipo=tipo)
    if register:
        if not tb_carga:
            tb_carga = TbCarga(tb_carga_id_sub_area=tb_subarea, tb_carga_nome=TAG, tb_carga_tipo=tipo)
            tb_carga.save()
        else:
            tb_carga = tb_carga[0]

        if kwargs:
            for key, value in kwargs.items():
                if key == 'status':
                    if isinstance(value, TbStatus):
                        tb_carga.tb_carga_id_stt = value
                elif key == 'desc_pt':
                    tb_carga.tb_carga_desc_pt = value
                elif key == 'desc_en':
                    tb_carga.tb_carga_desc_en = value
                elif key == 'fabricante':
                    tb_carga.tb_carga_fabricante = value
                elif key == 'local_planta':
                    tb_carga.tb_carga_local_planta = value
                elif key == 'rev':
                    tb_carga.tb_carga_rev = value
                elif key == 'potencia':
                    tb_carga.tb_carga_potencia = value
                elif key == 'tensao':
                    tb_carga.tb_carga_tensao = value
                elif key == 'corrente':
                    tb_carga.tb_carga_corrente = value
                elif key == 'grau_protecao':
                    tb_carga.tb_carga_grau_protecao = value
                elif key == 'fluxograma':
                    tb_carga.tb_carga_fluxograma = value
                elif key == 'tag_cliente':
                    tb_carga.tb_carga_tag_cliente = value
                elif key == 'obs':
                    tb_carga.tb_carga_obs = value
                elif key == 'forma_construtiva':
                    tb_carga.tb_carga_forma_construtiva = value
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


def return_tb_carcaca(desc_bsp, desc_metrica, register=True):
    """
    Função para retornar a TbCarcaca
    @param desc_bsp: str() descrição bps
    @param desc_metrica: str() descrição metrica
    @param register: bool(), padrão retorna uma instancia de TbCarcaca, caso False exclui o registro
    @return:
    """
    tb_carcaca = TbCarcaca.objects.filter(tb_carcaca_desc_bsp=desc_bsp, tb_carcaca_desc_metrica=desc_metrica)

    if register:
        if not tb_carcaca:
            tb_carcaca = TbCarcaca(tb_carcaca_desc_bsp=desc_bsp, tb_carcaca_desc_metrica=desc_metrica)
            tb_carcaca.save()
        else:
            tb_carcaca = tb_carcaca[0]
        return tb_carcaca
    else:
        if tb_carcaca:
            tb_carcaca = tb_carcaca[0]
            try:
                tb_carcaca.delete()
                return True
            except:
                return False
    return False


def return_tb_tipo_partida(nome_partida, register=True, **kwargs):
    """
    Função para retornar TbTipoPartida ou para deletar o status criado.
    @param nome_partida: str() nome do tipo de partida
    @param register: bool(), padrão retorna uma instancia de TbTipoPartida, caso False exclui o registro
    @param kwargs: {desc: str() descrição da partida}
    @return: TbTipoPartida
    """
    tb_tipo_partida = TbSinais.objects.filter(tb_tp_nome=nome_partida)
    if register:
        if not tb_tipo_partida:
            tb_tipo_partida = TbSinais(tb_tp_nome=nome_partida)
        else:
            tb_tipo_partida = tb_tipo_partida[0]
        tb_tipo_partida.save()

        if kwargs:
            for key, value in kwargs.items():
                if key == 'desc':
                    tb_tipo_partida.tb_tp_desc = value
            tb_tipo_partida.save()
        return tb_tipo_partida
    else:
        if tb_tipo_partida:
            tb_tipo_partida = tb_tipo_partida[0]
            try:
                tb_tipo_partida.delete()
                return True
            except:
                return False
    return False


def return_tb_motor(tb_carga: TbCarga, register=True, **kwargs):
    """
    Função para retornar TbMotor ou para deletar o status criado.
    @param tb_carga: obj() TbMotor
    @param register: bool(), padrão retorna uma instancia de TbMotor, caso False exclui o registro
    @param kwargs: {carcaca: obj() TbCarcaca, tipo_partida: obj() TbPartida, n_polos: int() quantidade de polos,
                    motor_rotacao: int() rotacao RPM, ip_in: str() }
    @return: obj() TbMotor
    """
    tb_motor = TbMotor.objects.filter(tb_motor_id_carga=tb_carga)
    if register:
        if not tb_motor:
            tb_motor = TbMotor(tb_motor_id_carga=tb_carga)
            tb_motor.save()
        else:
            tb_motor = tb_motor[0]

        if kwargs:
            for key, value in kwargs.items():
                if key == 'carcaca':
                    if isinstance(value, TbCarcaca):
                        tb_motor.tb_motor_id_carcaca = value
                elif key == 'tipo_partida':
                    if isinstance(value, TbTipoPartida):
                        tb_motor.tb_motor_id_tp = value
                elif key == 'n_polos':
                    tb_motor.tb_motor_npolos = value
                elif key == 'motor_rotacao':
                    tb_motor.tb_motor_rotacao = value
                elif key == 'ip_in':
                    tb_motor.tb_motor_ip_in = value
                elif key == 'tipo_rotor':
                    tb_motor.tb_motor_tipo_rotor = value
                elif key == 'tipo_motor':
                    tb_motor.tb_motor_tipo_motor = value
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