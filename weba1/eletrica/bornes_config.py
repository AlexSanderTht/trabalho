# DEFINES
from .defines import (
    sistema_3F, nivel_tensao_bt, nivel_tensao_mt,
    cabo_uni, cabo_bi, cabo_tri, cabo_tetra, cabo_penta, cabo_shield,
    cabo_uni_form, cabo_bi_form, cabo_tri_form, cabo_tetra_form, cabo_penta_form, cabo_shield_form,
    list_form, LIST_STRING_UTILIDADE_CABO
)
from .defines_msgs import result_cadas_positive, result_icon_positive, result_cadas_negative, result_icon_negative

# DB
from .models import *
from calc_cabos.models import TbSistemaLigacao

# AUXILIARES
from .utils_general import *
from .plano_de_corte import get_colors_cables_a1mat

# UTILITÁRIOS
from django.db import DatabaseError, IntegrityError
from django.core.exceptions import ValidationError, FieldError
from typing import Any, Dict, Tuple


tuple_charge_error_db = (DatabaseError, IntegrityError, ValidationError, FieldError, KeyError, TypeError)


# Módulo python que contempla funções para renderização e cadastro das reguas e bornes.
# Dados usados para gerar documentação de listas de cabos e diagrama de interligação.


def return_html_bornes_config() -> str:
    """
    Função que retorna o template html do ambiente de configuração dos bornes.
    Args:
        Não tem.
    Returns:
        template_name → Nome do template html. (String)
    """
    template_name = 'eletrica/bornes-config.html'
    return template_name

def context_bornes_config(**params: Any) -> Any:
    """
    Função que gera a lista de funções carregadas no dropdown no ambiente de configuração dos bornes.
    Args:
        os_str → String do código da ordem de serviço. (String)
        global_config → Booleano que indica se a configuração é global. (Booleano)
    Returns:
        list_tuple_functions_context → Lista de tuplas com o nome e id da área. (List)
        (nome da área, id da área)
    """
    if params.get('global_config') is True:
        list_tuple_functions_context = func_dropdown_functions_global()
    else:
        list_tuple_functions_context = func_dropdown_functions_os(params.get('os_str'))
    return list_tuple_functions_context


def func_normalize_formacao_tag_cabo(formacao_tag: str) -> str:
    """
    Normaliza a string de formação vinda de tb_lista_cabos_tags para as chaves
    usadas no dropdown do front-end.

    Args:
        formacao_tag: Valor bruto de tb_lc_tags_form_cabo.

    Returns:
        String normalizada (unipolar, bipolar, tripolar, tetrapolar,
        pentapolar, shield) ou string vazia quando não reconhecido.
    """
    text = str(formacao_tag or '').strip()
    if not text:
        return ''

    text_upper = text.upper()

    def clean_key(value: str) -> str:
        return str(value or '').upper().replace(' ', '').replace('_', '').replace('-', '')

    list_tags_form = [
        cabo_uni_form,
        cabo_bi_form,
        cabo_tri_form,
        cabo_tetra_form,
        cabo_penta_form,
        cabo_shield_form,
    ]

    dict_map_formacao = {
        clean_key(tag_form): formacao
        for tag_form, formacao in zip(list_tags_form, list_form)
    }
    formacao_shield = next((form for form in list_form if form == cabo_shield), '')
    dict_map_formacao[clean_key('TRIPOLAR+BL')] = formacao_shield
    dict_map_formacao[clean_key('TRIPOLARBL')] = formacao_shield

    return dict_map_formacao.get(clean_key(text_upper), '')


def func_search_formacoes_geradas_cabos(os_str: str, id_fg: int) -> Dict[str, Any]:
    """
    Busca formações de cabos realmente geradas para uma função da OS,
    percorrendo o fluxo:
        tb_funcao_os -> tb_ligacao -> tb_lista_cabos -> tb_lista_cabos_tags.

    Args:
        os_str: Código da OS no ambiente.
        id_fg: Id da função geral selecionada.

    Returns:
        Dict com:
            - tags_formacao_cabos_geradas: lista única de strings brutas das tags.
            - formacoes_geradas: lista única normalizada para o dropdown do front.
    """
    dict_result = {'tags_formacao_cabos_geradas': [], 'formacoes_geradas': []}
    try:
        os_id = search_id_area_os(os_str)

        obj_fos = TbFuncaoOs.objects.filter(tb_fos_id_os=os_id, tb_fos_id_fg=id_fg).first()
        if obj_fos is None:
            return dict_result

        #lista tudo que tem a ver com ligação, verica se o valor é fl
        list_ids_ligacao = list(
            TbLigacao.objects.filter(tb_lig_id_fos=obj_fos, tb_lig_gera_cabos=1).values_list('tb_lig_id', flat=True)
        )
        if not list_ids_ligacao:
            return dict_result

        list_ids_lc = list(
            TbListaCabos.objects.filter(tb_lista_cabos_id_lig__in=list_ids_ligacao).values_list('tb_lista_cabos_id', flat=True)
        )
        if not list_ids_lc:
            return dict_result

        list_tags_raw = list(
            TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=list_ids_lc).values_list('tb_lc_tags_form_cabo', flat=True)
        )

        list_tags_unique = sorted({str(tag).strip() for tag in list_tags_raw if str(tag or '').strip()})
        set_formacoes = set()
        for tag in list_tags_unique:
            formacao_normalizada = func_normalize_formacao_tag_cabo(tag)
            if formacao_normalizada:
                set_formacoes.add(formacao_normalizada)

        list_formacoes_ordenadas = [form for form in list_form if form in set_formacoes]

        dict_result['tags_formacao_cabos_geradas'] = list_tags_unique
        dict_result['formacoes_geradas'] = list_formacoes_ordenadas
        return dict_result
    except Exception as e:
        print(e)
        return dict_result


