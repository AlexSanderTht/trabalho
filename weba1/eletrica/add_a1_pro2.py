from django.shortcuts import render
from django.shortcuts import get_object_or_404, redirect
from .models import TbGtTemplates
import pandas as pd
from time import sleep
from django.views import View
import win32com.client
import pythoncom
import os

#############CONFIGURAÇÕES#########################

# --------CAD (APENAS TESTADO 2008) ---------------
ver_cad_2012 = 'AutoCAD.Application.18'
ver_cad_2008 = 'AutoCAD.Application.17.1'
ver_cad_2023 = 'AutoCAD.Application.24'

# -------------------------------------------------


# -----------ENDEREÇO DE ARQUIVOS CAD ------------
endereco_blocos = 'U:\GERAR TIPICOS\GERENCIAR TIPICOS\BLOCOS'  ##ENDEREÇO A ADAPTAR, CONFORME MÉTODO UTILIZADO PELO A1PRO PARA ARMAZENAR BLOCOS CADASTRADOS EM "GERENCIAR TÍPICOS"  ### tarja CANCELADO, linha MATERIAIS, LOGO, .. U:/cad test
endereco_chumbadores = 'U:\GERAR TIPICOS\GERENCIAR TIPICOS\CHUMBADORES'  ##ENDEREÇO A ADAPTAR, CONFORME MÉTODO UTILIZADO PELO A1PRO PARA ARMAZENAR TEMPLATES DE CHUMBADORES EM "GERENCIAR TÍPICOS"   U:/FWS/DT-CHUMBADORES
endereco_caderno = 'U:\GERAR TIPICOS\CADERNO'  ##ENDEREÇO A ADAPTAR, CONFORME MÉTODO UTILIZADO PELO A1PRO PARA ARMEZENAR CADERNO DE TÍPICO QUE ESTÁ SENDO GERADO   U:/cad test/Nova pasta
# ------------------------------------------------


####################################################


import pdb


class tabela_dados(View):
    template_name = 'add_a1pro.html'

    def get(self, request):
        return render(request, self.template_name)


def initialize_autocad():
    try:
        win = win32com.client.dynamic.Dispatch(ver_cad_2023, pythoncom.CoInitialize())
        sleep(1)
        win.Visible = True
        sleep(1)
        endereco = endereco_blocos + '\\' + 'TEMPLATE TÍPICO.dwg'
        # pdb.set_trace()
        modelspace = open_modelspace(win, endereco)
        sleep(3)
        # close_autocad(win)
        # pdb.set_trace()

        return win, modelspace
    except Exception as e:
        print(f"Erro ao inicializar o AutoCAD: {e}")
        return None, None


def open_modelspace(win, file_path):
    try:
        doc = win.Documents.Open(file_path)
        return doc.ModelSpace
    except Exception as e:
        print(f"Erro ao abrir o arquivo DWG: {e}")
        return None


def close_autocad_document(win):
    try:
        if win.ActiveDocument is not None:
            win.ActiveDocument.Close()
            sleep(2)
    except Exception as e:
        print(f"Erro ao fechar o documento do AutoCAD: {e}")


def save_current_document(win):
    try:
        if win.ActiveDocument is not None:
            win.ActiveDocument.save()
            sleep(2)
    except Exception as e:
        print(f"Erro ao salvar o documento do AutoCAD: {e}")


def selecionar_e_deletar(win, pt1, pt2):
    try:
        doc = win.ActiveDocument

        comando_selecao = f"_ERASE\nSELECT\nCROSSING\n{pt1[0]},{pt1[1]}\n{pt2[0]},{pt2[1]}\n\n"

        doc.SendCommand(comando_selecao)

        return True
    except Exception as e:
        print(f"Erro ao selecionar e deletar objetos: {e}")
        return False


def selecionar_e_copiar(win, pt1, pt2):
    try:
        doc = win.ActiveDocument

        comando_selecao = f"_copybase\n{25},{269.5}\nSELECT\nCROSSING\n{pt1[0]},{pt1[1]}\n{pt2[0]},{pt2[1]}\n\n"

        doc.SendCommand(comando_selecao)

        return True
    except Exception as e:
        print(f"Erro ao selecionar e deletar objetos: {e}")
        return False


