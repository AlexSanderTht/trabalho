"""
Criado em Qui Fev 25 08:45:35 2021
"""
import celery
import pyodbc
import math
from numpy import interp
from celery import shared_task, Task
from a1hub.utils import ProgressTask
from weba1.settings import host_hub, password_hub, user_hub


class A1Vao:
    # Definir no início do projeto
    coeficiente_seguranca = 2
    # Valor padrão
    tolerancia_fabricacao = 12.5

    # Listas que devem aparecer no site para o usuário
    lista_materiais = ['A106 B', 'A53 B', 'API 5L B', 'A312 TP 304L', 'A358 304L', 'A312 TP 316L', 'A358 316L', 'FRP']
    fluidos = ['Líquido', 'Gás', 'Usuário']
    isolamentos = [ 'Sem isolamento', 'Lã de rocha - 60', 'Lã de rocha - 120', 'Usuário']
    """
    A lista abaixo pode ser retirada do banco de dados com o comando SELECT distinct NPS FROM db_vao.dados_normas_guias_catalogos;
    """
    # Removida lista abaixo, pegando a mesma lista de nps da ferramentas de pressão interna
    lista_nps = ['1/22', '3/4', '1', '1.1/2', '1.1/4', '2', '3', '2.1/2', '4', '6', '5', '8', '10', '12', '14', '16',
                 '18', '20', '24', '22', '26', '28', '30', '32', '34', '36', '38', '40', '42', '44', '46', '48', 'Usuário']
    """
    A lista abaixo pode ser retirada do banco de dados com o comando SELECT distinct SCH FROM db_vao.dados_normas_guias_catalogos;
    """
    # Removida lista abaixo, pegando a mesma lista de sch da ferramentas de pressão interna
    lista_sch = ['5S','10S','40S','10','20','30','40','60','80','100','120','140','160','STD','XS','XXS','50#','100#','150#','300#','Usuário',]


    lista_sch_fpr = ['50#','100#','150#','300#','Usuário']
    lista_criterio_flecha = ['DN  1/2"', 'DN  3/4"', 'DN  1"', 'DN  1.1/2"', 'DN ≥ 2"', 'Usuário']

    def __init__(self, dict_arg):

        self.temperatura = float(dict_arg['temp'])
        self.fluido = dict_arg['fluido']
        self.densidade_fluido_usuario = dict_arg['densidade_fluido_usuario']
        self.material = dict_arg['mat']
        self.espessura_corrosao = float(dict_arg['espess_corro'])
        self.isolamento = dict_arg['isolam']
        self.densidade_isolamento_usuario = dict_arg['densidade_isolamento_usuario']
        self.espessura_isolamento = dict_arg['espessura_isolam']
        self.criterio_flecha = dict_arg['crite_flecha']
        self.valor_flecha_usuario = dict_arg['valor_flecha_usuario']
        self.nps = dict_arg['nps']
        self.nps_float = 0
        self.sch = dict_arg['sch']
        self.vao_usuario = dict_arg['vao_usuario']
        self.nps_usuario = dict_arg['nps_usuario']
        self.sch_usuario = dict_arg['sch_usuario']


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

        if nps.get(self.nps):
            self.nps_float = nps[self.nps]
        elif (self.nps != 'Usuário'):
            self.nps_float = float(self.nps)

    def converte_temperatura(self):
        # Converte temperatura de Celsius para Fahrenheit
        resultado = self.temperatura * 1.8 + 32
        return resultado

    def conexao_banco(self):
        # Cria a conexão com o banco de dados
        return pyodbc.connect("DRIVER={MySQL ODBC 3.51 DRIVER}; SERVER="+host_hub+"; DATABASE=db_a1hub; USER="+user_hub+"; PASSWORD="+password_hub+"")

    def carrega_dados(self, conn):
        # Método para pegar os dados à tubulação recebida via dados de entrada do usuário
        try:
            # ALTERADO: O código abaixo fazia a busca em uma tabela específica retirada da planilha de vãos. Agora há as tabelas da ASME B36.10 e B36.19 (ferramenta pressão interna). Vamos usar esses valores agora para tubos metálicos. Para FRP ainda buscar na tabela tb_dados_normas_guias_catalogos.
            # with conn.cursor() as cursor:
            #     sql = '''Select tb_dngc_norma_dimensional, tb_dngc_nps, tb_dngc_dn, tb_dngc_od, tb_dngc_sch,
            #              tb_dngc_wall, tb_dngc_wpe FROM tb_dados_normas_guias_catalogos WHERE tb_dngc_nps = ? 
            #              and tb_dngc_sch = ?'''
            #     cursor.execute(sql, self.nps, self.sch)
            #     dados = cursor.fetchall()
            #     return dados[0]
           if (self.material == 'FRP' ):
                # Se o material é FRP:
                with conn.cursor() as cursor:
                    sql = '''Select tb_dngc_od, tb_dngc_wall FROM tb_dados_normas_guias_catalogos WHERE tb_dngc_nps = ? and tb_dngc_sch = ?'''
                    cursor.execute(sql, self.nps_float, self.sch)
                    dados = cursor.fetchall()
                    return dados[0]
                
           else:
               # Se o material é metálico.
               with conn.cursor() as cursor:
                    sql = '''Select tb_b36_10_od, tb_b36_10_wall FROM tb_calcv_b36_10 WHERE tb_b36_10_nps = ? and tb_b36_10_sch = ?'''
                    sql2 = '''Select tb_b36_19_od, tb_b36_19_wall FROM tb_calcv_b36_19 WHERE tb_b36_19_nps = ? and tb_b36_19_sch = ?'''
                    cursor.execute(sql, self.nps_float, self.sch)
                    dados = cursor.fetchall()
                    cursor.execute(sql2, self.nps_float, self.sch)
                    dados2 = cursor.fetchall()
                    if dados:
                        return dados[0]
                    else:
                        return dados2[0]
        except ValueError as erro:
            return erro
        
    def carrega_dados_od(self, conn):
        # Método para pegar os dados de od à tubulação recebida via dados de entrada do usuário
        try:
           if (self.material == 'FRP' ):
                # Se o material é FRP:
                with conn.cursor() as cursor:
                    sql = '''Select tb_dngc_od FROM tb_dados_normas_guias_catalogos WHERE tb_dngc_nps = ?'''
                    cursor.execute(sql, self.nps_float)
                    dados = cursor.fetchall()
                    return dados[0]
                
           else:
               # Se o material é metálico.
               with conn.cursor() as cursor:
                    sql = '''Select tb_b36_10_od FROM tb_calcv_b36_10 WHERE tb_b36_10_nps = ?'''
                    cursor.execute(sql, self.nps_float)
                    dados = cursor.fetchall()
                    if dados:
                        return dados[0]
        except ValueError as erro:
            return erro

    def carrega_propriedades_metalicos(self, conn):
        # Método para pegar as propriedades (tabela ASME B31.3) de um dado material.
        try:
            with conn.cursor() as cursor:
                sql = '''Select tb_pr_asme_temperatura, tb_pr_asme_tensao_admissivel, tb_pr_asme_modulo_elasticidade,
                          tb_pr_asme_densidade FROM tb_propriedades_asme_b31_3 WHERE tb_pr_asme_spec_grade = ?'''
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
                sql = '''Select tb_pro_frp_densidade, tb_pro_frp_modulo_elasticidade, tb_pro_frp_tensao_ruptura FROM 
                          tb_propriedades_frp WHERE tb_pro_frp_material LIKE "%Manta%"'''
                cursor.execute(sql)
                manta = cursor.fetchall()

                sql = '''Select tb_pro_frp_densidade, tb_pro_frp_modulo_elasticidade, tb_pro_frp_tensao_ruptura FROM 
                         tb_propriedades_frp WHERE tb_pro_frp_material LIKE "%Tecido%"'''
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
        if self.criterio_flecha == 'DN 1/2"':
            resultado = 3.75
        elif self.criterio_flecha == 'DN 3/4"':
            resultado = 5
        elif self.criterio_flecha == 'DN 1"':
            resultado = 6.25
        elif self.criterio_flecha == 'DN 1.1/2"':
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
        resultado = peso_fluido + peso_tubo + peso_isol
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

    def calc_vaos(self):
        self.temperatura = self.converte_temperatura()
        densidade_fluido = self.carrega_densidade_fluido()
        densidade_isolamento = self.carrega_densidade_isolamento()
        valor_criterio_flecha = self.carrega_criterio_flecha()
        self.converte_nps()

        # Checagens. Não pode ter tubo metalico com sch de FRP (#50, #150 etc)
        if (self.material != 'FRP' and '#' in self.sch):
            return 'Combinação inexistente no banco de dados, revise o SCH'

        conexao = self.conexao_banco()

        if (self.nps != 'Usuário' and self.sch != 'Usuário'):
            # Carrega dados da tubulação do banco de dados.
            try:
                result = self.carrega_dados(conexao)
            except:
                return "Valor do diâmetro é incompatível com o Schedule ou não cadastrado no banco de dados!"
            if result:
                od, wall = result
            else:
                return "Valor do diâmetro é incompatível com o Schedule ou não cadastrado no banco de dados!"
        elif (self.nps == 'Usuário' and self.sch == 'Usuário'):
            od = self.nps_usuario
            wall = self.sch_usuario

        elif (self.sch == 'Usuário'):
            # Carrega dados de OD da tubulação do banco de dados.
            try:
                result = self.carrega_dados_od(conexao)
            except:
                return "Valor do diâmetro é incompatível com o Schedule ou não cadastrado no banco de dados!"
            if result:
                od = result[0]
                wall = self.sch_usuario
            else:
                return "Valor do diâmetro é incompatível com o Schedule ou não cadastrado no banco de dados!"
        
        else:
            # Essa condição não é para acontecer (sch padrão -5s, 10s etc - e nps manual) evitou-se essa configuração no js, mas se acontecer retorna o erro.
            return "Por favor revise os dados, quando entrar com um OD manual deve-se entrar com espessura de parede manual também!."
            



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
        try:
            vao_max_criterio_tensao = self.calcula_vao_criterio_tensao(momento_resistente, tensao_adm_vao, peso_total_com_isolamento)
            vao_max_criterio_flecha = self.calcula_vao_criterio_flecha(valor_criterio_flecha, modulo_elasticidade,
                                                                       momento_inercia, peso_total_com_isolamento)
        except:
            return "Erro matemático!"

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
        flecha_meio_vao_usuario = 0
        carga_cada_apoio_usuario = 0
        if self.vao_usuario:  # Só calcula se existe o vão do usuário
            flecha_meio_vao_usuario = self.calcula_flecha_meio_vao(self.vao_usuario, peso_total_com_isolamento,
                                                                   modulo_elasticidade, momento_inercia)
            carga_cada_apoio_usuario = self.calcula_carga_cada_apoio(self.vao_usuario, peso_total_com_isolamento)

        resultado = {'Espessura': espessura, 'area_vazia': area_vazia, 'area_metal': area_metal, 'momento_res':
                     momento_resistente, 'peso_flu': peso_fluido, 'peso_tub': peso_tubo, 'peso_iso': peso_isolamento,
                     'Rel_OD_Wall': relacao_od_wall, 'vao_cri_tensao': vao_max_criterio_tensao, 'vao_cri_flexa':
                     vao_max_criterio_flecha, 'vao_sups': vao_maximo, 'flecha_meio_vao': flecha_meio_vao, 'carga_apoio':
                     carga_cada_apoio, 'mod_elast': modulo_elasticidade, 'mom_inercia': momento_inercia, 'peso_total':
                     peso_total_com_isolamento, 'vao_sup_usuario': self.vao_usuario, 'flecha_meio_vao_usr':
                     flecha_meio_vao_usuario, 'carga_apoio_usr': carga_cada_apoio_usuario}
        return resultado

    def calcula_vao_flecha_carga_usuario(self, vao_usuario, peso_total_com_isolamento, modulo_elasticidade, momento_inercia):
        # VÃO, FLECHA E CARGAS NOS APOIOS - VALORES USUÁRIO
        flecha_meio_vao_usuario = self.calcula_flecha_meio_vao(vao_usuario, peso_total_com_isolamento,
                                                               modulo_elasticidade, momento_inercia)
        carga_cada_apoio_usuario = self.calcula_carga_cada_apoio(vao_usuario, peso_total_com_isolamento)
        resultado = {'Vão entre suportes usuário': vao_usuario,
                     'flecha_meio_vao': flecha_meio_vao_usuario,
                     'carga_cada_apoio': carga_cada_apoio_usuario}
        return resultado

"""
A1Vao(temperatura, fluido, material, espessura_corrosao, isolamento, espessura_isolamento, criterio_flecha, nps, sch,
      densidade_fluido_usuario, densidade_isolamento_usuario, valor_flecha_usuario).rodar_programa()

# Chama o método "calcula_vao_flecha_carga_usuario()" para calcular a flecha e a carga em cada apoio a partir do valor de vão fornecido pelo usuário
A1Vao(temperatura, fluido, material, espessura_corrosao, isolamento, espessura_isolamento, criterio_flecha, nps, sch,
      vao_usuario, peso_total_com_isolamento, modulo_elasticidade, momento_inercia)
"""
