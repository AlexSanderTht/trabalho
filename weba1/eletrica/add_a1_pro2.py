from .models import *
import pandas as pd
from time import sleep
import win32com.client
import pythoncom
import os
import pythoncom
import shutil
from eletrica.tipicos import CadControl, copy_block
from celery_progress.backend import ProgressRecorder
from a1hub.utils import zip_path
from a1hub.utils import copy_arq
from datetime import datetime
#from pyautocad import Autocad, APoint


#############CONFIGURAÇÕES#########################


# -----------VARIAVEIS GLOBAIS ------------
endereco_blocos = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS'  ##ENDEREÇO DE COMPONENTES DE DETALHES TÍPICOS  ###EXEMPLOS: tarja CANCELADO, linha MATERIAIS, LOGO, ...
endereco_chumbadores = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\CHUMBADORES'  ##ENDEREÇO PARA ARMAZENAR TEMPLATES DE CHUMBADORES EM "GERENCIAR TÍPICOS"
endereco_caderno = 'U:\\GERAR TIPICOS\\CADERNO'  ##ENDEREÇO PARA ARMEZENAR CADERNO DE TÍPICO QUE ESTÁ SENDO GERADO
endereco_relatorioPDMS = 'U:\\FWS\\teste\\teste.xlsx' ####ENDEREÇO PARA ARMEZENAR RELATORIO PDMS
dicionario_relatorioPDMS = None ####DICIONARIO QUE VEM DO TRATAMENTO DE DADOS DO RELATORIO PDMS
folha_cabecalho = 3 ## NUMERO DA FOLHA QUE SERA INSERIDO NA PAGINA DO TIPICO
indice_lista = [] ## LISTA COM INSFORMAÇÕES DE ÍNDICE
global_cadcontrol = None
# ------------------------------------------------

# VERÇÕES DO AUTOCAD
ver_cad_2024 = 'AutoCAD.Application.24.3'
ver_cad_2023 = 'AutoCAD.Application.24'
ver_cad_2022 = 'AutoCAD.Application.24.1'
ver_cad_2021 = 'AutoCAD.Application.24.0'
ver_cad_2020 = 'AutoCAD.Application.23.1'
ver_cad_2016 = 'AutoCAD.Application.20.1'
ver_cad_2012 = 'AutoCAD.Application.18.2'
ver_cad_2008 = 'AutoCAD.Application.17.1'

####################################################



def atualiza_endereco_relatorioPDMS(valor_recebido):
    global endereco_relatorioPDMS
    endereco_relatorioPDMS = valor_recebido
    pass


def atualiza_endereco_caderno(valor_recebido):
    global endereco_caderno
    endereco_caderno = valor_recebido
    pass

def atualiza_dicionarios_relatorioPDMS(valor_recebido):
   global dicionario_relatorioPDMS
   dicionario_relatorioPDMS = valor_recebido
   pass


def reinicia_variaveis_globais():
    global indice_lista
    global folha_cabecalho
    indice_lista = []
    folha_cabecalho = 3
    pass

    #---------------------------------------------#

#------------------------------------------------------------------------------------------#
                    #-----         FUNÇÕES AUXILIARES        -----#
#------------------------------------------------------------------------------------------#

                    #---------------------------------------------#



def funcao_aux_selecionar_e_deletar(acad_obj, pt1, pt2):
    # -------- ferramenta que limpa folha de caderno tipico -------#

    try:
        comando_selecao = f"_ERASE\nSELECT\nCROSSING\n{pt1[0]},{pt1[1]}\n{pt2[0]},{pt2[1]}\n\n"
        acad_obj.ActiveDocument.SendCommand(comando_selecao)
        return True
    except Exception as e:
        print(f"Erro ao selecionar e deletar objetos: {e}")
        return False


def funcao_aux_inserir_dados_autocad(acad_obj, dados_blocos):
    """
    Função para inserir dados em atributos de blocos no AutoCAD.

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - dados_blocos: Dicionário contendo informações sobre os blocos e seus atributos.
                    Estrutura: {NOME_BLOCO: {NOME_ATRIBUTO: VALOR}}
    """
    model_space = acad_obj.ActiveDocument.ModelSpace

    for obj in model_space:
        teste_lista = dados_blocos.keys()
        if obj.EntityName == "AcDbBlockReference" and obj.Name in dados_blocos.keys():

            for attrib in obj.GetAttributes():
                if attrib.TagString in dados_blocos[obj.Name].keys():
                    attrib.TextString = dados_blocos[obj.Name][attrib.TagString]
                    sleep(0.5)
    pass


def funcao_aux_extrair_dados_autocad(acad_obj, dados_blocos):
    """
    Função para extrair dados de atributos de blocos no AutoCAD.

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - dados_blocos: Dicionário contendo informações sobre os blocos e seus atributos a serem extraídos.
                    Estrutura: {NOME_BLOCO: [NOME_ATRIBUTO1, NOME_ATRIBUTO2, ...]}

    Returns:
    - dados_extrair: Dicionário contendo os dados extraídos dos blocos.
                     Estrutura: {NOME_BLOCO: {NOME_ATRIBUTO1: VALOR1, NOME_ATRIBUTO2: VALOR2, ...}, ...}
    """
    model_space = acad_obj.ActiveDocument.ModelSpace
    dados_extrair = {}

    for nome_bloco, atributos in dados_blocos.items():
        for obj in model_space:
            if obj.EntityName == "AcDbBlockReference" and obj.Name in dados_blocos:
                HasAttributes = obj.HasAttributes
                if HasAttributes:
                    for attrib in obj.GetAttributes():
                        if attrib.TagString in atributos:
                            dados_extrair[attrib.TagString] = attrib.TextString
                            sleep(0.5)

    return dados_extrair


