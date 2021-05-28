"""
Criado em Qua Mar 17 13:04:00 2021

Cálculo da espessura de parede de tubulações devido à pressão interna ou,
cálculo da pressão máxima suportada pela tubulação de espessura conhecida.
Referência: ASME B31.3 - 2018
"""
import pyodbc
from numpy import interp

"""

        DEPOIS: FAZER LÓGICA E DEIXA COMO UM MÉTODO DENTRO DO CÓDIGO QUE O MARCELO PUXA DIRETO NO FRONT-END

Listas para o front-end:
    classe de pressão = ['150', '300', '400', '600', '900', '1500', '2500']
    nps = ['1/2', '3/4', '1', '1 1/4', '1 1/2', '2', '2 1/2', '3', '3 1/2', '4', '5', '6', '8', '10', '12', '14', '13', '16', '18', '20', '22', '24', '26', '28', '30', '32', '34', '36', '38', '40', '42', '44', '46', '48']
    norma_dimensional_tub = ['ASME B36.10', 'ASME B36.19']
    sch_b36_10 = ['5', '10', '30', '40', 'STD', '80', '160', 'XS', 'XXS', '120', '20', '60', '100', '140']
    sch_b36_19 = ['5S', '10S', '40S', '80S']
    norma_flange = ['B16.5']
"""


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

    def __init__(self, norma_dimensional, material, nps1, nps2, sch, temperatura, espessura_corrosao,
                 material_flange, classe_pressao, temps_faixa_aplicacao):
        self.norma_dimensional = norma_dimensional.strip()
        self.material = material
        self.nps1 = nps1.strip()
        self.nps2 = nps2.strip()
        self.sch = sch.strip()
        self.temperatura = temperatura
        self.espessura_corrosao = espessura_corrosao
        self.material_flange = material_flange
        self.classe_pressao = classe_pressao
        self.faixa_aplicacao_temperatura = temps_faixa_aplicacao

    @staticmethod
    def conexao_banco():
        # Método que faz a conexão com o banco de dados
        conexao = pyodbc.connect('DRIVER={MySQL ODBC 8.0 ANSI Driver};'
                                 'SERVER=127.0.0.1;'
                                 'DATABASE=db_espessura;'
                                 'UID=root;'
                                 'PWD=123;')
        return conexao

    def carrega_dados_tubo(self, conn):
        # Método para carregar os dados da tubulação
        try:
            with conn.cursor() as cursor:

                # Carrega os dados da tubulação - Tab - A1M da B31.3
                sql1 = 'SELECT * FROM db_espessura.tb_a_1m WHERE tb_a1m_material = ?'
                cursor.execute(sql1, self.material['material'])
                dados_tubulacao = cursor.fetchall()

                # Carrega os dados dimensionais da tubulação - ASME B36.10M ou ASME B36.19M
                if norma_dimensional == 'ASME B36.10':
                    sql2 = 'SELECT * FROM db_espessura.tb_b36_10 where tb_b36_10_sch = ? and tb_b36_10_nps between %s and %s' % (self.nps1, self.nps2)
                    cursor.execute(sql2, self.sch)
                    dados_tubulacao_dimensional = cursor.fetchall()
                else:
                    sql3 = 'SELECT * FROM db_espessura.tb_b36_19 where tb_b36_19_sch = ? and tb_b36_19_nps between %s and %s' % (self.nps1, self.nps2)
                    cursor.execute(sql3, self.sch)
                    dados_tubulacao_dimensional = cursor.fetchall()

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

                return dados_tubulacao, dados_tubulacao_dimensional, coef_e[0][0], dados_coef_w, dados_coef_y

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def carrega_dados_flange(self, conn):
        # Método para carregar os dados do flange
        try:
            with conn.cursor() as cursor:

                # Carrega dados do flange escolhido pelo usuário
                sql1 = 'SELECT * FROM db_espessura.tb_b16_5_materiais where tb_b16_5_m_material = ?'
                cursor.execute(sql1, self.material_flange)
                dados_flange_material = cursor.fetchall()

                # Carrega dados de pressão e temperatura do flange escolhido pelo usuário
                sql2 = 'SELECT * FROM db_espessura.tb_b16_5_tabelas where tb_b16_5_t_tabela = ? and tb_b16_5_t_classe = ?'
                cursor.execute(sql2, dados_flange_material[0][3], self.classe_pressao)
                dados_flange_tabela = cursor.fetchall()

                return dados_flange_tabela

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def lista_materiais_e_obs_flanges(self):
        # Método que cria a lista de materiais que deve ser apresentada no front-end e observações para os flanges.
        conn = self.conexao_banco()
        try:
            with conn.cursor() as cursor:
                sql1 = 'SELECT distinct tb_a1m_spec, tb_a1m_grau, tb_a1m_material FROM db_espessura.tb_a_1m'
                cursor.execute(sql1)
                dados_materiais = cursor.fetchall()

                sql2 = 'SELECT * FROM db_espessura.tb_a_1a_1b'
                cursor.execute(sql2)
                dados_fabricacao = cursor.fetchall()

                sql3 = 'SELECT tb_b16_5_m_material, tb_b16_5_m_n1_t, tb_b16_5_m_n2_t, tb_b16_5_m_n3_t, tb_b16_5_m_n4_t ' \
                       'FROM db_espessura.tb_b16_5_materiais'
                cursor.execute(sql3)
                dados_flange = cursor.fetchall()

        except ValueError as erro:
            print(erro)
        finally:
            conn.close()

        lista_materiais_tub = []
        for material in dados_materiais:
            for fabricacao in dados_fabricacao:
                if material[0] == fabricacao[0]:
                    lista_materiais_tub += [str(f'{material[2]} - {fabricacao[1]}')]

        lista_materiais_flange = []
        lista_materiais_flange += [n[0] for n in dados_flange]

        # Verifica se há pelo menos uma observação para cada material, se existe adiciona o material como
        # chave e a(s) observação(oes) como valor(es) no dicionário.
        obs_flanges = {}
        for n in dados_flange:
            for m in range(1, 5, 1):
                if n[m]:
                    obs_flanges.update({n[0]: [n[s] for s in range(1, 5, 1) if n[s] != ""]})

        return lista_materiais_tub, lista_materiais_flange, obs_flanges

    def converte_nps(self):
        # Método para converter o valor de entrada do nps de string em float para fazer a busca no bd sem erros.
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

        """
        Antes de fazer a interpolação deve-se separar os dados individuais em listas separadas.
        O banco de dados retorna uma lista de tuplas.
        """
        dados_tub_temp = [n[5] for n in dados_tub]
        dados_tub_tensao = [n[6] for n in dados_tub]
        dados_cw_temp = [n[0] for n in dados_coef_w]
        dados_cw_w = [n[1] for n in dados_coef_w]
        dados_cy_temp = [n[1] for n in dados_coef_y]
        dados_cy_y = [n[2] for n in dados_coef_y]

        # Interpolação dos dados
        tensao_adm = interp(self.temperatura, dados_tub_temp, dados_tub_tensao)
        coeficiente_w = interp(self.temperatura, dados_cw_temp, dados_cw_w)
        coeficientes_y = []
        for n in dados_tub_dim:
            # Verifica a condição t < D / 6 para determinar o coeficiente Y
            if (n[3] / n[4]) > 6:
                coeficientes_y += [interp(self.temperatura, dados_cy_temp, dados_cy_y)]
            else:
                """
                Y = (d + 2 * c) / (D + d + 2 * c) se D/t <= 6
                """
                coeficientes_y += [((n[3] - 2 * n[4]) - 2 * self.espessura_corrosao) / (
                            2 * (n[3] - n[4] + self.espessura_corrosao))]

        return tensao_adm, coeficiente_w, coeficientes_y

    def interpolacao_dados_flange(self, dados_flange_tabela):
        # Método que faz a interpolação dos dados usando a temperatura como referência.

        """
        Antes de fazer a interpolação deve-se separar os dados individuais em listas separadas.
        O banco de dados retorna uma lista de tuplas.
        """
        dados_ft_temp = [n[1] for n in dados_flange_tabela]
        dados_ft_pressao = [n[3] for n in dados_flange_tabela]

        pressao_flange = interp(self.temperatura, dados_ft_temp, dados_ft_pressao)

        return pressao_flange

    def espessura_reduzida(self, spec, dados_tub_dimen):
        if spec == 'A358':
            # ASTM A358 (1998) - 7.1.4
            espessuras = [((s[4] - 0.3) - self.espessura_corrosao) for s in dados_tub_dimen]
        else:
            # Tolarência de fabricação de 12,5%
            espessuras = [((s[4] * 0.875) - self.espessura_corrosao) for s in dados_tub_dimen]

        return espessuras

    @staticmethod
    def calc_pmta(espess_red, tensao_adm, coef_e, coef_w, diam_ext, coef_y):
        p = (2 * espess_red * tensao_adm * coef_e * coef_w) / (diam_ext - 2 * espess_red * coef_y)
        return p

    @staticmethod
    def calc_pressao_flange(pressao_fl):
        # Converte de bar para MPa
        return pressao_fl / 10

    def calcula_pmta_tubo(self):
        self.converte_nps()
        conexao = self.conexao_banco()
        dados_tub, dados_tub_dimen, coeficiente_e, dados_coef_w, dados_coef_y = self.carrega_dados_tubo(conexao)
        tensao_adm, coeficiente_w, coeficientes_y = self.interpolacao_dados_tubo(dados_tub, dados_tub_dimen, dados_coef_w, dados_coef_y)
        espessuras_reduzida = self.espessura_reduzida(dados_tub[0][0], dados_tub_dimen)
        pmtas = [self.calc_pmta(espessuras_reduzida[s], tensao_adm, coeficiente_e, coeficiente_w, dados_tub_dimen[s][3], coeficientes_y[s]) for s in range(len(dados_tub_dimen))]

        # faixa_aplicacao_pressao = self.faixa_aplicacao(dados_flange_tabela)

        ##########              TESTE           #######

        print(f'{[s for s in dados_tub_dimen]}\n{len(dados_tub_dimen)}')

        print(f'nps1:', self.nps1)
        print(f'nps2:', self.nps2)
        print(f'sch:', self.sch)
        ##########              TESTE           #######

        pmta = round(min(pmtas), 2)  # recebe o menor valor das PMTAs calculadas

        # self.faixa_aplicacao_temperatura = [round(temperatura, 2) for temperatura in self.faixa_aplicacao_temperatura]
        # faixa_aplicacao_pressao = [round(pressao, 2) for pressao in faixa_aplicacao_pressao]

        return pmta

    def calcula_pmta_flange(self):
        conexao = self.conexao_banco()
        dados_flange_tabela = self.carrega_dados_flange(conexao)
        pressao_fl = self.interpolacao_dados_flange(dados_flange_tabela)
        pressao_flange = self.calc_pressao_flange(pressao_fl)
        pressao_flange = round(pressao_flange, 2)
        return pressao_flange

    def calcula_faixa_aplicacao(self):
        # Método para calcular a faixa de aplicação, dada a temperatura pega-se a pressão máxima de trabalho do flange.
        faixa_aplic_p = []
        conexao = self.conexao_banco()
        dados_flange_tabela = self.carrega_dados_flange(conexao)
        """
        Antes de fazer a interpolação deve-se separar os dados individuais em listas separadas.
        O banco de dados retorna uma lista de tuplas.
        """
        dados_ft_temp = [n[1] for n in dados_flange_tabela]
        dados_ft_pressao = [n[3] for n in dados_flange_tabela]

        if self.faixa_aplicacao_temperatura:
            # verifica se o usuário informou valores de temperaturas nos campos da faixa de aplicação.
            for temp in self.faixa_aplicacao_temperatura:
                faixa_aplic_p += [interp(temp, dados_ft_temp, dados_ft_pressao)]
        else:
            # Lógica para criar a lista de temperaturas da faixa de aplicação
            if self.temperatura / 50 <= 10:
                # Verifica se com uma escala de 50 o número de temperaturas exibidas são menores que 10.
                self.faixa_aplicacao_temperatura += [n for n in range(50, self.temperatura, 50)]
                self.faixa_aplicacao_temperatura += [self.temperatura]
            elif self.temperatura / 100 <= 10:
                # Verifica se com uma escala de 100 o número de temperaturas exibidas são menores que 10.
                self.faixa_aplicacao_temperatura += [n for n in range(50, self.temperatura, 100)]
                self.faixa_aplicacao_temperatura += [self.temperatura]
            else:
                # Cria uma escala maior que 100, baseado na temperatura de trabalho fornecida.
                self.faixa_aplicacao_temperatura += [n for n in range(50, self.temperatura, int(self.temperatura / 10))]
                self.faixa_aplicacao_temperatura += [self.temperatura]

            for temp in self.faixa_aplicacao_temperatura:
                faixa_aplic_p += [interp(temp, dados_ft_temp, dados_ft_pressao)]

        self.faixa_aplicacao_temperatura = [round(temperatura, 2) for temperatura in self.faixa_aplicacao_temperatura]
        faixa_aplic_p = [round(pressao, 2) for pressao in faixa_aplic_p]

        return faixa_aplic_p, self.faixa_aplicacao_temperatura


