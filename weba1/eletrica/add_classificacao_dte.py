from .models import *
from .tipicos import CadControl
from time import sleep
import win32com.client
import pythoncom
from eletrica.add_a1_pro2 import funcao_aux_inserir_dados_autocad

########################################################################################################################
########################################################################################################################
########################################################################################################################
"""
As funções dentro desse corpo são chamadas somente dentro de add_classificacao_dte.py.
"""
def funcao_puxa_pk_os(ordem_serviço):
    os_pk = TbOsProjeto.objects.get(tb_os_p_num=ordem_serviço).pk
    return os_pk

def funcao_puxa_objeto_os(ordem_serviço):
    os_object = TbOsProjeto.objects.get(tb_os_p_num=ordem_serviço)
    return os_object

########################################################################################################################
def funcao_retorna_diametros_eletroduto():

    """
    Retorna todos os diametros dos eletrodutos da tabela (tp_tipicos_forca_diameter_eletroduct).

   Args:
       Não possui.

   Returns:
       valores_tb_diameter_tip_desc: Uma lista contendo os diametros.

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


def funcao_retorna_acessorios(ordem_servico):

    """
     Retorna os acessórios da tabela acessórios (tb_acessorios) relacionado a ordem de serviço.

     Args:
         os: valor da ordem de serviço definido na view.

     Returns:
         acessorios: Uma lista contendo os acessórios.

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
    query_tb_acessorio_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=query_tb_os_projeto)
    pkAcessorios_in_tb_acessorio_os = [celula.tb_acess_os_id_acess.pk for celula in query_tb_acessorio_os]
    nomeAessorios_tb_acessorios = [i.tb_acess_nome for i in TbAcessorios.objects.filter(tb_acess_id__in=pkAcessorios_in_tb_acessorio_os)]

    return nomeAessorios_tb_acessorios

########################################################################################################################
########################################################################################################################
########################################################################################################################
"""
As funções daqui em, diante são usadas na views.py
"""