def funcao_aux_carrega_tabela():
    """
    Função para obter dados do HeL inputado pelo usuário.

    Returns:
    - df: Dataframe contendo os dados extraídos do relatório.
    """

    df = pd.read_excel(endereco_relatorioPDMS)
    return df



def funcao_aux_consultar_tabela(tipico_suporte, os_id):
    """
    Função que busca chumbador cadastrado para cada detalhe típico de suporte.

    Args:
    - típico_suporte: String contendo número do detalhe típico de suporte

    Returns:
    - dados_extrair: Dicionário contendo chumbador e seus respectivo quantitativo.
    Estrutura: {tipico_chumbador: número do detalhe do chumbador, quantidade_chumbador: quantidade para o respectivo suporte}
    """

    try:
        queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=tipico_suporte[:4], tb_gt_tem_tipico__endswith=tipico_suporte[-2:]).first()
        meio_codigo = tipico_suporte
        endereco = encontra_endereco_chumbador(meio_codigo, os_id)
        codigo_chumbador = encontra_codigo_chumbador_endereco(endereco)
        tipico_chumbador = codigo_chumbador
        quantidade_chumbador = queryset.tb_gt_tem_quant_chumbs
        return {
            'tipico_chumbador': tipico_chumbador,
            'quantidade_chumbador': quantidade_chumbador
        }
    except (AttributeError, Exception) as e:
        print("Erro ao consultar a tabela:", e)
        return None



def funcao_aux_limpar_folha(acad_obj):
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


def funcao_aux_deletar_arquivos_bak(pasta):
    """
    Função que remove arquivos .bak

    Args:
    - pasta: Endereço onde pasta está localizada.
    """

    arquivos = os.listdir(pasta)
    for arquivo in arquivos:
        if arquivo.endswith('.bak'):
            caminho_arquivo = os.path.join(pasta, arquivo)
            os.remove(caminho_arquivo)


def funcao_aux_dicionario_indice_complementar(os_id):
    """
    Função que cria dicionário que informa relação de típicos de suporte para típicos de fixação.

    Returns:
    - indice_complementar: Dicionário com típicos de suporte e seus respectivos típicos de chumbador e fixação de bandeja.
                        Estrutura: {SUPORTE: código suporte, CHUMBADOR: código do chumbador, FIX_LEITO: código do fixador no leito, FIX_ELETROCALHA: código do fixador na eletrocalha}
    """

    global dicionario_relatorioPDMS
    indice_complementar=[]
    for linha in dicionario_relatorioPDMS:
        dicionario_indice_complementar={}
        tipico_suporte = str(linha['TIPO']) + '-' + str(linha['TIPICO'])
        if tipico_suporte == 'SO-WC10311UU' or tipico_suporte == 'SO-WC10502UU':
            print()
        meio_tipico = str(linha['TIPICO'])
        queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=meio_tipico[:4], tb_gt_tem_tipico__endswith=meio_tipico[-2:]).first()
        try:

            #antigo#tipico_chumbador = queryset.tb_gt_tem_chumbs
            endereco_chumbador = encontra_endereco_chumbador(meio_tipico, os_id)
            tipico_chumbador = encontra_codigo_chumbador_endereco(endereco_chumbador)
        except Exception as e:
            tipico_chumbador = 'N/A'
        if (tipico_chumbador == '' or tipico_chumbador == None or tipico_chumbador == 'N/A'):
            tipico_chumbador = 'N/A'
        else:
            tipico_chumbador = str(tipico_chumbador)
        dicionario_indice_complementar['SUPORTE']=tipico_suporte
        dicionario_indice_complementar['CHUMBADOR']=tipico_chumbador
        try:
            if int(tipico_suporte[9]) != 0 and (tipico_suporte[11]=='L' or tipico_suporte[11]=='U' or tipico_suporte[11]=='I'):
                #dicionario_indice_complementar['FIX_LEITO'] = 'FX-EP35L01'
                #tipico_fixacao_bandeja = 'FX-EP35L01'
                tipico_fixacao_bandeja = verifica_tipo_fixacao_bandeja('BANDEJA', 'PERFIL')
                tipico_fixacao_bandeja = tipico_fixacao_bandeja[0] + tipico_suporte[1] + tipico_fixacao_bandeja[2:]
                dicionario_indice_complementar['FIX_LEITO'] = tipico_fixacao_bandeja

            if int(tipico_suporte[8]) != 0 and (tipico_suporte[11] == 'L' or tipico_suporte[11] == 'U' or tipico_suporte[11] == 'I' or tipico_suporte[11] == 'A' or  tipico_suporte[11] == 'B' or  tipico_suporte[11] == 'C'):
            #if int(tipico_suporte[8]) != 0 and (tipico_suporte[11] == 'L' or tipico_suporte[11] == 'U' or tipico_suporte[11] == 'I'):
                #dicionario_indice_complementar['FIX_ELETROCALHA'] = 'FX-EP12C01'
                #tipico_fixacao_bandeja = 'FX-EP12C01'
                tipico_fixacao_bandeja = verifica_tipo_fixacao_bandeja('ELETROCALHA', 'PERFIL')
                tipico_fixacao_bandeja = tipico_fixacao_bandeja[0] + tipico_suporte[1] + tipico_fixacao_bandeja[2:]
                dicionario_indice_complementar['FIX_ELETROCALHA'] = tipico_fixacao_bandeja

            if int(tipico_suporte[9]) != 0 and (tipico_suporte[11] == 'P' or tipico_suporte[11] == 'D'):
                #dicionario_indice_complementar['FIX_LEITO'] = 'FX-PP35L01'
                #tipico_fixacao_bandeja = 'FX-PP35L01'
                tipico_fixacao_bandeja = verifica_tipo_fixacao_bandeja('BANDEJA', 'PERFILADO')
                tipico_fixacao_bandeja = tipico_fixacao_bandeja[0] + tipico_suporte[1] + tipico_fixacao_bandeja[2:]
                dicionario_indice_complementar['FIX_LEITO'] = tipico_fixacao_bandeja

            if int(tipico_suporte[8]) != 0 and (tipico_suporte[11] == 'P' or tipico_suporte[11] == 'D'  or tipico_suporte[11] == 'A' or  tipico_suporte[11] == 'B' or  tipico_suporte[11] == 'C'):
            #if int(tipico_suporte[8]) != 0 and (tipico_suporte[11] == 'P' or tipico_suporte[11] == 'D'):
                #dicionario_indice_complementar['FIX_ELETROCALHA'] = 'FX-EP12C01'
                #tipico_fixacao_bandeja = 'FX-PP12C01'
                tipico_fixacao_bandeja = verifica_tipo_fixacao_bandeja('ELETROCALHA', 'PERFILADO')
                tipico_fixacao_bandeja = tipico_fixacao_bandeja[0] + tipico_suporte[1] + tipico_fixacao_bandeja[2:]
                dicionario_indice_complementar['FIX_ELETROCALHA'] = tipico_fixacao_bandeja

            if int(tipico_suporte[9]) == 0:
                dicionario_indice_complementar['FIX_LEITO'] = 'N/A'

            if int(tipico_suporte[8]) == 0:
                dicionario_indice_complementar['FIX_ELETROCALHA'] = 'N/A'

            indice_complementar.append(dicionario_indice_complementar)
        except:
            continue
    return indice_complementar