def view_search_info_reguas_bornes(os_str, id_fg):
    """
    Função que busca informações necessárias para configuração dos bornes conforme função selecionada.
    Args:
        os_str → String do código da ordem de serviço. (String)
        id_fg → Id da função selecionada. (Integer)
    Returns:
        dict_info_f → Dicionário com as informações da função e dos bornes. (Dict)
    """
    dict_compose = {}
    dict_inf_func, nivel_tensao = func_search_info_function(os_str, id_fg)
    
    dict_code_cabos = func_compose_code_for_veias(os_str, id_fg)
    dict_code_colors = func_search_color_in_code(dict_code_cabos)
    dict_formacoes_geradas = func_search_formacoes_geradas_cabos(os_str, id_fg)
    obj_inf_sis = TbInfoSistema.objects.filter(tb_inf_sis_sistema=dict_inf_func['sistema_ligacao'], tb_inf_sis_nivel_tensao=nivel_tensao).first()
    dict_compose_lines = func_compose_lines_bornes(obj_inf_sis)
    
    # Busca bornes já cadastrados para esta função
    dict_bornes_cadastrados = func_busca_bornes_cadastrados(id_fg)
    
    for d in (dict_inf_func, dict_code_cabos, dict_code_colors, dict_formacoes_geradas, dict_compose_lines):
        dict_compose.update(d)
    
    # Adiciona os bornes cadastrados ao resultado, se existirem
    if dict_bornes_cadastrados:
        dict_compose.update(dict_bornes_cadastrados)
    
    return dict_compose


def view_update_reguas_bornes_in_db(data_reg_bor):
    """
    Função que cadastra as réguas e bornes na base de dados conforme função selecionada.
    Args:
        data_reg_bor → Dicionário com as informações das réguas e bornes. (Dict)
    Returns:
        result_cadas_positive → Mensagem de cadastro realizado com sucesso. (String)
        result_cadas_negative → Mensagem de erro no cadastro. (String)
    """
    id_fg = data_reg_bor.get('id_fg')
    obj_fg = TbFuncaoGeral.objects.get(pk=id_fg)
    try:
        func_deleta_reguas(obj_fg, data_reg_bor['codigo_material'])
        for regua in data_reg_bor.keys():
            if regua in ['regua_fase', 'regua_neutro', 'regua_terra'] and data_reg_bor[regua] is not None:
                tipo_cabo = func_map_tipo_cabo_regua(regua)
                dict_cadas_regua = {'id_fg': obj_fg,
                                    'a1_mat_code': data_reg_bor['codigo_material'],
                                    'cod_orig': data_reg_bor[regua].get('regua_orig', ''),
                                    'cod_dest': data_reg_bor[regua]['regua_dest'],
                                    'tipo_form_categoria': data_reg_bor['formacao'].upper(),
                                    'utilidade_cabo': tipo_cabo
                                    }
                obj_cadas_reg = TbCadastroReguasOs(**dict_cadas_regua)
                obj_cadas_reg.save()
                for bornes in data_reg_bor[regua]['bornes']:
                    dict_cadas_bornes = {'id_cadas_reg': obj_cadas_reg,
                                         'cod_orig': bornes['borne_orig'],
                                         'cod_dest': bornes['borne_dest'],
                                         'cor_via': bornes['veia_dest']
                                         }
                    obj_cadas_borne = TbCadastroBornesOs(**dict_cadas_bornes)
                    obj_cadas_borne.save()
        return result_cadas_positive, result_icon_positive
    except tuple_charge_error_db as e:
        print(e)
        func_deleta_reguas(obj_fg, data_reg_bor['codigo_material'])
        return result_cadas_negative, result_icon_negative

