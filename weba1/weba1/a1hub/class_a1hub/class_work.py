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
        if not tb_workload.id:
            tb_workload.create_insert()

    @staticmethod
    def consulta_horas(id_num_os, id_cadastro_geral, horas, ano, semana):


        tb_period_data = (Table.create_table({}, 'TbPeriod')).create_dict(semana, ano)
        tb_period = Table.create_table(tb_period_data, 'TbPeriod')

        tb_workload_data = (Table.create_table({}, 'TbWorkload')).create_dict(id_num_os, id_cadastro_geral, tb_period.id, horas)
        tb_workload = Table.create_table(tb_workload_data, 'TbWorkload')
        print(tb_workload.id)
        return tb_workload.create_select()