class gerar_indice(View):
    def get(self, request):

        win, modelspace = initialize_autocad()

        indice_lista = []
        arquivos = os.listdir(endereco_caderno)
        for arquivo in arquivos:
            if arquivo.endswith('.dwg'):
                caminho_arquivo = os.path.join(endereco_caderno, arquivo)
                open_modelspace(win, caminho_arquivo)
                dados = extrair_dados(win)

                close_autocad_document(win)
                indice_lista.append(dados)

        indice_lista = sorted(indice_lista, key=lambda x: x['FOLHA'])
        tamanho_indice_lista = len(indice_lista)
        print(tamanho_indice_lista)
        print(indice_lista)
        file_path = 'U:/cad test/detalhes a1pro/4011-0001-0001-F2'
        open_modelspace(win, file_path)

        pt1 = (196.2439, 255.8258)
        pt2 = (29.9612, 11.904)

        selecionar_e_deletar(win, pt1, pt2)

        copy_block(win, 'LINHA ÍNDICE_BLOCO - CABEÇALHO', 0, 0)
        paste_block(win, 25, 262)

        copy_block(win, 'LINHA ÍNDICE_BLOCO', 0, 3.5)
        y = 255
        for tipico in indice_lista:
            paste_block(win, 25, y)
            passar_dados_indice(win, tipico)
            y = y - 3.5
            # pdb.set_trace()
        passar_titulo_indice(win)
        doc = win.ActiveDocument
        endereco_indice = endereco_caderno + '/INDICE.dwg'
        print(endereco_indice)
        doc.SaveAs(endereco_indice)

        close_autocad_document(doc)

        return redirect('tabela_dados')


def passar_titulo_indice(win):
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'DESCRICAO':
                    attrib.TextString = 'ÍNDICE'
                if attrib.TagString == 'REVISAO':
                    attrib.TextString = '0'
                if attrib.TagString == 'TIPICO':
                    attrib.TextString = '-'
                if attrib.TagString == 'QUANT':
                    attrib.TextString = '-'


def passar_dados_indice(win, tipico):
    sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Componente_Indice':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'NUM_FOLHA' and attrib.TextString == 'FOLHA':
                    attrib.TextString = tipico['FOLHA']
                if attrib.TagString == 'TIPICO' and attrib.TextString == 'TIPICO':
                    attrib.TextString = tipico['TIPICO']
                if attrib.TagString == 'REVISAO' and attrib.TextString == 'REVISAO':
                    attrib.TextString = tipico['REVISAO']
                if attrib.TagString == 'DESCRICAO' and attrib.TextString == 'DESCRICAO':
                    attrib.TextString = tipico['DESCRICAO']


def extrair_dados(win):
    indice_tipico = {}
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):

            for attrib in obj.GetAttributes():
                # pdb.set_trace()
                if attrib.TagString == 'FOLHA':
                    folha_corrigida = int(attrib.TextString) + 1
                    attrib.TextString = folha_corrigida
                    indice_tipico['FOLHA'] = folha_corrigida
                if attrib.TagString == 'TIPICO':
                    indice_tipico['TIPICO'] = attrib.TextString
                if attrib.TagString == 'DESCRICAO':
                    indice_tipico['DESCRICAO'] = attrib.TextString
                if attrib.TagString == 'REVISAO':
                    indice_tipico['REVISAO'] = attrib.TextString

    print(indice_tipico)
    return indice_tipico


