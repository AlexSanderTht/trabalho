import math
import smtplib
from datetime import date, datetime, timedelta
from weba1.settings import EMAIL_DEBUG, DEVEL
from email.message import EmailMessage
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart
from celery import shared_task
from PIL import Image, ImageDraw, ImageFont
from ldap3 import Server, Connection
from pyodbc import connect
from os import path as ospath
import pytz
from django.utils import timezone
from weba1.settings import host_intra, password_intra, user_intra
from weba1.password import password_email_rh
from a1hub.models import TbAniverSchedule, TbPerson
from threadlocals.threadlocals import get_current_request

# time_now = datetime.now()#datetime.strptime("2021/02/02", "%Y/%m/%d")

base_dir = ospath.dirname(ospath.dirname(ospath.dirname(ospath.dirname(ospath.abspath(__file__)))))
directory = ospath.join(base_dir, 'rhdevel')
debug_email = EMAIL_DEBUG
dir_template_all_names = ospath.join(directory, 'template_all_names.jpg')
dir_template_only_name = ospath.join(directory, 'template_only_name.jpg')
dir_template_all_day = ospath.join(directory, 'template_all_day.jpg')
dir_template_gestor = ospath.join(directory, 'template_gestores.jpg')
dir_template_gestor_aniversario_funcionario = ospath.join(directory, 'template_lembrete_gestor aniver_funcionario.jpg')
dir_template_aniv_casa = ospath.join(directory, 'template_aniversario_empresa.jpg')
dir_template_bem_vindo = ospath.join(directory, 'template_bem_vindo.jpg')
dir_template_Erro = ospath.join(directory, 'Erro.png')
Email_sender = "rh@a1.com.br"
email_rh_sede = "rhsede@a1.com.br"
email_ti = "ti@a1.com.br"
path_mes = ospath.join(directory, "mensal")
path_dia = ospath.join(directory, "diario")
path_pessoa = ospath.join(directory, "pessoal")
dir_db = ospath.join(directory, "data_db.txt")
email_geral = []

subject_mes = "Aniversariantes do Mês"
subject_dia = "Aniversariante do Dia"
subject_gestor = "Parabenize o aniversariante"
subject_pessoa = "Feliz Aniversário !!!"

DB_MYSQL = "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=" + host_intra + ";DATABASE=db_intranet;USER=" + user_intra + ";PASSWORD=" + password_intra + ""

A1_CG_STATUS_ATIVO = 1
A1_CG_STATUS_INATIVO = 2
A1_CG_STATUS_DESLIGANDO = 3
A1_CG_STATUS_AFASTADO = 4

query_contratos_ativos = """
 SELECT cg.tb_cg_id, cg.tb_cg_nome, cnt.tb_cg_c_id_cg_gestor FROM tb_cadastro_geral AS cg 
 INNER JOIN tb_cg_contrato AS cnt ON cnt.tb_cg_c_id_cg = cg.tb_cg_id
 WHERE cnt.tb_cg_c_status <> 2 AND cg.tb_cg_id IN (
      SELECT cg.tb_cg_id
      FROM tb_cadastro_geral AS cg 
      INNER JOIN tb_cg_contrato AS cnt ON cnt.tb_cg_c_id_cg = cg.tb_cg_id
      WHERE day(cnt.tb_cg_c_data_inicio) = '%d' AND MONTH(cnt.tb_cg_c_data_inicio) = '%d' 
      ORDER BY cg.tb_cg_id) %s
ORDER BY cg.tb_cg_id 
"""
query_todos_contratos_pessoa = """
SELECT cnt.tb_cg_c_id AS id_contrato, cnt.tb_cg_c_data_inicio AS data_inicio, cnt.tb_cg_c_data_fim AS data_fim,
cnt.tb_cg_c_id_cg_gestor as gestor
FROM tb_cg_contrato AS cnt 
WHERE cnt.tb_cg_c_id_cg = %d
ORDER BY cnt.tb_cg_c_data_inicio desc;
"""
index_id_do_colaborador = 0
index_nome_do_colaborador = 1
index_id_do_gestor = 2

query_id_pessoa_by_name = """SELECT cg.tb_cg_nome FROM tb_cadastro_geral AS cg WHERE cg.tb_cg_id='%s'"""


class Pessoa:
    """
    Classe Pessoa
    :atributo login: informa o login de acesso no dominio a1 Ex. "nome.sobrenome"
    :atributo email: informa o email da pessoa no dominio a1 Ex. "nome.sobrenome@a1.com.br"
    :atributo uidNumber: Informa o número uid do usuário no Ldap e no campo tb_cg_id_login da tabela tb_cadastro_geral
    :atributo Nome: Nome completo da pessoa
    :atributo data_nascimento: #Data de nascimento da pessoa
    :atributo cod_area: Código da area simplificado, vem do campo tb_area_grp_cod da tabela tb_areas_grupo
    :atributo is_mes_aniv: variavel Booleana, True para caso ser o mes do aniversário
    :atributo is_dia_aniv: variavel Booleana, True para caso ser o dia do aniversário
    """

    def __init__(self, login, email, uidNumber, Nome, data_aniv, actual_date, cod_area):
        self.__login = login
        self.__email = email
        self.__uidNumber = uidNumber
        self.__Nome = Nome
        self.__data_nascimento = data_aniv
        self.__cod_area = cod_area
        self.__is_mes_aniv = self.is_mes_aniversario(actual_date)
        self.__is_dia_aniv = self.is_dia_aniversario(actual_date)

    def __str__(self):
        return f'Login: {self.__login}, E-mail: {self.__email}, Nome: {self.__Nome}'

    @property
    def login(self):
        return self.__login

    @property
    def email(self):
        return self.__email

    @property
    def uidNumber(self):
        return self.__uidNumber

    @property
    def Nome(self):
        return self.__Nome

    @property
    def data_nascimento(self):
        return self.__data_nascimento

    @property
    def data_nascimento_str(self):
        return self.__data_nascimento.strftime("%d/%m/%Y")

    @property
    def is_mes_aniv(self):
        return self.__is_mes_aniv

    @property
    def is_dia_aniv(self):
        return self.__is_dia_aniv

    @property
    def cod_area(self):
        return self.__cod_area

    @login.setter
    def login(self, login):
        self.__login = login

    @email.setter
    def email(self, email):
        self.__email = email

    @uidNumber.setter
    def uidNumber(self, uidNumber):
        self.__uidNumber = uidNumber

    @Nome.setter
    def Nome(self, Nome):
        self.__Nome = Nome

    @data_nascimento.setter
    def data_nascimento(self, data):
        self.__data_nascimento = data

    @cod_area.setter
    def cod_area(self, cod_area):
        self.__cod_area = cod_area

    @property
    def data_aniver_str(self):
        return str(self.__data_nascimento.day).zfill(2) + "/" + month_to_string(self.__data_nascimento.month)
        pass

    def is_mes_aniversario(self, actual_date):
        if self.__data_nascimento.month == actual_date.month:
            return True
        else:
            return False

    def is_dia_aniversario(self, actual_date):
        if self.is_mes_aniversario(actual_date):
            if self.__data_nascimento.day == actual_date.day:
                return True
        return False


