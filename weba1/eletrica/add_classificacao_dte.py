from .materiais_elet import *
from .models import *
from .tipicos import CadControl
from time import sleep, time
from eletrica.add_a1_pro2 import funcao_aux_inserir_dados_autocad, funcao_add_a1_armazenar_dados_indice, funcao_aux_selecionar_e_deletar

import win32com.client
import pythoncom
import time
import os
# **********************************************************************************************************************
#                                               FUNÇÕES GLOBAIS
# **********************************************************************************************************************
# PARA GERAR TXT COM TODOS OS MATERIAIS NÃO ENCONTRADOS:
dicionario_erros = {}
dicionario_erros_geral_dwg = {}
# **********************************************************************************************************************
#                                           FUNÇÕES AUXILIÁRES GERAIS
# **********************************************************************************************************************
def funcao_puxa_pk_os(ordem_servico):
    os_pk = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico).pk
    return os_pk

def funcao_puxa_objeto_os(ordem_servico):
    os_object = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    return os_object

# **********************************************************************************************************************
#                                           BUSCAS NO DATABASE (db_a1_pro_2)
# **********************************************************************************************************************
# Retorna todos os diametros dos eletrodutos da tabela (tp_tipicos_forca_diameter_eletroduct).
def funcao_retorna_diametros_eletroduto():
    """
    Retorna todos os diametros dos eletrodutos da tabela (tp_tipicos_forca_diameter_eletroduct).
    Args:
        Não possui.

    Returns:
        valores_tb_diameter_tip_desc: Uma lista contendo os diâmetros dos eletrodutos.

       [
        'diametro n',
        'diametro n+1',
        .
        .
        .
        diametro n-esimo',
       ]
   """
    queryObject = TbTipicosForcaDiameterEletroduct.objects.filter().all()
    lista_valores = [celula.tb_diameter_tip_desc for celula in queryObject]

    return lista_valores

# Retorna os acessórios da tabela acessórios (tb_acessorios) relacionado a ordem de serviço.
def funcao_retorna_acessorios(ordem_servico, area):

    """
     Retorna os acessórios da tabela acessórios (tb_acessorios) relacionado a ordem de serviço.
     Args:
         ordem_servico: Valor em string da ordem de serviço. (String)

     Returns:
         nomeAessorios_tb_acessorios: Uma lista contendo os acessórios.

          [
           'acessório n',
           'acessório n+1',
           .
           .
           .
           acessório n-esimo',
          ]
     """
    query_tb_os_projeto = funcao_puxa_objeto_os(ordem_servico)
    id_os = query_tb_os_projeto.pk
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    lista_tags = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=TagInOs)]
    ids_acessorio_eqp = [celula.pk for celula in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=lista_tags, tb_ace_eqp_id_acess_os=id_os)]
    query_tb_acessorio_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=query_tb_os_projeto)
    pkAcessorios_in_tb_acessorio_os = [celula.tb_acess_os_id_acess.pk for celula in query_tb_acessorio_os]
    nomeAessorios_tb_acessorios = [i.tb_acess_nome for i in
                                   TbAcessorios.objects.filter(tb_acess_id__in=pkAcessorios_in_tb_acessorio_os)]

    return nomeAessorios_tb_acessorios

# Retorna os acessórios da tabela acessórios (tb_acessorios) relacionado com a ordem de serviço e os diametros dos
# eletrodutos da tabela (tp_tipicos_forca_diameter_eletroduct).
def funcao_exibe_diametros_e_acessorios(ordem_servico, area):
    """
    Retorna os acessórios da tabela acessórios (tb_acessorios) relacionado com a ordem de serviço e os diametros dos
    eletrodutos da tabela (tp_tipicos_forca_diameter_eletroduct).
    Args:
        ordem_servico: String da ordem de serviço. (String)

    Returns:
        dict_acess_diams_cadstros: Dicionário com os diâmetros e acessorios (Dicionário)

    {"DIAMETROS": lista_diametros,
     "LISTA_ACESSORIOS": lista_acessorios,
     "ACESSORIOS_CADASTRADOS": lista_acessorios_cadastrados
     }

     observação:
         lista_acessorios: lista de acessórios;
         lista_diametros: lista de diametros;
         lista_acessorios_cadastrados: lista de acessórios cadastrados;
    """

    lista_acessorios = funcao_retorna_acessorios(ordem_servico, area)
    lista_diametros = funcao_retorna_diametros_eletroduto()
    lista_acessorios_cadastrados = funcao_exibe_cadastrados(ordem_servico, area)

    dict_acess_diams_cadstros = {"DIAMETROS": lista_diametros,
                                 "LISTA_ACESSORIOS": lista_acessorios,
                                 "ACESSORIOS_CADASTRADOS": lista_acessorios_cadastrados}

    return dict_acess_diams_cadstros

# Retorna as caracteristicas (isol, formacao, secao ...) de um acessório de entrada.
def funcao_pesquisa_infos_acessorios(ordem_servico, acessorios):
    """
    Retorna as caracteristicas/conteúdo das tabelas
    tb_isol,
    tb_formacao,
    tb_secao,
    tb_secao
    do respectivo acessório input.

    Retorna o campo descrição da tabela tb_acessorios.

    Args:
    os: valor da ordem de serviço.
    acessorios: abreviação do acessorio.

    Returns:
    dicionario_infos: dicionário contendo as caracteristicas do acessorio.

    {'DESCRICAO': acessorio_descricao,
     'FORMACAO': formacao,
     'SECAO': secao,
     'ISOLACAO': isolacao,
     'CLASSE ISOLACAO': classe_isolacao}
     """

    queryset_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    queryset_acessorio = TbAcessorios.objects.get(tb_acess_nome=acessorios)
    id_acessorio = TbAcessoriosOs.objects.get(tb_acess_os_id_os_p=queryset_os,
                                              tb_acess_os_id_acess=queryset_acessorio).tb_acess_os_id
    query_setup = TbSetupAcessorios.objects.get(tb_setup_acess_id_acess_os=id_acessorio)

    # CONSULTA DESCRIÇÃO DO ACESSÓRIO
    acessorio_descricao = queryset_acessorio.tb_acess_desc

    # FORMAÇÃO
    formacao = query_setup.tb_setup_acess_id_form.tb_form_desc

    # SECAO
    secao = query_setup.tb_setup_acess_id_sec.tb_sec_desc

    # ISOLAÇÃO
    isolacao = query_setup.tb_setup_acess_id_isol.tb_isol_material

    # CLASSE ISOLAÇÃO
    classe_isolacao = query_setup.tb_setup_acess_ci_id_iso.tb_list_ci_desc

    dicionario_infos = {'DESCRICAO': acessorio_descricao,
                        "FORMACAO": formacao,
                        'SECAO': secao,
                        'ISOLACAO': isolacao,
                        'CLASSE ISOLACAO': classe_isolacao}

    return dicionario_infos

# Retorna os acessórios que já foram cadastrados em tb_tipios_forca_acessdiams.
def funcao_exibe_cadastrados(ordem_servico, area):
    """
    Retorna os acessórios que já foram cadastrados em tb_tipios_forca_acessdiams.

    Args:
    ordem_servico: valor da ordem.

    Returns:
    nomes_tb_acessorios: lista contendo os acessórios cadastrados.

       [
        'acessório n',
        'acessório n+1',
        .
        .
        .
        acessório n-esimo',
       ]
    """

    query_tb_os_projeto = funcao_puxa_objeto_os(ordem_servico)
    query_tb_acessorios_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=query_tb_os_projeto)
    pkacessorio = [celula.pk for celula in query_tb_acessorios_os]
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    lista_tags = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=TagInOs)]
    # Etapas de verificação:
    query_verificacao_cadastro_1 = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio__in=pkacessorio)
    verificacao_cadastro_2 = [celula.tb_acessdiams_tip_tipoacessorio.pk for celula in query_verificacao_cadastro_1]
    query_verificacao_cadastro_3 = TbAcessoriosOs.objects.filter(tb_acess_os_id_acess__in=lista_tags, tb_acess_os_id__in=verificacao_cadastro_2)
    verificacao_cadastro_4 = [celula.tb_acess_os_id_acess.pk for celula in query_verificacao_cadastro_3]
    query_tb_acessorios = TbAcessorios.objects.filter(tb_acess_id__in=verificacao_cadastro_4)
    nomes_tb_acessorios = [celula.tb_acess_nome for celula in query_tb_acessorios]

    return nomes_tb_acessorios

# **********************************************************************************************************************
#                                  P/ PROCESSAMENTO DOS DWG DE MOTORES
# **********************************************************************************************************************
# Consulta que busca pela ordem de serviço os códigos dos típicos de motores e retorna a lista de todos os típicos sem
# repetição.
def funcao_exibe_tipicos_motores(ordem_servico, area):

    """
    Função auxiliar de funcao_cria_cabecalho_motores. Consulta que busca pela ordem de serviço os códigos dos típicos de
    motores e retorna a lista de todos os típicos sem repetição.
    args:
        ordem_servico: variável com o valor da ordem de serviço.
    Returns:
        pk_tipico_forca_set: lista com todos os típicos sem repetição que foram encontrados pela query.

        [TÍPICO N,
         TÍPICO N+1,
         .
         .
         .
         TÍPICO N-ENÉSIMO
         ]
    """

    os = funcao_puxa_objeto_os(ordem_servico)
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    query_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os, tb_eq_ele_tag__in=TagInOs)
    id_equip_eletric = [celula.tb_eq_ele_id for celula in query_equip_eletric]

    query_tipico_forca = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq_id__in=id_equip_eletric)
    pk_tipico_forca = [celula.tb_equipamento_tip_cod for celula in query_tipico_forca]
    pk_tipico_forca_set = set(pk_tipico_forca)

    return pk_tipico_forca_set

# Função auxiliar de funcao_cria_cabecalho_motores. Consulta que busca os campos de cada cabeçalho de cada folha.
def funcao_exibe_docs_tipicos(id_docs_tipicos):

    """
    Função auxiliar de funcao_cria_cabecalho_motores. Consulta que busca os campos de cada cabeçalho de cada folha.
    Args:
        id_docs_tipicos:
    Returns:
        dict_docs: Dicionário com os valores do objeto cabeçalho do dwg.
    """
    try:
        query_doc_tipico = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_docs_tipicos)
    except TbDocumentosDetalhesTipicos.DoesNotExist:
        return {'error': 'Documento típico não encontrado'}

    campos = {
        'DETALHES_TIPICOS': 'tb_doc_dt_desc_doc',
        'TÍPICO': 'tb_doc_dt_desc_tipo',
        'DESCRICAO': 'tb_doc_dt_desc_area',
        'NUMDOC': 'tb_doc_dt_num_doc',
        'REVISAO': 'tb_doc_dt_rev_a1',
        'NÚMERO_CLIENTE': 'tb_doc_dt_num_cliente',
        'REVISAO_CLIENTE': 'tb_doc_dt_rev_cliente'
    }

    dict_docs = {'Titulo_tipico': {campo: getattr(query_doc_tipico, atributo, '') if getattr(query_doc_tipico, atributo) is not None else '' for campo, atributo in campos.items()}}

    return dict_docs

# Essa função cria o cabeçalho dos dwg motores. O retorno dessa função é usado para inserir os campos no dwg.
def funcao_cria_cabecalho_motores(id_docs_tipicos, ordem_servico, area, folha):

    """
    Essa função cria o dicionário para preencher o cabeçalho dos dwg motores. O retorno dessa função é usado para
    inserir os campos no dwg.
    Args:
        id_docs_tipicos: Request do front-end. Trata-se do valor associado a ordem de serviço. (String)
        ordem_servico: Ordem de serviço. (String)
    Returns:
        lista_docs_motores: lista com os valores de cabecalho para todas as folhas.
    """
    dict_docs_motores = {}
    lista_docs_motores = []
    dict_motores = funcao_exibe_tipicos_motores(ordem_servico, area)
    dict_docs = funcao_exibe_docs_tipicos(id_docs_tipicos)

    dict_tipico_tag = funcao_cria_tipico_motor_tags(ordem_servico, area)

    chave = list(dict_docs.keys())
    NUM = folha

    for codigo_tipico in dict_motores:

        dict_docs[chave[0]]['CODIGO'] = codigo_tipico
        dict_docs[chave[0]]['FOLHA'] = NUM
        dict_docs_motores[chave[0]] = dict_docs[chave[0]].copy()
        dict_docs_motores['Formato'] = {}
        dict_docs_motores['Formato']['QUANT'] = len(dict_tipico_tag[codigo_tipico])
        lista_docs_motores.append(dict_docs_motores.copy())
        NUM += 1

    return lista_docs_motores

def funcao_cria_tipico_motor_tags(ordem_servico, area):

    """
    Função que cria um dicionário, onde cada típico (chave) guarda seus respectivos TAG MOTOR.
    Args:
        ordem_servico: String com o código da ordem de serviço. (string)
    Returns:
        dict_tipicos_tag:
        {TIPICO MOTOR 1: [TAG 1, TAG 2, ..., TAG N]
         TIPICO MOTOR 2: [...]
         ...
        }
    """

    os = funcao_puxa_objeto_os(ordem_servico)

    TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    query_equip_eletric_1 = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os, tb_eq_ele_tag__in=TagInOs)
    id_equip_eletric = [celula.pk for celula in query_equip_eletric_1]
    query_tipicos_forca_1 = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq_id__in=id_equip_eletric)
    tipicos_forca = [celula.tb_equipamento_tip_cod for celula in query_tipicos_forca_1]
    pk_tipicos_forca = [celula.tb_equipamento_tip_eq_id for celula in query_tipicos_forca_1]

    query_equip_eletric_2 = TbEquipEletric.objects.filter(tb_eq_ele_id__in=pk_tipicos_forca, tb_eq_ele_tag__in=TagInOs)
    tipicos_forca_tag = [celula.tb_eq_ele_tag for celula in query_equip_eletric_2]

    tipicos_forca_set = set(tipicos_forca)
    dict_tipicos_tag = {}

    for item in tipicos_forca_set:

        query_tipicos_forca_2 = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod__in=[item])
        pk_tipicos_forca_2 = [celula.tb_equipamento_tip_eq_id for celula in query_tipicos_forca_2]
        query_equip_eletric_3 = TbEquipEletric.objects.filter(tb_eq_ele_id__in=pk_tipicos_forca_2, tb_eq_ele_tag__in=TagInOs)
        pk_equip_eletric_3 = [celula.tb_eq_ele_tag for celula in query_equip_eletric_3]
        dict_tipicos_tag[item] = pk_equip_eletric_3

    return dict_tipicos_tag

# Função que cria um dicionário onde a chave é o tipo de área e o valor é um dicionário de códigos de materiais e as
# quantidades associadas a esse código.
def funcao_cria_info_area_motores(tipo_area, os):
    """
    Função que cria um dicionário onde a chave é o tipo de área e o valor é um dicionário de códigos de materiais e as
    quantidades associadas a esse código.
    Args:
         tipo_area: String que define a área de instalação do motor. (Tipo String)
         os: Registro da ordem de serviço. (Tipo modificado)
    Returns:
         info: dicionário com informações sobre os materiais de um tipo de área em específico.

         {'tipo_area': {'codigo_eletroduto': '', 'quantitativo_eletroduto': '', 'codigo_fixacao_eletroduto': '',
                        'quantidade_fixacao_eletroduto': '', 'codigo_bucha_acabamento': '', (...)
                        'materiais_fixacao_leito': [...]
                        }
         }

    Observação: O valor da chave materiais_fixacao_leito é uma lista de valores.
    """
    lista_tm_fc_nome = [
                        'ELETRODUTO',
                        'FIXACAO ELETRODUTO',
                        'BUCHA ACABAMENTO',
                        'BUCHA REDUCAO',
                        'PRENSA CABO',
                        'PRENSA CABO CAIXA',
                        'ELETRODUTO FLEXIVEL',
                        'CONECTER ELETRODUTOS',
                        'CONDULETE',
                        'LUVA'
                        ]

    chave = [
        ['codigo_eletroduto', 'quantidade_eletroduto'],
        ['codigo_fixacao_eletroduto', 'quantidade_fixacao_eletroduto'],
        ['codigo_bucha_acabamento', 'quantidade_bucha_acabamento'],
        ['codigo_bucha_reducao', 'quantidade_bucha_reducao'],
        ['codigo_prensa_cabo', 'quantidade_prensa_cabo'],
        ['codigo_prensa_cabo_caixa', 'quantidade_prensa_cabo_caixa'],
        ['codigo_eletroduto_flexivel', 'quantidade_eletroduto_flexivel'],
        ['codigo_conector_eletrodutos', 'quantidade_conector_eletrodutos'],
        ['codigo_condulete'],
        ['codigo_luva']
            ]

    query_tipicos_area = TbTipicosForcaArea.objects.get(tb_area_tip_desc=tipo_area).pk

    info = {}
    info_elementos = {}

    for i in range(10):

        try:

            pk_cod = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=query_tipicos_area,
                                                       tb_tm_fc_os=os,
                                                       tb_tm_fc_nome=lista_tm_fc_nome[i]).tb_tm_fc_cod

            pk_quant = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=query_tipicos_area,
                                                         tb_tm_fc_os=os,
                                                         tb_tm_fc_nome=lista_tm_fc_nome[i]).tb_tm_fc_quant

            valores = [pk_cod, pk_quant]

            for j in range(2):

                info_elementos[chave[i][j]] = valores[j]

        except:
            pass

    lista_fixacao_leito = []
    num = 1
    try:

        while True:
            query_tipos_forca = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=query_tipicos_area,
                                                                  tb_tm_fc_os=os,
                                                                  tb_tm_fc_nome=f'FIXACAO LEITO {num}')

            if not query_tipos_forca:
                break
            pk_tipos_forca_cod = query_tipos_forca.tb_tm_fc_cod
            pk_tipos_forca_quant = query_tipos_forca.tb_tm_fc_quant
            descricao_inicial = TbMaterial.objects.get(material_code=pk_tipos_forca_cod).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=pk_tipos_forca_cod).material_dimension
            descricao = descricao_inicial + descricao_final

            lista_fixacao_leito.append(f'{pk_tipos_forca_cod} 🡆 {descricao} 🡆 quantidade: {pk_tipos_forca_quant}')
            num += 1

    except:
        pass

    info_elementos['materiais_fixacao_leito'] = lista_fixacao_leito.copy()
    info[tipo_area] = info_elementos

    return info
