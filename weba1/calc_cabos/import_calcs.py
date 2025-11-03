from .models import *
from .defines import *
from .utils import calc_cabos_bt, calc_cabos_mt, boleano_pra_sim_ou_nao
# from engenharia.a1ferramentas_a1mat_listas import create_txt_file
from a1hub.utils import create_path, zip_path
from celery import shared_task
from celery_progress.backend import ProgressRecorder
import pandas as pd
import math
import time
import openpyxl as px
from openpyxl.styles.borders import Border, Side
from openpyxl.styles import Alignment, PatternFill
from openpyxl.utils import get_column_letter
import xlwings as xl
import pythoncom


def delete_calc_before_import():

    list_ids = []

    try:
        # Percorre cada item da lista
        for id in list_ids:
            ObjCalc = TbCalculos.objects.get(pk=id)
            name_calc = ObjCalc.tb_calculos_id_rs.tb_calc_rs_id_re.tb_calc_re_circuito
            # ObjCalc.delete()

    except Exception as e:
        return {'return': f"Falha ao substituir cargas. Erro: {str(e)}", 'icon': 'error'}

@shared_task(bind=True, name='calc_cabos.import_calcs_bt')
def import_calcs_bt(self, dir_file_xlsx, id_proj, debug=False):
    """
    Importa os calculos de bt da planilha excel
    @param dir_file_xlsx: diretorio que se encontra o arquivo excel que vai importar
    @param id_proj: id para o projeto que quer fazer essa importação
    @param id_person: id de TbPerson da pessoa que está fazendo essa importação
    @return: diretorio do arquivo txt que diz a respeito do status da função
    """
    if not debug:
        progress = ProgressRecorder(import_calcs_bt)
        progress.set_progress(1, 3, 'Verificando se os dados estão corretos')
    df_datas_import = pd.read_excel(dir_file_xlsx, sheet_name='Import', header=4).replace({pd.np.nan: None})
    errors_in_datas_template = verify_if_datas_template_correct(df_datas_import)
    temp_path = create_path()
    if not errors_in_datas_template['status']:
        list_calcs_sucess = []
        dict_calcs_error = {}
        if not debug:
            progress.set_progress(2, 3, 'Fazendo os calculos')
        for index, row in df_datas_import.iterrows():
            dict_func_calc = create_dict_row_for_calc_bt(row, id_proj)
            result_calc = calc_cabos_bt(**dict_func_calc)
            if result_calc['status']:
                list_calcs_sucess.append(str(row[import_bt_col_circuito]))
            else:
                dict_calcs_error[row[import_bt_col_circuito]] = result_calc['data']
        if not debug:
            progress.set_progress(3, 3, 'Gerando relatório')
        str_for_file_txt = ''
        if len(list_calcs_sucess) > 0:
            calcs_sucess_joined = ', '.join(list_calcs_sucess)
            str_sucess = f'Calculos com sucesso: {calcs_sucess_joined}\n\n'
            str_for_file_txt += str_sucess
        if len(list(dict_calcs_error.keys())) > 0:
            calcs_error_joined = ',\n'.join([f"{calc}: {dict_calcs_error[calc]}" for calc in dict_calcs_error])
            str_error = f'Calculos com erro : \n{calcs_error_joined}'
            str_for_file_txt += str_error
        file_return = create_txt_file(temp_path, str_for_file_txt, 'STATUS DOS CALCULOS IMPORTADOS\n',
                                      name_file_txt_return)
    else:
        file_return = create_txt_file(temp_path, errors_in_datas_template['msg'], 'VERIFIQUE OS DADOS INSERIDOS NA '
                                                                                  'PLANILHA\n', name_file_txt_return)
    return zip_path(temp_path)


@shared_task(bind=True, name='calc_cabos.import_calcs_mt')
def import_calcs_mt(self, dir_file_xlsx, id_proj, debug=False):
    """
    Importa os dados de MT da importação vindo do template excel
    @param dir_file_xlsx: Diretorio do arquivo importado
    @type dir_file_xlsx: str
    @param id_proj: id do projeto selecionado no front
    @type id_proj: int
    @param debug: Variavel para desativar o celery caso esteja debugando o codigo
    @type debug: bool
    @return: Diretorio da pasta temp
    @rtype: str
    """
    if not debug:
        progress = ProgressRecorder(import_calcs_mt)
        progress.set_progress(1, 3, 'Verificando se os dados estão corretos')
    df_datas_import = pd.read_excel(dir_file_xlsx, sheet_name='Import', header=4).replace({pd.np.nan: None})
    error_in_df = verify_if_datas_template_correct_mt(df_datas_import)
    temp_path = create_path()
    if not error_in_df['status']:
        list_calcs_sucess = []
        dict_calcs_error = {}
        if not debug:
            progress.set_progress(2, 3, 'Fazendo os calculos')
        for index, row in df_datas_import.iterrows():
            dict_calc = create_dict_row_for_calc_mt(row, id_proj)
            result = calc_cabos_mt(**dict_calc)
            if result['status']:
                list_calcs_sucess.append(str(row[import_mt_col_circuito]))
            else:
                dict_calcs_error[row[import_mt_col_circuito]] = result['data']
        if not debug:
            progress.set_progress(3, 3, 'Gerando relatório')
        str_file_txt = ''
        if len(list_calcs_sucess) > 0:
            str_file_txt += f"Calculos com sucesso: {', '.join(list_calcs_sucess)}\n\n"
        if len(list(dict_calcs_error.keys())) > 0:
            calcs_error_joined = ',\n'.join([f"{calc}: {dict_calcs_error[calc]}" for calc in dict_calcs_error])
            str_file_txt += f'Calculos com erro : \n{calcs_error_joined}'
        create_txt_file(temp_path, str_file_txt, 'STATUS DOS CALCULOS IMPORTADOS\n', name_file_txt_return)
    else:
        create_txt_file(temp_path, error_in_df['msg'], 'VERIFIQUE OS DADOS INSERIDOS NA PLANILHA\n', name_file_txt_return)
    return zip_path(temp_path)


def verify_if_datas_template_correct_mt(df_datas_import: pd.DataFrame):
    """
    Funçãozinha que verifica se os dados da importação estão todos corretos de acordo com as regras
    @param df_datas_import: Planilha importada
    @type df_datas_import: DataFrame
    @return: Mensagem de retorno de acordo com a verificação e seu status
    @rtype: Dict
    """
    error = False
    msg_return = ''
    if list(df_datas_import.columns) == all_columns_df_import_mt:
        name_all_circuits = [circuito for circuito in list(df_datas_import[import_mt_col_circuito])]
        set_name_all_circuits = set(name_all_circuits)
        if not len(set_name_all_circuits) == len(name_all_circuits):
            duplicated_circuitos = list()
            for circuito in set_name_all_circuits:
                cont_circuitos = name_all_circuits.count(circuito)
                if cont_circuitos > 1:
                    duplicated_circuitos.append(circuito)
            msg_return = 'Há Circuitos duplicados: ' + ', '.join(duplicated_circuitos)
            error = True
            return {'msg': msg_return, 'status': error}

        tipo_carga_correct = {list(df_datas_import[import_bt_col_circuito])[index]: True if tipo_carga else False for index, tipo_carga in
                              enumerate(list(df_datas_import[import_mt_col_tipo_carga]))}
        blind_ent_correct = {list(df_datas_import[import_bt_col_circuito])[index]: True if blind_ent else False for index, blind_ent in
                             enumerate(list(df_datas_import[import_mt_col_blind_enterrada]))}
        classe_tensao_correct = {list(df_datas_import[import_bt_col_circuito])[index]: True if
        TbTensaoIsolMt.objects.filter(tb_ten_imt_tensao_min=float(classe_tensao.split('/')[0].replace(',', '.')) * 1000,
                                      tb_ten_imt_tensao_max=float(classe_tensao.split('/')[1].replace(',', '.')) * 1000) else False
                                 for index, classe_tensao in enumerate(list(df_datas_import[import_mt_col_classe_tensao]))}
        if not False in tipo_carga_correct.values() and not False in blind_ent_correct.values() and not False in classe_tensao_correct.values():
            if not df_datas_import.empty:
                for index, row in df_datas_import.iterrows():
                    list_not_nulls = columns_mt_not_null_alimentador.copy()
                    if row[import_mt_col_tipo_carga] == 'MOTOR':
                        list_not_nulls = columns_mt_not_null_motor
                    if row[import_mt_col_blind_enterrada] == 'SIM':
                        list_not_nulls.append(import_mt_col_icc_terra)
                        list_not_nulls.append(import_mt_col_tempo_icc_terra)
                    error_in_row = {col: False if (row[col] != 0 and row[col] != None and row[col] != '') else True for col in list_not_nulls}
                    if True in list(error_in_row.values()):
                        error = True
                        msg_return = f"Verifique sua planilha pois está faltando preencher os seguintes campos em {row[import_mt_col_circuito]}: " \
                                     f"{', '.join([col for col in error_in_row if error_in_row[col]])}"
                        break
                    else:
                        ObjModoInstall = TbModoInstalacaoMt.objects.get(tb_mod_inst_mt_nome=row[import_mt_col_maneira_instal])
                        mref = ObjModoInstall.tb_mod_inst_mt_ref if row[import_mt_col_exp] == 'NÃO' else ObjModoInstall.tb_mod_inst_mt_ref_sol
                        ObjMRef = TbMetodoRefMt.objects.get(tb_met_ref_mt_nome=mref)
                        tipos_cabo = []
                        tipos_cabo.append('UNIPOLAR D')
                        tipos_cabo.append('UNIPOLAR')
                        tipos_cabo.append('TRIPOLAR')
                        tipos_cabo.append('UNIPOLAR JUST')
                        if not row[import_mt_col_tipo_cabo] in tipos_cabo:
                            error = True
                            msg_return = f"{row[import_mt_col_circuito]}: Tipo de cabo não não existe, por favor corrija e tente novamente!"
                            break
            else:
                msg_return = 'Preencha pelo menos uma linha da planilha de importação'
                error = True
        else:
            dict_for_create_phrase = {'Tipo Carga': tipo_carga_correct, 'Blindagem Aterrada': blind_ent_correct, 'Classe Tensão': classe_tensao_correct}
            msg_return = f'Foi verificado dados invalidos nos seguintes circuitos:\n{create_phrase_fields_key(dict_for_create_phrase)}'
            error = True
    else:
        msg_return = 'Colunas diferentes das padrões setadas pelo CalcCabosMt'
        error = True
    return {'msg': msg_return, 'status': error}