def verifica_tipo_fixacao_bandeja(bandeja, suporte):
    id_tipo = TbGerenciarTipicosGpsBandejas.objects.get(tb_gt_gp_band_tipo=bandeja, tb_gt_gp_fixacao=suporte).pk
    path_fix_band = TbGpBandElet.objects.get(tb_gp_be_id_gps_band=id_tipo).tb_gp_be_id_gt_ftc.tb_gt_ftc_dir_dwg
    # = TbGtFilesTalasChumb.objects.get(pk=id_grupo).
    path_fix_band=path_fix_band[44:-4]
    return path_fix_band



def encontra_endereco_chumbador(codigo_suporte, os_id):
    pasta_origem = TbGtTemplates.objects.get(tb_gt_tem_tipico__contains=codigo_suporte[:5], tb_gt_tem_tipico__endswith=codigo_suporte[-2:]).tb_gt_tem_chumbs
    ids_pastas = [celula.pk for celula in TbGtFilesTalasChumb.objects.filter(tb_gt_ftc_tipo='CHUMBADORES', tb_gt_ftc_dir_dwg__icontains=pasta_origem)]
    try:
        endereco = TbGtChumbsOs.objects.get(tb_gt_c_os_id_os=os_id, tb_gt_c_os_id_chumb__in=ids_pastas).tb_gt_c_os_id_chumb.tb_gt_ftc_dir_dwg
    except Exception as e:
        print()
    return endereco

def encontra_codigo_chumbador_endereco(nome_caminho):
    # Localiza a última barra invertida
    ultima_barra = nome_caminho.rfind('\\')

    # Pega a parte após a última barra (nome completo do arquivo)
    nome_arquivo = nome_caminho[ultima_barra + 1:]

    # Localiza o índice do caractere underscore (_) no nome do arquivo
    indice_underscore = nome_arquivo.rfind('_')

    if indice_underscore != -1:
        return nome_arquivo[
               indice_underscore + 1:-4]
    return None


def funcao_aux_gerar_folha_indice_complementar(acad_obj, dicionario_indice_complementar, nome_base):
    """
    Função para gerar o índice complementar, página 3 do caderno.

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - dicionario_indice_complementar: Dicionário contendo dados sobre os típicos do índice complementar
                        Estrutura: {SUPORTE: código suporte, CHUMBADOR: código do chumbador, FIX_LEITO: código do fixador no leito, FIX_ELETROCALHA: código do fixador na eletrocalha}
    - nome_base: String contendo nome comum dos arquivos do caderno de típicos.
    """
    for _ in range(3):
        try:
            endereco_template = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\CORPO.dwg'
            funcao_aux_limpar_folha(acad_obj)
            modelspace = acad_obj.ActiveDocument.ModelSpace
            block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\CABECALHO - INDICE_COMPLEMENTAR.dwg'
            insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, 269.5002, 0.0))
            block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
            block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\LINHA - INDICE_COMPLEMENTAR.dwg'
            y = 258.0001
            for linha in dicionario_indice_complementar:
                insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, y, 0.0))
                block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
                sleep(0.5)
                for attrib in block_ref.GetAttributes():
                    if attrib.TagString in ['SUPORTE', 'CHUMBADOR', 'FIX_LEITO', 'FIX_ELETROCALHA']:
                        attrib.TextString = linha[attrib.TagString]
                y = y - 3.5
            funcao_aux_inserir_dados_autocad(acad_obj, {'Formato': {'QUANT': '-'},
                                                                    'Titulo_tipico': {'REVISAO': 0, 'DESCRICAO_2': 'INDICE COMPLEMENTAR', 'FOLHA': 3, 'CODIGO': '-'}})
            sleep(0.5)
            # Pegar dados para indice da folha 2
            global indice_lista
            funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)
            sleep(0.5)
            caminho_indice_complementar = endereco_caderno + '\\' + nome_base + '-F3.dwg'
            acad_obj.ActiveDocument.SaveAs(caminho_indice_complementar)
            acad_obj.ActiveDocument.Close()
            break
        except:
            os.system(f"C:\\a1fer\\kill_cad.bat")
            acad_obj = CadControl().win32
            continue