class Query:
    """
    Classe Query
    Classe para abstrair as inserções e seleções no banco de dados
    """

    def __init__(self, con):
        self.__con = connect(con)
        self.__cursor = self.__con.cursor()

    def insert(self, query):
        self.__cursor.execute(query)
        self.__con.commit()
        return True

    def select(self, query):
        self.__cursor.execute(query)
        result = self.__cursor.fetchall()
        return result

    def select_one(self, query):
        self.__cursor.execute(query)
        result = self.__cursor.fetchone()
        if result is None:
            return result
        else:
            return result[0]

    def execute(self, query):
        self.__cursor.execute(query)


def month_to_string(number_of_month):
    dict_month = {1: 'Jan', 2: 'Fev', 3: 'Mar', 4: 'Abr', 5: 'Mai', 6: 'Jun', 7: 'Jul', 8: 'Ago', 9: 'Set', 10: 'Out',
                  11: 'Nov', 12: 'Dez'}
    return dict_month[number_of_month]


def login_to_name(string):
    """
    Função para transformar o login "nome.sobrenome" em "Nome Sobrenome"
    :param string: Recebe o login no dominio a1 "nome.sobrenome"
    :return: Retorna o nome da pessoa como "Nome Sobrenome" ou só "Nome"
    """
    try:
        nome = string.split('.')[0].capitalize()
        sobrenome = string.split('.')[1].capitalize()
        return nome + " " + sobrenome
    except:  # se caso der algum problema, retorna só o primeiro nome
        nome = string.split('.')[0].capitalize()
        return nome

def gera_imagem_gestor(pessoa, gestor_email, time_now):
    """
    A função gera a partir de um template uma mensagem de lembrete para o gestor com a felicitação do funcionario no dia do aníversário
    Função para a partir de uma Class Pessoa, gerar uma imagem com o nome da pessoa completo
    :param pessoa: Class Pessoa é recebida como parametro
    :param gestor: String do nome do gestor
    :param time_now: Data atual em que se deseja gerar a imagem
    """
    terminacao = 'lembrete_gestor'
    img_template_only_name = dir_template_gestor_aniversario_funcionario
    position_y_principal_text = 500
    posicao_data = 200
    color = (86, 86, 86)
    nome_len_max = 20
    # define o número máximo de caracteres

    title_text = pessoa.Nome
    # se o nome da pessoa for maior do que nome_len_max o nome é substituido pelo login da pessoa
    if len(title_text) >= nome_len_max:
        title_text = login_to_name(pessoa.login)

    date_text = pessoa.data_aniver_str

    image = Image.open(img_template_only_name)
    title_font = ImageFont.truetype('tahoma', 80)
    sub_title_font = ImageFont.truetype('tahoma', 60)
    # w_im, h_im são o comprimento e largura da imagem
    w_im, h_im = image.size
    # w_tx, h_tx são o comprimento e largura do retangulo que o texto está inserido
    w_tx, h_tx = title_font.getsize(title_text)

    image_editable = ImageDraw.Draw(image)
    # (w_im - w_tx) / 2 -> centraliza o texto na imagem
    image_editable.text(((w_im - w_tx) / 2, position_y_principal_text), title_text, color, font=title_font)

    
    image_editable.text((posicao_data, h_im - 100), date_text, color, font=sub_title_font)
    # salva a imagem em um determinado diretório e retorna esse diretório em formato de lista
    path_to_save = path_pessoa + f"\\{str(time_now.day)}-{str(time_now.month)}-{str(time_now.year)}-login-{str(pessoa.login)}-{terminacao}.png"
    image.save(path_to_save)

    return gestor_email, [path_to_save]

def gera_imagem_pessoa(pessoa, time_now, aniv_casa=None, anos_de_casa=None):
    """
    A função gera a partir de um template uma mensagem de felicitação individual no dia do aníversário
    Função para a partir de uma Class Pessoa, gerar uma imagem com o nome da pessoa completo
    :param pessoa: Class Pessoa é recebida como parametro
    :param time_now: Data atual em que se deseja gerar a imagem
    """
    # recebe o path
    terminacao = ''
    posicao_data = 200
    color = (255, 255, 255)
    color_year_aniv = (82, 81, 79)
    position_x_text_anos = 725
    position_y_text_anos = 658
    position_y_principal_text = 700
    nome_len_max = 4
    if aniv_casa == 'Gestor':
        terminacao = aniv_casa
        img_template_only_name = dir_template_gestor
        position_y_principal_text = 600
        posicao_data = 60
        color = (86, 86, 86)
        nome_len_max = 20
    elif aniv_casa == 'Pessoa':
        terminacao = aniv_casa
        img_template_only_name = dir_template_aniv_casa
        position_y_principal_text = 580
        posicao_data = 320
        color = (86, 86, 86)
        nome_len_max = 20
    elif aniv_casa == 'Bem-vindo':
        terminacao = aniv_casa
        img_template_only_name = dir_template_bem_vindo
        posicao_data = 60
    else:
        img_template_only_name = dir_template_only_name
        color = (86, 86, 86)
    # define o número máximo de caracteres

    title_text = pessoa.Nome
    # se o nome da pessoa for maior do que nome_len_max o nome é substituido pelo login da pessoa
    if len(title_text) >= nome_len_max:
        title_text = login_to_name(pessoa.login)

    date_text = pessoa.data_aniver_str

    image = Image.open(img_template_only_name)
    title_font = ImageFont.truetype('tahoma', 80)
    sub_title_font = ImageFont.truetype('tahoma', 60)
    # w_im, h_im são o comprimento e largura da imagem
    w_im, h_im = image.size
    # w_tx, h_tx são o comprimento e largura do retangulo que o texto está inserido
    w_tx, h_tx = title_font.getsize(title_text)

    image_editable = ImageDraw.Draw(image)
    # (w_im - w_tx) / 2 -> centraliza o texto na imagem
    image_editable.text(((w_im - w_tx) / 2, position_y_principal_text - 100), title_text, color, font=title_font)

    if aniv_casa == 'Pessoa':
        font_anos_de_casa = ImageFont.truetype('tahoma', 32)
        image_editable.text((position_x_text_anos, position_y_text_anos), str(anos_de_casa), color_year_aniv,
                            font=font_anos_de_casa)
    image_editable.text((posicao_data, h_im - 100), date_text, color, font=sub_title_font)
    # salva a imagem em um determinado diretório e retorna esse diretório em formato de lista
    path_to_save = path_pessoa + f"\\{str(time_now.day)}-{str(time_now.month)}-{str(time_now.year)}-login-{str(pessoa.login)}-{terminacao}.png"
    image.save(path_to_save)

    return pessoa.email, [path_to_save]


