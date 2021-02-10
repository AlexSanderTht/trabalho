from pyodbc import connect
from pandas import DataFrame
from datetime import datetime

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
        self.con_intra = connect(
            "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei")


    def rel_contrato(self,gestor=None):
        #Query de consulta ao ID do colaborador, amarrado com seu gestor e dada de fim de contrato
        con = connect(
            "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER=mysql.a1.ind.br;DATABASE=db_intranet;USER=root;PASSWORD=lembrei")  # Login master ODBC connector
        cursor = con.cursor() #Cria cursor de comunicação com o banco acima
        cursor.execute('SELECT tb_cg_c_id_cg, tb_cg_c_id_cg_gestor, tb_cg_c_data_fim FROM db_intranet.tb_cg_contrato WHERE tb_cg_c_status <> 2') # Executa a query declarada acima
        cons = cursor.fetchall() #Recebe os dados após execução da query
        self.list_rel = [{g: [(p[0],p[2]) for p in cons if p[1] == g]} for g in list(dict.fromkeys([p[1] for p in cons]))] #Lista das pessoas por gestor
        cursor.execute("SELECT tb_cg_nome,tb_cg_id FROM db_intranet.tb_cadastro_geral WHERE tb_cg_exibir = 'sim'")
        list_nomes = cursor.fetchall() #Recebe todos os nomes e ids da tb_cadastro_geral
        self.dict_nomes = dict() #Dicionário com nomes no valor e id na chave
        for nome in list_nomes: #Para cada os na
            self.dict_nomes[nome[1]] = nome[0]
        cursor.execute("SELECT tb_os_id,tb_os_num_os FROM db_intranet.tb_os")
        list_os = cursor.fetchall(); self.dict_os = dict() #Recebe todos os IDs de OS e suas OSs e cria dicionário das OSs
        for os in list_os:
            self.dict_os[os[0]] = os[1]

        return list_p,cursor,dict_os,dict_nomes

    def dashboard(self):
        rel = self.rel_contrato()
        dados_hora = self.cons_ft(rel[0],rel[1],rel[2],rel[3])
        print(dados_hora)

    def cons_ft(self):
        nw = datetime(datetime.today().year, datetime.today().month, 1)  # Recebe a data do primeiro dia do mês atual
        dict_total = dict()
        for gestor in self.list_rel: #Para cada elemento da lista de gestores
            for g in gestor: #Para cada gestor no dicionário de gestores
                list_subs = [] # Lista de subordinados deve conter pessoa, os, dia e horas do dia
                for user in gestor[g]: #Para cada usuário do gestor 'g'
                    #Selecionar as horas e a OS do banco de dados (tb_ficha_tempo) onde o usuário deter aquele ID e a data for do mês atual
                    qr_ft = f"SELECT tb_ft_horas,tb_ft_id_os,tb_ft_data FROM tb_ficha_tempo WHERE tb_ft_id_cg = '{user[0]}' AND tb_ft_data >= '{nw}'"
                    cur.execute(qr_ft) #Executar a query acima
                    fichas_tempo = cur.fetchall() #Receber valores de data e ID_os


                    for ficha in fichas_tempo: #Para cada ficha tempo
                        list_subs.append([self.dict_nomes[user[0]],self.dict_os[ficha[1]],str(ficha[2]),,str(ficha[0])])
                dict_total[g] = DataFrame(list_subs,columns=['Colaborador','OS','Data','Horas Contrato','Horas Apontadas'])

        return dict_total

    def query_intra(self):

        cursor = self.con_intra.cursor()  # Cria cursor de comunicação com o banco acima
        cursor.execute(
            'SELECT tb_cg_c_id_cg, tb_cg_c_id_cg_gestor, tb_cg_c_data_fim FROM db_intranet.tb_cg_contrato WHERE tb_cg_c_status <> 2')  # Executa a query declarada acima
        return cursor.fetchall()  # Recebe os dados após execução da query