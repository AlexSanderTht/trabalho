import datetime
import pandas as pd
import numpy as np
from colour import Color
from pyodbc import connect
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from matplotlib.colors import LinearSegmentedColormap
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from PyPDF2 import PdfFileReader, PdfFileWriter
from pdfrw import PdfReader


def df_query_time_chamados_mes():
    """
    Função retorna DataFrame da query de ticket/chamados,
    usuário e dias para resolução do problema.
    """
    # Conecta ao banco de dados Carpo via ODBC
    conexao = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=carpo.a1.ind.br;DATABASE=glpi;USER=root;PASSWORD=.CcarpoSql")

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
    conexao = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=carpo.a1.ind.br;DATABASE=glpi;USER=root;PASSWORD=.CcarpoSql")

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
                AND DATE_FORMAT(t.date,'%m') = DATE_FORMAT(NOW(),'%m')-1
                ORDER BY id_chamados ASC;''', conexao)  # Executa query Carpo
    conexao.close() # Fecha a conexão

    return df


def df_query_person_und(und):
    """
    Função retorna DataFrame da query de pessoas por unidade no banco da intranet.
    """
    # Conecta ao banco de dados db_intranet via ODBC
    conexao = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_intranet;USER=a1fer;PASSWORD=An45kMEFQZoRk2T0RF6H")

    # Passa a Query necessária para a instrução de leitura
    df = pd.read_sql_query(f'''SELECT
                    cg.tb_cg_id,
                    UPPER(cg.tb_cg_nome) AS tb_cg_nome,
                    SUBSTRING_INDEX(cg.tb_cg_email_a1, '@', 1 ) AS tb_cg_email_a1,
                    un.tb_un_neg_id,
                    SUBSTRING(un.tb_un_neg_cod, -3) AS tb_un_neg_cod
                FROM db_intranet.tb_cadastro_geral AS cg
                LEFT JOIN db_intranet.tb_cg_contrato AS ct ON cg.tb_cg_id=ct.tb_cg_c_id_cg
                LEFT JOIN db_intranet.tb_unidade_negocio AS un ON ct.tb_cg_c_id_un_neg=un.tb_un_neg_id
                WHERE ct.tb_cg_c_status = 1 
                AND SUBSTRING(un.tb_un_neg_cod, -3) = "{und}"
                ORDER BY cg.tb_cg_nome;''', conexao) # Executa query db_intranet
    conexao.close() # Fecha a conexão
    return df


def df_query_satisfaction():
    """
    Função retorna DataFrame da query de satisfação de atendimento dos chamados.
    """
    # Conecta ao banco de dados Carpo via ODBC
    conexao = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=carpo.a1.ind.br;DATABASE=glpi;USER=root;PASSWORD=.CcarpoSql")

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


def df_chamados_mes():
    """
    Mergea Dataframe df_intranet com df_query_chamados_mes
    e agrupa pelos dias a contagem de chamados
    """

    df_merge_chamados_intranet = df_query_chamados_mes[
        df_query_chamados_mes["name"].isin(df_intranet["tb_cg_email_a1"])]
    df_merge_chamados_intranet['dia'] = [i.day for i in df_merge_chamados_intranet['data']]
    df_time_chamado = df_merge_chamados_intranet.groupby('dia')['id_chamados'].count().reset_index()
    return df_time_chamado


def df_time_chamado():
    """
    Mergea Dataframe df_intranet com df_query_time_chamados_mes
    e agrupa pelos dias a contagem de chamados.
    """
    df_merge_time_intranet = df_query_time_chamados_mes[
        df_query_time_chamados_mes["name"].isin(df_intranet["tb_cg_email_a1"])]
    df_time_chamado = df_merge_time_intranet.groupby(['dias'])['chamados'].count().reset_index()
    return df_time_chamado


def return_df_table():
    df_merge_chamados_intranet = df_query_chamados_mes[
        df_query_chamados_mes["name"].isin(df_intranet["tb_cg_email_a1"])]
    df_table = df_merge_chamados_intranet[['id_chamados', 'name', 'titulo']]
    df_table.rename(columns={'id_chamados': 'ID',
                             'name': 'Usuário',
                             'titulo': 'Título'}, inplace=True)  # Renomeia colunas.
    df_table['Título'] = [i[:13] if len(i) > 13 else i for i in df_table['Título']]  # Caso maior que 13 caract. quebra a str
    return df_table


def remove_axes_and_spines(func):
    def wrapper(*args, **kwargs):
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


def basic_parameters_sheet():
    # Tamanho da folha A4 e Grid de plotagem
    fig = plt.figure(figsize=(8.27, 11.69))

    # Quantidade de Linhas e Colunas
    rows = 24
    cols = 96

    # Cria o grid de plotagem
    grid = plt.GridSpec(rows, cols, wspace=0., hspace=0.3, left=0.05, right=0.95)
    return fig, grid


unidades = ['ENG', 'FAB', 'ENE', 'CSC']
df_intranet = df_query_person_und('ENG')
df_query_chamados_mes = df_query_chamados_mes()
df_query_time_chamados_mes = df_query_time_chamados_mes()
df_chamados_mes = df_chamados_mes()
df_time_chamado = df_time_chamado()
df_table = return_df_table()
fig, grid = basic_parameters_sheet()



# Define o range de cores do Gráfico
# max_color = Color("#FF9900")
# min_color = Color("#DA1414")
# colors = list(max_color.range_to(min_color, 10))
# colors = [color.rgb for color in colors]


def format_bar_chart():
    """
    Cria grafico de barras no primeiro campo de plotagem,
    e formata seu layout, preenchimento e rótulo de dados.
    """
    # Dicionário de nome dos meses no ano
    meses = {1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril", 5: "Maio", 6: "Junho",
             7: "Julho", 8: "Agosto", 9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"}

    # Pega o mês anterior
    mes_anterior = 12 if datetime.datetime.now().month == 1 else datetime.datetime.now().month-1

    # Renomeia a coluna dia para o nome do mês.
    df_chamados_mes.rename(columns={'dia': meses[mes_anterior]}, inplace=True)

    # Posicionamento das figuras na página A4
    fig_ax1 = fig.add_subplot(grid[0:4, 8:88])
    fig_ax1 = df_chamados_mes.plot(kind='bar', x=meses[mes_anterior], y='id_chamados', ax=fig_ax1, color=gradient_colors(df_chamados_mes['id_chamados'].values, '#DA1414', '#FF9900'))
    plt.subplots_adjust(top=0.8)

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
    for i in range(len(df_chamados_mes)):
        fig_ax1.text(i, df_chamados_mes.iloc[i]['id_chamados'],
                     str(df_chamados_mes.iloc[i]['id_chamados']), ha='center', va='bottom')

    return fig_ax1


def format_pie_chart():
    """
    Cria grafico de rosca no segundo campo de plotagem,
    e formata seu layout conforme requerido.
    """

    # Posicionamento das figuras na página A4
    fig_ax2 = fig.add_subplot(grid[7:15, -75:-49])

    # Cria circulo branco
    circle_center = plt.Circle((0, 0), 0.5, color='white')

    # Cria grafico de pizza
    fig_ax2.pie(df_time_chamado['chamados'].values,
                startangle=90,
                colors=gradient_colors(df_time_chamado['dias'].values, '#FF9900', '#DA1414'), radius=0.85)

    # Adiciona Circulo branco no centro do grafico para torná-lo uma rosca
    union = plt.gcf()
    union.gca().add_artist(circle_center)

    # Lógica necessária para cria a legenda do gráfico
    dict_days = {0: ['<1 dia'], 1: ['1 dia'], 2: ['2 dias'], 3: ['3 dias'], 4: ['4 dias'],
                          5: ['5 dias'], 6: ['6 dias'], 7: ['7 dias'], 8: ['+8 dias']}

    # Cálculo do total de chamados
    total = df_time_chamado['chamados'].sum()

    # Lista de peso por categoria de dias
    list_day = [f"{dict_days[row['dias']][0]} ({round(row['chamados'] / total * 100, 1)}%)"
           for index, row in df_time_chamado.iterrows()]

    # Posiciona a legenda a esquerda do gráfico
    plt.legend(list_day, loc="center left", bbox_to_anchor=(-0.65, 0.5), borderaxespad=0., frameon=False)

    return fig_ax2


def format_table_tickets():
    """
    Cria a Tabela no terceiro campo de plotagem,
    e formata seu layout conforme requerido.
    """

    # Posicionamento das figuras na página A4
    fig_ax3 = fig.add_subplot(grid[10:20, 40:])
    fig_ax3.axis('tight')
    fig_ax3.axis('off')

    # Define a quantidade máxima de linhas do Dataframe a serem exibidas.
    df_res = df_table.tail(30)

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
def kpi_count_satisfations_1(*args, **kwargs):
    """
    Função cria e prenche campo de avaliação dos chamados de 1 estrela
    """
    fig_ax4 = fig.add_subplot(grid[17:18, 6:11])
    fig_ax4.text(0.5, 0.5, '0', ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_2(*args, **kwargs):
    """
    Função cria e prenche campo de avaliação dos chamados de 2 estrelas
    """
    fig_ax4 = fig.add_subplot(grid[17:18, 14:19])
    fig_ax4.text(0.5, 0.5, '1', ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_3(*args, **kwargs):
    """
    Função cria e prenche campo de avaliação dos chamados de 3 estrelas
    """
    fig_ax4 = fig.add_subplot(grid[17:18, 22:26])
    fig_ax4.text(0.5, 0.5, '3', ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_4(*args, **kwargs):
    """
    Função cria e prenche campo de avaliação dos chamados de 4 estrelas
    """
    fig_ax4 = fig.add_subplot(grid[17:18, 29:34])
    fig_ax4.text(0.5, 0.5, '13', ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def kpi_count_satisfations_5(*args, **kwargs):
    """
    Função cria e prenche campo de avaliação dos chamados de 5 estrelas
    """
    fig_ax4 = fig.add_subplot(grid[17:18, 36:42])
    fig_ax4.text(0.5, 0.5, '22', ha='center', va='center', fontsize=15)
    return fig_ax4


@remove_axes_and_spines
def image_satisfations(*args, **kwargs):
    """
    Função substitui campo de imagem de avaliação
    """
    # Caminho da imagem
    img_satisfation = mpimg.imread("C:\\Users\\vinicius.santos.A1\\Downloads\\teste.png")

    # Posicionamento das figuras na página A4
    fig_ax5 = fig.add_subplot(grid[15:24, 4:-52])
    fig_ax5.imshow(img_satisfation)
    return fig_ax5


@remove_axes_and_spines
def text_satisfations_not_evaluated(*args, **kwargs):
    """
    Função substitui campo de imagem de avaliação
    """
    fig_ax4 = fig.add_subplot(grid[21:22, 18:30])
    fig_ax4.text(0.5, 0.5, '130', ha='center', va='center', fontsize=18)
    return fig_ax4


@remove_axes_and_spines
def value_satisfations_not_evaluated(*args, **kwargs):
    """
    Função substitui campo de imagem de avaliação
    """
    fig_ax4 = fig.add_subplot(grid[22:23, 18:30])
    fig_ax4.text(0.5, 0.5, 'Não Avaliado', ha='center', va='center', fontsize=12)
    return fig_ax4


def create_plot():
    # Exibe figuras gráficas de quantidade de chamados
    format_bar_chart()
    format_pie_chart()

    # Exibe tabela de chamados e descrição
    format_table_tickets()

    # Exibe e formata os KPI's de avaliação dos chamados
    kpi_count_satisfations_1()
    kpi_count_satisfations_2()
    kpi_count_satisfations_3()
    kpi_count_satisfations_4()
    kpi_count_satisfations_5()

    # Exibe imagem de satisfação
    image_satisfations()

    # Texto e valores de satisfação
    text_satisfations_not_evaluated()
    value_satisfations_not_evaluated()

    # Exibe a plotagem de todas as figuras.
    # plt.show()

    # Salva plot em png com alta resolução e com fundo transparente
    plt.savefig('plotly_fig.png', dpi=300, transparent=True)


def export_plot_to_pdf():
    """
    Função destinada a exportar todas as figuras salvas de (.png) para (.pdf)
    """

    # Carrega o modelo PDF
    pdf_file_A3 = "C:\\Users\\vinicius.santos.A1\\Downloads\\A1-001-RELATÓRIO-GLPI-A3.pdf"
    # pdf_file_A3 = "C:\\Users\\vinicius.santos.A1\\Downloads\\A1-001-RELATÓRIO-GLPI.pdf"
    existing_pdf = PdfFileReader(open(pdf_file_A3, "rb"))

    # Cria um objeto PdfFileWriter
    output_pdf = PdfFileWriter()

    # Adiciona todas as páginas do PDF existente ao objeto PdfFileWriter
    for page in range(existing_pdf.getNumPages()):
        output_pdf.addPage(existing_pdf.getPage(page))

    # Obtem a primeira página
    page = output_pdf.getPage(0)

    # Carrega a imagem
    png_file = ImageReader("plotly_fig.png")

    # # Cria um canvas PDF
    c = canvas.Canvas('temp.pdf')

    # # Adiciona a imagem ao canvas com png, posicionamento e resolução
    c.drawImage(png_file, 0, 0, width=600, height=840, mask='auto')

    # Salva o PDF
    c.save()

    # Abre o arquivo temporário como um objeto PdfFileReader
    temp_pdf = PdfFileReader(open("temp.pdf", "rb"))

    # Obtém a página do PDF temporário
    temp_page = temp_pdf.getPage(0)

    # Adiciona o conteúdo da página do PDF temporário à página existente
    page.mergePage(temp_page)

    # # Salva o resultado em um novo arquivo
    with open("output.pdf", "wb") as file:
        output_pdf.write(file)


create_plot()
export_plot_to_pdf()