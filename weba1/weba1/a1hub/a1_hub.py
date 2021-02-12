from pyodbc import connect
from pandas import DataFrame
from datetime import datetime
from weba1.a1ferramentas_a1_verify_pnc import ar
from celery import shared_task

class A1Hub():

    def __call__(self):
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
        self.con_intra = connect("DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei")
        self.cursor = self.con_intra.cursor()  # Cria cursor de comunicação com o banco acima
        self.rel_contrato()
        dados_hora = self.cons_ft()
        return dados_hora

    def query_intra(self,qr,one=None):
        self.cursor.execute(qr)  # Executa a query declarada acima
        if one:
            return self.cursor.fetchone()
        else:
            return self.cursor.fetchall()  # Recebe os dados após execução da query

    def rel_contrato(self,gestor=None):
        #Query de consulta ao ID do colaborador, amarrado com seu gestor e dada de fim de contrato
        cons = self.query_intra('SELECT tb_cg_c_id_cg, tb_cg_c_id_cg_gestor, tb_cg_c_data_fim FROM db_intranet.tb_cg_contrato WHERE tb_cg_c_status <> 2') #Recebe os dados após execução da query
        if gestor: #Se foi passado gestor como argumento
            self.list_rel = [{g: [(p[0],p[2]) for p in cons if p[1] == g]} for g in list(dict.fromkeys([p[1] for p in cons]))  if g == gestor] #Lista das pessoas por gestor se igual gestor
        else: #Se não veio gestor no argumento, retorna dicionário com todos
            self.list_rel = [{g: [(p[0], p[2]) for p in cons if p[1] == g]} for g in list(dict.fromkeys([p[1] for p in cons]))]  # Lista das pessoas por gestor
        list_nomes = self.query_intra("SELECT tb_cg_nome,tb_cg_id FROM db_intranet.tb_cadastro_geral") #Recebe todos os nomes e ids da tb_cadastro_geral
        self.dict_nomes = dict() #Dicionário com nomes no valor e id na chave
        for nome in list_nomes: #Para cada os na
            self.dict_nomes[nome[1]] = nome[0]
        list_os =  self.query_intra("SELECT tb_os_id,tb_os_num_os FROM db_intranet.tb_os")
        self.dict_os = dict() #Recebe todos os IDs de OS e suas OSs e cria dicionário das OSs
        for os in list_os:
            self.dict_os[os[0]] = os[1]


    def cons_ft(self):
        qr = f"SELECT tb_os_num_os FROM tb_os WHERE tb_os_status LIKE '%Ativo' AND tb_os_trab_concluido = 'n' AND tb_os_exibir = 'sim'"
        list_os_gestor = [os[0] for os in self.query_intra(qr)] #Lista de todas as OS ativas não concluidas
        nw = datetime(datetime.today().year, datetime.today().month, 1)  # Recebe a data do primeiro dia do mês atual
        dict_total = dict(); dict_work = dict()
        for gestor in self.list_rel: #Para cada elemento da lista de gestores
            for g in gestor: #Para cada gestor no dicionário de gestores
                list_subs = []; list_work = [] # Lista de subordinados deve conter pessoa, os, dia e horas do dia
                for user in gestor[g]: #Para cada usuário do gestor 'g'
                    #Selecionar as horas e a OS do banco de dados (tb_ficha_tempo) onde o usuário deter aquele ID e a data for do mês atual. Recebendo valores de data, horas e ID_os
                    fichas_tempo =  self.query_intra(f"SELECT tb_ft_horas,tb_ft_id_os,tb_ft_data FROM tb_ficha_tempo WHERE tb_ft_id_cg = '{user[0]}' AND tb_ft_data >= '{nw}'")
                    h = self.query_intra(f"""SELECT tb_horario_det_h1,tb_horario_det_h2,tb_horario_det_h3,tb_horario_det_h4 FROM tb_horario_det INNER JOIN tb_horario
                                             ON tb_horario_det.tb_horario_det_id_horario = tb_horario.tb_horario_id INNER JOIN tb_ficha_tempo_mes ON
                                             tb_ficha_tempo_mes.tb_ft_mes_id_cg = {user[0]} GROUP BY tb_horario_det.tb_horario_det_id = tb_ficha_tempo_mes.tb_ft_mes_id_horario""",True)
                    if not(h): #Se não tem informação de horas
                        continue#horas = '08:00' # Vai para o próximo subordinado
                    else:
                        horas = ar(h[1].hour-h[0].hour + h[3].hour-h[2].hour) + ':00'# + ar((h[3].minute-h[2].minute) + (h[1].minute-h[0].minute)) #Formata a hora em string
                    for ficha in fichas_tempo: #Para cada ficha tempo
                        list_subs.append([self.dict_nomes[user[0]],self.dict_os[ficha[1]],str(ficha[2]),horas,str(ficha[0])])
                    list_work.append([self.dict_nomes[user[0]],user[1],horas])

                dict_total[g] = DataFrame(list_subs,columns=['Colaborador','OS','Data','Horas Contrato','Horas Apontadas']) #Usado para relatório mensal
                dict_work[g] = DataFrame(list_work,columns=['Colaborador','Data_Fim','Horas Contrato']) #Usado para workload

        return dict_total,dict_work,list_os_gestor