class gerarTipico(View):
    def get(self, request, df=None):
        if df is not None:
            somas = {}
            for index, row in df.iterrows():

                if row.iloc[11] not in ['-', '.+']:

                    chave = row.iloc[0] + '-' + row.iloc[1]

                    if chave in somas:
                        somas[chave] += int(row.iloc[11])
                    else:
                        somas[chave] = int(row.iloc[11])
            serie = pd.Series(somas)
            print(serie)

        diretorio = endereco_caderno
        arquivos = os.listdir(diretorio)

        win, modelspace = initialize_autocad()
        for arquivo in arquivos:
            # Verifica se é um arquivo DWG
            if arquivo.endswith('.dwg'):
                # Constrói o caminho completo para o arquivo
                caminho_arquivo = os.path.join(diretorio, arquivo)

                # Processa o arquivo DWG
                gerar_tipico(caminho_arquivo, serie, win, modelspace)
        return redirect('tabela_dados')

    def post(self, request):
        df = carrega_tabela(request)
        return self.get(request, df=df)


def gerar_tipico(caminho_arquivo, series, win, modelspace):
    # Inicializando o AutoCAD 2008

    if win is not None and modelspace is not None:
        try:
            correspondencia_encontrada = False
            # Abrindo o arquivo "TAG.dwg" no AutoCAD
            file_path = caminho_arquivo
            open_modelspace(win, file_path)
            # Aqui você pode continuar com suas operações, como inserção de blocos, edição de desenhos, etc.
            for nome_tipico, quantidade_tipico in series.items():

                print(quantidade_tipico)
                print(nome_tipico)
                # find_and_set_attribute(win, 'Formato', 'TIPICO', nome_tipico, quantidade_tipico)
                if find_and_set_attribute(win, 'Formato', 'TIPICO', nome_tipico, quantidade_tipico):
                    correspondencia_encontrada = True
            if not correspondencia_encontrada:
                sleep(1)
                copy_and_paste_block(win, modelspace, 47, 57)
                zera_qte_tipico(win)
            save_current_document(win)
            close_autocad_document(win)
        except Exception as e:
            print(f"Erro ao gerar típico: {e}")
        finally:
            # Fechando o AutoCAD
            # close_autocad(win)
            print('opaa')
    else:
        print("Falha ao inicializar o AutoCAD 2008.")


def find_and_set_attribute(win, block_name, attribute_name, nome_tipico, quantidade_tipico):
    # Acesse o ModelSpace
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace

    # Itere pelos objetos no ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == block_name:

            for attrib in obj.GetAttributes():
                if attrib.TagString == 'TIPICO' and attrib.TextString == nome_tipico:

                    for attrib in obj.GetAttributes():
                        if attrib.TagString == 'QUANT' and attrib.TextString != quantidade_tipico:
                            attrib.TextString = quantidade_tipico
                            for attrib in obj.GetAttributes():
                                if attrib.TagString == 'REVISAO':
                                    revisao = attrib.TextString
                                    revisao = int(revisao)
                                    revisao += 1
                                    attrib.TextString = str(revisao)
                            print('ooooo')
                            # break
                    return True


def zera_qte_tipico(win):
    sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
            for attrib in obj.GetAttributes():
                # pdb.set_trace()
                if attrib.TagString == 'QUANT':
                    attrib.TextString = '0'


def copy_and_paste_block(win, modelspace, x, y):
    # Abra o arquivo DWG que contém o bloco a ser copiado
    file_path_bloco = endereco_blocos + '/' + 'CANCELADO.dwg'
    # file_path_bloco = 'U:/cad test/CANCELADO.dwg'
    bloco = open_modelspace(win, file_path_bloco)
    sleep(0.3)
    if bloco.Count == 0:
        print("O espaço de modelo está vazio. Não há objetos para selecionar.")
    sleep(0.3)
    doc = win.ActiveDocument
    doc.SendCommand('_ai_selall\n')
    sleep(0.3)
    command = f'_copybase\n{30},{0}\n'
    doc.SendCommand(command)
    sleep(0.3)
    doc.SendCommand(f'{30},{0}\n')
    close_autocad_document(doc)
    doc = win.ActiveDocument
    x = 37
    y = 57
    command = f'_pasteclip\n{47},{57}\n'
    doc.SendCommand(command)
    save_current_document(doc)


