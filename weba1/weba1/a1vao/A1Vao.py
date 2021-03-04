"""
Criado em Qui Fev 25 08:45:35 2021
"""
import pymysql
import math


class A1Vao:
    def __init__(self, temp, densi_fluido, mat, espess_corro, densi_isolam, espessura_isolam, crite_flecha, nps, sch, coef_seg=2, sobrecarga_distribuida=0, tolerancia_fabricacao=12.5):
        self.temperatura = temp
        self.densidade_fluido = densi_fluido
        self.material = mat
        self.espessura_corrosao = espess_corro
        self.densidade_isolamento = densi_isolam
        self.espessura_isolamento = espessura_isolam
        self.criterio_flecha = crite_flecha
        self.nps = nps
        self.sch = sch
        self.coeficiente_seguranca = coef_seg
        self.sobrecarga_distribuida = sobrecarga_distribuida
        self.tolerancia_fabricacao = tolerancia_fabricacao

    def conexao_banco(self):
        # Conexão com o banco de dados
        return pymysql.connect(
            host='127.0.0.1',
            user='root',
            password='123',
            db='db_vao',
            charset='utf8',
            cursorclass=pymysql.cursors.DictCursor)

    def carrega_dados(self, conn):
        # Método para pegar os dados à tubulação recebida via dados de entrada do usuário
        try:
            with conn.cursor() as cursor:
                sql = 'Select NormaDimensional, NPS, DN, OD, SCH, Wall, Wpe FROM dados_normas_guias_catalogos WHERE ' \
                      'NPS = %s and SCH = %s'
                cursor.execute(sql, (self.nps, self.sch))
                dados = cursor.fetchall()

                # Compreensão de lista das propriedades e dos dados, para retornar uma lista com os valores.
                dados = [n for n in dados[0].values()]
                return dados

        except ValueError as erro:
            print('Erro ao conectar ao banco de dados: ', erro)
        finally:
            conn.close()

    def carrega_propriedades_metalicos(self, conn):
        # Método para pegar as propriedades (tabela ASME B31.3) de um dado material a uma dada temperatura.
        try:
            with conn.cursor() as cursor:
                sql = 'Select TensaoAdmissivel, ModuloElasticidade, Densidade FROM propriedades_asme_b31_3 WHERE ' \
                      'Temperatura =  %s and SpecGrade = %s'
                cursor.execute(sql, (self.temperatura, self.material))
                propriedades = cursor.fetchall()
                propriedades = [n for n in propriedades[0].values()]
                return propriedades

        except ValueError as erro:
            print('Erro ao conectar ao banco de dados: ', erro)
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
                propriedades = [n for n in manta[0].values()] + [n for n in tecido[0].values()]

                return propriedades
        except ValueError as erro:
            print('Erro ao conectar ao banco de dados: ', erro)
        finally:
            conn.close()

    def calcula_espessura(self, wall):
        #  calcula a espessura corroída [mm]
        resultado = (wall - 4.5) if material == 'FRP' else wall - (wall * (self.tolerancia_fabricacao / 100)) - self.espessura_corrosao
        return resultado

    def calcula_area_vazia(self, espess, od):
        #  calcula a área vazia [cm^2]
        resultado = (math.pi * pow((od - 2 * espess) / 10, 2)) / 4
        return resultado

    def calcula_area_metal(self, od, area_vazia):
        #  calcula a área do metal [cm^2]
        resultado = (math.pi * pow(od / 10, 2)) / 4
        return resultado - area_vazia

    def calcula_momento_inercia(self, espess, od):
        #  calcula o momento de inercia [cm^4]
        resultado = (math.pi * ((pow(od / 10, 4)) - (pow((od - 2 * espess) / 10, 4)))) / 64
        return resultado

    def calcula_momento_resistente(self, momento_inercia, od):
        #  calcula o momento resistente [cm^3]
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
        # Aplica o coeficiente de segurança na tensão adm. Se for FRP o coeficiente de seg. é multipicado por 10
        resultado = tensao_adm / (self.coeficiente_seguranca * 10) if self.material == 'FRP' else tensao_adm / self.coeficiente_seguranca
        return resultado

    def calcula_area_secao_isolamento(self, od):
        #  calcula a área da seção do isolamento [cm^2]
        resultado = (math.pi * pow((od + 2 * self.espessura_isolamento) / 10, 2) / 4) - (math.pi * pow(od / 10, 2) / 4)
        return resultado

    def calcula_peso_fluido(self, area_vazia):
        # calcula o peso do fluido [kgf/m]. area vazia [cm2]. densidade do fluido [kg/m3]
        resultado = area_vazia * pow(0.01, 2) * self.densidade_fluido
        return resultado

    def calcula_peso_tubo(self, area_metal, densidade):
        # calcula o peso do tudo [kgf/m]. area metal [cm2]. densidade do tubo [kg/m3]
        resultado = area_metal * pow(0.01, 2) * densidade
        return resultado

    def calcula_peso_isolamento(self, area_isol):
        # calcula o peso do isolamento [kgf/m]. area seçao isolamento [cm2]. densidade do isolamento [kg/m3]
        resultado = area_isol * pow(0.01, 2) * self.densidade_isolamento
        return resultado

    def calcula_peso_com_isolamento(self, peso_fluido, peso_tubo, peso_isol):
        resultado = peso_fluido + peso_tubo + peso_isol
        return resultado

    def calcula_relacao_od_wall(self, od, wall):
        resultado = od / wall
        return resultado

    def calcula_vao_criterio_tensao(self, momento_resis, tensao_adm_vao, peso_total_com_isol):
        resultado = math.sqrt(10 * momento_resis * tensao_adm_vao / (peso_total_com_isol * 10))
        return resultado

    def calcula_vao_criterio_flecha(self, crit_flecha, mod_elast, momento_inercia, peso_total_com_isol):
        resultado = math.pow(((((384 / 3) * crit_flecha * mod_elast * momento_inercia) / 100000) / (peso_total_com_isol * 10)), 0.25)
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


