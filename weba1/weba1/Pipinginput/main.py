
import math

class CoeficientesA:
    def __init__(self, alpha):
        self.A0 = 0.591545078366948 + 0.0814007128862499 * alpha + 0.000107130341847395 * math.pow(alpha, 2) - 0.0000153232979849677 * math.pow(alpha, 3)
        self.A8 = 0.360289729950409 + 0.18188036075297 * alpha - 0.00270106048725349 * math.pow(alpha, 2) + 0.0000269713439891017 * math.pow(alpha, 3)
        self.A4 = 0.225792715291959 + 0.171387322892699 * alpha - 0.00293871584350036 * math.pow(alpha, 2) + 0.000026692136599199 * math.pow(alpha, 3)
    pass


def calculo_momento(nozzlethickness, nozzlediameter):
    momentodeinercia = (math.pi/4)*((math.pow(nozzlediameter / 2, 4)) - math.pow(nozzlediameter / 2 - nozzlethickness, 4))
    return momentodeinercia


def fator_longitudinal(shelldiameter, shellthickness, nozzlediameter, nozzlethickness):
    kbl = 0.2 * (shelldiameter / shellthickness) * math.sqrt(shellthickness / nozzlethickness * nozzlediameter / shelldiameter) * (nozzlethickness / shellthickness)
    return kbl


def fator_circunferencial(shelldiameter, shellthickness, nozzlediameter, nozzlethickness):
    kbc = 0.1 * math.pow(shelldiameter / shellthickness, 1.5) * math.sqrt(shellthickness / nozzlethickness * (nozzlediameter / shelldiameter)) * (nozzlethickness / shellthickness)
    return kbc


def distancia_equivalente(menordistancia, disthead, distopp):
    distanciaequiv = 4 * menordistancia * (disthead + distopp - menordistancia) / (disthead + distopp)
    return distanciaequiv


def alpha_cilindrico(distanciaequiv, shelldiameter):
    alpha = 2*distanciaequiv/shelldiameter
    return alpha


def beta_cilindrico(nozzlediameter, shelldiameter):
    beta = nozzlediameter/shelldiameter
    return beta


def gama_cilindrico(shelldiameter, shellthickness):
    gama = (shelldiameter/2)/shellthickness
    return gama


def stiffnessa0(elasticitymodulus, shelldiameter, gama, coeficientea0):
    stiff = elasticitymodulus * 0.5 * shelldiameter / (coeficientea0 * math.pow(gama, 2.22))
    return stiff


def stiffnessa8(elasticitymodulus, shelldiameter, gama, coeficientea8):
    stiff = elasticitymodulus * 0.5 * shelldiameter / (coeficientea8 * math.pow(gama, 2.125))
    return stiff


def stiffnessa4(elasticitymodulus, shelldiameter, gama, coeficientea4):
    stiff = elasticitymodulus * 0.5 * shelldiameter / (coeficientea4 * math.pow(gama, 2.1))
    return stiff


def longitudinal(kbl, elasticitymodulus, momentoinercia, nozzlediameter):
    stifflong = (1/kbl) * (elasticitymodulus * momentoinercia / nozzlediameter) * (math.pi / 180000)
    return stifflong


def circunferential(kbc, elasticitymodulus, momentoinercia, nozzlediameter):
    stiffcirc = (1/kbc)*(elasticitymodulus*momentoinercia/nozzlediameter)*(math.pi/180000)
    return stiffcirc


def axialstiffness1(stiffa0, stiffa8, stiffa4, beta):
    axialstiffness = (stiffa0+(stiffa8-stiffa0)*(beta-0)/(0.125-0)+(((stiffa4-stiffa8)/(0.25-.125)-(stiffa8-stiffa0)/(0.125-0))/(0.25-0))*(beta-0)*(beta-0.125))
    return axialstiffness


def headparameter(nozzlediameter, crownradius, thickness):
    headparameter = 1.82 * (nozzlediameter/2) / math.sqrt(crownradius*thickness)
    return headparameter


def effectiveradius (crownradius, headthickness, padthickness):
    effectiveradius = 2 * (math.pow((crownradius*(headthickness+padthickness)), 0.5))
    return effectiveradius


def alpha_esferico(u):
    if u < 0.106947:
        alpha = 0.389163
        return alpha

    elif u >= 4.00121:
        alpha = 0.0338689
        return alpha

    else:
        alpha = 0.00384913608914061 * math.pow(u, 4) - 0.0446635651933667 * math.pow(u, 3) + 0.200057922873542 * math.pow(u, 2) - 0.430348521195402 * u + 0.42851937806208
        return alpha


def beta_esferico(u):
    if u < 0.11942:
        beta = 0.112418
        return beta

    elif u >= 4.00121:
        beta = 0.0232971
        return beta

    else:
        beta = - 0.00410393572669498 * math.pow(u, 6) + 0.057208860327612 * math.pow(u, 5) - 0.316185555758608 * math.pow(u, 4) + 0.879149998421523 * math.pow(u, 3) - 1.26418943831371 * math.pow(u, 2) + 0.777271363169362 * u + 0.0466054699424744
        return beta


def axialstiffness2(elasticitymodulus, thickness, crownradius, alpha):
    axialstiffness = (elasticitymodulus * math.pow(thickness, 2)/crownradius)/alpha
    return axialstiffness


