"""
Criado em Qua Mar 17 13:04:00 2021

Cálculo da espessura de parede de tubulações devido à pressão interna ou,
cálculo da pressão máxima suportada pela tubulação de espessura conhecida.
Referência: ASME B31.3 - 2018
"""
import pyodbc
from numpy import interp
from natsort import natsorted
from .models import *


def lista_nps():
    # Método que cria a lista de nps que deve ser apresentada no front-end.
    # Foi escolhido para puxar os dados da tabela tb_b36_10 pois essa tem um maior conjunto de diâmetros.

    lista = []
    for item in tb_calcv_b36_10.objects.values('nps').distinct():
        lista.append(item['nps'])
    nps = {
        '1/8': 0.125,
        '1/4': 0.25,
        '3/8': 0.375,
        '1/2': 0.5,
        '3/4': 0.75,
        '1 1/4': 1.25,
        '1 1/2': 1.5,
        '2 1/2': 2.5,
        '3 1/2': 3.5,
        }
    n = 0
    for d in lista:
        if d.is_integer():
            lista[n] = int(lista[n])
        else:
            for chave, valor in nps.items():
                if valor == d:
                    lista[n] = chave
                    break
        n += 1

    lista_nps = [str(n) for n in lista]
    return lista_nps

def lista_materiais_e_obs_flanges():
    # Método que cria a lista de materiais que deve ser apresentada no front-end e observações para os flanges.
    dados_mat, dados_fabricacao, dados_flange = [], [], []
    for item in tb_calcv_a_1m.objects.values('spec', 'grau', 'material').distinct():
        dados_mat += [(item['spec'], item['grau'], item['material'])]

    for item in tb_calcv_a_1a_1b.objects.values():
        dados_fabricacao += [(item['spec'], item['description'], item['coef_e'])]

    for item in tb_calcv_b16_5_materiais.objects.values('material', 'n1_t', 'n2_t', 'n3_t', 'n4_t'):
        dados_flange += [(item['material'], item['n1_t'], item['n2_t'], item['n3_t'], item['n4_t'])]

    lista_materiais_tub, lista_materiais_flange, obs_flanges = [], [], []
    dados_materiais = sorted(dados_mat)

    for material in dados_materiais:
        for fabric in dados_fabricacao:
            if material[0] == fabric[0]:
                d = (material[2], fabric[1])
                lista_materiais_tub.append(d)

    lista_m_flange = []
    lista_m_flange += [n[0] for n in dados_flange]
    lista_materiais_flange = sorted(lista_m_flange)  # Ordena os os materiais do flange em ordem alfabética

    # Verifica se há pelo menos uma observação para cada material, se existe adiciona o material como
    # chave e a(s) observação(oes) como valor(es) no dicionário.
    obs_flanges = {}
    for linha in dados_flange:
        for coluna in range(1, 5, 1):
            if linha[coluna]:
                obs_flanges.update({linha[0]: [linha[s] for s in range(1, 5, 1) if linha[s] != ""]})

    return lista_materiais_tub, lista_materiais_flange, obs_flanges


def lista_norma_tubo_schs():
    # Método que cria a lista de norma dimensional do tubo que deve ser apresentada no front-end.
    # Método que cria a lista de SCH (B36.19) do tubo que deve ser apresentada no front-end.
    # Método que cria a lista de SCH (B36.10) do tubo que deve ser apresentada no front-end.
    # Método que cria a lista de SCH (MM) do tubo que deve ser apresentada no front-end.

    dados_b36_10 = []
    dados_b36_19 = []
    dados_mm = []

    lista_norma_tubo = ['ASME B36.10', 'ASME B36.19', 'MM']

    for item in tb_calcv_b36_19.objects.values('sch').distinct():
        dados_b36_10.append(item['sch'])
    
    lista_sch_b36_19 = ['Sugestão da ferramenta']
    lista = natsorted(dados_b36_10)
    lista_sch_b36_19 += lista

    for item in tb_calcv_b36_10.objects.values('sch').distinct():
        dados_b36_19.append(item['sch'])
    
    lista_sch_b36_10 = ['Sugestão da ferramenta']
    lista_0 = natsorted([sch for sch in dados_b36_19 if 'mm' not in sch])
    lista_1 = natsorted([sch for sch in dados_b36_19 if 'mm' in sch])
    lista_sch_b36_10 += lista_0 + lista_1

    for item in tb_calcv_mm.objects.values('sch').distinct():
        dados_mm.append(item['sch'])

    lista_sch_mm = ['Sugestão da ferramenta']
    lista = natsorted(dados_mm)
    lista_sch_mm += lista
    lista_sch_mm = natsorted(dados_mm)

    lista_norma_sch = {
        'ASME B36.10': lista_sch_b36_10,
        'ASME B36.19': lista_sch_b36_19,
        'MM': lista_sch_mm,
    }

    return lista_norma_sch
   

def lista_norma_flange():
    # Método que cria a lista de norma do flange que deve ser apresentada no front-end.
    lista_norma_flange = ['ASME B16.5']
    return lista_norma_flange

def lista_classe_pressao():
    # Método que cria a lista de classe de pressão que deve ser apresentada no front-end.
    dados = []
    for item in tb_calcv_b16_5_tabelas.objects.values('classe').distinct():
        dados.append(int(item['classe']))
    
    lista_classe_pressao = ['Sugestão da ferramenta']
    lista_classe_pressao += dados
    return lista_classe_pressao