#--------------------------------------------------------------------------------#
#--------------------------------------------------------------------------------#






                            ##################################

###########################################################################################
                      #####         FUNÇÕES PRINCIPAIS        #####
###########################################################################################

                            ##################################



def funcao_add_a1_inserir_materiais(acad_obj ,linha_tipico_x, linha_tipico_y ,dict_material):
    """
    Função que insere os materiais no detalhe típico

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - y: Coordenada y para inserção do material no detalhe típico.
    - dict_material: Dicionário contendo informações sobre o material.
                        Estrutura: {ITEM: sequência do material, CODA1: código do material, DESCRICAO: descrição do material, UNID: unidades do quantitativo, QUANT: quantidade do material}

    Returns:
    - y: coordenada y do próximo material a ser inserido
    """

    modelspace = acad_obj.ActiveDocument.ModelSpace
    try:
        block_path='C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\Componente.dwg'
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (linha_tipico_x, linha_tipico_y, 0.0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        if block_ref.HasAttributes:
            for attrib in block_ref.GetAttributes():
                #if attrib.TagString in ['ITEM', 'CODA1', 'DESCRICAO', 'UNID', 'QUANT']:
                attrib.TextString = dict_material[attrib.TagString]

    except Exception as e:
        print(e)
    linha_tipico_y = linha_tipico_y + 3.5
    return linha_tipico_y


def funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj):
    """
    Função para armazenar os dados extraídos pelo autocad AutoCAD.

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - indice_lista: Dicionário contendo informações de índice de cada folha do detalhe típico.
                       Estrutura: {FOLHA: página do caderno, TIPICO: número do detalhe típico, DESCRIÇÃO: descrição da página, REVISÃO: revisão da página}

    Returns:
    - indice_lista: Dicionário contendo informações de índice de cada folha do detalhe típico.
                       Estrutura: {FOLHA: página do caderno, TIPICO: número do detalhe típico, DESCRIÇÃO: descrição da página, REVISÃO: revisão da página}

    """

    dados = funcao_aux_extrair_dados_autocad(acad_obj, {'Titulo_tipico': ['FOLHA', 'CODIGO', 'DESCRICAO_2', 'REVISAO']})
    if dados.get('CODIGO', None) is not None:
        dados['TIPICO'] = dados.pop('CODIGO')
    if dados.get('DESCRICAO_2', None) is not None:
        dados['DESCRICAO'] = dados.pop('DESCRICAO_2')
    #dados = funcao_aux_extrair_dados_cabecalho(acad_obj)
    indice_lista.append(dados)
    return indice_lista




#__endswith
def funcao_aux_gerar_indice_principal(acad_obj, nome_base):
    """
    Função que gera a folha 2 do caderno de típicos

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - nome_base: String contendo nome do arquivo.
    """

    global indice_lista
    #nome_base = funcao_aux_buscar_nome_tipico(endereco_caderno)
    indice_lista = [
        {('NUM_FOLHA' if chave == 'FOLHA' else chave): valor for chave, valor in dicionario.items()}
        for dicionario in indice_lista
    ]
    indice_lista = [dicionario for dicionario in indice_lista if dicionario]
    indice_lista = sorted(indice_lista, key=lambda x: int(x['NUM_FOLHA']))
    funcao_aux_limpar_folha(acad_obj)
    # inserir cabeçalho do indice complementar
    modelspace = acad_obj.ActiveDocument.ModelSpace
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\CABEÇALHO - INDICE.dwg'
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, 269.5002, 0.0))
    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
    # inserir linhas do indice complementar
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\LINHA - INDICE.dwg'
    y = 262.5001
    for linha in indice_lista:
        # modelspace = acad_obj.ActiveDocument.ModelSpace
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, y, 0.0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        for attrib in block_ref.GetAttributes():
            try:
                if attrib.TagString in ['NUM_FOLHA', 'TIPICO', 'DESCRICAO', 'REVISAO']:
                    attrib.TextString = linha[attrib.TagString]
            except:
                continue
        y = y - 3.5
    funcao_aux_inserir_dados_autocad(acad_obj, {'Formato': {'QUANT': '-'},
                                                            'Titulo_tipico': {'DESCRICAO_2': 'INDICE', 'REVISAO': 0, 'REVISAO_CLIENTE': 0, 'CODIGO': '-', 'FOLHA': 2}})
    #funcao_aux_passar_titulo_indice(acad_obj, 'INDICE')
    sleep(0.5)
    endereco_indice = endereco_caderno + '\\' + nome_base + '-F2.dwg'
    #funcao_aux_inserir_dados_autocad(acad_obj, {'Titulo_tipico': {'FOLHA': 2}})
    #funcao_aux_passar_dados_pagina(acad_obj, 2)
    sleep(0.5)
    acad_obj.ActiveDocument.SaveAs(endereco_indice)
    acad_obj.ActiveDocument.Close()
    funcao_aux_deletar_arquivos_bak(endereco_caderno)


