# py manage.py shell < flexibilidade/a1flex_vaso_pressao_externa.py

from flexibilidade.models import *


def retorna_a(ldo, dotlista):
    dot = (dotlista.first()).dot
    ldomenor = dotlista.filter(dot=dot).order_by('ldo').first()
    ldomaior = dotlista.filter(dot=dot).order_by('-ldo').first()
    if ldo <= ldomenor.ldo:
        return ldomenor.a
    elif ldo >= ldomaior.ldo:
        return ldomaior.a
    else:
        ldomenor = dotlista.filter(ldo__lt=ldo, dot=dot).order_by('-ldo').first()
        ldomaior = dotlista.filter(ldo__gte=ldo, dot=dot).order_by('ldo').first()
        a = (ldo - ldomenor.ldo) * (ldomaior.a - ldomenor.a) / (ldomaior.ldo - ldomenor.ldo) + ldomenor.a
        return a


def passo_1(l, do, t):
    dot = do/t
    ldo = l/do
    return dot, ldo


def passo_2_3(dot, ldo):
    dotexato = TbVasoPressExterna.objects.filter(dot=dot)
    if len(dotexato) > 0:
        ldoexato = [x for x in dotexato if x.ldo == ldo]
        if len(ldoexato) > 0:
            return (ldoexato[0]).a
        else:
            a = retorna_a(ldo, dotexato)
            return a
    else:
        dotmenor = TbVasoPressExterna.objects.filter(dot__lte=dot).order_by('-dot')
        dotmaior = TbVasoPressExterna.objects.filter(dot__gte=dot).order_by('dot')
        a1 = retorna_a(ldo, dotmenor)
        a2 = retorna_a(ldo, dotmaior)
        a = (dot - (dotmenor.first()).dot) * (a2 - a1) / ((dotmaior.first()).dot - (dotmenor.first()).dot) + a1
        return a


def passo_4_5(a, material, temperatura):
    if material == 'A335 P11':
        k = 'CS2'
    elif material == 'A335 P22':
        k = 'CS2'
    elif material == 'API 5L Gr. B':
        k = 'CS2'
    elif material == 'A106 Gr. B':
        k = 'CS2'
    elif material == 'A53 Gr. B':
        k = 'CS2'
    elif material == 'A312 TP 304':
        k = 'HA1'
    elif material == 'A358 304':
        k = 'HA1'
    elif material == 'A312 TP 316':
        k = 'HA2'
    elif material == 'A358 316':
        k = 'HA2'
    elif material == 'A312 TP 304L':
        k = 'HA3'
    elif material == 'A358 304L':
        k = 'HA3'
    elif material == 'A358 316L':
        k = 'HA4'
    elif material == 'A312 TP 316L':
        k = 'HA4'
    elif material == 'B862 Gr. 2':
        k = 'NFT2'
    tempexato = TbVpe.objects.filter(temp=temperatura, type=k)
    if len(tempexato) > 0:
        aexato = [x for x in tempexato if x.a == a]
        if len(aexato) > 0:
            # print('temp exato a exato')
            return (aexato[0]).b
        else:
            # print('temp exato a diferente')
            b = retorna_b(a, tempexato, elasticidade=200)
            return b
    else:
        # print('temp diferente')
        tempmenor = TbVpe.objects.filter(temp__lte=temperatura, type=k).order_by('-temp')
        tempmaior = TbVpe.objects.filter(temp__gte=temperatura, type=k).order_by('temp')
        b1 = retorna_b(a, tempmenor, elasticidade=200)
        b2 = retorna_b(a, tempmaior, elasticidade=200)
        b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                    - (tempmenor.first()).temp) + b1
        return b


def retorna_b(a, templista, elasticidade):
    tempe = (templista.first()).temp
    amenor = templista.filter(temp=tempe).order_by('a').first()
    amaior = templista.filter(temp=tempe).order_by('-a').first()
    if a < amenor.a:
        # print('a menor que os valores listados')
        b = a * elasticidade / 2
        return b
    elif a >= amaior.a:
        # print('a maior que os valores listados')
        return amaior.b
    else:
        # print('interpolacao pra achar a')
        amenor = templista.filter(a__lte=a, temp=tempe).order_by('-a').first()
        amaior = templista.filter(a__gte=a, temp=tempe).order_by('a').first()
        # print('a menor =', amenor.a, 'b menor =', amenor.b, 'temperatura =', tempe)
        # print('a maior =', amaior.a, 'b menor =', amaior.b, 'temperatura =', tempe)
        b = (a - amenor.a) * (amaior.b - amenor.b) / (amaior.a - amenor.a) + amenor.b
        # print('- b na tabela =', b)
        return b