#  TESTE INPUTS DO USUÁRIO - INÍCIO
lista_materiais = ['A53 B', 'A106 B', 'API 5L B', 'A312 TP 304L', 'A358 304L', 'A312 TP 316L', 'A358 316L', 'FRP']
# Temperaturas: {chave: valor} => chave = temperatura em °c | valor = temperatura em F
temperaturas = {38: 100,
                93: 200,
                149: 300,
                204: 400,
                260: 500,
                316: 600,
                371: 700,
                427: 800
                }

lista_nps = ['1/2', '3/4', '1', '1.1/2', '1.1/4', '2', '3', '2.1/2', '4', '6', '5',  '8', '10', '12', '14', '16', '18',
             '20', '24', '22', '26', '28', '30', '32',	'34', '36', '38', '40', '42',	'44', '46', '48']

lista_sch = ['XXS', '160', '80', 'XS', '40S', '40', 'STD', '10S', '5S', '50#', '100#', '150#', '300#', '120', '140',
             '60', '30', '20', '100', '10', '-']

fluidos = {'líquido': 1000,
           'gás': 0,
           'usuário': 'Digite o valor desejado'
           }

densidades_isolamento = {'Lã de rocha - 60': 60,
                         'Lã de rocha - 120': 120,
                         'Sem isolamento': 0,
                         'usuário': 'Digite o valor desejado'
                         }
criterios_flecha = {'DN  1/2"': 3.75, 'DN  3/4"': 5, 'DN  1"': 6.25, 'DN  1.1/2"': 10, 'DN ≥ 2"': 12.7, 'usuário': 'Digite o valor desejado'}


material = 'FRP'       # Teste, posteriormente vai ter uma lista com os materiais disponíveis
temperatura = 100               # Teste, posteriormente vai ser input do usuário
nps = 10                        # Teste, posteriormente vai ser input do usuário
sch = '50#'                      # Teste, posteriormente vai ser input do usuário
densidade_fluido = 1000         # Teste, posteriormente poderá ser input do usuário ou água (1000) ou gás (0)
densidade_isolamento = 60       # Teste, posteriormente vai ter uma lista com as opções e input do usuário
espessura_corrosao = 0          # Teste, posteriormente vai ser input do usuário
espessura_isolamento = 100      # Teste, posteriormente vai ser input do usuário
criterio_flecha = 12.7          # Teste, posteriormente vai ter uma lista com as opções e input do usuário