def funcao_add_a1_consulta_relatorioPDMS(os_id):
    """
    Função que faz um processamento de dados do relatório HeL inputado pelo usuário.

    Returns:
    - soma_por_grupo: Objeto GroupBy relacionando os típicos de suportes com seus respectivos chumbadores.
    """

    df = funcao_aux_carrega_tabela()
    df_filtrado = df[df.iloc[:, 5] != '-'].copy()
    for indice, linha in df_filtrado.iterrows():

        variavel_teste = linha['TÍPICO']
        resultado_consulta = funcao_aux_consultar_tabela(linha['TÍPICO'], os_id)
        if resultado_consulta is None:
            continue
        tipico_chumbador = resultado_consulta['tipico_chumbador']
        quantidade_chumbador = resultado_consulta['quantidade_chumbador']
        df_filtrado.loc[indice, 'Tipico chumbadores'] = tipico_chumbador
        df_filtrado.loc[indice, 'Multiplicação'] = int(linha['QTD TOTAL']) * int(quantidade_chumbador)
    soma_por_grupo = df_filtrado.groupby('Tipico chumbadores')['Multiplicação'].sum()
    return soma_por_grupo


def funcao_add_a1_passar_dados_chumbador(model_space, quantidade):
    """
    Função que passa para os detalhe, do respectivo chumbador, o quantitativo total

    Args:
    - model_space: ModelSpace do AutoCAD para manipulação.
    - quantidade: Número contendo o quantitativo total.
    """

    for obj in model_space:
        if obj.EntityName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Formato':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'QUANT':
                            attrib.TextString = quantidade
                            sleep(0.5)



def funcao_add_a1_definicao_estrutura_tabela_gates(tipico_dict):
    lista_medidas_final = []
    for topic in tipico_dict['TABLE']:
        lista_medidas = []
        for chave, valor in topic.items():
            if valor != '-' and chave not in ['GATE', 'QTDE']:
                lista_medidas.append(chave)
        if len(lista_medidas) > len(lista_medidas_final):
            lista_medidas_final = lista_medidas
    estrutura_gate = '+'.join(lista_medidas_final)
    return estrutura_gate





def funcao_add_a1_inserir_tabela_gates(topic, acad_obj, x, y, estrutura_tabela_gates):
    """
    Função que insere as informações de gate das tabelas dos típicos de suporte

    Args:
    - topic: dicionário contendo informações dos gates.
    - acad_obj: Objeto do AutoCAD para manipulação.
    """
    modelspace = acad_obj.ActiveDocument.ModelSpace
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\POSSIBILIDADES - TABELAS DE GATE\\' + estrutura_tabela_gates + '\\CELULA.dwg'
    #block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\CELULA.dwg'
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0.0))
    try:
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.3)
    except Exception as e:
        print(e)
    if block_ref.HasAttributes:
        for attrib in block_ref.GetAttributes():
            #if attrib.TagString in ['GATE', 'L1', 'H1', 'D', 'L2', 'H2', 'QTDE']:
            attrib.TextString = topic[attrib.TagString]
            sleep(0.3)


def funcao_add_a1_inserir_titulo(acad_obj, os_projeto, endereco_tipico, repeticao_marca, id_doc):
    """
    Função que insere cabeçalho nas folhas dos detalhes típicos

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - os_projeto: Número do projeto.
    - endereço_tipico: String contendo o endereço do arquivo
    """

    try:
        tipo_tipico = TbTipoDocDetalhesTipicos.objects.get(tb_td_dt_nome='SUPORTES E BANDEJAS').pk
        os_tipico = TbOsProjeto.objects.filter(tb_os_p_num=os_projeto).first()
        dados_cabecalho = TbDocumentosDetalhesTipicos.objects.filter(tb_doc_dt_id_os=os_tipico.pk, tb_doc_dt_id_tipo_doc=tipo_tipico, pk=id_doc).first()
        cabecalho = {
            'Titulo_tipico': {},
            'Formato': {}
        }
        if dados_cabecalho:
            cabecalho['Titulo_tipico']['NUMDOC'] = '' if dados_cabecalho.tb_doc_dt_num_doc is None else dados_cabecalho.tb_doc_dt_num_doc
            cabecalho['Titulo_tipico']['REVISAO'] = '' if dados_cabecalho.tb_doc_dt_rev_a1 is None else dados_cabecalho.tb_doc_dt_rev_a1
            cabecalho['Titulo_tipico']['REVISAO_CLIENTE'] = '' if dados_cabecalho.tb_doc_dt_rev_cliente is None else dados_cabecalho.tb_doc_dt_rev_cliente
            #cabecalho['Titulo_tipico']['CLIENTE'] = os_tipico.tb_os_p_cliente
            #cabecalho['Titulo_tipico']['PROJETO'] = os_tipico.tb_os_p_projeto
            cabecalho['Titulo_tipico']['DETALHES_TIPICOS'] = '' if dados_cabecalho.tb_doc_dt_desc_doc is None else dados_cabecalho.tb_doc_dt_desc_doc
            cabecalho['Titulo_tipico']['TÍPICO'] = '' if dados_cabecalho.tb_doc_dt_desc_tipo is None else dados_cabecalho.tb_doc_dt_desc_tipo
            cabecalho['Titulo_tipico']['DESCRICAO'] = '' if dados_cabecalho.tb_doc_dt_desc_area is None else dados_cabecalho.tb_doc_dt_desc_area
            cabecalho['Titulo_tipico']['NÚMERO_CLIENTE'] = '' if dados_cabecalho.tb_doc_dt_num_cliente is None else dados_cabecalho.tb_doc_dt_num_cliente
            #if dados_cabecalho.tb_doc_dt_data:
            #    data_extraida = dados_cabecalho.tb_doc_dt_data
            #    cabecalho['Titulo_tipico']['DATA'] = data_extraida.strftime('%d/%m/%y')
            global folha_cabecalho
            if repeticao_marca == False:
                folha_cabecalho = folha_cabecalho+1
            folha = folha_cabecalho
            cabecalho['Titulo_tipico']['FOLHA'] = folha

            funcao_aux_inserir_dados_autocad(acad_obj, cabecalho)
        global indice_lista
        if repeticao_marca == False:
            indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)
        nome_arquivo = str(cabecalho['Titulo_tipico']['NUMDOC']) + '-F' + str(cabecalho['Titulo_tipico']['FOLHA'])
        endereco_tipico = os.path.dirname(endereco_tipico)
        endereco_tipico = endereco_tipico + '\\' + nome_arquivo + '.dwg'
        return endereco_tipico
    except Exception as e:
        print(e)
        return None