def passo_6_7_8(b, dot):
    pa = 4*b/(3*dot)
    return pa*1000

def passo_4_5_6(b, dot, temperatura, material):
    tempmenor = xx.objects.filter(temp__lte=temperatura, type=material).order_by('-temp') #mudar query de acesso
    tempmaior = xx.objects.filter(temp__gte=temperatura, type=material).order_by('temp')  #mudar query de acesso
    s1 = (temperatura - tempmenor.temp) * (tempmaior.s - tempmenor.s) / (tempmaior.temp - tempmenor.temp) + tempmenor.s
    s2 = 0.9*(2*b)
    s = min(s1, s2)
    pa1 = (2.167/dot - 0.0833)*b
    pa2 = (2*s/dot)*(1-1/dot)
    pa = min(pa1, pa2)
    return pa*1000


def t_otimo(t, l, do, p, pa):
    n = 0
    while abs(p - pa) > 1:
        n += 1
        if pa < p:
            t = t + 0.1
        else:
            t = t - 0.1
        q = passo_1(l, do, t)
        dot = q[0]
        ldo = q[1]
        if dot < 4:
            a = 1.1 / pow(2, dot)
        else:
            a = passo_2_3(dot, ldo)
        b = passo_4_5(a, material, temperatura)
        if dot >= 10:
            pa = passo_6_7_8(b, dot)
        else:
            pa = passo_4_5_6(b, dot, temperatura, material)
        print(n)
    return t


def l_otimo(t, l, do, p, pa):
    n = 0
    g = 1000
    r = 100
    while abs(p - pa) > 0.5:
        n += 1
        if (p - pa) > 0:
            g -= r
            l = l - g
        else:
            g += r
            l = l + g
        r /= 1.2
        q = passo_1(l, do, t)
        dot = q[0]
        ldo = q[1]
        if dot < 4:
            a = 1.1 / pow(2, dot)
        else:
            a = passo_2_3(dot, ldo)
        b = passo_4_5(a, material, temperatura)
        if dot >= 10:
            pa = passo_6_7_8(b, dot)
        else:
            pa = passo_4_5_6(b, dot, temperatura, material)
        print(n, pa, l, dot, ldo, b, g, r, (p-pa))
    return l

#$#$#$#$#$#$#$#$#$##$#$#$#$#$#$#$#$#$##$#$#$#$#$#$#$#$#$##$#$#$#$#$#$#$#$#$##$#$#$#$#$#$#$#$#$##$#$#$#$#$#$#$#$#$##$#$#$


l = 3000                                          #entrada distancia entre reforcos em mm
do = 1371.6                                           #entrada diametro externo em mm
t = 6.3                                              #entrada espessura em mm
p = 103.42                                          #entrada pressao externa em KPA
material = 'A312 TP 304L'                           #entrada material
temperatura = 150                                   #entrada temperatura em Graus celcius
q = passo_1(l, do, t)
dot = q[0]
ldo = q[1]
print(dot)
print(ldo)
if dot < 4:
    a = 1.1/pow(2, dot)
else:
    a = passo_2_3(dot, ldo)

b = passo_4_5(a, material, temperatura)

if dot >= 10:
    pa = passo_6_7_8(b, dot)
else:
    pa = passo_4_5_6(b, dot, temperatura, material)

if pa >= p:
    print ('A espessura t satisfaz a condicao de pressao externa', pa)
else:
    print('A espessura t nao satisfaz a condicao de pressao externa', pa)

# totimo = t_otimo(t, l, do, p, pa)
# print(totimo)
lotimo = l_otimo(t,l,do,p,pa)
print(lotimo)
# if pa != p:
#     t = t_otimo(t, l, do)
# else:
#     print('a espessura entrada é ótima')

#print(passo_2_3(124.222222, 0.89445438))
#print(passo_4_5(0.0025, '(ASTM) A335 P11//(ASTM) A335 P22', 180))
#print(passo_6_7_8(10.75107, 0.10342, 217.777778))