def view_bor_conf_os(id_fg, form, os_str):
    """
    Busca a configuração de bornes vinculada a uma formação da OS.
    Se a formação já tiver bornes cadastrados, retorna esses dados; se não tiver, 
    retorna apenas o código do material associado.
    Sem formação informada, retorna todas as informações necessárias para montar a tela de configuração.

    Args:
        id_fg: Id da função geral selecionada.
        form: Formação específica para consulta, opcional.
        os_str: Código da OS do ambiente atual.

    Returns:
        tuple[dict, int]:
            - ({'bornes_salvos': ...}, 200)  quando encontra bornes se estiverem cadastrados.
            - ({'codigo_material': ...}, 200)  quando existe material, mas não há bornes salvos.
            - ({...dados da configuração...},  200) quando carrega a configuração completa da função.
            - ({}, 200) quando não há dados específicos para a formação.
            - ({'error': 'Função não encontrada'}, 404) quando a função não existe.
            - ({'error': ...}, 500) em caso de erro.
    """
    try:
        if form:
            obj_fg = TbFuncaoGeral.objects.filter(pk=id_fg).first()

            if obj_fg:
                cadas = TbCadastroReguasOs.objects.filter(
                    id_fg=obj_fg,
                    tipo_form_categoria__iexact=form
                ).exists()

                if cadas:
                    dict_bornes = func_busca_bornes_cadastrados(id_fg, form)
                    return (dict_bornes if dict_bornes else {}), 200

                dict_code_cabos = func_compose_code_for_veias(os_str, id_fg)
                code_a1mat = next(
                    (
                        list(code_a1mat_value.keys())
                        for form_key, code_a1mat_value in dict_code_cabos.items()
                        if form_key == form
                    ),
                    None
                )

                if code_a1mat:
                    return {'codigo_material': code_a1mat[0]}, 200

                return {}, 200

            return {'error': 'Função não encontrada'}, 404

        dict_info_f = view_search_info_reguas_bornes(os_str, id_fg)
        return dict_info_f, 200
    except Exception as e:
        print(e)
        return {'error': str(e)}, 500

def view_update_img_bornes_in_db(**kwargs: Any) -> Tuple[Dict[str, Any], int]:
    """
        Cria ou atualiza o cadastro da imagem DWG de bornes/régua para uma OS.
        Converte as coordenadas, monta o caminho do arquivo conforme o tipo do item e a OS, 
        e salva os dados na tabela correspondente.
        Se já existir registro para a mesma OS e tipo, atualiza; caso contrário, cria um novo.

    Args:
        **kwargs: Argumentos nomeados contendo:
                - os_num: Número da OS.
                - area: Nome da área ou tag do equipamento.
                - x_coord: Coordenada X informada no front.
                - y_coord: Coordenada Y informada no front.
                - tipo_item: Tipo do item, normalmente `BORNE` ou `REGUA`.

    Returns:
            Tuple[Dict[str, Any], int]:
                    - ({'STATUS': '', 'tipo_item': ..., 'saved_path': ..., 'coordinates': ..., 
                    'db_record_id': ..., 'action': 'created'|'updated'}, 200)
                        quando o registro é salvo.
                    - ({'STATUS': 'OS não encontrada: ...'}, 404)
                        quando a OS informada não existe.
                    - ({'STATUS': 'Erro ao processar arquivo: ...'}, 500)
                        quando ocorre algum erro inesperado durante o processo.
    """
    try:
        os_num = kwargs.get('os_num')
        area = kwargs.get('area')
        x_coord = kwargs.get('x_coord')
        y_coord = kwargs.get('y_coord')
        tipo_item = (kwargs.get('tipo_item') or 'BORNE').strip().upper()

        x_float = float(x_coord) if x_coord else 0.0
        y_float = float(y_coord) if y_coord else 0.0

        obj_os_projeto = TbOsProjeto.objects.filter(tb_os_p_num=os_num).first()
        if obj_os_projeto is None:
            return {'STATUS': f'OS não encontrada: {os_num}'}, 404

        base_directory = rf"C:\temp\{tipo_item}"
        saved_path = create_path_to_dwg(base_directory, str(os_num), area)
        os.makedirs(os.path.dirname(saved_path), exist_ok=True)

        dict_cadas_dwg = {'tb_cadas_reg_bor_id_os_p': obj_os_projeto,
                          'tb_cadas_reg_bor_type': tipo_item,
                          'tb_cadas_reg_bor_altura': y_float,
                          'tb_cadas_reg_bor_comprimento': x_float,
                          'tb_cadas_reg_bor_path': saved_path}

        db_record = TbCadastroReguaBornesDwg.objects.filter(tb_cadas_reg_bor_id_os_p=obj_os_projeto,
                                                            tb_cadas_reg_bor_type=tipo_item).first()

        if db_record is None:
            db_record = TbCadastroReguaBornesDwg.objects.create(**dict_cadas_dwg)
            created = True
        else:
            db_record.tb_cadas_reg_bor_altura = dict_cadas_dwg['tb_cadas_reg_bor_altura']
            db_record.tb_cadas_reg_bor_comprimento = dict_cadas_dwg['tb_cadas_reg_bor_comprimento']
            db_record.tb_cadas_reg_bor_path = dict_cadas_dwg['tb_cadas_reg_bor_path']
            db_record.save(update_fields=['tb_cadas_reg_bor_altura', 'tb_cadas_reg_bor_comprimento', 'tb_cadas_reg_bor_path'])
            created = False

        return {'STATUS': '',
                'tipo_item': tipo_item,
                'saved_path': saved_path,
                'coordinates': {'X': x_float, 'Y': y_float},
                'db_record_id': db_record.tb_cadas_reg_bor_id,
                'action': 'created' if created else 'updated'}, 200
    except tuple_charge_error_db as e:
        return {'STATUS': f'Erro ao processar arquivo: {str(e)}'}, 500


