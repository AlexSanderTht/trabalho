import pyodbc
import numpy

class Flexivel:

    def __init__(self, comprimento, perfil_escolhido, tag_suporte='INSERIR TAG', modulo_elasticidade=210):
        self.comprimento = comprimento
        self.escolhido = perfil_escolhido
        self.tag_suporte = tag_suporte
        self.modulo_elastic = modulo_elasticidade

    def viga_em_balanco(self, i):
        resultado = 3 * (self.modulo_elastic * 1000 * i * 10000) / (pow(self.comprimento, 3))
        return resultado

    def viga_em_balanco_guiada(self, i):
        resultado = 12 * (self.modulo_elastic * 1000 * i * 10000) / (pow(self.comprimento, 3))
        return resultado

    def rigidez_axial(self, a):
        resultado = (a * 100 * self.modulo_elastic * 1000) / self.comprimento
        return resultado

    def conexao_banco(self):
        cndBase = pyodbc.connect(
            "DRIVER={MySQL ODBC 8.0 ANSI Driver}; SERVER=localhost; PORT=3306;DATABASE=new_schema; UID=root; PASSWORD=bcha1ind..;")
        cursor = cndBase.cursor()
        sql = 'select * from banco_mysql_3 WHERE tb_perfil = ?'
        cursor.execute(sql, self.escolhido)
        dado_escolhido = cursor.fetchall()
        return dado_escolhido

    def rodar_calculo(self):
        # Conexão com o banco de dados
        dado = self.conexao_banco()
        perfil_escolhido = list(dado[0])
        bk1 = self.viga_em_balanco(perfil_escolhido[9])
        bk2 = self.viga_em_balanco(perfil_escolhido[13])
        gk1 = self.viga_em_balanco_guiada(perfil_escolhido[9])
        gk2 = self.viga_em_balanco_guiada(perfil_escolhido[13])
        bgk1 = [bk1, gk1]
        bgk2 = [bk2, gk2]
        k1 = numpy.mean(bgk1)
        k2 = numpy.mean(bgk2)
        ka = self.rigidez_axial(perfil_escolhido[8])

        #Arredondamento das variáveis
        k1 = round(k1)
        k2 = round(k2)
        ka = round(ka)
        #retorno da string que precisamos colar no Caeser II
        job_title = 'TAG = ' + self.tag_suporte +'\nComprimento =	'+str(self.comprimento)+'mm  \t  Perfil = '+self.escolhido+'\nRigidez (axial, max, min) = '+str(ka)+'\t'+str(max(k1, k2))+'\t'+str(min(k1, k2))+'\tN/mm'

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

        return {
            'K axial': ka,
            'K transversal 1': k1,
            'K transversal 2': k2,
            #Viga em balanço
            'BK1': bk1,
            'BK2': bk2,
            #Viga em balanço
            'GK1': gk1,
            'GK2': gk2,
            'Job Title': job_title
        }

Flexivel(100,'W 150 x 13,0 kg/m').rodar_calculo()