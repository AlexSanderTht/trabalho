from .models import *
import pandas as pd
from time import sleep
import win32com.client
import pythoncom
import os
import pythoncom
import shutil
from eletrica.tipicos import CadControl, copy_block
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
indice_lista = []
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



                    #---------------------------------------------#

#------------------------------------------------------------------------------------------#
                    #-----         FUNÇÕES AUXILIARES        -----#
#------------------------------------------------------------------------------------------#

                    #---------------------------------------------#


def funcao_aux_buscar_nome_tipico(diretorio):
    # -------- ferramenta que verifica qual nome do caderno tipico -------#

    arquivos = os.listdir(diretorio)
    for arquivo in arquivos:
        if arquivo.endswith('-F1.dwg'):
            nome_base=arquivo[:-7]
    return nome_base



def funcao_aux_selecionar_e_deletar(acad_obj, pt1, pt2):
    # -------- ferramenta que limpa folha de caderno tipico -------#

    try:
        comando_selecao = f"_ERASE\nSELECT\nCROSSING\n{pt1[0]},{pt1[1]}\n{pt2[0]},{pt2[1]}\n\n"
        acad_obj.ActiveDocument.SendCommand(comando_selecao)
        return True
    except Exception as e:
        print(f"Erro ao selecionar e deletar objetos: {e}")
        return False



def funcao_aux_passar_titulo_indice(acad_obj, tipo_indice):
    # -------- ferramenta que insere dados de cabeçalho no índice -------#

    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference":
            HasAttributes=obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Formato':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'DESCRICAO':
                            attrib.TextString=tipo_indice
                            sleep(0.5)
                        if attrib.TagString == 'REVISAO':
                            attrib.TextString='0'
                            sleep(0.5)
                        if attrib.TagString == 'TIPICO':
                            attrib.TextString='-'
                            sleep(0.5)
                        if attrib.TagString == 'QUANT':
                            attrib.TextString='-'
                            sleep(0.5)


def funcao_aux_passar_dados_indice(acad_obj,tipico):
    # -------- ferramenta que passa dados no bloco, de cada página para a folha do indice -------#

    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Componente_Indice':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'NUM_FOLHA' and attrib.TextString=='FOLHA':
                            attrib.TextString=tipico['FOLHA']
                            sleep(0.5)
                        if attrib.TagString == 'TIPICO' and attrib.TextString=='TIPICO':
                            attrib.TextString=tipico['TIPICO']
                            sleep(0.5)
                        if attrib.TagString == 'REVISAO' and attrib.TextString=='REVISAO':
                            attrib.TextString=tipico['REVISAO']
                            sleep(0.5)
                        if attrib.TagString == 'DESCRICAO' and attrib.TextString=='DESCRICAO':
                            attrib.TextString=tipico['DESCRICAO']
                            sleep(0.5)


def funcao_aux_extrair_dados_cabecalho(acad_obj):
    # -------- ferramenta que extrai dados de cabeçalho -------#

    indice_tipico = {}
    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Titulo_tipico' or obj.Name == 'Formato':
                    for attrib in obj.GetAttributes():
                        aoba = attrib.TagString
                        if attrib.TagString == 'FOLHA':
                            indice_tipico['NUM_FOLHA'] = attrib.TextString
                            sleep(0.5)
                        if attrib.TagString == 'TIPICO':
                            indice_tipico['TIPICO'] = attrib.TextString
                            sleep(0.5)
                        if attrib.TagString == 'DESCRICAO':
                            indice_tipico['DESCRICAO'] = attrib.TextString
                            sleep(0.5)
                        if attrib.TagString == 'REVISAO':
                            indice_tipico['REVISAO'] = attrib.TextString
                            sleep(0.5)
    return indice_tipico