def funcao_add_a1_adapta_pela_area(quantitativo, area, acad_obj):
    """
    Função para gerar o índice complementar, página 3 do caderno.

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - dicionario_indice_complementar: Dicionário contendo dados sobre os típicos do índice complementar
                            Estrutura: {SUPORTE: código suporte, CHUMBADOR: código do chumbador, FIX_LEITO: código do fixador no leito, FIX_ELETROCALHA: código do fixador na eletrocalha}
    - nome_base: String contendo nome comum dos arquivos do caderno de típicos.
    """

    nome_area=TbGerenciarTipicosAreas.objects.get(tb_gt_areas_desc=area).tb_gt_areas_nome
    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Titulo_tipico' or obj.Name == 'Formato':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'CODIGO':
                            #attrib.TextString = area + str(attrib.TextString)[2:]
                            attrib.TextString = attrib.TextString[0] + str(area)[1] + attrib.TextString[2:]
                            sleep(0.5)
                        if attrib.TagString == 'DESCRICAO_2':
                            attrib.TextString = attrib.TextString + ' PARA ' + nome_area
                            sleep(0.5)
                        if attrib.TagString == 'QUANT':
                            attrib.TextString = quantitativo
                            sleep(0.5)


def funcao_add_a1_gerar_indices(acad_obj, path_to_copy, id_doc, save_method, error_list=None, debug=False):
    """
    Função para gerar os índices, páginas 2 e 3 do caderno.

    Args:
    - acad_obj: Objeto do AutoCAD para manipulação.
    - path_to_copy: String contendo o endereço do caderno de detalhes típicos
    - id_doc: ID do documento

    """

    if not debug:
        progress = ProgressRecorder(funcao_add_a1_gerar_indices)
        progress.set_progress(1, 2, 'Abrindo o Autocad')
    atualiza_endereco_caderno(path_to_copy)
    ObjDoc = TbDocumentosDetalhesTipicos.objects.get(pk=id_doc)
    list_files_error = []
    indice_lista = []
    nome_base = ObjDoc.tb_doc_dt_num_doc
    endereco_antigo = path_to_copy + '\\' + '0001__capa_dwg' + '.dwg'
    novo_nome = path_to_copy + '\\' + nome_base + '-F1.dwg'
    os.rename(endereco_antigo, novo_nome)
    if not debug:
        progress.set_progress(2, 2, 'Percorrendo os arquivos')
    sleep(0.5)
    id_os = ObjDoc.tb_doc_dt_id_os.pk
    dicionario_indice_complementar = funcao_aux_dicionario_indice_complementar(id_os)
    funcao_aux_gerar_folha_indice_complementar(acad_obj, dicionario_indice_complementar, nome_base)
    sleep(0.5)
    funcao_aux_gerar_indice_principal(acad_obj, nome_base)
    sleep(0.5)
    if not debug:
        progress.set_progress(1, 1, 'Finalizando')
    #for file in error_list:
    #    try:
    #        copy_arq(file, path_to_copy)
    #    except:
    #        pass
    return zip_path(path_to_copy)



# ------------- DESATIVADA POR ENQUANTO ------------ #

#def gerar_tipico(caminho_arquivo, series, win, modelspace):
#    if win is not None and modelspace is not None:
#        try:
#            correspondencia_encontrada = False
#            file_path = caminho_arquivo
#            open_modelspace(win, file_path)
#            for nome_tipico, quantidade_tipico in series.items():
#                if find_and_set_attribute(win, 'Formato', 'TIPICO', nome_tipico, quantidade_tipico):
#                    correspondencia_encontrada = True
#            if not correspondencia_encontrada:
#                sleep(1)
#                copy_and_paste_block(win, modelspace, 47, 57)
#                zera_qte_tipico(win)
#            save_current_document(win)
#            close_autocad_document(win)
#        except Exception as e:
#            print(f"Erro ao gerar típico: {e}")
#        finally:
#            print('opaa')
#    else:
#        print("Falha ao inicializar o AutoCAD 2008.")




#def find_and_set_attribute(win, block_name, attribute_name, nome_tipico, quantidade_tipico):
#    model_space = win.ActiveDocument.ModelSpace
#    for obj in model_space:
#        if obj.ObjectName == "AcDbBlockReference" and obj.Name == block_name:
#            for attrib in obj.GetAttributes():
#                if attrib.TagString == 'TIPICO' and attrib.TextString == nome_tipico:
#                    for attrib in obj.GetAttributes():
#                        if attrib.TagString == 'QUANT' and attrib.TextString != quantidade_tipico:
#                            attrib.TextString = quantidade_tipico
#                            for attrib in obj.GetAttributes():
#                                if attrib.TagString == 'REVISAO':
#                                    revisao = attrib.TextString
#                                    revisao = int(revisao)
#                                    revisao += 1
#                                    attrib.TextString = str(revisao)
#                    return True


