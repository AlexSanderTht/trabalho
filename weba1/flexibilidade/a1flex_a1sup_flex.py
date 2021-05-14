import pyodbc
import numpy
from celery import shared_task, Task
from weba1.settings import host_hub, password_hub, user_hub


class A1SupFlex:

    def __init__(self, *args):

        self.modulo_elastic = args[0]  #kwargs.get('elast')
        self.comprimento = args[1]  #kwargs.get('comp')
        self.escolhido = args[2]  #kwargs.get('perf')
        self.tag_suporte = args[3]  #kwargs.get('tag')

        # return self.run(*args, **kwargs)

    def viga_em_balanco(self, i):
        resultado = 3 * (self.modulo_elastic * 1000 * float(i) * 10000) / (pow(self.comprimento, 3))
        return resultado

    def viga_em_balanco_guiada(self, i):
        resultado = 12 * (self.modulo_elastic * 1000 * float(i) * 10000) / (pow(self.comprimento, 3))
        return resultado

    def rigidez_axial(self, a):
        resultado = (float(a) * 100 * self.modulo_elastic * 1000) / self.comprimento
        return resultado

    def conexao_banco(self):
        cndBase = pyodbc.connect(
            "DRIVER={MySQL ODBC 3.51 DRIVER}; SERVER=" + host_hub + "; DATABASE=db_a1hub; USER=" + user_hub + "; PASSWORD=" + password_hub + "")
        cursor = cndBase.cursor()
        sql = 'select * from tb_perfil WHERE tb_perfil_perf = ?'
        cursor.execute(sql, self.escolhido)
        dado_escolhido = cursor.fetchall()

        return [dt if type(dt) == str else float(dt) for dt in dado_escolhido[0]]


    def calc_sup_flex(self):
        # Conexão com o banco de dados
        dado = self.conexao_banco()
        perfil_escolhido = dado[0]
        bk1 = self.viga_em_balanco(dado[9])
        bk2 = self.viga_em_balanco(dado[13])
        gk1 = self.viga_em_balanco_guiada(dado[9])
        gk2 = self.viga_em_balanco_guiada(dado[13])
        bgk1 = [bk1, gk1]
        bgk2 = [bk2, gk2]
        k1 = numpy.mean(bgk1)
        k2 = numpy.mean(bgk2)
        ka = self.rigidez_axial(dado[8])

        #Arredondamento das variáveis
        k1 = round(k1)
        k2 = round(k2)
        ka = round(ka)
        #retorno da string que precisamos colar no Caeser II
        job_title = f'TAG = {self.tag_suporte}\nComprimento =\t{self.comprimento} mm  \t  Perfil = {self.escolhido}' + \
                    f'\nRigidez (axial, max, min) = {ka}\t{max(k1, k2)}\t{min(k1, k2)}\tN/mm'

        return {'k_axial': ka, 'k_transversal_1': k1, 'k_transversal_2': k2, 'BK1': bk1, 'BK2': bk2, 'GK1': gk1, 'GK2':
                gk2, 'title': job_title, 'perfil_esc': perfil_escolhido}


# @shared_task(bind=True, base=A1SupFlex, name='A1SupFlex.sup_flex')
# def task_sup_flex(self, *args, **kwargs):
#     return self.calc_sup_flex(*args, **kwargs)


def list_perfis():
    """
    Função que retorna a lista com todos os perfis de suporte de flexibilidade
    Input: None
    Output: list
        Lista de perfis
    """
    cndBase = pyodbc.connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER}; SERVER=" + host_hub + "; DATABASE=db_a1hub; USER=" + user_hub + "; PASSWORD=" + password_hub + "")
    cur = cndBase.cursor()
    return [perf[0] for perf in cur.execute('select tb_perfil_perf from tb_perfil')]