def funcao_exibe_diametros_e_acessorios(ordem_servico):

    """
    Retorna os acessórios da tabela acessórios (tb_acessorios) relacionado
    com a ordem de serviço e os diametros dos eletrodutos  da  tabela
    (tp_tipicos_forca_diameter_eletroduct).

    Args:
    ordem_servico: valor da ordem de serviço definido na view.

    Returns:
    lista_acessorios: lista de acessórios;
    lista_diametros: lista de diametros;
    lista_acessorios_cadastrados: lista de acessórios cadastrados;

    {"DIAMETROS": lista_diametros, "LISTA_ACESSORIOS": lista_acessorios, "ACESSORIOS_CADASTRADOS": lista_acessorios_cadastrados}

         }
    """

    lista_acessorios             = funcao_retorna_acessorios(ordem_servico)
    lista_diametros              = funcao_retorna_diametros_eletroduto()
    lista_acessorios_cadastrados = funcao_exibe_cadastrados(ordem_servico)

    return {"DIAMETROS": lista_diametros, "LISTA_ACESSORIOS": lista_acessorios, "ACESSORIOS_CADASTRADOS": lista_acessorios_cadastrados}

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

    {'DESCRICAO': acessorio_descricao, "FORMACAO": formacao, 'SECAO': secao, 'ISOLACAO': isolacao, 'CLASSE ISOLACAO': classe_isolacao}
     """

    queryset_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    queryset_acessorio = TbAcessorios.objects.get(tb_acess_nome=acessorios)

    id_acessorio = TbAcessoriosOs.objects.get(tb_acess_os_id_os_p=queryset_os, tb_acess_os_id_acess=queryset_acessorio).tb_acess_os_id
    query_setup = TbSetupAcessorios.objects.get(tb_setup_acess_id_acess_os=id_acessorio)

    #CONSULTA DESCRIÇÃO DO ACESSÓRIO
    acessorio_descricao = queryset_acessorio.tb_acess_desc

    #FORMAÇÃO
    formacao = query_setup.tb_setup_acess_id_form.tb_form_desc

    #SECAO
    secao = query_setup.tb_setup_acess_id_sec.tb_sec_desc

    #ISOLAÇÃO
    isolacao = query_setup.tb_setup_acess_id_isol.tb_isol_material

    #CLASSE ISOLAÇÃO
    classe_isolacao = query_setup.tb_setup_acess_ci_id_iso.tb_list_ci_desc

    dicionario_infos = {'DESCRICAO': acessorio_descricao, "FORMACAO": formacao, 'SECAO': secao, 'ISOLACAO': isolacao, 'CLASSE ISOLACAO': classe_isolacao}
    return dicionario_infos

def funcao_exibe_cadastrados(ordem_servico):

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

    # Etapas de verificação:
    query_verificacao_cadastro_1 = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio__in=pkacessorio)
    verificacao_cadastro_2 = [celula.tb_acessdiams_tip_tipoacessorio.pk for celula in query_verificacao_cadastro_1]
    query_verificacao_cadastro_3 = TbAcessoriosOs.objects.filter(tb_acess_os_id__in=verificacao_cadastro_2)
    verificacao_cadastro_4 = [celula.tb_acess_os_id_acess.pk for celula in query_verificacao_cadastro_3]
    query_tb_acessorios = TbAcessorios.objects.filter(tb_acess_id__in=verificacao_cadastro_4)
    nomes_tb_acessorios = [celula.tb_acess_nome for celula in query_tb_acessorios]

    return nomes_tb_acessorios

def funcao_exibe_acessorios_motor(tag_motores, ordem_servico):

    """
    pep8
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
    dict = {'TIPICOS ACESSORIOS': codigo_tipicos_set, 'REGISTROS DOS ACESSORIOS': query_tipicos_forca_acessequips, 'MOTORES COM ACESSORIOS': lista_motores_tem_acessorios}

    return dict

