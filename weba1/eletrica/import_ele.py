from .utils import *
from a1hub.utils import create_path, zip_path
from .defines import *
import copy
import logging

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
    logger = logging.getLogger('django')
    try:
        ob_os = TbOsProjeto.objects.filter(tb_os_p_num=os)
        if ob_os:
            ob_os = ob_os[first_element_queryset]
        else:
            logger.error(f'import_cargas_eletrica: OS {os} não encontrada.')
            return {'path': None, 'status': 'Failure', 'error': f'OS {os} não encontrada.'}
        tmp = create_path()
        if not debug:
            progress = ProgressRecorder(import_cargas_eletrica)
            progress.set_progress(1, 3, 'Abrindo o excel')
        # Fas algumas transformações importantes para o inicio da importação essas
        # transformações consistem em transformar o nome em objetos
        try:
            dataframe_equip_ele = pandas.read_excel(diretorio_temp, header=index_row_header_plan_import,
                                                    names=header_import_equipamentos_eletrica)
        except ValueError:
            logger.error('Arquivo com colunas inválidas.')
            return {'path': None, 'status': 'Failure', 'error': 'Arquivo com colunas inválidas.'}
        dataframe_equip_ele = dataframe_equip_ele.drop(invalid_index, axis=axis_x)
        dataframe_equip_ele = dataframe_equip_ele.where(pd.notnull(dataframe_equip_ele), '')
        dataframe_equip_ele[column_aux_import_os] = [ob_os for i in dataframe_equip_ele[column_id]]
        dataframe_equip_ele[column_area] = [return_tb_area(ob_os, i) for i in dataframe_equip_ele[column_area]]
        dataframe_equip_ele[column_sub_area] = [return_tb_sub_area(i[column_area], i[column_sub_area]) for index, i in dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_aux_import_tipo_alimentacao] = [
            return_tipo_alimentacao(i[column_tipo_ligacao], search=True) for index, i in dataframe_equip_ele.iterrows()]
        dataframe_equip_ele[column_id] = [TbEquipEletric.objects.filter(tb_eq_ele_tag=i, tb_eq_ele_id_os_p=ob_os)[0].pk if TbEquipEletric.objects.filter(tb_eq_ele_tag=i, tb_eq_ele_id_os_p=ob_os) else '' for i in dataframe_equip_ele[column_tag_projeto]]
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
            dataframe_equip_ele[column_tensao] = [convert_to_num(vlr[column_tensao], is_trafo=True) if vlr[column_tensao] else [0] for i, vlr in
                                                  dataframe_equip_ele.iterrows()]
            dataframe_equip_ele[column_fator_potencia_partida] = [convert_to_num(vlr[column_fator_potencia_partida]) for
                                                                  i, vlr in
                                                                  dataframe_equip_ele.iterrows()]
            dataframe_equip_ele[[column_pot_kw, column_pot_kva, column_pot_cv, column_corrente, column_tensao]] = \
                dataframe_equip_ele[[column_pot_kw, column_pot_kva, column_pot_cv, column_corrente, column_tensao]].fillna(
                    0)

            #função para criar o arquivo de funções para o usuário poder cadastrar as funções que não são existentes
            list_new_functions, dataframe_equip_ele = gera_funcao(ob_os.tb_os_p_num, dataframe_equip_ele, tmp)

            dataframe_equip_ele[column_area] = [obj.tb_area_nome for obj in dataframe_equip_ele[column_area]]
            dataframe_equip_ele[column_sub_area] = [obj.tb_sub_area_nome for obj in dataframe_equip_ele[column_sub_area]]
            dataframe_equip_ele[column_tipo_partida] = [obj.tb_tp_nome if obj else None for obj in dataframe_equip_ele[column_tipo_partida]]
            dataframe_equip_ele[column_tensao] = [";".join([str(i) for i in value]) for value in dataframe_equip_ele[column_tensao]]

            path_to_file = fill_excel_ligacoes(dataframe_equip_ele, tmp)

            zip_path_files = zip_path(tmp)

            if not debug:
                progress.set_progress(3, 3, 'Concluido')
            dict_path = {'path': zip_path_files, 'status': 'Success'}
            logger.info(f'import_cargas_eletrica: retornando {dict_path}')
            return dict_path
        else:
            path = show_problems(dataframe_equip_ele, tempate_eletrica=True)
            dict_path = {'path': path, 'status': 'Failure'}
            logger.info(f'import_cargas_eletrica: retornando {dict_path}')
            return dict_path
    except Exception as e:
        logger.error(f'import_cargas_eletrica: erro: {str(e)}', exc_info=True)
        return {'path': None, 'status': 'Failure', 'error': str(e)}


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
            status.extend(result)
        result = check_tipo_alimentacao(row)
        if result:
            status.append(result)
        list_status.append(status)
    return list_status


