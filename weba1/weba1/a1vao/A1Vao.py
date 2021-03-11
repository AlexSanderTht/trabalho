"""
Criado em Qui Fev 25 08:45:35 2021
"""
import pyodbc
import math
from numpy import interp


class A1Vao:
    # Definir no início do projeto
    coeficiente_seguranca = 2
    # Valor padrão
    tolerancia_fabricacao = 12.5

    # Listas que devem aparecer no site para o usuário
    lista_materiais = ['A53 B', 'A106 B', 'API 5L B', 'A312 TP 304L', 'A358 304L', 'A312 TP 316L', 'A358 316L', 'FRP']
    fluidos = ['Líquido', 'Gás', 'Usuário']
    isolamentos = ['Lã de rocha - 60', 'Lã de rocha - 120', 'Sem isolamento', 'Usuário']
    """
    A lista abaixo pode ser retirada do banco de dados com o comando SELECT distinct NPS FROM db_vao.dados_normas_guias_catalogos;
    """
    lista_nps = ['1/2', '3/4', '1', '1.1/2', '1.1/4', '2', '3', '2.1/2', '4', '6', '5', '8', '10', '12', '14', '16',
                 '18', '20', '24', '22', '26', '28', '30', '32', '34', '36', '38', '40', '42', '44', '46', '48']
    """
    A lista abaixo pode ser retirada do banco de dados com o comando SELECT distinct SCH FROM db_vao.dados_normas_guias_catalogos;
    """
    lista_sch = ['XXS', '160', '80', 'XS', '40S', '40', 'STD', '10S', '5S', '50#', '100#', '150#', '300#', '120', '140',
                 '60', '30', '20', '100', '10', '-']
    lista_criterio_flecha = ['DN  1/2"', 'DN  3/4"', 'DN  1"', 'DN  1.1/2"', 'DN ≥ 2"', 'Usuário']

    def __init__(self, temp, fluido, mat, espess_corro, isolam,
                 espessura_isolam, crite_flecha, nps, sch, densidade_fluido_usuario=None, densidade_isolamento_usuario=None, sobrecarga_distribuida=0, valor_flecha_usuario=None):
        self.temperatura = temp
        self.fluido = fluido
        self.densidade_fluido_usuario = densidade_fluido_usuario
        self.material = mat
        self.espessura_corrosao = espess_corro
        self.isolamento = isolam
        self.densidade_isolamento_usuario = densidade_isolamento_usuario
        self.espessura_isolamento = espessura_isolam
        self.criterio_flecha = crite_flecha
        self.valor_flecha_usuario = valor_flecha_usuario
        self.nps = nps
        self.sch = sch
        self.sobrecarga_distribuida = sobrecarga_distribuida

    def converte_temperatura(self):
        # Converte temperatura de Celsius para Fahrenheit
        resultado = self.temperatura * 1.8 + 32
        return resultado

    def conexao_banco(self):
        # Cria a conexão com o banco de dados
        return pyodbc.connect('DRIVER={MySQL ODBC 8.0 ANSI Driver}; SERVER=localhost; UID=root; PWD=123; DATABASE=db_vao; charset=utf8mb4')

    def carrega_dados(self, conn):
        # Método para pegar os dados à tubulação recebida via dados de entrada do usuário
        try:
            with conn.cursor() as cursor:
                sql = 'Select NormaDimensional, NPS, DN, OD, SCH, Wall, Wpe FROM dados_normas_guias_catalogos WHERE ' \
                      'NPS = ? and SCH = ?'
                cursor.execute(sql, self.nps, self.sch)
                dados = cursor.fetchall()
                return dados[0]
        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def carrega_propriedades_metalicos(self, conn):
        # Método para pegar as propriedades (tabela ASME B31.3) de um dado material.
        try:
            with conn.cursor() as cursor:
                sql = 'Select Temperatura, TensaoAdmissivel, ModuloElasticidade, Densidade FROM ' \
                      'propriedades_asme_b31_3 WHERE SpecGrade = ?'
                cursor.execute(sql, self.material)
                propriedades = cursor.fetchall()
                temp = []
                tensao_adm = []
                modulo_elast = []
                for n in range(len(propriedades)):
                    temp.append(propriedades[n][0])
                    tensao_adm.append(propriedades[n][1])
                    modulo_elast.append(propriedades[n][2])
                    densidade = propriedades[0][3]
                    # A densidade é constante para todos materiais, podemos pegar qualquer um. Peguei o primeiro.
                return temp, tensao_adm, modulo_elast, densidade

        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def carrega_propriedades_frp(self, conn):
        # Método para pegar as propriedades do FRP
        try:
            with conn.cursor() as cursor:
                sql = 'Select Densidade, Moduloelasticidade, TensaoRuptura FROM propriedades_frp WHERE ' \
                      'Material LIKE "%Manta%"'
                cursor.execute(sql)
                manta = cursor.fetchall()

                sql = 'Select Densidade, Moduloelasticidade, TensaoRuptura FROM propriedades_frp WHERE ' \
                      'Material LIKE "%Tecido%"'
                cursor.execute(sql)
                tecido = cursor.fetchall()
                propriedades = [n for n in manta[0]] + [n for n in tecido[0]]
                return propriedades
        except ValueError as erro:
            return erro
        finally:
            conn.close()

    def carrega_densidade_fluido(self):
        if self.fluido == 'Líquido':
            resultado = 1000
        elif self.fluido == 'Gás':
            resultado = 0
        else:
            resultado = self.densidade_fluido_usuario
        return resultado

    def carrega_densidade_isolamento(self):
        if self.isolamento == 'Lã de rocha - 60':
            resultado = 60
        elif self.isolamento == 'Lã de rocha - 120':
            resultado = 120
        elif self.isolamento == 'Sem isolamento':
            resultado = 0
        else:
            resultado = self.densidade_isolamento_usuario
        return resultado

    def carrega_criterio_flecha(self):
        if self.criterio_flecha == 'DN  1/2"':
            resultado = 3.75
        elif self.criterio_flecha == 'DN  3/4"':
            resultado = 5
        elif self.criterio_flecha == 'DN  1"':
            resultado = 6.25
        elif self.criterio_flecha == 'DN  1.1/2"':
            resultado = 10
        elif self.criterio_flecha == 'DN ≥ 2"':
            resultado = 12.7
        else:
            resultado = self.valor_flecha_usuario
        return resultado

    def interpolacao_propriedades(self, lista_temp, lista_tensao_adm, lista_modulo_elast):
        # Interpola as propriedades usando a temperatura como parâmetro
        tensao_adm = interp(self.temperatura, lista_temp, lista_tensao_adm)
        modulo_elast = interp(self.temperatura, lista_temp, lista_modulo_elast)
        return tensao_adm, modulo_elast

    def calcula_espessura(self, wall):
        # calcula a espessura corroída [mm]
        resultado = (wall - 4.5) if self.material == 'FRP' else wall - (wall * (self.tolerancia_fabricacao / 100)) - self.espessura_corrosao
        return resultado

    def calcula_area_vazia(self, espess, od):
        # calcula a área vazia [cm^2]
        resultado = (math.pi * pow((od - 2 * espess) / 10, 2)) / 4
        return resultado

    def calcula_area_metal(self, od, area_vazia):
        # calcula a área do metal [cm^2]
        resultado = (math.pi * pow(od / 10, 2)) / 4
        return resultado - area_vazia

    def calcula_momento_inercia(self, espess, od):
        # calcula o momento de inercia [cm^4]
        resultado = (math.pi * ((pow(od / 10, 4)) - (pow((od - 2 * espess) / 10, 4)))) / 64
        return resultado

    def calcula_momento_resistente(self, momento_inercia, od):
        # calcula o momento resistente [cm^3]
        resultado = momento_inercia / ((od / 2) / 10)
        return resultado

    def calcula_quant_total_laminas_estruturais(self, espess):
        resultado = round(espess) if not (espess - int(espess) == 0.5) else math.ceil(espess)
        return resultado

    def calcula_quant_laminas_tecido(self, quant_total_laminas):
        resultado = (quant_total_laminas - 3) / 2 if not quant_total_laminas % 2 == 0 else (quant_total_laminas - 2) / 2
        return resultado

    def calcula_quant_laminas_manta(self, quant_total_laminas):
        resultado = (quant_total_laminas + 3) / 2 if not quant_total_laminas % 2 == 0 else (quant_total_laminas + 2) / 2
        return resultado

    def calcula_densidade_frp(self, quanti_laminas_tecido, densi_lamina_tecido, quanti_laminas_manta, densi_lamina_manta):
        resultado = (quanti_laminas_tecido * densi_lamina_tecido + quanti_laminas_manta * densi_lamina_manta) / (quanti_laminas_tecido + quanti_laminas_manta)
        return resultado

    def calcula_modulo_elasticidade_frp(self, quanti_laminas_tecido, modulo_elast_tecido, quanti_laminas_manta, modulo_elast_manta):
        resultado = 0.0980665 * ((quanti_laminas_tecido * modulo_elast_tecido + quanti_laminas_manta * modulo_elast_manta) / (quanti_laminas_tecido + quanti_laminas_manta))
        return resultado

    def calula_tensao_adm_frp(self, quanti_laminas_tecido, tensao_rup_tecido, quanti_laminas_manta, tensao_rup_manta):
        resultado = 0.0980665 * ((quanti_laminas_tecido * tensao_rup_tecido + quanti_laminas_manta * tensao_rup_manta) / (quanti_laminas_tecido + quanti_laminas_manta))
        return resultado

    def calcula_tensao_adm_vao(self, tensao_adm):
        # Aplica o coeficiente de segurança na tensão adm. Se for FRP o coeficiente de seg. é multipicado por 10.
        resultado = tensao_adm / (self.coeficiente_seguranca * 10) if self.material == 'FRP' else tensao_adm / self.coeficiente_seguranca
        return resultado

    def calcula_area_secao_isolamento(self, od):
        #  calcula a área da seção do isolamento [cm^2].
        resultado = (math.pi * pow((od + 2 * self.espessura_isolamento) / 10, 2) / 4) - (math.pi * pow(od / 10, 2) / 4)
        return resultado

    def calcula_peso_fluido(self, area_vazia, densida_fluido):
        # calcula o peso do fluido [kgf/m]. area vazia [cm2]. densidade do fluido [kg/m3].
        resultado = area_vazia * pow(0.01, 2) * densida_fluido
        return resultado

    def calcula_peso_tubo(self, area_metal, densidade):
        # calcula o peso do tudo [kgf/m]. area metal [cm2]. densidade do tubo [kg/m3].
        resultado = area_metal * pow(0.01, 2) * densidade
        return resultado

    def calcula_peso_isolamento(self, area_isol, densidade_isolamento):
        # calcula o peso do isolamento [kgf/m]. area seçao isolamento [cm2]. densidade do isolamento [kg/m3]
        resultado = area_isol * pow(0.01, 2) * densidade_isolamento
        return resultado

    def calcula_peso_com_isolamento(self, peso_fluido, peso_tubo, peso_isol):
        resultado = peso_fluido + peso_tubo + peso_isol + self.sobrecarga_distribuida
        return resultado

    def calcula_relacao_od_wall(self, od, wall):
        resultado = od / wall
        return resultado

    def calcula_vao_criterio_tensao(self, momento_resis, tensao_adm_vao, peso_total_com_isol):
        resultado = math.sqrt(10 * momento_resis * tensao_adm_vao / (peso_total_com_isol * 10))
        return resultado

    def calcula_vao_criterio_flecha(self, valor_crit_flecha, mod_elast, momento_inercia, peso_total_com_isol):
        resultado = math.pow(((((384 / 3) * valor_crit_flecha * mod_elast * momento_inercia) / 100000) / (peso_total_com_isol * 10)), 0.25)
        return resultado

    def calcula_vao_maximo(self, vao_crit_tensao, vao_crit_flecha):
        if self.material == 'FRP':
            if vao_crit_tensao < 9 and vao_crit_flecha < 9:
                resultado = vao_crit_flecha if vao_crit_tensao > vao_crit_flecha else vao_crit_tensao
            else:
                resultado = 9
        else:
            resultado = vao_crit_flecha if vao_crit_tensao > vao_crit_flecha else vao_crit_tensao
        return resultado

    def calcula_flecha_meio_vao(self, vao_max, peso_total_com_isol, mod_elast, momento_inercia):
        resultado = (pow(vao_max, 4) * peso_total_com_isol * 10) / ((128 * mod_elast * momento_inercia) / 100000)
        return resultado

    def calcula_carga_cada_apoio(self, vao_max, peso_total_com_isol):
        resultado = peso_total_com_isol * vao_max
        return resultado

    def rodar_programa(self):
        self.temperatura = self.converte_temperatura()
        densidade_fluido = self.carrega_densidade_fluido()
        densidade_isolamento = self.carrega_densidade_isolamento()
        valor_criterio_flecha = self.carrega_criterio_flecha()

        # Checagens.
        if (self.material == 'FRP' and '#' not in self.sch) or (self.material != 'FRP' and '#' in self.sch):
            raise Exception('Combinação inexistente no banco de dados, revise o SCH')

        conexao = self.conexao_banco()

        # Carrega dados da tubulação do banco de dados.
        norma_dimensional, nps, dn, od, sch, wall, wpe = self.carrega_dados(conexao)

        # Carrega as propriedades do banco de dados
        if self.material == 'FRP':
            conexao = self.conexao_banco()
            densidade_manta, modulo_elasticidade_manta, tensao_ruptura_manta, densidade_tecido, modulo_elasticidade_tecido, tensao_ruptura_tecido = self.carrega_propriedades_frp(conexao)
        else:
            conexao = self.conexao_banco()
            lista_temperatura, lista_tensao_adm, lista_modulo_elasticidade, densidade = self.carrega_propriedades_metalicos(conexao)
            tensao_adm, modulo_elasticidade = self.interpolacao_propriedades(lista_temperatura, lista_tensao_adm, lista_modulo_elasticidade)

        # PROPRIEDADES GEOMÉTRICAS - ESPESSURA NOMINAL
        espessura_n = wall
        area_vazia_n = self.calcula_area_vazia(espessura_n, od)
        area_metal_n = self.calcula_area_metal(od, area_vazia_n)
        momento_inercia_n = self.calcula_momento_inercia(espessura_n, od)
        momento_resistente_n = self.calcula_momento_resistente(momento_inercia_n, od)

        # PROPRIEDADES GEOMÉTRICAS - ESPESSURA CORROÍDA
        espessura = self.calcula_espessura(wall)
        area_vazia = self.calcula_area_vazia(espessura, od)
        area_metal = self.calcula_area_metal(od, area_vazia)
        momento_inercia = self.calcula_momento_inercia(espessura, od)
        momento_resistente = self.calcula_momento_resistente(momento_inercia, od)

        # PROPRIEDADES MECÂNICAS - LÂMINAS FRP
        if self.material == 'FRP':
            quant_total_laminas_estruturais = self.calcula_quant_total_laminas_estruturais(espessura)
            quant_laminas_tecido = self.calcula_quant_laminas_tecido(quant_total_laminas_estruturais)
            quant_laminas_manta = self.calcula_quant_laminas_manta(quant_total_laminas_estruturais)

        # PROPRIEDADES MECÂNICAS
        if self.material == 'FRP':
            densidade = self.calcula_densidade_frp(quant_laminas_tecido, densidade_tecido, quant_laminas_manta, densidade_manta)
            # calcula e converte o módulo de elasticidade de kgf / cm2 para MPa
            modulo_elasticidade = self.calcula_modulo_elasticidade_frp(quant_laminas_tecido, modulo_elasticidade_tecido, quant_laminas_manta, modulo_elasticidade_manta)
            # calcula e converte a tensão admissível de kgf / cm2 para MPa
            tensao_adm = self.calula_tensao_adm_frp(quant_laminas_tecido, tensao_ruptura_tecido, quant_laminas_manta, tensao_ruptura_manta)
            tensao_adm_vao = self.calcula_tensao_adm_vao(tensao_adm)
        else:
            # converte módulo de elasticidade de psi * 10^6 para MPa
            modulo_elasticidade = modulo_elasticidade * 6.894757 * 1000
            # converte a tensão admissível de ksi para MPa
            tensao_adm = tensao_adm * 6.894757
            tensao_adm_vao = self.calcula_tensao_adm_vao(tensao_adm)

        # ISOLAMENTO
        area_secao_isolamento = self.calcula_area_secao_isolamento(od)

        # CARREGAMENTOS
        peso_fluido = self.calcula_peso_fluido(area_vazia, densidade_fluido)
        peso_tubo = self.calcula_peso_tubo(area_metal_n, densidade)
        peso_isolamento = self.calcula_peso_isolamento(area_secao_isolamento, densidade_isolamento)
        peso_total_com_isolamento = self.calcula_peso_com_isolamento(peso_fluido, peso_tubo, peso_isolamento)

        # CÁLCULO VÃO MÁXIMO
        relacao_od_wall = self.calcula_relacao_od_wall(od, wall)
        vao_max_criterio_tensao = self.calcula_vao_criterio_tensao(momento_resistente, tensao_adm_vao, peso_total_com_isolamento)
        vao_max_criterio_flecha = self.calcula_vao_criterio_flecha(valor_criterio_flecha, modulo_elasticidade, momento_inercia, peso_total_com_isolamento)

        # VÃO, FLECHA E CARGAS NOS APOIOS - VALORES MÁXIMOS
        vao_maximo = self.calcula_vao_maximo(vao_max_criterio_tensao, vao_max_criterio_flecha)
        flecha_meio_vao = self.calcula_flecha_meio_vao(vao_maximo, peso_total_com_isolamento, modulo_elasticidade, momento_inercia)
        carga_cada_apoio = self.calcula_carga_cada_apoio(vao_maximo, peso_total_com_isolamento)

        espessura = round(espessura, 2)
        area_vazia = round(area_vazia, 2)
        area_metal = round(area_metal, 2)
        momento_inercia = round(momento_inercia, 2)
        momento_resistente = round(momento_resistente, 2)
        peso_fluido = round(peso_fluido, 2)
        peso_tubo = round(peso_tubo, 2)
        peso_isolamento = round(peso_isolamento, 2)
        peso_total_com_isolamento = round(peso_total_com_isolamento, 2)
        relacao_od_wall = round(relacao_od_wall, 2)
        vao_max_criterio_tensao = round(vao_max_criterio_tensao, 2)
        vao_max_criterio_flecha = round(vao_max_criterio_flecha, 2)
        vao_maximo = round(vao_maximo, 2)
        flecha_meio_vao = round(flecha_meio_vao, 2)
        carga_cada_apoio = round(carga_cada_apoio, 2)

        resultado = {'Espessura': espessura,
                     'Área vazia': area_vazia,
                     'Área metal': area_metal,
                     'Momento resistente': momento_resistente,
                     'Peso fluido': peso_fluido,
                     'Peso tubo': peso_tubo,
                     'Peso isolamento': peso_isolamento,
                     'Relação OD/Wall': relacao_od_wall,
                     'Vão critério tensão': vao_max_criterio_tensao,
                     'Vão critério flecha': vao_max_criterio_flecha,
                     'Vão entre suportes': vao_maximo,
                     'Flecha meio vão': flecha_meio_vao,
                     'Carga em cada apoio': carga_cada_apoio,
                     # os valores abaixo serão usados no método calcula_vao_flecha_carga_usuario()
                     'modulo_elasticidade': modulo_elasticidade,
                     'Momento de inércia': momento_inercia,
                     'Peso total': peso_total_com_isolamento}
        return resultado

    def calcula_vao_flecha_carga_usuario(self, vao_usuario, peso_total_com_isolamento, modulo_elasticidade, momento_inercia):
        # VÃO, FLECHA E CARGAS NOS APOIOS - VALORES USUÁRIO
        flecha_meio_vao_usuario = self.calcula_flecha_meio_vao(vao_usuario, peso_total_com_isolamento,
                                                               modulo_elasticidade, momento_inercia)
        carga_cada_apoio_usuario = self.calcula_carga_cada_apoio(vao_usuario, peso_total_com_isolamento)
        resultado = {'Vão entre suportes usuário': vao_usuario,
                     'Flecha meio vão usuário': flecha_meio_vao_usuario,
                     'Carga em cada apoio usuário': carga_cada_apoio_usuario}
        return resultado