class A1PressaoInterna:

    """
    Para fazer o cáluclo utiliza-se a equação 3a da norma B31.3 modificada:
    
    P = (2 t S E W) / (D - 2 t Y)

    t: Espessura reduzida (descontado a tolerância de fabricação e espessura de corrosão)
    D: Diâmetro externo do tubo
    S: Tensão admissível do material
    E: Fator de qualidade
    W: Fato de redução da resistência da junta de solda
    Y: Coeficiente da tabela 304.1.1 (ASME B31.3)
    """

    def __init__(self, nps1, nps2, temperatura, pressao, espessura_corrosao, **kwargs):
        self.norma_dimensional = kwargs.get('norma_dimensional').strip() if kwargs.get('norma_dimensional') else None
        self.norma_flange = kwargs.get('norma_flange').strip() if kwargs.get('norma_flange') else None
        self.classe_pressao_entrada = kwargs.get('classe_pressao')
        self.material = kwargs.get('material')
        self.nps1_entrada = nps1.strip()
        self.nps1_convertido = 0
        self.nps2_entrada = nps2.strip()
        self.nps2_convertido = 0
        self.sch_entrada = kwargs.get('sch').strip() if kwargs.get('sch') else None
        self.temperatura = temperatura
        self.pressao = pressao
        self.espessura_corrosao = espessura_corrosao
        self.material_flange = kwargs.get('material_flange')

        # Variáveis auxiliares para fazer o cálculo da faixa de aplicação
        self.pmta_flange = 0
        self.classe_pressao_escolhida = 0
        self.pmta_tubo = 0
        self.sch_escolhido = 0
        # Variáveis auxiliares para fazer o cálculo da faixa de aplicação

    @staticmethod
    def conexao_banco():
        # Método que faz a conexão com o banco de dados
        conexao = pyodbc.connect('DRIVER={MySQL ODBC 8.0 ANSI Driver};'
                                 'SERVER=127.0.0.1;'
                                 'DATABASE=db_espessura;'
                                 'UID=root;'
                                 'PWD=123;')
        return conexao

    def lista_nps(self, verificacao_sch=False):
        # Método que cria a lista de nps que deve ser apresentada no front-end.
        # Foi escolhido para puxar os dados da tabela tb_b36_10 pois essa tem um maior conjunto de diâmetros.
        conn = self.conexao_banco()
        try:
            with conn.cursor() as cursor:
                sql1 = 'SELECT distinct tb_b36_10_nps FROM db_espessura.tb_b36_10'
                cursor.execute(sql1)
                dados = cursor.fetchall()

                lista = [n[0] for n in dados]

                nps = {
                    '1/8': 0.125,
                    '1/4': 0.25,
                    '3/8': 0.375,
                    '1/2': 0.5,
                    '3/4': 0.75,
                    '1 1/4': 1.25,
                    '1 1/2': 1.5,
                    '2 1/2': 2.5,
                    '3 1/2': 3.5,
                    }

                n = 0
                for d in lista:
                    if d.is_integer():
                        lista[n] = int(lista[n])
                    else:
                        for chave, valor in nps.items():
                            if valor == d:
                                lista[n] = chave
                                break
                    n += 1

                lista_nps = [str(n) for n in lista]

                if verificacao_sch:
                    # retorna a lista com os valores dos diâmetros como float
                    return [n[0] for n in dados]

                return lista_nps

        except ValueError as error:
            return error
        finally:
            conn.close()

    def carrega_dados_tubo(self, conn, faixa_aplicacao=False):
        # Método para carregar os dados da tubulação
        try:
            with conn.cursor() as cursor:

                # Carrega os dados da tubulação - Tab - A1M da B31.3
                sql1 = 'SELECT * FROM db_espessura.tb_a_1m WHERE tb_a1m_material = ?'
                cursor.execute(sql1, self.material['material'])
                dados_tubulacao = cursor.fetchall()

                if not dados_tubulacao:
                    raise Exception('Material de tubo não encontrado no banco de dados.')

                if self.sch_entrada != 'Sugestão da ferramenta' or faixa_aplicacao:
                    # Se o usuário informou o SCH puxa-se os dados para o cálculo com o SCH informado.
                    # Carrega os dados dimensionais da tubulação - ASME B36.10M, ASME B36.19M, MM.
                    if self.norma_dimensional == 'ASME B36.10':
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_10 where tb_b36_10_sch = ? and tb_b36_10_nps between %s and %s' % (self.nps1_convertido, self.nps2_convertido)
                        cursor.execute(sql2, self.sch_escolhido)
                        dados_tubulacao_dimensional = cursor.fetchall()

                        if not dados_tubulacao_dimensional:
                            raise Exception('Dados dimensionais para o tubo não encontrados no banco de dados. Por favor revise a faixa de diâmetros ou o SCH.')

                    elif self.norma_dimensional == 'ASME B36.19':
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_19 where tb_b36_19_sch = ? and tb_b36_19_nps between %s and %s' % (self.nps1_convertido, self.nps2_convertido)
                        cursor.execute(sql2, self.sch_escolhido)
                        dados_tubulacao_dimensional = cursor.fetchall()

                    else:
                        sql2 = 'SELECT * FROM db_espessura.tb_mm where tb_mm_sch = ? and tb_mm_nps between %s and %s' % (self.nps1_convertido, self.nps2_convertido)
                        cursor.execute(sql2, self.sch_escolhido)
                        dados_tubulacao_dimensional = cursor.fetchall()

                    if not dados_tubulacao_dimensional:
                        raise Exception('Dados dimensionais para o tubo não encontrados no banco de dados. Por favor revise a faixa de diâmetros ou o SCH.')

                else:
                    # Caso o usuário escolha 'Sugestão da ferramenta' puxa-se os dados para calcular o tubo com SCH
                    # ideal nas condições de trabalho informada.
                    # Carrega os dados dimensionais da tubulação - ASME B36.10M, ASME B36.19M ou MM - em um dicionário
                    # que tem o SCH como chave.
                    dados_tubulacao_dimensional = {}
                    if self.norma_dimensional == 'ASME B36.10':
                        # Carrega todos os SCHs (ASME B36.10) disponíveis no banco de dados para a faixa de diâmetro
                        # informada.
                        # Criará um dicionário tendo os SCHs como chaves.
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_10 where tb_b36_10_nps between %s and %s' % (self.nps1_convertido, self.nps2_convertido)
                        cursor.execute(sql2)
                        dados = cursor.fetchall()

                        if not dados:
                            raise Exception('Dados dimensionais para o tubo não encontrados no banco de dados. Por favor revise a faixa de diâmetros.')

                        for dado in dados:
                            # Percorre todos os dados retirados do banco de dados.
                            if not dados_tubulacao_dimensional.get(dado[1]):
                                # Verifica se a chave já existe no dicionário. Caso não exista, cria-se a chave.
                                dados_tubulacao_dimensional[dado[1]] = [dado]
                            else:
                                dados_tubulacao_dimensional[dado[1]] += [dado]

                    elif self.norma_dimensional == 'ASME B36.19':
                        # Carrega todas os SCHs (ASME B36.19) disponíveis no banco de dados para a faixa de diâmetro
                        # informada.
                        # Variáveis que serão usadas para separar os dados por SCH.
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_19 where tb_b36_19_nps between %s and %s' % (self.nps1_convertido, self.nps2_convertido)
                        cursor.execute(sql2)
                        dados = cursor.fetchall()

                        if not dados:
                            raise Exception('Dados dimensionais para o tubo não encontrados no banco de dados. Por favor revise a faixa de diâmetros.')

                        for dado in dados:
                            # Percorre todos os dados retirados do banco de dados.
                            if not dados_tubulacao_dimensional.get(dado[1]):
                                # Verifica se a chave já existe no dicionário. Caso não exista, cria-se a chave.
                                dados_tubulacao_dimensional[dado[1]] = [dado]
                            else:
                                # Alimenta o dicionário com os dados complementares para cada SCH
                                dados_tubulacao_dimensional[dado[1]] += [dado]

                # Carrega coeficientes E
                sql4 = 'SELECT tb_a_e FROM db_espessura.tb_a_1a_1b where tb_a_spec = ? and tb_a_description = ?'
                cursor.execute(sql4, dados_tubulacao[0][0], self.material['fabricacao'])
                coef_e = cursor.fetchall()

                # Carrega coeficientes W
                sql5 = 'SELECT tb_cw_temperatura, tb_cw_w FROM db_espessura.tb_coeficiente_w where tb_cw_steel_group = ?'
                cursor.execute(sql5, dados_tubulacao[0][4])
                dados_coef_w = cursor.fetchall()

                if 'seamless' in self.material['fabricacao'].lower() or 'smls' in self.material['fabricacao'].lower():
                    # Verifica se o tubo é sem costura, caso positivo o coeficiente é 1
                    for w in range(len(dados_coef_w)):
                        dados_coef_w[w][1] = 1

                # Carrega coeficientes Y
                sql6 = 'SELECT * FROM db_espessura.tb_coeficiente_y where tb_cy_material = ?'
                cursor.execute(sql6, dados_tubulacao[0][3])
                dados_coef_y = cursor.fetchall()

                if not (dados_tubulacao and dados_tubulacao_dimensional and coef_e and dados_coef_w and dados_coef_y):
                    raise Exception('Dados da tubulução não encontrados no banco de dados.')

                return dados_tubulacao, dados_tubulacao_dimensional, coef_e[0][0], dados_coef_w, dados_coef_y

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def carrega_dados_flange(self, conn, faixa_aplicacao=False):
        # Método para carregar os dados do flange
        try:
            with conn.cursor() as cursor:

                if self.norma_flange == 'ASME B16.5':
                    # Carrega a tabela de referência para o flange de material dado pelo usuário
                    sql1 = 'SELECT tb_b16_5_m_tabela FROM db_espessura.tb_b16_5_materiais where tb_b16_5_m_material = ?'
                    cursor.execute(sql1, self.material_flange)
                    tabela_flange = cursor.fetchall()

                    if not tabela_flange:
                        raise Exception('Material de flange não encontrado no banco de dados.')

                    if self.classe_pressao_entrada != 'Sugestão da ferramenta' or faixa_aplicacao:
                        # Se o usuário informou uma classe de pressão, calcula-se para a classe de pressão informada
                        # Carrega dados de pressão e temperatura do flange escolhido pelo usuário
                        sql2 = 'SELECT tb_b16_5_t_temp, tb_b16_5_t_pressao FROM db_espessura.tb_b16_5_tabelas where tb_b16_5_t_tabela = ? and tb_b16_5_t_classe = ?'
                        cursor.execute(sql2, tabela_flange[0][0], self.classe_pressao_escolhida)
                        dados_flange_tabela = cursor.fetchall()

                        if not dados_flange_tabela:
                            raise Exception('Classe de pressão não encontrada no banco de dados.')

                        return dados_flange_tabela

                    else:
                        # Carrega todas as classes de pressão disponíveis no banco de dados.
                        # Variáveis que serão usadas para separar os dados por classe de pressão.

                        # Carrega dados de pressão e temperatura do flange escolhido pelo usuário em um dicionário, cada chave é uma classe de pressão
                        sql2 = 'SELECT tb_b16_5_t_temp, tb_b16_5_t_pressao, tb_b16_5_t_classe FROM db_espessura.tb_b16_5_tabelas where tb_b16_5_t_tabela = ?'
                        cursor.execute(sql2, tabela_flange[0][0])
                        dados = cursor.fetchall()

                        dados_flange_tabela = {}
                        for dado in dados:
                            # Percorre todos os dados retirados do banco de dados.
                            if not dados_flange_tabela.get(dado[2]):
                                # Verifica se a chave já existe no dicionário. Caso não exista, cria-se a chave.
                                dados_flange_tabela[dado[2]] = [dado]
                            else:
                                # Alimenta o dicionário com os dados complementares para cada SCH
                                dados_flange_tabela[dado[2]] += [dado]

                        return dados_flange_tabela
                else:
                    raise Exception('Noma de flange não encontrada no banco de dados')

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def calcula_flange_classe_pressao(self):
        # Método que calcula o flange ideal.
        # Com base nos dados de temperatura e pressão fornecidos pelo usuário, esse método escolhe o flange de menor
        # classe de pressão que satisfaça a pressão de trabalho na temperatura fornecida (Caso o usuário escolha a opção
        # 'Sugestão da ferramenta').

        self.classe_pressao_escolhida = self.classe_pressao_entrada if self.classe_pressao_entrada != 'Sugestão da ferramenta' else 0

        conn = self.conexao_banco()
        dados_flange_tabela = self.carrega_dados_flange(conn)

        if self.classe_pressao_entrada != 'Sugestão da ferramenta':
            # Se o usuário informou a classe de pressão.

            # Interpolação dos dados usando a temperatura como referência.
            # Antes de fazer a interpolação deve-se separar os dados retirados do banco de dados em listas.
            # O banco de dados retorna uma lista de tuplas.
            dados_ft_temp = [t[0] for t in dados_flange_tabela]

            if self.temperatura > dados_ft_temp[-1]:
                # Verifica se a temperatura inserida pelo usuário extrapola o limite da tabelada
                raise Exception(f'A temperatura informada extrapola a temperatura máxima ({dados_ft_temp[-1]}°C) da '
                                f'norma B16.5 para o material {self.material_flange}. Por favor, forneça outro valor'
                                f' de temperatura ou escolha outro material para o flange.')

            dados_ft_pressao = [p[1] for p in dados_flange_tabela]

            self.pmta_flange = interp(self.temperatura, dados_ft_temp, dados_ft_pressao)

            return self.pmta_flange

        else:
            # Para que o funcionamento seja o mais correto preciso garantir que o cálculo seja feito na ordem da
            # menor para a maior classe de pressão. Não consigo garantir que o banco de dados e/ou o dicionário estarão
            # sempre na ordem correta.
            # Para isso, criei uma lista ordenada da menor classe de pressão para a maior.
            classe_pressao_ordenada = [150, 300, 400, 600, 900, 1500, 2500]
            for classe in classe_pressao_ordenada:
                if classe in dados_flange_tabela.keys():
                    # Verificação para evitar erro quando os dados não têm uma ou mais classe da lista de classe pressão

                    # Interpolação dos dados usando a temperatura como referência.
                    # Antes de fazer a interpolação deve-se separar os dados retirados do banco de dados em listas.
                    # O banco de dados retorna uma lista de tuplas.
                    dados_ft_temp = [t[0] for t in dados_flange_tabela[classe]]

                    if self.temperatura > dados_ft_temp[-1]:
                        # Verifica se a temperatura inserida pelo usuário extrapola o limite da tabelada
                        raise Exception(f'A temperatura informada extrapola a temperatura máxima ({dados_ft_temp[-1]}°C) da '
                                        f'norma B16.5 para o material {self.material_flange}. Por favor, forneça outro valor'
                                        f' de temperatura ou escolha outro material para o flange.')

                    dados_ft_pressao = [p[1] for p in dados_flange_tabela[classe]]
                    pressao_flange = interp(self.temperatura, dados_ft_temp, dados_ft_pressao)

                    if pressao_flange >= self.pressao:
                        # Se a pressão do flange de dada classe for maior ou igual à apresentada pelo usuário, o flange
                        # irá suportar as condições de trabalho. Portanto será a classe escolhida.
                        self.classe_pressao_escolhida = classe
                        self.pmta_flange = pressao_flange

                        return self.pmta_flange, self.classe_pressao_escolhida

            # Caso nenhuma das classes de pressão suportem a condição dada no início retorna uma exceção
            raise Exception(f'Nenhum dos flanges {self.material_flange} da norma B16.5 - 2013 suportam essa condição de trabalho')

    def converte_nps(self):
        # Método para converter o valor de entrada do nps de string em float para fazer a busca no bd sem erros.
        # No banco de dados, os diâmetros que não são números inteiros estão na forma de número real.
        # Ex: diâmetro de meia polegada (1/2") no banco dados é 0.5.
        nps = {
            '1/8': 0.125,
            '1/4': 0.25,
            '3/8': 0.375,
            '1/2': 0.5,
            '3/4': 0.75,
            '1 1/4': 1.25,
            '1 1/2': 1.5,
            '2 1/2': 2.5,
            '3 1/2': 3.5,
        }

        if nps.get(self.nps1_entrada):
            self.nps1_convertido = nps[self.nps1_entrada]
        else:
            self.nps1_convertido = float(self.nps1_entrada)
        if nps.get(self.nps2_entrada):
            self.nps2_convertido = nps[self.nps2_entrada]
        else:
            self.nps2_convertido = float(self.nps2_entrada)

    def interpolacao_dados_tubo(self, dados_tub, dados_tub_dim, dados_coef_w, dados_coef_y, faixa_aplicacao=False):
        # Método que faz a interpolação dos dados usando a temperatura como referência.

        # Antes de fazer a interpolação deve-se separar os dados individuais em listas separadas.
        # O banco de dados retorna uma lista de tuplas.

        dados_tub_temp = [n[5] for n in dados_tub]
        dados_tub_tensao = [n[6] for n in dados_tub]
        dados_cw_temp = [n[0] for n in dados_coef_w]
        dados_cw_w = [n[1] for n in dados_coef_w]
        dados_cy_temp = [n[1] for n in dados_coef_y]
        dados_cy_y = [n[2] for n in dados_coef_y]

        # Interpolação dos dados
        tensao_adm = interp(self.temperatura, dados_tub_temp, dados_tub_tensao)
        coeficiente_w = interp(self.temperatura, dados_cw_temp, dados_cw_w)

        if self.sch_entrada != 'Sugestão da ferramenta' and not faixa_aplicacao:
            coeficientes_y = []
            for dado in dados_tub_dim:
                # Verifica a condição t < D / 6 para determinar o coeficiente Y
                if (dado[3] / dado[4]) > 6:
                    coeficientes_y += [interp(self.temperatura, dados_cy_temp, dados_cy_y)]
                else:
                    """
                    Y = (d + 2 * c) / (D + d + 2 * c) se D/t <= 6
                    """
                    coeficientes_y += [((dado[3] - 2 * dado[4]) - 2 * self.espessura_corrosao) /
                                       (2 * (dado[3] - dado[4] + self.espessura_corrosao))]
        elif self.sch_entrada == 'Sugestão da ferramenta' and not faixa_aplicacao:
            coeficientes_y = {}
            for sch in dados_tub_dim.keys():
                for dados in dados_tub_dim[sch]:
                    # Verifica a condição t < D / 6 para determinar o coeficiente Y
                    if (dados[3] / dados[4]) > 6:
                        if not coeficientes_y.get(sch):
                            # Se a chave não existe, cria-se ela no dicionário.
                            coeficientes_y[sch] = [interp(self.temperatura, dados_cy_temp, dados_cy_y)]
                        else:
                            coeficientes_y[sch] += [interp(self.temperatura, dados_cy_temp, dados_cy_y)]
                    else:
                        """
                        Y = (d + 2 * c) / (D + d + 2 * c) se D/t <= 6
                        """
                        if not coeficientes_y.get(sch):
                            coeficientes_y[sch] = [((dados[3] - 2 * dados[4]) - 2 * self.espessura_corrosao) /
                                                   (2 * (dados[3] - dados[4] + self.espessura_corrosao))]
                        else:
                            coeficientes_y[sch] += [((dados[3] - 2 * dados[4]) - 2 * self.espessura_corrosao) /
                                                    (2 * (dados[3] - dados[4] + self.espessura_corrosao))]
        else:
            # Essa condição só é verdadeira quando o método calc_faixa_aplicacao() "chama" este método.
            return dados_tub_temp, dados_tub_tensao, dados_cw_temp, dados_cw_w, dados_cy_temp, dados_cy_y

        return tensao_adm, coeficiente_w, coeficientes_y

    def verificacao_sch_faixa_diametro(self, dados_tub_dim):
        # Método para verificar se o SCH escolhido ou qual dos SCHs atende(m) a toda a faixa de diâmetro informada.

        lista = self.lista_nps(verificacao_sch=True)
        faixa_nps = lista[lista.index(self.nps1_convertido):lista.index(self.nps2_convertido) + 1]
        # criação de uma lista com todos os diâmetros da faixa de diâmetros escolhida pelo usuário.

        if self.sch_entrada != 'Sugestão da ferramenta':
            # Verifica se o SCH informado pelo usuário cobre toda a faixa de diâmetro.
            n = 0
            d_faltantes = []
            nps_banco = [d[0] for d in dados_tub_dim]

            for d in faixa_nps:
                if d in nps_banco:
                    n += 1
                    # Conta quantos diâmetros dos dados retirados do banco de dados para o SCH escolhido também tem na
                    # faixa de nps. No final se o número divergir significa que o SCH não cobre a faixa de diâmetro
                    # escolhida pelo usuário.
                else:
                    d_faltantes += [d]

            if n == len(faixa_nps):
                return
            else:
                raise Exception(f'O SCH {self.sch_escolhido} não atende a toda a faixa de diâmetro de {self.nps1_entrada}" '
                                f'a {self.nps2_entrada}". '
                                f'A norma {self.norma_dimensional} não cobre o(s) diâmetro(s) {d_faltantes}.')

        else:
            # Verifica quais SCHs do banco de dados cobrem toda a faixa de diâmetro.
            sch_cobre = []
            sch_n_cobre = []
            for sch in dados_tub_dim:
                n = 0
                nps_banco = [d[0] for d in dados_tub_dim[sch]]
                for d in faixa_nps:
                    if d in nps_banco:
                        n += 1

                if n == len(faixa_nps):
                    sch_cobre.append(sch)
                else:
                    sch_n_cobre.append(sch)

            if sch_cobre:
                return sch_cobre
            else:
                raise Exception(f'Nenhum dos SCHs disponíveis no banco de dados cobrem a faixa de diâmetro de {self.nps1_entrada} a {self.nps2_entrada}')

    def espessura_reduzida(self, spec, dados_tub, faixa_aplicacao=False):
        if self.sch_entrada != 'Sugestão da ferramenta' or faixa_aplicacao:
            if spec == 'A358' or spec == 'A691':
                # ASTM A358 (1998) - 7.1.4
                # ASTM A691 (1998) - 11.2.4
                for s in range(len(dados_tub)):
                    dados_tub[s][4] = dados_tub[s][4] - 0.3 - self.espessura_corrosao
            elif spec == 'B407':
                # ASTM B407 (1996) - Table 3
                for s in range(len(dados_tub)):
                    if dados_tub[s][0] == 0.5: # diâmetro de 1/2 in
                        # Tolarência de fabricação de 15%
                        dados_tub[s][4] = (dados_tub[s][4] * 0.85) - self.espessura_corrosao
                    elif dados_tub[s][0] <= 4.5:
                        # Tolarência de fabricação de 10%
                        dados_tub[s][4] = (dados_tub[s][4] * 0.9) - self.espessura_corrosao
                    else:
                        # Tolarência de fabricação de 12,5%
                        dados_tub[s][4] = (dados_tub[s][4] * 0.875) - self.espessura_corrosao
            elif spec == 'API 5L':
                # API 5L (2018) - Table 11
                if 'seamless' in self.material['fabricacao'].lower() or 'smls' in self.material['fabricacao'].lower():  # Verifica se o tubo é sem costura          
                    for s in range(len(dados_tub)):
                        if dados_tub[s][4] <= 4:  # Se a espessura da parede é menor ou igual a 4 mm
                            # Tolarência de fabricação de 0,5 mm
                            dados_tub[s][4] = (dados_tub[s][4]  - 0.5) - self.espessura_corrosao
                        elif dados_tub[s][4] < 25:
                            # Tolarência de fabricação de -0,125 * t | t = espessura
                            dados_tub[s][4] = (dados_tub[s][4]  * 0.875) - self.espessura_corrosao
                        else:
                            # Tolarência de fabricação de 3 mm ou -0,1 * t, aquele que for maior | t = espessura
                            if 3 > dados_tub[s][4]  * 0.9:
                                dados_tub[s][4] = (dados_tub[s][4]  - 3) - self.espessura_corrosao
                            else:
                                dados_tub[s][4] = (dados_tub[s][4]  * 0.9) - self.espessura_corrosao
                else:
                    for s in range(len(dados_tub)):
                        if dados_tub[s][4] <= 5:
                            # Tolarência de fabricação de 0,5 mm
                            dados_tub[s][4] = (dados_tub[s][4]  - 0.5) - self.espessura_corrosao
                        elif dados_tub[s][4] < 15:
                            # Tolarência de fabricação de -0,1 * t | t = espessura
                            dados_tub[s][4] = (dados_tub[s][4]  * 0.9) - self.espessura_corrosao
                        else:
                            # Tolarência de fabricação de 1,5 mm
                            dados_tub[s][4] = (dados_tub[s][4]  - 1.5) - self.espessura_corrosao
            else:
                # Tolarência de fabricação de 12,5%
                for s in range(len(dados_tub)):
                    dados_tub[s][4] = (dados_tub[s][4] * 0.875) - self.espessura_corrosao
        else:
            if spec == 'A358' or spec == 'A691':
                # ASTM A358 (1998) - 7.1.4
                # ASTM A691 (1998) - 11.2.4
                for sch in dados_tub.keys():
                    n = 0
                    for dados in dados_tub[sch]:
                        dados_tub[sch][n][4] = (dados[4] - 0.3) - self.espessura_corrosao
                        n += 1
            elif spec == 'B407':
                # ASTM B407 (1996) - Table 3
                for sch in dados_tub.keys():
                    n = 0
                    for dados in dados_tub[sch]:
                        if dados_tub[sch][n][0] == 0.5: # diâmetro de 1/2 in
                            # Tolarência de fabricação de 15%
                            dados_tub[sch][n][4] = (dados_tub[sch][n][4] * 0.85) - self.espessura_corrosao
                        elif dados_tub[sch][n][0] <= 4.5:
                            # Tolarência de fabricação de 15%
                            dados_tub[sch][n][4] = (dados_tub[sch][n][4] * 0.9) - self.espessura_corrosao
                        else:
                            # Tolarência de fabricação de 12,5%
                            dados_tub[sch][n][0] = (dados_tub[sch][n][4] * 0.875) - self.espessura_corrosao
                        n += 1
            elif spec == 'API 5L':
                # API 5L (2018) - Table 11
                if 'seamless' in self.material['fabricacao'].lower() or 'smls' in self.material['fabricacao'].lower():  # Verifica se o tubo é sem costura
                    for sch in dados_tub.keys():
                        n = 0
                        if dados_tub[sch][n][4] <= 4:  # Se a espessura da parede é menor ou igual a 4 mm
                            # Tolarência de fabricação de 0,5 mm
                            dados_tub[sch][n][4] = (dados_tub[sch][n][4] - 0.5) - self.espessura_corrosao
                        elif dados_tub[sch][n][4] < 25:
                            # Tolarência de fabricação de -0,125 * t | t = espessura
                            dados_tub[sch][n][4] = (dados_tub[sch][n][4] * 0.875) - self.espessura_corrosao
                        else:
                            # Tolarência de fabricação de 3 mm ou -0,1 * t, aquele que for maior | t = espessura
                            if 3 > dados_tub[sch][n][4] * 0.9:
                                dados_tub[sch][n][4] = (dados_tub[sch][n][4] - 3) - self.espessura_corrosao
                            else:
                                dados_tub[sch][n][4] = (dados_tub[sch][n][4] * 0.9) - self.espessura_corrosao
                        n += 1
                else:
                    for sch in dados_tub.keys():
                        n = 0
                        if dados_tub[sch][n][4] <= 5:
                            # Tolarência de fabricação de 0,5 mm
                            dados_tub[sch][n][4] = (dados_tub[sch][n][4] - 0.5) - self.espessura_corrosao
                        elif dados_tub[sch][n][4] < 15:
                            # Tolarência de fabricação de -0,1 * t | t = espessura
                            dados_tub[sch][n][4] = (dados_tub[sch][n][4] * 0.9) - self.espessura_corrosao
                        else:
                            # Tolarência de fabricação de 1,5 mm
                            dados_tub[sch][n][4] = (dados_tub[sch][n][4] - 1.5) - self.espessura_corrosao
                        n += 1
            else:
                # Tolarência de fabricação de 12,5%
                for sch in dados_tub.keys():
                    n = 0
                    for dados in dados_tub[sch]:
                        dados_tub[sch][n][4] = (dados[4] * 0.875) - self.espessura_corrosao
                        n += 1

        return dados_tub

    def calcula_pmta_tubo(self):

        self.sch_escolhido = self.sch_entrada if self.sch_entrada != 'Sugestão da ferramenta' else 0

        self.converte_nps()
        conn = self.conexao_banco()
        dados_tub, dados_tub_dimen, coeficiente_e, dados_coef_w, dados_coef_y = self.carrega_dados_tubo(conn)
        dados_tub_dimen = self.espessura_reduzida(dados_tub[0][0], dados_tub_dimen)
        tensao_adm, coeficiente_w, coeficientes_y = self.interpolacao_dados_tubo(dados_tub, dados_tub_dimen, dados_coef_w, dados_coef_y)

        if self.sch_entrada != 'Sugestão da ferramenta':

            self.verificacao_sch_faixa_diametro(dados_tub_dimen)

            pmtas = [self.calc_pmta(tensao_adm, coeficiente_e, coeficiente_w, dados_tub_dimen[s][3], dados_tub_dimen[s][4], coeficientes_y[s]) for s in range(len(dados_tub_dimen))]
            self.pmta_tubo = round(min(pmtas), 2)  # recebe o menor valor das PMTAs calculadas
            if self.pmta_tubo == 0:
                raise Exception(
                    f'A configuração do tubo de {self.material["material"]} - {self.material["fabricacao"]}, '
                    f'com faixa de diâmetro entre {self.nps1_entrada}" e {self.nps2_entrada}" nas condições informadas tem t ≥ D/6 ou '
                    f'P/SE > 0,385. Quando uma dessas relações não é atendida a equação 3a da norma B31.3 não pode '
                    f'ser usada.')

            return self.pmta_tubo
        else:
            # Nesta parte do código será calculada as pmtas para cada SCH (chave do dicionário).
            # Para que o funcionamento seja o mais correto preciso garantir que o cálculo seja feito na ordem do
            # SCH menor para o maior. Não consigo garantir que o banco de dados e/ou o dicionário estarão na ordem.
            # Para isso, criei uma lista ordenada do menor SCH para o maior.
            # No futuro, se algum outro SCH for adicionado no banco a lista deve ser alterada.
            if self.norma_dimensional == 'ASME B36.10':
                # SCH 40 e STD têm espessuras de parede idênticas até NPS 10, diâmetros maiores têm espessuras de parede no SCH STD de 9,53 mm e SCH 40 maiores que 9,53 mm
                # SCH 80 e XS têm espessuras de parede idênticas até NPS 8, diâmetros maiores têm espessuras de parede no SCH XS de 12,70 mm e SCH 80 maiores que 12,70 mm
                # O NPS 12 é o único diâmetro no qual a espessura da parede do SCH 140 é maior que o XXS
                sch_ordem = ['5', '10', '20', '30', 'STD', '40', '60', 'XS', '80', '100', '120', '140', '160', 'XXS']
            else:
                sch_ordem = ['5S', '10S', '40S', '80S']

            sch_possiveis = self.verificacao_sch_faixa_diametro(dados_tub_dimen)

            ocorrencias = 0
            for sch in sch_ordem:
                if sch in dados_tub_dimen.keys() and sch in sch_possiveis:
                    # Verificação para evitar erro quando o usuário escolher uma faixa de diâmetro na qual não contenha
                    # algun(s) dos SCH da lista sch_ordem
                    pmtas = [self.calc_pmta(tensao_adm, coeficiente_e, coeficiente_w, dados_tub_dimen[sch][s][3], dados_tub_dimen[sch][s][4], coeficientes_y[sch][s]) for s in range(len(dados_tub_dimen[sch]))]

                    if min(pmtas) == 0:
                        # se alguma das relações D/t <= 6 ou P/SE > 0,385 não for satisfeita uma única vez para
                        # qualquer SCH o usuário tera um erro mostrando que tal condição não foi satisfeita
                        ocorrencias = 1

                    elif min(pmtas) >= self.pressao:
                        self.pmta_tubo = round(min(pmtas), 2)
                        self.sch_escolhido = sch

                        resultado = {
                            'pmta_tubo': self.pmta_tubo,
                            'sch_escolhido': self.sch_escolhido
                        }

                        return resultado

            # Se saiu do laço significa que a configuração não suporta as condição de trabalho, isto é, nenhuma das
            # menores PMTAs calculadas é maior que a pressão de trabalho informada pelo usuário ou a configuração
            # foge do escopo da equação 3a da norma B31.3.
            if ocorrencias > 0:
                raise Exception(
                    f'A configuração do tubo de {self.material["material"]} - {self.material["fabricacao"]}, '
                    f'com faixa de diâmetro entre {self.nps1_entrada}" e {self.nps2_entrada}" nas condições informadas tem t ≥ D/6 ou '
                    f'P/SE > 0,385. Quando uma dessas relações não é atendida a equação 3a da norma B31.3 não pode '
                    f'ser usada.')
            elif ocorrencias == 0:
                # Se para todos os cálculos as relações D/t <= 6 ou P/SE > 0,385 sempre foram atendidas, mas a PMTA
                # nunca satisfez a condição de trabalho significa que a configuração não irá suportar a condição de
                # trabalho informada pelo usuário.
                raise Exception(
                    f'A configuração do tubo de {self.material["material"]} - {self.material["fabricacao"]}, '
                    f'com faixa de diâmetro entre {self.nps1_entrada}" e {self.nps2_entrada}" não suporta essa condição de '
                    f'trabalho para nenhum dos SCH disponíveis no banco de dados.')
            else:
                raise Exception('Erro no cálculo da PMTA desconhecido. Por favor anote os dados de entrada e contate '
                                'o desenvolvedor.')

    @staticmethod
    def calc_pmta(tensao_adm, coef_e, coef_w, diam_ext, espess_red, coef_y):
        # 304.1.2(b) For t ≥ D/6 or for P/SE > 0.385, calculation of pres-
        # sure design thickness for straight pipe requires special
        # consideration of factors such as theory of failure,
        # effects of fatigue, and thermal stress.
        #
        # De acordo com 304.1.2(b) para D/t <= 6 ou P/SE > 0,385,
        # requer-se considerações especiais de fatores tais como
        # teoria da falha, efeitos da fadiga e tensões térmicas para
        # cálculo da espessura de tubos retos devida à pressão interna.

        pressao = (2 * espess_red * tensao_adm * coef_e * coef_w) / (diam_ext - 2 * espess_red * coef_y)  # [MPA]

        if (diam_ext / espess_red) <= 6 or (pressao / (tensao_adm * coef_e)) > 0.385:
            # Quando ocorre um caso como citado nos comentários acima a equação 3a da norma B31.3 não pode ser usada.
            pressao = 0

        pressao = pressao * 10  # MPa para bar
        return pressao

    def calc_faixa_aplicacao(self):
        # Método que calcula a faixa de aplicação
        faixa_aplicacao_temperatura, faixa_aplicacao_pressao = [], []

        # Criação da faixa de temperatura
        if self.temperatura / 50 <= 10:
            # Verifica se com uma escala de 50 o número de temperaturas exibidas são menores que 10.
            faixa_aplicacao_temperatura += [t for t in range(50, self.temperatura, 50)]
            faixa_aplicacao_temperatura += [self.temperatura]
        elif self.temperatura / 100 <= 10:
            # Verifica se com uma escala de 100 o número de temperaturas exibidas são menores que 10.
            faixa_aplicacao_temperatura += [50]
            faixa_aplicacao_temperatura += [t for t in range(100, self.temperatura, 100)]
            faixa_aplicacao_temperatura += [self.temperatura]
        else:
            # Cria uma escala maior que 100, baseado na temperatura de trabalho fornecida.
            faixa_aplicacao_temperatura += [50]
            faixa_aplicacao_temperatura += [t for t in range(100, self.temperatura, int(self.temperatura / 9))]
            faixa_aplicacao_temperatura += [self.temperatura]

        if self.pmta_tubo > self.pmta_flange:
            # Se entrar aqui significa que o flange é o elemento menos resistente, logo a faixa de aplicação será
            # construída com base nas pressões máximas de trabalho do flange.

            conn = self.conexao_banco()
            dados_flange_tabela = self.carrega_dados_flange(conn, faixa_aplicacao=True)

            dados_ft_temp = [t[0] for t in dados_flange_tabela]
            dados_ft_pressao = [p[1] for p in dados_flange_tabela]

            # Cálculo da faixa de aplicação.
            for temperatura in faixa_aplicacao_temperatura:
                faixa_aplicacao_pressao += [interp(temperatura, dados_ft_temp, dados_ft_pressao)]

            faixa_aplicacao_temperatura = [round(temperatura, 2) for temperatura in faixa_aplicacao_temperatura]
            faixa_aplicacao_pressao = [round(pressao, 2) for pressao in faixa_aplicacao_pressao]

            return faixa_aplicacao_pressao, faixa_aplicacao_temperatura

        elif self.pmta_tubo < self.pmta_flange:
            # Se entrar aqui significa que o tubo é o elemento menos resistente, logo a faixa de aplicação será
            # construída com base nas pressões máximas de trabalho do tubo.
            conn = self.conexao_banco()
            dados_tub, dados_tub_dimen, coeficiente_e, dados_coef_w, dados_coef_y = self.carrega_dados_tubo(conn, faixa_aplicacao=True)
            dados_tub_dimen = self.espessura_reduzida(dados_tub[0][0], dados_tub_dimen, faixa_aplicacao=True)
            dados_tub_temp, dados_tub_tensao, dados_cw_temp, dados_cw_w, dados_cy_temp, dados_cy_y = self.interpolacao_dados_tubo(dados_tub, dados_tub_dimen, dados_coef_w, dados_coef_y, faixa_aplicacao=True)

            # Cálculo da faixa de aplicação.
            for temperatura in faixa_aplicacao_temperatura:
                tensao_adm = interp(temperatura, dados_tub_temp, dados_tub_tensao)
                coeficiente_w = interp(temperatura, dados_cw_temp, dados_cw_w)
                coeficientes_y = []
                for dado in dados_tub_dimen:
                    # Verifica a condição t < D / 6 para determinar o coeficiente Y
                    if (dado[3] / dado[4]) > 6:
                        coeficientes_y += [interp(temperatura, dados_cy_temp, dados_cy_y)]
                    else:
                        """
                        Y = (d + 2 * c) / (D + d + 2 * c) se D/t <= 6
                        """
                        coeficientes_y += [((dado[3] - 2 * dado[4]) - 2 * self.espessura_corrosao) /
                                           (2 * (dado[3] - dado[4] + self.espessura_corrosao))]

                pmtas = [self.calc_pmta(tensao_adm, coeficiente_e, coeficiente_w, dados_tub_dimen[s][3], dados_tub_dimen[s][4], coeficientes_y[s]) for s in range(len(dados_tub_dimen))]
                faixa_aplicacao_pressao += [min(pmtas)]

            faixa_aplicacao_temperatura = [round(temperatura, 2) for temperatura in faixa_aplicacao_temperatura]
            faixa_aplicacao_pressao = [round(pressao, 2) for pressao in faixa_aplicacao_pressao]

            return faixa_aplicacao_pressao, faixa_aplicacao_temperatura

        elif self.pmta_tubo == self.pmta_flange:
            # Condição improvável de acontecer, mas se acontecer verifica para cada extremo da faixa de aplicação
            # (menor e maior temperatura) qual é o elemento que tem a menor pressão máxima de trabalho.

            faixa_aplicacao_pressao_f, faixa_aplicacao_pressao_t = [], []

            conn = self.conexao_banco()
            dados_flange_tabela = self.carrega_dados_flange(conn, faixa_aplicacao=True)

            conn = self.conexao_banco()
            dados_tub, dados_tub_dimen, coeficiente_e, dados_coef_w, dados_coef_y = self.carrega_dados_tubo(conn, faixa_aplicacao=True)

            dados_ft_temp = [t[0] for t in dados_flange_tabela]
            dados_ft_pressao = [p[1] for p in dados_flange_tabela]

            dados_tub_dimen = self.espessura_reduzida(dados_tub[0][0], dados_tub_dimen, faixa_aplicacao=True)
            dados_tub_temp, dados_tub_tensao, dados_cw_temp, dados_cw_w, dados_cy_temp, dados_cy_y = self.interpolacao_dados_tubo(dados_tub, dados_tub_dimen, dados_coef_w, dados_coef_y, faixa_aplicacao=True)

            # Cálculo da faixa de aplicação.
            for temperatura in faixa_aplicacao_temperatura:
                tensao_adm = interp(temperatura, dados_tub_temp, dados_tub_tensao)
                coeficiente_w = interp(temperatura, dados_cw_temp, dados_cw_w)
                coeficientes_y = []
                for dado in dados_tub_dimen:
                    # Verifica a condição t < D / 6 para determinar o coeficiente Y
                    if (dado[3] / dado[4]) > 6:
                        coeficientes_y += [interp(temperatura, dados_cy_temp, dados_cy_y)]
                    else:
                        """
                        Y = (d + 2 * c) / (D + d + 2 * c) se D/t <= 6
                        """
                        coeficientes_y += [((dado[3] - 2 * dado[4]) - 2 * self.espessura_corrosao) /
                                           (2 * (dado[3] - dado[4] + self.espessura_corrosao))]

                pmtas = [self.calc_pmta(tensao_adm, coeficiente_e, coeficiente_w, dados_tub_dimen[s][3], dados_tub_dimen[s][4], coeficientes_y[s]) for s in range(len(dados_tub_dimen))]
                faixa_aplicacao_pressao_t += [min(pmtas)]

            for temperatura in faixa_aplicacao_temperatura:
                faixa_aplicacao_pressao_f += [interp(temperatura, dados_ft_temp, dados_ft_pressao)]

            faixa_aplicacao_temperatura = [round(temperatura, 2) for temperatura in faixa_aplicacao_temperatura]

            if faixa_aplicacao_pressao_f[-1] < faixa_aplicacao_pressao_t[-1] and faixa_aplicacao_pressao_f[1] < faixa_aplicacao_pressao_t[1]:
                faixa_aplicacao_pressao_f = [round(pressao, 2) for pressao in faixa_aplicacao_pressao_f]

                return faixa_aplicacao_pressao_f, faixa_aplicacao_temperatura

            elif faixa_aplicacao_pressao_f[-1] > faixa_aplicacao_pressao_t[-1] and faixa_aplicacao_pressao_f[1] > faixa_aplicacao_pressao_t[1]:
                faixa_aplicacao_pressao_t = [round(pressao, 2) for pressao in faixa_aplicacao_pressao_t]

                return faixa_aplicacao_pressao_t, faixa_aplicacao_temperatura

            elif faixa_aplicacao_pressao_f[-1] < faixa_aplicacao_pressao_t[-1]:
                faixa_aplicacao_pressao_f = [round(pressao, 2) for pressao in faixa_aplicacao_pressao_f]

                return faixa_aplicacao_pressao_f, faixa_aplicacao_temperatura

            else:
                faixa_aplicacao_pressao_t = [round(pressao, 2) for pressao in faixa_aplicacao_pressao_t]

                return faixa_aplicacao_pressao_t, faixa_aplicacao_temperatura