def gera_funcao(os_name, dataframe_equip_ele: DataFrame, temporary_path):
    """
    Função para criar o arquivo de funções para que o usuário insira ele sem precisar criar esse arquivo na mão
    além disso essa função cria novas linhas no dataframe enviado para criar todas as ligações que estão no datraframe
    :param os_name: str() numero da os
    :param dataframe_equip_ele: Dataframe() -> informações que vem do arquivo
    :param temporary_path: str() path temporário que se salvará os arquivos
    :return: tuple() lista com novas funções e dataframe com novas linhas criadas
    """
    list_index_to_delete = list() # essa lista será apendado dodos os indices de linha que só possuem sinal ou ligação para posterior deleção
    list_new_functions = list()
    index_func_name = 1
    index_apend_function = 5
    dataframe_equip_ele[column_funcao] = ['' for i in dataframe_equip_ele.iterrows()]
    list_to_apend_dataframe = list()
    for index, row in dataframe_equip_ele.iterrows():
        row_function = ''
        acessorios = row[column_acessorio]
        sinais = row[column_sinal]
        possui_alimentacao = row[column_tem_alimentacao]
        if 'S' in possui_alimentacao:
            # procura alguma ligação que contenha no banco que está no dataframe
            existent_function = find_existent_function(os_name, row[column_tag_projeto], row[column_tag_alimentador], tipo_funcao_alimentacao, row[column_tipo_carga], None, None)
            if existent_function: # se caso exista, não será criado a função mas pegar-se-á a função já existente
                dataframe_equip_ele[column_funcao][index] = existent_function
            else:# se caso não exista cria a função e adiciona essa função no dataframe
                row_function = create_function(row[column_tipo_carga], True, row[column_tensao], row[column_tipo_ligacao])
                if row_function[index_apend_function]:
                    list_new_functions.append(row_function)
                dataframe_equip_ele[column_funcao][index] = row_function[index_func_name]
        else:
            list_index_to_delete.append(index)
        #as linhas deletadas pela variavel list_index_to_delete serão "recriadas" nos ifs de sinais e acessórios
        # agora se não houver nem sinal nem acessório ela será retirada pois necessáriamente para não ter alimentação
        # é necessário ter ou sinal ou acessório.
        if acessorios: # caso especial para dataframe
            for aces in str(acessorios).replace(' ', '').split(','):
                existent_function = find_existent_function(os_name, row[column_tag_projeto],
                                                           row[column_tag_alimentador], tipo_funcao_alimentacao,
                                                           row[column_tipo_carga], None, aces)
                if existent_function: # verifica se a função já existe no banco pela ligação que está no dataframe
                    dict_row = pd.Series(row).to_dict()
                    dict_row[key_funcao] = existent_function
                    dict_row[key_acessorio] = aces
                    dict_row[key_sinal] = ''
                    list_to_apend_dataframe.append(dict_row)
                else: # caso não exista cria essa função, se adiciona na lista de de funções a se criar
                    row_function = create_function(row[column_tipo_carga], False, row[column_tensao], row[column_tipo_ligacao], acessorio=aces)
                    if row_function[index_apend_function]:
                        list_new_functions.append(row_function)
                    dict_row = pd.Series(row).to_dict()
                    dict_row[key_funcao] = row_function[index_func_name]
                    dict_row[key_acessorio] = aces
                    dict_row[key_sinal] = ''
                    list_to_apend_dataframe.append(dict_row)

        if sinais: # caso especial para sinais
            for sinal in str(sinais).replace(' ', '').split(','):
                existent_function = find_existent_function(os_name, row[column_tag_projeto],
                                                           row[column_tag_alimentador], tipo_funcao_alimentacao,
                                                           row[column_tipo_carga], sinal, None)
                if existent_function:# verifica se a função já existe no banco pela ligação que está no dataframe
                    dict_row = pd.Series(row).to_dict()
                    dict_row[key_funcao] = existent_function
                    dict_row[key_acessorio] = ''
                    dict_row[key_sinal] = sinal
                    list_to_apend_dataframe.append(dict_row)
                else: # caso não exista cria essa função, se adiciona na lista de de funções a se criar
                    row_function = create_function(row[column_tipo_carga], False, row[column_tensao], row[column_tipo_ligacao], sinal=sinal)
                    if row_function[index_apend_function]:
                        list_new_functions.append(row_function)
                    dict_row = pd.Series(row).to_dict()
                    dict_row[key_funcao] = row_function[index_func_name]
                    dict_row[key_sinal] = sinal
                    dict_row[key_acessorio] = ''
                    list_to_apend_dataframe.append(dict_row)
    function_dict = copy.deepcopy(map_to_fill_functions)
    file_function = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                                app_name,
                                arq_import_funcao)
    for desc, func_name, tipo, tensao, tipo_cabo, existent_or_not in list_new_functions:
        function_dict['desc'].append(desc)
        function_dict['nome'].append(func_name)
        function_dict['tipo'].append(tipo)
        function_dict['tensao'].append(tensao)
        function_dict['tpc'].append(tipo_cabo)
    fill_file_funcao(function_dict, file_function, temporary_path) # preenche o arquivo de funções e salva ele dentro de temporary_path
    dataframe_equip_ele = dataframe_equip_ele.drop(list_index_to_delete)
    dataframe_equip_ele = dataframe_equip_ele.append(list_to_apend_dataframe, ignore_index=True)
    return list_new_functions, dataframe_equip_ele


