import datetime
import os
import pandas as pd
import numpy as np
from pyodbc import connect
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.colors import LinearSegmentedColormap
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PyPDF2 import PdfFileReader, PdfFileWriter, PdfFileMerger
from .utils import create_path
from weba1.settings import host_intra, password_intra, user_intra
from weba1.settings import host_glpi, password_glpi, user_glpi
from weba1.settings import EMAIL_DEBUG
from weba1.password import password_email_bia
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from celery import shared_task, Task
import base64
from django.db.models import Count
from .models import TbGerenteUnidadesGlpi, TbPerson


def basic_parameters_sheet():
    # Tamanho da folha A4 e Grid de plotagem
    fig = plt.figure(figsize=(8.27, 11.69))

    # Quantidade de Linhas e Colunas
    rows = 48
    cols = 96

    # Cria o grid de plotagem
    grid = plt.GridSpec(rows, cols, wspace=0., hspace=0., left=0.05, right=0.95)
    return fig, grid


def df_query_person_und(und):
    """
    Função retorna DataFrame da query de pessoas por unidade no banco da intranet.
    """
    # Conecta ao banco de dados db_intranet via ODBC
    conexao = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_intranet;USER="+user_intra+";PASSWORD="+password_intra)

    # Passa a Query necessária para a instrução de leitura
    df = pd.read_sql_query(f'''SELECT
                    cg.tb_cg_id,
                    UPPER(cg.tb_cg_nome) AS tb_cg_nome,
                    SUBSTRING_INDEX(cg.tb_cg_email_a1, '@', 1 ) AS tb_cg_email_a1,
                    un.tb_un_neg_id,
                    REPLACE(SUBSTRING(un.tb_un_neg_cod, -3),'SOL','ENE') AS tb_un_neg_cod
                FROM db_intranet.tb_cadastro_geral AS cg
                LEFT JOIN db_intranet.tb_cg_contrato AS ct ON cg.tb_cg_id=ct.tb_cg_c_id_cg
                LEFT JOIN db_intranet.tb_unidade_negocio AS un ON ct.tb_cg_c_id_un_neg=un.tb_un_neg_id
                WHERE ct.tb_cg_c_status = 1 
                AND REPLACE(SUBSTRING(un.tb_un_neg_cod, -3),'SOL','ENE') = "{und}"
                ORDER BY cg.tb_cg_nome;''', conexao) # Executa query db_intranet
    conexao.close() # Fecha a conexão
    return df


def df_query_time_chamados_mes():
    """
    Função retorna DataFrame da query de ticket/chamados,
    usuário e dias para resolução do problema.
    """
    # Conecta ao banco de dados Carpo via ODBC
    conexao = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_glpi+";DATABASE=glpi;USER="+user_glpi+";PASSWORD="+password_glpi)

    # Passa a Query necessária para a instrução de leitura
    df = pd.read_sql_query('''SELECT
                                t.id AS chamados,
                                u.name,
                                #COUNT(t.id) AS chamados,
                                CASE
                                    WHEN DATEDIFF(t.solvedate, t.date) < 1 THEN 0 #"<1 dia"
                                    WHEN DATEDIFF(t.solvedate, t.date) = 1 THEN 1 #"1 dia"
                                    WHEN DATEDIFF(t.solvedate, t.date) = 2 THEN 2 #"2 dias"
                                    WHEN DATEDIFF(t.solvedate, t.date) = 3 THEN 3 #"3 dias"
                                    WHEN DATEDIFF(t.solvedate, t.date) = 4 THEN 4 #"4 dias"
                                    WHEN DATEDIFF(t.solvedate, t.date) = 5 THEN 5 #"5 dias"
                                    WHEN DATEDIFF(t.solvedate, t.date) = 6 THEN 6 #"6 dias"
                                    WHEN DATEDIFF(t.solvedate, t.date) = 7 THEN 7 #"7 dias"
                                    ELSE 8 #"+8 dias"
                                END AS dias

                            FROM glpi_tickets AS t
                            INNER JOIN glpi_users AS u ON t.users_id_recipient=u.id
                            WHERE t.solvedate IS NOT NULL
                            AND t.is_deleted = 0
                            AND DATE_FORMAT(t.date,'%Y') = DATE_FORMAT(NOW(),'%Y')
                            AND DATE_FORMAT(t.date,'%m') = DATE_FORMAT(NOW(),'%m')-1
                            #GROUP BY dias''', conexao)  # Executa query Carpo
    conexao.close()  # Fecha a conexão
    return df