def bendingstiffness(nozzlediameter, elasticitymodulus, thickness, crownradius, beta):
    bendingstiff = math.pi/180 * (nozzlediameter/2*elasticitymodulus*math.pow(thickness, 2)/math.sqrt(crownradius/thickness)/beta/1000)
    return bendingstiff


print('Escolha o tipo de bocal\n')
Analise = float((input('Digite 1 para análise circunferencial, ou 2 para análise de tampo esférico')))

if Analise == 1:
    ShellDiameter = float((input('Diâmetro da casca do equipamento')))
    ShellThickness = float(input('Espessura da casca do equipamento'))
    NozzleDiameter = float(input('Diâmetro do Bocal'))
    NozzleThickness = float(input('Espessura do Bocal'))
    DistHead = float(input('Distância até o reforço'))
    DistOpp = float(input('Distância até o reforço oposto'))
    ElasticityModulus = float(input('Módulo de Elasticidade'))

    MomentoInercia = calculo_momento(NozzleThickness, NozzleDiameter)
    MomentoInercia = round(MomentoInercia, 2)
    print('O momento de inércia é: {:.2f} mm4'.format(MomentoInercia))

    Kbl = fator_longitudinal(ShellDiameter, ShellThickness, NozzleDiameter, NozzleThickness)
    print('O fator de flexibilidade longitudinal é: {:.3f}'.format(Kbl))

    Kbc = fator_circunferencial(ShellDiameter, ShellThickness, NozzleDiameter, NozzleThickness)
    print('O fator de flexibilidade circunferencial é: {:.3f}'.format(Kbc))

    MenorDistancia = min(DistHead, DistOpp)
    print('A menor distância até um reforço é: {:.2f} mm'.format(MenorDistancia))

    DistanciaEquiv = distancia_equivalente(MenorDistancia, DistHead, DistOpp)
    print('A distância equivalente é: {:.2f} mm'.format(DistanciaEquiv))

    Alpha = alpha_cilindrico(DistanciaEquiv, ShellDiameter)
    print('O fator alpha é: {:.3f}'.format(Alpha))

    Beta = beta_cilindrico(NozzleDiameter, ShellDiameter)
    print('O fator beta é: {:.3f}'.format(Beta))

    Gama = gama_cilindrico(ShellDiameter, ShellThickness)
    print('O fator gama é: {:.3f}'.format(Gama))

    Coeficientes = CoeficientesA(Alpha)
    print('O coeficiente A0 é: {:.3f}'.format(Coeficientes.A0))
    print('O coeficiente A8 é: {:.3f}'.format(Coeficientes.A8))
    print('O coeficiente A4 é: {:.3f}'.format(Coeficientes.A4))

    StiffnessA0 = stiffnessa0(ElasticityModulus, ShellDiameter, Gama, Coeficientes.A0)

    StiffnessA8 = stiffnessa8(ElasticityModulus, ShellDiameter, Gama, Coeficientes.A8)

    StiffnessA4 = stiffnessa4(ElasticityModulus, ShellDiameter, Gama, Coeficientes.A4)

    Longitudinal = longitudinal(Kbl, ElasticityModulus, MomentoInercia, NozzleDiameter)
    print('A rigidez à flexão longitudinal é: {:.2f} N.m/deg'.format(Longitudinal))

    Circunferential = circunferential(Kbc, ElasticityModulus, MomentoInercia, NozzleDiameter)
    print('A rigidez à flexão circunferencial é: {:.2f} N.m/deg'.format(Circunferential))

    AxialStiffness = axialstiffness1(StiffnessA0, StiffnessA8, StiffnessA4, Beta)
    print('A rigidez axial é: {:.2f} N/mm'.format(AxialStiffness))

if Analise == 2:
    CrownRadius = float(input('Raio do tampo esférico'))
    HeadThickness = float(input('Espessura do tampo esférico'))
    NozzleDiameter = float(input('Diâmetro do Bocal'))
    ElasticityModulus = float(input('Módulo de Elasticidade'))
    PadThickness = float(input('Espessura do Pad'))
    PadDiameter = float(input('Diâmetro do Pad'))
    EffectivePadRadius = effectiveradius(CrownRadius, HeadThickness, PadThickness)
    print('O raio efetivo do pad é: {:.0f} mm'.format(EffectivePadRadius))

    if PadDiameter/2 >= EffectivePadRadius:
        Thickness = HeadThickness + PadThickness
    else:
        Thickness = HeadThickness

    print('A espessura equivalente: {:.2f} mm'.format(Thickness))

    U = headparameter(NozzleDiameter, CrownRadius, Thickness)
    print('O parâmetro da cabeça é: {:.2f}'.format(U))

    Alpha = alpha_esferico(U)
    print('O parâmetro Alpha é: {:.6f}'.format(Alpha))

    Beta = beta_esferico(U)
    print('O parâmetro Beta é: {:.6f}'.format(Beta))

    AxialStiffness = axialstiffness2(ElasticityModulus, Thickness, CrownRadius, Alpha)
    print('A rigidez axial é: {:.2f} N/mm'.format(AxialStiffness))

    BendingStiffness = bendingstiffness(NozzleDiameter, ElasticityModulus, Thickness, CrownRadius, Beta)
    print('A rigidez à flexão circunferencial e longitudinal são: {:.2f} N.mm/deg'.format(BendingStiffness))