def view_check_bornes_formacao_lock(id_fg: int, formacao: str) -> Tuple[Dict[str, Any], int]:
   
    try:
        if not formacao:
            return {'error': 'Deu ruim', 'Formaçao podre': False}, 400
 
        obj_fg = TbFuncaoGeral.objects.filter(pk=id_fg).first()
        if obj_fg is None:
            return {'error': 'Deu ruim', '': False}, 404
 
        reguas_cadastradas = TbCadastroReguasOs.objects.filter(
            id_fg=obj_fg,
            tipo_form_categoria__iexact=formacao,
            utilidade_cabo__in=LIST_STRING_UTILIDADE_CABO
        )
 
        if not reguas_cadastradas.exists():
            return {
                'id_fg': id_fg,
                'formacao': formacao.upper(),
                'tem_formacao': False,
                'bloquear_caracteristicas': False
            }, 200
 
        dict_bornes = func_busca_bornes_cadastrados(id_fg, formacao) or {}
        codigo_material = reguas_cadastradas.values_list('a1_mat_code', flat=True).first()
 
        return {
            'id_fg': id_fg,
            'formacao': formacao.upper(),
            'tem_formacao': True,
            'bloquear_caracteristicas': True,
            'codigo_material': codigo_material,
            'bornes_salvos': dict_bornes.get('bornes_salvos', {})
        }, 200
    except tuple_charge_error_db as e:
        return {'error': str(e), 'bloquear_caracteristicas': False}, 500
    except Exception as e:
        print(e)
        return {'error': str(e), 'bloquear_caracteristicas': False}, 500
        
def func_dropdown_functions_global():
    """

    HOLD!!!

    Função que gera a lista de função carregadas no dropdown no ambiente de configuração dos bornes globalmente.
    Args:
        Não tem.
    Returns:
        list_functions_os_bornes → Lista de tuplas com o nome e id da função. (List)
        (nome da função, id da função, tipo funcao)
    """
    list_tuple_functions_global = [(cel.tb_fg_nome, cel.pk, '') for cel in TbFuncaoGeral.objects.filter()]
    return list_tuple_functions_global


def func_dropdown_functions_os(os_str):
    """
    Função que gera dicionário de funções carregadas no dropdown do ambiente de configuração dos bornes por ordem de
    serviço.
    Args:
        os_str → String do código da ordem de serviço. (String)
    Returns:
        dict_functions_os_bornes → Dicionário de lista de tuplas com o nome e id e nome da função. (Dict)
        {tipo funcao: [(nome da função, id da função), ...], ...}
    """
    os_id = search_id_area_os(os_str)
    dict_functions_os_bornes = {}
    for cel in TbFuncaoOs.objects.filter(tb_fos_id_os=os_id):
        if cel.tb_fos_id_fg.tb_fg_tipo not in dict_functions_os_bornes:
            dict_functions_os_bornes.update({cel.tb_fos_id_fg.tb_fg_tipo: []})
        dict_functions_os_bornes[cel.tb_fos_id_fg.tb_fg_tipo].append((cel.tb_fos_id_fg.tb_fg_nome, cel.tb_fos_id_fg.pk))
    return dict_functions_os_bornes