def create_dict_row_for_calc_mt(row, id_proj):
    """
    Cria um dicionario da linha respectiva a importação para jogar ele na função de calculo
    @param row: Linha do dataframe que está sendo percorrida
    @type row: Series
    @param id_proj: Id do projeto no banco
    @type id_proj: Int
    @return: Dicionario montado
    @rtype: Dict
    """
    ObjManeiraInstall = TbModoInstalacaoMt.objects.get(tb_mod_inst_mt_nome=row[import_mt_col_maneira_instal])
    class_tensao_min, class_tensao_max = [float(class_tensao.replace(',', '.')) * 1000 for class_tensao in
                                          row[import_mt_col_classe_tensao].split('/')]
    ObjClassTensao = TbTensaoIsolMt.objects.get(tb_ten_imt_tensao_min__range=(float(class_tensao_min) - 0.0001,
                                                                              float(class_tensao_min) + 0.0001),
                                                tb_ten_imt_tensao_max__range=(float(class_tensao_max) - 0.0001,
                                                                              float(class_tensao_max) + 0.0001))
    ObjCabo = TbTipoCabosMt.objects.get(tb_tpc_mt_nome_cabo=row[import_mt_col_cabo])
    ObjTemperatura = TbFatorCorrecaoTemperaturaMt.objects.get(
        tb_fat_cort_mt_material_isol=ObjCabo.tb_tpc_mt_material_isolacao,
        tb_fat_cort_mt_temperatura=row[import_mt_col_temperatura],
        tb_fat_cort_mt_ambiente=discover_exp_maneira_install_mt(ObjManeiraInstall,
                                                                convert_sim_nao_for_true_false(row[import_mt_col_exp]))
        )
    if row[import_mt_col_tipo_cabo] == 'UNIPOLAR':
        tipo_cabo = 'Just'
    elif row[import_mt_col_tipo_cabo] == 'UNIPOLAR D':
        tipo_cabo = '2D'
    elif row[import_mt_col_tipo_cabo] == 'UNIPOLAR JUST':
        tipo_cabo = 'Just'
    else:
        tipo_cabo = 'Trip'

    return {
        'Circuito': row[import_mt_col_circuito],
        'ManeiraInstalar': ObjManeiraInstall.pk,
        'TensaoServico': row[import_mt_col_tensao_servico],
        'CheckBoxSol': True if ObjTemperatura.tb_fat_cort_mt_ambiente == cabo_exposto else False,
        'ClassVoltage': ObjClassTensao.pk,
        'Cabo': ObjCabo.pk,
        'TemperaturaAmbiente': ObjTemperatura.pk,
        'TipoCabo': tipo_cabo,
        'Comprimento': row[import_mt_col_comprimento],
        'QuedaTensao': row[import_mt_col_queda_tensao_regime],
        'CorrenteProjeto': row[import_mt_col_corrente_proj],
        'PotenciaAparente': math.sqrt(3) * float(row[import_mt_col_corrente_proj]) * float(
            row[import_mt_col_tensao_servico]),
        'CorrenteCC': row[import_mt_col_icc_cond],
        'TempoCorrenteCC': row[import_mt_col_tempo_icc_cond],
        'SecaoMin': return_secao_nominal(row[import_mt_col_sec_min]).pk if row[import_mt_col_sec_min] else None,
        'SecaoMax': return_secao_nominal(row[import_mt_col_sec_max]).pk if row[import_mt_col_sec_max] else None,
        'FatorAgrupamento': row[import_mt_col_fator_agrup],
        'Material': row[import_mt_col_material],
        'QuedaTensaoPartida': row[import_mt_col_queda_tensao_partida],
        'CorrentePartida': row[import_mt_col_corrente_partida],
        'FPPartida': row[import_mt_col_fator_potencia_partida],
        'FPNominal': row[import_mt_col_fator_potencia],
        'TipoCarga': row[import_mt_col_tipo_carga],
        'Blindagem': TbBlindagem.objects.get(tb_blin_material=row[import_mt_col_material_cobertura]).pk,
        'Area': row[import_mt_col_area],
        'OS': row[import_mt_col_os],
        'fator_resist_term': row[import_mt_col_fator_resis_termica] if row[import_mt_col_fator_resis_termica] else 1,
        'fator_dist_terra': row[import_mt_col_fator_correcao_prof] if row[import_mt_col_fator_correcao_prof] else 1,
        'projeto': id_proj,
        'tipo_partida': row[import_mt_col_tipo_partida],
        'check_blind': convert_sim_nao_for_true_false(row[import_mt_col_blind_enterrada]),
        'icc_fase': row[import_mt_col_icc_terra] if convert_sim_nao_for_true_false(
            row[import_mt_col_blind_enterrada]) else None,
        'tempo_icc': row[import_mt_col_tempo_icc_terra] if convert_sim_nao_for_true_false(
            row[import_mt_col_blind_enterrada]) else None,
        'numero_condutores': row[import_mt_col_num_cond_fase],
        'method': 'create',
        'calc_selected': None
    }


def discover_exp_maneira_install_mt(ObjManeiraIntallMt, exposto):
    """
    Descobre a exposição do cabo de acordo com a maneira de instalar, exposto, enterrado ou abrigado
    @param ObjManeiraIntallMt: Objeto de TbModoInstalacaoMt
    @type ObjManeiraIntallMt: Objeto
    @param exposto: Sim ou Não seletado na planilha de importação
    @type exposto: str
    @return: Exposição do cabo
    @rtype: str
    """
    ref = ObjManeiraIntallMt.tb_mod_inst_mt_ref
    if ObjManeiraIntallMt.tb_mod_inst_mt_ref_sol:
        if exposto:
            ref = ObjManeiraIntallMt.tb_mod_inst_mt_ref_sol
    if ref in list_mt_enterrados:
        ambiente_cabo = cabo_enterrado
    elif ref in list_mt_abrigado:
        ambiente_cabo = cabo_abrigado
    else:
        ambiente_cabo = cabo_exposto
    return ambiente_cabo


