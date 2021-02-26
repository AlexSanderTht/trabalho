
import math

class CalculadoraCilindrica:
    def __init__(self, shell_diameter, shell_thickness, nozzle_diameter, nozzle_thickness, dist_head, dist_opp, elasticity_modulus):
        self.shell_diameter = shell_diameter
        self.shell_thickness = shell_thickness
        self.nozzle_diameter = nozzle_diameter
        self.nozzle_thickness = nozzle_thickness
        self.dist_head = dist_head
        self.dist_opp = dist_opp
        self.elasticity_modulus = elasticity_modulus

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

    def calcular_coeficientea0(self, alpha):
        a0 = 0.591545078366948 + 0.0814007128862499 * alpha + 0.000107130341847395 * math.pow(alpha, 2) - 0.0000153232979849677 * math.pow(alpha, 3)
        return a0

    def calcular_coeficientea8(self, alpha):
        a8 = 0.360289729950409 + 0.18188036075297 * alpha - 0.00270106048725349 * math.pow(alpha, 2) + 0.0000269713439891017 * math.pow(alpha, 3)
        return a8

    def calcular_coeficientea4(self, alpha):
        a4 = 0.225792715291959 + 0.171387322892699 * alpha - 0.00293871584350036 * math.pow(alpha, 2) + 0.000026692136599199 * math.pow(alpha, 3)
        return a4

    def stiffnessa0(self, gama, coeficientea0):
        stiffa0 = self.elasticity_modulus * 0.5 * self.shell_diameter / (coeficientea0 * math.pow(gama, 2.22))
        return stiffa0

    def stiffnessa8(self, gama, coeficientea8):
        stiffa8 = self.elasticity_modulus * 0.5 * self.shell_diameter / (coeficientea8 * math.pow(gama, 2.125))
        return stiffa8

    def stiffnessa4(self, gama, coeficientea4):
        stiffa4 = self.elasticity_modulus * 0.5 * self.shell_diameter / (coeficientea4 * math.pow(gama, 2.1))
        return stiffa4

    def longitudinal(self, kbl, momentoinercia):
        stifflong = (1 / kbl) * (self.elasticity_modulus * momentoinercia / self.nozzle_diameter) * (math.pi / 180000)
        return stifflong

    def circunferential(self, kbc, momentoinercia):
        stiffcirc = (1 / kbc) * (self.elasticity_modulus * momentoinercia / self.nozzle_diameter) * (math.pi / 180000)
        return stiffcirc

    def axialstiffness1(self, stiffa0, stiffa8, stiffa4, beta):
        axialstiffness = (stiffa0 + (stiffa8 - stiffa0) * (beta - 0) / (0.125 - 0) + (
                    ((stiffa4 - stiffa8) / (0.25 - .125) - (stiffa8 - stiffa0) / (0.125 - 0)) / (0.25 - 0)) * (
                                      beta - 0) * (beta - 0.125))
        return axialstiffness


class CalculadoraEsferica:
    def __init__(self, crown_radius, head_thickness, nozzle_diameter, elasticity_modulus, pad_thickness, pad_diameter):
        self.crown_radius = crown_radius
        self.head_thickness = head_thickness
        self.nozzle_diameter = nozzle_diameter
        self.elasticity_modulus = elasticity_modulus
        self.pad_thickness = pad_thickness
        self.pad_diameter = pad_diameter

    def effectiveradius(self):
        effective_radius = 2 * (math.pow((self.crown_radius * (self.head_thickness + self.pad_thickness)), 0.5))
        if self.pad_diameter / 2 >= effective_radius:
            thickness = self.head_thickness + self.pad_thickness
        else:
            thickness = self.head_thickness
        return thickness

    def headparameter(self, thickness):
        headparameter = 1.82 * (self.nozzle_diameter / 2) / math.sqrt(self.crown_radius * thickness)
        return headparameter

    def alpha_esferico(self, headparameter):

        if headparameter < 0.106947:
            alpha = 0.389163
            return alpha

        elif headparameter >= 4.00121:
            alpha = 0.0338689
            return alpha

        else:
            alpha = 0.00384913608914061 * math.pow(headparameter, 4) - 0.0446635651933667 * math.pow(headparameter,
                                                                                         3) + 0.200057922873542 * math.pow(
                headparameter, 2) - 0.430348521195402 * headparameter + 0.42851937806208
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

    def axialstiffness2(self, thickness, alpha):
        axialstiffness = (self.elasticity_modulus * math.pow(thickness, 2) / self.crown_radius) / alpha
        return axialstiffness

    def bendingstiffness(self, thickness, beta):
        bendingstiff = math.pi / 180 * (self.nozzle_diameter / 2 * self.elasticity_modulus * math.pow(thickness, 2) / math.sqrt(
            self.crown_radius / thickness) / beta / 1000)
        return bendingstiff