def funcao_aux_copy_block2(acad_obj, file_bloco, x, y):
    # -------- ferramenta que da um "copyspecial" no bloco -------#

    file_path_bloco = endereco_blocos + '\\' + file_bloco + '.dwg'
    doc = acad_obj.Documents.Open(file_path_bloco)
    acad_obj.ActiveDocument.SendCommand('_ai_selall\n')
    sleep(0.5)
    command = f'_copybase\n{x},{y}\n'
    acad_obj.ActiveDocument.SendCommand(command)
    sleep(0.5)
    acad_obj.ActiveDocument.SendCommand(f'{x},{y}\n')
    acad_obj.ActiveDocument.Close()


def funcao_aux_paste_block(acad_obj, x, y):
    # -------- ferramenta que faz colagem especial do bloco -------#

    command = f'_pasteclip\n{x},{y}\n'
    acad_obj.ActiveDocument.SendCommand(command)
    sleep(0.5)


def funcao_aux_carrega_tabela():
    # -------- ferramenta que lê arquivo excel -------#

    df = pd.read_excel(endereco_relatorioPDMS)
    return df


def funcao_aux_passar_dados_materiais(acad_obj, material):
    # -------- ferramenta para inserir dados em bloco de material -------#


    #model_space = acad_obj.win32.ActiveDocument.ModelSpace
    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'MAT_A1' or obj.Name =='Componente':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'ITEM' and attrib.TextString=='ITEM':
                            attrib.TextString=material['ITEM']
                            #sleep(0.3)
                        if attrib.TagString == 'CODA1' and attrib.TextString=='CODA1':
                            attrib.TextString=material['CODA1']
                            #sleep(0.3)
                        if attrib.TagString == 'DESCRICAO' and attrib.TextString=='DESCRICAO':
                            attrib.TextString=material['DESCRICAO']
                            #sleep(0.3)
                        if attrib.TagString == 'QUANT' and attrib.TextString=='QUANT':
                            attrib.TextString=material['QUANT']
                            #sleep(0.3)
                        if attrib.TagString == 'UNID' and attrib.TextString=='UNID':
                            attrib.TextString=material['UNID']
                            #sleep(0.3)
    pass


def funcao_aux_passar_dados_pagina(acad_obj, pagina):
    # -------- ferramenta para inserir página 2 no cabeçalho -------#

    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Titulo_tipico' or obj.Name == 'Formato':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'FOLHA':
                            attrib.TextString = pagina


def funcao_aux_passar_dados_cabecalho_tipico(acad_obj, cabecalho):
    # -------- ferramenta para inserir página 2 no cabeçalho -------#

    model_space = acad_obj.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Titulo_tipico' or obj.Name == 'Formato':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString in ['FOLHA', 'REVISAO', 'DATA', 'NUMDOC', 'NÚMERO_CLIENTE', 'TÍPICO', 'CLIENTE', 'PROJETO']:
                            attrib.TextString = cabecalho[attrib.TagString]


def funcao_aux_consultar_tabela(tipico_suporte):
    # -------- ferramenta para inserir dados em bloco de material -------#

    try:
        queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=tipico_suporte[:4], tb_gt_tem_tipico__endswith=tipico_suporte[-2:]).first()
        tipico_chumbador = queryset.tb_gt_tem_chumbs
        quantidade_chumbador = queryset.tb_gt_tem_quant_chumbs
        return {
            'tipico_chumbador': tipico_chumbador,
            'quantidade_chumbador': quantidade_chumbador
        }
    except (AttributeError, Exception) as e:
        print("Erro ao consultar a tabela:", e)
        return None


def funcao_aux_passar_dados_materiais2(acad_obj, material):
    # -------- ferramenta para inserir dados em bloco de material -------#

    model_space = acad_obj.ActiveDocument.ModelSpace
    try:
        for entity in model_space:
            if entity.EntityName == "AcDbBlockReference":
                HasAttributes = entity.HasAttributes
                if HasAttributes:
                    for attrib in entity.GetAttributes():
                        if attrib.TagString == 'ITEM':
                            attrib.TextString = material['ITEM']
                            sleep(0.5)
                        if attrib.TagString == 'CODA1':
                            attrib.TextString = material['CODA1']
                            sleep(0.5)
                        if attrib.TagString == 'DESCRICAO':
                            attrib.TextString = material['DESCRICAO']
                            sleep(0.5)
                        if attrib.TagString == 'QUANT':
                            attrib.TextString = material['QUANT']
                            sleep(0.5)
                        if attrib.TagString == 'UNID':
                            attrib.TextString = material['UNID']
                            sleep(0.5)
    except Exception as e:
        print(f"Erro: {e}")