def gera_list_pessoas_mes(list_pessoas, time_now):
    """
    Função para criar as figuras a partir do template, função muito parecida com gera_list_pessoas_dia, foi separado
    em duas funções para possiveis atualizações nas imagens e alterações futuras.
    gera_list_pessoas_mes é uma função para rodar uma vez por MÊs gerando uma imagem com o nome de todos os
    aniversáriantes daquele mês
    :param list_pessoas: lista de objetos Pessoa
    :return:é uma lista com o Path da(s) imagem(s) que será anexada no email
    """
    # max_names_in_figure representa o número maximo de nomes que cabem na figura para o tamanho do texto de 40
    max_names_in_figure = 12.0
    list_images = list()
    size_list = len(list_pessoas)
    img = dir_template_all_names
    # number_of_imagens representa quantas imagens vai gerar
    number_of_imagens = math.ceil(size_list / max_names_in_figure)
    # abre a imagem para começar a trabalhar
    imagen_default = Image.open(img)
    # cria-se uma lista de imagens para edição
    for i in range(number_of_imagens):
        list_images.append(imagen_default.copy())

    # definição das areas para montar a figura
    height_default = 800
    w_ini_area_1, w_fin_area_1 = (100, 280)
    w_ini_area_2, w_fin_area_2 = (330, 700)
    w_ini_area_3, w_fin_area_3 = (750, 1000)
    w_total_area_1 = w_fin_area_1 - w_ini_area_1
    w_total_area_2 = w_fin_area_2 - w_ini_area_2
    w_total_area_3 = w_fin_area_3 - w_ini_area_3
    # espaços, em pixels, entre os textos
    h_space = 5

    title_font = ImageFont.truetype('tahoma', 40)
    # cria-se uma lista de pessoas auxiliar para se poder excluir enquanto se percorre o for
    list_pessoas_aux = list_pessoas.copy()
    num_of_images = 0
    list_path = list()

    for image in list_images:
        # ht_index é a altura onde se colocará os textos na imagem, que varia conforme a inserção de novos textos
        ht_index = height_default
        image_editable = ImageDraw.Draw(image)
        # percorre list_p enquanto exclui list_pessoas_aux e atualiza a nova lista a cada nova imagem gerada
        list_p = list_pessoas_aux.copy()
        cont = 0
        for pessoa in list_p:
            # salva informações importantes para gerar a figura
            nascimento = pessoa.data_aniver_str
            nome = login_to_name(pessoa.login)
            area = pessoa.cod_area
            # seleciona-se os tamanhos dos textos que serão inseridos
            w_ns, h_ns = title_font.getsize(nascimento)
            w_nm, h_nm = title_font.getsize(nome)
            w_ar, h_ar = title_font.getsize(area)

            image_editable.text((w_ini_area_1 + (w_total_area_1 - w_ns) / 2, ht_index), nascimento, (86, 86, 86),
                                font=title_font)
            image_editable.text((w_ini_area_2 + (w_total_area_2 - w_nm) / 2, ht_index), nome, (86, 86, 86),
                                font=title_font)
            image_editable.text((w_ini_area_3 + (w_total_area_3 - w_ar) / 2, ht_index), area, (86, 86, 86),
                                font=title_font)
            # calcula uma nova altura para a proxima inserção
            ht_index = ht_index + h_ns + h_space
            cont += 1
            # remove as pessoas da lista conforme insere o nome delas nas imagens
            list_pessoas_aux.remove(pessoa)
            if cont >= int(max_names_in_figure):
                break

        num_of_images += 1
        # salva o path onde a imagem está para retornar a lista com os paths
        image.save(path_mes + f"\\{str(time_now.month)}-{str(time_now.year)}-Num{str(num_of_images)}.png")
        list_path.append(path_mes + f"\\{str(time_now.month)}-{str(time_now.year)}-Num{str(num_of_images)}.png")
    return list_path