print('Escolha o tipo de bocal\n')
Analise = float((input('Digite 1 para análise circunferencial, ou 2 para análise de tampo esférico')))

if Analise == 1:

    Obj = CalculadoraCilindrica(600, 10, 298.5, 9.53, 400, 600, 200000)

    MomentoInercia = Obj.calculo_momento()
    MomentoInercia = round(MomentoInercia, 2)
    print('O momento de inércia é: {:.2f} mm4'.format(MomentoInercia))
    
    Kbl = Obj.fator_longitudinal()
    print('O fator de flexibilidade longitudinal é: {:.3f}'.format(Kbl))
    
    Kbc = Obj.fator_circunferencial()
    print('O fator de flexibilidade circunferencial é: {:.3f}'.format(Kbc))
    
    DistanciaEquiv = Obj.distancia_equivalente()
    print('A distância equivalente é: {:.2f} mm'.format(DistanciaEquiv))

    Alpha = Obj.alpha_cilindrico(DistanciaEquiv)
    print('O fator alpha é: {:.3f}'.format(Alpha))
    
    Beta = Obj.beta_cilindrico()
    print('O fator beta é: {:.3f}'.format(Beta))
    
    Gama = Obj.gama_cilindrico()
    print('O fator gama é: {:.3f}'.format(Gama))
    
    CoeficienteA0 = Obj.calcular_coeficientea0(Alpha)
    CoeficienteA8 = Obj.calcular_coeficientea8(Alpha)
    CoeficienteA4 = Obj.calcular_coeficientea4(Alpha)
    print('O coeficiente A0 é: {:.3f}'.format(CoeficienteA0))
    print('O coeficiente A8 é: {:.3f}'.format(CoeficienteA8))
    print('O coeficiente A4 é: {:.3f}'.format(CoeficienteA4))
    
    StiffnessA0 = Obj.stiffnessa0(Gama, CoeficienteA0)
    StiffnessA8 = Obj.stiffnessa8(Gama, CoeficienteA8)
    StiffnessA4 = Obj.stiffnessa4(Gama, CoeficienteA4)
    
    Longitudinal = Obj.longitudinal(Kbl, MomentoInercia)
    print('A rigidez à flexão longitudinal é: {:.2f} N.m/deg'.format(Longitudinal))
    
    Circunferential = Obj.circunferential(Kbc, MomentoInercia)
    print('A rigidez à flexão circunferencial é: {:.2f} N.m/deg'.format(Circunferential))
    
    AxialStiffness = Obj.axialstiffness1(StiffnessA0, StiffnessA8, StiffnessA4, Beta)
    print('A rigidez axial é: {:.2f} N/mm'.format(AxialStiffness))

if Analise == 2:
    
    Obj = CalculadoraEsferica(3254, 15.88, 609.6, 200000, 25.4, 849.6)

    Thickness = Obj.effectiveradius()
    print('A espessura equivalente: {:.2f} mm'.format(Thickness))

    U = Obj.headparameter(Thickness)
    print('O parâmetro da cabeça é: {:.2f}'.format(U))

    Alpha = Obj.alpha_esferico(U)
    print('O parâmetro Alpha é: {:.6f}'.format(Alpha))

    Beta = Obj.beta_esferico(U)
    print('O parâmetro Beta é: {:.6f}'.format(Beta))

    AxialStiffness = Obj.axialstiffness2(Thickness, Alpha)
    print('A rigidez axial é: {:.2f} N/mm'.format(AxialStiffness))

    BendingStiffness = Obj.bendingstiffness(Thickness, Beta)
    print('A rigidez à flexão circunferencial e longitudinal são: {:.2f} N.mm/deg'.format(BendingStiffness))