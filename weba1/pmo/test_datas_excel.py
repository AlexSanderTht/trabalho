import pandas as pd
from os import path as ospath, listdir
from .models import TbPoolWave, TbPoolWaveDependency, TbStatusDependency
from datetime import datetime, timedelta
from django.db import IntegrityError
import re


class A1WaveDatasInit:

    def __init__(self, repositorio):
        self.dir = repositorio  # pasta onde se localiza os arquivos excel que precisam ser abertos

    def create_df_ferify(self):
        """
        Método que verifica o arquivo excel para saber se ele está apto para cadastra-lo no banco de dados
        """
        values_repeat = {'Nome': [], 'Unique_id': []}  # dict para guardar os dados repetidos
        for arq in listdir(self.dir):
            try:  # tenta ler em pt
                header = ['Nome', 'Id_exclusiva', 'Número_da_estrutura_de_tópicos', 'Nível_da_estrutura_de_tópicos']
                arquivo = pd.read_excel(ospath.join(self.dir, arq), engine='openpyxl', usecols=header, header=0)
            except ValueError:  # se não ler em portugues, vai ler em ingles
                header = ['Task_Name', 'Unique_ID', 'Outline_Number', 'Outline_Level']
                arquivo = pd.read_excel(ospath.join(self.dir, arq), engine='openpyxl', usecols=header, header=0)
            max_level = 0
            for i, lines in arquivo.iterrows():  # for usado para pegar o numero maximo de niveis
                level = lines[header[3]]  # nivel
                if level > max_level:
                    max_level = level
            print(f"O maior nivel é: {max_level}")
            all_dataframes = {}  # dicionario que vai guardar todos os dataframes
            for i in range(2, max_level + 1):  # for para separar de acordo com o nivel
                # começa do nivel 2
                all_dataframes[i] = {'Nome': [], 'Unique_id': [], 'Outline_Number': [], 'Level': [], 'Outline_Number2': []}  # cria um
                # dicionario para guardar os dados do dataframe
                for index, lines in arquivo.iterrows():  # percorre o arquivo
                    if lines[header[3]] == i:  # adiciona nos dataframes de cada nivel
                        split_numbers = re.sub(r'[.][0-9]+$', '', lines[header[2]])
                        all_dataframes[i]['Nome'].append(lines[header[0]])
                        all_dataframes[i]['Unique_id'].append(lines[header[1]])
                        all_dataframes[i]['Outline_Number'].append(lines[header[2]])
                        all_dataframes[i]['Outline_Number2'].append(split_numbers)
                        all_dataframes[i]['Level'].append(lines[header[3]])
                all_dataframes[i] = pd.DataFrame(all_dataframes[i])  # assim que o for terminar, pega o dicionario
                # criado a cima e transforma ele em dataframe
            all_dataframes_sep = []  # lista para guardar todos os dataframes separados
            for num_dfs in all_dataframes:
                uniques_numbers = all_dataframes[num_dfs]['Outline_Number2'].unique()  # pega os outline numbers 2 trun
                # cados
                for unique in uniques_numbers:
                    search_df = all_dataframes[num_dfs].query(f'Outline_Number2 == "{unique}"')  # pega o dataframe
                    # pelas uniques para separar eles
                    all_dataframes_sep.append(search_df)
            for df in all_dataframes_sep:  # percorre todos os dfs que estão na lista
                item_repeat = list(df['Nome'])  # transforma em lista
                df_no_repeat = list(df['Nome'].drop_duplicates())  # transforma em lista sem elementos repetidos
                for verif in df_no_repeat:
                    if item_repeat.count(verif) > 1:  # verifica se repete mais de 1 vez
                        search_id_repeat = df.query(f'Nome == "{verif}"')  # pesquisa no dataframe para poder pegar o unique id
                        for i, lines in search_id_repeat.iterrows():  # percorre os dfs da pesquisa
                            if lines['Nome'] in values_repeat['Nome']:  # se ja tiver adicionado no dict de repetidos passa reto
                                pass
                            else:  # se não tiver adicionado, adiciona aqui
                                values_repeat['Nome'].append(lines['Nome'])
                                values_repeat['Unique_id'].append(lines['Unique_id'])
            if values_repeat['Nome']:  # se tiver algo no dict é sinal que deu ruim
                return values_repeat
            else:  # se o dict tiver vazio sinal que TA PERFECTTTT
                print("Nada de errado encontrado, podemos proceder com o cadastro no banco")
                return 0

    def open_archs(self):
        """
        Método que pega a planilha, abre ela e separa os dados que precisamos"
        """
        datas_modifys = {'Nome': [], 'ID_Pai': [], 'Data_init': [], 'Data_Finish': [], 'Level': [], 'Trabalho': [],
                         'Peso': [], 'Status': [], 'Critic': [], 'Outline_Number': []}  # caso tenha algo modificado
        # fica guardado aqui para mostrar para o usuario as alterações
        if self.create_df_ferify() == 0:
            for arq in listdir(self.dir):
                try:  # tenta ler em pt
                    header = ['Nome', 'Início', 'Término', 'Crítica', 'Trabalho', 'Id_exclusiva',
                              'Predecessoras_c_identexclusiva', 'Sucessoras_com_ident_exclusiva',
                              'Número_da_estrutura_de_tópicos', 'Nível_da_estrutura_de_tópicos', 'Peso']
                    arquivo = pd.read_excel(ospath.join(self.dir, arq), engine='openpyxl', usecols=header, header=0)
                except ValueError:  # se não ler em portugues, vai ler em ingles
                    header = ['Task_Name', 'Start_Date', 'Finish_Date', 'Critical', 'Scheduled_Work', 'Unique_ID',
                              'Unique_ID_Predecessors', 'Unique_ID_Successors',
                              'Outline_Number', 'Outline_Level', 'Weight']
                    arquivo = pd.read_excel(ospath.join(self.dir, arq), engine='openpyxl', usecols=header, header=0)
                aux_id_daddy = {}
                cont = 0
                update = 0
                for i, lines in arquivo.iterrows():
                    cont = cont + 1
                    nome = lines[header[0]]  # unique id
                    date_init = self.transform_date_for_datetime(lines[header[1]]) - timedelta(hours=3)  # data de inicio
                    data_finish = self.transform_date_for_datetime(lines[header[2]]) - timedelta(hours=3)  # data de termino
                    critic = lines[header[3]]  # numero critica que vem do pj
                    search_only_nums_hours = re.findall(r'[0-9]+', lines[header[4]], flags=re.I)
                    hours = float("".join(search_only_nums_hours))
                    unique_id = lines[header[5]]  # unique id
                    outline_number = lines[header[8]]  # numeros de acordo com as hierarquias
                    level = lines[header[9]]  # nivel de cada atividade
                    peso = lines[header[10]]  # peso em porcentagem
                    aux_id_daddy[outline_number] = unique_id  # dicionario auxiliar para encontrar o id pai
                    if len(outline_number) > 1:  # se o outline number tiver mais doq 1 caractere
                        outline_number_id_daddy = re.sub(r'[.][0-9]+$', '', outline_number)  # pega o outline number do pai
                        id_daddy = aux_id_daddy[outline_number_id_daddy]  # pega o id do pai no dicionario auxiliar
                    else:  # se o outline number tiver somente 1 caractere
                        if int(outline_number) >= 1:  # verifica se esse numero é maior que 0
                            id_daddy = aux_id_daddy['0']  # se for pega o unique da atividade mãe
                        else:
                            id_daddy = None
                    # condições de verificação
                    if cont == 1:
                        search_register1 = TbPoolWave.objects.filter(tb_pow_name=nome)
                        if search_register1:  # se tiver, o programa vai verificar se tem att
                            update = 1
                        else:  # se não tiver ele só vai registrar normalmente
                            update = 0
                    if update == 0:
                        self.register_pool_wave(nome, date_init, data_finish, peso, critic, unique_id, outline_number,
                                                level, id_daddy, hours)
                    else:
                        print("Projeto ja presente no banco, verificando registro por registro")
                        self.verify_registers(nome, date_init, data_finish, peso, critic, unique_id, outline_number,
                                              level, id_daddy, hours, datas_modifys)
                        # cai aqui o metodo de atualização
                # acabando este for vai lidar com os dependentes
                print(datas_modifys)
                print("Lidando com dependentes")
                for i, lines in arquivo.iterrows():  # percorre o dataframe novamente para registrar os dependentes
                    unique_id = lines[header[5]]  # unique id
                    unique_id_pred = lines[header[6]]  # unique id dos predecessores
                    unique_id_sucess = lines[header[7]]  # unique id dos sucessores
                    #self.manipulating_ant_suc(unique_id_sucess, unique_id_pred, unique_id)
        else:
            print("Dados repetidos")
            print(pd.DataFrame(self.create_df_ferify()))

    def manipulating_ant_suc(self, id_sucess, id_pred, unique_id):
        """
        Método que pega os ids sucessores e antecessores e trata eles para cadastrar no banco
        """
        # tratamento dos ids sucessores
        print(f"Id da atividade: {unique_id}")
        print(f"Id Sucessor: {id_sucess}, Id ant: {id_pred}")
        validator_ids = re.compile(r'[0-9]+([fsti]{2})?([+|-])?([0-9]+)?([a-z]+)?$', flags=re.I)  # verificador dos ids em regex
        try:
            all_ids_sucess = id_sucess.split(';')  # separa os ids que estão unidos por ";"
            for id_su in all_ids_sucess:  # percorre todos os ids separados
                match_sucess = validator_ids.match(str(id_su))
                print(id_su)
                if match_sucess:  # se o id der match
                    print("Passou no verificador")
                    verify_only_num = re.compile(r'[0-9]+$', flags=re.I)  # regex para somente o numero
                    verify_num_str = re.compile(r'[0-9]+[fsti]{2}$', flags=re.I)  # regex para numeros e status
                    match_only_num = verify_only_num.match(id_su)
                    match_num_str = verify_num_str.match(id_su)
                    if match_only_num:  # se der match so com numeros
                        print("Temos somente número\n")
                        # cadastrar aqui sem status
                        self.register_depend(unique_id, id_su, None, None, 'AFTER', None)
                    else:
                        search_stt = re.compile(r'[fsti]{2}', flags=re.I)
                        status2 = ""
                        if match_num_str:  # se der match com numeros e letras
                            print("Temos numeros com status")
                            search = search_stt.findall(id_su)  # pega o status da variavel
                            pick_only_num = re.sub(r'[fsti]{2}', '', id_su, flags=re.I)  # pega somente o número
                            if search[0] == 'FF' or search[0] == 'TT':
                                status2 = "FF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'FS' or search[0] == 'TI':
                                status2 = "FS"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SF' or search[0] == 'IT':
                                status2 = "SF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SS' or search[0] == 'II':
                                status2 = "SS"
                                print(f"Status 2 {status2}\n")
                            # cadastrar aqui com status e verificar qual o status
                            self.register_depend(unique_id, pick_only_num
                                                 , status2, None, 'AFTER', None)
                        else:  # se der match com soma de dias
                            print("Numero com somas de dias")
                            search = search_stt.findall(id_su)  # pega o status da variavel
                            verify_days = re.findall(r'[0-9]+[a-z]+$', id_su, flags=re.I)
                            search_only_days = re.findall(r'[0-9]+', verify_days[0], flags=re.I)
                            search_only_signal = re.findall(r'[+]|[-]$', id_su, flags=re.I)
                            if search_only_signal[0] == '+':
                                signal = 1
                            else:
                                signal = 0
                            status2 = ""
                            pick_only_num = re.sub(r'[fsti]{2}[+|-][0-9]+[a-z]+', '', id_su, flags=re.I)  # pega somente
                            # o número
                            print(f"Sinal {search_only_signal[0]}")
                            print(f'Quantidade de dias {search_only_days[0]}')
                            if search[0] == 'FF' or search[0] == 'TT':
                                status2 = "FF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'FS' or search[0] == 'TI':
                                status2 = "FS"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SF' or search[0] == 'IT':
                                status2 = "SF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SS' or search[0] == 'II':
                                status2 = "SS"
                                print(f"Status 2 {status2}\n")
                            # cadastrar aqui com status e verificar qual o status e pegar mais a soma de dias
                            self.register_depend(unique_id, pick_only_num, status2, int(search_only_days[0]), 'AFTER',
                                                 signal)
                else:  # se o id não der match com o parão
                    print("Ta fora do padrao\n")
        except AttributeError:
            print("ID sucessor é nan\n")
        # fim do tratamento dos ids sucessores

        # inicio do tratamento dos ids predecessores
        try:
            all_ids_pred = id_pred.split(';')  # separa os ids que estão unidos por ";"
            for id_pre in all_ids_pred:  # percorre todos os ids separados
                match_pred = validator_ids.match(str(id_pre))
                print(id_pre)
                if match_pred:  # se o id der match
                    print("Passou no verificador")
                    verify_only_num = re.compile(r'[0-9]+$', flags=re.I)  # regex para somente o numero
                    verify_num_str = re.compile(r'[0-9]+[fsti]{2}$', flags=re.I)  # regex para numeros e status
                    match_only_num = verify_only_num.match(id_pre)
                    match_num_str = verify_num_str.match(id_pre)
                    if match_only_num:  # se der match so com numeros
                        print("Temos somente número\n")
                        # cadastrar aqui sem status
                        self.register_depend(unique_id, id_pre, None, None, 'BEFORE', None)
                    else:
                        search_stt = re.compile(r'[fsti]{2}', flags=re.I)
                        status2 = ""
                        if match_num_str:  # se der match com numeros e letras
                            print("Temos numeros com status")
                            pick_only_num = re.sub(r'[fsti]{2}', '', id_pre, flags=re.I)  # pega somente o numero
                            search = search_stt.findall(id_pre)  # pega o status da variavel
                            if search[0] == 'FF' or search[0] == 'TT':
                                status2 = "FF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'FS' or search[0] == 'TI':
                                status2 = "FS"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SF' or search[0] == 'IT':
                                status2 = "SF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SS' or search[0] == 'II':
                                status2 = "SS"
                                print(f"Status 2 {status2}\n")
                            # cadastrar aqui com status e verificar qual o status
                            self.register_depend(unique_id, pick_only_num, status2, None, 'BEFORE', None)
                        else:  # se der match com soma de dias
                            print("Numero com somas de dias")
                            search = search_stt.findall(id_pre)  # pega o status da variavel
                            verify_days = re.findall(r'[0-9]+[a-z]+$', id_pre, flags=re.I)  # pega os dias junto com a
                            # ultima string
                            status2 = ""
                            search_only_days = re.findall(r'[0-9]+', verify_days[0], flags=re.I)
                            search_only_signal = re.findall(r'[+]|[-]$', id_pre, flags=re.I)
                            if search_only_signal[0] == '+':
                                signal = 1
                            else:
                                signal = 0
                            pick_only_num = re.sub(r'[fsti]{2}[+|-][0-9]+[a-z]+', '', id_pre, flags=re.I)  # pega
                            # somente o numero
                            print(f'Quantidade de dias {search_only_days[0]}')
                            print(f"Sinal {search_only_signal[0]}")
                            if search[0] == 'FF' or search[0] == 'TT':
                                status2 = "FF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'FS' or search[0] == 'TI':
                                status2 = "FS"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SF' or search[0] == 'IT':
                                status2 = "SF"
                                print(f"Status 2 {status2}\n")
                            elif search[0] == 'SS' or search[0] == 'II':
                                status2 = "SS"
                                print(f"Status 2 {status2}\n")
                            # cadastrar aqui com status e verificar qual o status e pegar mais a soma de dias
                            self.register_depend(unique_id, pick_only_num, status2, int(search_only_days[0]), 'BEFORE',
                                                 signal)
                else:
                    print("Ta fora do padrao\n")
        except AttributeError:
            print("ID predecessor é nan\n")
        # fim do tratamento dos ids predecessores

    def register_pool_wave(self, name, initial, final, peso, critical, unique_id, hierarchy, level, id_daddy, hours):
        """
        Método que cadastra os dados na TbPoolWave
        """
        try:
            if critical == 'Sim':
                num_critic = 1
            else:
                num_critic = 0

            if id_daddy == None:  # se o id pai vir como None cadastra sem ele
                register = TbPoolWave(tb_pow_name=name, tb_pow_initial_date=initial, tb_pow_final_date=final,
                                      tb_pow_weigth=peso, tb_pow_status='ATIVO', tb_pow_is_critical_path=num_critic,
                                      tb_pow_unique_id=unique_id, tb_pow_hierarchy=hierarchy, tb_pow_level=level,
                                      tb_pow_id_so=0, tb_pow_hour=hours)
                register.save()
            else:  # se o id pai vier certo
                search_id_daddy = TbPoolWave.objects.filter(tb_pow_unique_id=id_daddy)  # pesquisa o objeto de acordo com o unique id
                if not search_id_daddy:
                    print("Não encontramos nada da pesquisa")
                else:
                    id_daddy = search_id_daddy[0]  # pega o objeto
                    register = TbPoolWave(tb_pow_name=name, tb_pow_initial_date=initial, tb_pow_final_date=final,
                                          tb_pow_weigth=peso, tb_pow_status='ATIVO', tb_pow_is_critical_path=num_critic,
                                          tb_pow_unique_id=unique_id, tb_pow_hour=hours, tb_pow_hierarchy=hierarchy,
                                          tb_pow_level=level, tb_pow_id_pow=id_daddy, tb_pow_id_so=0)
                    register.save()
                    print("Cadastrado com sucesso")
        except IntegrityError:
            print("Ja ta no banco")

    def transform_date_for_datetime(self, data):
        """
        Método que transforma a data vinda como string para datetime
        """
        try:  # entra aqui para mandar a hora da forma correta pro banco
            day, month, year, hour = data.split(' ')  # desfragmenta a data toda
            hours, minutes = hour.split(':')  # desfragmenta a hora
            mes = self.month_string_to_number(month)  # passa o mes para inteiro
            data_finish = datetime(int(year), int(mes), int(day), int(hours), int(minutes))  # faz a data toda
            return data_finish
        except:  # cai aqui quando precisa fazer comparação com a do banco
            date, hours = data.split(' ')  # separa primeiro os dias das horas
            year, month, day = date.split('-')  # separa as datas
            hour, minute, second = hours.split(':')  # separa a hora
            data_finish = datetime(int(year), int(month), int(day), int(hour), int(minute), int(second))  # junta tudo
            return data_finish

    def month_string_to_number(self, string):
        # função que converte o mes literal em numeral.
        m = {
            'jan': 1,
            'feb': 2,
            'mar': 3,
            'apr': 4,
            'may': 5,
            'jun': 6,
            'jul': 7,
            'aug': 8,
            'sep': 9,
            'oct': 10,
            'nov': 11,
            'dec': 12}
        s = string.strip()[:3].lower()
        try:
            out = m[s]
            return out
        except:
            m = {
                'fev': 2,
                'abr': 4,
                'mai': 5,
                'ago': 8,
                'set': 9,
                'out': 10,
                'dez': 12,
            }
            s = string.strip()[:3].lower()
            out = m[s]
            return out

    def register_depend(self, unique_id, unique_id_depend, status_en, days, tipo, signal):
        """
        Método que registra os dados na tabela tb_pool_wave_dependency
        """
        search_fk_id_pow = TbPoolWave.objects.filter(tb_pow_unique_id=unique_id)  # atividade pertencente
        search_fk_id_pow_depend = TbPoolWave.objects.filter(tb_pow_unique_id=unique_id_depend)  # atividade dependente
        if not search_fk_id_pow or not search_fk_id_pow_depend:
            print("Não encontrou nenhum dos 2 objs")
        else:
            if not status_en:  # registrar quando vem somente o numero
                try:
                    register_only_unique_id = TbPoolWaveDependency(tb_powdep_id_pow=search_fk_id_pow[0],
                                                                   tb_powdep_id_pow_depend=search_fk_id_pow_depend[0],
                                                                   tb_powdep_type=tipo)
                    register_only_unique_id.save()
                except IntegrityError:
                    print("Deu ruim pq ja ta tendo esse reg no banco")
            else:
                search_fk_status = TbStatusDependency.objects.filter(tb_stde_name_en=status_en)  # pesquisa de id do stts
                if not search_fk_status:
                    print("Não encontramos id do status")
                else:
                    if not days:  # registra quando vem somente o numero com o status
                        try:
                            register_with_status = TbPoolWaveDependency(tb_powdep_id_pow=search_fk_id_pow[0],
                                                                        tb_powdep_id_pow_depend=search_fk_id_pow_depend[0],
                                                                        tb_powdep_type=tipo,
                                                                        tb_powdep_id_stde=search_fk_status[0])
                            register_with_status.save()
                        except IntegrityError:
                            print("Deu ruim pq ja ta tendo esse reg no banco")

                    else:  # registra quando tem status e soma de dias
                        try:
                            register_with_sum = TbPoolWaveDependency(tb_powdep_id_pow=search_fk_id_pow[0],
                                                                     tb_powdep_id_pow_depend=search_fk_id_pow_depend[0],
                                                                     tb_powdep_day=days, tb_powdep_signal=signal,
                                                                     tb_powdep_type=tipo,
                                                                     tb_powdep_id_stde=search_fk_status[0])
                            register_with_sum.save()
                        except IntegrityError:
                            print("Deu ruim pq ja ta tendo esse reg no banco")

    def verify_registers(self, name, initial, final, peso, critical, unique_id, hierarchy, level, id_daddy, hours, datas_modifys):
        """
        Método que vai verificando dado por dado para ver se não foi nada alterado
        """
        initial = initial + timedelta(hours=3)  # adiciona 3 horas a mais pois a hora vem errada
        final = final + timedelta(hours=3)  # adiciona 3 horas a mais pois a hora vem errada
        if critical == 'Sim':
            num_critic = 1
        else:
            num_critic = 0
        if unique_id == 0:  # se o unique id for = a 0 é pq é nome principal do proj
            search_per_nome = TbPoolWave.objects.filter(tb_pow_name=name)  # pesquisa o objeto pelo nome
            if search_per_nome:
                print("Temos este projetin")
                obj = search_per_nome[0]
                initial_db = self.transform_date_for_datetime(str(obj.tb_pow_initial_date).replace('+00:00', ''))
                # precisa reformular as horas para fazer a comparação certa
                final_db = self.transform_date_for_datetime(str(obj.tb_pow_final_date).replace('+00:00', ''))
                if initial_db != initial:
                    datas_modifys['Data_init'].append(f'{unique_id}-{initial}')
                    # manda pro logs, e cadastra da nova forma no banco
                if final_db != final:
                    datas_modifys['Data_Finish'].append(f'{unique_id}-{final}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_weigth != peso:
                    datas_modifys['Peso'].append(f'{unique_id}-{peso}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_status != 'ATIVO':
                    datas_modifys['Status'].append(f'{unique_id}-DESATIVO')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_is_critical_path != num_critic:
                    datas_modifys['Critic'].append(f'{unique_id}-{num_critic}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_hour != hours:
                    datas_modifys['Trabalho'].append(f'{unique_id}-{hours}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_hierarchy != hierarchy:
                    datas_modifys['Outline_Number'].append(f'{unique_id}-{hierarchy}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_level != level:
                    datas_modifys['Level'].append(f'{unique_id}-{level}')
                    # manda pro logs, e cadastra da nova forma no banco
        else:  # se não for zero são filhos e conseguimos localizar eles por unique id
            search_per_unique = TbPoolWave.objects.filter(tb_pow_unique_id=unique_id)  # pesquisa o objeto pelo unique id
            if search_per_unique:  # se encontrar verifica todos os outros atributos do obj
                print("Tamo tendo atividade com essa unique")
                obj = search_per_unique[0]
                search_id_daddy = TbPoolWave.objects.filter(tb_pow_unique_id=id_daddy)
                if search_id_daddy:
                    id_daddy = search_id_daddy[0]  # pega o objeto
                else:
                    print("Pau no id pai")
                initial_db = self.transform_date_for_datetime(str(obj.tb_pow_initial_date).replace('+00:00', ''))
                # precisa reformular as horas para fazer a comparação certa
                final_db = self.transform_date_for_datetime(str(obj.tb_pow_final_date).replace('+00:00', ''))
                if initial_db != initial:
                    datas_modifys['Data_init'].append(f'{unique_id}-{initial}')
                    # manda pro logs, e cadastra da nova forma no banco
                if final_db != final:
                    datas_modifys['Data_Finish'].append(f'{unique_id}-{final}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_weigth != peso:
                    datas_modifys['Peso'].append(f'{unique_id}-{peso}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_status != 'ATIVO':
                    datas_modifys['Status'].append(f'{unique_id}-DESATIVO')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_is_critical_path != num_critic:
                    datas_modifys['Critic'].append(f'{unique_id}-{num_critic}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_hour != hours:
                    datas_modifys['Trabalho'].append(f'{unique_id}-{hours}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_name != name:
                    datas_modifys['Nome'].append(f'{unique_id}-{name}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_id_pow != id_daddy:
                    datas_modifys['ID_Pai'].append(f'{unique_id}-{id_daddy}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_hierarchy != hierarchy:
                    datas_modifys['Outline_Number'].append(f'{unique_id}-{hierarchy}')
                    # manda pro logs, e cadastra da nova forma no banco
                if obj.tb_pow_level != level:
                    datas_modifys['Level'].append(f'{unique_id}-{level}')
                    # manda pro logs, e cadastra da nova forma no banco
            else:  # se não encontrar é pq editaram algum nome
                print("Algum unique id não encontrado")
                # manda pro logs, e cadastra da nova forma no banco