def df_query_chamados_mes():
    """
    Função retorna DataFrame da query de ticket/chamados,
    titulo, usuário e data de abertura do chamado.
    """
    # Conecta ao banco de dados Carpo via ODBC
    conexao = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_glpi+";DATABASE=glpi;USER="+user_glpi+";PASSWORD="+password_glpi)

    # Passa a Query necessária para a instrução de leitura
    df = pd.read_sql_query('''SELECT DISTINCT
                   t.id AS id_chamados,
                   t.name AS titulo,
                   u.id,
                   u.name,
                   CONCAT(u.firstname, ' ', u.realname) AS full_name,
                   DATE(t.date) AS data
                FROM glpi_tickets AS t
                INNER JOIN glpi_users AS u ON t.users_id_recipient=u.id
                WHERE t.is_deleted = '0'
                AND DATE_FORMAT(t.date,'%Y') = DATE_FORMAT(NOW(),'%Y')
                AND MONTH(t.date) < DATE_FORMAT(NOW(),'%m')
                ORDER BY id_chamados ASC;''', conexao)  # Executa query Carpo
    conexao.close()  # Fecha a conexão
    return df


def df_query_satisfaction():
    """
    Função retorna DataFrame da query de satisfação de atendimento dos chamados.
    """
    # Conecta ao banco de dados Carpo via ODBC
    conexao = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_glpi+";DATABASE=glpi;USER="+user_glpi+";PASSWORD="+password_glpi)

    # Passa a Query necessária para a instrução de leitura
    df = pd.read_sql_query('''SELECT
                     s.tickets_id AS chamados,
                     u.name,
                     IFNULL(s.satisfaction,0) as satisfaction
                FROM glpi_tickets AS t
                INNER JOIN glpi_users AS u ON t.users_id_recipient=u.id
                INNER JOIN glpi_ticketsatisfactions AS s ON t.id=s.tickets_id
                WHERE t.solvedate IS NOT NULL
                AND t.is_deleted = 0
                AND DATE_FORMAT(t.date,'%Y') = DATE_FORMAT(NOW(),'%Y')
                AND DATE_FORMAT(t.date,'%m') = DATE_FORMAT(NOW(),'%m')-1''', conexao)  # Executa query Carpo
    conexao.close()  # Fecha a conexão

    return df


def df_satisfaction(_df_intranet, _df_query_satisfaction):
    """
    Mergea Dataframe df_intranet com df_query_chamados_mes
    e agrupa pelos dias a contagem de chamados
    """

    df_merge_chamados_intranet = _df_query_satisfaction[
        _df_query_satisfaction["name"].isin(_df_intranet["tb_cg_email_a1"])]
    satisfaction = df_merge_chamados_intranet.groupby('satisfaction')['chamados'].count().reset_index()
    return satisfaction


def df_chamados_mes(_df_intranet, _df_query_chamados_mes, mes_anterior):
    """
    Mergea Dataframe df_intranet com df_query_chamados_mes
    e agrupa pelos dias a contagem de chamados
    """

    df_merge_chamados_intranet = _df_query_chamados_mes[
        _df_query_chamados_mes["name"].isin(_df_intranet["tb_cg_email_a1"])]
    df_merge_chamados_intranet['data'] = pd.to_datetime(df_merge_chamados_intranet['data'], format='%Y-%m-%d')
    df_merge_chamados_intranet = df_merge_chamados_intranet[df_merge_chamados_intranet['data'].dt.month == mes_anterior]
    df_merge_chamados_intranet['dia'] = [i.day for i in df_merge_chamados_intranet['data']]
    df_time_chamado = df_merge_chamados_intranet.groupby('dia')['id_chamados'].count().reset_index()
    return df_time_chamado


def df_chamados_mes_acum(_df_intranet, _df_query_chamados_mes):
    """
    Mergea Dataframe df_intranet com df_query_chamados_mes
    e agrupa pelos dias a contagem de chamados
    """

    df_merge_chamados_intranet = _df_query_chamados_mes[
        _df_query_chamados_mes["name"].isin(_df_intranet["tb_cg_email_a1"])]
    df_merge_chamados_intranet['dia'] = [i.month for i in df_merge_chamados_intranet['data']]
    df_time_chamado = df_merge_chamados_intranet.groupby('dia')['id_chamados'].count().reset_index()
    return df_time_chamado