#  TESTE INPUTS DO USUÁRIO - INÍCIO
material = 'FRP'                # Teste, posteriormente vai ter uma lista com os materiais disponíveis
temperatura = 149               # Teste, posteriormente vai ser input do usuário
nps = 10                        # Teste, posteriormente vai ser input do usuário
sch = '100#'                    # Teste, posteriormente vai ser input do usuário
fluido = 'Líquido'              # Teste, posteriormente poderá ser input do usuário ou água (1000) ou gás (0)
isolamento = 'Lã de rocha - 60' # Teste, posteriormente vai ter uma lista com as opções e input do usuário
espessura_corrosao = 2          # Teste, posteriormente vai ser input do usuário
espessura_isolamento = 150      # Teste, posteriormente vai ser input do usuário
criterio_flecha = 'DN ≥ 2"'     # Teste, posteriormente vai ter uma lista com as opções e input do usuário

densidade_fluido_usuario = 1350
densidade_isolamento_usuario = None
sobrecarga_distribuida = 2
valor_flecha_usuario = None
#  TESTE INPUTS DO USUÁRIO - FIM

A1Vao(temperatura, fluido, material, espessura_corrosao, isolamento, espessura_isolamento, criterio_flecha, nps, sch,
      densidade_fluido_usuario, densidade_isolamento_usuario, sobrecarga_distribuida, valor_flecha_usuario).rodar_programa()

# Chama o método "calcula_vao_flecha_carga_usuario()" para calcular a flecha e a carga em cada apoio a partir do valor de vão fornecido pelo usuário
A1Vao(temperatura, fluido, material, espessura_corrosao, isolamento, espessura_isolamento, criterio_flecha, nps, sch,
      sobrecarga_distribuida).calcula_vao_flecha_carga_usuario(vao_usuario, peso_total_com_isolamento, modulo_elasticidade, momento_inercia)