def verify_if_datas_template_correct(df_datas_import: pd.DataFrame):
    """
    Verifica se todos os dados na planilha estão preenchidos corretamente conforme as regras do calc_cabos_bt
    @param df_datas_import: Planilha importada para fazer a varredura e verificar tudinho
    @type df_datas_import: Dataframe
    @return: Status da verificação e mensagem do que ocorreu caso tenha dado algum erro
    @rtype: Dicionario
    """
    error = False
    msg_return = ''
    if list(df_datas_import.columns) == all_columns_df_import:
        name_all_circuits = [circuito for circuito in list(df_datas_import[import_bt_col_circuito])]
        set_name_all_circuits = set(name_all_circuits)
        if not len(set_name_all_circuits) == len(name_all_circuits):
            duplicated_circuitos = list()
            for circuito in set_name_all_circuits:
                cont_circuitos = name_all_circuits.count(circuito)
                if cont_circuitos > 1:
                    duplicated_circuitos.append(circuito)

            msg_return = 'Há Circuitos duplicados: ' + ', '.join(duplicated_circuitos)
            error = True
            return {'msg': msg_return, 'status': error}

        circuits_correct = [True if circuito else False for circuito in list(df_datas_import[import_bt_col_circuito])]

        if not False in circuits_correct:
            tipo_carga_correct = {list(df_datas_import[import_bt_col_circuito])[index]: True if tipo_carga else False for index, tipo_carga in
                                  enumerate(list(df_datas_import[import_bt_col_tipo_carga]))}
            circuito_desequilibrado_correct = {list(df_datas_import[import_bt_col_circuito])[index]: True if circ_dese else False for index, circ_dese in
                                               enumerate(list(df_datas_import[import_bt_col_circuito_desequilibrado]))}
            sobrecarga_correct = {list(df_datas_import[import_bt_col_circuito])[index]: True if sobrecarga else False for index, sobrecarga in
                                  enumerate(list(df_datas_import[import_bt_col_not_sobrecarga]))}
            cc_correct = {list(df_datas_import[import_bt_col_circuito])[index]: True if cc else False for index, cc in enumerate(list(df_datas_import[import_bt_col_not_cc]))}
            if not False in tipo_carga_correct.values() and not False in circuito_desequilibrado_correct.values() and not False in sobrecarga_correct.values() and not False in cc_correct.values():
                if not df_datas_import.empty:
                    for index, row in df_datas_import.iterrows():
                        list_not_nulls = all_columns_not_null_alimentador
                        not_verify = []
                        if row[import_bt_col_tipo_carga] == 'MOTOR':
                            list_not_nulls = all_columns_not_null_motor
                        if row[import_bt_col_not_sobrecarga] == 'SIM':
                            not_verify.append(import_bt_col_disp_prot)
                            not_verify.append(import_bt_col_corrente_disp_prot)
                            not_verify.append(import_bt_col_tempo_disp_prot)
                        if row[import_bt_col_not_cc] == 'SIM':
                            not_verify.append(import_bt_col_cc)
                        error_in_row = {col: False if row[col] else True for col in list_not_nulls if not col in not_verify}
                        if not True in list(error_in_row.values()):
                            tipo_cabo_value = row[import_bt_col_tipo_cabo]
                            if tipo_cabo_value == 'UNIPOLAR':
                                if row[import_bt_col_conform_cabos]:
                                    if row[import_bt_col_conform_cabos] == espacamento_justaposto_horizontal or row[
                                        import_bt_col_conform_cabos] == espacamento_justaposto_vertical:
                                        if not row[import_bt_col_dist_uni]:
                                            error = True
                                            msg_return = f'{row[import_bt_col_circuito]}: Para conformação de cabos ' \
                                                         f'{espacamento_justaposto_horizontal} ou ' \
                                                         f'{espacamento_justaposto_vertical} é preciso selecionar ' \
                                                         f'uma distância unipolar'
                                            break

                                else:
                                    error = True
                                    msg_return = f'{row[import_bt_col_circuito]}: Para cabos unipolares é preciso ' \
                                                 f'preencher a conformação '
                                    break
                            if row[import_bt_col_tempo_disp_prot] == 0:
                                error = True
                                msg_return = f'{row[import_bt_col_circuito]}: Tempo de atuação do dispositivo de proteção ' \
                                             f'não pode ser igual a 0'
                                break
                            ObjSistemas = TbSistemaLigacao.objects.get(tb_sis_lig_tipo=row[import_bt_col_sistema])
                            if row[import_bt_col_tipo_carga] == 'MOTOR':
                                if not bool(ObjSistemas.tb_sis_lig_show_motor):
                                    error = True
                                    msg_return = f'{row[import_bt_col_circuito]}: Sistema Não compativel com o tipo de carga'
                                    break
                            else:
                                if not bool(ObjSistemas.tb_sis_lig_show_ali):
                                    error = True
                                    msg_return = f'{row[import_bt_col_circuito]}: Sistema Não compativel com o tipo de carga'
                                    break
                            search_tipo_cabo_for_sistema = TbTipoCaboLigacao.objects.filter(tb_tcl_id_sis_lig=
                            TbSistemaLigacao.objects.get(
                                tb_sis_lig_tipo=
                                row[import_bt_col_sistema]),
                                tb_tcl_tipo=
                                row[import_bt_col_tipo_cabo])
                            if not search_tipo_cabo_for_sistema:
                                error = True
                                msg_return = f'{row[import_bt_col_circuito]}: Tipo de cabo escolhido não é ' \
                                             f'compativel com o sistema selecionado'
                                break

                        else:
                            error = True
                            msg_return = f"Verifique sua planilha pois está faltando preencher os seguintes campos em {row[import_bt_col_circuito]}: " \
                                         f"{', '.join([col for col in error_in_row if error_in_row[col]])}"
                            break
                else:
                    msg_return = 'Preencha alguma linha da planilha de importação se você está tentando importar algum dado'
                    error = True
            else:
                dict_for_create_phrase = {'Tipo Carga': tipo_carga_correct,
                                          'Circuito Desequilibrado': circuito_desequilibrado_correct,
                                          'Sobrecarga': sobrecarga_correct, 'Desconsiderar Curto Circuito': cc_correct}
                msg_return = f'Foi verificado dados invalidos nos seguintes circuitos:\n{create_phrase_fields_key(dict_for_create_phrase)}'
                error = True
        else:
            msg_return = 'Preencha todos os circuitos!!'
            error = True
    else:
        msg_return = 'Você editou as colunas do template e agora não podemos prosseguir com a importação!'
        error = True
    return {'msg': msg_return, 'status': error}


def create_phrase_fields_key(all_dicts):
    """
    Cria a frase mostrando em qual circuito estão seus respectivos erros
    @param dict_tipo_carga_correct: dicionario com seu circuito e o status dizendo se o campo tipo de carga está preenchido
    @type dict_tipo_carga_correct: dict
    @param dict_circuito_desequilibrado_correct: dicionario com seu circuito e o status dizendo se o campo circuito desequilibrado está preenchido
    @type dict_circuito_desequilibrado_correct: dict
    @param dict_sobrecarga_correct: dicionario com seu circuito e o status dizendo se o campo sobrecarga está preenchido
    @type dict_sobrecarga_correct: dict
    @param dict_cc_correct: dicionario com seu circuito e o status dizendo se o campo cc está preenchido
    @type dict_cc_correct: dict
    @return: Frase montada
    @rtype: str
    """
    dict_circuits_with_msg_status = {circuito: [] for dicionario in all_dicts for circuito in all_dicts[dicionario] if not all_dicts[dicionario][circuito]}
    for dict in all_dicts:
        for circuito in all_dicts[dict]:
            if not all_dicts[dict][circuito]:
                dict_circuits_with_msg_status[circuito].append(dict)
    return ',\n'.join([f"{circuito}: {', '.join(dict_circuits_with_msg_status[circuito])}" for circuito in dict_circuits_with_msg_status])


def create_dict_row_for_calc_bt(row, id_proj):
    """
    Cria um dicionario que convert o formato dos dados da linha do arquivo excel de importação para um dicionario que
    vai para a função calc_cabos_bt
    @param row: Linha do arquivo excel para transformar no dicionario
    @param id_proj: Id do Projeto selecionado pelo usuário no front
    return: O dicionario montado
    """
    ObjSistema = TbSistemaLigacao.objects.get(tb_sis_lig_tipo=row[import_bt_col_sistema])
    ObjCabo = TbTipoCabosBt.objects.get(tb_tpc_bt_nome_cabo=row[import_bt_col_cabo])
    ObjModoInstal = TbModoInstalacaoBt.objects.get(tb_modo_inst_bt_nome=row[import_bt_col_maneira_instal])
    ambiente_search_temperatura = 'AMBIENTE'
    if bool(ObjModoInstal.tb_modo_inst_bt_enterrado):
        ambiente_search_temperatura = 'SOLO'
    return {
        'project': id_proj,
        'os': row[import_bt_col_os],
        'area': row[import_bt_col_area],
        'circuito': row[import_bt_col_circuito],
        'id_maneira_instalacao': ObjModoInstal.pk,
        'id_sistema': ObjSistema.pk,
        'material_condutor': row[import_bt_col_material],
        'id_cabo': ObjCabo.pk,
        'comprimento': row[import_bt_col_comprimento],
        'id_uni_multi': TbTipoCaboLigacao.objects.get(tb_tcl_id_sis_lig=ObjSistema,
                                                      tb_tcl_tipo=row[import_bt_col_tipo_cabo]).pk,
        'id_temperatura': TbFatorCorrecaoTemperatura.objects.get(tb_fat_cort_temperatura=row[import_bt_col_temperatura],
                                                                 tb_fat_cort_ambiente=ambiente_search_temperatura,
                                                                 tb_fat_cort_material_isol=ObjCabo.tb_tpc_bt_material_isol).pk,
        'id_conformacao': TbConformacaoCabosUnipolar.objects.get(tb_con_ca_uni_nome=row[import_bt_col_conform_cabos]).pk
        if row[import_bt_col_tipo_cabo] == tipo_unipolar else None,
        'id_unipolar_espacameno': row[import_bt_col_dist_uni] if row[import_bt_col_conform_cabos] ==
                                                                 espacamento_justaposto_horizontal or
                                                                 row[import_bt_col_conform_cabos] ==
                                                                 espacamento_justaposto_vertical else None,
        'tensao': str(row[import_bt_col_tensao]).replace(',', '.') if row[import_bt_col_tensao] else None,
        'corrente': str(row[import_bt_col_corrente_nominal]).replace(',', '.') if row[import_bt_col_corrente_nominal] else None,
        'corrente_partida': str(row[import_bt_col_corrente_partida]).replace(',', '.') if row[import_bt_col_tipo_carga] == 'MOTOR' else None,
        'fator_agrupamento': str(row[import_bt_col_f_agrup]).replace(',', '.') if row[import_bt_col_f_agrup] else None,
        'corrente_cc': str(row[import_bt_col_cc]).replace(',', '.') if row[import_bt_col_cc] else None,
        'corrente_cc_limitada': str(row[import_bt_col_corrente_c_limit]).replace(',', '.') if row[import_bt_col_corrente_c_limit] else 0,
        'queda_tensao_origem': str(row[import_bt_col_queda_tensao]).replace(',', '.') if row[import_bt_col_queda_tensao] else None,
        'queda_tensao_partida': str(row[import_bt_col_queda_tensao_partida]).replace(',', '.') if row[import_bt_col_queda_tensao_partida] else None,
        'harmonico': row[import_bt_col_harmonicos],
        'secao_minima': return_secao_nominal(row[import_bt_col_sec_min]).pk if row[import_bt_col_sec_min] else None,
        'secao_maxima': return_secao_nominal(row[import_bt_col_sec_max]).pk if row[import_bt_col_sec_max] else None,
        'numero_condutor': row[import_bt_col_cond_fase],
        'e_motor': True if row[import_bt_col_tipo_carga] == 'MOTOR' else False,
        'fator_potencia': str(row[import_bt_col_fp_nominal]).replace(',', '.'),
        'fator_potencia_partida': str(row[import_bt_col_fp_partida]).replace(',', '.') if row[import_bt_col_tipo_carga] == 'MOTOR' else None,
        'tempo_disp_protecao': str(row[import_bt_col_tempo_disp_prot]).replace(',', '.') if row[import_bt_col_tempo_disp_prot] else None,
        'disjuntor': row[import_bt_col_disp_prot],
        'e_desequilibrado': convert_sim_nao_for_true_false(row[import_bt_col_circuito_desequilibrado]),
        'corrente_disjutor': str(row[import_bt_col_corrente_disp_prot]).replace(',', '.') if row[import_bt_col_corrente_disp_prot] else 0,
        'tipo_partida': row[import_bt_col_tipo_partida] if row[import_bt_col_tipo_carga] == 'MOTOR' else None,
        'corrente_regulada': str(row[import_bt_col_corrente_reg_dp]).replace(',', '.') if row[import_bt_col_corrente_reg_dp] else 0,
        'checkbox_tempo_livre': True,
        'checkbox_sobrecarga': convert_sim_nao_for_true_false(row[import_bt_col_not_sobrecarga]),
        'checkbox_cc': convert_sim_nao_for_true_false(row[import_bt_col_not_cc])
    }