# **********************************************************************************************************************
#                             GERAÇÃO DE DADOS MATERIAIS PARA INSERÇÃO NO DWG DE ~~MOTORES~~
# **********************************************************************************************************************
# Função auxiliar das função que processa dwg de motores. Determina campos dos materiais.
def funcao_materiais_motores(codigo_tipicos_motores, ordem_servico, area):
    """
    Função que contempla toda geração do dicionário com todos os materiais para motores.
    Args:
        codigo_tipicos_motores: lista com todos os motores associados a uma ordem de serviço. (lista)
        ordem_servico: valor em string da ordem de serviço. (String)
    Returns:
        dicionario_materiais_motores: dicionário onde a chave é o motor e o valor são os materiais. (Dicionário)
    """
    os = funcao_puxa_pk_os(ordem_servico)
    dicionario_materiais_motores = {}
    dicionario_indicadores = {}

    for codigo in codigo_tipicos_motores:

        item = 0

        if codigo not in dicionario_indicadores:
            dicionario_indicadores[codigo] = {}

        item, campos_lado_motor, indicadores = motor_aux_lado_motor(codigo, os, area, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_eletro, indicadores = motor_aux_material_eletroduto(codigo, os, area, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_bucha_infra, indicadores = motor_aux_bucha_terminal_infra(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_conector, indicadores = motor_aux_conector_eletroduto(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_eletro_flexivel, indicadores = motor_aux_material_eletroduto_flexivel(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_leito, indicadores = motor_aux_material_leito(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        dicionario_materiais_motores[codigo] = []

        if campos_lado_motor:
            for dicionarios_lado_motor in campos_lado_motor:
                dicionario_materiais_motores[codigo].append(dicionarios_lado_motor)

        if campos_eletro:
            for dicionarios_eletro in campos_eletro:
                dicionario_materiais_motores[codigo].append(dicionarios_eletro)

        if campos_bucha_infra:
            dicionario_materiais_motores[codigo].append(campos_bucha_infra)

        if campos_conector:
            for dicionarios_conectores in campos_conector:
                dicionario_materiais_motores[codigo].append(dicionarios_conectores)

        if campos_eletro_flexivel:
            for dicionarios_eletro_flexivel in campos_eletro_flexivel:
                dicionario_materiais_motores[codigo].append(dicionarios_eletro_flexivel)

        if campos_leito:
            for dicionarios_leito in campos_leito:
                dicionario_materiais_motores[codigo].append(dicionarios_leito)

    return dicionario_materiais_motores, dicionario_indicadores

# ~~~~~~~~~~~~~~~~~~~~~~ FUNÇÕES AUXILIARES MATERIAIS MOTORES:

# Função que devolve o dicionário com campos de MATERIAL PRENSA CABO CAIXA DO MOTOR.
def motor_aux_lado_motor(codigo, os, area, item):

    """
    Função que devolve lista de dicionário com campos de MATERIAL PRENSA CABO CAIXA DO MOTOR.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

          campos:[{'ITEM': item,
                 'CODA1': material,
                 'DESCRICAO': descricao,
                 'UNID': unidade,
                 'QUANT': quantidade}, -> PRENSA CABO MOTOR
                 {...} -> REDUÇÃO PARA MOTOR (SE PRECISAR)
                 ]

          dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """
    if codigo[10] != '0' and codigo[3] not in ['F', 'S']:

        dicionario_indicadores = {}
        lista_materiais_geral = []
        lista_erros = []
        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).pk

        # ~~~~~~~~~~~~ MATERIAL PRENSA CABO CAIXA DO MOTOR:
        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['PM-F1'] = item

            # DEFINE TIPO DE MATERIAL E DESCRIÇÃO:
            if codigo[10] == '1':
                codigo_tipo_material = 'NY'
                descricao_tipo_material = 'EM NYLON,'
            elif codigo[10] == '2':
                codigo_tipo_material = 'LT'
                descricao_tipo_material = 'EM LATÃO,'
            elif codigo[10] == '3':
                codigo_tipo_material = 'LN'
                descricao_tipo_material = 'EM LATÃO NIQUELADO,'
            elif codigo[10] == '4':
                codigo_tipo_material = 'AI'
                descricao_tipo_material = 'EM AÇO INOXIDÁVEL,'
            elif codigo[10] == '5':
                codigo_tipo_material = 'AL'
                descricao_tipo_material = 'EM LIGA DE ALUMÍNIO,'
            else:
                raise ValueError("Código de material desconhecido")

            # DEFINE TIPO DE ROSCA E DESCRIÇÃO:
            if codigo[8] == 'B':
                codigo_tipo_rosca = 'B'
                descricao_tipo_rosca = 'BSP,'
            elif codigo[8] == 'N':
                codigo_tipo_rosca = 'N'
                descricao_tipo_rosca = 'NPT,'
            elif codigo[8] == 'M':
                codigo_tipo_rosca = 'M'
                descricao_tipo_rosca = 'MÉTRICA,'
            else:
                raise ValueError("Código de rosca desconhecido")

            # BUSCA OS MATERIAIS NO BANCO DE DADOS:

            BuscaMats1 = TbMaterial.objects.filter(material_code__endswith=codigo_tipo_rosca,
                                                   material_short_desc__icontains='PRENSA CABO,')
            if codigo_tipo_rosca == 'M':
                codigo_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO CAIXA',
                                                                             tb_tm_fc_area=id_area,
                                                                             tb_tm_fc_os=os).tb_tm_fc_cod

                quantidade_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO CAIXA',
                                                                                 tb_tm_fc_area=id_area,
                                                                                 tb_tm_fc_os=os).tb_tm_fc_quant
            else:
                codigo_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                             tb_tm_fc_area=id_area,
                                                                             tb_tm_fc_os=os).tb_tm_fc_cod

                quantidade_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                                 tb_tm_fc_area=id_area,
                                                                                 tb_tm_fc_os=os).tb_tm_fc_quant
            if codigo[3] in ['L']:
                multiplicador = int(codigo[11])
                quantidade_prensa_cadastrado = quantidade_prensa_cadastrado * multiplicador
            BuscaMat2 = BuscaMats1.filter(material_short_desc__icontains=descricao_tipo_material,
                                          material_code__startswith=codigo_prensa_cadastrado)

            ListaDescricoes = [{'ID': i.pk, 'DESCRICAO': i.material_short_desc} for i in BuscaMat2]

            new_mat = {'ITEM': item,
                       'CODA1': '-',
                       'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO CAIXA DO MOTOR',
                       'UNID': '',
                       'QUANT': 0}
            if codigo[0] == 'A':
                secao_maxima_tipico = funcao_maior_diam_acessorios(codigo, os, area)
            else:
                secao_maxima_tipico = funcao_maior_diam_motor(codigo, os, area)

            achado = False
            for material in ListaDescricoes:

                range = funcao_extrai_range_secao(material['DESCRICAO'])

                MIN = float(secao_maxima_tipico)
                MAX = float(secao_maxima_tipico)
                if range['MIN'] <= MIN and range['MAX'] > MAX or range['MIN'] > MIN and range['MAX'] <= MAX:
                    new_mat['CODA1'] = TbMaterial.objects.get(pk=material['ID']).material_code
                    new_mat['UNID'] = TbMaterial.objects.get(pk=material['ID']).material_unit
                    new_mat['QUANT'] = quantidade_prensa_cadastrado
                    inicio_descricao = TbMaterial.objects.get(pk=material['ID']).material_short_desc
                    fim_descricao = TbMaterial.objects.get(pk=material['ID']).material_dimension
                    new_mat['DESCRICAO'] = inicio_descricao + fim_descricao
                    achado = True
                    break

            if not achado:
                new_mat = {'ITEM': item,
                           'CODA1': '-',
                           'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO CAIXA DO MOTOR',
                           'UNID': '',
                           'QUANT': 0}
                lista_erros.append(new_mat)

            lista_materiais_geral.append(new_mat)
        except:
            material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - PRENSA CABO CAIXA DO MOTOR'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

            lista_materiais_geral.append(campos)
            lista_erros.append(campos)

        # ~~~~~~~~~~~~ CASO PRENSA CABO EXISTIR; BUCHA REDUÇÃO CAIXA DE LIGAÇÃO DO MOTOR:

        # ~~~~~~~~~~~~ SE PRECISA DE REDUÇÃO:
        try:
            necessidade_reducao = True
            dimensao_material = TbMaterial.objects.get(material_code=new_mat['CODA1']).material_dimension

            if codigo[8] == 'M':
                dimensao_prensa_cabo = funcao_extrair_m_diametros(dimensao_material) + '”'
            else:
                dimensao_prensa_cabo = funcao_extrair_diametros(dimensao_material)

            diametro_furo = TbTipicosForcaFuroCaixaEquip.objects.get(tb_caixa_equip_tip_identify=codigo[9],
                                                                     tb_caixa_equip_tip_caract_cond=
                                                                     codigo[8]).tb_caixa_equip_tip_diam
            diametro_furo = diametro_furo + '”'
            if diametro_furo == dimensao_prensa_cabo:
                necessidade_reducao = False
        except:
            necessidade_reducao = False

        # ~~~~~~~~~~~~ SE PRECISAR:
        if necessidade_reducao:
            try:
                item += 1
                dicionario_indicadores['RM-F1'] = item
                campos = {'ITEM': item,
                          'CODA1': '-',
                          'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO MOTOR',
                          'UNID': '-',
                          'QUANT': 0}

                if codigo[8] != 'M':
                    dimensao_tipico = TbTipicosForcaDiameterEletroduct.objects.get(
                        tb_diameter_tip_desc__icontains=diametro_furo).tb_diameter_tip_desc

                else:
                    dimensao_tipico = diametro_furo

                procura_reducao = TbMaterial.objects.filter(material_code__startswith='JEBRRO')

                achado = False
                for busca in procura_reducao:
                    texto_busca = busca.material_dimension
                    range_bucha_reducao = funcao_extrair_range_diametros(texto_busca)

                    MIN = range_bucha_reducao['MIN']
                    MAX = range_bucha_reducao['MAX']
                    if MIN == dimensao_prensa_cabo and MAX == dimensao_tipico or MAX == dimensao_prensa_cabo and MIN == dimensao_tipico:
                        inicio_descricao_material = busca.material_short_desc
                        fim_descricao_material = busca.material_dimension
                        descricao_material = inicio_descricao_material + fim_descricao_material

                        campos = {'ITEM': item,
                                  'CODA1': busca.material_code,
                                  'DESCRICAO': descricao_material,
                                  'UNID': busca.material_unit,
                                  'QUANT': 1}
                        achado = True
                        break

                if not achado:
                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO MOTOR',
                              'UNID': '-',
                              'QUANT': 0}
                    lista_erros.append(campos)

                lista_materiais_geral.append(campos)

            except:
                campos = {'ITEM': item,
                          'CODA1': '-',
                          'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO DO MOTOR',
                          'UNID': '-',
                          'QUANT': 0}

                lista_materiais_geral.append(campos)
                lista_erros.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, lista_materiais_geral, dicionario_indicadores

    else:
        return item, None, None

# Função que devolve lista com dicionários de campos do material ELETRODUTO para motores.
# Para o eletroduto, temos: BRAÇADEIRA, PRENSA CABO E BUCHA DE REDUÇÃO.
def motor_aux_material_eletroduto(codigo, os, area, item):

    """
     Função que devolve lista de dicionários com campos do material ELETRODUTO para motores.
     Para o eletroduto, temos: BRAÇADEIRA, PRENSA CABO ...
      Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:    [{'ITEM': item,
                   'CODA1': material,
                   'DESCRICAO': descricao,
                   'UNID': unidade,
                   'QUANT': quantidade}
                   {...}
                   ...
                   ]

           dicionario_indicadores: {INDICADOR 1: item k,
                                    INDICADOR 2: item k+1,
                                    .
                                    .
                                    .
                                    INDICADOR n-ésimo: item k-ésimo
                                   }
    """

    if codigo[3] in ['B', 'F', 'P']:

        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).pk
        lista_materiais_geral = []
        dicionario_indicadores = {}
        lista_erros = []

        # ~~~~~~~~~~~~ ELETRODUTO:
        try:
            # INCREMENTO:
            item += 1

            # INDICADOR:
            dicionario_indicadores['EL-F1'] = item

            # CÓDIGO MATERIAL:
            material = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                         tb_tm_fc_os=os,
                                                         tb_tm_fc_nome='ELETRODUTO'
                                                         ).tb_tm_fc_cod
            tipo_rosca_eletroduto = codigo[5]
            if tipo_rosca_eletroduto == 'E':
                tipo_rosca_eletroduto = 'S'
            material = material + '0' + codigo[6] + tipo_rosca_eletroduto

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_nome='ELETRODUTO'
                                                           ).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

            lista_materiais_geral.append(campos)
        except:
            material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - ELETRODUTO'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

            lista_materiais_geral.append(campos)
            lista_erros.append(campos)

        # ~~~~~~~~~~~~ MATERIAL ABRAÇADEIRA ELETRODUTO:

        if codigo[4] == '1':
            try:
                # INCREMENTO:
                item += 1

                # INDICADOR:
                dicionario_indicadores['AB-F1'] = item

                # CÓDIGO MATERIAL:
                codigo_fixacao_eletroduto = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                                              tb_tm_fc_os=os,
                                                                              tb_tm_fc_nome='FIXACAO ELETRODUTO'
                                                                              ).tb_tm_fc_cod

                material = f'{codigo_fixacao_eletroduto}0{codigo[6]}0'

                # QUANTIDADE:
                quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                               tb_tm_fc_os=os,
                                                               tb_tm_fc_nome='FIXACAO ELETRODUTO'
                                                               ).tb_tm_fc_quant

                # DESCRIÇÃO:
                descricao_inicial = TbMaterial.objects.get(material_code=material).material_short_desc
                descricao_final = TbMaterial.objects.get(material_code=material).material_dimension
                descricao = descricao_inicial + descricao_final

                # UNIDADE:
                unidade = TbMaterial.objects.get(material_code=material).material_unit

                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}

                lista_materiais_geral.append(campos)
            except:
                material = '-'
                descricao = 'MATERIAL NÃO ENCONTRADO - ABRAÇADEIRA ELETRODUTO'
                unidade = '-'
                quantidade = 0
                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}

                lista_materiais_geral.append(campos)
                lista_erros.append(campos)

        # ~~~~~~~~~~~~ MATERIAL PRENSA CABO:
        if codigo[3] == 'P':
            try:
                # INCREMENTO:
                item += 1

                # INDICADOR:
                dicionario_indicadores['PE-F1'] = item

                # DEFINE TIPO DE MATERIAL E DESCRIÇÃO:
                if codigo[7] == '1':
                    codigo_tipo_material = 'NY'
                    descricao_tipo_material = 'EM NYLON,'
                elif codigo[7] == '2':
                    codigo_tipo_material = 'LT'
                    descricao_tipo_material = 'EM LATÃO,'
                elif codigo[7] == '3':
                    codigo_tipo_material = 'LN'
                    descricao_tipo_material = 'EM LATÃO NIQUELADO,'
                elif codigo[7] == '4':
                    codigo_tipo_material = 'AI'
                    descricao_tipo_material = 'EM AÇO INOXIDÁVEL,'
                elif codigo[7] == '5':
                    codigo_tipo_material = 'AL'
                    descricao_tipo_material = 'EM LIGA DE ALUMÍNIO,'
                else:
                    raise ValueError("Código de material desconhecido")

                # DEFINE TIPO DE ROSCA E DESCRIÇÃO:
                if codigo[5] == 'B':
                    codigo_tipo_rosca = 'B'
                    descricao_tipo_rosca = 'BSP,'
                elif codigo[5] == 'N':
                    codigo_tipo_rosca = 'N'
                    descricao_tipo_rosca = 'NPT,'
                else:
                    raise ValueError("Código de rosca desconhecido")

                codigo_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                             tb_tm_fc_area=id_area,
                                                                             tb_tm_fc_os=os).tb_tm_fc_cod

                quantidade_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                                 tb_tm_fc_area=id_area,
                                                                                 tb_tm_fc_os=os).tb_tm_fc_quant

                # BUSCA OS MATERIAIS NO BANCO DE DADOS:
                BuscaMats1 = TbMaterial.objects.filter(material_code__endswith=codigo_tipo_rosca,
                                                       material_short_desc__icontains='PRENSA CABO,')

                BuscaMat2 = BuscaMats1.filter(material_short_desc__icontains=descricao_tipo_material,
                                              material_code__startswith=codigo_prensa_cadastrado)

                ListaDescricoes = [{'ID': i.pk, 'DESCRICAO': i.material_short_desc} for i in BuscaMat2]

                new_mat = {'ITEM': item,
                           'CODA1': '-',
                           'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO',
                           'UNID': '-',
                           'QUANT': 0}
                if codigo[0] == 'A':
                    secao_maxima_tipico = funcao_maior_diam_acessorios(codigo, os, area)
                else:
                    secao_maxima_tipico = funcao_maior_diam_motor(codigo, os, area)
                achado = False
                for material in ListaDescricoes:

                    range = funcao_extrai_range_secao(material['DESCRICAO'])

                    MIN = float(secao_maxima_tipico)
                    MAX = float(secao_maxima_tipico)
                    if range['MIN'] <= MIN and range['MAX'] > MAX or range['MIN'] > MIN and range['MAX'] <= MIN:
                        new_mat['CODA1'] = TbMaterial.objects.get(pk=material['ID']).material_code
                        new_mat['UNID'] = TbMaterial.objects.get(pk=material['ID']).material_unit
                        new_mat['QUANT'] = quantidade_prensa_cadastrado
                        inicio_descricao = TbMaterial.objects.get(pk=material['ID']).material_short_desc
                        fim_descricao = TbMaterial.objects.get(pk=material['ID']).material_dimension
                        new_mat['DESCRICAO'] = inicio_descricao + fim_descricao
                        achado = True
                        break

                if not achado:
                    new_mat = {'ITEM': item,
                               'CODA1': '-',
                               'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO',
                               'UNID': '-',
                               'QUANT': 0}
                    lista_erros.append(new_mat)

                lista_materiais_geral.append(new_mat)

            except Exception as e:
                material = '-'
                descricao = 'MATERIAL NÃO ENCONTRADO - PRENSA CABO'
                unidade = '-'
                quantidade = 0
                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}

                lista_materiais_geral.append(campos)
                lista_erros.append(campos)

            # ~~~~~~~~~~~~ CASO PRENSA CABO EXISTIR; BUCHA REDUÇÃO:
            try:
                necessidade_reducao = True
                dimensao_material = TbMaterial.objects.get(material_code=new_mat['CODA1']).material_dimension
                dimensao_prensa_cabo = funcao_extrair_diametros(dimensao_material)

                caractere_cabo = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_desc=
                                                                              dimensao_prensa_cabo
                                                                              ).tb_diameter_tip_identify
                if caractere_cabo == codigo[6]:
                    necessidade_reducao = False
            except:
                necessidade_reducao = False

            if necessidade_reducao:
                try:
                    item += 1

                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO P/ PRENSA CABO',
                              'UNID': '-',
                              'QUANT': 0}

                    dicionario_indicadores['RE-F1'] = item
                    dimensao_tipico = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_identify=
                                                                                   codigo[6]).tb_diameter_tip_desc

                    procura_reducao = TbMaterial.objects.filter(material_code__startswith='JEBRRO')

                    achado = False
                    for busca in procura_reducao:
                        texto_busca = busca.material_dimension
                        range_bucha_reducao = funcao_extrair_range_diametros(texto_busca)

                        MIN = range_bucha_reducao['MIN']
                        MAX = range_bucha_reducao['MAX']
                        if MIN == dimensao_prensa_cabo and MAX == dimensao_tipico:
                            inicio_descricao_material = busca.material_short_desc
                            fim_descricao_material = busca.material_dimension
                            descricao_material = inicio_descricao_material + fim_descricao_material

                            campos = {'ITEM': item,
                                      'CODA1': busca.material_code,
                                      'DESCRICAO': descricao_material,
                                      'UNID': busca.material_unit,
                                      'QUANT': 1}
                            achado = True
                            break
                    if not achado:
                        campos = {'ITEM': item,
                                  'CODA1': '-',
                                  'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO P/ PRENSA CABO',
                                  'UNID': '-',
                                  'QUANT': 0}
                        lista_erros.append(campos)

                    lista_materiais_geral.append(campos)
                    return item, lista_materiais_geral, dicionario_indicadores
                except:
                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO P/ PRENSA CABO',
                              'UNID': '-',
                              'QUANT': 0}
                    lista_materiais_geral.append(campos)
                    lista_erros.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, lista_materiais_geral, dicionario_indicadores
    else:
        return item, None, None

# Função que devolve lista com campos do material BUCHA TERMINAL INFRA para motores.
def motor_aux_bucha_terminal_infra(codigo, os, item):

    """
    Função que devolve lista de dicionários com campos do material TERMINAL INFRA para motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a sequencia do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:
          {'ITEM': item,
           'CODA1': material,
           'DESCRICAO': descricao,
           'UNID': unidade,
           'QUANT': quantidade}


           dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """

    if codigo[3] == 'B':

        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).tb_area_tip_id
        dicionario_indicadores = {}
        lista_erros = []


        log_erros_materiais_geral(lista_erros, codigo)
        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['BU-F1'] = item

            # CÓDIGO MATERIAL:
            inicio_codigo_material = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                                       tb_tm_fc_os=os,
                                                                       tb_tm_fc_area=id_area).tb_tm_fc_cod

            if codigo[7] == '1':
                codigo_tipo_material = 'AL'
            elif codigo[7] == '2':
                codigo_tipo_material = 'FF'
            elif codigo[7] == '3':
                codigo_tipo_material = 'BO'
            elif codigo[7] == '4':
                codigo_tipo_material = 'FE'
            elif codigo[7] == '5':
                codigo_tipo_material = 'AI'
            else:
                raise ValueError("Código de material desconhecido")
            if len(inicio_codigo_material) == 6:
                inicio_codigo_material = inicio_codigo_material + codigo_tipo_material
            codigo_material = inicio_codigo_material + '0' + codigo[6] + codigo[5]

            if codigo[5] == 'E' or codigo_material[:10] == 'JEBARDBO' + '0' + codigo[6]:
                codigo_material = codigo_material[:10] + 'S'

            int_chamada_diametro = int(codigo[6])

            if codigo_material[4] == 'S' and int_chamada_diametro > 5:
                codigo_material[4] = 'O'

            if codigo_material[4] == 'O' and int_chamada_diametro <= 5:
                codigo_material[4] = 'S'

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=codigo_material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=codigo_material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=codigo_material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_area=id_area).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
        except:
            codigo_material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - BUCHA ACABAMENTO'
            UNID = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': UNID,
                      'QUANT': quantidade}
            lista_erros.append(campos)
        return item, campos, dicionario_indicadores
    else:
        return item, None, None

# Função que devolve lista com campos do material CONECTOR ELETRODUTO para motores.
def motor_aux_conector_eletroduto(codigo, os, item):

    """
    Função que devolve lista de dicionários com campos do material CONECTOR ELETRODUTO para motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        [{'ITEM': item,
         'CODA1': material,
         'DESCRICAO': descricao,
         'UNID': unidade,
         'QUANT': quantidade}
         {...}
         ...
         ]

         dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """
    if codigo[3] in ['S', 'F']:

        tipo_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).pk
        dicionario_indicadores = {}
        lista_erros = []
        lista_materiais_geral = []

        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['CN-F1'] = item

            inicio_codigo_material = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='CONECTER ELETRODUTOS',
                                                                       tb_tm_fc_os=os,
                                                                       tb_tm_fc_area=tipo_area).tb_tm_fc_cod
            # CÓDIGO MATERIAL:
            codigo_material = inicio_codigo_material + 'AL' + '0' + codigo[6] + codigo[5]

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=codigo_material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=codigo_material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=codigo_material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_area=tipo_area).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_materiais_geral.append(campos)
        except:
            codigo_material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - CONECTOR ELETRODUTO'
            unidade = '-'
            quantidade = 0

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)

        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['CM-F1'] = item

            inicio_codigo_material = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='CONECTER ELETRODUTOS',
                                                                       tb_tm_fc_os=os,
                                                                       tb_tm_fc_area=tipo_area).tb_tm_fc_cod
            # CÓDIGO MATERIAL:
            codigo_material = inicio_codigo_material + 'AL' + '0' + codigo[6] + codigo[5]

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=codigo_material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=codigo_material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=codigo_material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_area=tipo_area).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_materiais_geral.append(campos)

        except:
            codigo_material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - CONECTOR ELETRODUTO'
            unidade = '-'
            quantidade = 0

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)

        return item, lista_materiais_geral, dicionario_indicadores
    else:
        return item, None, None

