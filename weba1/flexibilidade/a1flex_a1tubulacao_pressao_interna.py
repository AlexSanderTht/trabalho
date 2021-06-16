"""
Criado em Qua Mar 17 13:04:00 2021

Cálculo da espessura de parede de tubulações devido à pressão interna ou,
cálculo da pressão máxima suportada pela tubulação de espessura conhecida.
Referência: ASME B31.3 - 2018
"""
import pyodbc
from numpy import interp
from natsort import natsorted


class Espessura:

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

    def __init__(self, norma_dimensional, norma_flange, classe_pressao, material, nps1, nps2, sch, temperatura, pressao, espessura_corrosao, material_flange):
        self.norma_dimensional = norma_dimensional.strip()
        self.norma_flange = norma_flange.strip()
        self.classe_pressao = classe_pressao
        self.material = material
        self.nps1 = nps1.strip()
        self.nps2 = nps2.strip()
        self.sch = sch.strip()
        self.temperatura = temperatura
        self.pressao = pressao
        self.espessura_corrosao = espessura_corrosao
        self.material_flange = material_flange

    @staticmethod
    def conexao_banco():
        # Método que faz a conexão com o banco de dados
        conexao = pyodbc.connect('DRIVER={MySQL ODBC 8.0 ANSI Driver};'
                                 'SERVER=127.0.0.1;'
                                 'DATABASE=db_espessura;'
                                 'UID=root;'
                                 'PWD=123;')
        return conexao

    def lista_materiais_e_obs_flanges(self):
        # Método que cria a lista de materiais que deve ser apresentada no front-end e observações para os flanges.
        conn = self.conexao_banco()
        try:
            with conn.cursor() as cursor:
                sql1 = 'SELECT distinct tb_a1m_spec, tb_a1m_grau, tb_a1m_material FROM db_espessura.tb_a_1m'
                cursor.execute(sql1)
                dados_mat = cursor.fetchall()

                sql2 = 'SELECT * FROM db_espessura.tb_a_1a_1b'
                cursor.execute(sql2)
                dados_fabricacao = cursor.fetchall()

                sql3 = 'SELECT tb_b16_5_m_material, tb_b16_5_m_n1_t, tb_b16_5_m_n2_t, tb_b16_5_m_n3_t, tb_b16_5_m_n4_t ' \
                       'FROM db_espessura.tb_b16_5_materiais'
                cursor.execute(sql3)
                dados_flange = cursor.fetchall()

        except ValueError as erro:
            return erro
        finally:
            conn.close()

        lista_materiais_tub = []
        dados_materiais = sorted(dados_mat)  # Ordena os os materiais do tubo em ordem alfabética

        for material in dados_materiais:
            for fabricacao in dados_fabricacao:
                if material[0] == fabricacao[0]:
                    lista_materiais_tub += [str(f'{material[2]} - {fabricacao[1]}')]

        lista_m_flange = []
        lista_m_flange += [n[0] for n in dados_flange]
        lista_materiais_flange = sorted(lista_m_flange)  # Ordena os os materiais do flange em ordem alfabética

        # Verifica se há pelo menos uma observação para cada material, se existe adiciona o material como
        # chave e a(s) observação(oes) como valor(es) no dicionário.
        obs_flanges = {}
        for n in dados_flange:
            for m in range(1, 5, 1):
                if n[m]:
                    obs_flanges.update({n[0]: [n[s] for s in range(1, 5, 1) if n[s] != ""]})

        return lista_materiais_tub, lista_materiais_flange, obs_flanges

    def lista_nps(self):
        # Método que cria a lista de nps que deve ser apresentada no front-end.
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
                return lista_nps

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    @staticmethod
    def lista_norma_dimensional_tubo():
        # Método que cria a lista de norma dimensional do tubo que deve ser apresentada no front-end.
        lista_norma_dimensional_tubo = ['ASME B36.10', 'ASME B36.19']
        return lista_norma_dimensional_tubo

    def lista_sch_b36_10(self):
        # Método que cria a lista de SCH (B36.10) do tubo que deve ser apresentada no front-end.
        conn = self.conexao_banco()
        try:
            with conn.cursor() as cursor:
                sql1 = 'SELECT distinct tb_b36_10_sch FROM db_espessura.tb_b36_10'
                cursor.execute(sql1)
                dados = cursor.fetchall()

                lista_sch_b36_10 = ['Sugestão da ferramenta']
                lista = natsorted([sch[0] for sch in dados])
                lista_sch_b36_10 += lista

                return lista_sch_b36_10

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def lista_sch_b36_19(self):
        # Método que cria a lista de SCH (B36.19) do tubo que deve ser apresentada no front-end.
        conn = self.conexao_banco()
        try:
            with conn.cursor() as cursor:
                sql1 = 'SELECT distinct tb_b36_19_sch FROM db_espessura.tb_b36_19'
                cursor.execute(sql1)
                dados = cursor.fetchall()

                lista_sch_b36_19 = ['Sugestão da ferramenta']
                lista = natsorted([sch[0] for sch in dados])
                # Sem esta linha a lista fica fora de uma ordem lógica: ['10S', '40S', '5S', '80S']
                lista_sch_b36_19 += lista

                return lista_sch_b36_19

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    @staticmethod
    def lista_norma_flange():
        # Método que cria a lista de norma do flange que deve ser apresentada no front-end.
        lista_norma_flange = ['ASME B16.5']
        return lista_norma_flange

    def lista_classe_pressao(self):
        # Método que cria a lista de classe de pressão que deve ser apresentada no front-end.
        conn = self.conexao_banco()
        try:
            with conn.cursor() as cursor:
                sql1 = 'SELECT distinct tb_b16_5_t_classe FROM db_espessura.tb_b16_5_tabelas'
                cursor.execute(sql1)
                dados = cursor.fetchall()

                lista_classe_pressao = ['Sugestão da ferramenta']
                lista_classe_pressao += [int(pressao[0]) for pressao in dados]

                return lista_classe_pressao

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def carrega_dados_tubo(self, conn):
        # Método para carregar os dados da tubulação
        try:
            with conn.cursor() as cursor:

                # Carrega os dados da tubulação - Tab - A1M da B31.3
                sql1 = 'SELECT * FROM db_espessura.tb_a_1m WHERE tb_a1m_material = ?'
                cursor.execute(sql1, self.material['material'])
                dados_tubulacao = cursor.fetchall()

                if not dados_tubulacao:
                    raise Exception('Material de tubo não encontrado no banco de dados.')

                if not self.sch == 'Sugestão da ferramenta':
                    # Se o usuário informou o SCH puxa-se os dados para o cálculo com o SCH informado.
                    # Carrega os dados dimensionais da tubulação - ASME B36.10M ou ASME B36.19M
                    if self.norma_dimensional == 'ASME B36.10':
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_10 where tb_b36_10_sch = ? and tb_b36_10_nps between %s and %s' % (self.nps1, self.nps2)
                        cursor.execute(sql2, self.sch)
                        dados_tubulacao_dimensional = cursor.fetchall()

                        if not dados_tubulacao_dimensional:
                            raise Exception('Dados dimensionais para o tubo não encontrados no banco de dados. Por favor revise a faixa de diâmetros ou o SCH.')

                    else:
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_19 where tb_b36_19_sch = ? and tb_b36_19_nps between %s and %s' % (self.nps1, self.nps2)
                        cursor.execute(sql2, self.sch)
                        dados_tubulacao_dimensional = cursor.fetchall()

                    if not dados_tubulacao_dimensional:
                        raise Exception('Dados dimensionais para o tubo não encontrados no banco de dados. Por favor revise a faixa de diâmetros ou o SCH.')

                else:
                    # Caso o usuário deixe o SCH em branco puxa-se os dados para calcular o tubo com SCH ideal nas condições de trabalho informada.
                    # Carrega os dados dimensionais da tubulação - ASME B36.10M ou ASME B36.19M - em um dicionário que tem o SCH como chave.
                    dados_tubulacao_dimensional = {}
                    if self.norma_dimensional == 'ASME B36.10':
                        # Carrega todos os SCHs (ASME B36.10) disponíveis no banco de dados para a faixa de diâmetro informada.
                        # Criará um dicionário tendo os SCHs como chaves.
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_10 where tb_b36_10_nps between %s and %s' % (self.nps1, self.nps2)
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

                    else:
                        # Carrega todas os SCHs (ASME B36.19) disponíveis no banco de dados para a faixa de diâmetro informada.
                        # Variáveis que serão usadas para separar os dados por SCH.
                        sql2 = 'SELECT * FROM db_espessura.tb_b36_19 where tb_b36_19_nps between %s and %s' % (self.nps1, self.nps2)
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

    def carrega_dados_flange(self, conn):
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

                    if not self.classe_pressao == 'Sugestão da ferramenta':
                        # Se o usuário informou uma classe de pressão, calcula-se para a classe de pressão informada
                        # Carrega dados de pressão e temperatura do flange escolhido pelo usuário
                        sql2 = 'SELECT tb_b16_5_t_temp, tb_b16_5_t_pressao FROM db_espessura.tb_b16_5_tabelas where tb_b16_5_t_tabela = ? and tb_b16_5_t_classe = ?'
                        cursor.execute(sql2, tabela_flange[0][0], self.classe_pressao)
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

    def calcula_flange_ideal_e_faixa_aplicacao(self):
        # Método que calcula o flange ideal e faixa de aplicação. Com base nos dados de temperatura e pressão fornecidos
        # pelo usuário, esse método escolhe o flange de menor classe de pressão que satisfaça a pressão de trabalho na
        # temperatura fornecida (Caso o usuário não informe uma classe de pressão).
        # Em seguida, calcula a faixa de aplicação até a temperatura fornecida pelo usuário.

        faixa_aplicacao_temperatura, faixa_aplicacao_pressao = [], []

        conn = self.conexao_banco()
        dados_flange_tabela = self.carrega_dados_flange(conn)

        if not self.classe_pressao == 'Sugestão da ferramenta':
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

            # Cálculo da faixa de aplicação.
            if self.temperatura / 50 <= 10:
                # Verifica se com uma escala de 50 o número de temperaturas exibidas são menores que 10.
                faixa_aplicacao_temperatura += [t for t in range(50, self.temperatura, 50)]
                faixa_aplicacao_temperatura += [self.temperatura]
            elif self.temperatura / 100 <= 10:
                # Verifica se com uma escala de 100 o número de temperaturas exibidas são menores que 10.
                faixa_aplicacao_temperatura += [t for t in range(50, self.temperatura, 100)]
                faixa_aplicacao_temperatura += [self.temperatura]
            else:
                # Cria uma escala maior que 100, baseado na temperatura de trabalho fornecida.
                faixa_aplicacao_temperatura += [t for t in range(50, self.temperatura, int(self.temperatura / 9))]
                faixa_aplicacao_temperatura += [self.temperatura]

            for t in faixa_aplicacao_temperatura:
                faixa_aplicacao_pressao += [interp(t, dados_ft_temp, dados_ft_pressao)]

            faixa_aplicacao_temperatura = [round(temperatura, 2) for temperatura in faixa_aplicacao_temperatura]
            faixa_aplicacao_pressao = [round(pressao, 2) for pressao in faixa_aplicacao_pressao]

            return faixa_aplicacao_pressao, faixa_aplicacao_temperatura

        else:
            # Para que o funcionamento seja o mais correto preciso garantir que o cálculo seja feito na ordem da
            # menor para a maior classe de pressão. Não consigo garantir que o banco de dados e/ou o dicionário estarão
            # sempre na ordem correta.
            # Para isso, criei uma lista ordenada da menor classe de pressão para a maior.
            classe_pressao_ordenada = [150, 300, 400, 600, 900, 1500, 2500]
            for classe in classe_pressao_ordenada:
                # Interpolação dos dados usando a temperatura como referência.
                # Antes de fazer a interpolação deve-se separar os dados retirados do banco de dados em listas.
                # O banco de dados retorna uma lista de tuplas.
                classe_escolhida = 0
                dados_ft_temp = [t[0] for t in dados_flange_tabela[classe]]

                if self.temperatura > dados_ft_temp[-1]:
                    # Verifica se a temperatura inserida pelo usuário extrapola o limite da tabelada
                    raise Exception(f'A temperatura informada extrapola a temperatura máxima ({dados_ft_temp[-1]}°C) da '
                                    f'norma B16.5 para o material {self.material_flange}. Por favor, forneça outro valor'
                                    f' de temperatura ou escolha outro material para o flange.')

                dados_ft_pressao = [p[1] for p in dados_flange_tabela[classe]]
                pressao_flange = interp(self.temperatura, dados_ft_temp, dados_ft_pressao)

                if pressao_flange >= self.pressao:
                    # Se a pressão do flange de dada classe for maior ou igual à apresentada pelo usuário, o flange irá
                    # suportar as condições de trabalho. Portanto será a classe escolhida.
                    classe_escolhida = classe

                    # Cálculo da faixa de aplicação.

                    if self.temperatura / 50 <= 10:
                        # Verifica se com uma escala de 50 o número de temperaturas exibidas são menores que 10.
                        faixa_aplicacao_temperatura += [t for t in range(50, self.temperatura, 50)]
                        faixa_aplicacao_temperatura += [self.temperatura]
                    elif self.temperatura / 100 <= 10:
                        # Verifica se com uma escala de 100 o número de temperaturas exibidas são menores que 10.
                        faixa_aplicacao_temperatura += [t for t in range(50, self.temperatura, 100)]
                        faixa_aplicacao_temperatura += [self.temperatura]
                    else:
                        # Cria uma escala maior que 100, baseado na temperatura de trabalho fornecida.
                        faixa_aplicacao_temperatura += [t for t in range(50, self.temperatura, int(self.temperatura / 9))]
                        faixa_aplicacao_temperatura += [self.temperatura]

                    for t in faixa_aplicacao_temperatura:
                        faixa_aplicacao_pressao += [interp(t, dados_ft_temp, dados_ft_pressao)]

                    faixa_aplicacao_temperatura = [round(temperatura, 2) for temperatura in faixa_aplicacao_temperatura]
                    faixa_aplicacao_pressao = [round(pressao, 2) for pressao in faixa_aplicacao_pressao]

                    return classe_escolhida, faixa_aplicacao_pressao, faixa_aplicacao_temperatura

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

        if nps.get(self.nps1):
            self.nps1 = nps[self.nps1]
        else:
            self.nps1 = float(self.nps1)
        if nps.get(self.nps2):
            self.nps2 = nps[self.nps2]
        else:
            self.nps2 = float(self.nps2)

    def interpolacao_dados_tubo(self, dados_tub, dados_tub_dim, dados_coef_w, dados_coef_y):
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

        if not self.sch == 'Sugestão da ferramenta':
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
        else:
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

        return tensao_adm, coeficiente_w, coeficientes_y

    def espessura_reduzida(self, spec, dados_tub):
        if not self.sch == 'Sugestão da ferramenta':
            if spec == 'A358':
                # ASTM A358 (1998) - 7.1.4
                for s in range(len(dados_tub)):
                    dados_tub[s][4] = dados_tub[s][4] - 0.3 - self.espessura_corrosao
            else:
                # Tolarência de fabricação de 12,5%
                for s in range(len(dados_tub)):
                    dados_tub[s][4] = (dados_tub[s][4] * 0.875) - self.espessura_corrosao
        else:
            if spec == 'A358':
                # ASTM A358 (1998) - 7.1.4
                for sch in dados_tub.keys():
                    n = 0
                    for dados in dados_tub[sch]:
                        dados_tub[sch][n][4] = (dados[4] - 0.3) - self.espessura_corrosao
                        n += 1
            else:
                # Tolarência de fabricação de 12,5%
                for sch in dados_tub.keys():
                    n = 0
                    for dados in dados_tub[sch]:
                        dados_tub[sch][n][4] = (dados[4] * 0.875) - self.espessura_corrosao
                        n += 1

        return dados_tub

    @staticmethod
    def calc_pmta(tensao_adm, coef_e, coef_w, diam_ext, espess_red, coef_y):
        # 304.1.2(b) For t ≥ D/6 or for P/SE > 0.385, calculation of pres-
        # sure design thickness for straight pipe requires special
        # consideration of factors such as theory of failure,
        # effects of fatigue, and thermal stress.
        #
        # De acordo com 304.1.2(b) para D/t <= 6 ou P/SE > 0.385,
        # requer-se considerações especiais de fatores tais como
        # teoria da falha, efeitos da fadiga e tensões térmicas para
        # cálculo da espessura de tubos retos devida à pressão interna.

        pressao = (2 * espess_red * tensao_adm * coef_e * coef_w) / (diam_ext - 2 * espess_red * coef_y)
        pressao = pressao * 10  # MPa para bar

        if (diam_ext / espess_red) <= 6 or (pressao / (tensao_adm * coef_e)) > 0.385:
            # Quando ocorre um caso como citado nos comentários acima a equação 3a da norma B31.3 não pode ser usada.
            pressao = 0

        return pressao

    def calcula_pmta_tubo(self):
        self.converte_nps()
        conexao = self.conexao_banco()
        dados_tub, dados_tub_dimen, coeficiente_e, dados_coef_w, dados_coef_y = self.carrega_dados_tubo(conexao)
        dados_tub_dimen = self.espessura_reduzida(dados_tub[0][0], dados_tub_dimen)
        tensao_adm, coeficiente_w, coeficientes_y = self.interpolacao_dados_tubo(dados_tub, dados_tub_dimen, dados_coef_w, dados_coef_y)

        if not self.sch == 'Sugestão da ferramenta':
            pmtas = [self.calc_pmta(tensao_adm, coeficiente_e, coeficiente_w, dados_tub_dimen[s][3], dados_tub_dimen[s][4], coeficientes_y[s]) for s in range(len(dados_tub_dimen))]
            pmta = round(min(pmtas), 2)  # recebe o menor valor das PMTAs calculadas
            if pmta == 0:
                raise Exception(
                    f'A configuração do tubo de {self.material["material"]} - {self.material["fabricacao"]}, '
                    f'com faixa de diâmetro entre {self.nps1} e {self.nps2} e SCH de {self.sch} não suporta essa '
                    f'condição de trabalho.')
            return pmta
        else:
            # Nesta parte do código será calculada as pmtas para cada SCH (chave do dicionário).
            # Para que o funcionamento seja o mais correto preciso garantir que o cálculo seja feito na ordem do
            # SCH menor para o maior. Não consigo garantir que o banco de dados e/ou o dicionário estarão na ordem.
            # Para isso, criei uma lista ordenada do menor SCH para o maior.
            # No futuro, se algum outro SCH for adicionado no banco a lista deve ser alterada.
            if self.norma_dimensional == 'ASME B36.10':
                # SCH 40 e STD têm espessuras de parede idênticas até NPS 10, diâmetros maiores têm espessuras de parede no SCH STD de 9,53 mm e SCH 40 maiores que 9,53 mm
                # SCH 80 e XS têm espessuras de parede idênticas até NPS 8, diâmetros maiores têm espessuras de parede no SCH XS de 12,70 mm e SCH 40 maiores que 12,70 mm
                # O NPS 12 é o único diâmetro no qual a espessura da parede do SCH 140 é maior que o XXS
                sch_ordem = ['5', '10', '20', '30', 'STD', '40', '60', 'XS', '80', '100', '120', '140', 'XXS', '160']
            else:
                sch_ordem = ['5S', '10S', '40S', '80S']
            for sch in sch_ordem:
                pmtas = [self.calc_pmta(tensao_adm, coeficiente_e, coeficiente_w, dados_tub_dimen[sch][s][3], dados_tub_dimen[sch][s][4], coeficientes_y[sch][s]) for s in range(len(dados_tub_dimen[sch]))]
                if min(pmtas) >= self.pressao:
                    pmta = round(min(pmtas), 2)
                    return pmta, sch

            # Se saiu do laço significa que a configuração não suporta as condição de trabalho, isto é, nenhuma das
            # menores PMTAs calculadas é maior que a pressão de trabalho informada pelo usuário ou a configuração
            # foge do escopo da equação 3a da norma B31.3.
            raise Exception(f'A configuração do tubo de {self.material["material"]} - {self.material["fabricacao"]}, '
                            f'com faixa de diâmetro entre {self.nps1}" e {self.nps2}" não suporta essa condição de '
                            f'trabalho para nenhum dos SCH disponíveis no banco de dados ou essa configuração foge do'
                            f' escopo da equação 3a da norma B31.3.')