def copy_block(win, file_bloco, x, y):
    file_path_bloco = endereco_blocos + '/' + file_bloco + '.dwg'
    open_modelspace(win, file_path_bloco)
    sleep(0.3)
    doc = win.ActiveDocument
    sleep(0.3)
    doc.SendCommand('_ai_selall\n')
    sleep(0.3)
    command = f'_copybase\n{x},{y}\n'
    sleep(0.3)
    doc.SendCommand(command)
    sleep(0.3)
    doc.SendCommand(f'{x},{y}\n')
    sleep(0.3)
    win32com.client.Dispatch(ver_cad_2012, pythoncom.CoInitialize()).ActiveDocument.Close()


def paste_block(win, x, y):
    doc = win.ActiveDocument

    command = f'_pasteclip\n{x},{y}\n'
    doc.SendCommand(command)
    sleep(0.3)
    pass


def carrega_tabela(request):
    # pdb.set_trace()
    uploaded_file = request.FILES['arquivo']

    with open('U:/excel test/arquivo.xlsx', 'wb+') as destination:
        for chunk in uploaded_file.chunks():
            destination.write(chunk)
        df = pd.read_excel('U:/excel test/arquivo.xlsx')

    # Imprimir o DataFrame no terminal
    print(df)

    return df


def extrair_dados_materiais(win):
    lista = []
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'LINHA_NW':
            conj = {}
            for attrib in obj.GetAttributes():
                # pdb.set_trace()
                if attrib.TagString == 'ITEM':
                    conj['ITEM'] = int(attrib.TextString)
                if attrib.TagString == 'CODA1':
                    conj['CODA1'] = attrib.TextString
                if attrib.TagString == 'DESCRICAO':
                    conj['DESCRICAO'] = attrib.TextString
                if attrib.TagString == 'QUANT':
                    conj['QUANT'] = attrib.TextString
                if attrib.TagString == 'UNID':
                    conj['UNID'] = attrib.TextString

            lista.append(conj)

    print(lista)
    return lista


def deleta_blocos(win, bloco):
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.EntityName == "AcDbBlockReference" and obj.Name == bloco:
            obj.Delete()


class materiais_tipicos(View):
    def get(self, request):
        # pdb.set_trace()
        win, modelspace = initialize_autocad()
        diretorio = endereco_caderno
        arquivos = os.listdir(diretorio)
        for arquivo in arquivos:
            if arquivo.endswith('.dwg'):
                caminho_arquivo = os.path.join(diretorio, arquivo)
                open_modelspace(win, caminho_arquivo)
                trata_materiais_tipicos(win)
                sleep(0.3)
                # doc=win.ActiveDocument
                save_current_document(win)
                win32com.client.Dispatch(ver_cad_2012, pythoncom.CoInitialize()).ActiveDocument.Close()

        return redirect('tabela_dados')


def trata_materiais_tipicos(win):
    materiais = extrair_dados_materiais(win)
    deleta_blocos(win, 'LINHA_NW')
    copy_block(win, 'LINHA TÍPICO', 180, -0.0004)
    y = 14
    for material in materiais:
        print(material)
        paste_block(win, 205, y)
        passar_dados_materiais(win, material)
        y = y + 3.5


def passar_dados_materiais(win, material):
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'LINHA_NW':
            for attrib in obj.GetAttributes():
                if attrib.TagString == 'ITEM' and attrib.TextString == 'ITEM':
                    attrib.TextString = material['ITEM']
                if attrib.TagString == 'CODA1' and attrib.TextString == 'CODA1':
                    attrib.TextString = material['CODA1']
                if attrib.TagString == 'DESCRICAO' and attrib.TextString == 'DESCRICAO':
                    attrib.TextString = material['DESCRICAO']
                if attrib.TagString == 'QUANT' and attrib.TextString == 'QUANT':
                    attrib.TextString = material['QUANT']
                if attrib.TagString == 'UNID' and attrib.TextString == 'UNID':
                    attrib.TextString = material['UNID']


