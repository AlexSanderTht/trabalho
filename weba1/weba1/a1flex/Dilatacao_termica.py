from celery import shared_task, Task

class DilatacaoLinear(Task):

    #lista de materiais que podem ser escolhidos
    list_mat = ['AÇO CARBONO', 'AÇO INOX (304, 305, 316, 317, 321, 347, 348)',
                'AÇO INOX (309, 310, 315, XM-19)', 'TITÂNIO', 'DUPLEX (S32101, S32304, 32205, 32750)',
                'SMO 254', 'A355 gr. P91', 'A335 gr. P11/P22']

    def __init__(self, temp_ambiente, temp_design, temp_ope, material, lx, ly, lz):
        self.temp_ambiente = temp_ambiente
        self.temp_design = temp_design
        self.temp_ope = temp_ope
        self.material = material
        self.lx = lx
        self.ly = ly
        self.lz = lz
        self.list_coef_temp = [-200, -100, -50, 20, 50, 75, 100, 125, 150, 175, 200, 225, 250, 275, 300]

    def delta_temp1(self):
        temperatura_1 = self.temp_design - self.temp_ambiente
        return temperatura_1

    def delta_temp2(self):
        temperatura_2 = self.temp_ope - self.temp_ambiente
        return temperatura_2

    def calculo_dilatacao(self, temperatura, coef):
        x = temperatura*(coef/1000)*self.lx
        y = temperatura*(coef/1000)*self.ly
        z = temperatura*(coef/1000)*self.lz
        dilatacao = [x, y, z]
        return dilatacao

    def pega_indice(self, temperatura):
        t = 0
        for p in self.list_coef_temp:
            if self.list_coef_temp[t] <= temperatura < self.list_coef_temp[t + 1]:
                return t
            t += 1

    def interpol_linear(self, temperatura, k, list_escolhida):
        coef = (temperatura - self.list_coef_temp[k]) / (self.list_coef_temp[k + 1] - self.list_coef_temp[k]) * (
                    list_escolhida[k + 1] - list_escolhida[k]) + list_escolhida[k]
        return coef


    def data_base(self):

        # LISTAS DOS COEFICIENTES SEPARADOS POR GRUPOS (coeficientes de dilatação retirados da ASME B31.3/CAESAR II/Datasheets)
        list_group1 = [9.9, 10.7, 11.1, 11.5, 11.8, 11.9, 12.1, 12.3, 12.4, 12.6, 12.7, 12.9, 13, 13.2, 13.3]
        list_inox1 = [13.5, 14.3, 14.7, 15.3, 15.6, 15.9, 16.2, 16.4, 16.6, 16.8, 17, 17.2, 17.4, 17.5, 17.7]
        list_inox2 = [12.8, 13.6, 14.1, 14.7, 15, 15.2, 15.4, 15.6, 15.7, 15.9, 16, 16.1, 16.3, 16.4, 16.5]
        list_titanium = [8.2, 8.2, 8.2, 8.3, 8.4, 8.5, 8.5, 8.6, 8.6, 8.6, 8.7, 8.7, 8.7, 8.8, 8.8]
        list_duplex = [13, 13, 13, 13, 13, 13, 13, 13, 13, 13, 13.5, 13.625, 13.75, 13.875, 14]
        list_SMO = [16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16, 16.125, 16.25, 16.375, 16.5]
        list_P91 = [9, 9.8, 10.1, 10.5, 10.6, 10.7, 10.9, 11, 11.1, 11.2, 11.3, 11.4, 11.5, 11.6, 11.7]


        if self.material == 'AÇO CARBONO':
            list_escolhida = list_group1[:]
            return list_escolhida

        elif self.material == 'AÇO INOX (304, 305, 316, 317, 321, 347, 348)':
            list_escolhida = list_inox1[:]
            return list_escolhida

        elif self.material == 'AÇO INOX (309, 310, 315, XM-19)':
            list_escolhida = list_inox2[:]
            return list_escolhida

        elif self.material == 'TITÂNIO':
            list_escolhida = list_titanium[:]
            return list_escolhida

        elif self.material == 'Duplex':
            list_escolhida = list_duplex[:]
            return list_escolhida

        elif self.material == 'SMO 254':
            list_escolhida = list_SMO[:]
            return list_escolhida

        elif self.material == 'A355 gr. P91':
            list_escolhida = list_P91[:]
            return list_escolhida

        elif self.material == 'A335 gr. P11/P22':
            list_escolhida = list_group1[:]
            return list_escolhida

    def rodar_programa(self):
        list_escolhida = self.data_base()
        temperatura_1 = self.temp_design
        temperatura_2 = self.temp_ope
        t = self.pega_indice(temperatura_1)
        u = self.pega_indice(temperatura_2)
        coef_1 = self.interpol_linear(temperatura_1, t, list_escolhida)
        coef_2 = self.interpol_linear(temperatura_2, u, list_escolhida)
        temperatura_1 = self.delta_temp1()
        temperatura_2 = self.delta_temp2()
        dilatacao_1 = self.calculo_dilatacao(temperatura_1, coef_1)
        dilatacao_2 = self.calculo_dilatacao(temperatura_2, coef_2)

        ## Print para ver se os cálculos estão certos
        print('Material escolhido', self.material)
        print(f'temperatura Design {self.temp_design}')
        print(list_escolhida[t], list_escolhida[t + 1])
        print(f'temperatura Operação {self.temp_ope}')
        print(list_escolhida[u], list_escolhida[u + 1])
        print(f'o coeficiente termico de dilatacao eh desgin {coef_1}')
        print(f'o coeficiente termico de dilatacao eh operation {coef_2}')
        print(f'A dilatação de design em X é:   {dilatacao_1[0]}')
        print(f'A dilatação de design em Y é:   {dilatacao_1[1]}')
        print(f'A dilatação de design em Z é:   {dilatacao_1[2]}')
        print(f'A dilatação de operação em X é: {dilatacao_2[0]}')
        print(f'A dilatação de operação em Y é: {dilatacao_2[1]}')
        print(f'A dilatação de operação em Z é: {dilatacao_2[2]}')

        ## Arredondar as variaveis aqui
        dilatacao_1[0] = round(dilatacao_1[0], 3)
        dilatacao_1[1] = round(dilatacao_1[1], 3)
        dilatacao_1[2] = round(dilatacao_1[2], 3)
        dilatacao_2[0] = round(dilatacao_2[0], 3)
        dilatacao_2[1] = round(dilatacao_2[1], 3)
        dilatacao_2[2] = round(dilatacao_2[2], 3)

        ## Dicionario com o retorno de todas as variaveis com seus nomes
        return{
            'Dilatação Design   δx=': dilatacao_1[0],
            'Dilatação Design   δy=': dilatacao_1[1],
            'Dilatação Design   δz=': dilatacao_1[2],
            'Dilatação Operação δx=': dilatacao_2[0],
            'Dilatação Operação δy=': dilatacao_2[1],
            'Dilatação Operação δz=': dilatacao_2[2],
        }

#'AÇO CARBONO', 'AÇO INOX (304, 305, 316, 317, 321, 347, 348)','AÇO INOX (309, 310, 315, XM-19)', 'TITÂNIO', 'DUPLEX (S32101, S32304, 32205, 32750)','SMO 254', 'A355 gr. P91', 'A335 gr. P11/P22'

@shared_task(bind=True, base=DimensionamentoLira, name='A1Flex.calc_vao')
def task_calc_vao(self, *args, **kwargs):
    return self.DilatacaoLinear(*args, **kwargs)

DilatacaoLinear(21, 190, 165, 'A335 gr. P11/P22', 20, 30, 50)