def convert_sim_nao_for_true_false(sim_nao):
    """
    Converte sim ou não para True ou False
    @param sim_nao: Sim ou Não
    @type sim_nao: str
    @return: Sim ou não em boleano
    @rtype: bool
    """
    true_false = False
    if sim_nao == 'SIM':
        true_false = True
    return true_false


def return_secao_nominal(value):
    """
    Funçãozinha utilizada só para retornar o Objeto de SecaoNominal
    return: Objeto de SecaoNominalCabos
    """
    ObjSec = TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2__range=(value - 0.0001, value + 0.0001))
    return ObjSec[first_elemet_queryset]


def insert_proj_in_template_export(proj_name, ws):
    """
    Preenche a celula de projeto em ambos os templates de exportação
    @param proj_name: Nome do projeto que vai pra dentro da celula
    @type proj_name: str
    @param ws: Folha do excel aberta
    @type ws: WorkSheet
    @return: None
    @rtype: None
    """
    ws['B2'] = proj_name


@shared_task(bind=True, name='calc_cabos.export_cargas_bt')
def export_cargas_bt(self, id_proj, debug=False):
    """
    Exporta todos os registros de entrada relacionados ao projeto selecionado pelo usuario no front
    @param id_proj: id do projeto q o usuario selecionou
    @type id_proj: int
    @param debug: para rodar a função sem o celery
    @type debug: bool
    @return: diretorio do arquivo gerado com os dados implantados
    @rtype: str
    """
    pythoncom.CoInitialize()
    app = xl.App(visible=True, add_book=True)
    if not debug:
        progress = ProgressRecorder(export_cargas_bt)
        progress.set_progress(1, 3, 'Iniciando Exportação das cargas')
    ObjProj = TbProjeto.objects.get(pk=id_proj)
    if not debug:
        progress.set_progress(2, 3, 'Reunindo dados dos calculos')
    df_datas_export_cargas = create_df_with_datas_export_cargas_bt(ObjProj)
    file_xlsx = xl.books.open(dir_template_import_calc)
    ws = file_xlsx.sheets['Import']
    if not debug:
        progress.set_progress(3, 3, 'Inserindo os dados no arquivo excel')
    for index, row in df_datas_export_cargas.iterrows():
        row_index = index + line_start_export_cargas_bt
        for col in list(row.index):
            ws.range((row_index, map_index_cols_export_cargas_bt[col])).value = row[col]
    temp_path = create_path()
    file_name = os.path.join(temp_path, f'export_cargas_{ObjProj.tb_proj_nome}_bt.xlsx')
    file_xlsx.save(file_name)
    app.quit()
    return file_name


@shared_task(bind=True, name='calc_cabos.export_cargas_mt')
def export_cargas_mt(self, id_proj, debug=False):
    """
    Exporta todos os registros de entrada relacionados ao projeto selecionado pelo usuario no front
    @param id_proj: id do projeto q o usuario selecionou
    @type id_proj: int
    @param debug: para rodar a função sem o celery
    @type debug: bool
    @return: diretorio do arquivo gerado com os dados implantados
    @rtype: str
    """
    pythoncom.CoInitialize()
    app = xl.App(visible=True, add_book=True)
    if not debug:
        progress = ProgressRecorder(export_cargas_mt)
        progress.set_progress(1, 3, 'Iniciando Exportação das cargas')
    ObjProj = TbProjeto.objects.get(pk=id_proj)
    if not debug:
        progress.set_progress(2, 3, 'Reunindo dados dos calculos')
    df_datas_export_cargas_mt = create_df_with_datas_export_cargas_mt(ObjProj)
    file_xlsx = xl.books.open(dir_template_import_calc_mt)
    ws = file_xlsx.sheets['Import']
    if not debug:
        progress.set_progress(3, 3, 'Inserindo os dados no arquivo excel')
    for index, row in df_datas_export_cargas_mt.iterrows():
        row_index = index + line_start_export_cargas_bt
        for col in list(row.index):
            ws.range((row_index, map_index_cols_export_cargas_mt[col])).value = row[col]
    temp_path = create_path()
    file_name = os.path.join(temp_path, f'export_cargas_{ObjProj.tb_proj_nome}_mt.xlsx')
    file_xlsx.save(file_name)
    app.quit()
    return file_name


def create_df_with_datas_export_cargas_mt(ObjProj):
    """
    Cria um dataframe do formato do excel de exportação de cargas
    @param ObjProj: Objeto de TbProjeto
    @type ObjProj: object
    @return: Dataframe montado
    @rtype: pandas.DataFrame
    """
    structure_df = {col: [] for col in all_columns_df_import_mt}
    for ObjCalcMt in TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProj):
        ObjDadosEntradaMt = ObjCalcMt.tb_calculos_mt_id_rs_mt.tb_calc_rs_mt_id_calc_re_mt
        structure_df[import_mt_col_os].append(ObjDadosEntradaMt.tb_calc_re_mt_os)
        structure_df[import_mt_col_area].append(ObjDadosEntradaMt.tb_calc_re_mt_area)
        structure_df[import_mt_col_circuito].append(ObjDadosEntradaMt.tb_calc_re_mt_circuito)
        structure_df[import_mt_col_tipo_carga].append(ObjDadosEntradaMt.tb_calc_re_mt_tipo_carga)
        structure_df[import_mt_col_maneira_instal].append(ObjDadosEntradaMt.tb_calc_re_mt_id_mod_inst_mt.tb_mod_inst_mt_nome)
        structure_df[import_mt_col_exp].append('SIM' if ObjDadosEntradaMt.tb_calc_re_mt_id_fat_cort_mt.tb_fat_cort_mt_ambiente == 'EXPOSTO' else 'NÃO')
        structure_df[import_mt_col_classe_tensao].append(f'{ObjDadosEntradaMt.tb_calc_re_mt_id_ten_imt.tb_ten_imt_tensao_min/1000}/{ObjDadosEntradaMt.tb_calc_re_mt_id_ten_imt.tb_ten_imt_tensao_max/1000}')
        structure_df[import_mt_col_tensao_servico].append(ObjDadosEntradaMt.tb_calc_re_mt_tensao_nominal)
        structure_df[import_mt_col_cabo].append(ObjDadosEntradaMt.tb_calc_re_mt_id_tpc_mt.tb_tpc_mt_nome_cabo)
        structure_df[import_mt_col_material_cobertura].append(ObjDadosEntradaMt.tb_calc_re_mt_id_blin.tb_blin_material)
        tipo_cabo = ObjDadosEntradaMt.tb_calc_re_mt_tipo_cabo_uni_multi
        ref = ObjDadosEntradaMt.tb_calc_re_mt_ref
        if tipo_cabo == '2D':
            tipo_cabo = 'UNIPOLAR D'
        elif tipo_cabo == 'Trip':
            tipo_cabo = 'TRIPOLAR'
        elif tipo_cabo == 'Just' and (ref in list_mt_enterrados or ref == 'E'):
            tipo_cabo = 'UNIPOLAR'
        else:
            tipo_cabo = 'UNIPOLAR JUST'
        structure_df[import_mt_col_tipo_cabo].append(tipo_cabo)
        structure_df[import_mt_col_temperatura].append(ObjDadosEntradaMt.tb_calc_re_mt_id_fat_cort_mt.tb_fat_cort_mt_temperatura)
        structure_df[import_mt_col_material].append(ObjDadosEntradaMt.tb_calc_re_mt_material)
        structure_df[import_mt_col_comprimento].append(ObjDadosEntradaMt.tb_calc_re_mt_comprimento)
        structure_df[import_mt_col_tipo_partida].append(ObjDadosEntradaMt.tb_calc_re_mt_tipo_partida)
        structure_df[import_mt_col_queda_tensao_regime].append(ObjDadosEntradaMt.tb_calc_re_mt_queda_tensao_nominal)
        structure_df[import_mt_col_corrente_proj].append(ObjDadosEntradaMt.tb_calc_re_mt_corrente_nominal)
        structure_df[import_mt_col_fator_potencia].append(ObjDadosEntradaMt.tb_calc_re_mt_fp_nominal)
        structure_df[import_mt_col_queda_tensao_partida].append(ObjDadosEntradaMt.tb_calc_re_mt_queda_tensao_partida)
        structure_df[import_mt_col_fator_potencia_partida].append(ObjDadosEntradaMt.tb_calc_re_mt_fp_partida)
        structure_df[import_mt_col_corrente_partida].append(ObjDadosEntradaMt.tb_calc_re_mt_corrente_partida)
        structure_df[import_mt_col_fator_agrup].append(ObjDadosEntradaMt.tb_calc_re_mt_fator_agrupamento)
        structure_df[import_mt_col_icc_cond].append(ObjDadosEntradaMt.tb_calc_re_mt_corrente_curto_circuito)
        structure_df[import_mt_col_tempo_icc_cond].append(ObjDadosEntradaMt.tb_calc_re_mt_tempo_atuacao_cc)
        structure_df[import_mt_col_sec_min].append(ObjDadosEntradaMt.tb_calc_re_mt_id_sec_nc_min.tb_sec_nc_mm2 if ObjDadosEntradaMt.tb_calc_re_mt_id_sec_nc_min else None)
        structure_df[import_mt_col_sec_max].append(ObjDadosEntradaMt.tb_calc_re_mt_id_sec_nc_max.tb_sec_nc_mm2 if ObjDadosEntradaMt.tb_calc_re_mt_id_sec_nc_max else None)
        structure_df[import_mt_col_blind_enterrada].append('SIM' if bool(ObjDadosEntradaMt.tb_calc_re_mt_check_blind) else 'NÃO')
        structure_df[import_mt_col_icc_terra].append(ObjDadosEntradaMt.tb_calc_re_mt_icc_terra if ObjDadosEntradaMt.tb_calc_re_mt_icc_terra else '0')
        structure_df[import_mt_col_tempo_icc_terra].append(ObjDadosEntradaMt.tb_calc_re_mt_tempo_icc_terra if ObjDadosEntradaMt.tb_calc_re_mt_tempo_icc_terra else '0')
        structure_df[import_mt_col_fator_correcao_prof].append(ObjDadosEntradaMt.tb_calc_re_mt_fator_terra_dist)
        structure_df[import_mt_col_fator_resis_termica].append(ObjDadosEntradaMt.tb_calc_re_mt_fator_terra_resis)
        structure_df[import_mt_col_num_cond_fase].append(ObjDadosEntradaMt.tb_calc_re_mt_num_cond_fase)
    return pd.DataFrame(structure_df)