# Função que devolve dicionário com campos do material ELETRODUTO FLEXÍVEL para motores.
def motor_aux_material_eletroduto_flexivel(codigo, os, item):
    """
    Função que devolve dicionário com campos do material ELETRODUTO FLEXÍVEL para motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente o ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:
          {'ITEM': item,
           'CODA1': material,
           'DESCRICAO': descricao,
           'UNID': unidade,
           'QUANT': quantidade}

           dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """
    if codigo[3] in ['F', 'S']:

        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).pk
        dicionario_indicadores = {}
        lista_materiais_geral = []
        lista_erros = []

        try:
            # INCREMENTO MATERIAL:
            item += 1

            # INDICADORES:
            dicionario_indicadores['FL-F1'] = item

            # CÓDIGO MATERIAL:
            codigo_eletroduto_flexivel = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                                           tb_tm_fc_os=os,
                                                                           tb_tm_fc_nome='ELETRODUTO FLEXIVEL'
                                                                           ).tb_tm_fc_cod

            material = f'{codigo_eletroduto_flexivel}0{codigo[6]}S'

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_nome='ELETRODUTO FLEXIVEL'
                                                           ).tb_tm_fc_quant
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

            lista_materiais_geral.append(campos)

        except:
            material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - ELETRODUTO FLEXÍVEL'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)
            lista_materiais_geral.append(campos)

        # ~~~~~~~~~~~~ PRECISA DE BUCHA REDUÇÃO PARA ELETRODUTO FLEXIVEL LADO INSTALAÇÃO:
        if codigo[3] in ['F', 'S']:
            try:
                necessidade_reducao = True
                dimensao_material = TbMaterial.objects.get(material_code=campos['CODA1']).material_dimension

                if codigo[8] == 'M':
                    dimensao_prensa_cabo = funcao_extrair_m_diametros(dimensao_material)
                else:
                    dimensao_prensa_cabo = funcao_extrair_diametros(dimensao_material)

                diametro_furo = TbTipicosForcaFuroCaixaEquip.objects.get(tb_caixa_equip_tip_identify=codigo[9],
                                                                         tb_caixa_equip_tip_caract_cond=
                                                                         codigo[8]).tb_caixa_equip_tip_diam

                if diametro_furo + '”' == dimensao_prensa_cabo:
                    necessidade_reducao = False
            except:
                necessidade_reducao = False

            # ~~~~~~~~~~~~ SE PRECISAR:
            if necessidade_reducao:
                try:
                    item += 1
                    dicionario_indicadores['RM-F1'] = item
                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO MOTOR',
                              'UNID': '-',
                              'QUANT': 0}

                    if codigo[8] != 'M':
                        dimensao_tipico = TbTipicosForcaDiameterEletroduct.objects.get(
                            tb_diameter_tip_desc__icontains=diametro_furo + '”').tb_diameter_tip_desc

                    else:
                        dimensao_tipico = diametro_furo

                    procura_reducao = TbMaterial.objects.filter(material_code__startswith='JEBRRO')

                    achado = False
                    for busca in procura_reducao:
                        texto_busca = busca.material_dimension
                        range_bucha_reducao = funcao_extrair_range_diametros(texto_busca)

                        MIN = range_bucha_reducao['MIN']
                        MAX = range_bucha_reducao['MAX']
                        if MIN == dimensao_prensa_cabo and MAX == dimensao_tipico or MAX == dimensao_prensa_cabo and MIN == dimensao_tipico:
                            inicio_descricao_material = busca.material_short_desc
                            fim_descricao_material = busca.material_dimension
                            descricao_material = inicio_descricao_material + fim_descricao_material
                            campos = {'ITEM': item,
                                      'CODA1': busca.material_code,
                                      'DESCRICAO': descricao_material,
                                      'UNID': busca.material_unit,
                                      'QUANT': 1}
                            achado = True
                            break

                    lista_materiais_geral.append(campos)
                    if not achado:
                        campos = {'ITEM': item,
                                  'CODA1': '-',
                                  'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO MOTOR',
                                  'UNID': '-',
                                  'QUANT': 0}
                        lista_erros.append(campos)
                except:
                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO DO MOTOR',
                              'UNID': '-',
                              'QUANT': 0}
                    lista_erros.append(campos)
                    lista_materiais_geral.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, lista_materiais_geral, dicionario_indicadores

    else:
        return item, None, None

# Função que devolve lista com campos do material LEITO para motores.
def motor_aux_material_leito(codigo, os, item):
    """
    Função que devolve lista com os dicionários que são os campos dos materiais para o LEITO de motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:
          [{'ITEM': item,
           'CODA1': material,
           'DESCRICAO': descricao,
           'UNID': unidade,
           'QUANT': quantidade}
           {...}
           ...
           ]

           dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """

    if codigo[3] in ['L', 'S'] and codigo[4] == '1':

        tipo_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).tb_area_tip_desc
        total_materiais = []
        dicionario_indicadores = {}
        lista_erros = []

        try:

            lista_fixacao_leito = funcao_cria_info_area_motores(tipo_area, os)[tipo_area]['materiais_fixacao_leito']

            num_leito = 1
            for material_fixacao in lista_fixacao_leito:
                # ITEM:
                item += 1

                # INDICADOR:
                dicionario_indicadores[f'L{num_leito}-F1'] = item
                num_leito += 1

                # MATERIA, DESCRIÇÃO E QUANTIDADE:
                material = material_fixacao[:12]
                descricao = material_fixacao.split('🡆')[1]
                unidade = TbMaterial.objects.get(material_code=material).material_unit
                quantidade = int(material_fixacao.split('quantidade: ')[1])

                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}
                total_materiais.append(campos)
        except:
            material = '-'
            descricao = 'MATERIAIS NÃO ENCONTRADO - LEITO'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            total_materiais.append(campos)
            lista_erros.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, total_materiais, dicionario_indicadores
    else:
        return item, None, None

# Função que por meio de um detalhe típico e a ordem de serviço, retorna o maior DIÂMETRO EXTERNO associado a uma tag
# da tabela tb_revisao_lista_cabos.
def funcao_maior_diam_motor(detalhe_tipico, os, area):

    """
    Função que por meio de um detalhe típico e a ordem de serviço, retorna o maior diâmetro associado a uma tag da
    tabela tb_revisao_lista_cabos.
    Args:
         detalhe_tipico: string do detalhe típico encontrado em tb_tipicos_forca_equipamentos. (String)
         os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
     Returns:
         maior_valor: Float com maior diâmetro encontrado. (Float)
    """
    query_tipicos_forca_equip = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod=detalhe_tipico)
    TbOs = TbOsProjeto.objects.get(pk=os)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    ids_motores = [celula.tb_equipamento_tip_eq.pk for celula in query_tipicos_forca_equip]
    tag_motores = [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_tag__in=TagInOs, pk__in=ids_motores)]
    #id_area = TbArea.objects.get(tb_area_id_os_p=os).tb_area_id

    lista_diametros = []
    for tag in tag_motores:
        lista_diametros.append(TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                  tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES',
                                                                  tb_rev_lc_id_os=os
                                                                  ).order_by('-tb_rev_lc_rev_consolidado').first().tb_rev_lc_secao)

    #lista_formatada = [int(valor.replace(',', '.')) for valor in lista_diametros]
    maior_valor_float = max(lista_diametros)
    maior_valor_string = str(maior_valor_float).replace('.', ',')

    total_formacao = []
    for tag in tag_motores:
        maior_valor_rev = TbRevListaCabos.objects.filter(tb_rev_lc_destino__in=tag_motores,
                                                                       tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES',
                                                                       tb_rev_lc_id_os=os,
                                                                       tb_rev_lc_secao=maior_valor_string).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()

        query_revisao_lista_cabos = TbRevListaCabos.objects.filter(tb_rev_lc_destino__in=tag_motores,
                                                                       tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES',
                                                                       tb_rev_lc_id_os=os,
                                                                       tb_rev_lc_secao=maior_valor_string,
                                                                       tb_rev_lc_rev_consolidado=maior_valor_rev)

        pk_revisao_lista_cabos = [celula.tb_rev_lc_formacao for celula in query_revisao_lista_cabos]

        for formacao in pk_revisao_lista_cabos:
            formacao_formatada = formacao.replace(" ", "")
            if formacao_formatada not in total_formacao:
                total_formacao.append(formacao_formatada)

        maior = int(total_formacao[0][2])
        maior_secao = total_formacao[0]
        for formacao in range(len(total_formacao)):
            if int(total_formacao[formacao][2]) > maior:
                maior = int(total_formacao[formacao][2])
                maior_secao = total_formacao[formacao]

        if len(maior_secao) <= 3:
            maior_secao_formatada = f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]}'
        else:
            maior_secao_formatada = (f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]} '
                                     f'{maior_secao[3]} {maior_secao[4]}{maior_secao[5]}')

        try:
            pk_os_cabo_furacao = TbOsCaboForca.objects.get(tb_os_cabo_fc_os=os).tb_os_cabo_fc_fabricante
        except:
            pk_os_cabo_furacao = None
            pass

        if pk_os_cabo_furacao:
            fabricante = pk_os_cabo_furacao

        else:
            fabricante = 'Prysmian'

        quey_diametro_externo_forca = TbDiametroExternoForca.objects.get(tb_diam_fc_formacao=maior_secao_formatada,
                                                                         tb_diam_fc_secao=maior_valor_string,
                                                                         tb_diam_fc_fabricante=fabricante
                                                                         ).tb_diam_fc_tamanho_externo

        max_diametro_externo = quey_diametro_externo_forca.replace(',', '.')

        return max_diametro_externo

def funcao_extrai_range_secao(text):
    # Define a sequência a ser encontrada
    sequence = "P/ CABOS Ø"

    # Encontra o índice da sequência no texto
    start_index = text.find(sequence)

    if start_index == -1:
        sequence = "CABOS Ø"

    start_index = text.find(sequence)

    # Se a sequência for encontrada
    if start_index != -1:
        # Ajusta o índice para o final da sequência
        start_index += len(sequence)

        # Encontra a substring após a sequência
        substring = text[start_index:].strip()

        # Procura por números na substring, incluindo decimais
        import re
        matches = re.findall(r'\d+,\d+|\d+', substring)

        # Converte vírgulas para pontos
        matches = [match.replace(',', '.') for match in matches]

        # Se pelo menos dois números foram encontrados
        if len(matches) >= 2:
            return {'MIN': float(matches[0]), 'MAX': float(matches[1])}

    # Se não encontrar dois números, retorna um dicionário vazio
    return {}


def funcao_extrair_diametros(text):
    import re
    sequence = "Ø"
    start_index = text.find(sequence)

    if start_index != -1:
        # Ajusta o índice para começar logo após o símbolo de diâmetro
        start_index += len(sequence)

        # Extrai a parte numérica (números, pontos, barras)
        number_match = re.search(r'[\d./]+', text[start_index:])
        if number_match:
            number = number_match.group()
            return f'Ø {number}”'

    return ''




def funcao_extrair_range_diametros(string):
    # Inicializa as variáveis para armazenar os diâmetros
    max_diametro = ""
    min_diametro = ""

    # Encontra a posição do primeiro "Ø"
    pos_primeiro_ø = string.find("Ø")

    # Encontra a posição do "X" que separa os dois diâmetros
    pos_x = string.find("X", pos_primeiro_ø)

    # Extrai o primeiro diâmetro
    if pos_primeiro_ø != -1 and pos_x != -1:
        max_diametro = string[pos_primeiro_ø:pos_x].strip()

    # Encontra a posição do segundo "Ø" depois do "X"
    pos_segundo_ø = string.find("Ø", pos_x)

    # Extrai o segundo diâmetro
    if pos_x != -1 and pos_segundo_ø != -1:
        # Encontrar a posição da vírgula, ponto ou fim da string para delimitar o segundo diâmetro
        end_pos = string.find(",", pos_segundo_ø)
        if end_pos == -1:
            end_pos = string.find(".", pos_segundo_ø)
        if end_pos == -1:
            end_pos = len(string)

        min_diametro = string[pos_segundo_ø:end_pos].strip()

    # Substitui aspas duplas por aspas curvas
    max_diametro = max_diametro.replace('"', '”')
    min_diametro = min_diametro.replace('"', '”')

    return {'MAX': max_diametro, 'MIN': min_diametro}

def funcao_extrair_m_diametros(text):
    result = ''
    index = 0
    while index < len(text):
        if text[index] == 'M' and (index + 1 < len(text) and text[index + 1].isdigit()):
            diametro = 'M'
            index += 1
            while index < len(text) and text[index].isdigit():
                diametro += text[index]
                index += 1
            result += diametro + ' '  # Adiciona um espaço para separar as ocorrências
        else:
            index += 1
    return result.strip()  # Remove o espaço final extra

def funcao_remover_repetidos(dados, associacoes):
    resultado_dados = {}
    resultado_associacoes = {}

    for chave, itens in dados.items():
        # Dicionário temporário para armazenar itens combinados
        itens_combinados = {}
        numero_modificacoes = 0
        for item in itens:
            coda1 = item['DESCRICAO']
            if coda1 in itens_combinados:
                # Se o item já existe, soma os quantitativos
                itens_combinados[coda1]['QUANT'] += item['QUANT']
                for key, element in associacoes[chave].items():
                    associacoes[chave][key] = associacoes[chave][key] - numero_modificacoes
                    if item['ITEM'] == element:
                        associacoes[chave][key] = itens_combinados[coda1]['ITEM']
                        numero_modificacoes = numero_modificacoes + 1
            else:
                # Caso contrário, adiciona o item ao dicionário temporário
                itens_combinados[coda1] = item.copy()

        # Transformar o dicionário de itens combinados em uma lista ordenada
        lista_ordenada = sorted(itens_combinados.values(), key=lambda x: x['ITEM'])

        # Ajustar os itens para que estejam em ordem sequencial
        for indice, item in enumerate(lista_ordenada):
            item['ITEM'] = indice + 1

        resultado_dados[chave] = lista_ordenada

    return resultado_dados, associacoes
# **********************************************************************************************************************
#                                P/ PROCESSAMENTO DOS DWG DE MOTORES
# **********************************************************************************************************************
# Função que retorna uma lista com os típicos de acessórios de motores sem repetições.
def funcao_exibe_tipicos_acessorios(os, area):

    """
    Função que retorna uma lista com os típicos de acessórios de motores sem repetições.
    Args:
        os: registro da ordem de serviço.
    Returns:
        pk_tipicos_acessequips_set: lista com os típicos de acessórios de motores.
    """
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=os)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    os_id = TbOs.pk
    query_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag__in=TagInOs)
    id_equip_eletric = [celula.pk for celula in query_equip_eletric]

    query_acess_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=id_equip_eletric)
    id_acess_eqp = [celula.tb_ace_eqp_id for celula in query_acess_eqp]

    query_tipicos_acessequips = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess_id__in=id_acess_eqp)
    pk_tipicos_acessequips = [celula.tb_acessequips_tip_cod for celula in query_tipicos_acessequips]

    pk_tipicos_acessequips_set = list(set(pk_tipicos_acessequips))

    return pk_tipicos_acessequips_set

def funcao_exibe_acessorios_motor(tag_motores, ordem_servico):

    """
    Função
    """

    lista_motores_tem_acessorios = list()
    query_os_projeto = funcao_puxa_objeto_os(ordem_servico)
    for motor in tag_motores:
        if motor:
            query_tb_equip_eletric = TbEquipEletric.objects.get(tb_eq_ele_tag=motor, tb_eq_ele_id_os_p=query_os_projeto).pk
            query_tb_acesorio_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=query_tb_equip_eletric)
            if query_tb_acesorio_eqp:
                lista_motores_tem_acessorios.append(motor)

    return lista_motores_tem_acessorios

def funcao_exibe_acessorios(tag_motores, ordem_servico):

    """
    pep8
    """

    lista_motores_tem_acessorios = funcao_exibe_acessorios_motor(tag_motores, ordem_servico)
    os = funcao_puxa_objeto_os(ordem_servico)
    query_tb_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_motores_tem_acessorios, tb_eq_ele_id_os_p=os)
    pk_tb_equip_eletric = [celula.pk for celula in query_tb_equip_eletric]
    query_acessorios_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=pk_tb_equip_eletric)
    pk_acessorios_eqp = [celula.pk for celula in query_acessorios_eqp]
    query_tipicos_forca_acessequips = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess_id__in=pk_acessorios_eqp)
    codigo_tipicos = [celula.tb_acessequips_tip_cod for celula in query_tipicos_forca_acessequips]
    codigo_tipicos_set = list(set(codigo_tipicos))

    dict = {'TIPICOS ACESSORIOS': codigo_tipicos_set,
            'REGISTROS DOS ACESSORIOS': query_tipicos_forca_acessequips,
            'MOTORES COM ACESSORIOS': lista_motores_tem_acessorios}

    return dict

# Retorna os detalhes típicos dos motores.
def funcao_exibe_tipico_acessorio(tag_motores, ordem_servico, tipico):

    """
    Retorna os detalhes típicos dos motores.

    Args:
    tag_motores: identificação do motor presente na tabela tb_equip_eletric. (string)
    ordem_servico: valor da ordem de serviço presente na tabela tb_os_projeto. (int)
    tipicos: detalhe típico padrão presente na tabela tb_tipicos_forca_acessequips. (string)

    Returns:
    lista_tipicos: lista com os típicos com seus devidos caracteres. (lista de strings)

       [
        'detalhe_típico n',
        'detalhe_típico n+1',
        .
        .
        .
        detalhe_típico n-esimo',
       ]
    """
    os = funcao_puxa_objeto_os(ordem_servico)

    query_tb_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=[tag_motores],
                                                           tb_eq_ele_id_os_p=os)

    id_equip_eletric = [celula.pk for celula in query_tb_equip_eletric]

    query_tb_acessorios_os_1 = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=os)
    id_acessorios_os = [celula.pk for celula in query_tb_acessorios_os_1]

    query_acessorios_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=id_equip_eletric,
                                                         tb_ace_eqp_id_acess_os__in=id_acessorios_os)

    pk_acessorios_eqp = [celula.tb_ace_eqp_id_acess_os.pk for celula in query_acessorios_eqp]

    query_acessorios_os_2 = TbAcessoriosOs.objects.filter(tb_acess_os_id__in=pk_acessorios_eqp)
    id_acessorios_os_2 = [celula.pk for celula in query_acessorios_os_2]

    query_acessdiams = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio__in=id_acessorios_os_2)

    lista_eletr_id = [celula.tb_acessdiams_tip_eletr.pk for celula in query_acessdiams]
    lista_furacao_id = [celula.tb_acessdiams_tip_furacao.pk for celula in query_acessdiams]

    lista_resultante = []
    lista_pivo = []
    for i in range(len(lista_eletr_id)):
        lista_pivo.append(lista_eletr_id[i])
        lista_pivo.append(lista_furacao_id[i])

        lista_resultante.append(lista_pivo)
        lista_pivo = []

    lista_diams = []
    for item in lista_resultante:
        query_diameter_eletroduct = TbTipicosForcaDiameterEletroduct.objects.filter(tb_diameter_tip_id__in=item)
        pk_diameter_eletroduct = [celula.tb_diameter_tip_identify for celula in query_diameter_eletroduct]
        lista_diams.append(pk_diameter_eletroduct)

    for item in lista_diams:
        if len(item) == 1:
            item.append(item[0])

    lista_tipicos = []
    for item in lista_diams:
        tipico_set = tipico
        tipico_set = tipico_set[:6] + item[1] + tipico_set[6 + 1:]
        if tipico_set[8] == 'F':
            tipico_set = tipico_set[:9] + '0' + tipico_set[9 + 1:]
        else:
            tipico_set = tipico_set[:9] + item[0] + tipico_set[9 + 1:]
        lista_tipicos.append(tipico_set)

    dict = {}
    for i in range(len(lista_tipicos)):
        chave = lista_tipicos[i]
        valor = query_acessorios_eqp[i]
        dict[chave] = valor

    return dict

# Retorna o diâmetro da furação, diâmetro do eletroduto e o tipo dado um detalhamento típico da entrada de potência
# do motor.
def funcao_exibe_diacabo_carcada_desc(tipico):
    """
    Retorna o diâmetro da furação, diâmetro do eletroduto e o tipo dado um detalhamento típico da entrada de potência
    do motor.
    Args:
        tipico: detalhamento tipico de força. (string)
    Returns:
        dict_exibe: dicionário com diâmetro eletroduto, diâmetro eletroduto e tipo do encaixe.

       {
        'DIACABO'              : diâmetro eletroduto,
        'CARCADA'              : diâmetro furação,
        'MATERIAL EQUIPAMENTO' : tipo encaixe
       }
    """

    letra_terminal_instalacao, letra_diam_caixa, letra_tipo_rosca = tipico[3], tipico[9], tipico[8]
    letra_diam_instalacao, letra_mat_motor = tipico[6], tipico[10]
    try:
        # TIPO COMPOSTO DO MATERIAL (LADO MOTOR):
        if letra_tipo_rosca == 'F':
            rule = 0
        else:
            rule = TbTipicosForcaAcessorios.objects.get(tb_acess_tip_identify=tipico[3], tb_acess_tip_motora=1).pk

        tipo_material = TbTipicosForcaMaterialEquip.objects.get(tb_mat_equip_tip_identify=letra_mat_motor,
                                                                tb_mat_equip_tip_dependency=rule).tb_mat_equip_tip_desc

        # DIÂMETRO ROSCA CAIXA MOTOR:
        diam_caixa = 'Fornecido pelo motor'
        if letra_tipo_rosca != 'F':
            # Condição provisória:
            if letra_tipo_rosca == 'S':
                letra_tipo_rosca = 'B'

            diam_caixa = TbTipicosForcaFuroCaixaEquip.objects.get(tb_caixa_equip_tip_identify=letra_diam_caixa,
                                                                  tb_caixa_equip_tip_caract_cond=letra_tipo_rosca
                                                                  ).tb_caixa_equip_tip_desc
        else:
            diam_caixa = 'Prensa cabos fornecido com o motor'

        # DIÂMETRO ROSCA ELETRODUTO:
        if letra_terminal_instalacao not in ['L']:
            diam_eletroduto = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_identify=letra_diam_instalacao
                                                                           ).tb_diameter_tip_desc
        else:
            diam_eletroduto = 'Instalação por leito / eletrocalha'

        if letra_terminal_instalacao == 'F':
            diam_eletroduto = f'Diâmetro do eletroduto rígido e do eletroduto flexível: {diam_eletroduto}'
        elif letra_terminal_instalacao == 'S':
            diam_eletroduto = f'Diâmetro do eletroduto flexível: {diam_eletroduto}'

        dict_exibe = {'DIACABO': diam_eletroduto,
                      'CARCACA': diam_caixa,
                      'MATERIAL EQUIPAMENTO': tipo_material}

        return dict_exibe

    except Exception as e:
        print(e)

#  Retorna uma dicionário com os típicos de acessórios na chave e uma lista com seus respectivos tags.
def funcao_exibe_tipicos_acessorios_motores(ordem_servico, area):

    """
    Retorna uma dicionário com os típicos de acessórios na chave e uma lista com seus respectivos tags.

    Args:
    ordem_servico: valor da ordem de serviço.

    Returns:
    dict_tipico_acess_tag: dicionário de típicos acessórios (chave) versus tags motores (valor).

       {tipo1 : [TAGA, TAGB, ..], ...}


    Observações:
    Depende da função "funcao_exibe_tipicos_acess".
    """

    dict_tipico_acess_tag = {}
    os = funcao_puxa_objeto_os(ordem_servico)
    lista_tipicos_acessorios = funcao_exibe_tipicos_acessorios(ordem_servico, area)

    for tipico_acess in lista_tipicos_acessorios:

        query_tipicos_forca_acess = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_cod__in=[tipico_acess])
        pk_tipicos_forca_acess = [celula.tb_acessequips_tip_acess_id for celula in query_tipicos_forca_acess]

        query_acess_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id__in=pk_tipicos_forca_acess)
        pk_acess_eqp = [celula.tb_ace_eqp_id_eqp.pk for celula in query_acess_eqp]
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
        BuscaTagInOs = TbEquipSubArea.objects.filter(
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
        query_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_id__in=pk_acess_eqp, tb_eq_ele_tag__in=TagInOs)
        lista_tipicos_tag = [celula.tb_eq_ele_tag for celula in query_equip_eletric]

        dict_tipico_acess_tag[tipico_acess] = lista_tipicos_tag

    return dict_tipico_acess_tag


