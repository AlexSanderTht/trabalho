from ..tables import Table
from ..models import TbWorkload, TbPeriod, TbServiceOrder, TbPerson


class Workload:

    @staticmethod
    def insere_horas(id_num_os, id_cadastro_geral, per, ano, semana):
        """
        Função para inserir o workload
        @param id_num_os: Numero do id da tabela  tb_os na intranet
        @param id_cadastro_geral: Numero do id da tabela tb_cadastro geral na intranet
        @param per: Percentual de horas semanais INT
        @param ano: informação do ano INT
        @param semana: Informação da semana do numero da semana do ano INT
        """

        # Consulta a existência do cadastro do período em questão, senão cadastra
        qr_per = TbPeriod.objects.filter(tb_per_year=ano, tb_per_week=semana)
        if not qr_per: #Se retornou dicionário vazio
            qr_per = TbPeriod(tb_per_year=ano, tb_per_week=semana)
            qr_per.save()  # Salva a query executada
        id_periodo = qr_per.values()[0]['tb_per_id']  #

        # Consulta a existência do cadastro da OS, senão sincroniza
        qr_so = TbServiceOrder.objects.filter(tb_per_year=ano, tb_per_week=semana)
        if not qr_so: #Se retornou dicionário vazio
            pass  # Chama a função que sincroniza os bancos e tenta pesquisar de novo
            qr_so = TbServiceOrder.objects.filter(tb_per_year=ano, tb_per_week=semana)
            # qr_so.save()  # Salva a query executada
        id_os = qr_so.values()[0]['tb_so_id']

        tb_workload_data = TbWorkload.objects.filter(tb_wl_id_so=id_os, tb_wl_id_cg=id_cadastro_geral,
                                                     tb_wl_id_per=id_periodo, tb_wl_percent=per)

        if not tb_workload_data:
            TbWorkload(tb_wl_id_so=id_num_os, tb_wl_id_cg=id_cadastro_geral, tb_wl_id_per=id_periodo, tb_wl_percent=per)


    @staticmethod
    def consulta_horas():
        return TbWorkload().objects.all()  # Retorna TODOS os objetos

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
                    qr_per = TbPeriod.objects.filter(tb_per_year=ano, tb_per_week=week)
                    id_per = qr_per.values()[0]['tb_per_id']
                    dict_per = {id_per: dados[id_p][dados[id_p].index(week)+1]}
                    for per in dict_per:  # Varre os períodos (semanas) e
                        for wk in dict_per[per]:  # Para cada os de cada semana
                            qr_so = TbPeriod.objects.filter(tb_so_id_os=wk[0])  #
                            id_so = qr_so.values()[0]['tb_so_id']
                            qr_cg = TbPerson.objects.filter(tb_per_id_cg=id_p)
                            id_cg = qr_cg.values()[0]['tb_per_id']
                            TbWorkload.objects.filter(tb_wl_id_so=id_so, tb_wl_id_cg=id_cg, tb_wl_id_per=id_per)