def gera_list_pessoas_dia(list_pessoas, time_now):
    """
    Função para criar as figuras a partir do template, função muito parecida com gera_list_pessoas_mes, foi separado
    em duas funções para possiveis atualizações nas imagens e alterações futuras.
    gera_list_pessoas_dia é uma função para rodar todos os dias, gerando uma imagem com o nome de todos os
    aniversáriantes daquele dia
    :param list_pessoas: lista de objetos Pessoa
    :return:é uma lista com o Path da(s) imagem(s) que será anexada no email
    """
    # max_names_in_figure representa o número maximo de nomes que cabem na figura para o tamanho do texto de 40
    max_names_in_figure = 6.0
    list_images = list()
    size_list = len(list_pessoas)
    img = dir_template_all_day
    # number_of_imagens representa quantas imagens vai gerar
    number_of_imagens = math.ceil(size_list / max_names_in_figure)
    imagen_default = Image.open(img)
    # cria-se uma lista de imagens para edição
    for i in range(number_of_imagens):
        list_images.append(imagen_default.copy())
    # definição das areas para montar a figura
    height_default = 980
    w_ini_area_1, w_fin_area_1 = (140, 400)
    w_ini_area_2, w_fin_area_2 = (470, 1110)
    w_ini_area_3, w_fin_area_3 = (1200, 1450)
    w_total_area_1 = w_fin_area_1 - w_ini_area_1
    w_total_area_2 = w_fin_area_2 - w_ini_area_2
    w_total_area_3 = w_fin_area_3 - w_ini_area_3
    # espaços, em pixels, entre os textos
    h_space = 5
    # cria-se uma lista de pessoas auxiliar para se poder excluir enquanto se percorre o for
    list_pessoas_aux = list_pessoas.copy()
    title_font = ImageFont.truetype('tahoma', 60)

    num_of_images = 0
    list_path = list()

    for image in list_images:
        # ht_index é a altura onde se colocará os textos na imagem, que varia conforme a inserção de novos textos
        ht_index = height_default
        image_editable = ImageDraw.Draw(image)
        # percorre list_p enquanto exclui list_pessoas_aux e atualiza a nova lista a cada nova imagem gerada
        list_p = list_pessoas_aux.copy()
        cont = 0
        for pessoa, gestor, gestor_email in list_p:
            # salva informações importantes para gerar a figura
            nascimento = pessoa.data_aniver_str
            nome = login_to_name(pessoa.login)
            area = pessoa.cod_area
            # seleciona-se os tamanhos dos textos que serão inseridos
            w_ns, h_ns = title_font.getsize(nascimento)
            w_nm, h_nm = title_font.getsize(nome)
            w_ar, h_ar = title_font.getsize(area)

            image_editable.text((w_ini_area_1 + (w_total_area_1 - w_ns) / 2, ht_index), nascimento, (86, 86, 86),
                                font=title_font)
            image_editable.text((w_ini_area_2 + (w_total_area_2 - w_nm) / 2, ht_index), nome, (86, 86, 86),
                                font=title_font)
            image_editable.text((w_ini_area_3 + (w_total_area_3 - w_ar) / 2, ht_index), area, (86, 86, 86),
                                font=title_font)
            # calcula uma nova altura para a proxima inserção
            ht_index = ht_index + h_ns + h_space
            cont += 1
            # remove as pessoas da lista conforme insere o nome delas nas imagens
            list_pessoas_aux.remove([pessoa, gestor, gestor_email])
            if cont >= int(max_names_in_figure):
                break
        num_of_images += 1
        # salva o path onde a imagem está para retornar a lista com os paths
        image.save(
            path_dia + f"\\{str(time_now.day)}-{str(time_now.month)}-{str(time_now.year)}-Num{str(num_of_images)}.png")
        list_path.append(
            path_dia + f"\\{str(time_now.day)}-{str(time_now.month)}-{str(time_now.year)}-Num{str(num_of_images)}.png")
    imagen_default.close()
    return list_path


def insert_date(date_str):
    """
    a função recebe a data como parametros ela abre o arquivo dir_db e verifica se a data  ja estava no arquivo
    se estiver, a função não coloca o nome do arquivo
    :param date_str: Data a ser inserida, dado deve ser enviado em formato string YYYY/MM/DD sem o \n
    :return: função retorna um booleano, Caso True a data já estava no banco, caso False a data não estava.
    """
    # tenta abrir o arquivo, caso der um erro ele cria esse arquivo
    try:
        files = open(dir_db, "r+")
    except FileNotFoundError:
        files = open(dir_db, "w+")
    # leitura das linhas do arquivo
    files_names = files.readlines()
    var_ctr = 0
    date_str = date_str + "\n"
    # percorre a lista de datas e compara com a data recebida de parametro, caso forem iguais significa que está no banco
    for data in files_names:
        if data == date_str:
            var_ctr = 1
            break

    if var_ctr == 0:
        # Insere no banco
        files.write(date_str)

    files.close()
    if var_ctr == 1:  # se var_ctr for 1 é porque esse arquivo ja foi para o banco, caso for zero é porque é novo
        return True
    else:
        return False


def select_last_date():
    """
    Seleciona do arquivo de banco a ultima data inserida
    :return: Retorna a ultima data inserida, caso não haja data envia None
    """
    try:
        files = open(dir_db, "r+")
    except FileNotFoundError:
        files = open(dir_db, "w+")
    files_names = files.readlines()

    if files_names:
        files.close()
        return files_names[-1]
    else:
        files.close()
        return None


def is_date_in_db(date_str):
    """
    Função para verificar se date_str recebida como parametro está no arquivo txt usado como banco.
    :param date_str: string de data com a formatação YYYY/MM/DD
    :return: Retorna Booleano Se True a data está no banco, Se False a data não está
    dir_db é variavel global, diz respeito ao caminho absoluto do arquivo utilizado como banco de dados.
    """
    # tenta abrir o arquivo que está em dir_db como "r+", caso o arquivo não exista o programa apresenta o
    # FileNotFoundError que é tratado pelo except abrindo o arquivo no formato "w+"
    try:
        files = open(dir_db, "r+")
    except FileNotFoundError:
        files = open(dir_db, "w+")
    # lê as linhas do arquivo
    files_names = files.readlines()
    # se caso file_name for vazio o programa não entra no if
    if files_names:
        for data in files_names:
            # Caso as datas tanto do arquivo quanto a recebida como paramentro forem iguais, significa que a data que
            # já está no banco
            if datetime.strptime(data[:-1], "%Y/%m/%d") == datetime.strptime(date_str, "%Y/%m/%d"):
                files.close()
                return True
    # retorna False caso a data não esteja no arquivo de banco de dados.
    files.close()
    return False


