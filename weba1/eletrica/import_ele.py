from .utils import *

@shared_task(bind=True, name='weba1.eletrica.import_plan_cargas_eletrica')
def import_cargas_eletrica(self, diretorio_temp, os, debug=False):
    """
    Função para inserir as cargas dentro do banco de dados
    :param self: Parametro não precisa ser passado, é usado internamente para uso de @shared_task
    :param diretorio_temp: str() diretório onde o relatório de saída irá ficar
    :param os: str() informação da OS
    :param debug: bool() parametro para que a função possa ser debugada
    :return: str() diretório com o relatório gerado
    """
    # pega as informações da OS
    ob_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
    if ob_os:
        ob_os = ob_os[first_element_queryset]
    else:
        return None

    if not debug:
        progress = ProgressRecorder(import_cargas)
        progress.set_progress(1, 3, 'Abrindo o excel')
    # Fas algumas transformações importantes para o inicio da importação essas
    # transformações consistem em transformar o nome em objetos
    dataframe_equip_ele = pandas.read_excel(diretorio_temp, header=index_row_header_plan_import,
                                            names=header_import_equipamentos_eletrica)
    dataframe_equip_ele = dataframe_equip_ele.drop(invalid_index, axis=axis_x)
    dataframe_equip_ele = dataframe_equip_ele.where(pd.notnull(dataframe_equip_ele), '')
    dataframe_equip_ele[column_aux_import_os] = [ob_os for i in dataframe_equip_ele[column_id]]
    dataframe_equip_ele[column_area] = [return_tb_area(ob_os, i) for i in dataframe_equip_ele[column_area]]
    dataframe_equip_ele[column_sub_area] = [return_tb_sub_area(i[column_area], i[column_sub_area]) for index, i in
                                            dataframe_equip_ele.iterrows()]
    dataframe_equip_ele[column_aux_import_tipo_alimentacao] = [
        return_tipo_alimentacao(i[column_tipo_ligacao], search=True) for index, i in
        dataframe_equip_ele.iterrows()]

    ###################### Tirando todos os espaços das colunas que são numerais ##################################
    for column in list_column_numeric:
        dataframe_equip_ele[column] = [str(i[column]).replace(" ", '') for index, i in
                                       dataframe_equip_ele.iterrows()]

    # Parte mais importante da importante, a função check_alimentação retorna os possiveis erros que estão na planilha
    dataframe_equip_ele[column_aux_status_check] = check_alimentacao_eletrica(dataframe_equip_ele)

    if not debug:
        progress.set_progress(2, 3, 'Tratando os dados')

    ctrl = 1  # variável de controle para verificar se os status recebidos de check_alimentação é um status de ERRO
    # se houver algum problema ela muda para o zero

    list_bad_status = TbProblemStatusPro.objects.filter(
        tb_psttp_status=error_status_import)  # pesquisa status que foram cadastrados como erro
    for i, row in dataframe_equip_ele.iterrows():
        status = row[column_aux_status_check]
        list_only_errors = []
        for stt in status:
            if stt in list_bad_status:
                list_only_errors.append(stt)
                ctrl = 0
        row[column_aux_status_check] = list_only_errors

    if ctrl:  # se não houver nenhum problema na durante a verificação ele entra nesse if
        # aqui está tratando os dados para tirar números problemáticos
        dataframe_equip_ele[column_tipo_partida] = [return_tipo_partida(vlr[column_tipo_partida]) for i, vlr in
                                                    dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_pot_kw] = [convert_to_num(vlr[column_pot_kw]) for i, vlr in
                                              dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_pot_kva] = [convert_to_num(vlr[column_pot_kva]) for i, vlr in
                                               dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_pot_cv] = [convert_to_num(vlr[column_pot_cv]) for i, vlr in
                                              dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_corrente] = [convert_to_num(vlr[column_corrente]) for i, vlr in
                                                dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_tensao] = [convert_to_num(vlr[column_tensao], is_trafo=True) for i, vlr in
                                              dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_fator_potencia_partida] = [convert_to_num(vlr[column_fator_potencia_partida]) for
                                                              i, vlr in
                                                              dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[[column_pot_kw, column_pot_kva, column_pot_cv, column_corrente, column_tensao]] = \
            dataframe_equip_ele[[column_pot_kw, column_pot_kva, column_pot_cv, column_corrente, column_tensao]].fillna(
                0)
        # put_dados(dataframe_equip_ele)  # chama a função que insere no banco

        list_new_functions, dataframe_equip_ele = gera_funcao(dataframe_equip_ele)
        if not debug:
            progress.set_progress(3, 3, 'Concluido')
        path = show_problems(dataframe_equip_ele)
        dict_path = {'path': path, 'status': 'Success'}
        return dict_path
    else:
        path = show_problems(dataframe_equip_ele)
        dict_path = {'path': path, 'status': 'Failure'}
        return dict_path


def check_alimentacao_eletrica(data_alim: DataFrame):
    """
    Função que verifica todos os possiveis problemas da planilha enviada e cria uma lista com esses problemas
    :param data_alim: dataframe vindo da planilha
    :return: list() retorna lista com os Objetos de TbProblemStatusPro
    """
    list_status = list()
    for index, row in data_alim.iterrows():
        status = list()
        result = check_equip(row)
        if result:
            status.append(result)
        result = check_tipo_equip(row)
        if result:
            status.append(result)
        result = check_columns_numeric(row)
        if result:
            status.append(result)
        result = check_tipo_alimentacao(row)
        if result:
            status.append(result)
        list_status.append(status)
    return list_status


def gera_funcao(dataframe_equip_ele: DataFrame):

    list_new_functions = list()
    index_func_name = 1
    dataframe_equip_ele[column_funcao] = ['' for i in dataframe_equip_ele.iterrows()]
    list_to_apend_dataframe = list()
    for index, row in dataframe_equip_ele.iterrows():
        row_function = ''
        acessorios = row[column_acessorio]
        sinais = row[column_sinal]
        possui_alimentacao = row[column_tem_alimentacao]
        if 'S' in possui_alimentacao:
            row_function = create_function(row[column_tipo_carga], True, row[column_tensao], row[column_tipo_ligacao])
            list_new_functions.append(row_function)
            dataframe_equip_ele[column_funcao][index] = row_function[index_func_name]

        if acessorios:
            for aces in str(acessorios).replace(' ', '').split(','):
                row_function = create_function(row[column_tipo_carga], False, row[column_tensao], row[column_tipo_ligacao], acessorio=aces)
                list_new_functions.append(row_function)
                dict_row = pd.Series(row).to_dict()
                dict_row[key_funcao] = row_function[index_func_name]
                dict_row[key_acessorio] = aces
                dict_row[key_sinal] = ''
                list_to_apend_dataframe.append(dict_row)

        if sinais:
            for sinal in str(sinais).replace(' ', '').split(','):
                row_function = create_function(row[column_tipo_carga], False, row[column_tensao], row[column_tipo_ligacao], sinal=sinal)
                dict_row = pd.Series(row).to_dict()
                dict_row[key_funcao] = row_function[index_func_name]
                dict_row[key_sinal] = sinal
                dict_row[key_acessorio] = ''
                list_to_apend_dataframe.append(dict_row)

    dataframe_equip_ele = dataframe_equip_ele.append(list_to_apend_dataframe, ignore_index=True)
    return list_new_functions, dataframe_equip_ele


def create_function(equipamento, alimentacao, tensao, tipo_alimentacao, sinal=None, acessorio=None):
    descr_function = ''
    type_cable = ''
    tensao = str(int(round(tensao[0], 0)))
    if alimentacao:
        name_function = '_'.join([equipamento, tensao, tipo_alimentacao])
        return descr_function, name_function, tipo_funcao_alimentacao, tensao, type_cable
    else:
        if sinal:
            name_function = '_'.join([equipamento, 'SIG', tensao, sinal])
            return descr_function, name_function, tipo_funcao_sinal, tensao, type_cable
        if acessorio:
            name_function = '_'.join([equipamento, 'ACE', tensao, acessorio])
            return descr_function, name_function, tipo_funcao_acessorio, tensao, type_cable