def funcao_exibe_tipico_acessorio(tag_motores, ordem_servico, tipico):

    """
    Retorna os detalhes típicos dos motores.

    Args:
    tag_motores: idenficação do motor presente na tabela tb_equip_eletric. (string)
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

    query_tb_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=[tag_motores], tb_eq_ele_id_os_p=os)
    id_equip_eletric = [celula.pk for celula in query_tb_equip_eletric]


    query_tb_acessorios_os_1 = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=os)
    id_acessorios_os = [celula.pk for celula in query_tb_acessorios_os_1]


    query_acessorios_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=id_equip_eletric, tb_ace_eqp_id_acess_os__in=id_acessorios_os)
    pk_acessorios_eqp = [celula.tb_ace_eqp_id_acess_os.pk for celula in query_acessorios_eqp]

    query_acessorios_os_2 = TbAcessoriosOs.objects.filter(tb_acess_os_id__in=pk_acessorios_eqp)
    id_acessorios_os_2 = [celula.pk for celula in query_acessorios_os_2]

    query_acessdiams = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio__in=id_acessorios_os_2)

    lista_eletr_id = [celula.tb_acessdiams_tip_eletr.pk for celula in query_acessdiams]
    lista_furacao_id = [celula.tb_acessdiams_tip_furacao.pk for celula in query_acessdiams]


    lista_resultante = []
    lista_pivo = []
    for i in range(len(lista_eletr_id)):
        lista_pivo.append(lista_furacao_id[i])
        lista_pivo.append(lista_eletr_id[i])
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
        tipico_set = tipico_set[:6] + item[0] + tipico_set[6 + 1:]
        tipico_set = tipico_set[:9] + item[1] + tipico_set[9 + 1:]
        lista_tipicos.append(tipico_set)

    dict = {}
    for i in range(len(lista_tipicos)):
        chave = lista_tipicos[i]
        valor = query_acessorios_eqp[i]
        dict[chave] = valor

    return dict

def funcao_exibe_diacabo_carcada_desc(tipico):

    """
    Retorna o diâmetro da furação, diâmetro do eletroduto e o tipo dado um detalhamento típico da entrada de potência
    do motor.

    Args:
    tipico: detalhamento tipico de força. (string)


    Returns:
    dict: dicionário com diâmetro eletroduto, diâmentro eletroduto e tipo do encaixe.

       {
        'DIACABO'              : diâmetro eletroduto,
        'CARCADA'              : diâmetro furação,
        'MATERIAL EQUIPAMENTO' : tipo encaixe
       }
    """
    # Caminho robusto:
    """
    query_acessequips_id = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_cod=tipico)
    pk_acessequips_id = [celula.tb_acessequips_tip_acess_id for celula in query_acessequips_id]

    query_acess_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id__in=pk_acessequips_id)
    pk_acess_eqp = [celula.tb_ace_eqp_id_acess_os.pk for celula in query_acess_eqp]

    query_acess_os = TbAcessoriosOs.objects.filter(tb_acess_os_id__in=pk_acess_eqp)
    id_acess_os = [celula.pk for celula in query_acess_os]

    query_acessdiams = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio__in=id_acess_os)
    pk_acessdims = [celula.tb_acessdiams_tip_eletr.pk for celula in query_acessdiams]

    query_eletroduct = TbTipicosForcaDiameterEletroduct.objects.filter(tb_diameter_tip_id__in=pk_acessdims)
    pk_eletroduct = [celula.tb_diameter_tip_desc for celula in query_eletroduct]
    """

    pk_eletroduct = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_identify=tipico[6]).tb_diameter_tip_desc
    pk_carcada = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_identify=tipico[9]).tb_diameter_tip_desc

    if tipico[3] == 'B' or tipico[3] == 'L':

        query_material_equip = TbTipicosForcaMaterialEquip.objects.get(tb_mat_equip_tip_identify=tipico[10],
                                                                       tb_mat_equip_tip_dependency=1)
        pk_material_equip = query_material_equip.tb_mat_equip_tip_desc
    else:
        if tipico[3] == 'F' or tipico[3] == 'S':
            query_material_equip = TbTipicosForcaMaterialEquip.objects.get(tb_mat_equip_tip_identify=tipico[10],
                                                                           tb_mat_equip_tip_dependency=2)
            pk_material_equip = query_material_equip.tb_mat_equip_tip_desc
        else:
            query_material_equip = TbTipicosForcaMaterialEquip.objects.get(tb_mat_equip_tip_identify=tipico[10],
                                                                           tb_mat_equip_tip_dependency=4)
            pk_material_equip = query_material_equip.tb_mat_equip_tip_desc

    dict_exibe = {'DIACABO': pk_eletroduct, 'CARCACA': pk_carcada,'MATERIAL EQUIPAMENTO': pk_material_equip}

    return dict_exibe


def funcao_exibe_tipicos_motores(ordem_servico):

    os = funcao_puxa_objeto_os(ordem_servico)

    query_equip_eletric_1 = TbEquipEletric.objects.filter(tb_eq_ele_id_os_p=os)
    id_equip_eletric = [celula.pk for celula in query_equip_eletric_1]

    query_tipicos_forca_1 = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq_id__in=id_equip_eletric)
    tipicos_forca = [celula.tb_equipamento_tip_cod for celula in query_tipicos_forca_1]
    pk_tipicos_forca = [celula.tb_equipamento_tip_eq_id for celula in query_tipicos_forca_1]

    query_equip_eletric_2 = TbEquipEletric.objects.filter(tb_eq_ele_id__in=pk_tipicos_forca)
    tipicos_forca_tag = [celula.tb_eq_ele_tag for celula in query_equip_eletric_2]

    tipicos_forca_set = set(tipicos_forca)
    dict_tipicos_tag = {}

    for item in tipicos_forca_set:

        query_tipicos_forca_2 = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_cod__in=[item])
        pk_tipicos_forca_2 = [celula.tb_equipamento_tip_eq_id for celula in query_tipicos_forca_2]
        query_equip_eletric_3 = TbEquipEletric.objects.filter(tb_eq_ele_id__in=pk_tipicos_forca_2)
        pk_equip_eletric_3 = [celula.tb_eq_ele_tag for celula in query_equip_eletric_3]
        dict_tipicos_tag[item] = pk_equip_eletric_3

    return dict_tipicos_tag


def funcao_exibe_docs_tipicos(id_docs_tipicos):
    try:
        query_doc_tipico = TbDocumentosDetalhesTipicos.objects.get(tb_doc_dt_id=id_docs_tipicos)
        detalhe_tipico_eletrica = query_doc_tipico.tb_doc_dt_desc_doc
        tipo_documento = query_doc_tipico.tb_doc_dt_desc_tipo
        descricao_area = query_doc_tipico.tb_doc_dt_desc_area
        num_doc = query_doc_tipico.tb_doc_dt_num_doc
        rev_a1 = query_doc_tipico.tb_doc_dt_rev_a1
        num_cliente = query_doc_tipico.tb_doc_dt_num_cliente
        rev_cliente = query_doc_tipico.tb_doc_dt_rev_cliente
    except Exception as e:
        print(e)

    dict_docs = {'Titulo_tipico': {'DETALHES_TIPICOS': detalhe_tipico_eletrica,
                                   'TÍPICO': tipo_documento,
                                   'DESCRICAO': descricao_area,
                                   'NUMDOC': num_doc,
                                   'REVISAO': rev_a1,
                                   'NÚMERO_CLIENTE': num_cliente,
                                   'REVISAO_CLIENTE': rev_cliente,
                                   }
                 }
    return dict_docs


def funcao_exibe_motores_docs(id_docs_tipicos, ordem_servico):

    dict_docs_motores = {}
    lista_docs_motores = []
    dict_motores = funcao_exibe_tipicos_motores(ordem_servico)
    dict_docs = funcao_exibe_docs_tipicos(id_docs_tipicos)

    chave = list(dict_docs.keys())
    NUM = 3

    for item in dict_motores:

        dict_docs[chave[0]]['CODIGO'] = item
        dict_docs[chave[0]]['FOLHA'] = NUM
        dict_docs_motores[chave[0]] = dict_docs[chave[0]].copy()
        lista_docs_motores.append(dict_docs_motores.copy())
        NUM += 1

        return lista_docs_motores


def funcao_retorna_tipicos_area():

    query_tipicos_area = TbTipicosForcaArea.objects.filter(tb_area_tip_motora=1)
    pk_tipicos_area = [celula.tb_area_tip_desc for celula in query_tipicos_area]

    return pk_tipicos_area





########################################################################################################################
########################################################################################################################

def funcao_cad_insere_dados(titulos_tipicos):


    try:

        titulos = titulos_tipicos[0]
        acad_obj = CadControl().win32
        acad_open_file = acad_obj.Documents.open(r'C:\Users\matheus.dias\Desktop\ACAD_TESTES\testes_funcoes_cad\Novos DT\MX-P10-ACESSÓRIOS')
        sleep(3)
        funcao_aux_inserir_dados_autocad(acad_obj, titulos)

        block_path = 'C:\\Users\\matheus.dias\\Desktop\\ACAD_TESTES\\testes_funcoes_cad\\Novos DT\\TAG.dwg'
        modelspace = acad_obj.ActiveDocument.ModelSpace

        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (100, 50, 200))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        print()
    except Exception as e:
        print(e)


def funcao_cad_insere_dados_tag(titulos_tipicos):

    try:
        titulos = titulos_tipicos[0]
        acad_obj = CadControl().win32
        sleep(1.5)
        acad_open_file = acad_obj.Documents.Open(r'C:\Users\matheus.dias\Desktop\ACAD_TESTES\testes_funcoes_cad\Novos DT\MX-P10-ACESSÓRIOS')
        sleep(1.5)
        modelspace = acad_obj.ActiveDocument.ModelSpace
        funcao_aux_inserir_dados_autocad(acad_obj, titulos)
        sleep(1.5)

        block_path = 'C:\\Users\\matheus.dias\\Desktop\\ACAD_TESTES\\testes_funcoes_cad\\Novos DT\\TAG.dwg'
        x = 201.0458
        y = 265.5000
        delta_y = 4.5003
        lista = ['motor1', 'motor2', 'motor3', 'motor4', 'motor5']
        for c in range(5):
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0))
            block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
            for attrib in block_ref.GetAttributes():
                if attrib.TagString in ['TAG']:
                    attrib.TextString = lista[c]

                attrib.TextString = lista[c]
            y -= delta_y
    except Exception as e:
        print(e)

########################################################################################################################
########################################################################################################################
"""                                             VERSÕES ANTIGAS                                                     """

def funcao_retorna_acessorios_v2(ordem_servico):

    query_tb_os_projeto = funcao_puxa_objeto_os(ordem_servico)
    query_tb_acessorio_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=query_tb_os_projeto)
    pkAcessorios_in_tb_acessorio_os = list()
    for celula in query_tb_acessorio_os:
        pkAcessorios_in_tb_acessorio_os.append(celula.tb_acess_os_id_acess.pk)
    nomeAessorios_tb_acessorios = [i.tb_acess_nome for i in
                                   TbAcessorios.objects.filter(tb_acess_id__in=pkAcessorios_in_tb_acessorio_os)]
    return nomeAessorios_tb_acessorios

def funcao_retorna_acessorios_v3(ordem_servico):

    queryset_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    queryset_acess_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=queryset_os)

    id_acess = []
    acessorios = []

    for celula in queryset_acess_os:
        id_acess.append(celula.tb_acess_os_id_acess.pk)

    i = len(id_acess)

    while i:
        acessorios.append(TbAcessorios.objects.get(pk=id_acess[i - 1]).tb_acess_nome)
        i -= 1

    return acessorios


def testes_cad_1():

    # Abrindo autocad diretamente da lib.
    # Existe uma classe robusta para inicializar o autocad que testa as chaves das versões disponíveis.
    try:
        acad = win32com.client.Dispatch("AutoCAD.Application")
        acad.Visible = True
        print("AutoCAD aberto com sucesso.")
        return acad
    except Exception as e:
        print(e)

def funcao_exibe_tipicos_motores_ruim(ordem_servico):

    os = funcao_puxa_objeto_os(ordem_servico)
    query_acessorios_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=os)
    id_acessorios_os = [celula.tb_acess_os_id for celula in query_acessorios_os]

    query_acessorios_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_acess_os__in=id_acessorios_os)
    pk_acessorios_eqp = [celula.tb_ace_eqp_id_eqp.pk for celula in query_acessorios_eqp]

    query_equip_eletric_1 = TbEquipEletric.objects.filter(tb_eq_ele_id__in=pk_acessorios_eqp)
    id_equip_eletric_1 = [celula.pk for celula in query_equip_eletric_1]

    query_tipicos_forca = TbTipicosForcaEquipamentos.objects.filter(tb_equipamento_tip_eq_id__in=id_equip_eletric_1)
    tipicos_os = [celula.tb_equipamento_tip_cod for celula in query_tipicos_forca]
    id_tipicos_forca = [celula.tb_equipamento_tip_eq_id for celula in query_tipicos_forca]

    query_equip_eletric_2 = TbEquipEletric.objects.filter(tb_eq_ele_id__in=id_tipicos_forca)


# VÍSERAS DE CÓDIGO
"""
queryset_os = TbOsProjeto.objects.get(tb_os_p_num=ordem_servico)
    # Não precisa usar __in, pois se trata de uma lista de objetos.
    queryset_acess_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=queryset_os)
    id_acess_acessdiams = [i.pk for i in queryset_acess_os]
    verif_acessorios_id = TbTipicosForcaAcessdiams.objects.filter(
        tb_acessdiams_tip_tipoacessorio__in=id_acess_acessdiams)
    id_acessorios = []
    nomes_acessorios = []
    for celula in verif_acessorios_id:
        id_acessorios.append(celula.pk)
    acessorios_verificacao = TbAcessorios.objects.filter(tb_acess_id__in=id_acessorios)
    for celula in acessorios_verificacao:
        nomes_acessorios.append(celula.tb_acess_nome)
    return nomes_acessorios

 #TESTES:
    value_os_id = os_id_atri = TbOsProjeto.objects.get(tb_os_p_num=os).tb_os_p_id
    os_id_pk = TbOsProjeto.objects.get(tb_os_p_num=os).pk
    #Ambos os tipos são inteiros
    print(type(os_id_atri))
    print(type(os_id_pk))

    #SEGUNDA SOLUÇÃO:
    #Verifica quais acessórios de tb_acessorios_os estão em tb_tipicos_forca_acessdiams pela lista de acessórios recebida
    #verifica o match entre a PK da OS e o parâmetro lista recebido que contem as strigs dos acessorios.

    queryset_os_v2 = TbOsProjeto.objects.get(tb_os_p_num=os)
    queryset_acess_v2 = TbAcessorios.objects.filter(tb_acess_nome__in=lista_acessorios)

    id_acessorios_v2 = []
    for celula in queryset_acess_v2:
        id_acessorios_v2.append(celula.pk)

    queryset_acess_os_match = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=queryset_os.pk, tb_acess_os_id_acess__in=id_acessorios_v2)

    id_tipicos = []
    for celula in queryset_acess_os_match:
        id_tipicos.append(celula.pk)

    query_nomes_acessorios_v2 = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio__in=id_tipicos)
    id_acessoriosv2 = [celula.tb_acessdiams_tip_id for celula in query_nomes_acessorios_v2]

    nomes_acessoriosv2 = TbAcessorios.objects.filter(tb_acess_id__in=id_acessoriosv2)
    nomes = [celula.tb_acess_nome for celula in nomes_acessoriosv2]


    print()

