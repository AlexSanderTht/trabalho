from celery import shared_task, Task
import math


class A1FlexRigCil:

    def __init__(self, *args, **kwargs):
        # shell_diameter, shell_thickness, nozzle_diameter, nozzle_thickness, dist_head, dist_opp, elasticity_modulus [MPa]):
        self.shell_diameter = args[0]
        self.shell_thickness = args[1]
        self.nozzle_diameter = args[2]
        self.nozzle_thickness = args[3]
        self.dist_head = args[4]
        self.dist_opp = args[5]
        self.elasticity_modulus = args[6]

        # return self.run(*args, **kwargs)

    def calculo_momento(self):
        momento_inercia = (math.pi / 4) * (
                    (math.pow(self.nozzle_diameter / 2, 4)) - math.pow(self.nozzle_diameter/ 2 - self.nozzle_thickness, 4))
        return momento_inercia

    def fator_longitudinal(self):
        kbl = 0.2 * (self.shell_diameter / self.shell_thickness) * math.sqrt(self.shell_thickness / self.nozzle_thickness * self.nozzle_diameter / self.shell_diameter) * (self.nozzle_thickness / self.shell_thickness)
        return kbl

    def fator_circunferencial(self):
        kbc = 0.1 * math.pow(self.shell_diameter / self.shell_thickness, 1.5) * math.sqrt(
            self.shell_thickness / self.nozzle_thickness * (self.nozzle_diameter / self.shell_diameter)) * (self.nozzle_thickness / self.shell_thickness)
        return kbc

    def distancia_equivalente(self):
        menor_distancia = min(self.dist_head, self.dist_opp)
        distancia_equiv = 4 * menor_distancia * (self.dist_head + self.dist_opp - menor_distancia) / (self.dist_head + self.dist_opp)
        return distancia_equiv

    def alpha_cilindrico(self, distancia_equiv):
        alpha = 2 * distancia_equiv / self.shell_diameter
        return alpha

    def beta_cilindrico(self):
        beta = self.nozzle_diameter / self.shell_diameter
        return beta

    def gama_cilindrico(self):
        gama = (self.shell_diameter / 2) / self.shell_thickness
        return gama

    def calcular_coeficiente_a0(self, alpha):
        a0 = 0.591545078366948 + 0.0814007128862499 * alpha + 0.000107130341847395 * math.pow(alpha, 2) - 0.0000153232979849677 * math.pow(alpha, 3)
        return a0

    def calcular_coeficiente_a8(self, alpha):
        a8 = 0.360289729950409 + 0.18188036075297 * alpha - 0.00270106048725349 * math.pow(alpha, 2) + 0.0000269713439891017 * math.pow(alpha, 3)
        return a8

    def calcular_coeficiente_a4(self, alpha):
        a4 = 0.225792715291959 + 0.171387322892699 * alpha - 0.00293871584350036 * math.pow(alpha, 2) + 0.000026692136599199 * math.pow(alpha, 3)
        return a4

    def stiffness_a0(self, gama, coeficiente_a0):
        stiffa0 = self.elasticity_modulus * 0.5 * self.shell_diameter / (coeficiente_a0 * math.pow(gama, 2.22))
        return stiffa0

    def stiffness_a8(self, gama, coeficiente_a8):
        stiffa8 = self.elasticity_modulus * 0.5 * self.shell_diameter / (coeficiente_a8 * math.pow(gama, 2.125))
        return stiffa8

    def stiffness_a4(self, gama, coeficiente_a4):
        stiffa4 = self.elasticity_modulus * 0.5 * self.shell_diameter / (coeficiente_a4 * math.pow(gama, 2.1))
        return stiffa4

    def longitudinal(self, kbl, momento_inercia):
        stifflong = (1 / kbl) * (self.elasticity_modulus * momento_inercia / self.nozzle_diameter) * (math.pi / 180000)
        return stifflong

    def circunferential(self, kbc, momento_inercia):
        stiffcirc = (1 / kbc) * (self.elasticity_modulus * momento_inercia / self.nozzle_diameter) * (math.pi / 180000)
        return stiffcirc

    def axial_stiffness1(self, stiffa0, stiffa8, stiffa4, beta):
        axial_stiffness = (stiffa0 + (stiffa8 - stiffa0) * (beta - 0) / (0.125 - 0) + (
                    ((stiffa4 - stiffa8) / (0.25 - .125) - (stiffa8 - stiffa0) / (0.125 - 0)) / (0.25 - 0)) * (
                                      beta - 0) * (beta - 0.125))
        return axial_stiffness

    def rodar_calculo_cilindrico(self):
        momento_inercia = self.calculo_momento()
        kbl = self.fator_longitudinal()
        kbc = self.fator_circunferencial()
        menor_distancia = min(self.dist_head, self.dist_opp)
        distancia_equiv = self.distancia_equivalente()
        alpha = self.alpha_cilindrico(distancia_equiv)
        beta = self.beta_cilindrico()
        gama = self.gama_cilindrico()
        coeficiente_a0 = self.calcular_coeficiente_a0(alpha)
        coeficiente_a8 = self.calcular_coeficiente_a8(alpha)
        coeficiente_a4 = self.calcular_coeficiente_a4(alpha)
        stiffness_a0 = self.stiffness_a0(gama, coeficiente_a0)
        stiffness_a8 = self.stiffness_a8(gama, coeficiente_a8)
        stiffness_a4 = self.stiffness_a4(gama, coeficiente_a4)
        longitudinal = self.longitudinal(kbl, momento_inercia)
        circunferential = self.circunferential(kbc, momento_inercia)
        axial_stiffness = self.axial_stiffness1(stiffness_a0, stiffness_a8, stiffness_a4, beta)

        ##print para ver se os cálculos estão certos
        print('O momento de inércia é:', momento_inercia, 'mm4')
        print('O fator de flexibilidade longitudinal é:', kbl)
        print('O fator de flexibilidade circunferencial é:', kbc)
        print('Menor distancia:', menor_distancia)
        print('A distância equivalente é:', distancia_equiv, 'mm')
        print('O fator alpha é:', alpha)
        print('O fator beta é:', beta)
        print('O fator gama é:', gama)
        print('O coeficiente A0 é:', coeficiente_a0)
        print('O coeficiente A8 é:', coeficiente_a8)
        print('O coeficiente A4 é:', coeficiente_a4)
        print('A rigidez à flexão longitudinal é:', longitudinal, 'N.m/deg')
        print('A rigidez à flexão circunferencial é:', circunferential, ' N.m/deg')
        print('A rigidez axial é:', axial_stiffness, 'N/mm')

        #arredondar as variaveis aqui
        longitudinal = round(longitudinal, 2)
        circunferential = round(circunferential, 2)
        axial_stiffness = round(axial_stiffness, 2)
        momento_inercia = round(momento_inercia, 2)
        kbl = round(kbl, 3)
        kbc = round(kbc, 3)
        coeficiente_a0 = round(coeficiente_a0, 3)
        coeficiente_a8 = round(coeficiente_a8, 3)
        coeficiente_a4 = round(coeficiente_a4, 3)
        distancia_equiv = round(distancia_equiv)
        alpha = round(alpha, 3)
        beta = round(beta, 3)
        gama = round(gama, 3)

        ## Dicionario com o retorno de todas as variaveis com seus nomes
        return {
            'kz': longitudinal, #Rigidez longitudinal (Kz)
            'kx': circunferential, #Rigidez circunferencial (Kx)
            'ky': axial_stiffness, #Rigidez axial (Ky)
            'm_iner': momento_inercia, #Momento de Inércia
            'kbl': kbl, #Fator de Flexibilidade longitudinal
            'kbc': kbc, #Fator de Flexibilidade circunferencial
            'men_dist': menor_distancia, #Menor Distância até o Reforço
            'dist_equ': distancia_equiv, #Distância Equivalente
            'alpha': alpha,
            'beta': beta,
            'gama': gama,
            'coef_a0': coeficiente_a0, #Coeficiente A0
            'coef_a8': coeficiente_a8, #Coeficiente A8
            'coef_a4': coeficiente_a4 #Coeficiente A4
            }