def df_time_chamado(_df_intranet, _df_query_time_chamados_mes):
    """
    Mergea Dataframe df_intranet com df_query_time_chamados_mes
    e agrupa pelos dias a contagem de chamados.
    """
    df_merge_time_intranet = _df_query_time_chamados_mes[
        _df_query_time_chamados_mes["name"].isin(_df_intranet["tb_cg_email_a1"])]
    df_time_chamado = df_merge_time_intranet.groupby(['dias'])['chamados'].count().reset_index()
    return df_time_chamado


def return_df_table(_df_intranet, _df_query_chamados_mes):
    df_merge_chamados_intranet = _df_query_chamados_mes[
        _df_query_chamados_mes["name"].isin(_df_intranet["tb_cg_email_a1"])]
    df_table = df_merge_chamados_intranet[['id_chamados', 'name', 'titulo']]
    df_table.rename(columns={'id_chamados': 'ID',
                             'name': 'Usuário',
                             'titulo': 'Título'}, inplace=True)  # Renomeia colunas.
    df_table['Título'] = [i[:13] if len(i) > 13 else i for i in df_table['Título']]  # Caso maior que 13 caract. quebra a str
    return df_table


def remove_axes_and_spines(func):
    def wrapper(*args, **kwargs, ):
        fig = func(*args, **kwargs)
        fig.axes.get_xaxis().set_visible(False)
        fig.axes.get_yaxis().set_visible(False)
        fig.spines['top'].set_visible(False)
        fig.spines['right'].set_visible(False)
        fig.spines['left'].set_visible(False)
        fig.spines['bottom'].set_visible(False)
        return fig
    return wrapper