def email_sender(pnglist, email_to, subject):
    """
    Função para enviar um email contendo uma ou mais imagens anexadas no corpo do email
    :param pnglist: lista de caminhos absolutos para as imagens que serão enviadas pelo email
    :param email_to: Endereço de email para qual o email será direcionado
    :param subject: Mensagem assunto do email
    :return: Sem retorno
    Email_sender é variavel global
    """

    # msg recebe Objeto para poder enviar emails
    msg = EmailMessage()
    msg = MIMEMultipart('related')
    msg['Subject'] = subject
    msg['From'] = Email_sender
    msg['BCC'] = ",".join(email_to)
    list_img = list()
    # for para percorrer pnglist, file contem o caminho absoluto para as imagens que serão anexadas
    index_img = 0
    for file in pnglist:
        with open(file, 'rb') as fp:
            img_data = fp.read()
        list_img.append(img_data)

        # msg.add_attachment(img_data, maintype='image',
        #                    subtype=imghdr.what(None, img_data))
    text = ""
    if list_img:
        for i in range(len(list_img)):
            index_img += 1
            text = text + f"""<br><img src="cid:image{str(index_img)}" width="800"><br>"""

        msg.attach(MIMEText(text, 'html'))
        index_img = 0
        for image in list_img:
            index_img += 1
            msg_img = MIMEImage(image)
            msg_img.add_header('Content-ID', f'<image{str(index_img)}>')
            msg.attach(msg_img)

        # msg.attach(MIMEText(f"""<br><img src="cid:image{str(index_img)}" width="800"><br>""", 'html'))
        # msg_img = MIMEImage(img_data)
        # msg_img.add_header(f'Content-ID{str(index_img)}', f'<image{str(index_img)}>')
        # msg.attach(msg_img)

    # conecta-se ao servidor smtp da a1 na porta 25 para poder enviar os e-mails

    s = smtplib.SMTP('smtp.office365.com', 587)
    s.ehlo()
    s.starttls()
    s.ehlo()
    s.login(Email_sender, password_email_rh)
    try:
        s.send_message(msg)
        s.close()
    except smtplib.SMTPRecipientsRefused:
        return


def is_date_valid(date_str, day=None):
    """
    Função para verifica a data no banco
    se day for igual a None então essa verificação é referente ao Mes caso for diferente de None a verificação engloba
    o dia também

    :param date_str: é a data no formato "YYYY/MM/DD"
    :param day: Parametro de verificação to tipo de verificação, se para dia ou para Mês
    :return: Se a função retorna True significa que naquela data já foi feito o necessario, caso for False então
    precisa-se gerar a(s) figura(s)
    """
    # transforma a data no formato datetime
    date = datetime.strptime(date_str, "%Y/%m/%d")
    # verifica se a data está no arquivo banco
    if is_date_in_db(date_str):
        return True
    # seleciona a ultima data do arquivo banco
    date_db_str = select_last_date()
    if date_db_str:
        date_db = datetime.strptime(date_db_str[:-1], "%Y/%m/%d")
        if day is None:
            # verificação para o Mês
            if (date.year == date_db.year) & (date.month == date_db.month):
                return True
        else:
            # verificação para o dia
            if (date.year == date_db.year) & (date_db.month == date.month) & (date.day == date_db.day):
                return True
    return False


def fluxo_principal(gerado_mes, time_now: datetime, debug=False, email_geral=None, email=EMAIL_DEBUG):
    """
    Função de envio de email para:
        1 - Envia email para todos com os aniversariantes do mes
        2 - Envia email para todos com os aniversariantes do dia
        3 - Envia email para o aniversariante do dia e para o gestor do aniversariante
    :param email_geral:
    :param debug: Bool() Paramentro para se debugar a função
    :param time_now: datetime atual, pode ser usado outras datas alem da now()
    :param gerado_mes: É uma variavel bolleana, caso for True o programa vai gerar a lista de aniversariantes do Mes
    :return: Sem retorno
    """
    actual_month = time_now.month
    actual_day = time_now.day
    debug_email = email if debug else EMAIL_DEBUG
    list_email_geral = [i for i in email_geral if i]

    query_to_month = f"""SELECT 
                                cadastro_geral_pessoa.tb_cg_id AS id, 
                                cadastro_geral_pessoa.tb_cg_nascimento AS data_nascimento, 
                                cadastro_geral_pessoa.tb_cg_nome AS nome,  
                                cadastro_geral_gestor.tb_cg_nome AS gestor,  
                                cadastro_geral_gestor.tb_cg_email_a1 AS gestor_email
                            FROM tb_cadastro_geral AS cadastro_geral_pessoa 
                        INNER JOIN tb_cg_contrato AS contrato ON cadastro_geral_pessoa.tb_cg_id = contrato.tb_cg_c_id_cg
                        LEFT JOIN tb_cadastro_geral AS cadastro_geral_gestor ON contrato.tb_cg_c_id_cg_gestor = cadastro_geral_gestor.tb_cg_id 
                        WHERE 
                                contrato.tb_cg_c_status <> 2 
                            AND MONTH(cadastro_geral_pessoa.tb_cg_nascimento) = {actual_month}"""

    query_to_day = query_to_month + f""" AND DAY(cadastro_geral_pessoa.tb_cg_nascimento) = {actual_day}"""
    mysql_conn = Query(DB_MYSQL)
    list_mes = []
    list_person_mes = []

    # region Envia lista de aniversariantes do mes para todos
    if not gerado_mes:
        list_mes = mysql_conn.select(query_to_month)

        for id, birth, nome_colaborador, gestor, gestor_email in list_mes:
            result_person_sch = person_schedule_aniver(id)

            if result_person_sch is True or result_person_sch is None:
                pessoa_gerada = generate_person(id, birth, time_now)
            else:
                continue

            if not pessoa_gerada:
                email_sender([dir_template_Erro], [email_ti],
                            f"Não foi possivel contabilizar a pessoa {nome_colaborador} com id na intranet {id} pois o UID na tabela cadastro geral não corresponde à um registro no LDAP")
                continue

            list_person_mes.append(pessoa_gerada)
            list_person_mes.sort(key=lambda Pessoa: Pessoa.data_aniver_str)
        
        list_mes = gera_list_pessoas_mes(list_person_mes, time_now)
        if list_mes:
            if debug:
                email_sender(list_mes, [debug_email], subject_mes)
            else:
                email_sender(list_mes, list_email_geral, subject_mes)

    # endregion

    # region Envia email dos aniversariantes do dia para todos
    list_person_dia = []
    pessoa_list = []
    list_dia = mysql_conn.select(query_to_day)
    for id, birth, nome_colaborador, gestor, gestor_email in list_dia:
        result_person_sch = person_schedule_aniver(id)

        if result_person_sch is True or result_person_sch is None:
            pessoa_gerada = generate_person(id, birth, time_now)
        else:
            continue

        if not pessoa_gerada:
            email_sender([dir_template_Erro], [email_ti],
                         f"Não foi possivel contabilizar a pessoa {nome_colaborador} com id na intranet {id} pois o UID na tabela cadastro geral não corresponde à um registro no LDAP")
            continue

        list_person_dia.append([pessoa_gerada, gestor, gestor_email])
        list_person_dia.sort(key=lambda pessoa: pessoa[0].data_aniver_str)

    list_dia = gera_list_pessoas_dia(list_person_dia, time_now)
    if list_dia:
        if debug:
            email_sender(list_dia, [debug_email], subject_dia)
        else:
            email_sender(list_dia, list_email_geral, subject_dia)

    # endregion

    # region Envia email de aniversario para a pessoa que faz aniversario e para o gestor
    for pessoa, gestor, gestor_email in list_person_dia:
        
        email_pessoa, imagem_pessoa = gera_imagem_pessoa(pessoa, time_now)

        if not gestor_email:
            gestor_email = email_rh_sede

        imagem_gestor = gera_imagem_gestor(pessoa, gestor_email, time_now)
        pessoa_list.append([email_pessoa, imagem_pessoa, gestor_email, imagem_gestor[1]])
        

    for email_pessoa, imagem_pessoa, gestor_email, imagem_gestor in pessoa_list:
        list_email_pessoa = list()
        if email_pessoa:
            list_email_pessoa.append(email_pessoa)
        else:
            list_email_pessoa.append(email_rh_sede)

        if list_email_pessoa:
            if debug:
                email_sender(imagem_pessoa, [debug_email], subject_pessoa)
            else:
                email_sender(imagem_pessoa, list_email_pessoa, subject_pessoa)


        list_email_gestor = list()
        list_email_gestor.append(email_rh_sede)
        if gestor_email:
            list_email_gestor.append(gestor_email)
        
        if list_email_gestor:
            if debug:
                email_sender(imagem_gestor, [debug_email], subject_gestor)
            else:
                email_sender(imagem_gestor, list_email_gestor, subject_gestor)
    # endregion