def func_search_info_function(os_str, id_fg):
    """
    Função que busca tipo sistema (3F, 3F + N, ...), tipo alimentação e formação do cabo configurada na função
    selecionada.
    Args:
        os_str → String do código da ordem de serviço. (String)
        id_fg → Id da função selecionada. (Integer)
    Returns:
        dict_infos_f → Dicionário com as informações da função. (Dict)
        nivel_tensao → Nível de tensão da função. (String)
    Obs:
        Se média tensão, assume sistema 3F.
    """
    os_id = search_id_area_os(os_str)
    obj_fg = TbFuncaoGeral.objects.get(tb_fg_id=id_fg)
    tip_f = obj_fg.tb_fg_tipo
    tip_cabo_f = obj_fg.tb_fg_id_tc.tb_tc_f_nome
    desc = obj_fg.tb_fg_desc
    id_fos = TbFuncaoOs.objects.get(tb_fos_id_os=os_id, tb_fos_id_fg=id_fg).pk
    obj_sistema_calc_bt = TbConfigCalcCabosBt.objects.filter(tb_c_cc_bt_id_func_os=id_fos).first()
    if obj_sistema_calc_bt is None:
        tip_sis = sistema_3F
        nivel_tensao = nivel_tensao_mt
    else:
        tip_sis = TbSistemaLigacao.objects.filter(tb_sis_lig_id=obj_sistema_calc_bt.tb_c_cc_bt_id_sistema).first().tb_sis_lig_tipo
        nivel_tensao = nivel_tensao_bt
    dict_infos_f = {}
    dict_infos_f.update({'sistema_ligacao': tip_sis})
    dict_infos_f.update({'tipo_funcao': tip_f})
    dict_infos_f.update({'tipo_cabo': tip_cabo_f})
    dict_infos_f.update({'descricao_funcao': desc})
    return dict_infos_f, nivel_tensao


def func_compose_lines_bornes(obj_inf_sis):
    """
    Função que compõe o dicionário com as informações de quantidades de colunas dos bornes conforme sistema.
    Args:
        obj_inf_sis → Objeto do sistema de ligação. (TbInfoSistema)
    Returns:
        dict_compose_columns → Dicionário com as informações de quantidades de colunas dos bornes. (Dict)
        {'terra': Booleano que indica se há coluna terra,
         'neutro': Booleano que indica se há coluna neutro,
         'quant_linhas': Quantidade de linhas dos bornes (Integer)}
    """
    dict_compose_lines = {'terra': False, 'neutro': False}
    terra = obj_inf_sis.tb_inf_sis_terra
    neutro = obj_inf_sis.tb_inf_sis_neutro
    quant_columns = convert_str_to_int(obj_inf_sis.tb_inf_sis_quant_vias)
    if terra:
        quant_columns -= 1
        dict_compose_lines['terra'] = True
    if neutro:
        quant_columns -= 1
        dict_compose_lines['neutro'] = True
    dict_compose_lines.update({'quant_linhas': quant_columns})
    return dict_compose_lines


def func_search_color_in_code(dict_map_color_vias):
    """
    Função que agrupa as cores dado um codigo de material.
    Args:
        dict_map_color_vias → Dicionário com os códigos a1Mat para receber as cores das veias. (Dict)
    Returns:
        dict_map_color_vias → Dicionário com as cores das veias. (Dict)
    """
    for tipo_cabo, dict_code in dict_map_color_vias.items():
        for code_cabo, list_colors in dict_code.items():
            text_color = get_colors_cables_a1mat(code_cabo)
            list_color = func_split_color_vias(text_color)
            list_colors.extend(list_color)
    return dict_map_color_vias


def func_compose_code_for_veias(os_str, id_fg):
    """
    Função que monta o dicionário com os códigos a1Mat para receber as cores das veias conforme a função selecionada.
    Args:
        os_str → String do código da ordem de serviço. (String)
        id_fg → Id da função selecionada. (Integer)
    Returns:
        dict_map_color_vias → Dicionário com as cores das veias. (Dict)
    """
    dict_code_cabos = {cabo_uni: {}, cabo_bi: {}, cabo_tri: {}, cabo_tetra: {}, cabo_penta: {}, cabo_shield: {}}
    obj_cab_cod = TbImportacaoCaboCodigo.objects.filter(tb_imp_cod_id_fos=TbFuncaoOs.objects.get(tb_fos_id_os=search_id_area_os(os_str), tb_fos_id_fg=id_fg).pk).first()
    if obj_cab_cod:
        try:
            dict_code_cabos[cabo_uni].update({obj_cab_cod.tb_imp_cod_unipolar: []})
            dict_code_cabos[cabo_bi].update({obj_cab_cod.tb_imp_cod_bipolar: []})
            dict_code_cabos[cabo_tri].update({obj_cab_cod.tb_imp_cod_tripolar: []})
            dict_code_cabos[cabo_tetra].update({obj_cab_cod.tb_imp_cod_tetrapolar: []})
            dict_code_cabos[cabo_penta].update({obj_cab_cod.tb_imp_cod_pentapolar: []})
            dict_code_cabos[cabo_shield].update({obj_cab_cod.tb_imp_cod_shield: []})
        except AttributeError:
            pass
    return dict_code_cabos