def create_function(equipamento, alimentacao, tensao, tipo_alimentacao, sinal=None, acessorio=None):
    """
    Cria funções para que se possa inserir dentro do arquivo
    :param equipamento: str() tipo de equipamento ("MO", "PN", "TR", ...)
    :param alimentacao: bool() é alimentação ou não
    :param tensao: float() valor da tensão da ligação
    :param tipo_alimentacao: str() tipo de alimentação ("PRIN", "AUX", "COM", ...)
    :param sinal: str() nome do sinal
    :param acessorio: str() nome do acessório
    :return: list() lista com as informações para se criar as funções
    """
    descr_function = ''
    type_cable = ''
    tensao = str(int(round(tensao[0], 0)))
    name_function = ''
    list_to_return = []
    if alimentacao:
        name_function = '_'.join([equipamento, tensao, tipo_alimentacao])
        list_to_return = [descr_function, name_function, tipo_funcao_alimentacao, tensao, type_cable]
    else:
        if sinal:
            name_function = '_'.join([equipamento, 'SIG', tensao, sinal])
            list_to_return = [descr_function, name_function, tipo_funcao_sinal, tensao, type_cable]
        if acessorio:
            name_function = '_'.join([equipamento, 'ACE', tensao, acessorio])
            list_to_return = [descr_function, name_function, tipo_funcao_acessorio, tensao, type_cable]

    obj_func = TbFuncaoGeral.objects.filter(tb_fg_nome=name_function)
    if obj_func.exists():
        list_to_return.append(False)
        return list_to_return
    else:
        list_to_return.append(True)
        return list_to_return