def person_schedule_aniver(id_cg, work=False):
    """
    Função para verificar se o funcionário está dentro da lista de aniversários de casa e setado para receber esses
    emails
    :param id_cg: id da tabela cadastro geral da intranet
    :return: None se caso usuário não estiver na tabela, False caso ele esteja setado para receber os emails,
    str() com a data do aniversário  para o caso de a data de aniversário estar setada de uma forma diferente do que na intranet
    """
    obj_aniv_sc = TbAniverSchedule.objects.filter(tb_an_sc_id_person__tb_per_id_cg=id_cg)
    if obj_aniv_sc.exists():
        obj_aniv_sc = obj_aniv_sc[0]
        if not work:
            if obj_aniv_sc.tb_an_sc_send_aniv:  # se caso o usuário está contabilizado para receber email
                if obj_aniv_sc.tb_an_sc_send_consider_aniv:  # se caso a data de aniversário esteja setada para a da do a1hub
                    return obj_aniv_sc.tb_an_sc_send_consider_time
                else:
                    return True
            else:
                return False
        else:
            if obj_aniv_sc.tb_an_sc_send_aniv_work:  # se caso o usuário está contabilizado para receber email
                if obj_aniv_sc.tb_an_sc_send_consider_aniv_work:  # se caso a data de aniversário esteja setada para a da do a1hub
                    return obj_aniv_sc.tb_an_sc_send_consider_time_work
                else:
                    return True
            else:
                return False
    else:
        return None