if __name__ == '__main__':

    """
    Código abaixo para testar várias configurações.
    """
    norma_dimen = 'ASME B36.19'
    norma_fl = 'ASME B16.5'
    classe_p = 'Sugestão da ferramenta'
    nps01 = '1/2'
    nps02 = '10'
    sch_ = 'Sugestão da ferramenta'
    tmax = 293  # Em °C
    pmax = 25  # Em bar
    espessura_corr = 0
    temps_faixa_aplicacao = []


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

    obj = Espessura(norma_dimen, norma_fl, classe_p, material_pipe, nps01, nps02, sch_, tmax, pmax, espessura_corr, material_fl)
    print()
    print(obj.lista_classe_pressao())
    print(obj.lista_norma_flange())
    print(obj.lista_sch_b36_19())
    print(obj.lista_sch_b36_10())
    print(obj.lista_norma_dimensional_tubo())
    print(obj.lista_nps())
    print(*obj.lista_materiais_e_obs_flanges(), sep='\n')

    print()
    if not classe_p == 'Sugestão da ferramenta':
        f_a_pressao, f_a_temp = obj.calcula_flange_ideal_e_faixa_aplicacao()
    else:
        classe_de, f_a_pressao, f_a_temp = obj.calcula_flange_ideal_e_faixa_aplicacao()

    if not sch_ == 'Sugestão da ferramenta':
        p_max = obj.calcula_pmta_tubo()
        sch_ideal = ''
    else:
        p_max, sch_ideal = obj.calcula_pmta_tubo()

    print(f'Condição de trabalho')
    print(f'Temperatura: {tmax} °C')
    print(f'Pressão:     {pmax} bar')

    print()
    print("=" * 120)
    print(f'{"FAIXA DE APLICAÇÃO":^120}')
    print('Temperatura (°C)', end='\t\t\t')
    for temp in f_a_temp:
        print(f'{temp:>10}', end='')
    print()
    print('Pressão (bar)   ', end='\t\t\t')
    for p in f_a_pressao:
        print(f'{p:>10}', end='')
    print()
    print("=" * 120)
    print()
    print(f'Material do flange {material_fl}')

    if not classe_p == 'Sugestão da ferramenta':
        print(f'Classe de pressão do flange: {int(classe_p)} lbs')
        print(f'Essa classe de pressão não irá suportar a condição de trabalho informada visto que {f_a_pressao[-1]} bar é menor que {pmax} bar') if (f_a_pressao[-1] < pmax) else print('Essa classe de pressão irá suportar a condição de trabalho informada')
    else:
        print(f'Classe de pressão do flange: {int(classe_de)} lbs')
    print()

    if not sch_ == 'Sugestão da ferramenta':
        print(
            f'Para a tubulação de material {material_pipe["material"]} - {material_pipe["fabricacao"]}, diâmetros entre {nps01.strip()}" e {nps02.strip()}", SCH {sch_.strip()} e '
            f'temperatura de {tmax}°C a pressão máxima suportada é de {p_max} Bar')
        print(f'Como a PMTA ({p_max} bar) é menor que a Pressão de Projeto ({pmax} bar), recomenda-se escolher outra configuração.') if pmax > p_max else print(f'{p_max} bar > {pmax} bar. OK')
    else:
        print(
            f'Para a tubulação de material {material_pipe["material"]} - {material_pipe["fabricacao"]}, diâmetros entre {nps01.strip()}" e {nps02.strip()}", '
            f'a temperatura de {tmax}°C, recomenda-se o SCH de {sch_ideal.strip()} que suporta pressão máxima de {p_max} Bar')