"""


"""
    query_os_projeto = funcao_puxa_objeto_os(ordem_servico)
    query_tb_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=tag_motores, tb_eq_ele_id_os_p=query_os_projeto)
    id_motor = [celula.tb_eq_ele_id for celula in query_tb_equip_eletric]

    query_tb_acessorio_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=id_motor)
    

    id_motor_acessorios = [celula.pk for celula in query_tb_acessorio_eqp]

    query_tb_equip_eletric_verificado = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=id_motor_acessorios)
    nomes_motores = [celula.tb_eq_ele_tag.pk for celula in query_tb_equip_eletric_verificado]

    return nomes_motores

def funcao_exibe_acessorios_motor(tag_motores, ordem_servico):

  query_tb_equip_eletric = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=tag_motores, tb_eq_ele_id_os_p=query_os_projeto)
    id_motor = [celula.tb_eq_ele_id for celula in query_tb_equip_eletric]

    query_tb_acessorio_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_eqp__in=id_motor)


    id_motor_acessorios = [celula.pk for celula in query_tb_acessorio_eqp]

    query_tb_equip_eletric_verificado = TbEquipEletric.objects.filter(tb_eq_ele_tag__in=id_motor_acessorios)
    nomes_motores = [celula.tb_eq_ele_tag.pk for celula in query_tb_equip_eletric_verificado]

    return nomes_motores