class tipicos_chumbadores(View):
    def post(self, request):
        endereco = 'U:/FWS/DT-CHUMBADORES'

        df = carrega_tabela(request)
        df_filtrado = df[df.iloc[:, 5] != '-']
        print(df_filtrado)
        print(df_filtrado.iloc[:, 22])
        df_filtrado['Multiplicação'] = df_filtrado['QTD TOTAL'] * df_filtrado['QTD por típico']
        soma_por_grupo = df_filtrado.groupby('Tipico chumbadores')['Multiplicação'].sum()
        print(soma_por_grupo)

        win, modelspace = initialize_autocad()

        cont = 1
        for grupo, valor in soma_por_grupo.items():
            caminho_arquivo = endereco + '/' + grupo
            print(f"Grupo: {grupo}, Soma da multiplicação: {valor}")
            open_modelspace(win, caminho_arquivo)
            passar_dados_chumbador(win, valor)
            endereco_chumbador = endereco_caderno + '/' + 'CHUMBADOR ' + str(cont) + 'dwg'
            cont = cont + 1
            doc = win.ActiveDocument
            doc.SaveAs(endereco_chumbador)
            close_autocad_document(doc)
        return redirect('tabela_dados')


def passar_dados_chumbador(win, quantidade):
    sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and obj.Name == 'Formato':
            for attrib in obj.GetAttributes():
                # pdb.set_trace()
                if attrib.TagString == 'QUANT':
                    attrib.TextString = quantidade
                    # sleep(0.3)


class add_tipicos(View):
    def post(self, request):

        pdb.set_trace()

        ##ler df chumbadores
        df = carrega_tabela(request)
        df_filtrado = df[df.iloc[:, 5] != '-']

        print(df_filtrado)
        # print(df_filtrado.iloc[:, 22])
        for indice, linha in df_filtrado.iterrows():
            resultado_consulta = consultar_tabela(linha['TÍPICO'])
            tipico_chumbador = resultado_consulta['tipico_chumbador']
            quantidade_chumbador = resultado_consulta['quantidade_chumbador']
            df_filtrado.loc[indice, 'Tipico chumbadores'] = tipico_chumbador
            print(linha['QTD TOTAL'])
            print(quantidade_chumbador)
            df_filtrado.loc[indice, 'Multiplicação'] = int(linha['QTD TOTAL']) * int(quantidade_chumbador)
        # df_filtrado['Multiplicação'] = df_filtrado['QTD TOTAL'] * df_filtrado['QTD por típico']
        soma_por_grupo = df_filtrado.groupby('Tipico chumbadores')['Multiplicação'].sum()
        print(soma_por_grupo)

        indice_lista = []  ## gerar indice

        win, modelspace = initialize_autocad()
        diretorio = endereco_caderno
        arquivos = os.listdir(diretorio)
        for arquivo in arquivos:
            if arquivo.endswith('.dwg' or '.DWG') and arquivo[-2] != "F1" and arquivo != "0001_capa_dwg":
                caminho_arquivo = os.path.join(diretorio, arquivo)
                open_modelspace(win, caminho_arquivo)

                ###regulariza disposição de materiais no tipicos
                trata_materiais_tipicos(win)

                ###dados para gerar indice
                dados = extrair_dados(win)
                indice_lista.append(dados)

                doc = win.ActiveDocument
                save_current_document(doc)
                close_autocad_document(doc)

        indice_lista = [dicionario for dicionario in indice_lista if dicionario]
        print(indice_lista)
        indice_lista = sorted(indice_lista, key=lambda x: x['FOLHA'])
        tamanho_indice_lista = len(indice_lista)
        print(tamanho_indice_lista)
        print(indice_lista)
        file_path = 'U:/cad test/detalhes a1pro/4011-0001-0001-F2'
        open_modelspace(win, file_path)

        pt1 = (196.2439, 255.8258)
        pt2 = (29.9612, 11.904)

        selecionar_e_deletar(win, pt1, pt2)

        copy_block(win, 'LINHA ÍNDICE_BLOCO - CABEÇALHO', 0, 0)
        paste_block(win, 25, 262)

        copy_block(win, 'LINHA ÍNDICE_BLOCO', 0, 3.5)
        y = 255
        for tipico in indice_lista:
            paste_block(win, 25, y)
            passar_dados_indice(win, tipico)
            y = y - 3.5
            # pdb.set_trace()
        passar_titulo_indice(win)
        doc = win.ActiveDocument
        endereco_indice = endereco_caderno + '\\INDICE.dwg'
        print(endereco_indice)

        dados_titulo = extrair_dados_titulo(win)
        print(dados_titulo)
        pt1 = (48.0748, 288.2386)
        pt2 = (28.8006, 273.3604)
        selecionar_e_copiar(win, pt1, pt2)
        ultimo_dicionario = indice_lista[-1]
        folha = ultimo_dicionario['FOLHA']
        folha = int(folha) + 1

        doc = win.ActiveDocument
        doc.SaveAs(endereco_indice)

        close_autocad_document(doc)

        cont = 1
        for grupo, valor in soma_por_grupo.items():
            caminho_arquivo = endereco_chumbadores + '/' + grupo
            print(f"Grupo: {grupo}, Soma da multiplicação: {valor}")
            open_modelspace(win, caminho_arquivo)
            passar_dados_chumbador(win, valor)
            endereco_chumbador = endereco_caderno + '/' + 'CHUMBADOR ' + str(cont) + 'dwg'
            cont = cont + 1
            doc = win.ActiveDocument

            passar_dados_titulo(win, dados_titulo, folha)
            paste_block(win, 25, 269.5)
            folha = folha + 1
            doc.SaveAs(endereco_chumbador)
            close_autocad_document(doc)

        return redirect('tabela_dados')


