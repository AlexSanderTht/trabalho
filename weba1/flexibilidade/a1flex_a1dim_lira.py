import math
import pyodbc
from celery import shared_task, Task
from weba1.settings import host_a1hub, password_a1hub, user_a1hub

class DimensionamentoLira(Task):

    # Recebe as variáveis inseridas pelo usuário no front-end
    def __call__(self, *args, **kwargs):
        self.diametro = args[0]
        self.temperatura = args[1]
        self.material_tub = args[2]
        self.comprimento_trecho_reto = args[3]
        self.schedule = args[4]
        self.densidade_fluido = args[5]

        return self.run(*args, **kwargs)

    # Carregar banco de dados
    def carregar_dados(self):

        conexao = pyodbc.connect(
            "DRIVER={MySQL ODBC 3.51 DRIVER}; SERVER="+host_a1hub+"; DATABASE=db_a1hub; USER="+user_a1hub+"; PASSWORD="+password_a1hub+"")



        try:
            with conexao.cursor() as cursor:
                cursor.execute('''SELECT tb_vl_material, tb_vl_temperatura, tb_vl_densidade_fluido, tb_vl_nps, 
                tb_vl_sch, tb_vl_peso_total_com_isolamento, tb_vl_vao_maximo, tb_vl_carga_em_cada_apoio FROM tb_vao_lira''')
                dados = cursor.fetchall()
                # print(dados[0][0])
                return tuple(dados)
                # converte a lista retirada do banco de dados para uma tupla, para evitar edições acidentais na base
                # de dados
        except ValueError:
            print('ERRO')
        finally:
            cursor.close()

    # Alocação da temperatura dentro dos vetores
    def aloc_temp(self, list_coef_temp1):
        stop = 0
        aux1 = 0
        while stop == 0:
            if self.temperatura > list_coef_temp1[aux1]:
                aux1 = aux1 + 1
            else:
                stop = 1
        return aux1

    # Escolha do coeficiente de dilatação a se utilizado
    def lista_coefic_use(self, list_group1, list_inox1, list_inox2, list_titanium, list_group2):
        if self.material_tub == "AÇO CARBONO":
            list_mat_use1 = list_group1
        elif self.material_tub == "AÇO INOX (304, 305, 316, 317, 321, 347, 348)":
            list_mat_use1 = list_inox1
        elif self.material_tub == "AÇO INOX (309, 310, 315, XM-19)":
            list_mat_use1 = list_inox2
        elif self.material_tub == "TITÂNIO":
            list_mat_use1 = list_titanium
        else:
            list_mat_use1 = list_group2
        return list_mat_use1

    # Interpolação linear
    def interpol(self, emaior, emedio, emenor, dmaior, dmenor):
        interpol_result = dmaior - (((emaior - emedio) / (emaior - emenor)) * (dmaior - dmenor))
        return interpol_result

    # Cálculo de dilatação térmica e máximo de deslocamento por diâmetro
    def calc_dilat(self, coef_term1):
        dilat_term = coef_term1 * (self.temperatura - 21) * self.comprimento_trecho_reto
        if self.diametro == 2:
            limite_dilat1 = 280.1
        elif self.diametro == 3:
            limite_dilat1 = 255.7
        elif self.diametro == 4:
            limite_dilat1 = 289.4
        elif self.diametro == 6:
            limite_dilat1 = 271.5
        elif self.diametro == 8:
            limite_dilat1 = 255.4
        elif self.diametro == 10:
            limite_dilat1 = 250
        elif self.diametro == 12:
            limite_dilat1 = 264.5
        elif self.diametro == 14:
            limite_dilat1 = 257.5
        elif self.diametro == 16:
            limite_dilat1 = 283
        elif self.diametro == 18:
            limite_dilat1 = 275.2
        elif self.diametro == 20:
            limite_dilat1 = 264.7
        elif self.diametro == 22:
            limite_dilat1 = 258.3
        elif self.diametro == 24:
            limite_dilat1 = 288.9
        elif self.diametro == 26:
            limite_dilat1 = 284.1
        elif self.diametro == 28:
            limite_dilat1 = 280.8
        elif self.diametro == 30:
            limite_dilat1 = 277.6
        else:
            limite_dilat1 = 276.8
        return dilat_term, limite_dilat1

    # Dimensionamento da lira
    def dimensinamento_liras(self, dilat_term, atrito, adm):
        lira1 = 0
        react_anc_term1 = 10_000
        auxiliar = 50
        arm_dilat = dilat_term
        k1 = 0

        while react_anc_term1 + atrito >= adm and k1 == 0:
            if self.diametro == 2:
                if dilat_term <= 30.2 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 1000
                    react_menor = 0
                    react_maior = 97.65
                    dilat_menor = 0
                    dilat_maior = 30.2
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 30.2 < dilat_term <= 61 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 1500
                    react_menor = 33.53
                    react_maior = 66.77
                    dilat_menor = 30.2
                    dilat_maior = 61
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 61 < dilat_term <= 103.7 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 28.31
                    react_maior = 48.12
                    dilat_menor = 61
                    dilat_maior = 103.7
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 103.7 < dilat_term <= 154.2 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 27.03
                    react_maior = 40.14
                    dilat_menor = 103.7
                    dilat_maior = 154.2
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 154.2 < dilat_term <= 215.3 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 23.72
                    react_maior = 33.13
                    dilat_menor = 154.2
                    dilat_maior = 215.3
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 215.3 < dilat_term <= 280.1 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 22.23
                    react_maior = 28.94
                    dilat_menor = 215.3
                    dilat_maior = 280.1
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 3:
                if dilat_term <= 23.4 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 1000
                    react_menor = 0
                    react_maior = 287.9
                    dilat_menor = 0
                    dilat_maior = 23.4
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 23.4 < dilat_term <= 45.2 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 1500
                    react_menor = 107.52
                    react_maior = 205.63
                    dilat_menor = 23.4
                    dilat_maior = 45.2
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 45.2 < dilat_term <= 75.3 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 90.35
                    react_maior = 145.57
                    dilat_menor = 45.2
                    dilat_maior = 75.3
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 75.3 < dilat_term <= 111.2 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 82.8
                    react_maior = 122.12
                    dilat_menor = 75.3
                    dilat_maior = 111.2
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 111.2 < dilat_term <= 153 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 72.87
                    react_maior = 100.3
                    dilat_menor = 111.2
                    dilat_maior = 153
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 153 < dilat_term <= 199.7 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 67.71
                    react_maior = 88.34
                    dilat_menor = 153
                    dilat_maior = 199.7
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 199.7 < dilat_term <= 255.7 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 59.89
                    react_maior = 76.71
                    dilat_menor = 199.7
                    dilat_maior = 255.7
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 4:
                if dilat_term <= 19.7 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 1000
                    react_menor = 0
                    react_maior = 547.67
                    dilat_menor = 0
                    dilat_maior = 19.7
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 19.7 < dilat_term <= 37.8 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 1500
                    react_menor = 187.14
                    react_maior = 358.35
                    dilat_menor = 19.7
                    dilat_maior = 37.8
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 37.8 < dilat_term <= 61.8 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 155.19
                    react_maior = 253.75
                    dilat_menor = 37.8
                    dilat_maior = 61.8
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 61.8 < dilat_term <= 88.3 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 146.36
                    react_maior = 209.23
                    dilat_menor = 61.8
                    dilat_maior = 88.3
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 88.3 < dilat_term <= 121.3 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 126.43
                    react_maior = 173.78
                    dilat_menor = 88.3
                    dilat_maior = 121.3
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 121.3 < dilat_term <= 157.2 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 118.3
                    react_maior = 153.36
                    dilat_menor = 121.3
                    dilat_maior = 157.2
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 157.2 < dilat_term <= 199 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 104.86
                    react_maior = 132.71
                    dilat_menor = 157.2
                    dilat_maior = 199
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 199 < dilat_term <= 242.8 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 98.72
                    react_maior = 120.47
                    dilat_menor = 199
                    dilat_maior = 242.8
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 242.8 < dilat_term <= 289.4 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 92.48
                    react_maior = 110.24
                    dilat_menor = 242.8
                    dilat_maior = 289.4
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 6:
                if dilat_term <= 12.8 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 1000
                    react_menor = 0
                    react_maior = 1034.25
                    dilat_menor = 0
                    dilat_maior = 12.8
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 12.8 < dilat_term <= 30.2 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 1500
                    react_menor = 362.96
                    react_maior = 854.23
                    dilat_menor = 12.8
                    dilat_maior = 30.2
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 30.2 < dilat_term <= 47.6 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 380.47
                    react_maior = 599.13
                    dilat_menor = 30.2
                    dilat_maior = 47.6
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 47.6 < dilat_term <= 66.8 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 353.67
                    react_maior = 479.05
                    dilat_menor = 47.6
                    dilat_maior = 66.8
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 66.8 < dilat_term <= 89.5 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 306.28
                    react_maior = 410.21
                    dilat_menor = 66.8
                    dilat_maior = 89.5
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 89.5 < dilat_term <= 114.5 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 283.55
                    react_maior = 362.7
                    dilat_menor = 89.5
                    dilat_maior = 114.5
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 114.5 < dilat_term <= 142.8 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 251.44
                    react_maior = 313.55
                    dilat_menor = 114.5
                    dilat_maior = 142.8
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 142.8 < dilat_term <= 171.7 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 235.78
                    react_maior = 283.6
                    dilat_menor = 142.8
                    dilat_maior = 171.7
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 171.7 < dilat_term <= 203.4 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 219.73
                    react_maior = 260.26
                    dilat_menor = 171.7
                    dilat_maior = 203.4
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 203.4 < dilat_term <= 233.5 or auxiliar == 9:
                    dilat_term = arm_dilat
                    lira1 = 5500
                    react_menor = 208.58
                    react_maior = 239.5
                    dilat_menor = 203.4
                    dilat_maior = 233.5
                    auxiliar = 10
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 233.5 < dilat_term <= 271.5 or auxiliar == 10:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 192.19
                    react_maior = 223.36
                    dilat_menor = 233.5
                    dilat_maior = 271.5
                    auxiliar = 11
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 8:
                if dilat_term <= 8.9 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 1000
                    react_menor = 0
                    react_maior = 1518.83
                    dilat_menor = 0
                    dilat_maior = 8.9
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 8.9 < dilat_term <= 25.5 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 1500
                    react_menor = 532.86
                    react_maior = 1533.76
                    dilat_menor = 8.9
                    dilat_maior = 25.5
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 25.5 < dilat_term <= 42 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 692.19
                    react_maior = 1140.67
                    dilat_menor = 25.5
                    dilat_maior = 42
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 42 < dilat_term <= 58.3 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 793.1
                    react_maior = 942.82
                    dilat_menor = 42
                    dilat_maior = 58.3
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 58.3 < dilat_term <= 76.9 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 587.73
                    react_maior = 775.4
                    dilat_menor = 58.3
                    dilat_maior = 76.9
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 76.9 < dilat_term <= 96.8 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 540.46
                    react_maior = 679.96
                    dilat_menor = 76.9
                    dilat_maior = 96.8
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 96.8 < dilat_term <= 119.9 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 476.15
                    react_maior = 587.95
                    dilat_menor = 96.8
                    dilat_maior = 119.6
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 119.9 < dilat_term <= 114 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 445.1
                    react_maior = 535.94
                    dilat_menor = 119.6
                    dilat_maior = 144
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 144 < dilat_term <= 168.6 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 417.7
                    react_maior = 489.06
                    dilat_menor = 144
                    dilat_maior = 168.6
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 168.6 < dilat_term <= 195.9 or auxiliar == 9:
                    dilat_term = arm_dilat
                    lira1 = 5500
                    react_menor = 390.23
                    react_maior = 453.42
                    dilat_menor = 168.6
                    dilat_maior = 195.9
                    auxiliar = 10
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 195.9 < dilat_term <= 222.2 or auxiliar == 10:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 369.01
                    react_maior = 418.5
                    dilat_menor = 195.9
                    dilat_maior = 222.2
                    auxiliar = 11
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 222.2 < dilat_term <= 255.4 or auxiliar == 11:
                    dilat_term = arm_dilat
                    lira1 = 6500
                    react_menor = 331.57
                    react_maior = 381.12
                    dilat_menor = 222.2
                    dilat_maior = 255.4
                    auxiliar = 12
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 10:
                if dilat_term <= 4.9 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 1000
                    react_menor = 0
                    react_maior = 1575.8
                    dilat_menor = 0
                    dilat_maior = 4.9
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 4.9 < dilat_term <= 13.8 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 1500
                    react_menor = 552.31
                    react_maior = 1567.65
                    dilat_menor = 4.9
                    dilat_maior = 13.8
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 13.8 < dilat_term <= 29.8 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 709.69
                    react_maior = 1527.5
                    dilat_menor = 13.8
                    dilat_maior = 29.8
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 29.8 < dilat_term <= 50.1 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 915.35
                    react_maior = 1540.41
                    dilat_menor = 29.8
                    dilat_maior = 50.1
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 50.1 < dilat_term <= 68.4 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 966.24
                    react_maior = 1317.8
                    dilat_menor = 50.1
                    dilat_maior = 68.4
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 68.4 < dilat_term <= 85.9 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 923.48
                    react_maior = 1160.14
                    dilat_menor = 68.4
                    dilat_maior = 85.9
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 85.9 < dilat_term <= 105.6 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 817.55
                    react_maior = 1005.36
                    dilat_menor = 85.9
                    dilat_maior = 105.6
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 105.6 < dilat_term <= 125.7 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 764.73
                    react_maior = 909.66
                    dilat_menor = 105.6
                    dilat_maior = 125.7
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 125.7 < dilat_term <= 146.4 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 712.05
                    react_maior = 829.81
                    dilat_menor = 125.7
                    dilat_maior = 146.4
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 146.4 < dilat_term <= 169.8 or auxiliar == 9:
                    dilat_term = arm_dilat
                    lira1 = 5500
                    react_menor = 664.71
                    react_maior = 770.94
                    dilat_menor = 146.4
                    dilat_maior = 169.8
                    auxiliar = 10
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 169.8 < dilat_term <= 192.2 or auxiliar == 10:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 629.57
                    react_maior = 712.28
                    dilat_menor = 169.8
                    dilat_maior = 192.2
                    auxiliar = 11
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 192.2 < dilat_term <= 217.2 or auxiliar == 11:
                    dilat_term = arm_dilat
                    lira1 = 6500
                    react_menor = 591.22
                    react_maior = 668.22
                    dilat_menor = 192.2
                    dilat_maior = 217.2
                    auxiliar = 12
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 217.2 < dilat_term <= 250 or auxiliar == 12:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 562.29
                    react_maior = 647.11
                    dilat_menor = 217.2
                    dilat_maior = 250
                    auxiliar = 13
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 12:
                if dilat_term <= 28.1 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 0
                    react_maior = 2099.86
                    dilat_menor = 0
                    dilat_maior = 28.1
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 28.1 < dilat_term <= 45.9 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 1260.5
                    react_maior = 2056.71
                    dilat_menor = 28.1
                    dilat_maior = 45.9
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 45.9 < dilat_term <= 64.6 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 1296.92
                    react_maior = 1825.77
                    dilat_menor = 45.9
                    dilat_maior = 64.6
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 64.6 < dilat_term <= 79.7 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 1284.26
                    react_maior = 1585.44
                    dilat_menor = 64.6
                    dilat_maior = 79.7
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 79.7 < dilat_term <= 97.3 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1123.26
                    react_maior = 1372.46
                    dilat_menor = 79.7
                    dilat_maior = 97.3
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 97.3 < dilat_term <= 115.3 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 1048.25
                    react_maior = 1242.27
                    dilat_menor = 97.3
                    dilat_maior = 115.3
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 115.3 < dilat_term <= 134.2 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 976.08
                    react_maior = 1135.74
                    dilat_menor = 115.3
                    dilat_maior = 134.2
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 134.2 < dilat_term <= 174.8 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 748.11
                    react_maior = 974.43
                    dilat_menor = 134.2
                    dilat_maior = 174.8
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 174.8 < dilat_term <= 217.8 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 684.68
                    react_maior = 853.27
                    dilat_menor = 174.8
                    dilat_maior = 217.8
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 217.8 < dilat_term <= 264.5 or auxiliar == 9:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 628.8
                    react_maior = 763.64
                    dilat_menor = 217.8
                    dilat_maior = 264.5
                    auxiliar = 10
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 14:
                if dilat_term <= 19.4 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 0
                    react_maior = 1978.44
                    dilat_menor = 0
                    dilat_maior = 19.4
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 19.4 < dilat_term <= 37.4 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 1053.64
                    react_maior = 2028.92
                    dilat_menor = 19.4
                    dilat_maior = 37.4
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 37.4 < dilat_term <= 57.8 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 1335.97
                    react_maior = 2067.45
                    dilat_menor = 37.4
                    dilat_maior = 57.8
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 57.8 < dilat_term <= 79.7 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 1391.45
                    react_maior = 1919.01
                    dilat_menor = 57.8
                    dilat_maior = 79.7
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 79.7 < dilat_term <= 95.7 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1415.52
                    react_maior = 1700.21
                    dilat_menor = 79.7
                    dilat_maior = 95.7
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 95.7 < dilat_term <= 114.1 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 1252.11
                    react_maior = 1492.12
                    dilat_menor = 95.7
                    dilat_maior = 114.1
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 114.1 < dilat_term <= 132.4 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 1173.64
                    react_maior = 1361.36
                    dilat_menor = 114.1
                    dilat_maior = 132.4
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 132.4 < dilat_term <= 171.7 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 898.85
                    react_maior = 1165.9
                    dilat_menor = 132.4
                    dilat_maior = 171.7
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 171.7 < dilat_term <= 213.4 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 821.19
                    react_maior = 1020.75
                    dilat_menor = 171.7
                    dilat_maior = 213.4
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 213.4 < dilat_term <= 257.5 or auxiliar == 9:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 754.05
                    react_maior = 909.83
                    dilat_menor = 213.4
                    dilat_maior = 257.5
                    auxiliar = 10
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 16:
                if dilat_term <= 15.4 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 0
                    react_maior = 1993.72
                    dilat_menor = 0
                    dilat_maior = 15.4
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 15.4 < dilat_term <= 28.9 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 1070.37
                    react_maior = 2009.66
                    dilat_menor = 15.4
                    dilat_maior = 28.9
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 28.9 < dilat_term <= 45 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 1321.66
                    react_maior = 2055.13
                    dilat_menor = 28.9
                    dilat_maior = 45
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 45 < dilat_term <= 65.3 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 1386.97
                    react_maior = 2014.46
                    dilat_menor = 45
                    dilat_maior = 65.3
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 65.3 < dilat_term <= 90 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1487.23
                    react_maior = 2051.06
                    dilat_menor = 65.3
                    dilat_maior = 90
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 90 < dilat_term <= 108.9 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 151.81
                    react_maior = 1834.56
                    dilat_menor = 90
                    dilat_maior = 108.9
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 108.9 < dilat_term <= 125.7 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 1445.48
                    react_maior = 1667.82
                    dilat_menor = 108.9
                    dilat_maior = 125.7
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 125.7 < dilat_term <= 163 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 1105.22
                    react_maior = 1434.13
                    dilat_menor = 125.7
                    dilat_maior = 163
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 163 < dilat_term <= 197.1 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 1024.66
                    react_maior = 1238.98
                    dilat_menor = 163
                    dilat_maior = 197.1
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 197.1 < dilat_term <= 240.4 or auxiliar == 9:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 908.69
                    react_maior = 1108.21
                    dilat_menor = 197.1
                    dilat_maior = 240.4
                    auxiliar = 10
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 240.4 < dilat_term <= 283 or auxiliar == 10:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 851.88
                    react_maior = 1002.58
                    dilat_menor = 240.4
                    dilat_maior = 283
                    auxiliar = 11
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 18:
                if dilat_term <= 12.3 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 2000
                    react_menor = 0
                    react_maior = 1978.05
                    dilat_menor = 0
                    dilat_maior = 12.3
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 12.3 < dilat_term <= 23.9 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 2500
                    react_menor = 1054
                    react_maior = 2055.28
                    dilat_menor = 12.3
                    dilat_maior = 23.9
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 23.9 < dilat_term <= 35.7 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 1348.04
                    react_maior = 2011.71
                    dilat_menor = 23.9
                    dilat_maior = 35.7
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 35.7 < dilat_term <= 54 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 3500
                    react_menor = 1363.78
                    react_maior = 2060.72
                    dilat_menor = 35.7
                    dilat_maior = 54
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 54 < dilat_term <= 72.5 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1520.75
                    react_maior = 2041.44
                    dilat_menor = 54
                    dilat_maior = 72.5
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 72.5 < dilat_term <= 96.6 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 1512.86
                    react_maior = 2017.11
                    dilat_menor = 72.5
                    dilat_maior = 96.6
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 96.6 < dilat_term <= 122 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 1590.4
                    react_maior = 2008.68
                    dilat_menor = 96.6
                    dilat_maior = 122
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 122 < dilat_term <= 156.3 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 1333.57
                    react_maior = 1708.14
                    dilat_menor = 122
                    dilat_maior = 156.3
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 156.3 < dilat_term <= 192.2 or auxiliar == 8:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 1210.18
                    react_maior = 1488.11
                    dilat_menor = 156.3
                    dilat_maior = 192.2
                    auxiliar = 9
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 192.2 < dilat_term <= 234.3 or auxiliar == 9:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 1041.26
                    react_maior = 1268.99
                    dilat_menor = 192.2
                    dilat_maior = 234.3
                    auxiliar = 10
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 234.3 < dilat_term <= 275.2 or auxiliar == 10:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 974.91
                    react_maior = 1145.16
                    dilat_menor = 234.3
                    dilat_maior = 275.2
                    auxiliar = 11
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 20:
                if dilat_term <= 41.4 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 0
                    react_maior = 3053.98
                    dilat_menor = 0
                    dilat_maior = 41.4
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 41.4 < dilat_term <= 85.8 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1447.73
                    react_maior = 2999.21
                    dilat_menor = 41.4
                    dilat_maior = 85.8
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 85.8 < dilat_term <= 101.5 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 4500
                    react_menor = 2296.06
                    react_maior = 2715.87
                    dilat_menor = 85.8
                    dilat_maior = 101.5
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 101.5 < dilat_term <= 117.6 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 2070.69
                    react_maior = 2398.82
                    dilat_menor = 101.5
                    dilat_maior = 117.6
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 117.6 < dilat_term <= 150.9 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 1594.78
                    react_maior = 2045.24
                    dilat_menor = 117.6
                    dilat_maior = 150.9
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 150.9 < dilat_term <= 186.6 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 1406.63
                    react_maior = 1739.4
                    dilat_menor = 150.9
                    dilat_maior = 186.6
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 186.6 < dilat_term <= 222.2 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 1294.1
                    react_maior = 1541.38
                    dilat_menor = 186.6
                    dilat_maior = 222.2
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 222.2 < dilat_term <= 264.7 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 1122.23
                    react_maior = 1337.13
                    dilat_menor = 222.2
                    dilat_maior = 264.7
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 22:
                if dilat_term <= 35.2 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 0
                    react_maior = 3041.43
                    dilat_menor = 0
                    dilat_maior = 35.2
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 35.2 < dilat_term <= 75 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1742.9
                    react_maior = 3074.23
                    dilat_menor = 35.2
                    dilat_maior = 75
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 75 < dilat_term <= 115.6 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 1852.63
                    react_maior = 2854.17
                    dilat_menor = 75
                    dilat_maior = 115.6
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 115.6 < dilat_term <= 147.7 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 1838.92
                    react_maior = 2348.34
                    dilat_menor = 115.6
                    dilat_maior = 147.7
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 147.7 < dilat_term <= 180.8 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 1668.49
                    react_maior = 2042.2
                    dilat_menor = 147.7
                    dilat_maior = 180.8
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 180.8 < dilat_term <= 217.2 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 1476.62
                    react_maior = 1773.21
                    dilat_menor = 180.8
                    dilat_maior = 217.2
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 217.2 < dilat_term <= 258.3 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 1298.64
                    react_maior = 1544.06
                    dilat_menor = 217.2
                    dilat_maior = 258.3
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 24:
                if dilat_term <= 35.7 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 0
                    react_maior = 3510.8
                    dilat_menor = 0
                    dilat_maior = 35.7
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 35.7 < dilat_term <= 74.2 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1687.38
                    react_maior = 3507.28
                    dilat_menor = 35.7
                    dilat_maior = 74.2
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 74.2 < dilat_term <= 113.4 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 2107.71
                    react_maior = 3222.4
                    dilat_menor = 74.2
                    dilat_maior = 113.4
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 113.4 < dilat_term <= 145.6 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 2076.67
                    react_maior = 2667.07
                    dilat_menor = 113.4
                    dilat_maior = 145.6
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 145.6 < dilat_term <= 178.1 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 1894.18
                    react_maior = 2317.31
                    dilat_menor = 145.6
                    dilat_maior = 178.1
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 178.1 < dilat_term <= 213.4 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 1679.17
                    react_maior = 2011.85
                    dilat_menor = 178.1
                    dilat_maior = 213.4
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 213.4 < dilat_term <= 248.7 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 1554.64
                    react_maior = 1811.38
                    dilat_menor = 213.4
                    dilat_maior = 248.7
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 248.7 < dilat_term <= 288.9 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 10000
                    react_menor = 1367.5
                    react_maior = 1588.87
                    dilat_menor = 248.7
                    dilat_maior = 288.9
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 26:
                if dilat_term <= 31.1 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 3000
                    react_menor = 0
                    react_maior = 3534.06
                    dilat_menor = 0
                    dilat_maior = 31.1
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 31.1 < dilat_term <= 64.7 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 1677.42
                    react_maior = 3486.51
                    dilat_menor = 31.1
                    dilat_maior = 64.7
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 64.7 < dilat_term <= 109.9 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 2088.45
                    react_maior = 3546.38
                    dilat_menor = 64.7
                    dilat_maior = 109.9
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 109.9 < dilat_term <= 145.2 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 2232.49
                    react_maior = 2950.69
                    dilat_menor = 109.9
                    dilat_maior = 145.2
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 145.2 < dilat_term <= 177.3 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 2091.1
                    react_maior = 2552.48
                    dilat_menor = 145.2
                    dilat_maior = 177.3
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 177.3 < dilat_term <= 210.9 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 1900.19
                    react_maior = 2260.87
                    dilat_menor = 177.3
                    dilat_maior = 210.97
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 210.9 < dilat_term <= 244.9 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 1747.27
                    react_maior = 2028.55
                    dilat_menor = 210.9
                    dilat_maior = 244.9
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 244.9 < dilat_term <= 284.1 or auxiliar == 7:
                    dilat_term = arm_dilat
                    lira1 = 10000
                    react_menor = 1537.16
                    react_maior = 1783.58
                    dilat_menor = 244.8
                    dilat_maior = 284.1
                    auxiliar = 8
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 28:
                if dilat_term <= 58.3 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 0
                    react_maior = 3540.45
                    dilat_menor = 0
                    dilat_maior = 58.3
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 58.3 < dilat_term <= 98 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 2113.3
                    react_maior = 3555.79
                    dilat_menor = 58.3
                    dilat_maior = 98
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 98 < dilat_term <= 143.4 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 2241.61
                    react_maior = 3278.21
                    dilat_menor = 98
                    dilat_maior = 143.4
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 143.4 < dilat_term <= 175.4 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 2320.55
                    react_maior = 2838.88
                    dilat_menor = 143.4
                    dilat_maior = 175.4
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 175.4 < dilat_term <= 209 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 2112.24
                    react_maior = 2517.11
                    dilat_menor = 175.4
                    dilat_maior = 209
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 209 < dilat_term <= 243 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 1944.89
                    react_maior = 2260.67
                    dilat_menor = 209
                    dilat_maior = 243
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 243 < dilat_term <= 280.8 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 10000
                    react_menor = 1719.36
                    react_maior = 1986.58
                    dilat_menor = 243
                    dilat_maior = 280.8
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 30:
                if dilat_term <= 51.8 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 0
                    react_maior = 3521.03
                    dilat_menor = 0
                    dilat_maior = 51.8
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 51.8 < dilat_term <= 88 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 2093.92
                    react_maior = 3555.7
                    dilat_menor = 51.8
                    dilat_maior = 88
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 88 < dilat_term <= 139.1 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 2244.23
                    react_maior = 3544.63
                    dilat_menor = 88
                    dilat_maior = 139.1
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 139.1 < dilat_term <= 174.2 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 2505.69
                    react_maior = 3137.61
                    dilat_menor = 139.1
                    dilat_maior = 174.2
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 174.2 < dilat_term <= 207.1 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 2332.62
                    react_maior = 2774.33
                    dilat_menor = 174.2
                    dilat_maior = 207.1
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 207.1 < dilat_term <= 239.8 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 2142.7
                    react_maior = 2480.59
                    dilat_menor = 207.1
                    dilat_maior = 239.8
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 239.8 < dilat_term <= 277.6 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 10000
                    react_menor = 1891.06
                    react_maior = 2188.64
                    dilat_menor = 239.8
                    dilat_maior = 277.6
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0

            elif self.diametro == 32:
                if dilat_term <= 46.7 or auxiliar == 0:
                    dilat_term = arm_dilat
                    lira1 = 4000
                    react_menor = 0
                    react_maior = 3521.57
                    dilat_menor = 0
                    dilat_maior = 46.7
                    auxiliar = 1
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 46.7 < dilat_term <= 78.5 or auxiliar == 1:
                    dilat_term = arm_dilat
                    lira1 = 5000
                    react_menor = 2086.36
                    react_maior = 3505.55
                    dilat_menor = 46.7
                    dilat_maior = 78.5
                    auxiliar = 2
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 78.5 < dilat_term <= 124.4 or auxiliar == 2:
                    dilat_term = arm_dilat
                    lira1 = 6000
                    react_menor = 2214.12
                    react_maior = 3506.96
                    dilat_menor = 78.5
                    dilat_maior = 124.4
                    auxiliar = 3
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 124.4 < dilat_term <= 172.9 or auxiliar == 3:
                    dilat_term = arm_dilat
                    lira1 = 7000
                    react_menor = 2475.2
                    react_maior = 3439.63
                    dilat_menor = 124.4
                    dilat_maior = 172.9
                    auxiliar = 4
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 172.9 < dilat_term <= 205.9 or auxiliar == 4:
                    dilat_term = arm_dilat
                    lira1 = 8000
                    react_menor = 2554.57
                    react_maior = 3041.61
                    dilat_menor = 172.9
                    dilat_maior = 205.9
                    auxiliar = 5
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 205.9 < dilat_term <= 238.6 or auxiliar == 5:
                    dilat_term = arm_dilat
                    lira1 = 9000
                    react_menor = 2347.67
                    react_maior = 2720.05
                    dilat_menor = 205.9
                    dilat_maior = 238.6
                    auxiliar = 6
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                elif 238.6 < dilat_term <= 276.8 or auxiliar == 6:
                    dilat_term = arm_dilat
                    lira1 = 10000
                    react_menor = 2077.63
                    react_maior = 2410.46
                    dilat_menor = 238.6
                    dilat_maior = 276.8
                    auxiliar = 7
                    react_anc_term1 = self.interpol(dilat_maior, dilat_term, dilat_menor, react_maior, react_menor)
                    dilat_term = 10_000
                else:
                    k1 = 1
                    react_anc_term1 = 0
        soma1 = react_anc_term1 + atrito

        return lira1, react_anc_term1, soma1, k1

    # Entrar com variáveis para iteraçãoc (com admissíveis por diâmetro)
    def preparacao_iteracao(self):
        atrito = 0
        if self.diametro == 2 or self.diametro == 3 or self.diametro == 4 or self.diametro == 6:
            adm = 2000
        elif self.diametro == 8 or self.diametro == 10:
            adm = 3500
        elif self.diametro == 12 or self.diametro == 14 or self.diametro == 16 or self.diametro == 18:
            adm = 4000
        elif self.diametro == 20 or self.diametro == 22:
            adm = 4500
        else:
            adm = 5000
        lira1 = react_anc_term1 = soma = 0.00
        cont1 = 0
        return cont1, lira1, react_anc_term1, soma, adm, atrito

    # Corresponder os dados inputados com leitura de banco de dados
    def corresp_codigos(self, lira1):
        if self.material_tub == "AÇO CARBONO":
            material_banco = "Aço Carbono".strip()
        elif self.material_tub == "AÇO INOX (304, 305, 316, 317, 321, 347, 348)":
            material_banco = "Aço Inox".strip()
        elif self.material_tub == "AÇO INOX (309, 310, 315, XM-19)":
            material_banco = "Aço Inox".strip()
        else:
            material_banco = "Aço Carbono".strip()

        # Escolhe a temperatura mais próxima e maior entre as temperaturas disponíveis.
        lista_temperatura_banco = [38, 93, 149, 204, 260, 316, 371]
        temperatura_banco_dados1 = next((t for t in lista_temperatura_banco if t >= self.temperatura), None)

        nps1 = str(self.diametro)
        sch1 = str(self.schedule)

        comprimento_lira1 = float(lira1 / 1000) * 0.2

        if self.densidade_fluido == "Líquido (1 g/cm^3)":
            dens_fluido_lista1 = 1.0
        else:
            dens_fluido_lista1 = 0.0

        return material_banco, temperatura_banco_dados1, comprimento_lira1, dens_fluido_lista1, nps1, sch1

    # Busca no banco de dados
    def buscabancodados(self, dados_planilha_vao1, material_banco, temperatura_banco_dados, dens_fluido_lista1,
                        nps1, sch1):

        vao_suportes1 = pesototalcomisolamento1 = carga_por_apoio1 = 0
        i = 0
        j = 0
        while i < len(dados_planilha_vao1) and j == 0:
            if dados_planilha_vao1[i][0] == material_banco and round(dados_planilha_vao1[i][1], 0) == round(
                    temperatura_banco_dados, 0) and dados_planilha_vao1[i][2] == dens_fluido_lista1 and \
                    dados_planilha_vao1[i][3].strip() == nps1.strip() and dados_planilha_vao1[i][4].strip() == sch1.strip():
                linha = dados_planilha_vao1[i]
                vao_suportes1 = linha[6]
                pesototalcomisolamento1 = linha[5] * 10  # *10 para converter de kgf/m para N/m
                carga_por_apoio1 = linha[7] * 10  # *10 para converter de kgf/m para N/m
                j = 1
            else:
                i = i + 1

        if i == len(dados_planilha_vao1):
            raise Exception("Combinação não encontrada")

        return vao_suportes1, pesototalcomisolamento1, carga_por_apoio1

    # Cálculo do número de suportes no trecho reto
    def calculonumerosuportes(self, vao_suportes1):

        if self.comprimento_trecho_reto <= vao_suportes1:
            nsuportes = 2
            return nsuportes
        else:
            nsuportes = self.comprimento_trecho_reto / vao_suportes1
            nsuportes = math.ceil(nsuportes) + 1
            return nsuportes

    # Cálculo do número de apoios
    def calculonumeroapoios(self, vao_suportes1, numero_suportes1):
        if self.comprimento_trecho_reto <= vao_suportes1:
            apoios = 0
            return apoios
        else:
            apoios = numero_suportes1 - 2
            return apoios

    # Cálculo da carga devido ao atrito nos suportes na lira
    def calculocargalira(self, complira, pesototal):
        cargalira = pesototal * complira * 2
        return cargalira

    # Cálculo da carga devido ao atrito total na ancoragem
    def calculocargaancoragem(self, numero_apoios1, carga_por_apoio1, cargalira):
        carga = (cargalira + (numero_apoios1 * carga_por_apoio1)) * 0.3 / 2
        return carga

    # Soma a carga térmica com a carga devido ao atrito na ancoragem
    def somaancoragem(self, carga_ancoragem1, react_anc_term1, contad, adm1):
        atrito = carga_ancoragem1 / 10
        soma = atrito + react_anc_term1
        if atrito > adm1:
            raise Exception("Forças na ancoragem maiores que admissíveis. Por favor, dividir em mais trechos")
        else:
            contad = contad + 1
        return soma, contad

    # ////////////////////////////////////// MAIN /////////////////////////////////////
    def main(self):
        dados_planilha_vao = self.carregar_dados()

        # LISTA DE COEFICIENTE CAESAR II
        list_group1 = [9.9, 10.7, 11.1, 11.5, 11.8, 11.9, 12.1, 12.3, 12.4, 12.6, 12.7, 12.9, 13, 13.2, 13.3]
        list_group2 = [10.8, 11.7, 12.0, 12.6, 12.8, 13, 13.1, 13.2, 13.4, 13.5, 13.6, 13.7, 13.8, 13.9, 14]
        list_inox1 = [13.5, 14.3, 14.7, 15.3, 15.6, 15.9, 16.2, 16.4, 16.6, 16.8, 17, 17.2, 17.4, 17.5, 17.7]
        list_inox2 = [12.8, 13.6, 14.1, 14.7, 15, 15.2, 15.4, 15.6, 15.7, 15.9, 16, 16.1, 16.3, 16.4, 16.5]
        list_titanium = [8.2, 8.2, 8.2, 8.3, 8.4, 8.5, 8.5, 8.6, 8.6, 8.6, 8.7, 8.7, 8.7, 8.8, 8.8]
        list_coef_temp = [-200, -100, -50, 20, 50, 75, 100, 125, 150, 175, 200, 225, 250, 275, 300]

        # ---------------------------------DILATAÇÃO TÉRMICA-------------------------------
        # Alocação da temperatura dentro dos vetores
        aux = self.aloc_temp(list_coef_temp)

        # Escolha do coeficiente de dilatação a se utilizado
        list_mat_use = self.lista_coefic_use(list_group1, list_inox1, list_inox2, list_titanium, list_group2)

        # Interpolação da temperatura
        coef_term = self.interpol(list_coef_temp[aux], self.temperatura, list_coef_temp[aux - 1], list_mat_use[aux],
                                  list_mat_use[aux - 1]) / 1000

        # Cálculo dilatação térmica
        dilat_term, limite_dilat = self.calc_dilat(coef_term)

        if dilat_term <= limite_dilat:
            # -------------------------------DIMENSIONAMENTO LIRA------------------------------
            # Preparação para cálculo
            cont, lira, react_anc_term, soma, adm, atrito = self.preparacao_iteracao()

            # Cálculo da lira
            while cont < 10:
                lira, react_anc_term, soma, k = self.dimensinamento_liras(dilat_term, atrito, adm)

                # Correspondencia entre códigos
                material_banco, temperatura_banco_dados, comprimento_lira, dens_fluido_lista, nps, sch \
                    = self.corresp_codigos(lira)

                # Busca no banco de dados
                vao_suportes, pesototalcomisolamento, carga_por_apoio = self.buscabancodados(dados_planilha_vao,
                                                                                             material_banco,
                                                                                             temperatura_banco_dados,
                                                                                             dens_fluido_lista,
                                                                                             nps, sch)

                # Chama a função para calcular número de suportes.
                numero_suportes = self.calculonumerosuportes(vao_suportes)

                # Chama a função para calcular número de apoios.
                numero_apoios = self.calculonumeroapoios(vao_suportes, numero_suportes)

                # Chama a função para calcular a carga na ancoragem devido à lira.
                carga_lira = self.calculocargalira(comprimento_lira, pesototalcomisolamento)

                # Chama a função para calcular a carga na ancoragem.
                carga_ancoragem = self.calculocargaancoragem(numero_apoios, carga_por_apoio, carga_lira)
                atrito = carga_ancoragem / 10

                # Faz a soma das cargas de atrito e térmico
                soma, cont = self.somaancoragem(carga_ancoragem, react_anc_term, cont, adm)

        else:
            raise Exception(
                "Dilação maior que o admissível. Por favor, aumentar o número liras, isso resulta em um trecho reto menor. Ex. 2 Liras => Trecho reto / 2")

        # print("\nCoeficiente de dilatação térmica calculado = " + str(round(coef_term, 5)) + " mm/(m.°C)")
        # print("\nDilatação térmica calculada = " + str(round(dilat_term, 2)) + " mm")
        # print("\nComprimento da lira quadrada = " + str(lira) + " mm")
        # print("\nReação térmica na ancoragem = " + str(round(react_anc_term, 2)) + " kgf\n")
        # print('Vão entre suportes = {:.1f} m'.format(vao_suportes) + "\n")
        # print('Número de suportes = {}'.format(numero_suportes) + "\n")
        # print('Número de apoios = {}'.format(numero_apoios) + "\n")
        # print('Peso por apoio = {:.1f} kgf'.format(carga_por_apoio / 10) + "\n")
        # print('Carga devido ao atrito na ancoragem = {:.1f} kgf'.format(carga_ancoragem / 10) + "\n")
        # print("Carga lateral total na ancoragem = " + str(round(soma, 1)) + " kgf")

        # Retorna o relatório em forma de string
        return {'coef_term': f'{round(coef_term, 5)} mm/(m.°C)', 'dil_term': f'{round(dilat_term, 2)} mm', 'comp_lira':
                f'{lira} mm', 'react_term': f'{round(react_anc_term, 2)} kgf', 'vao_sup': f'{vao_suportes}', 'n_sup':
                numero_suportes, 'n_apoios': numero_apoios, 'peso_ap': f'{round(carga_por_apoio / 9.76, 2)} kgf',
                'carga_anc': f'{round(carga_ancoragem / 9.76, 2)} kgf', 'carga_lateral_anc': f'{round(soma, 1)} kgf'}

#diametrot = 10
#temperaturat = 50
#materialt = "AÇO INOX (304, 305, 316, 317, 321, 347, 348)"
#comprimentot = 142
#schet = "10S"
#denst = "Líquido (1 g/cm^3)"

@shared_task(bind=True, base=DimensionamentoLira, name='A1Flex.calc_vao')
def task_calc_vao(self, *args, **kwargs):
    return self.main(*args, **kwargs)