def funcao_retorna_tipicos_area():

    query_tipicos_area = TbTipicosForcaArea.objects.filter(tb_area_tip_motora=1)
    pk_tipicos_area = [celula.tb_area_tip_desc for celula in query_tipicos_area]

    return pk_tipicos_area

def funcao_exibe_tag_acess(ordem_servico, area, tipicos_acess):
    """
    Função que gera o dicionário usado na inserção dos tag-acessórios.
    Args:
        tipicos_acess: Lista com todos os típicos de acessórios filtrado por ordem de serviço. (Lista)
    Returns:
        dict_tipico_acess: Dicionário de estrutura definida para o processamento do dwg. (Dicionário)

        = {tipico_acessorio1:[{"ACESSORIO": acessorio, "TAG": tag}, ...],
           tipico_acessorio2: ...}
    """
    dict_tipico_acess = {}
    for tipico in tipicos_acess:
        dict_tipico_acess[tipico] = []
        qs_tipicos_forca_acessequips = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_cod=tipico)
        pk_tipicos_forca_acessequips = [celula.tb_acessequips_tip_acess_id for celula in qs_tipicos_forca_acessequips]

        qs_acessorio_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id__in=pk_tipicos_forca_acessequips)
        pk_acessorio_eqp_acess = [celula.tb_ace_eqp_id_acess_os.pk for celula in qs_acessorio_eqp]
        pk_acessorio_eqp_tag = [celula.tb_ace_eqp_id_eqp.pk for celula in qs_acessorio_eqp]

        qs_acessorios_os = TbAcessoriosOs.objects.filter(tb_acess_os_id__in=pk_acessorio_eqp_acess)
        pk_acessorios_os = [celula.tb_acess_os_id_acess.pk for celula in qs_acessorios_os]

        qs_acessorios = TbAcessorios.objects.filter(tb_acess_id__in=pk_acessorios_os)
        pk_acessorios = [celula.tb_acess_nome for celula in qs_acessorios]
        TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
        BuscaTagInOs = TbEquipSubArea.objects.filter(
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
            tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
        TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
        qs_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_id__in=pk_acessorio_eqp_tag, tb_eq_ele_tag__in=TagInOs)

        pk_equip_eletric = [celula.tb_eq_ele_tag for celula in qs_equip_eletric]

        #for acess in pk_acessorios:
        #    for tag in pk_equip_eletric:
        #        dict_tipico_acess[tipico].append({'ACESSORIOS': acess, 'TAG': tag})
        for tag in pk_equip_eletric:
            id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag, tb_eq_ele_id_os_p=TbOs)
            acess_eqps = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=id_eqp)
            for aeqp in acess_eqps:
                acess = aeqp.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome
                dict_tipico_acess[tipico].append({'ACESSORIOS': acess, 'TAG': tag})
    return dict_tipico_acess
# **********************************************************************************************************************
#                             GERAÇÃO DE DADOS MATERIAIS PARA INSERÇÃO NO DWG DE ~~ACESSÓRIOS~~
# **********************************************************************************************************************
# Função auxiliar das função que processa dwg de acessórios motores. Insere campos dos materiais dos tipicos acessorios.
def funcao_materiais_acessorios(cod_tipicos_acessorios, ordem_servico, area):
    """
    Função que contempla toda geração do dicionário com todos os materiais para acessórios.
    Args:
        cod_tipicos_acessorios: lista com todos os motores associados a uma ordem de serviço. (lista)
        ordem_servico: valor em string da ordem de serviço. (String)
    Returns:
        dicionario_materiais_motores: dicionário onde a chave é o motor e o valor são os materiais. (Dicionário)
    """
    os = funcao_puxa_pk_os(ordem_servico)
    dicionario_materiais_motores = {}
    dicionario_indicadores = {}

    for codigo in cod_tipicos_acessorios:

        item = 0

        if codigo not in dicionario_indicadores:
            dicionario_indicadores[codigo] = {}

        item, campos_lado_motor, indicadores = acessorios_aux_lado_motor(codigo, os, area, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_eletro, indicadores = acessorios_aux_material_eletroduto(codigo, os, area, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_bucha_infra, indicadores = acessorios_aux_bucha_terminal_infra(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_conector, indicadores = acessorios_aux_conector_eletroduto(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_eletro_flexivel, indicadores = acessorios_aux_material_eletroduto_flexivel(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        item, campos_leito, indicadores = acessorios_aux_material_leito(codigo, os, item)
        if indicadores is not None:
            dicionario_indicadores[codigo].update(indicadores)

        dicionario_materiais_motores[codigo] = []

        if campos_lado_motor:
            for dicionarios_lado_motor in campos_lado_motor:
                dicionario_materiais_motores[codigo].append(dicionarios_lado_motor)

        if campos_eletro:
            for dicionarios_eletro in campos_eletro:
                dicionario_materiais_motores[codigo].append(dicionarios_eletro)

        if campos_bucha_infra:
            dicionario_materiais_motores[codigo].append(campos_bucha_infra)

        if campos_conector:
            dicionario_materiais_motores[codigo].append(campos_conector)

        if campos_eletro_flexivel:
            for dicionarios_eletro_flexivel in campos_eletro_flexivel:
                dicionario_materiais_motores[codigo].append(dicionarios_eletro_flexivel)

        if campos_leito:
            for dicionarios_leito in campos_leito:
                dicionario_materiais_motores[codigo].append(dicionarios_leito)

    return dicionario_materiais_motores, dicionario_indicadores

# ~~~~~~~~~~~~~~~~~~~~~~ FUNÇÕES AUXILIARES MATERIAIS ACESSÓRIOS:

# Função que devolve o dicionário com campos de MATERIAL PRENSA CABO CAIXA DO MOTOR.
def acessorios_aux_lado_motor(codigo, os, area, item):

    """
    Função que devolve lista de dicionário com campos de MATERIAL PRENSA CABO CAIXA DO MOTOR.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

          campos:[{'ITEM': item,
                 'CODA1': material,
                 'DESCRICAO': descricao,
                 'UNID': unidade,
                 'QUANT': quantidade}, -> PRENSA CABO MOTOR
                 {...} -> REDUÇÃO PARA MOTOR (SE PRECISAR)
                 ]

          dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """
    if codigo[10] != '0' and codigo[3] != 'F':

        lista_erros = []
        dicionario_indicadores = {}
        lista_materiais_geral = []
        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).pk

        # ~~~~~~~~~~~~ MATERIAL PRENSA CABO CAIXA DO MOTOR:
        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['PM-F1'] = item

            # DEFINE TIPO DE MATERIAL E DESCRIÇÃO:
            if codigo[10] == '1':
                codigo_tipo_material = 'NY'
                descricao_tipo_material = 'EM NYLON,'
            elif codigo[10] == '2':
                codigo_tipo_material = 'LT'
                descricao_tipo_material = 'EM LATÃO,'
            elif codigo[10] == '3':
                codigo_tipo_material = 'LN'
                descricao_tipo_material = 'EM LATÃO NIQUELADO,'
            elif codigo[10] == '4':
                codigo_tipo_material = 'AI'
                descricao_tipo_material = 'EM AÇO INOXIDÁVEL,'
            elif codigo[10] == '5':
                codigo_tipo_material = 'AL'
                descricao_tipo_material = 'EM LIGA DE ALUMÍNIO,'
            else:
                raise ValueError("Código de material desconhecido")

            # DEFINE TIPO DE ROSCA E DESCRIÇÃO:
            if codigo[8] == 'B':
                codigo_tipo_rosca = 'B'
                descricao_tipo_rosca = 'BSP,'
            elif codigo[8] == 'N':
                codigo_tipo_rosca = 'N'
                descricao_tipo_rosca = 'NPT,'
            elif codigo[8] == 'M':
                codigo_tipo_rosca = 'M'
                descricao_tipo_rosca = 'MÉTRICA,'
            else:
                raise ValueError("Código de rosca desconhecido")

            # BUSCA OS MATERIAIS NO BANCO DE DADOS:

            BuscaMats1 = TbMaterial.objects.filter(material_code__endswith=codigo_tipo_rosca,
                                                   material_short_desc__icontains='PRENSA CABO,')
            if codigo_tipo_rosca == 'M':
                codigo_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO CAIXA',
                                                                             tb_tm_fc_area=id_area,
                                                                             tb_tm_fc_os=os).tb_tm_fc_cod

                quantidade_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO CAIXA',
                                                                                 tb_tm_fc_area=id_area,
                                                                                 tb_tm_fc_os=os).tb_tm_fc_quant
            else:
                codigo_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                             tb_tm_fc_area=id_area,
                                                                             tb_tm_fc_os=os).tb_tm_fc_cod

                quantidade_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                                 tb_tm_fc_area=id_area,
                                                                                 tb_tm_fc_os=os).tb_tm_fc_quant
            BuscaMat2 = BuscaMats1.filter(material_short_desc__icontains=descricao_tipo_material,
                                          material_code__startswith=codigo_prensa_cadastrado)

            ListaDescricoes = [{'ID': i.pk, 'DESCRICAO': i.material_short_desc} for i in BuscaMat2]

            new_mat = {'ITEM': item,
                       'CODA1': '-',
                       'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO CAIXA DO MOTOR',
                       'UNID': '-',
                       'QUANT': 0}

            secao_maxima_tipico = funcao_maior_diam_acessorios(codigo, os, area)

            achado = False
            for material in ListaDescricoes:

                range = funcao_extrai_range_secao(material['DESCRICAO'])

                MIN = float(secao_maxima_tipico)
                MAX = float(secao_maxima_tipico)
                if range['MIN'] <= MIN and range['MAX'] > MAX:
                    new_mat['CODA1'] = TbMaterial.objects.get(pk=material['ID']).material_code
                    new_mat['UNID'] = TbMaterial.objects.get(pk=material['ID']).material_unit
                    new_mat['QUANT'] = quantidade_prensa_cadastrado
                    inicio_descricao = TbMaterial.objects.get(pk=material['ID']).material_short_desc
                    fim_descricao = TbMaterial.objects.get(pk=material['ID']).material_dimension
                    new_mat['DESCRICAO'] = inicio_descricao + fim_descricao
                    achado = True
                    break

            if not achado:
                new_mat = {'ITEM': item,
                           'CODA1': '-',
                           'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO CAIXA DO MOTOR',
                           'UNID': '-',
                           'QUANT': 0}
                lista_erros.append(new_mat)

            lista_materiais_geral.append(new_mat)
        except:
            material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - PRENSA CABO CAIXA DO MOTOR'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)
            lista_materiais_geral.append(campos)

        # ~~~~~~~~~~~~ CASO PRENSA CABO EXISTIR; BUCHA REDUÇÃO CAIXA DE LIGAÇÃO DO MOTOR:

        # ~~~~~~~~~~~~ TESTE SE PRECISA DE REDUÇÃO:
        try:
            necessidade_reducao = True
            dimensao_material = TbMaterial.objects.get(material_code=new_mat['CODA1']).material_dimension

            if codigo[8] == 'M':
                dimensao_prensa_cabo = funcao_extrair_m_diametros(dimensao_material)
            else:
                dimensao_prensa_cabo = funcao_extrair_diametros(dimensao_material)

            diametro_furo = TbTipicosForcaFuroCaixaEquip.objects.get(tb_caixa_equip_tip_identify=codigo[9],
                                                                     tb_caixa_equip_tip_caract_cond=
                                                                     codigo[8]).tb_caixa_equip_tip_diam

            if diametro_furo == dimensao_prensa_cabo:
                necessidade_reducao = False
        except:
            necessidade_reducao = False

        # ~~~~~~~~~~~~ SE PRECISAR:
        if necessidade_reducao:
            try:
                item += 1
                dicionario_indicadores['RM-F1'] = item
                campos = {'ITEM': item,
                          'CODA1': '-',
                          'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO MOTOR',
                          'UNID': '-',
                          'QUANT': 0}

                if codigo[8] != 'M':
                    dimensao_tipico = TbTipicosForcaDiameterEletroduct.objects.get(
                        tb_diameter_tip_desc__icontains=diametro_furo).tb_diameter_tip_desc

                else:
                    dimensao_tipico = diametro_furo

                procura_reducao = TbMaterial.objects.filter(material_code__startswith='JEBRRO')

                achado = False
                for busca in procura_reducao:
                    texto_busca = busca.material_dimension
                    range_bucha_reducao = funcao_extrair_range_diametros(texto_busca)

                    MIN = range_bucha_reducao['MIN']
                    MAX = range_bucha_reducao['MAX']
                    if MIN == dimensao_prensa_cabo and MAX == dimensao_tipico:
                        inicio_descricao_material = busca.material_short_desc
                        fim_descricao_material = busca.material_dimension
                        descricao_material = inicio_descricao_material + fim_descricao_material
                        achado = True
                        campos = {'ITEM': item,
                                  'CODA1': busca.material_code,
                                  'DESCRICAO': descricao_material,
                                  'UNID': busca.material_unit,
                                  'QUANT': 1}

                if not achado:
                    lista_erros.append(campos)

                lista_materiais_geral.append(campos)
            except:
                campos = {'ITEM': item,
                          'CODA1': '-',
                          'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO DO MOTOR',
                          'UNID': '-',
                          'QUANT': 0}

                lista_erros.append(campos)
                lista_materiais_geral.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, lista_materiais_geral, dicionario_indicadores

    else:
        return item, None, None

# Função que devolve lista com dicionários de campos do material ELETRODUTO para motores.
# Para o eletroduto, temos: BRAÇADEIRA, PRENSA CABO E BUCHA DE REDUÇÃO.
def acessorios_aux_material_eletroduto(codigo, os, area, item):
    """
     Função que devolve lista de dicionários com campos do material ELETRODUTO para motores.
     Para o eletroduto, temos: BRAÇADEIRA, PRENSA CABO ...
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:    [{'ITEM': item,
                   'CODA1': material,
                   'DESCRICAO': descricao,
                   'UNID': unidade,
                   'QUANT': quantidade}
                   {...}
                   ...
                   ]

           dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """

    if codigo[3] in ['B', 'F', 'P']:

        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).pk
        lista_materiais_geral = []
        dicionario_indicadores = {}
        lista_erros = []

        # ~~~~~~~~~~~~ ELETRODUTO:
        try:
            # INCREMENTO:
            item += 1

            # INDICADOR:
            dicionario_indicadores['EL-F1'] = item

            # CÓDIGO MATERIAL:
            material = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                         tb_tm_fc_os=os,
                                                         tb_tm_fc_nome='ELETRODUTO'
                                                         ).tb_tm_fc_cod
            tipo_rosca_eletroduto = codigo[5]
            if tipo_rosca_eletroduto == 'E':
                tipo_rosca_eletroduto = 'S'
            material = material + '0' + codigo[6] + tipo_rosca_eletroduto

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_nome='ELETRODUTO'
                                                           ).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

            lista_materiais_geral.append(campos)
        except:
            material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - ELETRODUTO'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)
            lista_materiais_geral.append(campos)

        # ~~~~~~~~~~~~ MATERIAL ABRAÇADEIRA ELETRODUTO:

        if codigo[4] == '1':
            try:
                # INCREMENTO:
                item += 1

                # INDICADOR:
                dicionario_indicadores['AB-F1'] = item

                # CÓDIGO MATERIAL:
                codigo_fixacao_eletroduto = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                                              tb_tm_fc_os=os,
                                                                              tb_tm_fc_nome='FIXACAO ELETRODUTO'
                                                                              ).tb_tm_fc_cod

                material = f'{codigo_fixacao_eletroduto}0{codigo[6]}0'

                # QUANTIDADE:
                quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                               tb_tm_fc_os=os,
                                                               tb_tm_fc_nome='FIXACAO ELETRODUTO'
                                                               ).tb_tm_fc_quant

                # DESCRIÇÃO:
                descricao_inicial = TbMaterial.objects.get(material_code=material).material_short_desc
                descricao_final = TbMaterial.objects.get(material_code=material).material_dimension
                descricao = descricao_inicial + descricao_final

                # UNIDADE:
                unidade = TbMaterial.objects.get(material_code=material).material_unit

                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}

                lista_materiais_geral.append(campos)
            except:
                material = '-'
                descricao = 'MATERIAL NÃO ENCONTRADO - ABRAÇADEIRA ELETRODUTO'
                unidade = '-'
                quantidade = 0
                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}

                lista_erros.append(campos)
                lista_materiais_geral.append(campos)

        # ~~~~~~~~~~~~ MATERIAL PRENSA CABO:
        if codigo[3] == 'P':
            try:
                # INCREMENTO:
                item += 1

                # INDICADOR:
                dicionario_indicadores['PE-F1'] = item

                # DEFINE TIPO DE MATERIAL E DESCRIÇÃO:
                if codigo[7] == '1':
                    codigo_tipo_material = 'NY'
                    descricao_tipo_material = 'EM NYLON,'
                elif codigo[7] == '2':
                    codigo_tipo_material = 'LT'
                    descricao_tipo_material = 'EM LATÃO,'
                elif codigo[7] == '3':
                    codigo_tipo_material = 'LN'
                    descricao_tipo_material = 'EM LATÃO NIQUELADO,'
                elif codigo[7] == '4':
                    codigo_tipo_material = 'AI'
                    descricao_tipo_material = 'EM AÇO INOXIDÁVEL,'
                elif codigo[7] == '5':
                    codigo_tipo_material = 'AL'
                    descricao_tipo_material = 'EM LIGA DE ALUMÍNIO,'
                else:
                    raise ValueError("Código de material desconhecido")

                # DEFINE TIPO DE ROSCA E DESCRIÇÃO:
                if codigo[5] == 'B':
                    codigo_tipo_rosca = 'B'
                    descricao_tipo_rosca = 'BSP,'
                elif codigo[5] == 'N':
                    codigo_tipo_rosca = 'N'
                    descricao_tipo_rosca = 'NPT,'
                else:
                    raise ValueError("Código de rosca desconhecido")

                codigo_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                             tb_tm_fc_area=id_area,
                                                                             tb_tm_fc_os=os).tb_tm_fc_cod

                quantidade_prensa_cadastrado = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='PRENSA CABO',
                                                                                 tb_tm_fc_area=id_area,
                                                                                 tb_tm_fc_os=os).tb_tm_fc_quant

                # BUSCA OS MATERIAIS NO BANCO DE DADOS:
                BuscaMats1 = TbMaterial.objects.filter(material_code__endswith=codigo_tipo_rosca,
                                                       material_short_desc__icontains='PRENSA CABO,')

                BuscaMat2 = BuscaMats1.filter(material_short_desc__icontains=descricao_tipo_material,
                                              material_code__startswith=codigo_prensa_cadastrado)

                ListaDescricoes = [{'ID': i.pk, 'DESCRICAO': i.material_short_desc} for i in BuscaMat2]

                new_mat = {'ITEM': item,
                           'CODA1': '-',
                           'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO',
                           'UNID': '-',
                           'QUANT': 0}

                secao_maxima_tipico = funcao_maior_diam_acessorios(codigo, os, area)

                achado = False
                for material in ListaDescricoes:

                    range = funcao_extrai_range_secao(material['DESCRICAO'])

                    MIN = float(secao_maxima_tipico)
                    MAX = float(secao_maxima_tipico)
                    if range['MIN'] <= MIN and range['MAX'] > MAX:
                        new_mat['CODA1'] = TbMaterial.objects.get(pk=material['ID']).material_code
                        new_mat['UNID'] = TbMaterial.objects.get(pk=material['ID']).material_unit
                        new_mat['QUANT'] = quantidade_prensa_cadastrado
                        inicio_descricao = TbMaterial.objects.get(pk=material['ID']).material_short_desc
                        fim_descricao = TbMaterial.objects.get(pk=material['ID']).material_dimension
                        new_mat['DESCRICAO'] = inicio_descricao + fim_descricao
                        achado = True
                        break

                if not achado:
                    new_mat = {'ITEM': item,
                               'CODA1': '-',
                               'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - PRENSA CABO',
                               'UNID': '-',
                               'QUANT': 0}
                    lista_erros.append(new_mat)

                lista_materiais_geral.append(new_mat)
            except:
                material = '-'
                descricao = 'MATERIAL NÃO ENCONTRADO - PRENSA CABO'
                unidade = '-'
                quantidade = 0
                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}
                lista_erros.append(campos)
                lista_materiais_geral.append(campos)

            # ~~~~~~~~~~~~ CASO PRENSA CABO EXISTIR; BUCHA REDUÇÃO:
            try:
                necessidade_reducao = True
                dimensao_material = TbMaterial.objects.get(material_code=new_mat['CODA1']).material_dimension
                dimensao_prensa_cabo = funcao_extrair_diametros(dimensao_material)

                caractere_cabo = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_desc=
                                                                              dimensao_prensa_cabo
                                                                              ).tb_diameter_tip_identify
                if caractere_cabo == codigo[6]:
                    necessidade_reducao = False
            except:
                necessidade_reducao = False

            # ~~~~~~~~~~~~ SE PRECISAR:
            if necessidade_reducao:
                try:
                    item += 1

                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO P/ PRENSA CABO',
                              'UNID': '-',
                              'QUANT': 0}

                    dicionario_indicadores['RE-F1'] = item
                    dimensao_tipico = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_identify=
                                                                                   codigo[6]).tb_diameter_tip_desc

                    procura_reducao = TbMaterial.objects.filter(material_code__startswith='JEBRRO')

                    achado = False
                    for busca in procura_reducao:
                        texto_busca = busca.material_dimension
                        range_bucha_reducao = funcao_extrair_range_diametros(texto_busca)

                        MIN = range_bucha_reducao['MIN']
                        MAX = range_bucha_reducao['MAX']
                        if MIN == dimensao_prensa_cabo and MAX == dimensao_tipico:
                            inicio_descricao_material = busca.material_short_desc
                            fim_descricao_material = busca.material_dimension
                            descricao_material = inicio_descricao_material + fim_descricao_material

                            campos = {'ITEM': item,
                                      'CODA1': busca.material_code,
                                      'DESCRICAO': descricao_material,
                                      'UNID': busca.material_unit,
                                      'QUANT': 1}

                            achado = True
                            break

                    lista_materiais_geral.append(campos)
                    if not achado:
                        campos = {'ITEM': item,
                                  'CODA1': '-',
                                  'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO P/ PRENSA CABO',
                                  'UNID': '-',
                                  'QUANT': 0}
                        lista_erros.append(campos)
                except:
                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - REDUÇÃO BUCHA P/ PRENSA CABO',
                              'UNID': '-',
                              'QUANT': 0}

                    lista_erros.append(campos)
                    lista_materiais_geral.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, lista_materiais_geral, dicionario_indicadores
    else:
        return item, None, None

