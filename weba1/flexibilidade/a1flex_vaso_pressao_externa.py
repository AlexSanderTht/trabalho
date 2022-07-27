
# py manage.py shell < flexibilidade/a1flex_vaso_pressao_externa.py
# celery -A weba1 worker -l info --concurrency 4 -P threads
import math

from flexibilidade.models import *


class PressaoExterna:
    def __init__(self, do, t, material, temperatura, l, p):
        self.do = do                                        #diametro externo
        self.t = t                                          #espessura da parede
        self.material = material                            #material do vaso de pressao
        self.temperatura = temperatura                      #temperatura
        self.l = l                                          #diametro entre os reforços
        self.p = p                                          #diferença entre pressão externa e pressão interna
        self.pa = 0
        self.totimo = 0
        self.lotimo = 0
        self.aviso = ''
        self.a = 0
        self.b = 0
        self.tabela = 0
        self.rodar_programa()


    def retorna_a(self, ldo, dotlista):
        dot = (dotlista.first()).dot
        ldomenor = dotlista.filter(dot=dot).order_by('ldo').first()
        ldomaior = dotlista.filter(dot=dot).order_by('-ldo').first()
        if ldo <= ldomenor.ldo:
            return ldomenor.a
        elif ldo >= ldomaior.ldo:
            return ldomaior.a
        else:
            # Faz a interpolação
            ldomenor = dotlista.filter(ldo__lt=ldo, dot=dot).order_by('-ldo').first()
            ldomaior = dotlista.filter(ldo__gte=ldo, dot=dot).order_by('ldo').first()
            loga = (math.log(ldo, 10) - math.log(ldomenor.ldo, 10)) * (math.log(ldomaior.a, 10) - math.log(ldomenor.a, 10)) / (math.log(ldomaior.ldo, 10) - math.log(ldomenor.ldo, 10)) + math.log(ldomenor.a, 10)
            a = pow(10, loga)
            # print(a)
            return a


    def passo_1(self):
        dot = self.do/self.t
        ldo = self.l/self.do
        # print(dot)
        return dot, ldo


    def passo_2_3(self, dot, ldo):
        if dot <= 1000:
            dotexato = TbVasoPressExterna.objects.filter(dot=dot)
            if len(dotexato) > 0:
                ldoexato = [x for x in dotexato if x.ldo == ldo]
                if len(ldoexato) > 0:
                    return (ldoexato[0]).a
                else:
                    a = self.retorna_a(ldo, dotexato)
                    return a
            else:
                dotmenor = TbVasoPressExterna.objects.filter(dot__lte=dot).order_by('-dot')
                dotmaior = TbVasoPressExterna.objects.filter(dot__gte=dot).order_by('dot')
                a1 = self.retorna_a(ldo, dotmenor)
                a2 = self.retorna_a(ldo, dotmaior)
                a = (dot - (dotmenor.first()).dot) * (a2 - a1) / ((dotmaior.first()).dot - (dotmenor.first()).dot) + a1
                # print('a interpolado', a)
                return a
        else:
            a = 'razao Do / t eh muito grande, entrar valores do/t < 1000'
            # print(a)


    def passo_4_5(self, a):
        if self.material == 'A335 P11':
            k = 'CS2'
        elif self.material == 'A335 P22':
            k = 'CS2'
        elif self.material == 'API 5L Gr. B':
            k = 'CS2'
        elif self.material == 'A106 Gr. B':
            k = 'CS2'
        elif self.material == 'A53 Gr. B':
            k = 'CS2'
        elif self.material == 'A312 TP 304':
            k = 'HA1'
        elif self.material == 'A358 304':
            k = 'HA1'
        elif self.material == 'A312 TP 316':
            k = 'HA2'
        elif self.material == 'A358 316':
            k = 'HA2'
        elif self.material == 'A312 TP 304L':
            k = 'HA3'
        elif self.material == 'A358 304L':
            k = 'HA3'
        elif self.material == 'A240 304L':
            k = 'HA3'
        elif self.material == 'A358 316L':
            k = 'HA4'
        elif self.material == 'A312 TP 316L':
            k = 'HA4'
        elif self.material == 'A240 316L':
            k = 'HA4'
        elif self.material == 'B862 Gr. 2':
            k = 'NFT2'
        elif self.material == 'A790 S32205':
            k = 'HA5'
        elif self.material == 'A790 S32750':
            k = 'HA5'
        TabelaInteira = TbVpe.objects.all()
        tempexato = TbVpe.objects.filter(temp=self.temperatura, mtype=k)
        if len(tempexato) > 0:
            aexato = [x for x in tempexato if x.a == a]
            if len(aexato) > 0:
                # print('temp exato a exato')
                return (aexato[0]).b, k
            else:
                # print('temp exato a diferente')
                b = self.retorna_b(a, tempexato)
                # print('---- b =', b)
                return b, k
        else:
            menortempmaterial = TabelaInteira.filter(mtype=k).order_by('temp').first()  # Recebe a menor temperatura para a tabela k do material escolhido
            if self.temperatura <= menortempmaterial.temp:
                # Condição na qual a temperatura de entrada é menor do que a menor temperatura do gráfico do material ou menor do que a menor temperatura tabulada. Neste caso usa-se o valor de B da menor temperatura tabulada, e A correspondente.
                dadostemp = TbVpe.objects.filter(temp=menortempmaterial.temp, mtype=k) # Busca os dados referentes à menor temperatura
                b = self.retorna_b(a, dadostemp)
                return b, k
            # print('temp diferente')
            tempmenor = TabelaInteira.filter(temp__lte=self.temperatura, mtype=k).order_by('-temp')
            tempmaior = TabelaInteira.filter(temp__gte=self.temperatura, mtype=k).order_by('temp')
            b1 = self.retorna_b(a, tempmenor)
            b2 = self.retorna_b(a, tempmaior)
            b = (self.temperatura - (tempmenor.first()).temp) * (b2 - b1) / ((tempmaior.first()).temp -
                                                                             (tempmenor.first()).temp) + b1
            # print ('b interpolado', b)
            return b, k


    def retorna_e(self):
        if self.material == 'A335 P11':
            k = 3
        elif self.material == 'A335 P22':
            k = 3
        elif self.material == 'API 5L Gr. B':
            k = 2
        elif self.material == 'A106 Gr. B':
            k = 2
        elif self.material == 'A53 Gr. B':
            k = 2
        elif self.material == 'A312 TP 304':
            k = 1
        elif self.material == 'A358 304':
            k = 1
        elif self.material == 'A312 TP 316':
            k = 1
        elif self.material == 'A358 316':
            k = 1
        elif self.material == 'A312 TP 304L':
            k = 1
        elif self.material == 'A358 304L':
            k = 1
        elif self.material == 'A240 304L':
            k = 1
        elif self.material == 'A358 316L':
            k = 1
        elif self.material == 'A312 TP 316L':
            k = 1
        elif self.material == 'A240 316L':
            k = 1
        elif self.material == 'B862 Gr. 2':
            k = 4
        elif self.material == 'A790 S32205':
            k = 5
        elif self.material == 'A790 S32750':
            k = 5
        else:
            #print('material nao encontrado')
            pass
        matlista = TbVpeE.objects.filter(mtype=k)
        tempexato = matlista.filter(temp=self.temperatura)
        tempmenor = matlista.filter(temp__lte=self.temperatura).order_by('temp')
        # print('tempmenor', tempmenor.temp)
        tempmaior = matlista.filter(temp__gte=self.temperatura).order_by('-temp')
        # print('tempmaior', tempmaior.temp)
        if len(tempexato) > 0:
            #print('Temperatura exata')
            e = (tempexato[0]).e
            return e
        elif len(tempmenor) == 0:
            # e = 'Temperatura menor que a tabelada'
            return e
        elif len(tempmaior) == 0:
            # e = 'Temperatura maior que a tabelada'
            return e
        else:
            #print('interpolacao pra achar e')
            tempmaior = matlista.filter(temp__gte=self.temperatura).order_by('temp').first()
            tempmenor = matlista.filter(temp__lte=self.temperatura).order_by('-temp').first()
            #print('tempmenor =', tempmenor.temp, '; E =', tempmenor.e)
            #print('tempmaior =', tempmaior.temp, '; E =', tempmaior.e)
            e = (self.temperatura - tempmenor.temp)/(tempmaior.temp - tempmenor.temp)*(tempmaior.e - tempmenor.e) \
                + tempmenor.e
            return e


    def retorna_b(self, a, templista):
        tempe = (templista.first()).temp
        amenor = templista.filter(temp=tempe).order_by('a').first()
        amaior = templista.filter(temp=tempe).order_by('-a').first()
        if a < amenor.a:
            #print('a menor que os valores listados')
            elasticidade = self.retorna_e()
            # Elasticidade está em GPa, tem que converter para MPa (multiplicar por 1000)
            #print('elasticidade =', elasticidade)
            b = a * elasticidade * 1000 / 2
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


    def passo_6_7_8(self, b, dot):
        pa = 4*b/(3*dot)
        pa = pa * (1-3.5/100) #erro de 3,5% para deixar o resultado mais conservativo
        return pa*1000 # converte para KPa


    def passo_4_5_6(self, b, dot):
        tempexato = TbVpeS.objects.filter(temp=self.temperatura, material=self.material)
        if len(tempexato) > 0:
            s1 = tempexato.first().s
            # print('temperatura exata, s =',s1)
        else:
            tempmenor = TbVpeS.objects.filter(temp__lte=self.temperatura, material=self.material).order_by('-temp').first()
            tempmaior = TbVpeS.objects.filter(temp__gte=self.temperatura, material=self.material).order_by('temp').first()
            # print(tempmenor)
            # print(tempmaior)
            s1 = (self.temperatura - tempmenor.temp) * (tempmaior.s - tempmenor.s) / (tempmaior.temp - tempmenor.temp) \
                 + tempmenor.s
            # print('temperatura diferente, s =', s1)
        s2 = 0.9*(2*b)
        s = min(s1, s2)
        pa1 = (2.167/dot - 0.0833)*b
        pa2 = (2*s/dot)*(1-1/dot)
        pa = min(pa1, pa2)
        pa = pa * (1-3.5/100)
        pa *= 1000
        return pa


    def t_otimo(self, pa):
        e = 0.0001            #precisao
        i = 0
        k = self.t
        if pa - self.p < 0:
            a = self.t           #inicio do intervalo
            b = 5*self.t
        else:
            a = 0
            b = self.t
        if b - a < e:
            x = (a + b)/2
            #print("1 l = ", x)
        else:
            while True:
                i += 1
                x = (a + b)/2
                self.t = x
                if self.do/self.t <= 1000:
                    pat, a_temporario, b_temporario, tabela = self.rodar_primeira_vez()
                    # print('pa = ', pat, 't igual =', x, 'a =', a, 'b =', b)
                    if abs(pat - self.p) < e:
                        # print('2 t =', x, 'iteracoes = ', i)
                        break
                    elif pat - self.p < 0:
                        a = x
                    elif pat - self.p > 0:
                        b = x
                    if (b - a) < e:
                        x = (a + b)/2
                        # print('diferenca entre intervalo menor que o erro, t =', x, 'iteracoes =', i)
                        break
                else:
                    x = 'Não Converge'
                    break
        self.t = k
        return x


    def l_otimo(self, pa):
        e = 0.00001               #precisao
        i = 0
        k = self.l
        if pa - self.p < 0:
            a = 0                #inicio do intervalo
            b = self.l
        else:
            a = self.l
            b = 1000*self.l
        if b - a < e:
            x = (a + b)/2
            #print("1 l = ", x)
        else:
            while True:
                i += 1
                x = (a + b)/2
                self.l = x
                pal, a_temporario, b_temporario, tabela = self.rodar_primeira_vez()
                # print('pa = ', pal, 'l igual =', x, 'a =', a, 'b =', b)
                if abs(pal - self.p) < e:
                    # print('2 l =', x, 'iteracoes = ', i)
                    break
                elif pal - self.p > 0:
                    a = x
                elif pal - self.p < 0:
                    b = x
                if (b - a) < e:
                    x = 'Não Converge'
                    # print('l =', x, 'iteracoes =', i)
                    break
        self.l = k
        return x


    def rodar_primeira_vez(self):
        dot, ldo = self.passo_1()
        if dot < 4:
            a = 1.1 / pow(2, dot)
            # print('Do/t < 4')
        else:
            a = self.passo_2_3(dot, ldo)
        b, tabela = self.passo_4_5(a)
        if dot >= 10:
            pa = self.passo_6_7_8(b, dot)
        else:
            pa = self.passo_4_5_6(b, dot)
        return pa, a, b, tabela


    def rodar_programa(self):
        pa, a, b, tabela = self.rodar_primeira_vez()
        #print('pa =', pa, 'p =', self.p)
        if pa >= self.p:
            self.aviso = 'A espessura t satisfaz as condicões de pressão externa, para o valor de l entrado'
        else:
            self.aviso = 'A espessura t nao satisfaz as condicões de pressão externa, para o valor de l entrado'
        # print(self.aviso)
        # print(pa)
        self.totimo = self.t_otimo(pa)
        self.lotimo = self.l_otimo(pa)
        self.pa = round(pa, 2)
        self.a = a
        self.b = b
        self.tabela = tabela
        # self.totimo = round(self.totimo, 3)
        if type(self.totimo) == float:
            self.totimo = round(self.totimo, 3)
        if type(self.lotimo) == float:
            self.lotimo = round(self.lotimo, 2)
        # print('\n=================================================='
        #       '\nSummary of External Pressure Results:'
        #       '\npa     =', self.pa,
        #       '\np      =', self.p,
        #       '\ntotimo =', self.totimo,
        #       '\nt      =', self.t,
        #       '\nlotimo =', self.lotimo,
        #       '\nl      =', self.l,
        #       '\na      =', self.a,
        #       '\nb      =', self.b,
        #       '\nk      =', self.tabela,
        #       '\n==================================================')

#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$



#a =PressaoExterna.retorna_a(ldo, dotlista=)



# do = 20                                                                     #entrada diametro externo em mm
# t = 4                                                                       #entrada espessura em mm
# temperatura = 150                                                           #entrada temperatura em Graus celcius
# material = 'A240 304L'                                                       #entrada material
# p = 103.42                                                                  #entrada pressao externa em KPA
# l = 100000                                                                  #entrada distancia entre reforcos em mm
# k = PressaoExterna(do, t, material, temperatura, l, p)


#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$#$

# TESTES


# do = 660                                            #entrada diametro externo em mm
# t = 6.3                                             #entrada espessura em mm
# temperatura = 150                                   #entrada temperatura em Graus celcius
# material = 'A240 304L'                              #entrada material
# p = 103.42                                          #entrada pressao externa em KPA
# l = 100000
# TabelaInteira = TbVpe.objects.all()
#
# dot, ldo = passo_1(l, do, t)
#
# if dot < 4:
#     a = 1.1 / pow(2, dot)
# else:
#     a = passo_2_3(dot, ldo)
#
# b = passo_4_5(a, material, temperatura)
# print('\ndot = ', dot)
# print('ldo = ', ldo)
# print('a = ', a)
# print('b = ', b)