def extrair_dados_titulo(win):
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    conj = {}
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):

            for attrib in obj.GetAttributes():
                # pdb.set_trace()
                if attrib.TagString == 'PROJETO':
                    conj['PROJETO'] = attrib.TextString
                if attrib.TagString == 'CLIENTE':
                    conj['CLIENTE'] = attrib.TextString
                if attrib.TagString == 'TÍPICO':
                    conj['TÍPICO'] = attrib.TextString
                if attrib.TagString == 'NÚMERO_CLIENTE':
                    conj['NÚMERO_CLIENTE'] = attrib.TextString
                if attrib.TagString == 'DATA':
                    conj['DATA'] = attrib.TextString
                if attrib.TagString == 'FOLHA':
                    conj['FOLHA'] = attrib.TextString
                if attrib.TagString == 'NUMDOC':
                    conj['NUMDOC'] = attrib.TextString

    return conj


def passar_dados_titulo(win, conj, folha):
    # sleep(0.2)
    model_space = win.ActiveDocument.ModelSpace
    for obj in model_space:
        if obj.ObjectName == "AcDbBlockReference" and (obj.Name == 'Titulo_tipico' or obj.Name == 'Formato'):
            for attrib in obj.GetAttributes():
                # pdb.set_trace()
                if attrib.TagString == 'PROJETO':
                    attrib.TextString = conj['PROJETO']
                if attrib.TagString == 'CLIENTE':
                    attrib.TextString = conj['CLIENTE']
                if attrib.TagString == 'TÍPICO':
                    attrib.TextString = conj['TÍPICO']
                if attrib.TagString == 'NÚMERO_CLIENTE':
                    attrib.TextString = conj['NÚMERO_CLIENTE']
                if attrib.TagString == 'DATA':
                    attrib.TextString = conj['DATA']
                if attrib.TagString == 'FOLHA':
                    attrib.TextString = folha
                if attrib.TagString == 'REVISAO':
                    attrib.TextString = 0
                if attrib.TagString == 'NUMDOC':
                    attrib.TextString = conj['NUMDOC']


def consultar_tabela(tipico_suporte):
    print(tipico_suporte)
    queryset = TbGtTemplates.objects.filter(tb_gt_tem_tipico__contains=tipico_suporte[:4]).first()
    tipico_chumbador = queryset.tb_gt_tem_chumbs
    print(tipico_chumbador)
    quantidade_chumbador = queryset.tb_gt_tem_quant_chumbs
    return {
        'tipico_chumbador': tipico_chumbador,
        'quantidade_chumbador': quantidade_chumbador
    }