def funcao_aux_limpar_folha(acad_obj):
    # -------- ferramenta que pega uma pagina aleatoria do projeto e limpa as informações dela -------#

    arquivos = os.listdir(endereco_caderno)
    for arquivo in arquivos:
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
    sleep(0.5)


def funcao_aux_passar_dados_gates(model_space, topic):
    # INSERE DADOS DA TABELA DE GATES NOS TÍPICOS DE SUPORTE

    for obj in model_space:
        if obj.EntityName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'CELULA':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'GATE':
                            attrib.TextString = topic['GATE']
                            #sleep(0.2)
                        if attrib.TagString == 'L1':
                            attrib.TextString = topic['L1']
                            #sleep(0.2)
                        if attrib.TagString == 'H1':
                            attrib.TextString = topic['GATE']
                            #sleep(0.2)
                        if attrib.TagString == 'D':
                            attrib.TextString = topic['D']
                            #sleep(0.2)
                        if attrib.TagString == 'L2':
                            attrib.TextString = topic['L2']
                            #sleep(0.2)
                        if attrib.TagString == 'H2':
                            attrib.TextString = topic['H2']
                            #sleep(0.2)
                        if attrib.TagString == 'QTDE':
                            attrib.TextString = topic['QTDE']
                            #sleep(0.2)


def funcao_aux_deletar_arquivos_bak(pasta):
    #-------- ferramenta para deletar arquivos .bak-------#

    arquivos = os.listdir(pasta)
    for arquivo in arquivos:
        if arquivo.endswith('.bak'):
            caminho_arquivo = os.path.join(pasta, arquivo)
            os.remove(caminho_arquivo)



def funcao_aux_print():
    print('fdsfsdfsda')

#--------------------------------------------------------------------------------#
#--------------------------------------------------------------------------------#






                            ##################################

###########################################################################################
                      #####         FUNÇÕES PRINCIPAIS        #####
###########################################################################################

                            ##################################



def funcao_add_a1_inserir_materiais(acad_obj ,y ,dict_material):
    # COLA OS BLOCOS DE MATERIAL NOS TÍPICOS, NO MOMENTO DE GERAÇÃO (TALAS, SUPORTES, CHUMBADORES, BAND/ELETR)

    modelspace = acad_obj.ActiveDocument.ModelSpace
    try:
        block_path='C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\Componente.dwg'
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, y, 0.0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        if block_ref.HasAttributes:
            for attrib in block_ref.GetAttributes():
                #if attrib.TagString in ['ITEM', 'CODA1', 'DESCRICAO', 'UNID', 'QUANT']:
                attrib.TextString = dict_material[attrib.TagString]

    except Exception as e:
        print(e)
        acad_obj.Documents.Open(copy_block('C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\LINHA TÍPICO.dwg', 'LINHA TÍPICO' + '.dwg'))
        sleep(1)
        funcao_aux_passar_dados_materiais2(acad_obj, dict_material)
        sleep(1)
        acad_obj.ActiveDocument.SendCommand('_ai_selall\n')
        sleep(0.5)
        command = f'_copybase\n{180},{-0.0004}\n'
        acad_obj.ActiveDocument.SendCommand(command)
        sleep(0.5)
        acad_obj.ActiveDocument.Close()
        sleep(1)
        command = f'_pasteclip\n{205},{y}\n'
        acad_obj.ActiveDocument.SendCommand(command)
        sleep(0.5)
    y = y + 3.5
    return y


def funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj):
    # NO MOMENTO QUE ESTÁ RODANDO TODOS OS FILES PARA COLOCAR DATA, APROVEITA PARA PEGAR OS DADOS NECESSÁRIOS
    # PARA O ÍNDICE

    dados = funcao_aux_extrair_dados_cabecalho(acad_obj)
    indice_lista.append(dados)
    return indice_lista


def funcao_add_a1_gerar_indice(acad_obj):
    # GERA FOLHA 2 DO DOCUMENTO, O ÍNDICE

    global indice_lista
    nome_base = funcao_aux_buscar_nome_tipico(endereco_caderno)
    indice_lista = [dicionario for dicionario in indice_lista if dicionario]
    indice_lista = sorted(indice_lista, key=lambda x: int(x['NUM_FOLHA']))
    funcao_aux_limpar_folha(acad_obj)
    # inserir cabeçalho do indice complementar
    modelspace = acad_obj.ActiveDocument.ModelSpace
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\CABEÇALHO - INDICE.dwg'
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, 262, 0.0))
    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
    # inserir linhas do indice complementar
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\LINHA - INDICE.dwg'
    y = 255
    for linha in indice_lista:
        # modelspace = acad_obj.ActiveDocument.ModelSpace
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, y, 0.0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        for attrib in block_ref.GetAttributes():
            if attrib.TagString in ['NUM_FOLHA', 'TIPICO', 'DESCRICAO', 'REVISAO']:
                attrib.TextString = linha[attrib.TagString]
        y = y - 3.5
    funcao_aux_passar_titulo_indice(acad_obj, 'INDICE')
    sleep(0.5)
    endereco_indice = endereco_caderno + '\\' + nome_base + '-F2.dwg'
    funcao_aux_passar_dados_pagina(acad_obj, 2)
    sleep(0.5)
    acad_obj.ActiveDocument.SaveAs(endereco_indice)
    acad_obj.ActiveDocument.Close()
    funcao_aux_deletar_arquivos_bak(endereco_caderno)


def funcao_add_a1_consulta_relatorioPDMS():
    # ABRE EXCEL, EXTRAI INFORMAÇÕES SOBRE OS CHUMBADORES NECESSÁRIOS E SEUS RESPECTIVOS QUANTITATIVOS TOTAIS #

    df = funcao_aux_carrega_tabela()
    df_filtrado = df[df.iloc[:, 5] != '-'].copy()
    for indice, linha in df_filtrado.iterrows():
        resultado_consulta = funcao_aux_consultar_tabela(linha['TÍPICO'])
        tipico_chumbador = resultado_consulta['tipico_chumbador']
        quantidade_chumbador = resultado_consulta['quantidade_chumbador']
        df_filtrado.loc[indice, 'Tipico chumbadores'] = tipico_chumbador
        df_filtrado.loc[indice, 'Multiplicação'] = int(linha['QTD TOTAL']) * int(quantidade_chumbador)
    soma_por_grupo = df_filtrado.groupby('Tipico chumbadores')['Multiplicação'].sum()
    return soma_por_grupo


def funcao_add_a1_passar_dados_chumbador(model_space, quantidade):
    # INSERIR QUANTITATIVO TOTAL NO TIPICO DO CHUMBADOR

    for obj in model_space:
        if obj.EntityName == "AcDbBlockReference":
            HasAttributes = obj.HasAttributes
            if HasAttributes:
                if obj.Name == 'Formato':
                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'QUANT':
                            attrib.TextString = quantidade
                            sleep(0.5)


def funcao_add_a1_inserir_tabela_gates(topic, acad_obj, x, y, file):
    # FUNCAO QUE INSERE AS INFORMAÇÕES DE GATE DAS TABELAS DOS TÍPICOS DE SUPORTE

    modelspace = acad_obj.ActiveDocument.ModelSpace
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\CELULA.dwg'
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (x, y, 0.0))
    try:
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
    except Exception as e:
        print(e)
    if block_ref.HasAttributes:
        for attrib in block_ref.GetAttributes():
            #if attrib.TagString in ['GATE', 'L1', 'H1', 'D', 'L2', 'H2', 'QTDE']:
            attrib.TextString = topic[attrib.TagString]