"""
print(f'Lista de materiais: {lista_materiais}')
material = lista_materiais[int(input(f'Selecione um material [0-{len(lista_materiais) - 1}]: '))]
print(material)

temperatura = temperaturas[int(input('Lista de temperaturas: 38, 93, 149, 204, 260, 316, 371, 427: '))]
print(temperatura)

print(f'Lista de diâmetros: {lista_nps}')
nps = lista_nps[int(input(f'Selecione um diâmetro [0-{len(lista_nps) - 1}]: '))]
print(nps)

print(f'Lista de SCH: {lista_sch}')
sch = lista_sch[int(input(f'Selecione um diâmetro [0-{len(lista_sch) - 1}]: '))]
print(sch)

fluido = fluidos[input('Lista de fluidos: líquido, gás, usuário: ')]
print(fluido)
if fluido == 'Digite o valor desejado':
    densidade_fluido = float(input('informe a densidade do fluido: '))
else:
    densidade_fluido = fluido

isolamento = densidades_isolamento[input('Lista de isolamento: Lã de rocha - 60, Lã de rocha - 120, Sem isolamento, usuário: ')]
if isolamento == 'Digite o valor desejado':
    densidade_isolamento = float(input('informe a densidade do isolamento: '))
else:
    densidade_isolamento = isolamento

espessura_corrosao = float(input('Espessura de corrosão em mm: '))
espessura_isolamento = float(input('Espessura do isolamento em mm: '))
"""

#  TESTE INPUTS DO USUÁRIO - FIM

######################################################
# INÍCIO DO CÓGIGO
######################################################
obj = A1Vao(temperatura, densidade_fluido, material, espessura_corrosao, densidade_isolamento, espessura_isolamento, criterio_flecha, nps, sch)
conexao = obj.conexao_banco()

# Carrega dados da tubulação do banco de dados
norma_dimensional, nps, dn, od, sch, wall, wpe = obj.carrega_dados(conexao)

# Carrega as propriedades do banco de dados
if material == 'FRP':
    conexao = obj.conexao_banco()
    densidade_manta, modulo_elasticidade_manta, tensao_ruptura_manta, densidade_tecido, modulo_elasticidade_tecido, tensao_ruptura_tecido = obj.carrega_propriedades_frp(conexao)
else:
    conexao = obj.conexao_banco()
    tensao_adm, modulo_elasticidade, densidade = obj.carrega_propriedades_metalicos(conexao)

# PROPRIEDADES GEOMÉTRICAS - ESPESSURA NOMINAL
espessura_n = wall
area_vazia_n = obj.calcula_area_vazia(espessura_n, od)
area_metal_n = obj.calcula_area_metal(od, area_vazia_n)
momento_inercia_n = obj.calcula_momento_inercia(espessura_n, od)
momento_resistente_n = obj.calcula_momento_resistente(momento_inercia_n, od)

# PROPRIEDADES GEOMÉTRICAS - ESPESSURA CORROÍDA
espessura = obj.calcula_espessura(wall)
area_vazia = obj.calcula_area_vazia(espessura, od)
area_metal = obj.calcula_area_metal(od, area_vazia)
momento_inercia = obj.calcula_momento_inercia(espessura, od)
momento_resistente = obj.calcula_momento_resistente(momento_inercia, od)

# PROPRIEDADES MECÂNICAS - LÂMINAS FRP
if material == 'FRP':
    quant_total_laminas_estruturais = obj.calcula_quant_total_laminas_estruturais(espessura)
    quant_laminas_tecido = obj.calcula_quant_laminas_tecido(quant_total_laminas_estruturais)
    quant_laminas_manta = obj.calcula_quant_laminas_manta(quant_total_laminas_estruturais)

# PROPRIEDADES MECÂNICAS
if material == 'FRP':
    densidade = obj.calcula_densidade_frp(quant_laminas_tecido, densidade_tecido, quant_laminas_manta, densidade_manta)
    # calcula e converte o módulo de elasticidade de kgf / cm2 para MPa
    modulo_elasticidade = obj.calcula_modulo_elasticidade_frp(quant_laminas_tecido, modulo_elasticidade_tecido, quant_laminas_manta, modulo_elasticidade_manta)
    # calcula e converte a tensão admissível de kgf / cm2 para MPa
    tensao_adm = obj.calula_tensao_adm_frp(quant_laminas_tecido, tensao_ruptura_tecido, quant_laminas_manta, tensao_ruptura_manta)
    tensao_adm_vao = obj.calcula_tensao_adm_vao(tensao_adm)
else:
    # converte módulo de elasticidade de psi * 10^6 para MPa
    modulo_elasticidade = modulo_elasticidade * 6.894757 * 1000
    # converte a tensão admissível de ksi para MPa
    tensao_adm = tensao_adm * 6.894757
    tensao_adm_vao = obj.calcula_tensao_adm_vao(tensao_adm)

# ISOLAMENTO
area_secao_isolamento = obj.calcula_area_secao_isolamento(od)

# CARREGAMENTOS
peso_fluido = obj.calcula_peso_fluido(area_vazia)
peso_tubo = obj.calcula_peso_tubo(area_metal_n, densidade)
peso_isolamento = obj.calcula_peso_isolamento(area_secao_isolamento)
peso_total_com_isolamento = obj.calcula_peso_com_isolamento(peso_fluido, peso_tubo, peso_isolamento)