def generate_person(id_cg, birthday, time_now: datetime):
    """
    Função responsável por a partir de um  tb_cg_id de uma determinada pessoa, pegar a area, o nome e a area
    :param id_cg: int() id da intranet da tabela tb_cadastro_geral
    :param birthday: data de aniversário
    :param time_now: datetime() data em que se comparará para veririficar se o aniversário ocorreu
    :return:
    """
    query = f"""
                    SELECT DISTINCT tb_cg_nome, tb_cg_id_login,  LEFT( 
                    CASE 
                        WHEN AR.tb_area_descricao LIKE '%ENP-ENG%'
                        THEN 'PROCESSO'
                        WHEN AR.tb_area_descricao LIKE '%GERANCIAMENTO%'
                        THEN 'GERENCIAMENTO'
                        WHEN AR.tb_area_descricao LIKE '%PMO-CONT%'
                        THEN 'CTRL-DOC'
                        WHEN AR.tb_area_descricao LIKE '%PMO-PLAN%'
                        THEN 'PLANEJAMENTO'
                       WHEN INSTR(
                           left(AR.tb_area_descricao,
                               CASE 
                                   WHEN INSTR(AR.tb_area_descricao, ' (')  = 0 THEN 14
                                   ELSE INSTR(AR.tb_area_descricao, ' (')  
                               END), ' E ') <> 0
                       THEN CONCAT_WS('-',LEFT(AR.tb_area_descricao,3),
                           mid(AR.tb_area_descricao,INSTR(AR.tb_area_descricao,' E ' )+3, 5))
                       WHEN INSTR(
                           left(AR.tb_area_descricao,
                               CASE 
                                   WHEN INSTR(AR.tb_area_descricao, ' (')  = 0 THEN 14
                                   ELSE INSTR(AR.tb_area_descricao, ' (')  
                               END), ' DE ') <> 0
                       THEN CONCAT_WS('-',LEFT(AR.tb_area_descricao,3),
                           mid(AR.tb_area_descricao,INSTR(AR.tb_area_descricao,' DE ' )+4, 5))

                       WHEN INSTR(
                           left(AR.tb_area_descricao,
                               CASE 
                                   WHEN INSTR(AR.tb_area_descricao, ' (')  = 0 THEN 14
                                   ELSE INSTR(AR.tb_area_descricao, ' (')  
                               END), '-') <> 0
                       THEN CONCAT_WS('-',LEFT(AR.tb_area_descricao,3),
                           mid(AR.tb_area_descricao,INSTR(AR.tb_area_descricao,'-' )+1, 5))

                       WHEN INSTR(
                           left(AR.tb_area_descricao,
                               CASE 
                                   WHEN INSTR(AR.tb_area_descricao, ' (')  = 0 THEN 14
                                   ELSE INSTR(AR.tb_area_descricao, ' (')  
                               END), ' / ') <> 0
                       THEN CONCAT_WS('-',LEFT(AR.tb_area_descricao,3),
                           mid(AR.tb_area_descricao,INSTR(AR.tb_area_descricao,'/' )+ 2, 5))

                       ELSE 
                           left(AR.tb_area_descricao,
                               CASE 
                                   WHEN INSTR(AR.tb_area_descricao, ' (')  = 0 THEN 11
                                   ELSE INSTR(AR.tb_area_descricao, ' (')  
                               END)

                    END, 9) AS area_
                    FROM tb_cadastro_geral AS CG 
                        JOIN tb_cg_contrato AS contrato 
                        ON CG.tb_cg_id = contrato.tb_cg_c_id_cg 
                        JOIN tb_areas AS AR 
                        ON contrato.tb_cg_c_id_area = AR.tb_area_id 
                        JOIN tb_areas_grupo AS AG
                        ON AR.tb_area_id_areas_grp = AG.tb_area_grp_id
                    WHERE tb_cg_id = {id_cg} AND contrato.tb_cg_c_status <> 2
                    ORDER BY area_"""
    mysql_conn = Query(DB_MYSQL)
    person_aux = mysql_conn.select(query)

    server = Server('ad.a1.ind.br', 3268)
    conn = Connection(server, 'CN=intranet,OU=Sistemas,OU=A1,DC=ad,DC=a1,DC=ind,DC=br', 'Intranet%..')
    conn.bind()

    if person_aux:
        person_aux = person_aux[0]
        name, id_ldap, area = person_aux
        person = None
        if id_ldap:

            conn.search(
                search_base='CN=Users,DC=ad,DC=a1,DC=ind,DC=br',
                search_filter=f'(&(uidNumber={id_ldap}))',
                attributes=['uidnumber', 'userPrincipalName', 'name', 'displayName', 'mail']
            )
            if len(conn.entries) == 0:
                conn.search(
                    search_base='OU=UsersFab,OU=A1,DC=ad,DC=a1,DC=ind,DC=br',
                    search_filter=f'(&(uidNumber={id_ldap}))',
                    attributes=['uidnumber', 'userPrincipalName', 'name', 'displayName', 'mail']
                )

            if len(conn.entries) != 0:
                uidN = 0
                user_mail = None
                login = None

                for entry2 in conn.entries:
                    uidN = entry2.uidnumber.values[0]
                    user_mail = entry2.userPrincipalName.values[0]
                    login = entry2.name.values[0]
                    name = entry2.displayName.values[0]
                person = Pessoa(login, user_mail, uidN, name, birthday, time_now, area)
        else:
            login = str(name).split(' ')
            if len(login) >= 2:
                login = f'{login[0]}.{login[1]}'
            else:
                login = f'{login[0]}'
            person = Pessoa(login, None, None, name, birthday, time_now, area)
        return person

    else:
        return None


@shared_task(bind=True, name='geral.aniver')
def main(self, time_use=None, debug=False, email=EMAIL_DEBUG):
    """
    Função que tem o corpo principal de funcionamento
    :param self: padrão da task
    :param time_use: string() no formato dia-mes-ano separada por "-"
    :param debug: se debug=True função não envia emails para todos usuários
    :return: str()
    """
    # Bloqueio para ambiente de desenvolvimento
    if DEVEL == 'dev':
        return "Função bloqueada em ambiente de desenvolvimento"

    position_day = 0
    position_month = 1
    position_year = 2

    if time_use is not None:
        time_use = str(time_use).split('-')
        if not len(time_use) == 3: # esse 3 representa o número de posições para data dia-mes-ano
            return "Houve um problemacom a data enviada "
        else:
            time_now = datetime(int(time_use[position_year]), int(time_use[position_month]), int(time_use[position_day]), 0, 0, 0, 0, pytz.UTC)
    else:
        time_now = datetime.now()
        
    email_geral.extend(generate_email_list())
    if not is_date_valid(time_now.strftime("%Y/%m/%d"), True):
        fluxo_principal(is_date_valid(time_now.strftime("%Y/%m/%d")), time_now, debug, email_geral, email)
        aniversariantes_casa(time_now, debug, email)
        insert_date(str(time_now.year) + "/" + str(time_now.month) + "/" + str(time_now.day))
        return f"fez  time_now = {time_now.strftime('%Y/%m/%d')} time_banco = `{select_last_date()}"
    else:
        return f"não fez time_now = {time_now.strftime('%Y/%m/%d')} time_banco = `{select_last_date()}"

def get_all_exceptions_aniver_work():
    """
    Gera lista com todos os ids que são exceções a serem consideradas na data de aniversário de casa
    :return: list() lista com os ids de cadastro geral na intranet
    """
    list_all_aniv = TbAniverSchedule.objects.filter(tb_an_sc_id_person__tb_per_status=True,
                                                    tb_an_sc_send_aniv_work=True, tb_an_sc_send_consider_aniv_work=True)
    list_ids_cg = list()
    for obj in list_all_aniv:
        id_cg = obj.tb_an_sc_id_person.tb_per_id_cg
        if id_cg is not None:
            list_ids_cg.append(id_cg)

    return list_ids_cg


def get_date_person_aniv_schedule(id_cg):
    """
    Função para atravez do id_cg retornar o aniversário de trabalho que foi setado no banco
    :param id_cg: str() id da tabela cadastro geral da intranet
    :return: datetime() com a data que foi setada para ser o aniversário de casa
    """
    obj_aniv_sche = TbAniverSchedule.objects.filter(tb_an_sc_id_person__tb_per_id_cg=id_cg)
    obj_aniv_sche = obj_aniv_sche[0]
    return obj_aniv_sche.tb_an_sc_send_consider_time_work


