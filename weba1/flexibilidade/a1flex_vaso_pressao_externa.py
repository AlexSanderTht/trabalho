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
        ldomenor = dotlista.filter(ldo__lte=ldo, dot=dot).order_by('-ldo').first()
        ldomaior = dotlista.filter(ldo__gte=ldo, dot=dot).order_by('ldo').first()
        a = (ldo - ldomenor.ldo) * (ldomaior.a - ldomenor.a) / (ldomaior.ldo - ldomenor.ldo) + ldomenor.a
        return a


def passo_2_3(dot, ldo):
    dotexato = TbVasoPressExterna.objects.filter(dot=dot)
    if len(dotexato) > 0:
        ldoexato = [x for x in dotexato if x.ldo == ldo]
        if len(ldoexato) > 0:
            print('MAIOR QUE 0')
            return (ldoexato[0]).a
        else:
            print('MENOR QUE 0')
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
    if material == 'ASTM A335 P11':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura)
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                return (aexato[0]).b
            else:
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            print('2')
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp')
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    else:
        print('outro material')

def retorna_b(a, templista, elasticidade):
    tempe = (templista.first()).temp
    amenor = templista.filter(temp=tempe).order_by('temp').first()
    amaior = templista.filter(temp=tempe).order_by('-temp').first()
    if a < amenor.a:
        b = a * elasticidade / 2
        return b
    elif a >= amaior.a:
        return amaior.b
    else:
        amenor = templista.filter(a__lte=a, temp=tempe).order_by('-a').first()
        amaior = templista.filter(a__gte=a, temp=tempe).order_by('a').first()
        b = (a - amenor.a) * (amaior.b - amenor.b) / (amaior.a - amenor.a) + amenor.a
        return b

def passo_6_7_8(b, p, dot):
    pa = 4*b/(3*dot)
    if pa >= p:
        print ('A espessura t satisfaz a condição de pressão externa')
    else:
        print('A espessura t não satisfaz a condição de pressão externa')
    return pa


#print(passo_2_3(4, 51))
print(passo_4_5(0.05, 'ASTM A335 P11', 150))
