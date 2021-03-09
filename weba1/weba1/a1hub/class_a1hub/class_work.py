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
    def limpa_horas(dados, wk_ini, ano):

        ctrl_ano = False  # Variável de controle do ano
        if wk_ini > 53:  # Se a semana for maior que 53, admite-se que pode haver quebra de ano
            ctrl_ano = True  # Permite quebra de ano

        for id_p in dados:  # Varre os dados para cada pessoa
            for week in dados[id_p]:  # Varre todas as semanas dentro dos dados de ID da pessoa em questão
                if type(week) == int:  # Se a semana for um inteiro e não uma lista
                    # Recebe o id do período da semana em questão
                    if ctrl_ano and week < wk_ini:  # Se a semana for menor que a inicial e a var de controle for true
                        ano += 1  # Pula para o próximo ano
                    dict_search = {'tb_period.tb_per_week': week, 'tb_period.tb_per_year': ano}
                    id_per = (Table.create_table({}, 'TbPeriod')).create_select(['tb_per_id'], dict_search)[0][0]
                    dict_per = {id_per: dados[id_p][dados[id_p].index(week)+1]}
                    for per in dict_per:  # Varre os períodos (semanas) e
                        for wk in dict_per[per]:  # Para cada os de cada semana
                            dict_del = {'tb_wl_id_os': wk[0], 'tb_wl_id_cg': int(id_p), 'tb_wl_id_per': per}
                            (Table.create_table(dict_del, 'TbWorkload')).create_delete()  # Deleta um por um