def create_df_with_datas_export_cargas_bt(ObjProj):
    """
    Cria um dataframe com os dados de entrada de todos os calculos do projeto
    @param ObjProj: Projeto selecionado no front
    @type ObjProj: object
    @return: Dataframe montado com os dados de todos os calculos
    @rtype: DataFrame
    """
    structure_df = {col: [] for col in all_columns_df_import}
    for ObjCalcBt in TbCalculos.objects.filter(tb_calculos_id_proj=ObjProj):
        ObjRegistroEntradaBt = ObjCalcBt.tb_calculos_id_rs.tb_calc_rs_id_re
        circuito = ObjRegistroEntradaBt.tb_calc_re_circuito
        os = ObjRegistroEntradaBt.tb_calc_re_os
        area = ObjRegistroEntradaBt.tb_calc_re_area
        tipo_carga = 'MOTOR' if ObjRegistroEntradaBt.tb_calc_re_e_motor else 'ALIMENTADOR'
        maneira_instalar = ObjRegistroEntradaBt.tb_calc_re_id_modo_inst.tb_modo_inst_bt_nome
        sistema = ObjRegistroEntradaBt.tb_calc_re_id_sistema.tb_sis_lig_tipo
        cabo = ObjRegistroEntradaBt.tb_calc_re_id_cabo.tb_tpc_bt_nome_cabo
        comprimento = ObjRegistroEntradaBt.tb_calc_re_comprimento
        tipo_cabo = ObjRegistroEntradaBt.tb_calc_re_id_tipo_cabo.tb_tcl_tipo
        conformacao = ObjRegistroEntradaBt.tb_calc_re_id_conformacao.tb_con_ca_uni_nome if ObjRegistroEntradaBt.tb_calc_re_id_conformacao else None
        espacamento = ObjRegistroEntradaBt.tb_calc_re_id_unipolar_espacamento.tb_espa_ca_distancia if ObjRegistroEntradaBt.tb_calc_re_id_unipolar_espacamento else None
        temperatura = ObjRegistroEntradaBt.tb_calc_re_id_temperatura.tb_fat_cort_temperatura
        tipo_partida = ObjRegistroEntradaBt.tb_calc_re_tipo_partida
        material = ObjRegistroEntradaBt.tb_calc_re_material_condutor
        tensao = ObjRegistroEntradaBt.tb_calc_re_tensao
        corrente = ObjRegistroEntradaBt.tb_calc_re_corrente
        corrente_partida = ObjRegistroEntradaBt.tb_calc_re_corrente_partida
        fp_nominal = ObjRegistroEntradaBt.tb_calc_re_fp
        fp_partida = ObjRegistroEntradaBt.tb_calc_re_fp_partida
        f_agrup = ObjRegistroEntradaBt.tb_calc_re_fator_agrup
        curto_circuito = ObjRegistroEntradaBt.tb_calc_re_corrente_cc
        harmonicos = ObjRegistroEntradaBt.tb_calc_re_harmonico
        sec_min = ObjRegistroEntradaBt.tb_calc_re_id_secao_minima.tb_sec_nc_mm2 if ObjRegistroEntradaBt.tb_calc_re_id_secao_minima else None
        sec_max = ObjRegistroEntradaBt.tb_calc_re_id_secao_maxima.tb_sec_nc_mm2 if ObjRegistroEntradaBt.tb_calc_re_id_secao_maxima else None
        n_cond_fase = ObjRegistroEntradaBt.tb_calc_re_numero_condutor
        desc_cc = 'SIM' if bool(ObjRegistroEntradaBt.tb_calc_re_check_cc) else 'NÃO'
        desc_sobrecarga = 'SIM' if bool(ObjRegistroEntradaBt.tb_calc_re_sobrecarga) else 'NÃO'
        dp = ObjRegistroEntradaBt.tb_calc_re_disj
        corrente_dp = ObjRegistroEntradaBt.tb_calc_re_corrente_disj
        tempo_atuacao_dp = ObjRegistroEntradaBt.tb_calc_re_tempo_disp_protecao
        corrente_limitada = ObjRegistroEntradaBt.tb_calc_re_corrente_cc_limitada
        corrente_regulada = ObjRegistroEntradaBt.tb_calc_re_corrente_regulada_disp_prot
        queda_tensao = ObjRegistroEntradaBt.tb_calc_re_queda_tensao_origem
        queda_tensao_partida = ObjRegistroEntradaBt.tb_calc_re_queda_tensao_partida
        cicuito_deseq = 'SIM' if bool(ObjRegistroEntradaBt.tb_calc_re_e_equilibrado) else 'NÃO'
        structure_df[import_bt_col_circuito].append(circuito)
        structure_df[import_bt_col_os].append(os)
        structure_df[import_bt_col_area].append(area)
        structure_df[import_bt_col_tipo_carga].append(tipo_carga)
        structure_df[import_bt_col_maneira_instal].append(maneira_instalar)
        structure_df[import_bt_col_sistema].append(sistema)
        structure_df[import_bt_col_cabo].append(cabo)
        structure_df[import_bt_col_comprimento].append(comprimento)
        structure_df[import_bt_col_tipo_cabo].append(tipo_cabo)
        structure_df[import_bt_col_conform_cabos].append(conformacao)
        structure_df[import_bt_col_dist_uni].append(espacamento)
        structure_df[import_bt_col_temperatura].append(temperatura)
        structure_df[import_bt_col_tipo_partida].append(tipo_partida)
        structure_df[import_bt_col_material].append(material)
        structure_df[import_bt_col_tensao].append(tensao)
        structure_df[import_bt_col_corrente_nominal].append(corrente)
        structure_df[import_bt_col_corrente_partida].append(corrente_partida)
        structure_df[import_bt_col_fp_nominal].append(fp_nominal)
        structure_df[import_bt_col_fp_partida].append(fp_partida)
        structure_df[import_bt_col_f_agrup].append(f_agrup)
        structure_df[import_bt_col_cc].append(curto_circuito)
        structure_df[import_bt_col_harmonicos].append(harmonicos)
        structure_df[import_bt_col_sec_min].append(sec_min)
        structure_df[import_bt_col_sec_max].append(sec_max)
        structure_df[import_bt_col_cond_fase].append(n_cond_fase)
        structure_df[import_bt_col_not_cc].append(desc_cc)
        structure_df[import_bt_col_not_sobrecarga].append(desc_sobrecarga)
        structure_df[import_bt_col_disp_prot].append(dp)
        structure_df[import_bt_col_corrente_disp_prot].append(corrente_dp)
        structure_df[import_bt_col_tempo_disp_prot].append(tempo_atuacao_dp)
        structure_df[import_bt_col_corrente_c_limit].append(corrente_limitada)
        structure_df[import_bt_col_corrente_reg_dp].append(corrente_regulada)
        structure_df[import_bt_col_queda_tensao].append(queda_tensao)
        structure_df[import_bt_col_queda_tensao_partida].append(queda_tensao_partida)
        structure_df[import_bt_col_circuito_desequilibrado].append(cicuito_deseq)
    return pd.DataFrame(structure_df)


def configure_export_resumo_proj(nivel_tensao, cols_selected, id_proj, last_checkbox):
    """
    Registra as colunas que irão ser utilizadas na exportação dos calculos
    @param nivel_tensao: Nivel da tensao Bt ou Mt
    @type nivel_tensao: str
    @param cols_selected: Lista com as colunas que vão ser utilizadas na exportação
    @type cols_selected: list
    @param id_proj: id do projeto selecionado
    @type id_proj: int
    @return: None
    @rtype: None
    """
    ObjProj = TbProjeto.objects.get(pk=id_proj)
    ObjConfigExport = return_tb_config_export_resumo_bt(ObjProj) if nivel_tensao == 'BT' else return_tb_config_export_resumo_mt(ObjProj)
    dict_map = map_fields_with_desc_export_bt if nivel_tensao == 'BT' else map_fields_with_desc_export_mt
    for desc in dict_map:
        field_value = 1 if desc in cols_selected else 0
        ObjConfigExport.__dict__[dict_map[desc]] = field_value
    if nivel_tensao == 'BT':
        ObjConfigExport.tb_ce_resumo_checkbox = last_checkbox if last_checkbox != '' else None
    else:
        ObjConfigExport.tb_ce_resumo_mt_checkbox = last_checkbox if last_checkbox != '' else None
    ObjConfigExport.save()