if __name__ == '__main__':

    """
    Código abaixo para testar várias configurações.
    """
    norma_dimensional = 'ASME B36.10'
    nps1 = '1'
    nps2 = '14'
    sch = '80'
    temperatura = 320
    espessura_corrosao = 1.3
    classe_pressao = 600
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
    for mat in materiais:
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
    material = {'material': mater[escolha][0], 'fabricacao': mater[escolha][1]}
    print()

    # Cria uma lista para escolher o material e classe de pressão do flange
    m = 0
    print('=' * 100)
    print('Materias para flanges:')
    for n in materiais_flanges:
        print(f'\t[{m}] \t{n[0]}')
        m += 1
    print('=' * 100)
    print()
    material_flange = int(input('Tag do material do flange: '))
    print(materiais_flanges[material_flange][0])
    material_flange = materiais_flanges[material_flange][0]

    print()
    n_temps_faixa_aplicacao = int(input('Quantas temperaturas têm na faixa de aplicação? [0-10]: '))
    for n in range(n_temps_faixa_aplicacao):
        temps_faixa_aplicacao += [float(input(f'Digite o valor da {n+1}ª temperatura da faixa de aplicação: '))]

    temps_faixa_aplicacao = sorted(temps_faixa_aplicacao)

    obj = Espessura(norma_dimensional, material, nps1, nps2, sch, temperatura, espessura_corrosao,
                    material_flange, classe_pressao, temps_faixa_aplicacao)

    p_max = obj.calcula_pmta_tubo()
    p_fl = obj.calcula_pmta_flange()
    f_a_pressao, f_a_temp = obj.calcula_faixa_aplicacao()
    print()
    print("="*120)
    print(f'{"FAIXA DE APLICAÇÃO":^120}')
    print('Temperatura (°C)', end='\t\t\t')
    for temp in f_a_temp:
        print(f'{temp}', end='   ')
    print()
    print('Pressão (bar)', end='\t\t\t')
    for pressao in f_a_pressao:
        print(f'{pressao}', end='   ')
    print()
    print("="*120)
    print(f'Pressão para o flange {material_flange}, de classe de pressao de {classe_pressao} a {temperatura} °C: {p_fl} MPa')
    print(
        f'Para a tubulação de material {material["material"]} - {material["fabricacao"]}, diâmetros entre {nps1.strip()}" e {nps2.strip()}", sch {sch.strip()} a '
        f'temperatura de {temperatura}°C suporta pressão máxima de {p_max} MPa')
    print(f'Como a PMTA do flange é maior que a PMTA do tubo essa configuração não é segura' if p_fl > p_max else f'OK')