if __name__ == '__main__':

    """
    Código abaixo para testar várias configurações.
    """
    norma_dimen = 'ASME B36.10'
    norma_fl = 'ASME B16.5'
    classe_p = '1500'
    nps01 = '2'
    nps02 = '3'

    sch_ = 'Sugestão da ferramenta'
    tmax = 515  # Em °C
    pmax = 113.81  # Em bar
    espessura_corr = 1.3  # Em mm

    def conexao():
        return pyodbc.connect('DRIVER={MySQL ODBC 8.0 ANSI Driver};'
                              'SERVER=127.0.0.1;'
                              'DATABASE=db_espessura;'
                              'UID=root;'
                              'PWD=123;'
                              'charset=utf8mb4;')

    try:
        with conexao().cursor() as cursor:
            sql = 'SELECT distinct tb_a1m_spec, tb_a1m_grau, tb_a1m_material FROM db_espessura.tb_a_1m'
            cursor.execute(sql)
            materiais = cursor.fetchall()

            sql = 'SELECT * FROM db_espessura.tb_a_1a_1b'
            cursor.execute(sql)
            fabric = cursor.fetchall()

            sql = 'SELECT tb_b16_5_m_material FROM db_espessura.tb_b16_5_materiais'
            cursor.execute(sql)
            materiais_flanges = cursor.fetchall()

    except ValueError as erro:
        print(erro)
    finally:
        conexao().close()

    n = 0
    mater = []

    # Apresenta a lista de materiais disponíveis no banco de dados.
    print('=' * 100)
    print('Materiais para tubulação:')
    materiais_ordenados = sorted(materiais)
    for mat in materiais_ordenados:
        for fab in fabric:
            if mat[0] == fab[0]:
                teste = (mat[2], fab[1])
                mater.append(teste)
                print(f'\t[{n}] \t{teste[0]} - {teste[1]}')
                n += 1

    print('=' * 100)
    print()
    escolha = int(input('Tag do material da tubulação: '))
    print(f'Material escolhido: \t{mater[escolha][0]} - {mater[escolha][1]}')
    material_pipe = {'material': mater[escolha][0], 'fabricacao': mater[escolha][1]}
    print()

    # Cria uma lista para escolher o material e classe de pressão do flange
    m = 0
    print('=' * 100)
    print('Materias para flanges:')
    materiais_flanges_ordenados = sorted(materiais_flanges)
    for n in materiais_flanges_ordenados:
        print(f'\t[{m}] \t{n[0]}')
        m += 1
    print('=' * 100)
    print()
    material_fl = int(input('Tag do material do flange: '))
    print(materiais_flanges_ordenados[material_fl][0])
    material_fl = materiais_flanges_ordenados[material_fl][0]

    obj = A1PressaoInterna(norma_dimen, norma_fl, classe_p, material_pipe, nps01, nps02, sch_, tmax, pmax, espessura_corr, material_fl)
    print()
    print(obj.lista_classe_pressao())
    print(obj.lista_norma_flange())
    print(obj.lista_sch_b36_19())
    print(obj.lista_sch_b36_10())
    print(obj.lista_nps())

    print()
    if classe_p != 'Sugestão da ferramenta':
        pmta_flange = obj.calcula_flange_classe_pressao()
        print('pmta do flange: ', pmta_flange)
    else:
        pmta_flange, classe_de = obj.calcula_flange_classe_pressao()
        print('pmta do flange: ', pmta_flange)

    if sch_ != 'Sugestão da ferramenta':
        p_max = obj.calcula_pmta_tubo()
        sch_ideal = ''
        print('pmta do tubo: ', p_max)
    else:
        p_max, sch_ideal = obj.calcula_pmta_tubo()
        print('pmta do tubo: ', p_max)

    f_a_pressao, f_a_temp = obj.calc_faixa_aplicacao()

    print(f'Condição de trabalho')
    print(f'Temperatura: {tmax} °C')
    print(f'Pressão:     {pmax} bar')

    print()
    print("=" * 150)
    print(f'{"FAIXA DE APLICAÇÃO":^150}')
    print('Temperatura (°C)', end='\t\t\t')
    for temp in f_a_temp:
        print(f'{temp:>10}', end='')
    print()
    print('Pressão (bar)   ', end='\t\t\t')
    for p in f_a_pressao:
        print(f'{p:>10}', end='')
    print()
    print("=" * 150)
    print()
    print(f'Material do flange {material_fl}')

    if classe_p != 'Sugestão da ferramenta':
        print(f'Classe de pressão do flange: {int(classe_p)} lbs')
        print(f'Essa classe de pressão não irá suportar a condição de trabalho informada visto que {f_a_pressao[-1]} bar é menor que {pmax} bar') if (f_a_pressao[-1] < pmax) else print('Essa classe de pressão irá suportar a condição de trabalho informada')
    else:
        print(f'Classe de pressão do flange: {int(classe_de)} lbs')
    print()

    if sch_ != 'Sugestão da ferramenta':
        print(
            f'Para a tubulação de material {material_pipe["material"]} - {material_pipe["fabricacao"]}, diâmetros entre {nps01.strip()}" e {nps02.strip()}", SCH {sch_.strip()} e '
            f'temperatura de {tmax}°C a pressão máxima suportada é de {p_max} Bar')
        print(f'Como a PMTA ({p_max} bar) é menor que a Pressão de Projeto ({pmax} bar), recomenda-se escolher outra configuração.') if pmax > p_max else print(f'{p_max} bar > {pmax} bar. OK')
    else:
        print(
            f'Para a tubulação de material {material_pipe["material"]} - {material_pipe["fabricacao"]}, diâmetros entre {nps01.strip()}" e {nps02.strip()}", '
            f'a temperatura de {tmax}°C, recomenda-se o SCH de {sch_ideal.strip()} que suporta pressão máxima de {p_max} Bar')