def return_tb_config_export_resumo_bt(ObjProj: TbProjeto):
    """
    Entrega o objeto de TbConfigExportResumoBt
    @param ObjProj: objeto do projeto que vai ser feita a configuração
    @type ObjProj: object
    @return: objeto de TbConfigExportResumoBt
    @rtype: object
    """
    search_obj = TbConfigExportResumoBt.objects.filter(tb_ce_resumo_id_proj=ObjProj)
    if search_obj:
        ObjConfigExportResumoBt = search_obj[first_elemet_queryset]
    else:
        ObjConfigExportResumoBt = TbConfigExportResumoBt(tb_ce_resumo_id_proj=ObjProj)
    ObjConfigExportResumoBt.save()
    return ObjConfigExportResumoBt


def return_tb_config_export_resumo_mt(ObjProj: TbProjeto):
    """
    Entrega o objeto de TbConfigExportResumoMt
    @param ObjProj: objeto do projeto que vai ser feita a configuração
    @type ObjProj: object
    @return: objeto de TbConfigExportResumoMt
    @rtype: object
    """
    search_obj = TbConfigExportResumoMt.objects.filter(tb_ce_resumo_mt_id_proj=ObjProj)
    if search_obj:
        ObjConfigExportResumoMt = search_obj[first_elemet_queryset]
    else:
        ObjConfigExportResumoMt = TbConfigExportResumoMt(tb_ce_resumo_mt_id_proj=ObjProj)
    ObjConfigExportResumoMt.save()
    return ObjConfigExportResumoMt


@shared_task(bind=True, name='calc_cabos.export_calcs_bt')
def export_calcs_bt(self, id_proj, debug=False):
    """
    Exporta todos os calculos de bt para um arquivo excel de acordo com a configuração feita pelo projeto
    @param id_proj: id do projeto selecionado no front
    @type id_proj: int
    @return: Diretorio do arquivo que foi gerado nessa função
    @rtype: str ou None
    """
    if not debug:
        progress = ProgressRecorder(export_calcs_bt)
        progress.set_progress(1, 3, 'Iniciando Exportação dos cabos')
        time.sleep(1)
    ObjProj = TbProjeto.objects.get(pk=id_proj)
    search_config_export_bt = TbConfigExportResumoBt.objects.filter(tb_ce_resumo_id_proj=ObjProj)
    dir_file = None
    if search_config_export_bt:
        ObjConfigExportBt = search_config_export_bt[first_elemet_queryset]
        invert_desc_for_fields = {map_fields_with_desc_export_bt[desc]: desc for desc in map_fields_with_desc_export_bt}
        cols_del = [invert_desc_for_fields[field] for field in ObjConfigExportBt.__dict__ if not bool(ObjConfigExportBt.__dict__[field])]
        if not debug:
            progress.set_progress(2, 3, 'Agrupando os dados dos calculos')
            time.sleep(1)
        df_all_datas_calcs = create_df_all_datas_calcs_bt(TbCalculos.objects.filter(tb_calculos_id_proj=ObjProj))
        df_cols_visible = df_all_datas_calcs.drop(columns=cols_del)
        if not df_cols_visible.empty:
            file_xlsx = px.load_workbook(dir_template_export_calcs_bt)
            ws = file_xlsx.active
            if not debug:
                progress.set_progress(3, 3, 'Preenchendo o arquivo excel')
                time.sleep(1)
            fill_excel_export_bt(df_cols_visible, ws, ObjProj.tb_proj_nome)
            dir_file = os.path.join(create_path(), f'export_{ObjProj.tb_proj_nome}_bt.xlsx')
            file_xlsx.save(dir_file)
    return dir_file


@shared_task(bind=True, name='calc_cabos.export_calcs_mt')
def export_calcs_mt(self, id_proj, debug=False):
    """
    Exporta todos os calculos de mt para um arquivo excel de acordo com a configuração feita pelo projeto
    @param id_proj: id do projeto selecionado no front
    @type id_proj: int
    @return: Diretorio do arquivo que foi gerado nessa função
    @rtype: str ou None
    """
    if not debug:
        progress = ProgressRecorder(export_calcs_mt)
        progress.set_progress(1, 3, 'Iniciando Exportação dos cabos')
    ObjProj = TbProjeto.objects.get(pk=id_proj)
    search_config_export_mt = TbConfigExportResumoMt.objects.filter(tb_ce_resumo_mt_id_proj=ObjProj)
    dir_file = None
    if search_config_export_mt:
        ObjConfigExportMt = search_config_export_mt[first_elemet_queryset]
        invert_desc_for_fields = {map_fields_with_desc_export_mt[desc]: desc for desc in map_fields_with_desc_export_mt}
        cols_del = [invert_desc_for_fields[field] for field in ObjConfigExportMt.__dict__ if not bool(ObjConfigExportMt.__dict__[field])]
        if not debug:
            progress.set_progress(2, 3, 'Agrupando os dados dos calculos')
        df_all_datas_calcs = create_df_all_datas_calcs_mt(TbCalculosMt.objects.filter(tb_calculos_mt_id_proj=ObjProj))
        df_cols_visible = df_all_datas_calcs.drop(columns=cols_del)
        if not df_cols_visible.empty:
            file_xlsx = px.load_workbook(dir_template_export_calcs_bt)
            ws = file_xlsx.active
            if not debug:
                progress.set_progress(3, 3, 'Preenchendo o arquivo excel')
            fill_excel_export_mt(df_cols_visible, ws, ObjProj.tb_proj_nome)
            dir_file = os.path.join(create_path(), f'export_{ObjProj.tb_proj_nome}_mt.xlsx')
            file_xlsx.save(dir_file)
    return dir_file


def create_df_all_datas_calcs_mt(queryset_calcs_mt):
    """
    Monta o dataframe com todos os dados dos calculos do projeto sem as colunas filtradas
    @param queryset_calcs_mt: queryset de todos os calculos de mt referente ao projeto selecionado no front
    @type queryset_calcs_mt: queryset
    @return: Dataframe montadinho
    @rtype: pandas.DataFrame
    """
    structure_df = {cols: [] for cols in map_fields_with_desc_export_mt}
    for ObjCalcMt in queryset_calcs_mt:
        ObjDadosSaida = ObjCalcMt.tb_calculos_mt_id_rs_mt
        ObjDadosEntrada = ObjDadosSaida.tb_calc_rs_mt_id_calc_re_mt
        ObjPreco = preco_mt_data_base(ObjDadosEntrada, ObjDadosSaida)
        structure_df[desc_circuito_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_circuito)
        structure_df[desc_os_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_os)
        structure_df[desc_area_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_area)
        structure_df[desc_tipo_carga_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_tipo_carga)
        structure_df[desc_modo_instal_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_id_mod_inst_mt.tb_mod_inst_mt_nome)
        structure_df[desc_tensao_service_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_tensao_nominal)
        structure_df[desc_class_tensao_export_mt].append(f'{ObjDadosEntrada.tb_calc_re_mt_id_ten_imt.tb_ten_imt_tensao_min / 1000}/{ObjDadosEntrada.tb_calc_re_mt_id_ten_imt.tb_ten_imt_tensao_max / 1000}')
        structure_df[desc_cabo_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_id_tpc_mt.tb_tpc_mt_nome_cabo)
        structure_df[desc_temperatura_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_id_fat_cort_mt.tb_fat_cort_mt_temperatura)
        structure_df[desc_material_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_material)
        structure_df[desc_comprimento_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_comprimento)
        structure_df[desc_queda_tensao_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_queda_tensao_nominal)
        structure_df[desc_corrente_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_corrente_nominal)
        structure_df[desc_fp_nominal_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_fp_nominal)
        structure_df[desc_queda_tensao_partida_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_queda_tensao_partida)
        structure_df[desc_corrente_partida_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_corrente_partida)
        structure_df[desc_fp_partida_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_fp_partida)
        structure_df[desc_icc_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_corrente_curto_circuito)
        structure_df[desc_tempo_icc_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_tempo_atuacao_cc)
        structure_df[desc_blind_aterrada_export_mt].append('SIM' if bool(ObjDadosEntrada.tb_calc_re_mt_check_blind) else 'NÃO')
        structure_df[desc_icc_terra_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_icc_terra)
        structure_df[desc_tempo_icc_terra_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_tempo_icc_terra)
        structure_df[desc_sec_min_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_min.tb_sec_nc_mm2 if ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_min else valor_automatico)
        structure_df[desc_sec_max_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_max.tb_sec_nc_mm2 if ObjDadosEntrada.tb_calc_re_mt_id_sec_nc_max else valor_automatico)
        structure_df[desc_fator_agp_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_fator_agrupamento)
        structure_df[desc_fator_term_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_fator_terra_resis)
        structure_df[desc_fator_profund_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_fator_terra_dist)
        structure_df[desc_blindagem_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_id_blin.tb_blin_material)
        structure_df[desc_ref_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_ref)
        structure_df[desc_tipo_cabo_export_mt].append(convert_format_str_tipo_cabo_mt[ObjDadosEntrada.tb_calc_re_mt_tipo_cabo_uni_multi])
        structure_df[desc_tipo_partida_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_tipo_partida)
        structure_df[desc_num_cond_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_num_cond_fase if ObjDadosEntrada.tb_calc_re_mt_num_cond_fase else valor_automatico)
        structure_df[desc_exp_cabo_export_mt].append(ObjDadosEntrada.tb_calc_re_mt_id_fat_cort_mt.tb_fat_cort_mt_ambiente)
        structure_df[desc_sec_calc_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_sec_nom.tb_sec_nc_mm2)
        structure_df[desc_num_cond_calc_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_num_condutores)
        structure_df[desc_queda_tensao_calc_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_queda_ten_nominal)
        structure_df[desc_queda_tensao_partida_calc_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_queda_ten_partida)
        structure_df[desc_corrente_calc_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_corrente_calculada)
        structure_df[desc_criterio_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_criterio)
        structure_df[desc_resistencia_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_resistencia)
        structure_df[desc_reatancia_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_reatancia)
        structure_df[desc_sec_blind_export_mt].append(ObjDadosSaida.tb_calc_rs_mt_criterio_curto_blind)
        structure_df[desc_preco_export_mt].append(ObjPreco[0].tb_calc_cabos_price_custo_metro * ObjDadosEntrada.tb_calc_re_mt_comprimento
                                                  if ObjPreco.exists() else 0)
        structure_df[desc_resumo_mt_checkbox].append(ObjDadosEntrada.tb_calc_re_mt_check_exposto)
    return pd.DataFrame(structure_df)