#def zera_qte_tipico(win):
#    sleep(0.2)
#    model_space = win.ActiveDocument.ModelSpace
#    for obj in model_space:
#        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
#                for attrib in obj.GetAttributes():
#                    #pdb.set_trace()
#                    if attrib.TagString == 'QUANT':
#                        attrib.TextString='0'


#def copy_and_paste_block(win, modelspace, x, y):
#    # Abra o arquivo DWG que contém o bloco a ser copiado
#    file_path_bloco = endereco_blocos + '/' + 'CANCELADO.dwg'
#    # file_path_bloco = 'U:/cad test/CANCELADO.dwg'
#    bloco = open_modelspace(win, file_path_bloco)
#    sleep(0.3)
#    if bloco.Count == 0:
#        print("O espaço de modelo está vazio. Não há objetos para selecionar.")
#    sleep(0.3)
#    doc = win.ActiveDocument
#    doc.SendCommand('_ai_selall\n')
#    sleep(0.3)
#    command = f'_copybase\n{30},{0}\n'
#    doc.SendCommand(command)
#    sleep(0.3)
#    doc.SendCommand(f'{30},{0}\n')
#    doc.Close()
#    doc = win.ActiveDocument
#    x = 37
#    y = 57
#    command = f'_pasteclip\n{47},{57}\n'
#    doc.SendCommand(command)
#    doc.Save()


#def funcao_aux_passar_titulo_indice(acad_obj, tipo_indice):
    # -------- ferramenta que insere dados de cabeçalho no índice -------#

#    model_space = acad_obj.ActiveDocument.ModelSpace
#    for obj in model_space:
#        if obj.ObjectName == "AcDbBlockReference":
#            HasAttributes=obj.HasAttributes
#            if HasAttributes:
#                if obj.Name == 'Formato':
#                    for attrib in obj.GetAttributes():
#                        if attrib.TagString == 'DESCRICAO':
#                            attrib.TextString=tipo_indice
#                            sleep(0.5)
#                        if attrib.TagString == 'REVISAO':
#                            attrib.TextString='0'
#                            sleep(0.5)
#                        if attrib.TagString == 'TIPICO':
#                            attrib.TextString='-'
#                            sleep(0.5)
#                        if attrib.TagString == 'QUANT':
#                            attrib.TextString='-'
#                            sleep(0.5)

#def funcao_aux_extrair_dados_cabecalho(acad_obj):
    # -------- ferramenta que extrai dados de cabeçalho -------#

#    indice_tipico = {}
#    model_space = acad_obj.ActiveDocument.ModelSpace
#    for obj in model_space:
#        if obj.ObjectName == "AcDbBlockReference":
#            HasAttributes = obj.HasAttributes
#            if HasAttributes:
#                if obj.Name == 'Titulo_tipico' or obj.Name == 'Formato':
#                    for attrib in obj.GetAttributes():
#                        if attrib.TagString == 'FOLHA':
#                            indice_tipico['NUM_FOLHA'] = attrib.TextString
#                            sleep(0.5)
#                        if attrib.TagString == 'TIPICO':
#                            indice_tipico['TIPICO'] = attrib.TextString
#                            sleep(0.5)
#                        if attrib.TagString == 'DESCRICAO':
#                            indice_tipico['DESCRICAO'] = attrib.TextString
#                            sleep(0.5)
#                        if attrib.TagString == 'REVISAO':
#                            indice_tipico['REVISAO'] = attrib.TextString
#                            sleep(0.5)
#    return indice_tipico
#def funcao_aux_buscar_nome_tipico(diretorio):
    # -------- ferramenta que verifica qual nome do caderno tipico -------#

#    arquivos = os.listdir(diretorio)
#    for arquivo in arquivos:
#        if arquivo.endswith('-F1.dwg'):
#            nome_base=arquivo[:-7]
#    return nome_base
#def funcao_aux_copy_block2(acad_obj, file_bloco, x, y):
    # -------- ferramenta que da um "copyspecial" no bloco -------#

#    file_path_bloco = endereco_blocos + '\\' + file_bloco + '.dwg'
#    doc = acad_obj.Documents.Open(file_path_bloco)
#    acad_obj.ActiveDocument.SendCommand('_ai_selall\n')
#    sleep(0.5)
#    command = f'_copybase\n{x},{y}\n'
#    acad_obj.ActiveDocument.SendCommand(command)
#    sleep(0.5)
#    acad_obj.ActiveDocument.SendCommand(f'{x},{y}\n')
#    acad_obj.ActiveDocument.Close()

#def funcao_aux_passar_dados_materiais2(acad_obj, material):
    # -------- ferramenta para inserir dados em bloco de material -------#

#    model_space = acad_obj.ActiveDocument.ModelSpace
#    try:
#        for entity in model_space:
#            if entity.EntityName == "AcDbBlockReference":
#                HasAttributes = entity.HasAttributes
#                if HasAttributes:
#                    for attrib in entity.GetAttributes():
#                        if attrib.TagString == 'ITEM':
#                            attrib.TextString = material['ITEM']
#                            sleep(0.5)
#                        if attrib.TagString == 'CODA1':
#                            attrib.TextString = material['CODA1']
#                            sleep(0.5)
#                        if attrib.TagString == 'DESCRICAO':
#                            attrib.TextString = material['DESCRICAO']
#                            sleep(0.5)
#                        if attrib.TagString == 'QUANT':
#                            attrib.TextString = material['QUANT']
#                            sleep(0.5)
#                        if attrib.TagString == 'UNID':
#                            attrib.TextString = material['UNID']
#                            sleep(0.5)
#    except Exception as e:
#        print(f"Erro: {e}")