"""


# Função para filtrar:
"""


 i =1
    for celula in query_tb_equip_eletric:
        for j in range(i, len(query_tb_equip_eletric)):
            if celula.tb_eq_ele_tag == query_tb_equip_eletric[j].tb_eq_ele_tag:
                objeto_para_remover = query_tb_equip_eletric[i]
                print(objeto_para_remover)

        i += 1
    for i in range(len(query_tb_equip_eletric)):
        ref = query_tb_equip_eletric[i].tb_eq_ele_tag
        for celula in query_tb_equip_eletric:
           if ref == celula.tb_eq_ele_tag:
               objeto_para_remover = query_tb_equip_eletric[i+1]
               print(objeto_para_remover)


"""

# caminho errado. A string pegamos no meio do processo
"""
def funcao_exibe_tipico_acessorio(tipico_acessorio, ordem_servico):

  os = funcao_puxa_objeto_os(ordem_servico)

    query_tb_tipicos_forca_acessequips = TbTipicosForcaAcessequips.objects.filter(tb_acessequips_tip_cod__in=[tipico_acessorio])
    id_tb_tipicos_forca_acessequips = [celula.tb_acessequips_tip_acess_id for celula in query_tb_tipicos_forca_acessequips]

    query_tb_acessorios_os = TbAcessoriosOs.objects.filter(tb_acess_os_id_os_p=os)
    id_tb_acessorios_os = [celula.pk for celula in query_tb_acessorios_os]

    query_tb_acessorio_eqp = TbAcessorioEqp.objects.filter(tb_ace_eqp_id_acess_os__in=id_tb_acessorios_os, tb_ace_eqp_id__in=id_tb_tipicos_forca_acessequips)
    id_tb_acessorio_eqp = [celula.tb_ace_eqp_id_acess_os.pk for celula in query_tb_acessorio_eqp]

    query_tb_tipicos_forca_acessdiams = TbTipicosForcaAcessdiams.objects.filter(tb_acessdiams_tip_tipoacessorio__in=id_tb_acessorio_eqp)
    id_tb_tipicos_forca_acessdiams = [celula.tb_acessdiams_tip_furacao.pk for celula in query_tb_tipicos_forca_acessdiams]

    query_tb_diameter_eletroduct = TbTipicosForcaDiameterEletroduct.objects.filter()





    query_tb_acessorios_os = TbAcessoriosOs.objects.filter



    tb_tipicos_forca_diameter_eletroduct = TbTipicosForcaDiameterEletroduct.objects.filter(tb_diameter_tip_id=id_tb_tipicos_forca_acessdiams)
    identify_diameter_eletroduct = [celula.tb_diameter_tip_identify for celula in tb_tipicos_forca_diameter_eletroduct]

     for c in range(len(lista_eletr)):
         lista_eletr_furacao[c]
         for i in range(lista_eletr):
             lista_eletr_furacao[c].append(lista_eletr[i])
             lista_eletr_furacao[c].append(lista_furacao[i])



           if len(lista_eletr) > len(lista_furacao):
            tamanho_resultante = len(lista_eletr)
        else:
            tamanho_resultante = len(lista_furacao)

        lista_resultante = [0]*2*len(tamanho_resultante)
        for i in range(tamanho_resultante):
            for j in range(tamanho_resultante):
                lista_resultante


 for item in lista_resultante:
            pk_diameter_eletroduct = []
            for elemento in item:
                query_diameter_eletroduct = TbTipicosForcaDiameterEletroduct.objects.get(tb_diameter_tip_id=elemento).tb_diameter_tip_identify
                pk_diameter_eletroduct.append(query_diameter_eletroduct)
                #pk_diameter_eletroduct = [celula.tb_diameter_tip_identify for celula in query_diameter_eletroduct]
            #if len(pk_diameter_eletroduct) <
            lista_diams.append(pk_diameter_eletroduct)
            print()










"""