# Função que devolve lista com campos do material BUCHA TERMINAL INFRA para motores.
def acessorios_aux_bucha_terminal_infra(codigo, os, item):

    """
    Função que devolve lista de dicionários com campos do material TERMINAL INFRA para motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a sequencia do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:
          {'ITEM': item,
           'CODA1': material,
           'DESCRICAO': descricao,
           'UNID': unidade,
           'QUANT': quantidade}


           dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """

    if codigo[3] == 'B':

        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).tb_area_tip_id
        dicionario_indicadores = {}
        lista_erros = []
        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['BU-F1'] = item

            # CÓDIGO MATERIAL:
            inicio_codigo_material = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                                       tb_tm_fc_os=os,
                                                                       tb_tm_fc_area=id_area).tb_tm_fc_cod

            if codigo[7] == '1':
                codigo_tipo_material = 'AL'
            elif codigo[7] == '2':
                codigo_tipo_material = 'FF'
            elif codigo[7] == '3':
                codigo_tipo_material = 'BO'
            elif codigo[7] == '4':
                codigo_tipo_material = 'FE'
            elif codigo[7] == '5':
                codigo_tipo_material = 'AI'
            else:
                raise ValueError("Código de material desconhecido")

            codigo_material = inicio_codigo_material + codigo_tipo_material + '0' + codigo[6] + codigo[5]

            if codigo[5] == 'E' or codigo_material[:10] == 'JEBARDBO' + '0' + codigo[6]:
                codigo_material = codigo_material[:10] + 'S'

            int_chamada_diametro = int(codigo[6])

            if codigo_material[4] == 'S' and int_chamada_diametro > 5:
                codigo_material[4] = 'O'

            if codigo_material[4] == 'O' and int_chamada_diametro <= 5:
                codigo_material[4] = 'S'

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=codigo_material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=codigo_material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=codigo_material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_area=id_area).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
        except:
            codigo_material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - BUCHA ACABAMENTO'
            UNID = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': UNID,
                      'QUANT': quantidade}
            lista_erros.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, campos, dicionario_indicadores
    else:
        return item, None, None

# Função que devolve lista com campos do material CONECTOR ELETRODUTO para motores.
def acessorios_aux_conector_eletroduto(codigo, os, item):

    """
    Função que devolve lista de dicionários com campos do material CONECTOR ELETRODUTO para motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        [{'ITEM': item,
         'CODA1': material,
         'DESCRICAO': descricao,
         'UNID': unidade,
         'QUANT': quantidade}
         {...}
         ...
         ]

         dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """
    if codigo[3] == 'S':

        tipo_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).tb_area_tip_desc
        dicionario_indicadores = {}
        lista_erros = []

        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['CN-F1'] = item

            inicio_codigo_material = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='CONECTER ELETRODUTOS',
                                                                       tb_tm_fc_os=os,
                                                                       tb_tm_fc_area=tipo_area).tb_tm_fc_cod
            # CÓDIGO MATERIAL:
            codigo_material = inicio_codigo_material + '0' + codigo[6] + codigo[5]

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=codigo_material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=codigo_material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=codigo_material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_area=tipo_area).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

        except:
            codigo_material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - CONECTOR ELETRODUTO'
            unidade = '-'
            quantidade = 0

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)


        try:
            # INCREMENTO:
            item += 1

            # INDICADORES:
            dicionario_indicadores['CN-F1'] = item

            inicio_codigo_material = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='CONECTER ELETRODUTOS',
                                                                       tb_tm_fc_os=os,
                                                                       tb_tm_fc_area=tipo_area).tb_tm_fc_cod
            # CÓDIGO MATERIAL:
            codigo_material = inicio_codigo_material + '0' + codigo[6] + codigo[5]

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=codigo_material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=codigo_material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=codigo_material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_nome='BUCHA ACABAMENTO',
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_area=tipo_area).tb_tm_fc_quant

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

        except:
            codigo_material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - CONECTOR ELETRODUTO'
            unidade = '-'
            quantidade = 0

            campos = {'ITEM': item,
                      'CODA1': codigo_material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, campos, dicionario_indicadores
    else:
        return item, None, None

# Função que devolve dicionário com campos do material ELETRODUTO FLEXÍVEL para motores.
def acessorios_aux_material_eletroduto_flexivel(codigo, os, item):

    """
    Função que devolve dicionário com campos do material ELETRODUTO FLEXÍVEL para motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente o ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:
          {'ITEM': item,
           'CODA1': material,
           'DESCRICAO': descricao,
           'UNID': unidade,
           'QUANT': quantidade}

           dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """

    if codigo[3] in ['F', 'S']:

        id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).pk
        dicionario_indicadores = {}
        lista_materiais_geral = []
        lista_erros = []
        try:
            # INCREMENTO MATERIAL:
            item += 1

            # INDICADORES:
            dicionario_indicadores['FL-F1'] = item

            # CÓDIGO MATERIAL:
            codigo_eletroduto_flexivel = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                                           tb_tm_fc_os=os,
                                                                           tb_tm_fc_nome='ELETRODUTO FLEXIVEL'
                                                                           ).tb_tm_fc_cod

            material = f'{codigo_eletroduto_flexivel}0{codigo[6]}S'

            # DESCRIÇÃO:
            descricao_inicial = TbMaterial.objects.get(material_code=material).material_short_desc
            descricao_final = TbMaterial.objects.get(material_code=material).material_dimension
            descricao = descricao_inicial + descricao_final

            # UNIDADE:
            unidade = TbMaterial.objects.get(material_code=material).material_unit

            # QUANTIDADE:
            quantidade = TbTiposMateriaisForca.objects.get(tb_tm_fc_area=id_area,
                                                           tb_tm_fc_os=os,
                                                           tb_tm_fc_nome='ELETRODUTO FLEXIVEL'
                                                           ).tb_tm_fc_quant
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}

            lista_materiais_geral.append(campos)
        except:
            material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - ELETRODUTO FLEXÍVEL'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)
            lista_materiais_geral.append(campos)

        # ~~~~~~~~~~~~ PRECISA DE BUCHA REDUÇÃO PARA ELETRODUTO FLEXIVEL LADO INSTALAÇÃO:
        if codigo[3] in ['F', 'S']:
            try:
                necessidade_reducao = True
                dimensao_material = TbMaterial.objects.get(material_code=campos['CODA1']).material_dimension

                if codigo[8] == 'M':
                    dimensao_prensa_cabo = funcao_extrair_m_diametros(dimensao_material)
                else:
                    dimensao_prensa_cabo = funcao_extrair_diametros(dimensao_material)

                diametro_furo = TbTipicosForcaFuroCaixaEquip.objects.get(tb_caixa_equip_tip_identify=codigo[9],
                                                                         tb_caixa_equip_tip_caract_cond=
                                                                         codigo[8]).tb_caixa_equip_tip_diam
                diametro_furo = diametro_furo + '”'
                if diametro_furo == dimensao_prensa_cabo:
                    necessidade_reducao = False
            except:
                necessidade_reducao = False

            # ~~~~~~~~~~~~ SE PRECISAR:
            if necessidade_reducao:
                try:
                    item += 1
                    dicionario_indicadores['RM-F1'] = item
                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO ELETRODUTO',
                              'UNID': '-',
                              'QUANT': 0}

                    if codigo[8] != 'M':
                        dimensao_tipico = TbTipicosForcaDiameterEletroduct.objects.get(
                            tb_diameter_tip_desc__icontains=diametro_furo).tb_diameter_tip_desc
                    else:
                        dimensao_tipico = diametro_furo

                    procura_reducao = TbMaterial.objects.filter(material_code__startswith='JEBRRO')

                    achado = False
                    for busca in procura_reducao:
                        texto_busca = busca.material_dimension
                        range_bucha_reducao = funcao_extrair_range_diametros(texto_busca)

                        MIN = range_bucha_reducao['MIN']
                        MAX = range_bucha_reducao['MAX']
                        if MIN == dimensao_prensa_cabo and MAX == dimensao_tipico:
                            inicio_descricao_material = busca.material_short_desc
                            fim_descricao_material = busca.material_dimension
                            descricao_material = inicio_descricao_material + fim_descricao_material
                            achado = True

                            campos = {'ITEM': item,
                                      'CODA1': busca.material_code,
                                      'DESCRICAO': descricao_material,
                                      'UNID': busca.material_unit,
                                      'QUANT': 1}
                    if not achado:
                        lista_erros.append(campos)

                    lista_materiais_geral.append(campos)
                except:
                    campos = {'ITEM': item,
                              'CODA1': '-',
                              'DESCRICAO': 'MATERIAL NÃO ENCONTRADO - BUCHA REDUÇÃO DO MOTOR',
                              'UNID': '-',
                              'QUANT': 0}
                    lista_erros.append(campos)
                    lista_materiais_geral.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, lista_materiais_geral, dicionario_indicadores
    else:
        return item, None, None

# Função que devolve lista com campos do material LEITO para motores.
def acessorios_aux_material_leito(codigo, os, item):
    """
    Função que devolve lista com os dicionários que são os campos dos materiais para o LEITO de motores.
    Args:
        codigo: Valor de tipo string com o código do típico de motores. (String)
        os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
        item: Valor inteiro referente a ordem do material. (Inteiro)
    Returns:
        campos: Dicionários para inserção de material do eletroduto no dwg. (dicionário)
        item: Inteiro que coordena a ordenação numéricas dos materiais. (Inteiro)
        dicionario_indicadores: Dicionário com os indicadores casado com os seus respectivos itens. (Dicionário)

        campos:
          [{'ITEM': item,
           'CODA1': material,
           'DESCRICAO': descricao,
           'UNID': unidade,
           'QUANT': quantidade}
           {...}
           ...
           ]

           dicionario_indicadores: {INDICADOR 1: item k,
                                  INDICADOR 2: item k+1,
                                  .
                                  .
                                  .
                                  INDICADOR n-ésimo: item k-ésimo
                                  }
    """

    if codigo[3] in ['L', 'S'] and codigo[4] == '1':

        tipo_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=codigo[1]).tb_area_tip_desc
        total_materiais = []
        dicionario_indicadores = {}
        lista_erros = []

        try:
            lista_fixacao_leito = funcao_cria_info_area_motores(tipo_area, os)[tipo_area]['materiais_fixacao_leito']

            num_leito = 1
            for material_fixacao in lista_fixacao_leito:
                # ITEM:
                item += 1

                # INDICADOR:
                dicionario_indicadores[f'L{num_leito}-F1'] = item
                num_leito += 1

                # MATERIA, DESCRIÇÃO E QUANTIDADE:
                material = material_fixacao[:12]
                descricao = material_fixacao.split('🡆')[1]
                unidade = TbMaterial.objects.get(material_code=material).material_unit
                quantidade = int(material_fixacao.split('quantidade: ')[1])

                campos = {'ITEM': item,
                          'CODA1': material,
                          'DESCRICAO': descricao,
                          'UNID': unidade,
                          'QUANT': quantidade}

                total_materiais.append(campos)

        except:
            material = '-'
            descricao = 'MATERIAL NÃO ENCONTRADO - LEITO'
            unidade = '-'
            quantidade = 0
            campos = {'ITEM': item,
                      'CODA1': material,
                      'DESCRICAO': descricao,
                      'UNID': unidade,
                      'QUANT': quantidade}
            lista_erros.append(campos)
            total_materiais.append(campos)

        log_erros_materiais_geral(lista_erros, codigo)
        return item, total_materiais, dicionario_indicadores
    else:
        return item, None, None

# Função que por meio de um detalhe típico e a ordem de serviço, retorna o maior DIÂMETRO EXTERNO associado a uma tag
# da tabela tb_revisao_lista_cabos.
def funcao_maior_diam_acessorios(detalhe_tipico, os, area):

    """
    Função que por meio de um detalhe típico e a ordem de serviço, retorna o maior diâmetro associado a uma tag da
    tabela tb_revisao_lista_cabos.
    Args:
         detalhe_tipico: string do detalhe típico encontrado em tb_tipicos_forca_equipamentos. (String)
         os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
    Returns:
         maior_valor: Float com maior diâmetro encontrado. (Float)

    Obsevação:
    -> Mudanças feita para acessórios:
    tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES' -> .exclude(tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES');
    query inicial de tags;
    """
    # PARTE DIFERENTE DE MOTORES:
    query_tipicos_forca_equip = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_cod=detalhe_tipico)
    pk_tipicos_forca_equip = [celula.tb_acessequips_tip_acess_id for celula in query_tipicos_forca_equip]

    query_acessorio_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id__in=pk_tipicos_forca_equip)
    pk_equip_eletric = [celula.tb_ace_eqp_id_eqp.tb_eq_ele_tag for celula in query_acessorio_eqp]
    TbOs = TbOsProjeto.objects.get(pk=os)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    tag_motores = [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(pk__in=pk_equip_eletric, tb_eq_ele_tag__in=TagInOs)]

    id_area = TbArea.objects.get(tb_area_id_os_p=os).tb_area_id

    lista_diametros = []
    for tag in tag_motores:
        maior_valor_rev = TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                           tb_rev_lc_id_os=os,
                                           tb_rev_lc_id_area=id_area
                                           ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()

        lista_diametros.append(TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                  tb_rev_lc_id_os=os,
                                                                  tb_rev_lc_id_area=id_area,
                                                                  tb_rev_lc_rev_consolidado=maior_valor_rev
                                                                  ).exclude(tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES'
                                                                            ).first().tb_rev_lc_secao)

    lista_formatada = [float(valor.replace(',', '.')) for valor in lista_diametros]
    maior_valor_float = max(lista_formatada)
    maior_valor_string = str(maior_valor_float).replace('.', ',')

    total_formacao = []
    for tag in tag_motores:

        # PARTE DIFERENTE DE MOTORES:
        maior_valor_rev = TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                       tb_rev_lc_id_os=os,
                                                                       tb_rev_lc_id_area=id_area,
                                                                       tb_rev_lc_secao=maior_valor_string
                                                             ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()

        query_revisao_lista_cabos = TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                       tb_rev_lc_id_os=os,
                                                                       tb_rev_lc_id_area=id_area,
                                                                       tb_rev_lc_secao=maior_valor_string,
                                                                       tb_rev_lc_rev_consolidado=maior_valor_rev
        ).exclude(tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES')

        pk_revisao_lista_cabos = [celula.tb_rev_lc_formacao for celula in query_revisao_lista_cabos]

        for formacao in pk_revisao_lista_cabos:
            formacao_formatada = formacao.replace(" ", "")
            if formacao_formatada not in total_formacao:
                total_formacao.append(formacao_formatada)

        maior = int(total_formacao[0][2])
        maior_secao = total_formacao[0]
        for formacao in range(len(total_formacao)):
            if int(total_formacao[formacao][2]) > maior:
                maior = int(total_formacao[formacao][2])
                maior_secao = total_formacao[formacao]

        if len(maior_secao) <= 3:
            maior_secao_formatada = f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]}'
        else:
            maior_secao_formatada = (f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]} '
                                     f'{maior_secao[3]} {maior_secao[4]}{maior_secao[5]}')

        try:
            pk_os_cabo_furacao = TbOsCaboForca.objects.get(tb_os_cabo_fc_os=os).tb_os_cabo_fc_fabricante
        except:
            pk_os_cabo_furacao = None
            pass

        if pk_os_cabo_furacao:
            fabricante = pk_os_cabo_furacao

        else:
            fabricante = 'Prysmian'

        quey_diametro_externo_forca = TbDiametroExternoForca.objects.get(tb_diam_fc_formacao=maior_secao_formatada,
                                                                         tb_diam_fc_secao=maior_valor_string,
                                                                         tb_diam_fc_fabricante=fabricante
                                                                         ).tb_diam_fc_tamanho_externo

        max_diametro_externo = quey_diametro_externo_forca.replace(',', '.')

        return max_diametro_externo
# **********************************************************************************************************************
#                                    PROCESSAMENTO AUTOCAD - FORÇA
# **********************************************************************************************************************
# Função que insere os dados nos campos dos dwg típicos motores.
def funcao_cad_processa_dwg_motor(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress):
    """
    Função que insere os dados nos campos (cabeçalho, tags e materiais) dos dwg típicos motores.
    Args:
        id_doc: Request do front que aponta para o valor da ordem de serviço. (Int)
        path_to_copy: caminho/pasta pre-definido onde os dwg são armazenados. (String)
    Returns:
        Função sem retorno.
    """
    global dicionario_erros_geral_dwg
    dicionario_erros_dwg = {}
    try:
        ordem_servico = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.tb_os_p_num
        nome_arquivo = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_num_cliente
        lista_codigo_tipicos_motores = funcao_exibe_tipicos_motores(ordem_servico, area)
        lista_cabecalhos_motores = funcao_cria_cabecalho_motores(id_doc, ordem_servico, area, folha)
        lista_tipico_tags_motores = funcao_cria_tipico_motor_tags(ordem_servico, area)
        dict_materiais, dict_indicadores = funcao_materiais_motores(lista_codigo_tipicos_motores, ordem_servico, area)
        try:
            dict_materiais, dict_indicadores = funcao_remover_repetidos(dict_materiais, dict_indicadores)
        except Exception as e:
            print(e)

        try:
            log_erros_materiais_txt(lista_cabecalhos_motores, path_to_copy)
        except Exception as e:
            print(e)
        os.system(f"C:\\a1fer\\kill_cad.bat")
        acad_obj = CadControl().win32
        sleep(3)
        #esperar_autocad_estiver_pronto()

        nova_folha = folha
        progresso = 0
        for codigo_motor in lista_codigo_tipicos_motores:
            nova_folha = nova_folha + 1
            folha = folha + 1
            progresso = progresso + 1
            if progress:
                progress.set_progress(progresso, len(lista_cabecalhos_motores), f'Gerando folha {folha - 4} / {len(lista_cabecalhos_motores)} da alimentação de equipamentos')
            for tentativas in range(3):
                try:
                    #file = funcao_find_best_match('C:\A1FER\htdocs\GERENCIAR_TIPICOS\FORCA E CONTROLE', codigo_motor)
                    file = funcao_find_best_match(codigo_motor)
                    if file is None:
                        raise ValueError("Resultado é None, lançando exceção para o bloco except.")
                    caminho = TbGtFilesForca.objects.filter(tb_gfsf_nome=file)
                    caminho = TbGtFilesForca.objects.filter(tb_gfsf_nome=file).first().tb_gfsf_dir_dwg
                    acad_obj.Documents.Open(caminho)
                    sleep(2)
                    caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F0' + str(folha)

                    for i in range(len(lista_cabecalhos_motores)):
                        if codigo_motor in lista_cabecalhos_motores[i]['Titulo_tipico']['CODIGO']:
                            funcao_aux_inserir_dados_autocad(acad_obj, lista_cabecalhos_motores[i])
                            if codigo_motor in lista_tipico_tags_motores:
                                tags = lista_tipico_tags_motores[codigo_motor]
                                funcao_insere_logos(acad_obj, file_logo, caminho)
                                funcao_aux_cad_insere_dados_tag_motores(acad_obj, tags, caminho)
                                funcao_aux_cad_insere_dados_materiais_motores(acad_obj, codigo_motor, dict_materiais, caminho)
                                funcao_aux_cad_insere_indicadores_motores(acad_obj, dict_indicadores[codigo_motor])
                                indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)
                                acad_obj.ActiveDocument.SaveAs(caminho_final)
                                sleep(1)
                                # esperar_autocad_estiver_pronto()
                                acad_obj.ActiveDocument.Close()
                                sleep(1)
                    break
                except:
                    acad_obj.quit()
                    sleep(2)
                    acad_obj = CadControl().win32
                    sleep(3)
                    continue


        if dicionario_erros_dwg:
            dicionario_erros_geral_dwg.update(dicionario_erros_dwg)

        acad_obj.quit()
    except Exception as e:
        print(e)
    return folha, indice_lista

# Função que insere os dados nos campos dos dwg típicos ACESSÓRIOS motores.
def funcao_cad_processa_dwg_acessorios(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress):
    """
     Função que insere os dados nos campos (cabeçalho, tags e materiais) dos dwg típicos motores.

     Args:
         id_doc: Request do front que aponta para o valor da ordem de serviço. (Int)
         path_to_copy: caminho/pasta pre-definido onde os dwg são armazenados. (String)

     Returns:
         Função sem retorno.
      """
    global dicionario_erros_geral_dwg
    dicionario_erros_dwg = {}

    try:
        os = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.tb_os_p_num
        folhas_anteriores = len(funcao_exibe_tipicos_motores(os, area)) + 3
        nome_arquivo = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_num_cliente
        lista_codigo_tipicos_acessorios = funcao_exibe_tipicos_acessorios(os, area)
        lista_cabecalhos = funcao_exibe_tipicos_docs(id_doc, os, area, folha)
        lista_tipico_tags_acess = funcao_exibe_tipicos_acessorios_motores(os, area)
        dict_tipico_tag_acess = funcao_exibe_tag_acess(os, area, lista_codigo_tipicos_acessorios)
        dict_materiais, dict_indicadores = funcao_materiais_motores(lista_codigo_tipicos_acessorios, os, area)
        try:
            dict_materiais, dict_indicadores = funcao_remover_repetidos(dict_materiais, dict_indicadores)
        except Exception as e:
            print(e)

        try:
            log_erros_materiais_txt(lista_cabecalhos, path_to_copy)
        except Exception as e:
            print(e)

        acad_obj = CadControl().win32
        sleep(2)
        nova_folha = 0
        for codigo_acessorio in lista_codigo_tipicos_acessorios:
            nova_folha = nova_folha + 1
            folha = folha + 1
            if progress:
                progress.set_progress(nova_folha, len(lista_cabecalhos), f'Gerando folha {nova_folha} / {len(lista_cabecalhos)} da alimentação de acessórios')
            for tentativas in range(3):
                try:
                    #file_acessorio = funcao_find_best_match('C:\A1FER\htdocs\GERENCIAR_TIPICOS\FORCA E CONTROLE', codigo_acessorio)
                    file_acessorio = funcao_find_best_match(codigo_acessorio)
                    if file_acessorio is None:
                        dicionario_erros_dwg = {codigo_acessorio: "Template não encontrado\n"}
                        if dicionario_erros_dwg:
                            dicionario_erros_geral_dwg.update(dicionario_erros_dwg)
                        break
                    #caminho = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\FORCA E CONTROLE\\' + f'{file_acessorio}'
                    caminho = TbGtFilesForca.objects.filter(tb_gfsf_nome=file_acessorio).first().tb_gfsf_dir_dwg
                    acad_obj.Documents.Open(caminho)
                    sleep(2)
                    #caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F' + str(folhas_anteriores + nova_folha)
                    caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F0' + str(folha)
                    funcao_insere_logos(acad_obj, file_logo, caminho)
                    for i in range(len(lista_cabecalhos)):
                        if codigo_acessorio in lista_cabecalhos[i]['Titulo_tipico']['CODIGO']:
                            funcao_aux_inserir_dados_autocad(acad_obj, lista_cabecalhos[i])
                            sleep(0.3)
                            if codigo_acessorio in lista_tipico_tags_acess:
                                lista_tags_aces = dict_tipico_tag_acess[codigo_acessorio]
                                funcao_aux_cad_insere_dados_tag_acessorios(acad_obj, lista_tags_aces)
                                funcao_aux_cad_insere_dados_materiais_acessorio(acad_obj, codigo_acessorio, dict_materiais, caminho)
                                funcao_aux_cad_insere_indicadores_acessorios(acad_obj, dict_indicadores[codigo_acessorio])
                                indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)
                                acad_obj.ActiveDocument.SaveAs(caminho_final)
                                sleep(1)
                                acad_obj.ActiveDocument.Close()
                                sleep(1)
                    break

                except:
                    acad_obj.quit()
                    sleep(2)
                    acad_obj = CadControl().win32
                    sleep(3)
                    continue



        acad_obj.quit()
    except Exception as e:
        print(e)
    return folha, indice_lista