class A1FlexRigEsf:
    def __init__(self, crown_radius, head_thickness, nozzle_diameter, elasticity_modulus, pad_thickness, pad_diameter):
        self.crown_radius = crown_radius
        self.head_thickness = head_thickness
        self.nozzle_diameter = nozzle_diameter
        self.elasticity_modulus = elasticity_modulus  #[MPa]
        self.pad_thickness = pad_thickness
        self.pad_diameter = pad_diameter

    def effective_radius(self):
        effective_radius = 2 * (math.pow((self.crown_radius * (self.head_thickness + self.pad_thickness)), 0.5))
        return effective_radius

    def equiv_thickness(self, effective_radius):
        if self.pad_diameter / 2 >= effective_radius:
            thickness = self.head_thickness + self.pad_thickness
        else:
            thickness = self.head_thickness
        return thickness


    def head_parameter(self, thickness):
        head_parameter = 1.82 * (self.nozzle_diameter / 2) / math.sqrt(self.crown_radius * thickness)
        return head_parameter

    def alpha_esferico(self, headparameter):

        if headparameter < 0.106947:
            alpha = 0.389163
            return alpha

        elif headparameter >= 4.00121:
            alpha = 0.0338689
            return alpha

        else:
            alpha = 0.00384913608914061 * math.pow(headparameter, 4) - 0.0446635651933667 * math.pow(headparameter,3) +\
                    0.200057922873542 * math.pow(headparameter, 2) - 0.430348521195402 * headparameter + 0.42851937806208
            return alpha

    def beta_esferico(self, headparameter):
        if headparameter < 0.11942:
            beta = 0.112418
            return beta

        elif headparameter >= 4.00121:
            beta = 0.0232971
            return beta

        else:
            beta = - 0.00410393572669498 * math.pow(headparameter, 6) + 0.057208860327612 * math.pow(headparameter,
                                                                                         5) - 0.316185555758608 * math.pow(
                headparameter, 4) + 0.879149998421523 * math.pow(headparameter, 3) - 1.26418943831371 * math.pow(headparameter,
                                                                                         2) + 0.777271363169362 * headparameter + 0.0466054699424744
            return beta

    def axial_stiffness2(self, thickness, alpha):
        axial_stiffness = (self.elasticity_modulus * math.pow(thickness, 2) / self.crown_radius) / alpha
        return axial_stiffness

    def bending_stiffness(self, thickness, beta):
        bendingstiff = math.pi / 180 * (self.nozzle_diameter / 2 * self.elasticity_modulus * math.pow(thickness, 2) / math.sqrt(
            self.crown_radius / thickness) / beta / 1000)
        return bendingstiff

    def rodar_calculo_esferico(self):
        raio_efetivo = self.effective_radius()
        thickness = self.equiv_thickness(raio_efetivo)
        u = self.head_parameter(thickness)
        alpha = self.alpha_esferico(u)
        beta = self.beta_esferico(u)
        axial_stiffness = self.axial_stiffness2(thickness, alpha)
        bending_stiffness = self.bending_stiffness(thickness, beta)

        ## Print para ver se os cálculos estão certos
        print('O Raio efetivo do Pad', raio_efetivo)
        print('A espessura equivalente', thickness)
        print('O parâmetro da cabeça é', u)
        print('O parâmetro alpha ', alpha)
        print('O parâmetro beta é', beta)
        print('A rigidez axial é', axial_stiffness)
        print('A rigidez à flexão circunferencial e longitudinal são', bending_stiffness)

        ## Arredondar as variaveis aqui
        bending_stiffness = round(bending_stiffness, 2)
        axial_stiffness = round(axial_stiffness, 2)
        raio_efetivo = round(raio_efetivo, 2)
        thickness = round(thickness, 2)
        u = round(u, 2)
        alpha = round(alpha, 3)
        beta = round(beta, 3)

        ## Dicionario com o retorno de todas as variaveis com seus nomes
        return {'rig_rotac_kx_ky': bending_stiffness, 'rig_axil_Kz': axial_stiffness, 'raio_ef_pad': raio_efetivo,
                'esp_eq': thickness, 'param_cabeca': u, 'fator_alpha': alpha, 'fator_beta': beta}


# @shared_task(bind=True, base=A1FlexRigCil, name='A1Flex.rig_cil')
# def task_rig_cil(self, *args, **kwargs):
#     return self.calc_sup_flex(self, *args, **kwargs)
#
#
# @shared_task(bind=True, base=A1FlexRigEsf, name='A1Flex.rig_esp')
# def task_rig_esf(self, *args, **kwargs):
#     return self.calc_sup_flex(self, *args, **kwargs)

#CalculadoraCilindrica(400, 10, 273, 9.53, 400, 400, 200000).rodar_calulo_cilindrico()
#CalculadoraEsferica(600, 11.57, 273, 200000, 3, 600).rodar_calculo_esferico()