def funcao_add_a1_inserir_titulo(acad_obj, os_projeto, endereco_tipico):
    #FUNÇÃO QUE INSERE DADOS DE CABECALHO NAS FOLHAS DOS DETALHES TIPICOS
    #['FOLHA', 'REVISAO', 'DATA', 'NUMDOC', 'NUMERO_CLIENTE', 'TÍPICO', 'CLIENTE', 'PROJETO']


    try:
        tipo_tipico = TbTipoDocDetalhesTipicos.objects.get(tb_td_dt_nome='SUPORTES E BANDEJAS').pk
        os_tipico = TbOsProjeto.objects.filter(tb_os_p_num=os_projeto).first()
        dados_cabecalho = TbDocumentosDetalhesTipicos.objects.filter(tb_doc_dt_id_os=os_tipico.pk, tb_doc_dt_id_tipo_doc=tipo_tipico).first()
        cabecalho = {}
        if dados_cabecalho:
            cabecalho['CLIENTE'] = os_tipico.tb_os_p_cliente
            cabecalho['PROJETO'] = os_tipico.tb_os_p_projeto
            cabecalho['TÍPICO'] = dados_cabecalho.tb_doc_dt_desc_doc
            cabecalho['NUMDOC'] = dados_cabecalho.tb_doc_dt_num_doc
            cabecalho['NÚMERO_CLIENTE'] = dados_cabecalho.tb_doc_dt_num_cliente
            cabecalho['REVISAO'] = dados_cabecalho.tb_doc_dt_rev_a1
            data_extraida = dados_cabecalho.tb_doc_dt_data
            cabecalho['DATA'] = data_extraida.strftime('%d/%m/%y')
            global folha_cabecalho
            folha_cabecalho = folha_cabecalho+1
            folha=folha_cabecalho
            cabecalho['FOLHA'] = folha
            funcao_aux_passar_dados_cabecalho_tipico(acad_obj, cabecalho)
        global indice_lista
        indice_lista = funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)
        nome_arquivo = str(cabecalho['NUMDOC']) + '-F' + str(cabecalho['FOLHA'])
        endereco_tipico = os.path.dirname(endereco_tipico)
        endereco_tipico = endereco_tipico + '\\' + nome_arquivo + '.dwg'
        return endereco_tipico
    except Exception as e:
        print(e)
        return None


def funcao_add_a1_copiar_arquivos_para_endereco(list_dir, tmp, ObjDoc):
    titulo_pagina = ObjDoc.tb_doc_dt_num_doc
    for caminho_antigo_arquivo in list_dir:
        nome_arquivo = os.path.basename(caminho_antigo_arquivo)
        caminho_final_arquivo = tmp + '\\' + nome_arquivo
        shutil.move(caminho_antigo_arquivo, caminho_final_arquivo)
        if nome_arquivo == '0001__capa_dwg.dwg':
            arquivo_folha1 = tmp + '\\' + titulo_pagina + '-F1.dwg'
            shutil.move(caminho_final_arquivo, arquivo_folha1)