# CÁLCULO VÃO MÁXIMO
relacao_od_wall = obj.calcula_relacao_od_wall(od, wall)
vao_max_criterio_tensao = obj.calcula_vao_criterio_tensao(momento_resistente, tensao_adm_vao, peso_total_com_isolamento)
vao_max_criterio_flecha = obj.calcula_vao_criterio_flecha(criterio_flecha, modulo_elasticidade, momento_inercia, peso_total_com_isolamento)

# VÃO, FLECHA E CARGAS NOS APOIOS - VALORES MÁXIMOS
vao_maximo = obj.calcula_vao_maximo(vao_max_criterio_tensao, vao_max_criterio_flecha)
flecha_meio_vao = obj.calcula_flecha_meio_vao(vao_maximo, peso_total_com_isolamento, modulo_elasticidade, momento_inercia)
carga_cada_apoio = obj.calcula_carga_cada_apoio(vao_maximo, peso_total_com_isolamento)

# VÃO, FLECHA E CARGAS NOS APOIOS - VALORES USUÁRIO
# vao_usuario = float(input('Digite um valor para o vão que seja inferior ao vão máximo: '))
vao_usuario = 1
flecha_meio_vao_usuario = obj.calcula_flecha_meio_vao(vao_usuario, peso_total_com_isolamento, modulo_elasticidade, momento_inercia)
carga_cada_apoio_usuario = obj.calcula_carga_cada_apoio(vao_usuario, peso_total_com_isolamento)

if __name__ == '__main__':

    print('\nDADOS NORMAS / GUIAS ENGENHARIA')
    print(f'Norma dimensional:  {norma_dimensional}')
    print(f'NPS:                {nps} pol')
    print(f'DN:                 {dn}')
    print(f'OD:                 {od} mm')
    print(f'SCH:                {sch}')
    print(f'Wall:               {wall} mm')
    print(f'Wpe:                {wpe} kg/m')

    print('\nPROPRIEDADES GEOMÉTRICAS - ESPESSURA NOMINAL')
    print(f'Espessura :         {espessura_n:.2f} mm')
    print(f'Área Vazia:         {area_vazia_n:.2f} cm2')
    print(f'Área metal:         {area_metal_n:.2f} cm2')
    print(f'Momento de Inercia: {momento_inercia_n:.2f} cm4')
    print(f'Momento resistente: {momento_resistente_n:.2f} cm3')

    print('\nPROPRIEDADES GEOMÉTRICAS - ESPESSURA CORROÍDA')
    print(f'Espessura:          {espessura:.2f} mm')
    print(f'Área Vazia:         {area_vazia:.2f} cm2')
    print(f'Área metal:         {area_metal:.2f} cm2')
    print(f'Momento de Inercia: {momento_inercia:.2f} cm4')
    print(f'Momento resistente: {momento_resistente:.2f} cm3')

    print('\nPROPRIEDADES MECÂNICAS')
    print(f'Densidade:          {densidade:.2f} kg/m3')
    print(f'Módulo de elast:    {modulo_elasticidade:.2f} MPa')
    print(f'Tensão adm básica:  {tensao_adm:.2f} MPa')
    print(f'Tensão adm vão:     {tensao_adm_vao:.2f} MPa')

    print('\nISOLAMENTO')
    print(f'Área seção isolamento: {area_secao_isolamento:.2f} cm2')

    print('\nCARREGAMENTOS')
    print(f'Peso do fluido:       {peso_fluido:.2f} kgf/m')
    print(f'Pedo do tubo:         {peso_tubo:.2f} kgf/m')
    print(f'Peso do isolamento:   {peso_isolamento:.2f} kgf/m')
    print(f'Peso total com isol.: {peso_total_com_isolamento:.2f} kgf/m')

    print('\nCÁLCULO VÃO MÁXIMO')
    print(f'Relação OD/Wall:                 {relacao_od_wall:.2f}')
    print(f'Vão máximo (cirtério de tensão): {vao_max_criterio_tensao:.2f} m')
    print(f'Vão máximo (critério de flecha): {vao_max_criterio_flecha:.2f} m')

    print('\nVÃO, FLECHA E CARGAS NOS APOIOS - VALORES MÁXIMOS')
    print(f'Vão máximo                       {vao_maximo:.2f} m')
    print(f'Flecha meio vão:                 {flecha_meio_vao:.2f} mm')
    print(f'Carga em cada apoio:             {carga_cada_apoio:.2f} mm')
