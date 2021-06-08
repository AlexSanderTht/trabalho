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

def passo_1(l, do, t):
    dot = do/t
    ldo = l/do
    if dot < 4:
        a = 1.1/(pow(dot, 2))
    return dot, ldo, a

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
    if material == '(ASTM) A335 P11//(ASTM) A335 P22':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura)
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                print('temp exato a exato')
                return (aexato[0]).b
            else:
                print('temp exato a diferente')
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            print('temp diferente')
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp')
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    elif material == '(API) 5L Gr. B//(ASTM) A106 Gr. B//(ASTM) A53 Gr. B':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura) ##mudar tabela CS-6
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                return (aexato[0]).b
            else:
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp') ##mudar tabela CS-6
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')  ##mudar tabela CS-6
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    elif material == '(ASTM) A312 TP 304//(ASTM) A358 304':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura) ##mudar tabela HA-1
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                return (aexato[0]).b
            else:
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp') ##mudar tabela HA-1
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')  ##mudar tabela HA-1
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    elif material == '(ASTM) A312 TP 316// (ASTM) A358 316':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura) ##mudar tabela HA-2
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                return (aexato[0]).b
            else:
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp') ##mudar tabela  HA-2
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')  ##mudar tabela  HA-2
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    elif material == '(ASTM) A312 TP 304L//(ASTM) A358 304L':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura) ##mudar tabela HA-3
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                return (aexato[0]).b
            else:
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp') ##mudar tabela HA-3
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')  ##mudar tabela HA-3
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    elif material == '(ASTM) A312 TP 316L//(ASTM) A358 316L':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura) ##mudar tabela HA-4
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                return (aexato[0]).b
            else:
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp') ##mudar tabela HA-4
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')  ##mudar tabela HA-4
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    elif material == '(ASTM) B862 Gr. 2':
        tempexato = TbVpeCs1.objects.filter(temp=temperatura) ##mudar tabela NFT-2
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                return (aexato[0]).b
            else:
                b = retorna_b(a, tempexato, elasticidade=200)
                return b
        else:
            tempmenor = TbVpeCs1.objects.filter(temp__lte=temperatura).order_by('-temp') ##mudar tabela NFT-2
            tempmaior = TbVpeCs1.objects.filter(temp__gte=temperatura).order_by('temp')  ##mudar tabela NFT-2
            b1 = retorna_b(a, tempmenor, elasticidade=200)
            b2 = retorna_b(a, tempmaior, elasticidade=200)
            b = (temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp
                                                                        - (tempmenor.first()).temp) + b1
            return b
    else:
        print('o material escolhido não consta no banco de dados')




def retorna_b(a, templista, elasticidade):
    tempe = (templista.first()).temp
    amenor = templista.filter(temp=tempe).order_by('a').first()
    amaior = templista.filter(temp=tempe).order_by('-a').first()
    if a < amenor.a:
        b = a * elasticidade / 2
        return b
    elif a >= amaior.a:
        return amaior.b
    else:
        amenor = templista.filter(a__lte=a, temp=tempe).order_by('-a').first()
        amaior = templista.filter(a__gte=a, temp=tempe).order_by('a').first()
        b = (a - amenor.a) * (amaior.b - amenor.b) / (amaior.a - amenor.a) + amenor.b
        return b

def passo_6_7_8(b, p, dot):
    pa = 4*b/(3*dot)
    if pa >= p:
        print ('A espessura t satisfaz a condição de pressão externa')
    else:
        print('A espessura t não satisfaz a condição de pressão externa')
    return pa*1000


#print(passo_2_3(124.222222, 0.89445438))
print(passo_4_5(0.0000134, '(ASTM) A335 P11//(ASTM) A335 P22', 160))
#print(passo_6_7_8(10.75107, 0.10342, 217.777778))