def aniversariantes_casa(time_now: datetime, debug=False, email=EMAIL_DEBUG):
    """
    Função para enviar emails para os aniversáriantes de casa e também para envio de email para avisar o gestor
    :param time_now: datetime() data em que se comparará para veririficar se o aniversário ocorreu
    :param debug: bool() paramentro de teste que direcionará os emails para o email de debug
    :return: str() String para informar o sucesso da tarefa
    """
    list_aniv_casa = list()
    mysql_conn = Query(DB_MYSQL)
    debug_email = email if debug else EMAIL_DEBUG

    all_exc_aniv_work = [str(i) for i in get_all_exceptions_aniver_work()]
    if not all_exc_aniv_work:
        query_req = ''
    else:
        query_req = f"AND cg.tb_cg_id NOT IN ({','.join(all_exc_aniv_work)})"

    list_colaborador_contrato_ativo = mysql_conn.select(query_contratos_ativos % (time_now.day, time_now.month, query_req))

    for colaborador in list_colaborador_contrato_ativo:
        list_contratos_colaborador = mysql_conn.select(
            query_todos_contratos_pessoa % colaborador[index_id_do_colaborador])
        data_inicial = None
        data_final = None
        id_gestor = None
        for id_contrato, dt_inicial, dt_final, id_gest in list_contratos_colaborador:
            id_gestor = colaborador[index_id_do_gestor]
            if data_final is None:
                data_inicial = dt_inicial
                data_final = time_now.date()
            else:
                if dt_final:
                    delta_data_contratos = data_inicial - dt_final
                    if delta_data_contratos <= timedelta(days=31):
                        data_inicial = dt_inicial
                    else:
                        break
                else:
                    continue
        delta_data_contratos = data_final - data_inicial
        list_aniv_casa.append(
            (generate_person(colaborador[index_id_do_colaborador], data_inicial, time_now), delta_data_contratos,
             generate_person(id_gestor, data_inicial, time_now)))
    list_aniv_casa.extend(list_exceptions_aniversario_casa(time_now))
    for colaborador, dias_de_casa, gestor in list_aniv_casa:
        if not colaborador:
            continue
        if colaborador.is_dia_aniv:

            if dias_de_casa != timedelta(0):
                email_colaborador, imag_path_gestor = gera_imagem_pessoa(colaborador, time_now, aniv_casa='Gestor',
                                                                         anos_de_casa=int(dias_de_casa.days / 365))
                email_colaborador, imag_path = gera_imagem_pessoa(colaborador, time_now, aniv_casa='Pessoa',
                                                                  anos_de_casa=int(dias_de_casa.days / 365))
                if not debug:
                    if email_colaborador:
                        email_sender(imag_path, [email_colaborador], "Parabéns! Aniversário na A1.")
                    list_email_send = [email_rh_sede]
                    if gestor.email:
                        list_email_send.append(gestor.email)
                    email_sender(imag_path_gestor, list_email_send, "Parabenize o colaborador!")

                else:
                    print(gestor.email, email_colaborador)
                    email_sender(imag_path, [debug_email], str(colaborador.Nome))
                    email_sender(imag_path_gestor, [debug_email], str(gestor.email))
            else:
                email_colaborador, imag_path_bem_vindo = gera_imagem_pessoa(colaborador, time_now,
                                                                            aniv_casa='Bem-vindo',
                                                                            anos_de_casa=int(dias_de_casa.days / 365))
                if debug:
                    if email_colaborador:
                        print(gestor.email, email_colaborador)
                        email_sender(imag_path_bem_vindo, [debug_email], str(colaborador.Nome))
                else:
                    if email_colaborador:
                        email_sender(imag_path_bem_vindo, [email_colaborador], str(colaborador.Nome))

    return f"Finalizado Data: {time_now.strftime('%d/%m/%Y')}"


def list_exceptions_aniversario_casa(date_now: datetime):
    """
    Função para criar lista com as datas de aniversáriantes que são exceções
    :param date_now: datetime() data em que se comparará para veririficar se o aniversário ocorreu
    :return: list() lista com os aniversariantes
    """
    list_ids_cgs = get_all_exceptions_aniver_work()
    mysql_conn = Query(DB_MYSQL)
    list_aniv_except = list()
    for id_cg in list_ids_cgs:
        date_aniv_work = get_date_person_aniv_schedule(id_cg)
        if (date_now.month == date_aniv_work.month) and (date_now.day == date_aniv_work.day):  # é aniversário de casa
            name = mysql_conn.select(query_id_pessoa_by_name % id_cg)[0]
            list_contratos_colaborador = mysql_conn.select(query_todos_contratos_pessoa % id_cg)
            for id_contrato, dt_inicial, dt_final, id_gest in list_contratos_colaborador:
                delta_time_aniv = date_now - date_aniv_work
                list_aniv_except.append(
                    (generate_person(id_cg, date_aniv_work, date_now), delta_time_aniv,
                     generate_person(id_gest, date_aniv_work, date_now)))
                break
    return list_aniv_except


@shared_task(bind=True, name='geral.update_table_aniv_schedule')
def update_table_aniv_schedule(self):
    """
    Função para fazer um update de novos usuários na tabela de TbAniverSchedule para registrar se será mandado para
    esse individou ou não
    :param self: vem do decorator
    :return: Str() informações dos usuários cadqstrados em AniverSchedule
    """
    string_result = str()
    list_active_person = TbPerson.objects.filter(tb_per_status=True)
    for per in list_active_person:
        per_sch = TbAniverSchedule.objects.filter(tb_an_sc_id_person=per)
        if not per_sch.exists():
            obj_sch = TbAniverSchedule(tb_an_sc_id_person=per,
                                       tb_an_sc_send_aniv=True,
                                       tb_an_sc_send_aniv_work=True,
                                       tb_an_sc_send_consider_aniv=False,
                                       tb_an_sc_send_consider_aniv_work=False)
            obj_sch.save()
            string_result += f'{per}'

    return string_result


def generate_email_list():
    """
    Função para gerar lista de emails geral onde são retirado as pessoas que não vão receber
    :return: list() lista de emails
    """
    email_ger = [f'{sch.tb_an_sc_id_person.tb_per_id_ldap}@a1.com.br' for sch in TbAniverSchedule.objects.filter(tb_an_sc_id_person__tb_per_status=True, tb_an_sc_send_aniv=True, tb_an_sc_id_person__tb_per_id_ldap__isnull=False, tb_an_sc_id_person__tb_per_id_ldap__gt='')]
    return email_ger