def func_split_color_vias(text_colors):
    """
    Função que separa as cores das veias do cabo a partir da descrição do texto do material.
    Args:
        color_text → Texto com as cores das veias. (String)
    Returns:
        list_colors → Lista com as cores das veias. (List)
    Obs:
        Se texto da descrição mudar o tipo, é possível que não funcione essa função.
    """
    list_colors = []
    expect_colors = ['Pt', 'Br', 'Vm', 'Az', 'Vd', 'Cz', 'Am', 'Va', 'Ac' ]
    sigla_init = 0
    for i in range(len(text_colors)):
        if sigla_init >= len(text_colors):
            break
        sigla_color = text_colors[sigla_init]
        for l in text_colors[i+1:]:
            sigla_color += l
            if sigla_color in expect_colors:
                list_colors.append(sigla_color)
                sigla_init = i + len(sigla_color)
                break

    list_colors = []
    for num_letters in range(len(text_colors)):
        sigla_color = ''
        for n ,l in enumerate(text_colors[num_letters:]):
            sigla_color += l
            if sigla_color == ' ':
                break
            if sigla_color in expect_colors:
                list_colors.append(sigla_color)
                break
            elif n >= 2:
                break
    return list_colors


def func_map_tipo_cabo_regua(reg):
    """
    Função que mapeia o tipo de cabo conforme a régua selecionada.
    Args:
        regua → Nome da régua. (String)
    Returns:
        tipo_cabo → Tipo do cabo. (String)
    """
    if reg == 'regua_fase':
        tipo_cabo = 'FASE'
    elif reg == 'regua_neutro':
        tipo_cabo = 'NEUTRO'
    elif reg == 'regua_terra':
        tipo_cabo = 'TERRA'
    else:
        tipo_cabo = ''
    return tipo_cabo


def func_deleta_reguas(obj_fg,  data_reg_bor):
    """
    Função que deleta os registros de réguas e bornes associados a uma função em cascata.
    Args:
        obj_fg → Objeto da função geral. (TbFuncaoGeral)
    Returns:
        Não tem.
    """
    list_obj_regua = TbCadastroReguasOs.objects.filter(id_fg=obj_fg, a1_mat_code=data_reg_bor, utilidade_cabo__in=['FASE', 'NEUTRO', 'TERRA'])
    for obj_reg in list_obj_regua:
        obj_reg.delete()


def func_busca_bornes_cadastrados(id_fg, formacao=None):
    """
    Função que busca os bornes já cadastrados para uma função.
    Args:
        id_fg → Id da função selecionada. (Integer)
        formacao → Formação específica para filtrar (opcional). (String)
    Returns:
        dict_bornes → Dicionário com os bornes cadastrados por formação. (Dict)
    """
    try:
        dict_bornes_cadastrados = {}
        dict_formacoes = {}

        obj_fg = TbFuncaoGeral.objects.filter(pk=id_fg).first() # Se usar get e não tiver o registro dá erro de execução.
        
        if not obj_fg:
            return None  # Função não encontrada
        
        reguas_cadastradas = TbCadastroReguasOs.objects.filter(id_fg=obj_fg, utilidade_cabo__in=LIST_STRING_UTILIDADE_CABO)
        
        # Se uma formação específica foi passada, filtra por ela
        if formacao:
            reguas_cadastradas = reguas_cadastradas.filter(tipo_form_categoria__iexact=formacao)

        if reguas_cadastradas:

            for regua in reguas_cadastradas:

                formacao_regua = regua.tipo_form_categoria.lower()
                codigo_material = regua.a1_mat_code
                utilidade = regua.utilidade_cabo

                if formacao_regua not in dict_formacoes:
                    dict_formacoes[formacao_regua] = {'codigo_material': codigo_material, 'reguas': {}}

                # Lista NOVA para cada régua
                list_bornes = []
                bornes = TbCadastroBornesOs.objects.filter(id_cadas_reg=regua)

                for borne in bornes:
                    # A mesma cor preenche origem e destino (é a mesma veia)
                    list_bornes.append({
                        'borne_orig': borne.cod_orig, 
                        'borne_dest': borne.cod_dest, 
                        'veia_orig': borne.cor_via,
                        'veia_dest': borne.cor_via
                    })

                dict_formacoes[formacao_regua]['reguas'][utilidade.lower()] = {'regua_orig': regua.cod_orig, 'regua_dest': regua.cod_dest, 'bornes': list_bornes}

            dict_bornes_cadastrados['bornes_salvos'] = dict_formacoes
            return dict_bornes_cadastrados
        else:
            # Não há bornes cadastrados, retorna None
            return None
    except Exception as e:
        print(f"Erro ao buscar bornes cadastrados: {e}")
        return None




