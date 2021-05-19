from pyodbc import connect
from pandas import DataFrame
from datetime import datetime, timedelta, date
from documentacao.a1ferramentas_a1verify_log import ar
from celery import shared_task, Task
from .class_a1hub.class_work import Workload
from numpy import busday_count
from calendar import monthrange
from weba1.settings import host_intra, password_intra, user_intra

class A1Hub(Task):

    def __call__(self,*args, **kwargs):
        """
        Inicia a classe e as variáveis mais importantes para uso nas funções.

        Parameters
        ----------
        nome_doc : str
            nome do documento pelo código A1.

        Raises
        ------
        Exception
            Caso o nome_doc seja inválido ou o ambiente esteja errado.

        Returns
        -------
        None

        """
        # Login master ODBC connector no banco de produção
        self.con_intra = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_intra+";DATABASE=db_materials;USER="+user_intra+";PASSWORD="+password_intra+"")
        self.cursor = self.con_intra.cursor() # Cria cursor de comunicação com o banco acima
        self.rel_contrato()

        return self.run(*args, **kwargs)


    def query_intra(self,qr,one=None):
        """
        Função que realiza consulta nas tabelas do db_intranet a partir de uma query
        Input:
            qr: STR
                query estruturada para pesquisa no banco de dados
            one: Bool
                Informa o tipo de retorno: uma ou 'n' linhas do objeto de consulta do cursor

        returns: LIST (querySet)
            Resultado da consulta

        """
        self.cursor.execute(qr)  # Executa a query declarada acima
        if one:
            return self.cursor.fetchone()
        else:
            return self.cursor.fetchall()  # Recebe os dados após execução da query

    def rel_contrato(self,gestor=None):
        """
        Função que cria o resultado da relação contratual entre gestores e subordinados
        Input:
            gestor: INT (opcional)
                Id do gestor na tabela tb_contrato_geral para filtro no início da função
        returns:
            None. Mas gera variáveis locais à classe, importantes para outras funções
        """
        #Query de consulta ao ID do colaborador, amarrado com seu gestor e dada de fim de contrato
        cons = self.query_intra('SELECT tb_cg_c_id_cg, tb_cg_c_id_cg_gestor, tb_cg_c_data_fim FROM db_intranet.tb_cg_contrato WHERE tb_cg_c_status <> 2') #Recebe os dados após execução da query
        gestores = list({p[1] for p in cons})
        self.list_rel_gp = {g: [p[0] for p in cons if p[1] == g] for g in gestores}
        if gestor: # Se foi passado gestor como argumento
            self.list_rel = [{g: [(p[0],p[2]) for p in cons if p[1] == g]} for g in gestores if g == gestor] # Lista das pessoas por gestor se igual gestor
        else: # Se não veio gestor no argumento, retorna dicionário com todos
            self.list_rel = [{g: [(p[0], p[2]) for p in cons if p[1] == g]} for g in gestores]  # Lista das pessoas por gestor
        self.dict_nomes = {nome[1]: nome[0] for nome in self.query_intra("SELECT tb_cg_nome,tb_cg_id FROM db_intranet.tb_cadastro_geral")} # Dicionário com nomes no valor e id na chave
        self.rel_uid = {n[1]: n[0] for n in self.query_intra("SELECT tb_cg_id,tb_cg_iniciais FROM db_intranet.tb_cadastro_geral WHERE tb_cg_iniciais <> ''")} # Variável de relação entre ID
        self.dict_os = {os[0]: os[1] for os in self.query_intra("SELECT tb_os_id,tb_os_num_os FROM db_intranet.tb_os")} # Recebe todos os IDs de OS e suas OSs e cria dicionário das OSs
        self.dict_g = {g: self.dict_nomes[g] for g in gestores}  # Dicionário dos gestores id é chave e nome valor

    def cons_ft(self,di=None,df=None):
        """
        Tal função cria uma consulta completa ao db_intranet em busca das fichas tempo lançadas por cada subordinado

        returns:
            dict_total: dict
                Dicionário com todos os gestores e todas as fts dos suboordinados no período escolhido
            dict_work: dict
                Dicionário com os dados de fim de contrato e horas dia de cada colaborador
            list_os_gestor: list
                Lista com todas as OS liberadas ao gestor em questão (ou todos gestores)
            self.rel_uid: List
                Relação entre id da tb_cadastro_geral e o ID do LDAP (login)
        """
        qr = f"SELECT tb_os_id,tb_os_num_os FROM tb_os WHERE tb_os_status LIKE '%Ativo' AND tb_os_trab_concluido <> 'y' AND tb_os_exibir = 'sim' ORDER BY tb_os_num_os"
        self.list_os_gestor = {'gestores_os':{(os[0],os[1]) for os in self.query_intra(qr)}} #Lista de todas as OS ativas não concluidas
        dtf = '' #Data final zerada para consulta no banco
        if di and df: #Se foi passado parâmetro de data inicial e data final
            data_inicial = [int(x) for x in di.split('-')]
            nw = datetime(data_inicial[0], data_inicial[1], data_inicial[2])
            data_final = [int(x) for x in df.split('-')]
            date_f = datetime(data_final[0], data_final[1], data_final[2])
            dtf = f" AND tb_ft_data <= '{date_f}'"
        elif di and not(df):
            data_inicial = [int(x) for x in di.split('-')]
            nw = datetime(data_inicial[0], data_inicial[1], data_inicial[2])
            date_f = datetime(datetime.today().year, datetime.today().month, datetime.today().day)
            dtf = f" AND tb_ft_data <= '{date_f}'"
        else: #Se não foi passado parâmetro
            nw = datetime(datetime.today().year, datetime.today().month, 1) # Recebe a data do primeiro dia do mês atual

        dict_total = dict(); dict_work = dict()
        for gestor in self.list_rel: #Para cada elemento da lista de gestores
            for g in gestor: #Para cada gestor no dicionário de gestores
                list_subs = []; list_work = [] # Lista de subordinados deve conter pessoa, os, dia e horas do dia
                for user in gestor[g]: #Para cada usuário do gestor 'g'
                    #Selecionar as horas e a OS do banco de dados (tb_ficha_tempo) onde o usuário deter aquele ID e a data for do mês atual. Recebendo valores de data, horas e ID_os
                    fichas_tempo = self.query_intra(f"SELECT tb_ft_horas,tb_ft_id_os,tb_ft_data FROM tb_ficha_tempo WHERE tb_ft_id_cg = '{user[0]}' AND tb_ft_data >= '{nw}'{dtf}")
                    h = self.query_intra(f"""SELECT tb_horario_det_h1,tb_horario_det_h2,tb_horario_det_h3,tb_horario_det_h4 FROM tb_horario_det INNER JOIN tb_horario
                                             ON tb_horario_det.tb_horario_det_id_horario = tb_horario.tb_horario_id INNER JOIN tb_ficha_tempo_mes ON
                                             tb_ficha_tempo_mes.tb_ft_mes_id_cg = {user[0]} GROUP BY tb_horario_det.tb_horario_det_id = tb_ficha_tempo_mes.tb_ft_mes_id_horario""",True)
                    if not(h): #Se não tem informação de horas
                        continue#horas = '08:00' # Vai para o próximo subordinado
                    else:
                        horas = ar(h[1].hour-h[0].hour + h[3].hour-h[2].hour) + ':00' # + ar((h[3].minute-h[2].minute) + (h[1].minute-h[0].minute)) #Formata a hora em string
                    for ficha in fichas_tempo: # Para cada ficha tempo
                        list_subs.append([self.dict_nomes[user[0]], self.dict_os[ficha[1]], str(ficha[2]),horas, str(ficha[0])])
                    list_work.append([self.dict_nomes[user[0]], user[1], horas])

                dict_total[g] = DataFrame(list_subs,columns=['Colaborador','OS','Data','Horas Contrato','Horas Apontadas']) #Usado para relatório mensal
                dict_work[g] = DataFrame(list_work,columns=['Colaborador','Data_Fim','Horas Contrato']) #Usado para workload

        self.con_intra.close()  # Fecha as conexões com a intranet antes de retornar
        return dict_total, dict_work, self.list_os_gestor, self.rel_uid, self.list_rel, self.dict_g

    def soma_h(self, list_h):
        """
        Função que soma uma lista de horas e retorna o resultado e formato timedelta

        Input:
            list_h: LIST
                Lista contendo as horas trabalhadas

        Returns:
            horas: datetime.timedelta
                Valor da soma de todas as horas, minutos e segundos trabalhados
        """

        horas = timedelta()
        for i in list_h:
            (h, m, s) = i.split(':')
            d = timedelta(hours=int(h), minutes=int(m), seconds=int(s))
            horas += d

        return round(horas.total_seconds()/3600, 1)

    def wk_days(self, yi, wi):
        """
        Função que computa as semanas entre as semanas selecionadas

        Input:
            yi: INT
                Ano inicial
            wi: INT
                Semana Inicial.
            yf: INT

        """
        d = datetime.strptime(f"{yi}-W{wi}-1", "%Y-W%W-%w")
        days = busday_count(date(d.year, d.month, 1), date(d.year, d.month, monthrange(d.year, d.month)[1]))
        wim = int(date(d.year, d.month, 1).strftime("%V"))  # Primeira semana do mês em questão
        # dicionario com o número de todas as semanas entre as datas
        return {wim+i: 1 if (days-5*i > 5) else (days % 5)/5 for i, w in enumerate(range(0, int(days/5)+1))}

    def horas_os_dash_ft(self, id_cg, dt):
        """
        Função para construção de um dicionário contendo os dados necessários para criar o dashboard relacionando horas
        trabalhadas por cada pessoa em cada OS.

        Input:
            id_cg: INT
                Id do gestor na tb_cadastro_geral
            dt: data_frame completo

        Output:
            dict

        """

        all_os = list({row[1] for i, row in dt[id_cg].iterrows()});all_os.sort()
        pessoas = list({row[0] for i, row in dt[id_cg].iterrows()});pessoas.sort()
        list_wl_dash = list() #Cria dicionário do workload
        for pessoa in pessoas:  # Varre todas as pessoas
            df_p = dt[id_cg].query(f'Colaborador=="{pessoa}"')  # Dataframe filtrado por pessoa
            os_p = {row[1] for i, row in df_p.iterrows()}
            rel_os_p = [os if os in os_p else 0 for os in all_os] #Cria relação entre todas as os
            horas_os = []  # Lista de horas trabalhadas pela pessoa em cada OS
            for os_t in rel_os_p:  # Para cada os trabalhada
                if os_t:  # Se a os trabalhada existir
                    df_horas = df_p.query(f'OS=="{os_t}"')['Horas Apontadas']
                    horas_os.append(self.soma_h(df_horas)) #Recebe o número total de horas trabalhadas
                else:
                    horas_os.append(0) #Recebe zero se não há horas na os em questão

            #Adiciona ao dicionário do workload o nome da pessoa e os dados de horas trabalhadas por os
            list_wl_dash.append({'name': pessoa, 'data': horas_os})

        self.con_intra.close()  # Fecha as conexões com a intranet antes de retornar
        return {'series': list_wl_dash, 'os_trab': all_os, 'pessoas': pessoas}

    def horas_pessoa_dash_ft(self, id_cg, dt, wk, weeks=None):
        """
        Função para construção de um dicionário contendo os dados necessários para criar o dashboard relacionando horas
        trabalhadas por cada pessoa em cada OS.

        Input:
            id_cg: INT
                Id do gestor na tb_cadastro_geral
            dt: data_frame completo

        """

        wl_lanc = Workload.consulta_horas()  # Carrega todos os worloads lançados
        all_os = list({row[1] for i, row in dt[id_cg].iterrows()});all_os.sort()  # Lista do set com todas as OS
        pessoas = list({row[0] for i, row in dt[id_cg].iterrows()});pessoas.sort()  # Lista do set com todas as pessoas
        list_wl_dash = list(); list_wl_lanc = list()  # Cria listas do workload

        for os in all_os:  # Varre todas as pessoas
            df_os = dt[id_cg].query(f'OS=="{os}"')  # Dataframe filtrado por OS
            pessoas_os = list({row[0] for i, row in df_os.iterrows()});pessoas_os.sort() # Cria e organiza analfabetamente KKKKK
            # Cria lista de horas lançadas por os para cada pessoa na lista de pessoas
            horas_pessoa = [self.soma_h(df_os.query(f'Colaborador=="{pessoa}"')['Horas Apontadas'])
                            if pessoa in pessoas_os else 0 for pessoa in pessoas] # Lista de horas trabalhadas pela pessoa em cada OS
            # Adiciona ao dicionário do workload o nome da pessoa e os dados de horas trabalhadas por os
            list_wl_dash.append({'name': os, 'data': horas_pessoa})

        # Todos os registros das pessoas com aquele id de gestor dentro das semanas em questão
        if not(weeks):  # se não há lista de semanas passada como parâmetro
            wksp = self.wk_days(2021, wk)  # dict de todas as semanas do mês em questão com valor padrão 1
        wks = [k for k, v in wksp.items()]  # dict das 'n' semanas com valores do percentual
        rel_wl = [id_p for id_p in wl_lanc if id_p[2] in self.list_rel_gp[id_cg] and id_p[-1] in wks]
        os_lanc = list({os[1] for os in rel_wl}); os_lanc.sort()  # Lista dos IDS de todas as OS lançadas para aqueles colaboradores
        id_p_lanc = list({id_p[2] for id_p in rel_wl})  # Lista dos ids das pessoas
        nomes_wl = [self.dict_nomes[p] for p in id_p_lanc]  # Cria lista com todos os nomes das pessoas
        h_os_p = {id_ps: {wk: [[os[1], wksp[wk]*sum([round(hr[4]/2.5) for hr in rel_wl if hr[1] == os[1] and hr[2] == id_ps and hr[-1] == wk])]
                               for os in rel_wl if os[2] == id_ps and os[-1] == wk] for wk in wks} for id_ps in id_p_lanc}
        for os in os_lanc:  # Varre todas as os lançadas aos colaboradores em questão
            # Relação de pessoas com wl lançado para aquele gestor naquelas semanas e mesma os do loop
            horas_lanc_os_r = [sum([sum([d[1] if (d and d[0] == os) else 0 for d in dt]) for wk, dt in h_os_p[id_p].items()]) for id_p in id_p_lanc]
            # Adiciona ao dicionário do workload o nome da pessoa e os dados de horas trabalhadas por os
            list_wl_lanc.append({'name': self.dict_os[os], 'data': horas_lanc_os_r})

        nome_dict = {v: k for k, v in self.dict_nomes.items()}  # Dicionário invertido chave é nome e valor é id
        os_dict = {v: k for k, v in self.dict_os.items()}  # Dicionário invertido chave é nome e valor é id
        todas_os = list(set(all_os + [self.dict_os[o] for o in os_lanc]))  # Une todas as os da ficha tempo com as do wl

        # Cria lista com as horas de cada os para geração do gráfico individual por pessoa
        wl_os = {pss: [{'name': os, 'data': [self.soma_h(dt[id_cg].query(f'Colaborador=="{pss}"').query(f'OS=="{os}"')['Horas Apontadas']),
                                             sum([sum([d[1] if (d and d[0] == os_dict[os]) else 0 for d in dt]) for w, dt in h_os_p[nome_dict[pss]].items()])]} if int(nome_dict[pss]) in id_p_lanc else
                       {'name': os, 'data': [self.soma_h(dt[id_cg].query(f'Colaborador=="{pss}"').query(f'OS=="{os}"')['Horas Apontadas']), 0]} for os in todas_os] for pss in pessoas}

        #Remove os não lançadas do dicionário acima e aloca em outro dicionário
        wl_final = {p: [v for v in list_dicts if v['data'] != [0, 0]] for p, list_dicts in wl_os.items()}

        self.con_intra.close() #Fecha as conexões com a intranet antes de retornar
        return {'series': list_wl_dash, 'os_trab': all_os, 'pess': pessoas, 's_wl': list_wl_lanc, 'p_wl': nomes_wl,
                'wl_os': wl_final, 'dict_nomes': nome_dict}


@shared_task(bind=True, base=A1Hub, name='A1Hub.cons_ft')
def task_consulta_dados(self, di=None, df=None, *args, **kwargs):
    return self.cons_ft(di, df)

@shared_task(bind=True, base=A1Hub, name='A1Hub.horas_os_dash_ft')
def task_wl_dash_os(self, id_cg, dt, wk, *args, **kwargs):
    return self.horas_os_dash_ft(id_cg, dt, wk)

@shared_task(bind=True, base=A1Hub, name='A1Hub.horas_pessoa_dash_ft')
def task_wl_dash_p(self, id_cg, dt, wk, *args, **kwargs):
    return self.horas_pessoa_dash_ft(id_cg, dt, wk)
