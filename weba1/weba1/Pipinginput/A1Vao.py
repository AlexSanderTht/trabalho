"""
Criado em Qui Fev 25 08:45:35 2021
"""
import pymysql
import math


class A1Vao:
    def __init__(self, material, temperatura):
        self.material = material
        self.temperatura = temperatura

    def conexao_banco(self):
        # Conexão com o banco de dados
        return pymysql.connect(
            host='127.0.0.1',
            user='root',
            password='123',
            db='db_vao',
            charset='utf8',
            cursorclass=pymysql.cursors.DictCursor)

    ##########################################################################
    """
    Planilha: A.Propriedades
    """

    def conexao_banco_propriedades(self, connect):
        # Função para pegar as propriedades (tabela ASME B31.3) de um dado material a uma dada temperatura
        try:
            with connect.cursor() as cursor:
                sql = 'Select TensaoAdmissivel, ModuloElasticidade, Densidade FROM propriedades_asme_b31_3 WHERE ' \
                      'Temperatura =  %s and SpecGrade = %s'
                cursor.execute(sql, (self.temperatura, self.material))
                resultado = cursor.fetchall()
                return resultado[0].values()
        except ValueError as erro:
            print('Erro ao conectar ao banco de dados: ', erro)
        finally:
            connect.close()

    def conexao_banco_dados_normas(self):
        pass

    def converte_temperatura(self):
        pass

    def converte_kpsi_mpa(self):
        pass

    """
    Planilha: A.Propriedades
    """
    #############################################################################

    def calcula_vao(self, momento_resistente, peso_com_isolamento, tensao_adm_vao, modulo_elasticidade, momento_inercia,
                    criterio_flecha):
        # Cálcula o vão máximo usando o critério de tensão
        vao_max_tensao = math.sqrt(10 * momento_resistente * tensao_adm_vao / (peso_com_isolamento * 10))

        # Cálcula o vão máximo usando critério de flecha
        vao_max_flecha = math.pow(((((384 / 3) * criterio_flecha * modulo_elasticidade * momento_inercia) / 100000) /
                                   (peso_com_isolamento * 10)), 0.25)

        if vao_max_tensao > vao_max_flecha:
            return vao_max_flecha
        else:
            return vao_max_tensao

    densidade_fluido = 1000  # densidade do fluido em kg/m3
    densidade_isolamento = 60  # densidade do isolamento em kg/m3
    isolamento = {}
    print()


if __name__ == '__main__':
    print('Rodou!')
    obj = A1Vao('A312 TP 304L', 100)
    conexao = obj.conexao_banco()
    tensao_adm, modulo_elast, densidade = obj.conexao_banco_propriedades(conexao)
    print(tensao_adm, modulo_elast, densidade)