def aux_generate_dict_regua_borne(obj_lig):
    """
    Função auxiliar que gera o dicionário com as informações das réguas e bornes cadastrados na base de dados para ser
    usado na geração de documentos.
    Args:
        obj_lig → Objeto da ligação. (TbLigacaoOs)
        obj_lc → Objeto da lista de cabos. (TbListaCabos)
    """
    try:
        obj_fg = obj_lig.tb_lig_id_fos.tb_fos_id_fg
        dict_regua_borne = {}
        list_utilidade_cabo = ['FASE', 'NEUTRO', 'TERRA']
        for form in list_form:
            form_upper = form.upper()
            obj_list_cadas_reg_os_polaridade = TbCadastroReguasOs.objects.filter(tb_cadas_reg_id_fg=obj_fg, tb_cadas_reg_tipo_form_categoria=form_upper, tb_cadas_reg_utilidade_cabo__in=list_utilidade_cabo)
            if obj_list_cadas_reg_os_polaridade:
                dict_regua_borne.update({form_upper: {}})
                for util in list_utilidade_cabo:
                    obj_cadas_reg_os_utilidade = TbCadastroReguasOs.objects.filter(tb_cadas_reg_id_fg=obj_fg, tb_cadas_reg_tipo_form_categoria=form_upper, tb_cadas_reg_utilidade_cabo=util).first()
                    if obj_cadas_reg_os_utilidade is None:
                        continue
                    dict_regua_borne[form_upper].update({util: {'ORIGEM': {key_regua_orig: obj_cadas_reg_os_utilidade.tb_cadas_reg_cod_orig, key_borne_orig: []}}})
                    dict_regua_borne[form_upper][util].update({'DESTINO': {key_regua_dest: obj_cadas_reg_os_utilidade.tb_cadas_reg_cod_dest, key_borne_dest: []}})
                    obj_list_cadas_bornes_os = TbCadastroBornesOs.objects.filter(tb_cadas_bor_os_id_cadas_reg=obj_cadas_reg_os_utilidade.pk)
                    for color_borne in obj_list_cadas_bornes_os:
                        dict_regua_borne[form_upper][util]['ORIGEM'][key_borne_orig].append({color_borne.tb_cadas_bor_os_cor_via: color_borne.tb_cadas_bor_os_nome_orig})
                        dict_regua_borne[form_upper][util]['DESTINO'][key_borne_dest].append({color_borne.tb_cadas_bor_os_cor_via: color_borne.tb_cadas_bor_os_nome_dest})
                    color_list = "\n".join(obj_cadas_bornes.tb_cadas_bor_os_cor_via for obj_cadas_bornes in obj_list_cadas_bornes_os)
                    tag_borne_orig_list = "\n".join(obj_cadas_bornes.tb_cadas_bor_os_nome_orig for obj_cadas_bornes in obj_list_cadas_bornes_os)
                    tag_borne_dest_list = "\n".join(obj_cadas_bornes.tb_cadas_bor_os_nome_dest for obj_cadas_bornes in obj_list_cadas_bornes_os)
                    dict_regua_borne[form_upper][util]['ORIGEM'].update({'COR': color_list}), dict_regua_borne[form_upper][util]['DESTINO'].update({'COR': color_list})
                    dict_regua_borne[form_upper][util]['ORIGEM'].update({'LISTA_BORNES': tag_borne_orig_list}), dict_regua_borne[form_upper][util]['DESTINO'].update({'LISTA_BORNES': tag_borne_dest_list})
        return dict_regua_borne
    except Exception as e:
        print(e)


def func_search_code_in_form(obj_lig):
    """
    Função que busca o código do material para o cabo calculado, ou seja, após calculado é possível encontrar um
    codigo a1mat, pois temos a informação se é unipolar ou multipolar.
    Args:
        obj_lig → Objeto de ligação. (TbLigacaoOs)
    Returns:
        coda1mat → Código do material. (String)
    """
    try:
        qs_column = func_map_form_tag_cabo(obj_lig)
        if qs_column is not None:
            coda1mat = TbImportacaoCaboCodigo.objects.filter(tb_imp_cod_id_fos=obj_lig.tb_lig_id_fos.pk).values_list(qs_column, flat=True).first()
        else:
            coda1mat = ''
        return coda1mat
    except Exception as e:
        print(e)


def func_map_form_tag_cabo(obj_lig):
    """
    Função que mapeia o tipo do cabo para o campo correspondente na tabela de importação de códigos de cabos.
    Args:
        obj_lig → Objeto de ligação. (TbLigacaoOs)
    Returns:
        tag_campo → Nome da coluna na tabela de importação de códigos de cabos.
    """
    id_lista_cabos = TbListaCabos.objects.filter(tb_lista_cabos_id_lig=obj_lig.pk)
    obj_lista_cabos_tags = TbListaCabosTags.objects.filter(tb_lc_tags_id_lc__in=id_lista_cabos).first()
    if obj_lista_cabos_tags:
        cabo_tipo = obj_lista_cabos_tags.tb_lc_tags_form_cabo
        dict_columns_importacao_cabo_codigo = {cabo_uni_form:    'tb_imp_cod_unipolar',
                                               cabo_bi_form:     'tb_imp_cod_bipolar',
                                               cabo_tri_form:    'tb_imp_cod_tripolar',
                                               cabo_tetra_form:  'tb_imp_cod_tetrapolar',
                                               cabo_penta_form:  'tb_imp_cod_pentapolar',
                                               cabo_shield_form: 'tb_imp_cod_shield'}
        return dict_columns_importacao_cabo_codigo.get(cabo_tipo)
    else:
        return None