def preco_mt_data_base(ObjDadosEntrada, ObjDadosSaida):
    """
    Busca precificação com base nos dados de entrada e saída.
    """
    preco = TbCalcCabosPrice.objects.filter(
                tb_calc_cabos_price_secao=ObjDadosSaida.tb_calc_rs_mt_sec_nom.tb_sec_nc_id,
                tb_calc_cabos_price_tipo_cabo=
                convert_format_str_tipo_cabo_mt[ObjDadosEntrada.tb_calc_re_mt_tipo_cabo_uni_multi].split(' ')[0]
                if ' ' in convert_format_str_tipo_cabo_mt[ObjDadosEntrada.tb_calc_re_mt_tipo_cabo_uni_multi]
                else convert_format_str_tipo_cabo_mt[ObjDadosEntrada.tb_calc_re_mt_tipo_cabo_uni_multi],
                tb_calc_cabos_price_cl_isol=ObjDadosEntrada.tb_calc_re_mt_id_ten_imt.tb_ten_imt_id,
                tb_calc_cabos_price_mat_cond=''.join(ObjDadosEntrada.tb_calc_re_mt_material),
                tb_calc_cabos_price_tipo_isol_cond=''.join(ObjDadosEntrada.tb_calc_re_mt_id_tpc_mt.tb_tpc_mt_nome_cabo))
    return preco


def create_df_all_datas_calcs_bt(queryset_calcs_bt):
    """
    Cria um dataframe com todos os dados dos calculos
    @param queryset_calcs_bt: queryset de todos os calculos referentes ao projeto selecionado no front
    @type queryset_calcs_bt: queryset
    @return: Dataframe com todos os dados dos calculos
    @rtype: pandas.DataFrame
    """
    structure_df = {cols: [] for cols in map_fields_with_desc_export_bt}
    for ObjCalc in queryset_calcs_bt:
        ObjDadosEntradaBt = ObjCalc.tb_calculos_id_rs.tb_calc_rs_id_re
        ObjDadosSaidaBt = ObjCalc.tb_calculos_id_rs
        ObjPreco = preco_bt_data_base(ObjDadosEntradaBt, ObjDadosSaidaBt)
        structure_df[desc_circuito_export_bt].append(ObjDadosEntradaBt.tb_calc_re_circuito)
        structure_df[desc_os_export_bt].append(ObjDadosEntradaBt.tb_calc_re_os)
        structure_df[desc_area_export_bt].append(ObjDadosEntradaBt.tb_calc_re_area)
        structure_df[desc_modo_instal_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_modo_inst.tb_modo_inst_bt_nome)
        structure_df[desc_sistema_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_sistema.tb_sis_lig_tipo)
        structure_df[desc_cabo_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_cabo.tb_tpc_bt_nome_cabo)
        structure_df[desc_conformacao_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_conformacao.tb_con_ca_uni_nome
                                                        if ObjDadosEntradaBt.tb_calc_re_id_conformacao else
                                                        nao_se_aplica)
        structure_df[desc_comprimento_export_bt].append(ObjDadosEntradaBt.tb_calc_re_comprimento)
        structure_df[desc_tipo_cabo_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_tipo_cabo.tb_tcl_tipo)
        structure_df[desc_temperatura_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_temperatura.tb_fat_cort_temperatura)
        structure_df[desc_tensao_export_bt].append(ObjDadosEntradaBt.tb_calc_re_tensao)
        structure_df[desc_corrente_export_bt].append(ObjDadosEntradaBt.tb_calc_re_corrente)
        structure_df[desc_corrente_partida_export_bt].append(ObjDadosEntradaBt.tb_calc_re_corrente_partida)
        structure_df[desc_fator_agp_export_bt].append(ObjDadosEntradaBt.tb_calc_re_fator_agrup)
        structure_df[desc_cc_export_bt].append(ObjDadosEntradaBt.tb_calc_re_corrente_cc)
        structure_df[desc_cc_limitada_export_bt].append(ObjDadosEntradaBt.tb_calc_re_corrente_cc_limitada)
        structure_df[desc_tempo_disp_prot_export_bt].append(ObjDadosEntradaBt.tb_calc_re_tempo_disp_protecao)
        structure_df[desc_queda_tensao_export_bt].append(ObjDadosEntradaBt.tb_calc_re_queda_tensao_origem)
        structure_df[desc_queda_tensao_partida_export_bt].append(ObjDadosEntradaBt.tb_calc_re_queda_tensao_partida)
        structure_df[desc_dist_unipolar_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_unipolar_espacamento.tb_espa_ca_distancia
                                                          if ObjDadosEntradaBt.tb_calc_re_id_unipolar_espacamento else
                                                          nao_se_aplica)
        structure_df[desc_tipo_carga_export_bt].append('MOTOR' if bool(ObjDadosEntradaBt.tb_calc_re_e_motor) else 'ALIMENTADOR')
        structure_df[desc_sec_min_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_secao_minima.tb_sec_nc_mm2 if
                                                    ObjDadosEntradaBt.tb_calc_re_id_secao_minima else valor_automatico)
        structure_df[desc_sec_max_export_bt].append(ObjDadosEntradaBt.tb_calc_re_id_secao_maxima.tb_sec_nc_mm2 if
                                                    ObjDadosEntradaBt.tb_calc_re_id_secao_maxima else valor_automatico)
        structure_df[desc_num_cond_export_bt].append(ObjDadosEntradaBt.tb_calc_re_numero_condutor if
                                                     ObjDadosEntradaBt.tb_calc_re_numero_condutor else valor_automatico)
        structure_df[desc_harmonicos_export_bt].append(ObjDadosEntradaBt.tb_calc_re_harmonico)
        structure_df[desc_fp_nominal_export_bt].append(ObjDadosEntradaBt.tb_calc_re_fp)
        structure_df[desc_fp_partida_export_bt].append(ObjDadosEntradaBt.tb_calc_re_fp_partida)
        structure_df[desc_material_export_bt].append(ObjDadosEntradaBt.tb_calc_re_material_condutor)
        structure_df[desc_dp_export_bt].append(ObjDadosEntradaBt.tb_calc_re_disj)
        structure_df[desc_circuito_deseq_export_bt].append('SIM' if bool(ObjDadosEntradaBt.tb_calc_re_e_equilibrado) else 'NÃO')
        structure_df[desc_corrente_dp_export_bt].append(ObjDadosEntradaBt.tb_calc_re_corrente_disj)
        structure_df[desc_tipo_partida_export_bt].append(ObjDadosEntradaBt.tb_calc_re_tipo_partida)
        structure_df[desc_corrente_regulada_export_bt].append(ObjDadosEntradaBt.tb_calc_re_corrente_regulada_disp_prot)
        structure_df[desc_not_sobrecarga_export_bt].append('SIM' if bool(ObjDadosEntradaBt.tb_calc_re_sobrecarga) else 'NÃO')
        structure_df[desc_not_cc_export_bt].append('SIM' if bool(ObjDadosEntradaBt.tb_calc_re_check_cc) else 'NÃO')
        structure_df[desc_queda_tensao_pt_calc_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_queda_ten_partida)
        structure_df[desc_fp_calc_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_fator_pot_reg)
        structure_df[desc_fp_pt_calc_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_fator_pot_circ_partida)
        structure_df[desc_sec_calc_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_sec_nom_cond_fase)
        structure_df[desc_criterio_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_crit_dimen)
        structure_df[desc_num_cond_calc_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_numero_cond_calc)
        structure_df[desc_diam_min_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_diam_min)
        structure_df[desc_f_correcao_agp_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_fator_correcao_agrup)
        structure_df[desc_f_correcao_temp_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_fator_correcao_temp)
        structure_df[desc_resistencia_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_resistencia_ca_cond)
        structure_df[desc_reatancia_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_reatancia)
        structure_df[desc_queda_tensao_calc_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_queda_tensao_efetiva)
        structure_df[desc_ikmin_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_ikmin)
        structure_df[desc_capacidade_corrente_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_capacidade_corrente)
        structure_df[desc_sec_neutro_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_secao_neutro)
        structure_df[desc_sec_terra_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_secao_terra)
        structure_df[desc_preco_export_bt].append(ObjPreco[0].tb_calc_cabos_price_custo_metro * ObjDadosEntradaBt.tb_calc_re_comprimento
                                                  if ObjPreco.exists() else 0)
        structure_df[desc_ref_export_bt].append(ObjDadosSaidaBt.tb_calc_rs_id_re.tb_calc_re_id_modo_inst.tb_modo_inst_bt_ref_unipol if ObjDadosSaidaBt.tb_calc_rs_id_re.tb_calc_re_id_conformacao else ObjDadosSaidaBt.tb_calc_rs_id_re.tb_calc_re_id_modo_inst.tb_modo_inst_bt_ref_multipol)
    return pd.DataFrame(structure_df)