def funcao_add_a1_dicionario_indice_complementar():
    # CRIA DICIONARIO QUE INFORMA RELAÇÃO DE TÍPICOS DE SUPORTE PARA TIPICOS DE FIXAÇÃO

    global dicionario_relatorioPDMS
    indice_complementar=[]
    for linha in dicionario_relatorioPDMS:
        dicionario_indice_complementar={}
        tipico_suporte = str(linha['TIPO']) + '-' + str(linha['TIPICO'])
        meio_tipico = str(linha['TIPICO'])
        queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=meio_tipico[:4], tb_gt_tem_tipico__endswith=meio_tipico[-2:]).first()
        try:
            tipico_chumbador = queryset.tb_gt_tem_chumbs
        except:
            tipico_chumbador = 'N/A'
        if (tipico_chumbador == '' or tipico_chumbador == None):
            tipico_chumbador = 'N/A'
        else:
            tipico_chumbador = str(tipico_chumbador)[:-4]
        dicionario_indice_complementar['SUPORTE']=tipico_suporte
        dicionario_indice_complementar['CHUMBADOR']=tipico_chumbador
        if int(tipico_suporte[8]) != 0 and (tipico_suporte[11]=='L' or tipico_suporte[11]=='U' or tipico_suporte[11]=='I'):
            dicionario_indice_complementar['FIX_LEITO'] = 'FO-EP35L01'
        if int(tipico_suporte[9]) != 0 and (tipico_suporte[11] == 'L' or tipico_suporte[11] == 'U' or tipico_suporte[11] == 'I'):
            dicionario_indice_complementar['FIX_ELETROCALHA'] = 'FO-EP12C01'
        if int(tipico_suporte[8]) != 0 and (tipico_suporte[11] == 'P' or tipico_suporte[11] == 'D'):
            dicionario_indice_complementar['FIX_LEITO'] = 'FO-PP35L01'
        if int(tipico_suporte[9]) != 0 and (tipico_suporte[11] == 'P' or tipico_suporte[11] == 'D'):
            dicionario_indice_complementar['FIX_ELETROCALHA'] = 'FO-EP12C01'
        if int(tipico_suporte[8]) == 0:
            dicionario_indice_complementar['FIX_LEITO'] = 'N/A'
        if int(tipico_suporte[9]) == 0:
            dicionario_indice_complementar['FIX_ELETROCALHA'] = 'N/A'
        indice_complementar.append(dicionario_indice_complementar)
    return indice_complementar


def funcao_add_a1_gerar_folha_indice_complementar(acad_obj, dicionario_indice_complementar):
    # GERA FOLHA DO INDICE COMPLEMENTAR

    funcao_aux_limpar_folha(acad_obj)
    # inserir cabeçalho do indice complementar
    modelspace = acad_obj.ActiveDocument.ModelSpace
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\CABECALHO - INDICE_COMPLEMENTAR.dwg'
    insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, 262.0345, 0.0))
    block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)

    # inserir linhas do indice complementar
    block_path = 'C:\\A1FER\\htdocs\\GERENCIAR_TIPICOS\\BLOCKS\\GERAL\\PRE-SETADOS\\LINHA - INDICE_COMPLEMENTAR.dwg'
    y = 250.5
    for linha in dicionario_indice_complementar:
        #modelspace = acad_obj.ActiveDocument.ModelSpace
        insertion_point = win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, (25, y, 0.0))
        block_ref = modelspace.InsertBlock(insertion_point, block_path, 1.0, 1.0, 1.0, 0.0)
        sleep(0.5)
        for attrib in block_ref.GetAttributes():
            if attrib.TagString in ['SUPORTE', 'CHUMBADOR', 'FIX_LEITO', 'FIX_ELETROCALHA']:
                attrib.TextString = linha[attrib.TagString]
        y = y - 3.5

    funcao_aux_passar_titulo_indice(acad_obj, 'INDICE COMPLEMENTAR')
    funcao_aux_passar_dados_pagina(acad_obj, 3)
    sleep(0.5)
    # Pegar dados para indice da folha 2
    global indice_lista
    funcao_add_a1_armazenar_dados_indice(indice_lista, acad_obj)
    sleep(0.5)
    # ------------------------------- #
    nome_base = funcao_aux_buscar_nome_tipico(endereco_caderno)
    caminho_indice_complementar = endereco_caderno + '\\' + nome_base + '-F3.dwg'
    acad_obj.ActiveDocument.SaveAs(caminho_indice_complementar)
    acad_obj.ActiveDocument.Close()


def funcao_add_a1_entrada_transferencia_cadcontrol(entrada_candcontrol):
    global global_cadcontrol
    global_cadcontrol = entrada_candcontrol


def funcao_add_a1_saida_transferencia_cadcontrol():
    global global_cadcontrol
    return global_cadcontrol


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