def funcao_cad_processa_dwg_derivacoes(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress):
    """
     Função que insere os dados nos campos (cabeçalho, tags e materiais) dos dwg típicos motores.

     Args:
         id_doc: Request do front que aponta para o valor da ordem de serviço. (Int)
         path_to_copy: caminho/pasta pre-definido onde os dwg são armazenados. (String)

     Returns:
         Função sem retorno.
      """
    global dicionario_erros_geral_dwg
    dict_geracao_tabela = funcao_tabela_derivacoes(id_doc, area)
    lista_cabecalho_tipicos = gera_cabecalho_derivacoes(id_doc, dict_geracao_tabela, folha)
    nome_arquivo = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_num_cliente
    nova_folha = 0
    os.system(f"C:\\a1fer\\kill_cad.bat")
    acad_obj = CadControl().win32
    sleep(3)
    for codigo in lista_cabecalho_tipicos:
        nova_folha = nova_folha + 1
        folha = folha + 1
        if progress:
            progress.set_progress(nova_folha, len(lista_cabecalho_tipicos),
                                  f'Gerando folha {nova_folha} / {len(lista_cabecalho_tipicos)} das derivações de saída')
        for tentativas in range(3):
            try:
                # file_acessorio = funcao_find_best_match('C:\A1FER\htdocs\GERENCIAR_TIPICOS\FORCA E CONTROLE', codigo_acessorio)
                arquivo_derivacao = funcao_find_best_match(codigo)
                caminho = TbGtFilesForca.objects.filter(tb_gfsf_nome=arquivo_derivacao).first().tb_gfsf_dir_dwg
                acad_obj.Documents.Open(caminho)
                sleep(2)
                # caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F' + str(folhas_anteriores + nova_folha)
                funcao_insere_logos(acad_obj, file_logo, caminho)
                funcao_aux_inserir_dados_autocad(acad_obj, {'Titulo_tipico': lista_cabecalho_tipicos[codigo]['Titulo_tipico']})
                funcao_aux_inserir_dados_autocad(acad_obj, {'Formato': lista_cabecalho_tipicos[codigo]['Formato']})

                funcao_insere_linha_tabela(acad_obj, caminho, dict_geracao_tabela[codigo])
                caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F0' + str(folha)
                indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)

                acad_obj.ActiveDocument.SaveAs(caminho_final)
                sleep(1)
                acad_obj.ActiveDocument.Close()
                sleep(1)
                break

            except:
                acad_obj.quit()
                sleep(2)
                acad_obj = CadControl().win32
                sleep(3)
                continue
    return folha, indice_lista


def funcao_cad_processa_dwg_pela_planta(id_doc, area, path_to_copy, file_logo, folha, indice_lista, progress):
    """
     Função que insere os dados nos campos (cabeçalho, tags e materiais) dos dwg típicos suportes e fixacoes.

     Args:
         id_doc: Request do front que aponta para o valor da ordem de serviço. (Int)
         path_to_copy: caminho/pasta pre-definido onde os dwg são armazenados. (String)

     Returns:
         Função sem retorno.
      """
    global dicionario_erros_geral_dwg
    dicionario_erros_dwg = {}
    dict_geracao = {}
    try:
        nome_arquivo = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_num_cliente
        dict_suportes, folha = funcao_dicionario_suportes(id_doc, area, folha)
        dict_geracao.update(dict_suportes)
        dict_fixacoes, folha = funcao_dicionario_fixacao_infra(id_doc, folha)
        dict_geracao.update(dict_fixacoes)
        dict_fixleitos = funcao_dicionario_fixacao_leito(id_doc, area, folha)
        dict_geracao.update(dict_fixleitos)
        nova_folha = 1
        lista_cabecalhos = len(dict_geracao)
        ########## processamento no AutoCAD #########
        acad = CadControl().win32
        sleep(3)
        for sup in dict_geracao:
            for _ in range(3):
                try:
                    if progress:
                        progress.set_progress(nova_folha, lista_cabecalhos, f'Gerando folha {nova_folha} / {lista_cabecalhos} das fixações')

                    file = TbGtFilesForca.objects.get(tb_gfsf_nome__icontains=sup).tb_gfsf_dir_dwg
                    acad.Documents.Open(file)
                    sleep(1)
                    funcao_insere_logos(acad, file_logo, file)
                    funcao_aux_inserir_dados_autocad(acad,
                                                     {'Titulo_tipico': dict_geracao[sup]['Titulo_tipico']})
                    funcao_aux_inserir_dados_autocad(acad, {'Formato': dict_geracao[sup]['Formato']})
                    caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F0' + str(dict_geracao[sup]['Titulo_tipico']['FOLHA'])
                    indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad)
                    acad.ActiveDocument.SaveAs(caminho_final)
                    sleep(1)
                    # esperar_autocad_estiver_pronto()
                    acad.ActiveDocument.Close()
                    sleep(1)
                    nova_folha = nova_folha + 1
                    break
                except:
                    os.system(f"C:\\a1fer\\kill_cad.bat")
                    sleep(2)
                    acad = CadControl().win32
                    sleep(4)
                    continue

    except Exception as e:
        print(e)
    return folha, indice_lista


def funcao_cad_processa_dwg_indices(id_doc, area, path_to_copy, file_logo, indice_lista, progress):


    folha_simples = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='template_simples').tb_gfbt_dir_dwg
    ############## GERAÇÃO DE ÍNDICE COMPLEMENTAR #######
    dict_tabela_indice_complementar = funcao_gera_dicionario_lista_complementar(id_doc, area)
    acad = CadControl().win32
    sleep(3)
    for _ in range(3):
        try:
            if progress:
                progress.set_progress(1, 2, 'Gerando folha 2 / 2 dos índices')
            acad.Documents.Open(folha_simples)
            sleep(2)
            funcao_insere_logos(acad, file_logo, folha_simples)
            #---------------- DADOS CABEÇALHO INDICE COMPLEMENTAR ---------------#
            cabecalho_indice_complementar = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\ALIMENTACAO CARGAS\\BLOCOS\\CABECALHO - INDICE_COMPLEMENTAR.dwg'
            QsetCabecIndiceComp = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='cabecalho_indice_complementar')
            cabecalho_indice_complementar = QsetCabecIndiceComp.tb_gfbt_dir_dwg
            insert_x_cabec_indice_comp = QsetCabecIndiceComp.tb_gfbt_posicao_insert_x
            insert_y_cabec_indice_comp = QsetCabecIndiceComp.tb_gfbt_posicao_insert_y

            #---------------- DADOS LINHA INDICE COMPLEMENTAR ---------------#
            linha_indice_complementar = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\ALIMENTACAO CARGAS\\BLOCOS\\LINHA - INDICE_COMPLEMENTAR.dwg'
            QsetLinhaIndiceComp = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='linha_indice_complementar')
            linha_indice_complementar = QsetLinhaIndiceComp.tb_gfbt_dir_dwg
            linha_indice_complementar = QsetLinhaIndiceComp.tb_gfbt_dir_dwg
            insert_x_linha_indice_comp = QsetLinhaIndiceComp.tb_gfbt_posicao_insert_x
            insert_y_linha_indice_comp = QsetLinhaIndiceComp.tb_gfbt_posicao_insert_y
            altura_linha = QsetLinhaIndiceComp.tb_gfbt_dist_max_y

            #--------- INSERÇÃO DE BLOCOS --------#
            modelspace = acad.ActiveDocument.ModelSpace
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (insert_x_cabec_indice_comp, insert_y_cabec_indice_comp, 0))
            block_ref = modelspace.InsertBlock(insertion_point, cabecalho_indice_complementar, 1.0, 1.0, 1.0, 0.0)
            sleep(0.5)
            y = insert_y_linha_indice_comp
            for linha in dict_tabela_indice_complementar:
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (insert_x_linha_indice_comp, y, 0.0))
                block_ref = modelspace.InsertBlock(insertion_point, linha_indice_complementar, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
                for attrib in block_ref.GetAttributes():
                    if attrib.TagString in linha.keys():
                        attrib.TextString = linha[attrib.TagString]
                y = y - altura_linha
            #---------- FINALIZAÇÃO DO INDICE COMPLEMENTAR ----------#
            funcao_aux_inserir_dados_autocad(acad, {'Formato': {'QUANT': '-'},
                                                        'Titulo_tipico': {'REVISAO': 0,
                                                                          'DESCRICAO_2': 'INDICE COMPLEMENTAR',
                                                                          'FOLHA': 3, 'CODIGO': '-'}})

            indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad)
            nome_arquivo = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_num_cliente
            caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F03'
            acad.ActiveDocument.SaveAs(caminho_final)
            sleep(1)
            acad.ActiveDocument.Close()
            sleep(1)
            break
        except:
            os.system(f"C:\\a1fer\\kill_cad.bat")
            sleep(2)
            acad = CadControl().win32
            sleep(3)
            continue

    ############### GERAÇÃO DE ÍNDICE GERAL ##############
    indice_lista = [
        {('NUM_FOLHA' if chave == 'FOLHA' else chave): valor for chave, valor in dicionario.items()}
        for dicionario in indice_lista
    ]
    indice_lista = [dicionario for dicionario in indice_lista if dicionario]
    indice_lista = sorted(indice_lista, key=lambda x: int(x['NUM_FOLHA']))
    for _ in range(3):
        try:
            if progress:
                progress.set_progress(1, 2, f'Gerando folha 2 / 2 dos índices')
            acad.Documents.Open(folha_simples)
            funcao_insere_logos(acad, file_logo, folha_simples)
            #---------- DADOS CABEÇALHO INDICE GERAL -----------#
            QsetCabecIndiceGeral = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='cabecalho_indice_geral')
            cabecalho_indice_geral = QsetCabecIndiceGeral.tb_gfbt_dir_dwg
            insert_x_cabec_indice_geral = QsetCabecIndiceGeral.tb_gfbt_posicao_insert_x
            insert_y_cabec_indice_geral = QsetCabecIndiceGeral.tb_gfbt_posicao_insert_y

            #----------- DADOS LINHA INDICE GERAL -----------#
            QsetLinhaIndiceGeral = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='linha_indice_geral')
            linha_indice_geral = QsetLinhaIndiceGeral.tb_gfbt_dir_dwg
            insert_x_linha_indice_geral = QsetLinhaIndiceGeral.tb_gfbt_posicao_insert_x
            insert_y_linha_indice_geral = QsetLinhaIndiceGeral.tb_gfbt_posicao_insert_y
            altura_linha = QsetLinhaIndiceGeral.tb_gfbt_dist_max_y

            # --------- INSERÇÃO DE BLOCOS --------#
            modelspace = acad.ActiveDocument.ModelSpace
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (insert_x_cabec_indice_geral, insert_y_cabec_indice_geral, 0))
            block_ref = modelspace.InsertBlock(insertion_point, cabecalho_indice_geral, 1.0, 1.0, 1.0, 0.0)
            sleep(0.5)
            y = insert_y_linha_indice_geral
            for linha in indice_lista:
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (insert_x_linha_indice_geral, y, 0.0))
                block_ref = modelspace.InsertBlock(insertion_point, linha_indice_geral, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
                for attrib in block_ref.GetAttributes():
                    if attrib.TagString in ['NUM_FOLHA', 'TIPICO', 'DESCRICAO', 'REVISAO']:
                        attrib.TextString = linha[attrib.TagString]
                y = y - altura_linha


            # ---------- FINALIZAÇÃO DO INDICE COMPLEMENTAR ----------#
            indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad)
            nome_arquivo = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc).tb_doc_dt_num_cliente
            funcao_aux_inserir_dados_autocad(acad, {'Formato': {'QUANT': '-'},
                                                    'Titulo_tipico': {'REVISAO': 0,
                                                                      'DESCRICAO_2': 'ÍNDICE',
                                                                      'FOLHA': 2, 'CODIGO': '-'}})
            caminho_final = path_to_copy + '\\' + nome_arquivo + ' - F02'
            acad.ActiveDocument.SaveAs(caminho_final)
            sleep(1)
            acad.ActiveDocument.Close()
            sleep(1)
            break
        except:
            os.system(f"C:\\a1fer\\kill_cad.bat")
            sleep(2)
            acad = CadControl().win32
            sleep(4)
            continue
    os.system(f"C:\\a1fer\\kill_cad.bat")
    sleep(2)



# **********************************************************************************************************************
#                                     FUNÇÕES AUXILIARES AUTOCAD
# **********************************************************************************************************************
# ********* MOTORES:
# Preenche as tags do detalhe típico de motores. Um típico pode ter mais de uma tag correspondente.
def funcao_aux_cad_insere_dados_tag_motores(acad_obj, tags, endereco_template):
    """
    Preenche as tags do detalhe típico. Um típico pode ter mais de uma tag correspondente.
    Args:
        acad_obj: Objeto que instância um processo para o autocad. (dado tipo modificado)
    tags:
        Returns: Função sem retorno. Insere os valores no arquivo do autocad (dwg).
    """
    try:
        modelspace = acad_obj.ActiveDocument.ModelSpace

        QsetTabelaUmaColuna = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='tabela_uma_coluna')
        delta_y = QsetTabelaUmaColuna.tb_gfbt_dist_max_y
        block_path = QsetTabelaUmaColuna.tb_gfbt_dir_dwg
        x = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=endereco_template).first().tb_gfsf_tabela_x
        y = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=endereco_template).first().tb_gfsf_tabela_y

        lista = tags
        for c in range(len(lista)):
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
            block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
            sleep(0.5)
            #esperar_autocad_estiver_pronto()
            for attrib in block_ref.GetAttributes():
                if attrib.TagString in ['TAG']:
                    attrib.TextString = lista[c]
                    sleep(0.5)

                attrib.TextString = lista[c]
                sleep(0.5)
                #esperar_autocad_estiver_pronto()
            y -= delta_y
    except Exception as e:
        print(e)

# Preenche os indicadores fornecidos pela funcao_materiais_motores.
def funcao_aux_cad_insere_indicadores_motores(acad_obj, dict_indicadores):
    """
    Preenche os indicadores fornecidos pela funcao_materiais_motores.
    Args:
        acad_obj: Objeto que instância um processo para o autocad. (dado de tipo modificado)
        dict_indicadores: Dicionário de dicionário de materiais. (Dicionários)
    Returns:
        Função sem retorno. Insere os valores no arquivo do autocad (dwg).
    """
    model_space = acad_obj.ActiveDocument.ModelSpace
    objetos_para_deletar = []

    for obj in model_space:
        if obj.EntityName == "AcDbBlockReference" and obj.Name == 'Indicador':
            deve_deletar = True
            for attrib in obj.GetAttributes():
                if attrib.TextString in dict_indicadores:
                    attrib.TextString = str(dict_indicadores[attrib.TextString])
                    sleep(0.5)
                    deve_deletar = False
            if deve_deletar:
                objetos_para_deletar.append(obj)
    for obj in objetos_para_deletar:
        obj.Delete()
        sleep(0.5)
        #esperar_autocad_estiver_pronto()

# Preenche os materiais do detalhe típico de motores. Um típico pode ter vários materiais.
def funcao_aux_cad_insere_dados_materiais_motores(acad_obj, codigo, dicionario_materiais, endereco_template):

    """
    Preenche os materiais do detalhe típico de motores. Um típico pode ter vários materiais.
    Args:
        acad_obj: Objeto que instância um processo para o autocad. (dado de tipo modificado)
        codigo: String do código do detalhe típico que está no dicionário do cabeçalho. (string)
        dicionario_materiais: Dicionário de materiais. Contém a relação entre tipico motor na chave e no valor, contem
        uma lista com os materiais do motor.
    Returns:
        Função sem retorno. Insere os valores no arquivo do autocad (dwg).
    """

    try:
        modelspace = acad_obj.ActiveDocument.ModelSpace
        QsetComponente = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='componente')
        block_path = QsetComponente.tb_gfbt_dir_dwg


        x = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=endereco_template).first().tb_gfsf_rodape_x
        y = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=endereco_template).first().tb_gfsf_rodape_y
        delta_y = QsetComponente.tb_gfbt_dist_max_y
        if codigo in dicionario_materiais:

            for i in range(len(dicionario_materiais[codigo])):

                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
                block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
                #esperar_autocad_estiver_pronto()
                for attrib in block_ref.GetAttributes():
                    if attrib.TagString in ['ITEM', 'CODA1', 'QUANT', 'DESCRICAO', 'UNID']:
                        attrib.TextString = dicionario_materiais[codigo][i][attrib.TagString]
                        sleep(0.5)
                        #esperar_autocad_estiver_pronto()

                y += delta_y
    except Exception as e:
        print(e)

# ********* ACESSÓRIOS:
# Preenche as tags do detalhe típico dos ACESSÓRIOS dos motores. Um típico pode ter mais de uma tag correspondente.
def funcao_aux_cad_insere_dados_tag_acessorios(acad_obj, lista_tags_acessorios):

    """
    Preenche as tags do detalhe típico dos ACESSÓRIOS dos motores. Um típico pode ter mais de uma tag
    correspondente.

   Args:
       acad_obj: Objeto que instância um processo para o autocad. (dado tipo modificado)
       dict_tags: Dicionário contendo as tags e acessórios correspondentes.
   Returns:
       Função sem retorno. Insere os valores no arquivo do autocad (dwg).
   """
    try:
        modelspace = acad_obj.ActiveDocument.ModelSpace

        QsetTabDuasColunas = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='tabela_duas_colunas')
        block_path = QsetTabDuasColunas.tb_gfbt_dir_dwg
        x = QsetTabDuasColunas.tb_gfbt_posicao_insert_x
        y = QsetTabDuasColunas.tb_gfbt_posicao_insert_y

        delta_y = QsetTabDuasColunas.tb_gfbt_dist_max_y

        for c in range(len(lista_tags_acessorios)):
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
            block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
            sleep(0.5)
            for attrib in block_ref.GetAttributes():
                if attrib.TagString in ['TAG']:
                    attrib.TextString = lista_tags_acessorios[c]['TAG']
                    sleep(0.5)
                if attrib.TagString in ['ACESSORIOS']:
                    attrib.TextString = lista_tags_acessorios[c]['ACESSORIOS']
                    sleep(0.5)
            y -= delta_y
    except Exception as e:
        print(e)
    pass

def funcao_aux_cad_insere_dados_materiais_acessorio(acad_obj, codigo, dicionario_materiais_acessorios, endereco_template):
    """
    Preenche os materiais do detalhe típico de acessorios. Um típico pode ter vários materiais.
    Args:
        acad_obj: Objeto que instância um processo para o autocad. (dado de tipo modificado)
        codigo: String do código do detalhe típico que está no dicionário do cabeçalho. (string)
        dicionario_materiais_acessorios: Dicionário de materiais. Contém a relação entre tipico motor na chave e no
        valor, contemuma lista com os materiais do motor.
    Returns:
        Função sem retorno. Insere os valores no arquivo do autocad (dwg).
        """
    try:
        modelspace = acad_obj.ActiveDocument.ModelSpace
        delta_y = 3.5
        QsetComponente = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='componente')
        block_path = QsetComponente.tb_gfbt_dir_dwg

        x = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=endereco_template).first().tb_gfsf_rodape_x
        y = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=endereco_template).first().tb_gfsf_rodape_y
        delta_y = QsetComponente.tb_gfbt_dist_max_y

        if codigo in dicionario_materiais_acessorios:

            for i in range(len(dicionario_materiais_acessorios[codigo])):

                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
                block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
                for attrib in block_ref.GetAttributes():
                    if attrib.TagString in ['ITEM', 'CODA1', 'QUANT', 'DESCRICAO', 'UNID']:
                        attrib.TextString = dicionario_materiais_acessorios[codigo][i][attrib.TagString]
                        sleep(0.5)
                y += delta_y
    except Exception as e:
        print(e)

def funcao_aux_cad_insere_indicadores_acessorios(acad_obj, dict_indicadores):
    """
    Preenche os indicadores fornecidos pela funcao_materiais_motores.
    Args:
        acad_obj: Objeto que instância um processo para o autocad. (dado de tipo modificado)
        dict_indicadores: Dicionário de dicionário de materiais. (Dicionários)
    Returns:
        Função sem retorno. Insere os valores no arquivo do autocad (dwg).
    """
    model_space = acad_obj.ActiveDocument.ModelSpace
    objetos_para_deletar = []

    for obj in model_space:
        if obj.EntityName == "AcDbBlockReference" and obj.Name == 'Indicador':
            deve_deletar = True
            for attrib in obj.GetAttributes():
                if attrib.TextString in dict_indicadores:
                    attrib.TextString = str(dict_indicadores[attrib.TextString])
                    sleep(0.5)
                    deve_deletar = False
            if deve_deletar:
                objetos_para_deletar.append(obj)
    for obj in objetos_para_deletar:
        obj.Delete()
        sleep(0.5)