def preco_bt_data_base(ObjDadosEntradaBt, ObjDadosSaidaBt):
    """
    Busca precificação com base nos dados de entrada e saída.
    """
    preco = TbCalcCabosPrice.objects.filter(
        tb_calc_cabos_price_secao=TbSecaoNominalCabos.objects.filter(tb_sec_nc_mm2=ObjDadosSaidaBt.tb_calc_rs_sec_nom_cond_fase)[0].tb_sec_nc_id,
        tb_calc_cabos_price_tipo_cabo=ObjDadosEntradaBt.tb_calc_re_id_tipo_cabo.tb_tcl_tipo.split(' ')[
            0] if ' ' in ObjDadosEntradaBt.tb_calc_re_id_tipo_cabo.tb_tcl_tipo else ObjDadosEntradaBt.tb_calc_re_id_tipo_cabo.tb_tcl_tipo,
        tb_calc_cabos_price_cl_isol=id_virtual_cabo_bt,
        tb_calc_cabos_price_mat_cond=ObjDadosEntradaBt.tb_calc_re_material_condutor,
        tb_calc_cabos_price_tipo_isol_cond=ObjDadosEntradaBt.tb_calc_re_id_cabo.tb_tpc_bt_nome_cabo)
    return preco


def fill_excel_export_bt(df, ws, proj_name):
    """
    Preenche todo o arquivo excel da exportação de BT
    @param df: DataFrame pronto com as colunas não pertinentes excluidas
    @type df: pandas.DataFrame
    @param ws: folha do excel que vai ser preenchida
    @type ws: openpyxl.WorkSheet
    @param proj_name: Nome do projeto
    @type proj_name: str
    @return: None
    @rtype: None
    """
    columns_dados_entrada = [cols for cols in colums_dados_entrada_bt if cols in df.columns]
    columns_dados_saida = [cols for cols in columns_dados_saida_bt if cols in df.columns]
    columns_consideracoes = [cols for cols in columns_consideracoes_bt if cols in df.columns]
    columns_with_categories = {'Dados Entrada': {index + 1: col for index, col in enumerate(columns_dados_entrada)},
                               'Dados Saida': {index + 1 + len(columns_dados_entrada): col for index, col in enumerate(columns_dados_saida)},
                               'Considerações': {index + 1 + len(columns_dados_saida) + len(columns_dados_entrada): col for index, col in enumerate(columns_consideracoes)}}
    insert_proj_in_file_excel_export(proj_name, ws)
    format_categories_excel(columns_with_categories, ws)
    fill_columns_with_measurement_units(columns_with_categories, ws, 'BT')
    fill_datas_in_excel_formated(df, columns_with_categories, ws)
    adjust_size_columns_excel(df, columns_with_categories, ws)


def fill_excel_export_mt(df, ws, proj_name):
    """
    Preenche todo o arquivo excel da exportação de MT
    @param df: DataFrame pronto com as colunas não pertinentes excluidas
    @type df: pandas.DataFrame
    @param ws: folha do excel que vai ser preenchida
    @type ws: openpyxl.WorkSheet
    @param proj_name: Nome do projeto
    @type proj_name: str
    @return: None
    @rtype: None
    """
    columns_dados_entrada = [cols for cols in colums_dados_entrada_mt if cols in df.columns]
    columns_dados_saida = [cols for cols in columns_dados_saida_mt if cols in df.columns]
    columns_consideracoes = [cols for cols in columns_consideracoes_mt if cols in df.columns]
    columns_with_categories = {'Dados Entrada': {index + 1: col for index, col in enumerate(columns_dados_entrada)},
                               'Dados Saida': {index + 1 + len(columns_dados_entrada): col for index, col in
                                               enumerate(columns_dados_saida)},
                               'Considerações': {index + 1 + len(columns_dados_saida) + len(columns_dados_entrada): col
                                                 for index, col in enumerate(columns_consideracoes)}}
    insert_proj_in_file_excel_export(proj_name, ws)
    format_categories_excel(columns_with_categories, ws)
    fill_columns_with_measurement_units(columns_with_categories, ws, 'MT')
    fill_datas_in_excel_formated(df, columns_with_categories, ws)
    adjust_size_columns_excel(df, columns_with_categories, ws)

def insert_proj_in_file_excel_export(proj_name, ws):
    """
    Insere o projeto no template de exportação
    @param proj_name: Nome do projeto
    @type proj_name: str
    @param ws: Folha do excel aberta
    @type ws: openpyxl.WorkSheet
    @return: None
    @rtype: None
    """
    ws['D2'].value = proj_name


def format_categories_excel(columns_with_categories, ws):
    """
    insere as categorias no arquivo de exportação
    @param columns_with_categories: Dicionario com chave principal de categorias e subchaves de indexação das colunas
    @type columns_with_categories: dict
    @param ws: Folha do excel aberta
    @type ws: openpyxl.WorkSheet
    @return: None
    @rtype: None
    """
    start_finish_headers_categories = {cat: (min(columns_with_categories[cat].keys()), max(columns_with_categories[cat].keys())) for cat in columns_with_categories if columns_with_categories[cat]}
    for cat in start_finish_headers_categories:
        ws.cell(row=row_header_categories_bt, column=start_finish_headers_categories[cat][first_element], value=cat)
        border_format = Border(left=Side(style='medium'),
                               right=Side(style='medium'),
                               top=Side(style='medium'),
                               bottom=Side(style='medium'))
        ws.cell(row=row_header_categories_bt,
                column=start_finish_headers_categories[cat][first_element]).border = border_format
        ws.merge_cells(start_row=row_header_categories_bt, start_column=start_finish_headers_categories[cat][first_element],
                       end_row=row_header_categories_bt, end_column=start_finish_headers_categories[cat][1])
        ws.cell(row=row_header_categories_bt, column=start_finish_headers_categories[cat][first_element]).alignment = Alignment(horizontal='center', vertical='center')


def fill_columns_with_measurement_units(columns_with_categories, ws, nivel_tensao):
    """
    Insere unidades de medida nas colunas que precisam delas
    @param columns_with_categories: Dicionario com chave principal de categorias e subchaves de indexação das colunas
    @type columns_with_categories: dict
    @param ws: Folha do excel aberta
    @type ws: openpyxl.WorkSheet
    @return: None
    @rtype: None
    """
    align_center = Alignment(horizontal='center', vertical='center')
    for cat in columns_with_categories:
        color = 'ff9333' if cat == 'Dados Entrada' else '33CC33' if cat == 'Dados Saida' else '0099CC'
        format_color = PatternFill(start_color=color, end_color=color, fill_type='solid')
        for index_col in columns_with_categories[cat]:
            ws.cell(row=row_header_columns_bt, column=index_col, value=columns_with_categories[cat][index_col])
            border_format_header = Border(left=Side(style='medium'),
                                   right=Side(style='medium'),
                                   top=Side(style='medium'),
                                   bottom=Side(style='thin'))
            ws.cell(row=row_header_columns_bt, column=index_col).border=border_format_header
            ws.cell(row=row_header_columns_bt, column=index_col).alignment=align_center
            ws.cell(row=row_header_columns_bt, column=index_col).fill = format_color
            ws.cell(row=row_header_columns_bt + 1, column=index_col).alignment=align_center
            border_format_unit = Border(left=Side(style='medium'),
                                   right=Side(style='medium'),
                                   top=Side(style='thin'),
                                   bottom=Side(style='medium'))
            ws.cell(row=row_header_columns_bt + 1, column=index_col).border=border_format_unit
            ws.cell(row=row_header_columns_bt + 1, column=index_col).fill = format_color
            dict_measurement_units = measurement_units_bt if nivel_tensao == 'BT' else measurement_units_mt
            if columns_with_categories[cat][index_col] in dict_measurement_units.keys():
                ws.cell(row=row_header_columns_bt + 1, column=index_col).value = dict_measurement_units[columns_with_categories[cat][index_col]]


def fill_datas_in_excel_formated(df, columns_with_categories, ws):
    """
    Pega o dataframe com os dados e joga tudo pra dentro do excel
    @param df: DataFrame com os dados dos calculos
    @type df: pandas.DataFrame
    @param columns_with_categories: Dicionario com chave principal de categorias e subchaves de indexação das colunas
    @type columns_with_categories: dict
    @param ws: Folha do excel aberta
    @type ws: openpyxl.WorkSheet
    @return: None
    @rtype: None
    """
    align_center = Alignment(horizontal='center', vertical='center')
    border_format = Border(right=Side(style='medium'),
                            bottom=Side(style='thin'))
    for index, row in df.iterrows():
        for col in row.index:
            if col != desc_resumo_mt_checkbox:
                cell = ws.cell(row=index + row_start_datas_bt, column=return_index_column_export_bt(col, columns_with_categories))
                cell.value = row[col]
                cell.border = border_format
                cell.alignment = align_center


def adjust_size_columns_excel(df, columns_with_categories, ws):
    """
    Ajusta o tamanho das colunas
    @param df: DataFrame com os dados dos calculos
    @type df: pandas.DataFrame
    @param columns_with_categories: Dicionario com chave principal de categorias e subchaves de indexação das colunas
    @type columns_with_categories: dict
    @param ws: Folha do excel aberta
    @type ws: openpyxl.WorkSheet
    @return: None
    @rtype: None
    """
    row_start = row_header_columns_bt
    row_finish = df.shape[first_element] + row_header_columns_bt + 2
    for cat in columns_with_categories:
        for index_col in columns_with_categories[cat]:
            max_length = 0
            for row in range(row_start, row_finish):
                cell_value = ws.cell(row=row, column=index_col).value
                if len(str(cell_value)) > max_length:
                    max_length = len(str(cell_value))
            size_column = (max_length + 2) * 1.2
            ws.column_dimensions[get_column_letter(index_col)].width = size_column


def return_index_column_export_bt(col, columns_with_categories):
    """
    Retorna a indexação da coluna no excel
    @param col: Nome da coluna
    @type col: str
    @param columns_with_categories: Dicionario com chave principal de categorias e subchaves de indexação das colunas
    @type columns_with_categories: dict
    @return: a indexação da coluna solicitada
    @rtype: int
    """
    index_return = None
    for cat in columns_with_categories:
        for index_col in columns_with_categories[cat]:
            if col == columns_with_categories[cat][index_col]:
                index_return = index_col
                break
    return index_return