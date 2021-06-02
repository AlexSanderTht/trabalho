# py manage.py shell < flexibilidade/a1flex_vaso_pressao_externa.py

from flexibilidade.models import *


def passo_2_3(dot, ldo):
    dotexato = TbVasoPressExterna.objects.filter(dot=dot)
    if len(dotexato) > 0:
        ldoexato = dotexato.filter(ldo=ldo)
        if len(ldoexato) > 0:
            return (ldoexato.first()).a
        else:
            a = retorna_a(ldo, dotexato)
            return a
    else:
        dotmenor = TbVasoPressExterna.objects.filter(dot__lte=dot).order_by('-dot')
        dotmaior = TbVasoPressExterna.objects.filter(dot__gte=dot).order_by('dot')
        a1 = retorna_a(ldo, dotmenor)
        a2 = retorna_a(ldo, dotmaior)
        print(a1)
        print(a2)
        a = (dot - (dotmenor.first()).dot) * (a2 - a1) / ((dotmaior.first()).dot - (dotmenor.first()).dot) + a1
        return a


def retorna_a(ldo, dotlista):
    dotmenor = (dotlista.first()).dot
    ldomenor = dotlista.filter(dot=dotmenor).order_by('ldo').first()
    ldomaior = dotlista.filter(dot=dotmenor).order_by('-ldo').first()
    #print(ldomenor.ldo)
    #print(ldomaior.ldo)
    if ldo <= ldomenor.ldo:
        return ldomenor.a
    elif ldo >= ldomaior.ldo:
        return ldomaior.a
    else:
        ldomenor = dotlista.filter(ldo__lte=ldo,dot=dotmenor).order_by('-ldo').first()
        ldomaior = dotlista.filter(ldo__gte=ldo,dot=dotmenor).order_by('ldo').first()
        #print(ldomenor.ldo)
        #print(ldomaior.ldo)
        a = (ldo - ldomenor.ldo) * (ldomaior.a - ldomenor.a) / (ldomaior.ldo - ldomenor.ldo) + ldomenor.a
        return a

print(passo_2_3(217.7777778, 3.644314869))