def aux_choice_regua_borne(dict_regua_borne, ObjLcTags):
    """
    Função auxiliar que filtra os valores de regua e borne de interesse para geração da lista de cabos.
    Args:
        dict_regua_borne → Dicionário
    """
    try:
        utilidade_cabo = func_adjust_utilidade_cabo(ObjLcTags)
        form = func_map_form_tag_cabo_for_crud(ObjLcTags)
        info_orig = dict_regua_borne[form][utilidade_cabo]['ORIGEM']
        info_dest = dict_regua_borne[form][utilidade_cabo]['DESTINO']
        return info_orig, info_dest
    except:
        pass


def func_adjust_utilidade_cabo(ObjLcTags):
    """
    Função que ajusta a utilidade do cabo conforme o nível de tensão. (Ajusta o erro conceitual em tb_lista_cabos_tags)
    Args:
        ObjLcTags → Objeto da tag do cabo. (TbListaCabosTags)
    Returns:
        utilidade → Utilidade do cabo ajustada. (String)
    """
    try:
        utilidade = ObjLcTags.tb_lc_tags_nivel_tensao
        if utilidade in ['BT', 'MT']:
            utilidade = 'FASE'
        return utilidade
    except Exception as e:
        print(e)

def func_map_form_tag_cabo_for_crud(ObjLcTags):
    """
    Função que mapeia o tipo do cabo para o campo correspondente em tb_lista_cabos_tags
    """
    try:
        form = ObjLcTags.tb_lc_tags_form_cabo
        dict_map_form_tag_cabo_for_crud = {cabo_uni_form: 'UNIPOLAR',
                                           cabo_bi_form: 'BIPOLAR',
                                           cabo_tri_form: 'TRIPOLAR',
                                           cabo_tetra_form: 'TETRAPOLAR',
                                           cabo_penta_form: 'PENTAPOLAR',
                                           cabo_shield_form: 'TRIPOLAR+BL'}
        return dict_map_form_tag_cabo_for_crud.get(form)
    except Exception as e:
        print(e)




def create_path_to_dwg(base_directory: str, project_code: str, equipment_tag: str) -> str:
    """
    Gera o caminho absoluto ou relativo para um arquivo .dwg específico.
    """
    # 1. Garante que o nome do arquivo tenha a extensão correta
    filename = f"{equipment_tag}.dwg"
    # 2. Constrói o caminho de forma segura para qualquer sistema operacional
    full_path = os.path.join(base_directory, project_code, filename)
    # 3. Retorna o caminho final como uma string
    return full_path
    

# ----------------------------------------------------------------------------------------------------------------------



#if obj_lc:
        #    formacao_cabo = obj_lc.first().tb_lista_cabos_polaridade
        #    if formacao_cabo == 'UNIPOLAR':
        #        num_quant_inter = obj_lc.tb_lista_cabos_quant_sec
        #        dict_type_regua_borne = {'FASE': {}, 'NEUTRO': {}, 'TERRA': {}}
#
        #        obj_fg = obj_lig.tb_lig_id_fos.tb_fos_id_fg
        #        for tipo_cabo_regua in dict_type_regua_borne.keys():
        #            code_a1mat = func_search_code_in_form(obj_lig)
        #            obj_cadas_reg_os = TbCadastroReguasOs.objects.filter(tb_cadas_reg_id_fg=obj_fg, tb_cadas_reg_a1_mat_code=code_a1mat, tb_cadas_reg_tipo_cabo=tipo_cabo_regua).first()
        #            if obj_cadas_reg_os:
        #                code_regua_orig = obj_cadas_reg_os.tb_cadas_reg_cod_orig
        #                code_regua_dest = obj_cadas_reg_os.tb_cadas_reg_cod_dest
        #                obj_list_bornes_os = TbCadastroBornesOs.objects.filter(tb_cadas_bor_os_id_cadas_reg=obj_cadas_reg_os)
        #                # colors = [TbCadastroBornesOs.objects.filter(tb_cadas_bor_os_id_cadas_reg=)]
        #                for borne in obj_list_bornes_os:
        #                    dict_type_regua_borne[tipo_cabo_regua].update({code_regua_orig:{borne.tb_cadas_bor_os_nome_orig: borne.tb_cadas_bor_os_cor_via}})
        #    else:
        #        ...
        #    print()