#def funcao_aux_paste_block(acad_obj, x, y):
    # -------- ferramenta que faz colagem especial do bloco -------#

#    command = f'_pasteclip\n{x},{y}\n'
#    acad_obj.ActiveDocument.SendCommand(command)
#    sleep(0.5)

#def funcao_aux_passar_dados_pagina(acad_obj, pagina):
    # -------- ferramenta para inserir página 2 no cabeçalho -------#

#    model_space = acad_obj.ActiveDocument.ModelSpace
#    for obj in model_space:
#        if obj.ObjectName == "AcDbBlockReference":
#            HasAttributes = obj.HasAttributes
#            if HasAttributes:
#                if obj.Name == 'Titulo_tipico' or obj.Name == 'Formato':
#                    for attrib in obj.GetAttributes():
#                        if attrib.TagString == 'FOLHA':
#                            attrib.TextString = pagina


#def funcao_aux_passar_dados_cabecalho_tipico(acad_obj, cabecalho):
    # -------- ferramenta para inserir página 2 no cabeçalho -------#

#    model_space = acad_obj.ActiveDocument.ModelSpace
#    for obj in model_space:
#        if obj.ObjectName == "AcDbBlockReference":
#            HasAttributes = obj.HasAttributes
#            if HasAttributes:
#                if obj.Name == 'Titulo_tipico' or obj.Name == 'Formato':
#                    for attrib in obj.GetAttributes():
#                        if attrib.TagString in ['FOLHA', 'REVISAO', 'DATA', 'NUMDOC', 'NÚMERO_CLIENTE', 'TÍPICO', 'CLIENTE', 'PROJETO']:
#                            attrib.TextString = cabecalho[attrib.TagString]

#def funcao_aux_passar_dados_materiais(acad_obj, material):
    # -------- ferramenta para inserir dados em bloco de material -------#


    #model_space = acad_obj.win32.ActiveDocument.ModelSpace
#    model_space = acad_obj.ActiveDocument.ModelSpace
#    for obj in model_space:
#        if obj.ObjectName == "AcDbBlockReference":
#            HasAttributes = obj.HasAttributes
#            if HasAttributes:
#                if obj.Name == 'MAT_A1' or obj.Name =='Componente':
#                    for attrib in obj.GetAttributes():
#                        if attrib.TagString == 'ITEM' and attrib.TextString=='ITEM':
#                            attrib.TextString=material['ITEM']
#                            #sleep(0.3)
#                        if attrib.TagString == 'CODA1' and attrib.TextString=='CODA1':
#                            attrib.TextString=material['CODA1']
#                            #sleep(0.3)
#                        if attrib.TagString == 'DESCRICAO' and attrib.TextString=='DESCRICAO':
#                            attrib.TextString=material['DESCRICAO']
#                            #sleep(0.3)
#                        if attrib.TagString == 'QUANT' and attrib.TextString=='QUANT':
#                            attrib.TextString=material['QUANT']
#                            #sleep(0.3)
#                        if attrib.TagString == 'UNID' and attrib.TextString=='UNID':
#                            attrib.TextString=material['UNID']
#                            #sleep(0.3)
#    pass

#def funcao_add_a1_copiar_arquivos_para_endereco(list_dir, tmp, ObjDoc):

#    titulo_pagina = ObjDoc.tb_doc_dt_num_doc
#    for caminho_antigo_arquivo in list_dir:
#        nome_arquivo = os.path.basename(caminho_antigo_arquivo)
#        caminho_final_arquivo = tmp + '\\' + nome_arquivo
#        shutil.move(caminho_antigo_arquivo, caminho_final_arquivo)
#        if nome_arquivo == '0001__capa_dwg.dwg':
#            arquivo_folha1 = tmp + '\\' + titulo_pagina + '-F1.dwg'
#            shutil.move(caminho_final_arquivo, arquivo_folha1)

#def funcao_add_a1_trata_arquivos_temporarios(lista_temporarios_completa):
    # TRATA OS ARQUIVOS TEMPORARIOS

    #lista_temporarios_completa = []
#    lista_enderecos = list(set([os.path.dirname(caminho) for caminho in lista_temporarios_completa]))
#    for endereco in lista_enderecos:
#        if os.path.exists(endereco) and (endereco.startswith('C:\\A1FER\\htdocs\\Temp\\') or endereco.startswith('C:\\A1FER\\htdocs\\TIPICOS_SUPORTE_BANDEJA')):
#            try:
#                shutil.rmtree(endereco)
#            except:
#                continue

#def funcao_add_a1_entrada_transferencia_cadcontrol(entrada_candcontrol):
#    global global_cadcontrol
#    global_cadcontrol = entrada_candcontrol


#def funcao_add_a1_saida_transferencia_cadcontrol():
#    global global_cadcontrol
#    return global_cadcontrol


def funcao_nome_codigo():
    acad = CadControl().win32
    for filename in os.listdir('U:\operacao CAD'):
        if filename.lower().endswith('.dwg'):
            file_path = os.path.join('U:\operacao CAD', filename)

            acad.Documents.Open(file_path)
            sleep(2)
            file_without_extension = os.path.splitext(filename)[0]
            funcao_aux_inserir_dados_autocad(acad, {'Titulo_tipico': {'CODIGO': file_without_extension}})
            acad.ActiveDocument.Save()
            sleep(0.3)
            acad.ActiveDocument.Close()
            sleep(0.3)
