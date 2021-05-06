import pyodbc
import numpy
from celery import shared_task, Task
from weba1.settings import host_hub, password_hub, user_hub

class A1SupFlex(Task):

    def __init__(self, *args, **kwargs):
        args = args[0]
        self.comprimento = args[0]
        self.escolhido = args[1]
        self.tag_suporte = args[2]
        self.modulo_elastic = args[3]

        #return self.run(*args, **kwargs)

    def viga_em_balanco(self, i):
        i = float(i)
        resultado = 3 * (self.modulo_elastic * 1000 * i * 10000) / (pow(self.comprimento, 3))
        return resultado

    def viga_em_balanco_guiada(self, i):
        i = float(i)
        resultado = 12 * (self.modulo_elastic * 1000 * i * 10000) / (pow(self.comprimento, 3))
        return resultado

    def rigidez_axial(self, a):
        a = float(a)
        resultado = (a * 100 * self.modulo_elastic * 1000) / self.comprimento
        return resultado

    def conexao_banco(self):
        cndBase = pyodbc.connect(
            "DRIVER={MySQL ODBC 3.51 DRIVER}; SERVER="+host_hub+"; DATABASE=db_a1hub; USER="+user_hub+"; PASSWORD="+password_hub+"")
        cursor = cndBase.cursor()
        sql = 'select * from tb_perfil WHERE tb_perfil_perf = ?'
        cursor.execute(sql, self.escolhido)
        dado_escolhido = cursor.fetchall()
        return dado_escolhido

    def calc_sup_flex(self):
        # Conexão com o banco de dados
        dado = self.conexao_banco()
        perfil_escolhido = list(dado[0])
        bk1 = self.viga_em_balanco(perfil_escolhido[9])
        bk2 = self.viga_em_balanco(perfil_escolhido[13])
        gk1 = self.viga_em_balanco_guiada(perfil_escolhido[9])
        gk2 = self.viga_em_balanco_guiada(perfil_escolhido[13])
        bgk1 = [bk1, gk1]
        return  dado
        bgk2 = [bk2, gk2]
        k1 = numpy.mean(bgk1)
        k2 = numpy.mean(bgk2)
        ka = self.rigidez_axial(perfil_escolhido[8])

        #Arredondamento das variáveis
        k1 = round(k1)
        k2 = round(k2)
        ka = round(ka)
        #retorno da string que precisamos colar no Caeser II
        job_title = f'TAG = {self.tag_suporte}\nComprimento =\t{self.comprimento} mm  \t  Perfil = {self.escolhido}' + \
                    f'\nRigidez (axial, max, min) = {ka}\t{max(k1, k2)}\t{min(k1, k2)}\tN/mm'

        #Print das variáveis para ver se o programa esta rodando
        print('Linha retornada do  banco de dados', perfil_escolhido)
        print('\nViga em balanço :')
        print('K transversal 1 =', bk1, 'N/mm')
        print('K transversal 2 =', bk2, 'N/mm')
        print('\nViga em balanço guiada :')
        print('K transversal 1 =', gk1, 'N/mm')
        print('K transversal 2 =', gk2, 'N/mm')
        print('\nConstantes de rigidez média :')
        print('K axial =\t\t', ka, 'N/mm')
        print('K transversal 1 =', k1, 'N/mm')
        print('K transversal 2 =', k2, 'N/mm\n\n')
        print(job_title)

        return {'k_axial': ka, 'k_transversal_1': k1, 'k_transversal_2': k2, 'BK1': bk1, 'BK2': bk2, 'GK1': gk1, 'GK2':
                gk2, 'title': job_title, 'perfil_esc': perfil_escolhido}


@shared_task(bind=True, base=A1SupFlex, name='A1Flex.sup_flex')
def task_sup_flex(self, *args, **kwargs):
    return self.calc_sup_flex(self, *args, **kwargs)