def find_existent_function(os_name, tag_carga, tag_origem, tipo_funcao, tipo_alimentacao, sinal_name, acess_name):
    """
    função para achar função preexistente dentro do banco de dados
    :param os_name: str() numero da os
    :param tag_carga: str() tag da carga
    :param tag_origem: str() tag da origem
    :param tipo_funcao: str() tipo da função ("ALIMENTAÇÃO", "SINAL", "ACESSORIO")
    :param tipo_alimentacao: str() tipo de alimentação ("PRIN", "AUX", "COM", ...)
    :param sinal_name: str() nome do sinal
    :param acess_name: str() nome do acessório
    :return: nome da função pre-existente ou None para o caso de ser uma função nova
    """
    obj_ligacao = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p__tb_os_p_num=os_name,
                                           tb_lig_id_orig_eq_ele__tb_eq_ele_tag=tag_carga,
                                           tb_lig_id_dest_eq_ele__tb_eq_ele_tag=tag_origem,
                                           tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo=tipo_funcao,
                                           tb_lig_id_tali__tb_tali_nome=tipo_alimentacao,
                                           tb_lig_id_sos__tb_sos_id_sinais__tb_sinais_nome=sinal_name,
                                           tb_lig_id_acess_os__tb_acess_os_id_acess__tb_acess_nome=acess_name)
    if obj_ligacao.exists():
        return obj_ligacao.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome
    else:

        return None


def fill_excel_ligacoes(dataframe_ligacoes: DataFrame, temporary_file):
    """
    função para preencher o excel de ligações
    :param dataframe_ligacoes: Dataframe() dataframe tratado
    :param temporary_file: str() path temporário
    :return: str() path temporário que foi gerado o arquivo de ligações
    """
    map_to_fill = list()
    for column in header_import_equipamentos:
        map_to_fill.append({**map_plan_import_equipamentos[column].copy(),
                            **{key_value: [value[column] for index, value in dataframe_ligacoes.iterrows()]}})

    file_path = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                            app_name,
                            arq_import_equipamentos)
    file_path_readme = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                            app_name,
                            arq_readme_importacao)

    shutil.copy(file_path, temporary_file, follow_symlinks=True)
    shutil.copy(file_path_readme, temporary_file, follow_symlinks=True)
    file_path_temp = temporary_file + '\\' + arq_import_equipamentos
    path_file_import = fill_excel(file_path_temp, map_to_fill)
    return path_file_import