# **********************************************************************************************************************
#                                    FUNÇÕES AUXILIARES GERAIS AUTOCAD
# **********************************************************************************************************************
# Função auxiliar da função funcao_find_best_match.
def compare_names(reference, candidate):

    """
    Compare duas strings caractere por caractere e retorne a contagem de caracteres correspondentes desde o início.
    """
    match_count = 0
    for ref_char, cand_char in zip(reference, candidate):
        if ref_char == cand_char:
            match_count += 1
        #if cand_char == '_' and ref_char != '0':
        #    match_count += 1
        if cand_char != ref_char and cand_char != '_':
            match_count = 0
            break


    return match_count

# Função auxiliar das funções de processamento cad. Encontra o melhor arquivo correspondente dwg dado um código.
#def funcao_find_best_match(directory, reference_name):
#    files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
#    best_match = None
#    max_match_length = 0

#    for file in files:
#        match_length = compare_names(reference_name, file)
#        if match_length > max_match_length:
#            max_match_length = match_length
#            best_match = file

#    return best_match

def funcao_find_best_match(reference_name):
    # Inicializa as variáveis para armazenar o melhor "match"
    best_match = None
    max_match_length = 0

    # Consulta todos os registros da coluna 'tb_gftf_nome' na tabela
    records = TbGtFilesForca.objects.all().values_list('tb_gfsf_nome', flat=True)

    for record in records:
        if record in ['M_-L1S00___50', 'M_-L2S00___50']:
            print()
        match_length = compare_names(reference_name, record)
        if match_length > max_match_length:
            max_match_length = match_length
            best_match = record

    return best_match


# Gera uma pasta temporária com critério para que tipo de dwg está sendo gerado.
def create_path(posfix, make_dir=True):

    # Define a pasta base onde as pastas temporárias serão criadas
    dir_base = os.path.join('C:\\Afer\\htdocs', 'Temp')
    if not os.path.exists(dir_base):
        os.makedirs(dir_base)

    # Busca a próxima pasta disponível com o padrão 'TesteX'
    if posfix == 'MOTOR':
        i = 1
        while True:
            tmp = os.path.join(dir_base, f'Teste{i}_tipicos_motores')
            if not os.path.exists(tmp):
                break
            i += 1

            if make_dir:
                os.makedirs(tmp)

        # Cria a nova pasta
        if make_dir:
            os.makedirs(tmp)

    elif posfix == 'ACESSORIO':
        i = 1
        while True:
            tmp = os.path.join(dir_base, f'Teste{i}_tipicos_acessorios')
            if not os.path.exists(tmp):
                break
            i += 1

        if make_dir:
            os.makedirs(tmp)

    return tmp

# Função para esperar até que o AutoCAD esteja aberto e pronto para uso.
def esperar_autocad_estiver_pronto(timeout=60):
    """
    Função para esperar até que o AutoCAD esteja aberto e pronto para uso.

    Args:
        timeout: Tempo máximo de espera em segundos (padrão: 60 segundos).

    Returns:
        None
    """
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            # Tenta conectar ao AutoCAD
            pythoncom.CoInitialize()
            acad_app = Dispatch("AutoCAD.Application")

            # Verifica se o AutoCAD está em execução e se o objeto AcadApplication é válido
            if acad_app and acad_app.Visible:
                return
        except Exception as e:
            pass

        # Espera um pouco antes de tentar novamente
        time.sleep(0.5)

    raise TimeoutError("O AutoCAD não está pronto após aguardar por {} segundos.".format(timeout))

# Armazena em uma variável global todos os materiais não encontrado.
def log_erros_materiais_geral(lista_erros, codigo_tipico):
    """
    Armazena em uma variável global todos os materiais não encontrado.
    Args:
        lista_erros: Lista com todos os materiais não encontrados. (Lista)
        codigo_tipico: código do típico.
    Returns por variável GLOBAL:
        dicionario_erros: Dicionário com todos os erros associados a cada típico.
        -> CHAVE: detalhe típico (motor acessório)
        -> VALOR: lista com materiais não encontrado.
    """
    global dicionario_erros

    if lista_erros:
        if codigo_tipico not in dicionario_erros:
            dicionario_erros[codigo_tipico] = []
            for material in lista_erros:
                dicionario_erros[codigo_tipico].append(material)
        else:
            for material in lista_erros:
                dicionario_erros[codigo_tipico].append(material)

# Gera um arquivo de texto de extensão 'txt' com todos os materiais não encontrados de acessórios e motor.
def log_erros_materiais_txt(lista_cabecalhos_motores, txt_path):
    """
    Gera um arquivo de texto de extensão 'txt' com todos os materiais não encontrados de acessórios e motor.
    Args:
        lista_cabecalhos_motores: Lista de dicionários com todos os cabeçalhos dos dwg. (Lista)

    Returns:
        Função sem retorno. Gera um arquivo txt num caminho especificado.
    """
    #caminho_arquivo = "C:\\Users\\matheus.dias\\Desktop\\A1FER_NOTES\\logs_erros.txt"
    caminho_txt = txt_path + '\\' + 'LOG_ERROR.txt'
    dicionario_log = {}

    try:
        # MATERIAIS:
        for valor_codigo in range(len(lista_cabecalhos_motores)):
            tipico = lista_cabecalhos_motores[valor_codigo]['Titulo_tipico']['CODIGO']
            if tipico in dicionario_erros:
                dicionario_log[tipico] = []
                dicionario_log[tipico].append(
                    'NÚMERO DA FOLHA: ' + str(lista_cabecalhos_motores[valor_codigo]['Titulo_tipico']['FOLHA']))

                for valor_desc in range(len(dicionario_erros[tipico])):
                    dicionario_log[tipico].append(str(dicionario_erros[tipico][valor_desc]['ITEM']) + ': '
                                                  + dicionario_erros[tipico][valor_desc]['DESCRICAO'])
    except Exception as e:
        print(e)

    with open(caminho_txt, "a") as arquivo:
        # MATERIAIS:
        for chave, mensagens in dicionario_log.items():
            arquivo.write(f"DETALHE TÍPICO: {chave}\n")
            for mensagem in mensagens:
                arquivo.write(f"  - {mensagem}\n")
            arquivo.write("\n")

        # ERROS DE PROCESSAMENTO DWG:
        if dicionario_erros_geral_dwg:
            arquivo.write("ERROS ADICIONAIS:\n")
            for chave, valor in dicionario_erros_geral_dwg.items():
                arquivo.write(f"{chave}: {valor}\n")
            arquivo.write("\n")

def clean_up_global_var():
    global dicionario_erros, dicionario_erros_geral_dwg
    dicionario_erros.clear()
    dicionario_erros_geral_dwg.clear()




def funcao_verificacao_acess(codigo_tipico_acessorio, ordem_servico):
    """
    Função que por meio do típico do acessório e ordem de serviço, consulta a existência do material associado na
    tabela TbMaterial.
    Args:
        codigo_tipico_acessorio: String do código do tipo. (String)
        ordem_servico: String do código da ordem de serviço; (String)
    Returns:
        True ou False (Boolean)
    """

    os = funcao_puxa_objeto_os(ordem_servico)
    letra_area = codigo_tipico_acessorio[1]
    letra_terminal_motor = codigo_tipico_acessorio[-4]

    id_area = TbTipicosForcaArea.objects.get(tb_area_tip_identify=letra_area).tb_area_tip_id
    tipo_material, terminal = funcao_define_terminal_e_tipo(codigo_tipico_acessorio)
    qs_tipos_materiais_forca = TbTiposMateriaisForca.objects.filter(tb_tm_fc_os=os,
                                                                    tb_tm_fc_area=id_area,
                                                                    tb_tm_fc_nome__startswith=terminal).first()
    codigo_material = qs_tipos_materiais_forca.tb_tm_fc_cod

    # SE ROSCA POR ENCAIXE:
    if codigo_tipico_acessorio[5] == 'E':
        codigo_tipico_acessorio = codigo_tipico_acessorio[:5] + 'S' + codigo_tipico_acessorio[6:]

    material = TbMaterial.objects.filter(material_code__startswith=codigo_material,
                                         material_code__endswith=letra_terminal_motor,
                                         material_code__icontains=tipo_material)
    if material:
        prop = True
    else:
        prop = False
    return prop, material


def funcao_define_terminal_e_tipo(codigo_tipico_acessorio):
    letra_terminal_instalacao = codigo_tipico_acessorio[3]
    letra_terminal_tipo = codigo_tipico_acessorio[7]

    tipo_material = TbTipicosForcaMateriatAcessorio.objects.filter(
        tb_mat_acess_tip_identify=letra_terminal_tipo).first()
    tipo_material = tipo_material.tb_mat_acess_tip_cod

    if letra_terminal_instalacao == 'B':
        return tipo_material, 'BUCHA ACABAMENTO'

    if letra_terminal_instalacao == 'F' or letra_terminal_instalacao == 'S':
        return tipo_material, 'CONECTER ELETRODUTOS'

    if letra_terminal_instalacao == 'P':
        return tipo_material, 'PRENSA CABO'

    if letra_terminal_instalacao == 'L':
        return tipo_material, 'FIXACAO LEITO'


def funcao_exibe_tipicos_docs(id_docs_tipicos, ordem_servico, area, folhas_anteriores):

    """
    """
    dict_docs_tipicos = {}
    lista_docs_tipicos = []
    dict_acessorios = funcao_exibe_tipicos_acessorios_motores(ordem_servico, area)
    dict_docs = funcao_exibe_docs_tipicos(id_docs_tipicos)

    dict_tipico_tag = funcao_exibe_tipicos_acessorios_motores(ordem_servico, area)

    chave = list(dict_docs.keys())
    num = folhas_anteriores

    for tipico_acessorio in dict_acessorios:

        dict_docs[chave[0]]['CODIGO'] = tipico_acessorio
        dict_docs[chave[0]]['FOLHA'] = num
        dict_docs_tipicos[chave[0]] = dict_docs[chave[0]].copy()
        dict_docs_tipicos['Formato'] = {}
        dict_docs_tipicos['Formato']['QUANT'] = len(dict_tipico_tag[tipico_acessorio])
        lista_docs_tipicos.append(dict_docs_tipicos.copy())
        num += 1

    return lista_docs_tipicos


def funcao_verificacao_equip(lista_tag, ordem_servico, id_area):

    os = funcao_puxa_objeto_os(ordem_servico)
    tag_diam = {}

    try:
        pk_os_cabo_furacao = TbOsCaboForca.objects.get(tb_os_cabo_fc_os=os).tb_os_cabo_fc_fabricante
    except:
        pk_os_cabo_furacao = None
        pass

    if pk_os_cabo_furacao:
        fabricante = pk_os_cabo_furacao

    else:
        fabricante = 'Prysmian'

    lista_diametros_externos = []
    for tag in lista_tag:
        secao = TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                   tb_rev_lc_id_os=os,
                                                   tb_rev_lc_id_area=id_area,
                                                   tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES'
                                                   ).order_by('-tb_rev_lc_rev_consolidado').first().tb_rev_lc_secao

        formacao = TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                      tb_rev_lc_id_os=os,
                                                      tb_rev_lc_id_area=id_area,
                                                      tb_rev_lc_secao=secao,
                                                      tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES'
                                                      ).order_by('-tb_rev_lc_rev_consolidado').first()
        formacao = formacao.tb_rev_lc_formacao
        diametros_externos = TbDiametroExternoForca.objects.get(tb_diam_fc_fabricante=fabricante,
                                                                tb_diam_fc_formacao=formacao,
                                                                tb_diam_fc_secao=secao
                                                                ).tb_diam_fc_tamanho_externo
        lista_diametros_externos.append(diametros_externos)

        tag_diam[tag] = diametros_externos

    valores_unicos = set(lista_diametros_externos)

    if len(valores_unicos) > 1:
        prop = True
    else:
        prop = False

    if prop:
        dict_count = {}

        for tag in tag_diam:
            dict_count[tag_diam[tag]] = 0
        for tag in tag_diam:
            dict_count[tag_diam[tag]] += 1

        maior_quant = 0
        for diam in dict_count:
            if dict_count[diam] > maior_quant:
                maior_quant = dict_count[diam]

        diams_maior_quantidade = []
        for diam in dict_count:
            if dict_count[diam] == maior_quant:
                diams_maior_quantidade.append(diam)

        if len(diams_maior_quantidade) > 1:
            complemento = diams_maior_quantidade[:len(diams_maior_quantidade)-1]
        else:
            complemento = diams_maior_quantidade

        motores_erros = ''
        lista_para_cadastrar = []
        msg = f'Para instalação com prensa cabo, os diâmetros dos cabos devem ser iguais. Apenas diâmetro {complemento} foi aceito. Motores não cadastrados por causa do diâmetro: \n'
        for chave, valor in tag_diam.items():
            if valor not in complemento:
                motores_erros = motores_erros + f'{chave} - {valor}, '
            else:
                lista_para_cadastrar.append(chave)
        return prop, msg + motores_erros + '\n\n', lista_para_cadastrar
    else:
        return prop, None, None


def codigo_motor_ajuste_cabos(codigo_tipico, lista_motores, os, area, id_area):
    if codigo_tipico[3] == 'P':
        try:
            lista_filtada = funcao_filtrar_mot_acess_area(codigo_tipico, os, id_area)
            qs_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_filtada)
            id_equip_eletric = [celula.tb_eq_ele_id for celula in qs_equip_eletric]
            tipico_cadastrado = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod__startswith=codigo_tipico[:len(codigo_tipico) - 1],
                                                                          tb_equipamento_tip_eq__in=id_equip_eletric)
        except:
            tipico_cadastrado = 0

        if tipico_cadastrado:
            maior_diam_cadastrando = funcao_maior_diam_motor(codigo_tipico, os, area)
            maior_diam_cadastrado = funcao_maior_diam_motor_cadastrando(lista_motores, os, id_area)
            if float(maior_diam_cadastrado) != float(maior_diam_cadastrando):
                codigo_tipico = codigo_tipico[:len(codigo_tipico) - 1] + str((int(codigo_tipico[-1]) + 1))

        return codigo_tipico
    else:
        return codigo_tipico

def funcao_maior_diam_motor_cadastrando(tag_motores, os, id_area):
    #id_area = TbArea.objects.get(tb_area_id_os_p=os).tb_area_id
    lista_diametros = []
    for tag in tag_motores:
        lista_diametros.append(TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                  tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES',
                                                                  tb_rev_lc_id_os=os,
                                                                  tb_rev_lc_id_area=id_area
                                                                  ).order_by('-tb_rev_lc_rev_consolidado').first().tb_rev_lc_secao)

    lista_formatada = [float(valor.replace(',', '.')) for valor in lista_diametros]
    maior_valor_float = max(lista_formatada)
    maior_valor_string = str(maior_valor_float).replace('.', ',')

    total_formacao = []
    maior_valor_rev = TbRevListaCabos.objects.filter(tb_rev_lc_destino__in=tag_motores,
                                                                   tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES',
                                                                   tb_rev_lc_id_os=os,
                                                                   tb_rev_lc_id_area=id_area,
                                                                   tb_rev_lc_secao=maior_valor_string).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()

    query_revisao_lista_cabos = TbRevListaCabos.objects.filter(tb_rev_lc_destino__in=tag_motores,
                                                                   tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES',
                                                                   tb_rev_lc_id_os=os,
                                                                   tb_rev_lc_id_area=id_area,
                                                                   tb_rev_lc_secao=maior_valor_string,
                                                                   tb_rev_lc_rev_consolidado=maior_valor_rev)

    pk_revisao_lista_cabos = [celula.tb_rev_lc_formacao for celula in query_revisao_lista_cabos]

    for formacao in pk_revisao_lista_cabos:
        formacao_formatada = formacao.replace(" ", "")
        if formacao_formatada not in total_formacao:
            total_formacao.append(formacao_formatada)

    maior = int(total_formacao[0][2])
    maior_secao = total_formacao[0]
    for formacao in range(len(total_formacao)):
        if int(total_formacao[formacao][2]) > maior:
            maior = int(total_formacao[formacao][2])
            maior_secao = total_formacao[formacao]

    if len(maior_secao) <= 3:
        maior_secao_formatada = f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]}'
    else:
        maior_secao_formatada = (f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]} '
                                 f'{maior_secao[3]} {maior_secao[4]}{maior_secao[5]}')

    try:
        pk_os_cabo_furacao = TbOsCaboForca.objects.get(tb_os_cabo_fc_os=os).tb_os_cabo_fc_fabricante
    except:
        pk_os_cabo_furacao = None
        pass

    if pk_os_cabo_furacao:
        fabricante = pk_os_cabo_furacao

    else:
        fabricante = 'Prysmian'

    quey_diametro_externo_forca = TbDiametroExternoForca.objects.get(tb_diam_fc_formacao=maior_secao_formatada,
                                                                     tb_diam_fc_secao=maior_valor_string,
                                                                     tb_diam_fc_fabricante=fabricante
                                                                     ).tb_diam_fc_tamanho_externo

    max_diametro_externo = quey_diametro_externo_forca.replace(',', '.')

    return max_diametro_externo


def codigo_acessorios_ajuste_cabos(codigo_tipico, lista_motores, os, id_area):
    if codigo_tipico[3] == 'P':
        try:
            lista_filtada = funcao_filtrar_mot_acess_area(codigo_tipico, os, id_area)
            qs_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=lista_filtada)
            id_equip_eletric = [celula.tb_eq_ele_id for celula in qs_equip_eletric]
            tipico_cadastrado = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod__startswith=
                                                                          codigo_tipico[:len(codigo_tipico) - 1],
                                                                          tb_equipamento_tip_eq__in=
                                                                          id_equip_eletric)
        except:
            tipico_cadastrado = 0

        if tipico_cadastrado:
            area = TbArea.objects.get(pk=id_area).tb_area_nome
            maior_diam_cadastrando = funcao_maior_diam_acessorios(codigo_tipico, os, area)
            maior_diam_cadastrado = funcao_maior_diam_acessorios_cadastrando(lista_motores, os, id_area)
            if float(maior_diam_cadastrado) != float(maior_diam_cadastrando):
                codigo_tipico = codigo_tipico[:len(codigo_tipico) - 1] + str((int(codigo_tipico[-1]) + 1))

        return codigo_tipico
    else:
        return codigo_tipico


def funcao_maior_diam_acessorios_cadastrando(tag_acessorios, os, id_area):
    """
    Função que por meio de um detalhe típico e a ordem de serviço, retorna o maior diâmetro associado a uma tag da
    tabela tb_revisao_lista_cabos.
    Args:
         detalhe_tipico: string do detalhe típico encontrado em tb_tipicos_forca_equipamentos. (String)
         os: Primary Key resultante da pesquisa pela string da ordem de serviço. (Inteiro)
    Returns:
         maior_valor: Float com maior diâmetro encontrado. (Float)

    Obsevação:
    -> Mudanças feita para acessórios:
    tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES' -> .exclude(tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES');
    query inicial de tags;
    """

    #id_area = TbArea.objects.get(tb_area_id_os_p=os).tb_area_id

    lista_diametros = []
    for tag in tag_acessorios:
        lista_diametros.append(TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                  tb_rev_lc_id_os=os,
                                                                  tb_rev_lc_id_area=id_area
                                                                  ).exclude(tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES'
                                                                            ).order_by('-tb_rev_lc_rev_consolidado').first().tb_rev_lc_secao)

    lista_formatada = [float(valor.replace(',', '.')) for valor in lista_diametros]
    maior_valor_float = max(lista_formatada)
    maior_valor_string = str(maior_valor_float).replace('.', ',')

    total_formacao = []
    for tag in tag_acessorios:

        # PARTE DIFERENTE DE MOTORES:
        maior_valor_rev = TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                       tb_rev_lc_id_os=os,
                                                                       tb_rev_lc_id_area=id_area,
                                                                       tb_rev_lc_secao=maior_valor_string
                                                                       ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()
        query_revisao_lista_cabos = TbRevListaCabos.objects.filter(tb_rev_lc_destino=tag,
                                                                       tb_rev_lc_id_os=os,
                                                                       tb_rev_lc_id_area=id_area,
                                                                       tb_rev_lc_secao=maior_valor_string,
                                                                       tb_rev_lc_rev_consolidado=maior_valor_rev
                                                                       ).exclude(
            tb_rev_lc_nome_aba='ALIMENTAÇÃO MOTORES')

        pk_revisao_lista_cabos = [celula.tb_rev_lc_formacao for celula in query_revisao_lista_cabos]

        for formacao in pk_revisao_lista_cabos:
            formacao_formatada = formacao.replace(" ", "")
            if formacao_formatada not in total_formacao:
                total_formacao.append(formacao_formatada)

        maior = int(total_formacao[0][2])
        maior_secao = total_formacao[0]
        for formacao in range(len(total_formacao)):
            if int(total_formacao[formacao][2]) > maior:
                maior = int(total_formacao[formacao][2])
                maior_secao = total_formacao[formacao]

        if len(maior_secao) <= 3:
            maior_secao_formatada = f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]}'
        else:
            maior_secao_formatada = (f'{maior_secao[0]} {maior_secao[1]} {maior_secao[2]} '
                                     f'{maior_secao[3]} {maior_secao[4]}{maior_secao[5]}')

        try:
            pk_os_cabo_furacao = TbOsCaboForca.objects.get(tb_os_cabo_fc_os=os).tb_os_cabo_fc_fabricante
        except:
            pk_os_cabo_furacao = None
            pass

        if pk_os_cabo_furacao:
            fabricante = pk_os_cabo_furacao

        else:
            fabricante = 'Prysmian'

        quey_diametro_externo_forca = TbDiametroExternoForca.objects.get(tb_diam_fc_formacao=maior_secao_formatada,
                                                                         tb_diam_fc_secao=maior_valor_string,
                                                                         tb_diam_fc_fabricante=fabricante
                                                                         ).tb_diam_fc_tamanho_externo

        max_diametro_externo = quey_diametro_externo_forca.replace(',', '.')

        return max_diametro_externo


