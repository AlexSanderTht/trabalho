from ..tables import Table

class Workload:

    @staticmethod
    def insere_horas(id_num_os, id_cadastro_geral, horas, ano, semana):
        """
        Função para inserir o workload
        @param id_num_os: Numero do id da tabela  tb_os na intranet
        @param id_cadastro_geral: Numero do id da tabela tb_cadastro geral na intranet
        @param horas: Quantidade de horas em float
        @param ano: informação do ano INT
        @param semana: Informação da semana do numero da semana do ano INT
        """

        tb_period_data = (Table.create_table({},'TbPeriod')).create_dict(semana, ano)
        tb_period = Table.create_table(tb_period_data, 'TbPeriod')
        if not tb_period.id:
            tb_period.create_insert()
        tb_workload_data = (Table.create_table({},'TbWorkload')).create_dict(id_num_os, id_cadastro_geral, tb_period.id, horas)
        tb_workload = Table.create_table(tb_workload_data, 'TbWorkload')
        tb_workload.create_insert()

    @staticmethod
    def consulta_horas():
        return (Table.create_table({}, 'TbWorkload')).create_select()

    @staticmethod
    def limpa_horas(dados):

        for dado in dados:
            id_per

        return (Table.create_table({},'TbPeriod')).create_select(['tb_per_week', 'tb_per_year'])
        #return (Table.create_table({}, 'TbWorkload')).create_delete()