@shared_task(bind=True, name='weba1.eletrica.export_plan_cargas_eletrica')
def export_plan_eletrica(self, OsNum, debug=False):
    """
    Função para montar o mapa de preenchimento e inserir dentro da planilha os valores que estão no banco de dados
    há algumas outras informações sobre map_plan_import_equipamentos em defines.py
    :param self: não é utilizado, paramentro necessário somente por @shared_task
    :param OsNum: str() numero da os que será cadastrado
    :param debug: bool() paramentro para se debugar a task
    :return: str() retorna os valores
    """
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=OsNum)
    map_to_fill = list()
    # criando a parte do mapa para ser preenchido as informações de OS
    map_to_fill.append({key_row: row_plan_carga_os, key_column: column_plan_carga_os, key_value: [TbOs.tb_os_p_num]})
    map_to_fill.append(
        {key_row: row_plan_carga_projeto, key_column: column_plan_carga_projeto, key_value: [TbOs.tb_os_p_projeto]})
    map_to_fill.append(
        {key_row: row_plan_carga_clente, key_column: column_plan_carga_cliente, key_value: [TbOs.tb_os_p_cliente]})

    QSetligList = TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs)
    list_tuple_tags = [(i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag, i.tb_lig_id_dest_eq_ele.tb_eq_ele_tag, i.tb_lig_id_tali.tb_tali_nome) for i in QSetligList if i.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_alimentacao]
    list_tuple_acess = [(i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag, i.tb_lig_id_dest_eq_ele.tb_eq_ele_tag, i.tb_lig_id_acess_os.tb_acess_os_id_acess.tb_acess_nome) for i in QSetligList if i.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_acessorio]
    list_tuple_sinal = [(i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag, i.tb_lig_id_dest_eq_ele.tb_eq_ele_tag, i.tb_lig_id_sos.tb_sos_id_sinais.tb_sinais_nome) for i in QSetligList if i.tb_lig_id_fos.tb_fos_id_fg.tb_fg_tipo == tipo_funcao_acessorio]

    if not debug:
        progress = ProgressRecorder(export_plan)
        progress.set_progress(1, 3, 'Iniciando a exportação')
    # parte para colocar as informações de cargas na planilha.
    map_to_fill.append({**map_plan_import_equipamentos[column_id].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_id for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_area].copy(), **{
        key_value: [find_area_sub_area_by_os_tag(TbOs, i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)[tuple_select_area] for i
                    in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_sub_area].copy(), **{
        key_value: [find_area_sub_area_by_os_tag(TbOs, i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)[tuple_select_sub_area] for
                    i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tag_projeto].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tag_cliente].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_tag_cliente for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_carga].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_funcao].copy(), **{
        key_value: [i.tb_lig_id_fos.tb_fos_id_fg.tb_fg_nome for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_ligacao].copy(), **{
        key_value: [i.tb_lig_id_tali.tb_tali_nome for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_desc_pt].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_desc_pt if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_desc for i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_desc_en].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_desc_en for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_fluxograma].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_fluxograma for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_detalhe_tipico].copy(), **{key_value: [None for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_localizacao].copy(),
         **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_local_planta for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_status].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_id_stt.tb_stt_nome for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_pot_kw].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_kw if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_potencia_kw for
                            i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_pot_kva].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_kva if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_potencia_kva
                            for i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_pot_cv].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_cv if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_potencia_cv for
                            i in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_corrente].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_corrente if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_corrente for i
                            in
                            QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tensao].copy(), **{key_value: [';'.join(
        [str(j.tb_io_trf_tensao) for j in
         TbIoTrafo.objects.filter(tb_io_trf_id_eq_ele=i.tb_lig_id_orig_eq_ele).order_by(
             'tb_io_trf_tensao').reverse()]) if i.tb_lig_id_orig_eq_ele.tb_eq_ele_tipo == type_equip_trafo else
                                                                                             i.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else TbAlimentacaoAux.objects.get(
                                                                                                 tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                                                                 tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_tensao
                                                                                             for i in
                                                                                             QSetligList]}})

    map_to_fill.append({**map_plan_import_equipamentos[column_fator_potencia].copy(),
                        **{key_value: [
                            i.tb_lig_id_orig_eq_ele.tb_eq_ele_fp if i.tb_lig_id_tali.tb_tali_nome == type_ligacao_prin else
                            TbAlimentacaoAux.objects.get(tb_ali_aux_id_eq_ele=i.tb_lig_id_orig_eq_ele,
                                                         tb_ali_aux_id_tali=i.tb_lig_id_tali).tb_ali_aux_fp for i
                            in QSetligList]}})
    if not debug:
        progress.set_progress(2, 3, 'Um pouco mais de paciencia!')
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_rendimento].copy(), **{key_value: [None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_rpm].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_rotacao if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_n_polos].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_npolos if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_ip_in].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_ip_in if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_t_rotor].copy(), **{key_value: [TbInfoMotor.objects.get(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_tipo_rotor if TbInfoMotor.objects.filter(
        tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_fator_potencia_partida].copy(), **{key_value: [TbInfoMotor.objects.get(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_fp_partida if TbInfoMotor.objects.filter(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_carcaca].copy(), **{key_value: [TbInfoMotor.objects.get(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_carcaca if TbInfoMotor.objects.filter(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_tipo_partida].copy(),
         **{key_value: [get_tipo_partida(TbInfoMotor.objects.get(
             tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele)) if TbInfoMotor.objects.filter(
             tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_motor].copy(), **{key_value: [
        TbInfoMotor.objects.get(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele).tb_info_motor_tipo_motor if TbInfoMotor.objects.filter(
            tb_info_motor_id_eq_ele=i.tb_lig_id_orig_eq_ele) else None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_forma_constru].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_forma_construtiva for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_fabricante].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_fabricante for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_fornecedor].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_fornecedor for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_grau_protecao].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_grau_protecao for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tag_alimentador].copy(),
                        **{key_value: [i.tb_lig_id_dest_eq_ele.tb_eq_ele_tag for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_tipo_alimentador].copy(),
                        **{key_value: [i.tb_lig_id_dest_eq_ele.tb_eq_ele_tipo for i in QSetligList]}})
    map_to_fill.append(
        {**map_plan_import_equipamentos[column_tensao_alimentador].copy(), **{key_value: [None for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_cub_gav_saida].copy(), **{key_value: [
        f'{TbCub.objects.get(tb_cub_id=i.tb_lig_id_orig_gav.tb_gav_id_cub.tb_cub_id).tb_cub_nome}/{TbGav.objects.get(tb_gav_id=i.tb_lig_id_orig_gav.tb_gav_id).tb_gav_nome}' if i.tb_lig_id_orig_gav else None
        for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_cub_gav_ent].copy(), **{key_value: [
        f'{TbCub.objects.get(tb_cub_id=i.tb_lig_id_dest_gav.tb_gav_id_cub.tb_cub_id).tb_cub_nome}/{TbGav.objects.get(tb_gav_id=i.tb_lig_id_dest_gav.tb_gav_id).tb_gav_nome}' if i.tb_lig_id_dest_gav else None
        for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_sinal].copy(), **{
        key_value: [i.tb_lig_id_sos.tb_sos_id_sinais.tb_sinais_nome if i.tb_lig_id_sos else None for i in
                    QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_acessorio].copy(), **{
        key_value: [i.tb_lig_id_acess_os.tb_acess_os_id_acess.tb_acess_nome if i.tb_lig_id_acess_os else None for i in
                    QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_obs].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_obs for i in QSetligList]}})
    map_to_fill.append({**map_plan_import_equipamentos[column_ver].copy(),
                        **{key_value: [i.tb_lig_id_orig_eq_ele.tb_eq_ele_rev for i in QSetligList]}})
    file_path = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                            app_name,
                            arq_import_equipamentos)

    if not debug:
        progress.set_progress(3, 3, 'Finalizando o arquivo')
    # Cria a pasta temporária.
    tmp = create_path()
    shutil.copy(file_path, tmp, follow_symlinks=True)
    file_path_temp = tmp + '\\' + arq_import_equipamentos
    path_file_import = fill_excel(file_path_temp, map_to_fill)
    return path_file_import


@shared_task(bind=True, name='weba1.eletrica.export_lista_motores')
def export_lista_motores(self, OsNum, debug=False):
    """
    Função para montar o mapa de preenchimento e inserir dentro da planilha os valores que estão no banco de dados
    há algumas outras informações sobre map_plan_import_equipamentos em defines.py
    :param self: não é utilizado, paramentro necessário somente por @shared_task
    :param OsNum: str() numero da os que será cadastrado
    :param debug: bool() paramentro para se debugar a task
    :return: str() retorna os valores
    """

    TbOs = TbOsProjeto.objects.get(tb_os_p_num=OsNum)
    list_motores = (type_equip_motor, TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs,
                                                               tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=type_equip_motor,
                                                               tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo= tipo_funcao_alimentacao,
                                                               tb_lig_id_tali__tb_tali_nome=type_ligacao_prin))

    list_paineis = (type_equip_painel, TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs,
                                                                tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=type_equip_painel,
                                                                tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo=tipo_funcao_alimentacao,
                                                                tb_lig_id_tali__tb_tali_nome=type_ligacao_prin))
    list_carga_aux = (type_equip_carga_auxiliar, TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs,
                                                                          tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=type_equip_carga_auxiliar,
                                                                          tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo=tipo_funcao_alimentacao,
                                                                          tb_lig_id_tali__tb_tali_nome=type_ligacao_prin))
    list_transformadores = (type_equip_trafo, TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs,
                                                                       tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=type_equip_trafo,
                                                                       tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo=tipo_funcao_alimentacao,
                                                                       tb_lig_id_tali__tb_tali_nome=type_ligacao_prin))
    list_barramento = (type_equip_barramento, TbLigacao.objects.filter(tb_lig_id_orig_eq_ele__tb_eq_ele_id_os_p=TbOs,
                                                                       tb_lig_id_orig_eq_ele__tb_eq_ele_tipo=type_equip_barramento,
                                                                       tb_lig_id_fos__tb_fos_id_fg__tb_fg_tipo=tipo_funcao_alimentacao,
                                                                       tb_lig_id_tali__tb_tali_nome=type_ligacao_prin))
    index_progress = 0
    len_all_equips = len(list_motores) + len(list_paineis) + len(list_carga_aux) + len(list_transformadores) + len(list_barramento)
    if not debug:
        progress = ProgressRecorder(export_lista_motores)
        progress.set_progress(index_progress, len_all_equips, 'Iniciando a exportação')
    tmp = create_path()
    file_path = ospath.join(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))), 'templates',
                            app_name,
                            arq_lista_motores)
    shutil.copy(file_path, tmp, follow_symlinks=True)
    file_path_temp = tmp + '\\' + arq_lista_motores

    ref_workbook = openpyxl.load_workbook(file_path_temp)
    thin_border = Border(bottom=Side(style='thin'))
    for type_equip, list_obj_equips in [list_motores, list_paineis, list_carga_aux, list_transformadores, list_barramento]:
        index_progress += 1
        if not debug:
            progress.set_progress(index_progress, len_all_equips, f'Gerando lista: {index_progress} de {len_all_equips} equipamentos')
        if type_equip == type_equip_motor:
            active_workbook = ref_workbook['MOTORES']
        elif type_equip == type_equip_painel:
            active_workbook = ref_workbook['PAINEIS']
        elif type_equip == type_equip_trafo:
            active_workbook = ref_workbook['TRANSFORMADORES']
        elif type_equip == type_equip_carga_auxiliar:
            active_workbook = ref_workbook['CARGAS_AUX']
        else:
            active_workbook = ref_workbook['BARRAMENTOS']
        for index, obj_equip in enumerate(list_obj_equips):
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_tag_equip, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_tag).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_tag_client, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_tag_cliente).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_descricao, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_desc_pt).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_potencia_kw, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_kw).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_potencia_cv, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_potencia_cv).border = thin_border

            rotacao_motor = '-'
            num_polos = '-'
            tipo_acionamento = '-'
            ip_in = '-'
            carcaca = '-'
            gav = obj_equip.tb_lig_id_orig_gav
            if not gav:
                gav = '-'
            else:
                gav = gav.tb_gav_nome
            acessorios = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=obj_equip.tb_lig_id_orig_eq_ele)
            if acessorios.exists():
                acessorios = [i.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome for i in acessorios]
                acessorios = ','.join(acessorios)
            else:
                acessorios = '-'

            if type_equip == type_equip_motor:
                obj_info_motor = TbInfoMotor.objects.filter(tb_info_motor_id_eq_ele=obj_equip.tb_lig_id_orig_eq_ele)
                if obj_info_motor.exists():
                    obj_info_motor = obj_info_motor[first_element_queryset]
                    rotacao_motor = obj_info_motor.tb_info_motor_rotacao
                    num_polos = obj_info_motor.tb_info_motor_npolos
                    tipo_acionamento = obj_info_motor.tb_info_motor_id_tp.tb_tp_nome
                    ip_in = obj_info_motor.tb_info_motor_ip_in
                    carcaca = obj_info_motor.tb_info_motor_carcaca

            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_rotacao, value=rotacao_motor).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_num_polos, value=num_polos).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_tipo_acionamento, value=tipo_acionamento).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_tipo_ip_in, value=ip_in).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_carcaca, value=carcaca).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_forma_acessorio, value=acessorios).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_fabricante, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_fabricante).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_status, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_id_stt.tb_stt_desc).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_tensao, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_tensao).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_corrente, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_corrente).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_forma_construtiva, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_forma_construtiva).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_fornecedor, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_fornecedor).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_alimentador, value=obj_equip.tb_lig_id_dest_eq_ele.tb_eq_ele_tag).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_gaveta, value=gav).border = thin_border #obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_tag)
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_observacao, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_obs).border = thin_border
            active_workbook.cell(row=(index + row_initial_lista_motores), column=column_lista_motores_rev, value=obj_equip.tb_lig_id_orig_eq_ele.tb_eq_ele_rev).border = thin_border
        active_workbook.print_area = f'A1:Y{row_initial_lista_motores + len(list_obj_equips)}'
    ref_workbook.save(file_path_temp)
    return zip_path(tmp)