def funcao_filtrar_mot_acess_area(codigo_tipico, os, id_area):
    try:
        # MOTORES POR AREA E ORDEM DE SERVIÇO:
        ordem_servico = TbOsProjeto.objects.get(pk=os).tb_os_p_num
        qs_sub_area = TbSubArea.objects.filter(tb_sub_area_id_area=id_area)
        id_sub_area = [celula.tb_sub_area_id for celula in qs_sub_area]

        qs_equip_sub_area = TbEquipSubArea.objects.filter(tb_eq_sub_area_id_sub_area__in=id_sub_area)
        tag_area_os = [celula.tb_eq_sub_area_tag for celula in qs_equip_sub_area]
        area = TbArea.objects.get(pk=id_area).tb_area_nome
        # MOTORES CADASTRADOS NO DATABASE:
        if codigo_tipico[0] == 'M':
            qs_tipicos_forca_equipamentos = TbTipicosForcaEquipamentos.objects.all()
            todos_motores_cadastrados = [celula.tb_equipamento_tip_eq_id for celula in qs_tipicos_forca_equipamentos]
            TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
            BuscaTagInOs = TbEquipSubArea.objects.filter(
                tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
                tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
            TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
            qs_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os,
                                                             tb_eq_ele_id__in=todos_motores_cadastrados, tb_eq_ele_tag__in=TagInOs)
            tag_cadastrados_os = [celula.tb_eq_ele_tag for celula in qs_equip_eletric]
        else:
            qs_tipicos_forca_acessequips = TbTipicosForcaAcessequips.objects.all()
            todos_acessorios_cadastrados = [celula.pk for celula in qs_tipicos_forca_acessequips]
            TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
            BuscaTagInOs = TbEquipSubArea.objects.filter(
                tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
                tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
            TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
            qs_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os,
                                                             tb_eq_ele_id__in=todos_acessorios_cadastrados, tb_eq_ele_tag__in=TagInOs)
            tag_cadastrados_os = [celula.tb_eq_ele_tag for celula in qs_equip_eletric]

        # MOTORES CADASTRADOS QUE FAZEM PARTE DESSA ÁREA:

        motores_area_cadastrados = []
        for tag in tag_area_os:
            if tag in tag_cadastrados_os:
                if tag not in motores_area_cadastrados:
                    motores_area_cadastrados.append(tag)

        return motores_area_cadastrados
    except Exception as e:
        print(e)





def funcao_dicionario_suportes(id_doc, area, folha):
    os = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.tb_os_p_num
    dict_geracao_suportes = {}
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=os)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    ids_eqps = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tipo='MO', tb_eq_ele_tag__in=TagInOs)]

    lista_suportes = [celula.tb_tfs_codigo_tip for celula in
                      TbTipicoForcaSuportes.objects.filter(tb_tfs_id_eqp__in=ids_eqps)]
    lista_suportes = list(set(lista_suportes))
    #folha = busca_pagina_correta(os)
    for sup in lista_suportes:
        quantidade = TbTipicoForcaSuportes.objects.filter(tb_tfs_codigo_tip=sup, tb_tfs_id_eqp__in=ids_eqps).count()
        dict_docs = funcao_exibe_docs_tipicos(id_doc)
        dict_geracao_suportes[sup] = dict_docs
        dict_quant = {'Formato': {'QUANT': quantidade}}
        dict_geracao_suportes[sup].update(dict_quant)
        dict_folha = {'FOLHA': folha}
        dict_geracao_suportes[sup]['Titulo_tipico'].update(dict_folha)
        folha = folha + 1
    return dict_geracao_suportes, folha


def funcao_dicionario_fixacao_infra(id_doc, folha):
    os = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.tb_os_p_num
    dict_geracao_suportes = {}
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    lista_fixacoes = [celula.tb_tffp_tipico_cod for celula in TbTipicoForcaFixacaoPlanta.objects.filter(tb_tffp_id_os=os_id)]
    lista_fixacoes = list(set(lista_fixacoes))
    for sup in lista_fixacoes:
        quantidade = TbTipicoForcaFixacaoPlanta.objects.get(tb_tffp_tipico_cod=sup).tb_tffp_quant_sup
        dict_docs = funcao_exibe_docs_tipicos(id_doc)
        dict_geracao_suportes[sup] = dict_docs
        dict_quant = {'Formato': {'QUANT': quantidade}}
        dict_geracao_suportes[sup].update(dict_quant)
        dict_folha = {'FOLHA': folha}
        dict_geracao_suportes[sup]['Titulo_tipico'].update(dict_folha)
        folha = folha + 1
    return dict_geracao_suportes, folha

def funcao_dicionario_fixacao_leito(id_doc, area, folha):
    os = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.tb_os_p_num
    dict_geracao = {}
    os_id = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=os)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    lista_ids_motores = [celula.pk for celula in TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag__in=TagInOs)]
    codigos = [celula.tb_equipamento_tip_cod for celula in TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq__in=lista_ids_motores)]
    tip_fix_leito = TbGtFilesForca.objects.filter(tb_gfsf_tipo='FIX LEITO').first().tb_gfsf_nome
    quantidade_fix_leito = 0
    for cod in codigos:
        if (cod[3] == 'L' or cod[3] == 'S') and cod[4] == '1':
            quantidade_fix_leito = quantidade_fix_leito + 1
    if quantidade_fix_leito != 0:
        dict_docs = funcao_exibe_docs_tipicos(id_doc)
        dict_geracao[tip_fix_leito] = dict_docs
        dict_quant = {'Formato': {'QUANT': quantidade_fix_leito}}
        dict_geracao[tip_fix_leito].update(dict_quant)
        dict_folha = {'FOLHA': folha}
        dict_geracao[tip_fix_leito]['Titulo_tipico'].update(dict_folha)
        folha = folha + 1

    return dict_geracao


def funcao_insere_logos(acad, endereco_logo, caminh_arquivo):
    try:
        modelspace = acad.ActiveDocument.ModelSpace
        x = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=caminh_arquivo).first().tb_gfsf_logo_x
        y = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=caminh_arquivo).first().tb_gfsf_logo_y
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
        block_ref = modelspace.InsertBlock(insertion_point, endereco_logo, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
    except:
        pass

def funcao_insere_linha_tabela(acad, caminho_arquivo, tabela_derivacoes):
    QsetTabelaUmaColuna = TbGtFilesBlocosTipicos.objects.get(tb_gfbt_tipo='tabela_uma_coluna')
    delta_y = QsetTabelaUmaColuna.tb_gfbt_dist_max_y
    block_path = QsetTabelaUmaColuna.tb_gfbt_dir_dwg
    endereco_logo = 'C:\\A1FER\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\TAG_ACESSORIOS.dwg'
    modelspace = acad.ActiveDocument.ModelSpace
    x = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=caminho_arquivo).first().tb_gfsf_tabela_x
    y = TbGtFilesForca.objects.filter(tb_gfsf_dir_dwg=caminho_arquivo).first().tb_gfsf_tabela_y

    for linha_tabela in tabela_derivacoes:
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        for attrib in block_ref.GetAttributes():
            if attrib.TagString in ['TAG']:
                attrib.TextString = linha_tabela['TAG']
                sleep(0.5)
            if attrib.TagString in ['ACESSORIOS']:
                attrib.TextString = linha_tabela['ACESSORIOS']
                sleep(0.5)
        y -= delta_y

#####verificar depois... ####funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)


def funcao_tabela_derivacoes(id_doc, area):
    dict_geracao_tabela = {}
    os = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.tb_os_p_num
    id_os = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=os)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    lista_ids_motores = [celula.pk for celula in
                         TbEquipEletric.objects.filter(tb_eq_ele_tipo='MO', tb_eq_ele_id_os_p=id_os, tb_eq_ele_tag__in=TagInOs)]
    lista_codigos_equipamentos = [celula.tb_equipamento_tip_cod for celula in TbTipicosForcaEquipamentos.objects.filter(
        tb_equipamento_tip_eq__in=lista_ids_motores)]
    lista_codigos_derivacoes = [celula.tb_gfsf_nome for celula in
                                TbGtFilesForca.objects.filter(tb_gfsf_tipo='DERIVACAO')]
    posicao = TbTipicoForcaTipoDerivacao.objects.get(tb_tftd_id_os=id_os).tb_tftd_posicao
    num_posicao = '0' if posicao == 'Por cima' else '1'
    for cod in lista_codigos_equipamentos:
        if cod[3] in ['P', 'F', 'B']:
            caractere_eletroduto = cod[6]
            resultado = [elemento for elemento in lista_codigos_derivacoes if
                         (elemento[6] == caractere_eletroduto and elemento[9] == num_posicao)]

            ids_eqps = [celula.tb_equipamento_tip_eq.pk for celula in
                        TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod=cod)]
            tags_eqps = [celula.tb_eq_ele_tag for celula in
                         TbEquipEletric.objects.filter(tb_eq_ele_tipo='MO', tb_eq_ele_id_os_p=id_os, pk__in=ids_eqps, tb_eq_ele_tag__in=TagInOs)]
            for tag in tags_eqps:
                if resultado[0] in dict_geracao_tabela:
                    dict_geracao_tabela[resultado[0]].append({'TAG': tag, 'ACESSORIOS': 'F1'})
                else:
                    dict_geracao_tabela[resultado[0]] = [{'TAG': tag, 'ACESSORIOS': 'F1'}]

    ids_acessorioeqp = [celula.pk for celula in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=lista_ids_motores)]
    lista_codigos_acessorios = [celula.tb_acessequips_tip_cod for celula in
                                TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess__in=ids_acessorioeqp)]
    for cod in lista_codigos_acessorios:
        if cod[3] in ['P', 'F', 'B']:
            caractere_eletroduto = cod[6]
            resultado = [elemento for elemento in lista_codigos_derivacoes if
                         (elemento[6] == caractere_eletroduto and elemento[9] == num_posicao)]

            ids_eqps = [celula.tb_acessequips_tip_acess.tb_ace_eqp_id_eqp.pk for celula in
                        TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_cod=cod)]
            tags_eqps = [celula.tb_eq_ele_tag for celula in
                         TbEquipEletric.objects.filter(tb_eq_ele_tipo='MO', tb_eq_ele_id_os_p=id_os, pk__in=ids_eqps, tb_eq_ele_tag__in=TagInOs)]
            for tag in tags_eqps:
                eqp_id = TbEquipEletric.objects.get(tb_eq_ele_tag=tag, tb_eq_ele_id_os_p=id_os).pk
                nomes_acessorios = [celula.tb_ace_eqp_id_acess_os.tb_acess_os_id_acess.tb_acess_nome for celula in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=eqp_id)]
                for acess in nomes_acessorios:
                    if resultado[0] in dict_geracao_tabela:
                        dict_geracao_tabela[resultado[0]].append({'TAG': tag, 'ACESSORIOS': acess})
                    else:
                        dict_geracao_tabela[resultado[0]] = [{'TAG': {'TAG': tag}, 'ACESSORIOS': acess}]
    return dict_geracao_tabela

def gera_cabecalho_derivacoes(id_doc, dict_geracao_tabela, folha):
    lista_tipicos_derivacoes = list(dict_geracao_tabela.keys())
    dict_docs = funcao_exibe_docs_tipicos(id_doc)
    lista_cabecalho_tipicos = {}
    for tipico in lista_tipicos_derivacoes:
        folha = folha + 1
        # Cria uma cópia independente de dict_docs e de 'Titulo_tipico'
        lista_cabecalho_tipicos[tipico] = {k: v.copy() if isinstance(v, dict) else v for k, v in dict_docs.items()}

        # Verifica a quantidade de itens em dict_geracao_tabela
        quantidade_tipico = len(dict_geracao_tabela.get(tipico, []))

        # Atualiza o dicionário com o campo 'Formato'
        lista_cabecalho_tipicos[tipico].update({'Formato': {'QUANT': quantidade_tipico}})

        # Adiciona ou atualiza o campo 'CODIGO' em 'Titulo_tipico'
        lista_cabecalho_tipicos[tipico]['Titulo_tipico'].update({'CODIGO': tipico, 'FOLHA': folha})

    return lista_cabecalho_tipicos


def funcao_aux_limpar_folha(acad_obj, endereco_caderno):
    """
    Função que pega uma folha generica já gerada e limpa conteúdo

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    """

    arquivos = os.listdir(endereco_caderno)
    for arquivo in arquivos:
        if arquivo.endswith('.dwg'):
            if arquivo.endswith('-F4.dwg'):
                file_path = os.path.join(endereco_caderno, arquivo)
            else:
                file_path = os.path.join(endereco_caderno, arquivo)

    acad_obj.Documents.Open(file_path)
    pt1 = (196.2439, 255.8258)
    pt2 = (29.9612, 11.904)
    funcao_aux_selecionar_e_deletar(acad_obj, pt1, pt2)
    sleep(2.5)
    funcao_aux_selecionar_e_deletar(acad_obj, pt1, pt2)
    sleep(2.5)


def funcao_gera_dicionario_lista_complementar(id_doc, area):
    os_id = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_doc).tb_doc_dt_id_os.pk
    lista_dicionarios = []
    ordem_servico = TbOsProjeto.objects.get(pk=os_id).tb_os_p_num
    TbOs = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    BuscaTagInOs = TbEquipSubArea.objects.filter(
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_nome=area,
        tb_eq_sub_area_id_sub_area__tb_sub_area_id_area__tb_area_id_os_p=TbOs)
    TagInOs = [i.tb_eq_sub_area_tag for i in BuscaTagInOs]
    tags_motores = [celula.tb_eq_ele_tag for celula in TbEquipEletric.objects.filter(tb_eq_ele_tipo='MO', tb_eq_ele_id_os_p=os_id, tb_eq_ele_tag__in=TagInOs)]
    for tag in tags_motores:
        dict_linha = {}
        id_eqp = TbEquipEletric.objects.get(tb_eq_ele_tag=tag, tb_eq_ele_id_os_p=os_id).pk
        try:
            tipico_forca = TbTipicosForcaEquipamentos.objects.get(tb_equipamento_tip_eq=id_eqp).tb_equipamento_tip_cod
            tipico_suporte = TbTipicoForcaSuportes.objects.get(tb_tfs_id_eqp=id_eqp).tb_tfs_codigo_tip
        except:
            continue
        acessorios_ids = [celula.pk for celula in TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp=id_eqp)]
        if len(acessorios_ids) != 0:
            print()
        lista_acessorios = [celula.tb_acessequips_tip_cod for celula in TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_acess__in=acessorios_ids)]
        dict_linha = {'TAG_EQUIPAMENTO': tag, 'COD_FORCA': tipico_forca, 'COD_SUPORTE': tipico_suporte}
        for index, acessorio in enumerate(lista_acessorios):
            if index < 5:
                dict_linha[f'COD_ACESS_{index + 1}'] = acessorio
        lista_dicionarios.append(dict_linha)
    return lista_dicionarios

def listar_arquivos_dwg(diretorio):
    arquivos_dwg = []
    for raiz, _, arquivos in os.walk(diretorio):
        for arquivo in arquivos:
            if arquivo.lower().endswith(".dwg"):
                arquivos_dwg.append(os.path.join(raiz, arquivo))
    return arquivos_dwg
def funcao_gerar_indice(diretorio='U:\\GERAR FOLHA INDICE\\DETALHES TIPICOS', arquivo_indice='U:\\GERAR FOLHA INDICE\\TEMPLATES\\CORPO.dwg', cabecalho_indice_geral='U:\\GERAR FOLHA INDICE\\TEMPLATES\\CABEÇALHO - INDICE.dwg', linha_indice_geral='U:\\GERAR FOLHA INDICE\\TEMPLATES\\LINHA - INDICE.dwg'):
    acad = CadControl().win32
    sleep(3)
    lista_arquivos = listar_arquivos_dwg(diretorio)
    indice_lista = []
    for arquivo in lista_arquivos:
        acad.Documents.Open(arquivo)
        sleep(2)
        indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad)
        acad.ActiveDocument.Close()
        sleep(1)
    indice_lista = [
        {('NUM_FOLHA' if chave == 'FOLHA' else chave): valor for chave, valor in dicionario.items()}
        for dicionario in indice_lista
    ]
    indice_lista = [dicionario for dicionario in indice_lista if dicionario]
    indice_lista = sorted(indice_lista, key=lambda x: int(x['NUM_FOLHA']))
    acad.Documents.Open(arquivo_indice)
    sleep(2)
    modelspace = acad.ActiveDocument.ModelSpace
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, 269.5002, 0))
    block_ref = modelspace.InsertBlock(insertion_point, cabecalho_indice_geral, 1.0, 1.0, 1.0, 0.0)
    sleep(0.5)
    y = 262.5001
    for linha in indice_lista:
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, y, 0.0))
        block_ref = modelspace.InsertBlock(insertion_point, linha_indice_geral, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        for attrib in block_ref.GetAttributes():
            if attrib.TagString in ['NUM_FOLHA', 'TIPICO', 'DESCRICAO', 'REVISAO']:
                attrib.TextString = linha[attrib.TagString]
        y = y - 3.5

    caminho_final = diretorio + '\\' + 'INDICE'
    acad.ActiveDocument.SaveAs(caminho_final)
    sleep(1)
    acad.ActiveDocument.Close()
    sleep(1)


def adaptacao_rev_lista_cabos(osnum):
    """
    POR FAVOR, APÓS ENTENDER O QUE USA ESSA FUNÇÃO EXCLUIR, TEM QUE MORRER, SEM EXCEÇÃO ! SOMENTE A CONSOLIDAÇÃO QUE MEXE
    NOS VALORES DE REVLISTACABOS, NÃO MEXER EM NADA ATÉ ENTENDER O CONCEITO DE ENCAPSULAMENTO
    """
    os_id = TbOsProjeto.objects.get(tb_os_p_num=osnum).pk
    lista_areas = [celula.pk for celula in TbArea.objects.filter(tb_area_id_os_p=os_id)]
    revisao = 0
    for id_area in lista_areas:
        maior_valor_rev = TbRevListaCabos.objects.filter(
            tb_rev_lc_id_os=os_id,
            tb_rev_lc_id_area=id_area
            ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()
        if revisao < maior_valor_rev:
            revisao = maior_valor_rev
    for id_area in lista_areas:
        maior_valor_rev = TbRevListaCabos.objects.filter(
            tb_rev_lc_id_os=os_id,
            tb_rev_lc_id_area=id_area
            ).order_by('-tb_rev_lc_rev_consolidado').values_list('tb_rev_lc_rev_consolidado', flat=True).first()
        QsRevLc = TbRevListaCabos.objects.filter(tb_rev_lc_id_os=os_id, tb_rev_lc_rev_consolidado=maior_valor_rev, tb_rev_lc_id_area=id_area)
        for RegRevLc in QsRevLc:
            circuito = RegRevLc.tb_rev_lc_circuito
            if circuito == '034-AGM-004/F1':
                print()
            existente = TbRevListaCabos.objects.filter(tb_rev_lc_circuito=circuito, tb_rev_lc_rev_consolidado=revisao).first()
            secao = RegRevLc.tb_rev_lc_secao
            try:
                secao = secao.replace(',', '.')  # Substitui ',' por '.'
                secao = f"{float(secao):.1f}".replace('.', ',')
            except:
                secao = RegRevLc.tb_rev_lc_secao
            if existente:
                existente.tb_rev_lc_tipo_isolacao_cabo = RegRevLc.tb_rev_lc_tipo_isolacao_cabo
                existente.tb_rev_lc_formacao = RegRevLc.tb_rev_lc_formacao
                existente.tb_rev_lc_veia = RegRevLc.tb_rev_lc_veia
                existente.tb_rev_lc_secao = secao
                existente.tb_rev_lc_id_area = RegRevLc.tb_rev_lc_id_area
                existente.tb_rev_lc_destino = RegRevLc.tb_rev_lc_destino
                existente.tb_rev_lc_origem = RegRevLc.tb_rev_lc_origem
                existente.tb_rev_lc_nome_aba = RegRevLc.tb_rev_lc_nome_aba
                existente.tb_rev_lc_bobina = RegRevLc.tb_rev_lc_bobina
                existente.tb_rev_lc_cub_distancia = RegRevLc.tb_rev_lc_distancia
                existente.tb_rev_lc_cub_gav_dest = RegRevLc.tb_rev_lc_cub_gav_dest
                existente.tb_rev_lc_cub_gav_orig = RegRevLc.tb_rev_lc_cub_gav_orig
                existente.tb_rev_lc_cub_rota = RegRevLc.tb_rev_lc_rota
                existente.tb_rev_lc_datetime = RegRevLc.tb_rev_lc_datetime
                existente.tb_rev_lc_notas = RegRevLc.tb_rev_lc_notas
                existente.tb_rev_lc_potencia = RegRevLc.tb_rev_lc_potencia
                existente.tb_rev_lc_tensao = RegRevLc.tb_rev_lc_tensao
                existente.save()
            else:
                RegProj = TbOsProjeto.objects.get(tb_os_p_num=osnum)
                QsSave = TbRevisaoListaCabos(tb_rev_lc_circuito=circuito, tb_rev_lc_rev=revisao, tb_rev_lc_tipo_isolacao_cabo = RegRevLc.tb_rev_lc_tipo_isolacao_cabo,
                                    tb_rev_lc_formacao = RegRevLc.tb_rev_lc_formacao, tb_rev_lc_secao = secao,
                                    tb_rev_lc_id_area = RegRevLc.tb_rev_lc_id_area, tb_rev_lc_destino = RegRevLc.tb_rev_lc_destino,
                                    tb_rev_lc_origem = RegRevLc.tb_rev_lc_origem, tb_rev_lc_nome_aba = RegRevLc.tb_rev_lc_nome_aba,
                                    tb_rev_lc_bobina = RegRevLc.tb_rev_lc_bobina, tb_rev_lc_cub_distancia = RegRevLc.tb_rev_lc_distancia,
                                    tb_rev_lc_cub_gav_dest = RegRevLc.tb_rev_lc_cub_gav_dest, tb_rev_lc_cub_gav_orig = RegRevLc.tb_rev_lc_cub_gav_orig,
                                    tb_rev_lc_cub_rota = RegRevLc.tb_rev_lc_rota, tb_rev_lc_datetime = RegRevLc.tb_rev_lc_datetime,
                                    tb_rev_lc_notas = RegRevLc.tb_rev_lc_notas, tb_rev_lc_potencia = RegRevLc.tb_rev_lc_potencia,
                                    tb_rev_lc_tensao = RegRevLc.tb_rev_lc_tensao, tb_rev_lc_id_os=RegProj, tb_rev_lc_veia = RegRevLc.tb_rev_lc_veia)
                QsSave.save()