def hex_to_rgb(hex_color):
    """
    Converte uma cor hexadecimal em RGB vindo do parâmetro.
    """
    hex_color = hex_color.lstrip('#')
    h_len = len(hex_color)
    return tuple(int(hex_color[i:i + h_len // 3], 16) / 255 for i in range(0, h_len, h_len // 3))


def gradient_colors(data, start_hex, end_hex):
    """
    Cria mapa de cores gradientes com base nos parâmetros
        - data : array/ Dataframe;
        - start_hex : string hexadecimal mínima '#000000';
        - end_hex : string hexadecimal máxima '#FFFFFF';
    """
    # Converte cores hexadecimais em RGB
    start_rgb = hex_to_rgb(start_hex)
    end_rgb = hex_to_rgb(end_hex)

    # Cria o mapa de cores
    cm = LinearSegmentedColormap.from_list('gradient_colormap', [start_rgb, end_rgb], N=256)

    # Normaliza os dados
    normalized_data = (data - np.min(data)) / (np.max(data) - np.min(data))

    # Aplicar o mapa de cores aos dados normalizados
    map_gradient_colors = cm(normalized_data)

    return map_gradient_colors

@remove_axes_and_spines
def title_unidade(dict, und):
    """
    Função preenche a unidade percorrida
    """
    # Posicionamento das figuras na página A4 inicia da linha 0 até linha 1, e coluna 61 até 63
    fig_ax4 = dict['fig'].add_subplot(dict['grid'][0:1, 61:63])
    fig_ax4.text(0.5, 0.5, f" - {und}", ha='center', va='center', fontsize=12, weight="bold")
    return fig_ax4


def format_bar_chart(fig, grid, _df_chamados_mes, mes_anterior):
    """
    Cria grafico de barras no primeiro campo de plotagem,
    e formata seu layout, preenchimento e rótulo de dados.
    """

    # Renomeia a coluna dia para o nome do mês.
    _df_chamados_mes.rename(columns={'dia': mes_anterior}, inplace=True)

    # Posicionamento da figura na página A4 inicia da linha 4 até linha 12, e coluna 8 até 88
    fig_ax1 = fig.add_subplot(grid[4:12, 8:88])
    fig_ax1 = _df_chamados_mes.plot(kind='bar', x=mes_anterior, y='id_chamados', ax=fig_ax1, color=gradient_colors(_df_chamados_mes['id_chamados'].values, '#DA1414', '#FF9900'))
    # plt.subplots_adjust(top=0.8)

    # Formatação da figura 1
    fig_ax1.get_legend().remove()  # Remove a legenda
    fig_ax1.spines['top'].set_visible(False)  # Remove a borda de cima
    fig_ax1.spines['right'].set_visible(False)  # Remove a borda da direita
    fig_ax1.spines['left'].set_visible(False)  # Remove a borda da esquerda
    fig_ax1.spines['bottom'].set_color('#DDDDDD')  # Remove a borda de baixo
    fig_ax1.tick_params(bottom=False, left=False)  # Remove os marcados dos eixos
    fig_ax1.set_axisbelow(True)  # Define as linhas do eixo X atrás do gráfico
    fig_ax1.yaxis.grid(True, color='#EEEEEE')  # Define as propriedades do eixo y
    fig_ax1.xaxis.grid(False)  # Define as propriedades do eixo x
    plt.xticks(rotation=0)  # Rotaciona o texto do eito X

    # Preenche o rótulo de dados
    for i in range(len(_df_chamados_mes)):
        fig_ax1.text(i, _df_chamados_mes.iloc[i]['id_chamados'],
                     str(_df_chamados_mes.iloc[i]['id_chamados']), ha='center', va='bottom')

    return fig_ax1


def format_pie_chart(fig, grid, _df_time_chamado):
    """
    Cria grafico de rosca no segundo campo de plotagem,
    e formata seu layout conforme requerido.
    """

    # Posicionamento da figura na página A4 inicia da linha 15 até linha 31, e coluna -75 até -49
    fig_ax2 = fig.add_subplot(grid[15:31, -75:-49])

    # Cria circulo branco
    circle_center = plt.Circle((0, 0), 0.5, color='white')

    # Cria grafico de pizza
    fig_ax2.pie(_df_time_chamado['chamados'].values,
                startangle=90,
                colors=gradient_colors(_df_time_chamado['dias'].values, '#FF9900', '#DA1414'), radius=0.85)

    # Adiciona Circulo branco no centro do grafico para torná-lo uma rosca
    union = plt.gcf()
    union.gca().add_artist(circle_center)

    # Lógica necessária para cria a legenda do gráfico
    dict_days = {0: ['<1 dia'], 1: ['1 dia'], 2: ['2 dias'], 3: ['3 dias'], 4: ['4 dias'],
                          5: ['5 dias'], 6: ['6 dias'], 7: ['7 dias'], 8: ['+8 dias']}

    # Cálculo do total de chamados
    total = _df_time_chamado['chamados'].sum()

    # Lista de peso por categoria de dias
    list_day = [f"{dict_days[row['dias']][0]} ({round(row['chamados'] / total * 100, 1)}%)"
           for index, row in _df_time_chamado.iterrows()]

    # Lista de quantidade por categoria de dias
    # list_day = [f"{dict_days[row['dias']][0]} ({row['chamados']})"
    #        for index, row in _df_time_chamado.iterrows()]

    # Posiciona a legenda a esquerda do gráfico
    plt.legend(list_day, loc="center left", bbox_to_anchor=(-0.65, 0.5), borderaxespad=0., frameon=False)

    return fig_ax2


def format_bar_chart_2(fig, grid, _df_chamados_mes_acum, list_mes_anterior):
    """
    Cria grafico de barras no primeiro campo de plotagem,
    e formata seu layout, preenchimento e rótulo de dados.
    """

    # Renomeia a coluna dia para o nome do mês.
    _df_chamados_mes_acum['dia'] = _df_chamados_mes_acum['dia'].map(list_mes_anterior)
    _df_chamados_mes_acum.rename(columns={'dia': 'Mês'}, inplace=True)

    # Variavel recebe o Dataframe tratado
    df_result = _df_chamados_mes_acum

    # Posicionamento da figura na página A4 inicia da linha 19 até linha 27, e coluna -41 até 88
    fig_ax6 = fig.add_subplot(grid[19:27, -41:88])
    fig_ax6 = df_result.plot(kind='bar', x='Mês', y='id_chamados', ax=fig_ax6,
                             color=gradient_colors(_df_chamados_mes_acum['id_chamados'].values, '#DA1414', '#FF9900'))

    # Formatação da figura 3
    # fig_ax6.set_xticks([])
    fig_ax6.get_legend().remove()  # Remove a legenda
    fig_ax6.spines['top'].set_visible(False)  # Remove a borda de cima
    fig_ax6.spines['right'].set_visible(False)  # Remove a borda da direita
    fig_ax6.spines['left'].set_visible(False)  # Remove a borda da esquerda
    fig_ax6.spines['bottom'].set_color('#DDDDDD')  # Remove a borda de baixo
    fig_ax6.tick_params(bottom=False, left=False)  # Remove os marcados dos eixos
    fig_ax6.set_axisbelow(True)  # Define as linhas do eixo X atrás do gráfico
    fig_ax6.yaxis.grid(True, color='#EEEEEE')  # Define as propriedades do eixo y
    fig_ax6.xaxis.grid(False)  # Define as propriedades do eixo x
    plt.xticks(rotation=0)  # Rotaciona o texto do eito X

    # Preenche o rótulo de dados
    for i in range(len(df_result)):
        fig_ax6.text(i, df_result.iloc[i]['id_chamados'],
                     str(df_result.iloc[i]['id_chamados']), ha='center', va='bottom')

    return fig_ax6


def format_table_tickets(fig, grid, _df_table):
    """
    Cria a Tabela no terceiro campo de plotagem,
    e formata seu layout conforme requerido.
    """

    # Posicionamento das figuras na página A4 inicia da linha 33 até linha 47, e coluna 40 até á ultima
    fig_ax3 = fig.add_subplot(grid[33:47, 40:-1])
    fig_ax3.axis('tight')
    fig_ax3.axis('off')

    # Define a quantidade máxima de linhas do Dataframe a serem exibidas.
    df_res = _df_table.tail(15)

    # Cria a tabela e preenche com o Dataframe.
    fig_ax3 = fig_ax3.table(cellText=df_res.values, colLabels=df_res.columns,
                  loc="center", cellLoc="left", rowLoc="left")
    fig_ax3.auto_set_font_size(False)

    # Define o tamanho 8 a Fonte
    fig_ax3.set_fontsize(8)

    # Formata o comprimento da coluna conforme o tamanho dos dados.
    fig_ax3.auto_set_column_width(col=list(range(len(df_res.columns))))
    return fig_ax3


@remove_axes_and_spines
def kpi_count_satisfations_1(dict, _df_satisfaction):
    """
    Função verifica se existem avaliações com 1 estrela,
    após cria e prenche campo de avaliação dos chamados.
    """

    if 1 in _df_satisfaction['satisfaction'].values:
        # Filtra a coluna chamados caso a satisfação seja igual a 1 estrela
        value = _df_satisfaction.loc[_df_satisfaction['satisfaction'] == 1, 'chamados'].iloc[0]
    else:
        # Caso contrario preenche com zero
        value = 0

    # Posicionamento da figura na página A4 inicia da linha 33 até linha 35, e coluna 6 até 11
    fig_ax4 = dict['fig'].add_subplot(dict['grid'][33:35, 6:11])
    fig_ax4.text(0.5, 0.5, value, ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_2(dict, _df_satisfaction):
    """
    Função verifica se existem avaliações com 2 estrelas,
    após cria e prenche campo de avaliação dos chamados.
    """
    if 2 in _df_satisfaction['satisfaction'].values:
        # Filtra a coluna chamados caso a satisfação seja igual a 2 estrela
        value = _df_satisfaction.loc[_df_satisfaction['satisfaction'] == 2, 'chamados'].iloc[0]
    else:
        # Caso contrario preenche com zero
        value = 0

    # Posicionamento da figura na página A4 inicia da linha 33 até linha 35, e coluna 14 até 19
    fig_ax4 = dict['fig'].add_subplot(dict['grid'][33:35, 14:19])
    fig_ax4.text(0.5, 0.5, value, ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_3(dict, _df_satisfaction):
    """
    Função verifica se existem avaliações com 3 estrelas,
    após cria e prenche campo de avaliação dos chamados.
    """
    if 3 in _df_satisfaction['satisfaction'].values:
        # Filtra a coluna chamados caso a satisfação seja igual a 3 estrela
        value = _df_satisfaction.loc[_df_satisfaction['satisfaction'] == 3, 'chamados'].iloc[0]
    else:
        # Caso contrario preenche com zero
        value = 0

    # Posicionamento da figura na página A4 inicia da linha 33 até linha 35, e coluna 22 até 26
    fig_ax4 = dict['fig'].add_subplot(dict['grid'][33:35, 22:26])
    fig_ax4.text(0.5, 0.5, value, ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_4(dict, _df_satisfaction):
    """
    Função verifica se existem avaliações com 4 estrelas,
    após cria e prenche campo de avaliação dos chamados.
    """
    if 4 in _df_satisfaction['satisfaction'].values:
        # Filtra a coluna chamados caso a satisfação seja igual a 4 estrela
        value = _df_satisfaction.loc[_df_satisfaction['satisfaction'] == 4, 'chamados'].iloc[0]
    else:
        # Caso contrario preenche com zero
        value = 0

    # Posicionamento da figura na página A4 inicia da linha 33 até linha 35, e coluna 29 até 34
    fig_ax4 = dict['fig'].add_subplot(dict['grid'][33:35, 29:34])
    fig_ax4.text(0.5, 0.5, value, ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_5(dict, _df_satisfaction):
    """
    Função verifica se existem avaliações com 5 estrelas,
    após cria e prenche campo de avaliação dos chamados.
    """
    if 5 in _df_satisfaction['satisfaction'].values:
        # Filtra a coluna chamados caso a satisfação seja igual a 5 estrela
        value = _df_satisfaction.loc[_df_satisfaction['satisfaction'] == 5, 'chamados'].iloc[0]
    else:
        # Caso contrario preenche com zero
        value = 0

    # Posicionamento da figura na página A4 inicia da linha 33 até linha 35, e coluna 36 até 42
    fig_ax4 = dict['fig'].add_subplot(dict['grid'][33:35, 36:42])
    fig_ax4.text(0.5, 0.5, value, ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def image_satisfations(fig, grid):
    """
    Função substitui campo de imagem de avaliação
    """
    # Caminho da imagem
    img_satisfation = mpimg.imread("C:\\A1fer\\htdocs\\a1ferramentas\\weba1\\static\\glpi_satisfaction.png")

    # Posicionamento da figura na página A4 inicia da linha 28 até linha 47, e coluna 4 até -52
    fig_ax5 = fig.add_subplot(grid[28:47, 4:-52])
    fig_ax5.imshow(img_satisfation)
    return fig_ax5


@remove_axes_and_spines
def text_bottom_smile_satisfaction(fig, grid):
    # Posicionamento da figura na página A4 inicia da linha 41 até linha 43, e coluna 18 até 30
    fig_ax4 = fig.add_subplot(grid[41:43, 18:30])
    fig_ax4.text(0.5, 0.5, 'Péssimo   Ruim    Regular   Bom    Ótimo  ', ha='center', va='center', fontsize=10)
    return fig_ax4


@remove_axes_and_spines
def value_satisfations_not_evaluated(dict, _df_satisfaction):
    """
    Função verifica se não existem avaliações,
    após cria e prenche campo dos chamados não avaliados.
    """
    if 0 in _df_satisfaction['satisfaction'].values:
        # Filtra a coluna chamados caso a satisfação seja igual a 0 estrela
        nao_avaliados = _df_satisfaction.loc[_df_satisfaction['satisfaction'] == 0, 'chamados'].iloc[0]

        # Formata valor para quantidade e peso
        value = f"{nao_avaliados} ({round(nao_avaliados / _df_satisfaction['chamados'].sum() * 100, 1)}%)"
    else:
        # Caso contrario preenche com zero
        value = 0

    # Posicionamento da figura na página A4 inicia da linha 43 até linha 45, e coluna 18 até 30
    fig_ax4 = dict['fig'].add_subplot(dict['grid'][43:45, 18:30])
    fig_ax4.text(0.5, 0.5, value, ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def text_satisfations_not_evaluated(fig, grid):
    """
    Função substitui campo de imagem de avaliação
    """
    # Posicionamento da figura na página A4 inicia da linha 45 até linha 47, e coluna 18 até 30
    fig_ax4 = fig.add_subplot(grid[45:47, 18:30])
    fig_ax4.text(0.5, 0.5, 'Não Avaliado', ha='center', va='center', fontsize=12)
    return fig_ax4


def export_plot_to_pdf(und, pdf_file_A3, temp):
    """
    Função destinada a exportar todas as figuras salvas de (.png) para (.pdf)
    """

    # Carrega o modelo PDF
    existing_pdf = PdfFileReader(open(pdf_file_A3, "rb"))

    # Cria um objeto PdfFileWriter
    output_pdf = PdfFileWriter()

    # Adiciona todas as páginas do PDF existente ao objeto PdfFileWriter
    for page in range(existing_pdf.getNumPages()):
        output_pdf.addPage(existing_pdf.getPage(page))

    # Obtem a primeira página
    page = output_pdf.getPage(0)

    # Carrega a imagem
    png_file = ImageReader(f'{temp}\\plotly_fig_{und}.png')

    # # Cria um canvas PDF
    c = canvas.Canvas(f'{temp}\\temp.pdf')

    # # Adiciona a imagem ao canvas com png, posicionamento e resolução
    c.drawImage(png_file, 0, 0, width=600, height=840, mask='auto')

    # Salva o PDF
    c.save()

    # Abre o arquivo temporário como um objeto PdfFileReader
    temp_pdf = PdfFileReader(open(f"{temp}\\temp.pdf", "rb"))

    # Obtém a página do PDF temporário
    temp_page = temp_pdf.getPage(0)

    # Adiciona o conteúdo da página do PDF temporário à página existente
    page.mergePage(temp_page)

    # Salva o resultado em um novo arquivo
    with open(f'{temp}\\plotly_fig_{und}.pdf', "wb") as file:
        output_pdf.write(file)


def create_plot(und, caminho_fig, mes_anterior, num_mes, list_mes_anterior):

    _df_intranet = df_query_person_und(und)
    _df_query_chamados_mes = df_query_chamados_mes()
    _df_query_time_chamados_mes = df_query_time_chamados_mes()
    _df_query_satisfaction = df_query_satisfaction()
    _df_chamados_mes = df_chamados_mes(_df_intranet, _df_query_chamados_mes, num_mes)
    _df_chamados_mes_acum = df_chamados_mes_acum(_df_intranet, _df_query_chamados_mes)
    _df_time_chamado = df_time_chamado(_df_intranet, _df_query_time_chamados_mes)
    _df_table = return_df_table(_df_intranet, _df_query_chamados_mes)
    _df_satisfaction = df_satisfaction(_df_intranet, _df_query_satisfaction)
    fig, grid = basic_parameters_sheet()
    dict_kpi = {'fig': fig, 'grid': grid}
    title_unidade(dict_kpi, und)

    # Exibe figuras gráficas de quantidade de chamados
    format_bar_chart(fig, grid, _df_chamados_mes, mes_anterior)
    format_pie_chart(fig, grid, _df_time_chamado)
    format_bar_chart_2(fig, grid, _df_chamados_mes_acum, list_mes_anterior)

    # Exibe tabela de chamados e descrição
    format_table_tickets(fig, grid, _df_table)

    # Exibe e formata os KPI's de avaliação dos chamados
    kpi_count_satisfations_1(dict_kpi, _df_satisfaction)
    kpi_count_satisfations_2(dict_kpi, _df_satisfaction)
    kpi_count_satisfations_3(dict_kpi, _df_satisfaction)
    kpi_count_satisfations_4(dict_kpi, _df_satisfaction)
    kpi_count_satisfations_5(dict_kpi, _df_satisfaction)

    # Exibe imagem de satisfação
    image_satisfations(fig, grid)
    text_bottom_smile_satisfaction(fig, grid)

    # Texto e valores de satisfação
    value_satisfations_not_evaluated(dict_kpi, _df_satisfaction)
    text_satisfations_not_evaluated(fig, grid)

    # Exibe a plotagem de todas as figuras.
    # plt.show()

    # Salva plot em png com alta resolução e com fundo transparente
    plt.savefig(f'{caminho_fig}\\plotly_fig_{und}.png', dpi=300, transparent=True)


def merge_pdfs(pdfs, output):
    """
    Pega a função merge de arquivos e apenda a lista de arquivos.
    """
    merger = PdfFileMerger()

    # Percorre a lista de arquivos PDF
    for pdf in pdfs:
        merger.append(pdf)

    # Mergea o arquivo existente em um único e novo
    merger.write(output)
    return output


def send_email_with_png_and_pdf(subject, message, from_email, to_email, pdf_file, und, mes):
    try:
        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg['To'] = to_email
        msg['From'] = from_email
        msg.attach(MIMEText(message, 'html'))

        with open(pdf_file, 'rb') as f:
            pdf = MIMEApplication(f.read(), _subtype="pdf")
            pdf.add_header('content-disposition', 'attachment', filename=f'Relatório Automático GLPI {und} - {mes}.pdf')
            msg.attach(pdf)

        server = smtplib.SMTP('smtp.office365.com', 587)
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(from_email, password_email_bia)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()
        print(f"Email GLPI enviado para {to_email} com sucesso")


    except Exception as e:
        print(f"Falha ao enviar email. Erro: {str(e)}")


@shared_task(bind=True, name='a1hub.send_reports_per_unit_to_managers')
def send_reports_per_unit_to_managers(self, debug=False):
    """
    Função geral responsável por acessar e passar todos os parâmetros necessários para gerar o relatório,
    após a geração, esta envia os dados conforme a regra para o e-mail do gestor.
    """
    # Carrega o modelo PDF
    pdf_file_A3 = "C:\\A1fer\\htdocs\\a1ferramentas\\weba1\\templates\\a1hub\\A1-001-RELATÓRIO-GLPI.pdf"

    # Carrega arquivo HTML referente ao corpo do email
    file_html = "C:\\A1fer\\htdocs\\a1ferramentas\\weba1\\templates\\a1hub\\corpo_email_glpi.html"

    # Carrega imagem para inserir dentro do html
    image_path = "C:/A1fer/htdocs/a1ferramentas/weba1/static/fundo_email_glpi.jpg"

    # Cria pasta temporária
    temp = create_path()

    # Lista de unidades da A1
    unidades = ['ENG', 'FAB', 'ENE', 'CSC']

    # Dicionário de nome dos meses no ano
    meses = {1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril", 5: "Maio", 6: "Junho",
             7: "Julho", 8: "Agosto", 9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"}

    # Pega o mês anterior
    mes_anterior = 12 if datetime.datetime.now().month == 1 else datetime.datetime.now().month - 1

    list_mes_anterior = {k: v for k, v in meses.items() if k < datetime.datetime.now().month}

    # Cria as figuras PNG e exporta todas elas em PDF
    for und in unidades:
        create_plot(und, temp, meses[mes_anterior], mes_anterior, list_mes_anterior)
        export_plot_to_pdf(und, pdf_file_A3, temp)

    # Lista de arquivos PDF exportado no diretório
    pdf_files = [f'{temp}\\{file}' for file in os.listdir(temp) if file.startswith('plotly_fig_') and file.endswith('.pdf')]

    # Junta todos os PDFs em um único PDF e salva o merge em um novo arquivo
    all_reports = merge_pdfs(pdf_files, f'{temp}\\plotly_fig_GERAL.pdf')
    reports = {file[len('plotly_fig_'):-len(',pdf')]:f'{temp}\\{file}'
               for file in os.listdir(temp) if file.startswith('plotly_fig_') and file.endswith('.pdf')}

    # Cria dicionário de gestores por unidades
    tb_gerente_unidades_glpi = TbGerenteUnidadesGlpi.objects.values("tb_und_desc", "tb_und_manager").annotate(
        count=Count("tb_und_manager"))
    tb_gerente_unidades_glpi_dict = {item["tb_und_desc"]: [TbPerson.objects.get(pk=obj["tb_und_manager"]).tb_per_id_ldap + '@a1.com.br' for obj in
                              tb_gerente_unidades_glpi if obj["tb_und_desc"] == item["tb_und_desc"]] for item in tb_gerente_unidades_glpi}


    # Abre o arquivo html como texto
    with open(file_html, "r", encoding="utf-8") as file:
        text = file.read()

    # Abre a imagem como base64
    with open(image_path, "rb") as f:
        encoded_string = base64.b64encode(f.read()).decode()

    # Email de envio do relatório
    from_email = "bi.a1@a1.com.br"

    # Cria corpo do email
    message = text.replace('image_glpi', encoded_string)

    if not debug:
        # Percorre o dicionário de unidades para pegar os gestores
        for key, filename in reports.items():
            if key in tb_gerente_unidades_glpi_dict:
                to_email = tb_gerente_unidades_glpi_dict[key]
                for i in to_email:
                    all_reports = filename
                    und = key
                    subject = f"Relatório automário GLPI - {und} - {meses[mes_anterior]}"

                    # Envia png e pdf via email
                    send_email_with_png_and_pdf(subject, message, from_email, i, all_reports, und, meses[mes_anterior])

        return "Email GLPI enviado para todos os gestores"
    else:
        und = 'GERAL'
        subject = f"Relatório automário GLPI - {und} - {meses[mes_anterior]}"
        to_email = EMAIL_DEBUG

        # Envia png e pdf via email
        send_email_with_png_and_pdf(subject, message, from_email, to_email, all_reports, und, meses[mes_anterior])
        return "Email GLPI enviado no modo debug"

