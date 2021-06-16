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
    if dot <= 1000:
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
    else:
        a = 'razao Do / t eh muito grande, entrar valores do/t < 1000'
        return a


def passo_4_5(a, material, temperatura, elasticidade):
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
    elif material == 'A240 304L':
        k = 'HA3'
    elif material == 'A358 316L':
        k = 'HA4'
    elif material == 'A312 TP 316L':
        k = 'HA4'
    elif material == 'A240 316L':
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
            b = retorna_b(a, tempexato, elasticidade)
            # print('---- b =', b)
            return b
    else:
        # print('temp diferente')
        tempmenor = TabelaInteira.filter(temp__lte=temperatura, type=k).order_by('-temp')
        tempmaior = TabelaInteira.filter(temp__gte=temperatura, type=k).order_by('temp')
        b1 = retorna_b(a, tempmenor, elasticidade)
        b2 = retorna_b(a, tempmaior, elasticidade)
        b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                    - (tempmenor.first()).temp) + b1
        return b


def retorna_e(material, temperatura):
    if material == 'A335 P11':
        k = 3
    elif material == 'A335 P22':
        k = 3
    elif material == 'API 5L Gr. B':
        k = 2
    elif material == 'A106 Gr. B':
        k = 2
    elif material == 'A53 Gr. B':
        k = 2
    elif material == 'A312 TP 304':
        k = 1
    elif material == 'A358 304':
        k = 1
    elif material == 'A312 TP 316':
        k = 1
    elif material == 'A358 316':
        k = 1
    elif material == 'A312 TP 304L':
        k = 1
    elif material == 'A358 304L':
        k = 1
    elif material == 'A240 304L':
        k = 1
    elif material == 'A358 316L':
        k = 1
    elif material == 'A312 TP 316L':
        k = 1
    elif material == 'A240 316L':
        k = 1
    elif material == 'B862 Gr. 2':
        k = 4
    else:
        print('material nao encontrado')
    matlista = xxx.objects.filter(type=k)
    tempexato = matlista.filter(temp=temperatura).first()
    tempmenor = matlista.filter(temp__lt=temperatura).order_by('temp').first()
    tempmaior = matlista.filter(temp__gt=temperatura).order_by('-temp').first()
    if len(tempexato) > 0:
        e = tempexato.e
        return e
    elif temperatura < tempmenor.temp:
        e = 'Temperatura menor que a tabelada'
        return e
    elif temperatura > tempmaior.temp:
        e = 'Temperatura maior que a tabelada'
        return e
    else:
        print('interpolacao pra achar e')
        e = (temperatura - tempmenor.temp) * (tempmaior.e - tempmenor.e) / (tempmaior.temp - tempmenor.temp) \
            + tempmenor.e
        return e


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
    pa = pa * (1-3.5/100)
    return pa*1000


def passo_4_5_6(b, dot, temperatura, material):
    tempexato = TbVpeS.objects.filter(temp=temperatura, material=material)
    if len(tempexato) > 0:
        s1 = tempexato.first().s
        # print('temperatura exata, s =',s1)
    else:
        tempmenor = TbVpeS.objects.filter(temp__lte=temperatura, material=material).order_by('-temp').first()
        tempmaior = TbVpeS.objects.filter(temp__gte=temperatura, material=material).order_by('temp').first()
        print(tempmenor.temp)
        print(tempmaior.temp)
        s1 = (temperatura - tempmenor.temp) * (tempmaior.s - tempmenor.s) / (tempmaior.temp - tempmenor.temp) \
             + tempmenor.s
        # print('temperatura diferente, s =', s1)
    s2 = 0.9*(2*b)
    s = min(s1, s2)
    pa1 = (2.167/dot - 0.0833)*b
    pa2 = (2*s/dot)*(1-1/dot)
    pa = min(pa1, pa2)
    pa = pa * (1-3.5/100)
    return pa*1000


def t_otimo():
    e = 0.0001            #precisao
    i = 0
    if pa - p < 0:
        a = t           #inicio do intervalo
        b = 5*t
    else:
        a = 0
        b = t
    if b - a < e:
        x = (a + b)/2
        print("1 l = ", x)
    else:
        while True:
            i += 1
            x = (a + b)/2
            pat = rodar_programa(l, do, x, material, temperatura)
            # print('pa = ', pat, 't igual =', x, 'a =', a, 'b =', b)
            if abs(pat - p) < e:
                print('2 t =', x, 'iteracoes = ', i)
                break
            elif pat - p < 0:
                a = x
            elif pat - p > 0:
                b = x
            if (b - a) < e:
                x = (a + b)/2
                print('diferenca entre intervalo menor que o erro, t =', x, 'iteracoes =', i)
                break
    return x


def l_otimo():
    e = 0.0001            #precisao
    i = 0
    if pa - p < 0:
        a = 0           #inicio do intervalo
        b = l
    else:
        a = l
        b = 1000*l
    if b - a < e:
        x = (a + b)/2
        print("1 l = ", x)
    else:
        while True:
            i += 1
            x = (a + b)/2
            pal = rodar_programa(x, do, t, material, temperatura)
            # print('pa = ', pal, 'l igual =', x, 'a =', a, 'b =', b)
            if abs(pal - p) < e:
                print('2 l =', x, 'iteracoes = ', i)
                break
            elif pal - p > 0:
                a = x
            elif pal - p < 0:
                b = x
            if (b - a) < e:
                x = 'nao converge'
                print('l =', x, 'iteracoes =', i)
                break
    return x


def rodar_programa(l, do, t, material, temperatura, elasticidade=200):
    dot, ldo = passo_1(l, do, t)
    if dot < 4:
        a = 1.1 / pow(2, dot)
    else:
        a = passo_2_3(dot, ldo)
    b = passo_4_5(a, material, temperatura, elasticidade)
    if dot >= 10:
        pa = passo_6_7_8(b, dot)
    else:
        pa = passo_4_5_6(b, dot, temperatura, material)
    return pa

#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$


l = 100000                                          #entrada distancia entre reforcos em mm
do = 813                                           #entrada diametro externo em mm
t = 7.9                                            #entrada espessura em mm
material = 'A240 316L'                              #entrada material
temperatura = 204                                   #entrada temperatura em Graus celcius
elasticidade = 200
p = 103.42                                          #entrada pressao externa em KPA
TabelaInteira = TbVpe.objects.all()
pa = rodar_programa(l, do, t, material, temperatura)

if pa >= p:
    print('\nA espessura t satisfaz as condicoes de pressao externa, para o valor de l entrado')
else:
    print('\nA espessura t nao satisfaz as condicoes de pressao externa, para o valor de l entrado')

totimo = t_otimo()
lotimo = l_otimo()
print('\n=================================================='
      '\nSummary of External Pressure Results:'
      '\npa     =', pa,
      '\np      =', p,
      '\ntotimo =', totimo,
      '\nt      =', t,
      '\nlotimo =', lotimo,
      '\nl      =', l,
      '\n==================================================')


########################################################################################################################

# l = 100000                                          #entrada distancia entre reforcos em mm
# do = 711                                           #entrada diametro externo em mm
# t = 7.9                                            #entrada espessura em mm
# p = 103.42                                          #entrada pressao externa em KPA
# material = 'A358 304L'                              #entrada material
# temperatura = 204                                   #entrada temperatura em Graus celcius
# TabelaInteira = TbVpe.objects.all()
#
# print('\ndo/t =', do/t, '\tl/do =', l/do)
# pa = rodar_programa(l, do, t, material, temperatura)
