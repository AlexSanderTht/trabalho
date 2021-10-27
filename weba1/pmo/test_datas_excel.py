import pandas as pd
from os import path as ospath, listdir
from .models import TbPoolWave, TbPoolWaveDependency, TbStatusDependency, TbPoolWaveDependencyProject, \
    TbPoolWaveProject, TbPoolWaveLogs, TbPoolWaveDependencyLogs
from a1hub.models import TbServiceOrder
from datetime import datetime, timedelta
from django.db import IntegrityError
from django.db.models import Q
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
            for i in range(2, int(max_level) + 1):  # for para separar de acordo com o nivel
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
                all_datas_with_daddy = {'Nome': [], 'Inicio': [], 'Termino': [], 'Critic': [], 'Trabalho': [],
                                        'Unique_id': [], 'Peso': [], 'Outline_Number': [], 'Level': [],
                                        'Trunc': []}  # dict que vai virar o df
                datas_changed = {'Nome': {}, 'Inicio': {}, 'Fim': {}, 'Peso': {}, 'Wave': {}, 'Critic': {}, 'Trabalho': {},
                                 'Unique_id_pai': {}, 'Outline_number': {}, 'Level': {}, 'Dropado': {},
                                 'adicionado': {}}
                search_id_os = TbServiceOrder.objects.filter(tb_so_num=2121)
                obj_id_os = search_id_os[0]
                id_os = obj_id_os.pk
                for i, lines in arquivo.iterrows():  # percorre o arquivo para fazer o dataframe com uma coluna a mais
                    all_datas_with_daddy['Nome'].append(lines[header[0]])
                    all_datas_with_daddy['Inicio'].append(lines[header[1]])
                    all_datas_with_daddy['Termino'].append(lines[header[2]])
                    all_datas_with_daddy['Critic'].append(lines[header[3]])
                    all_datas_with_daddy['Trabalho'].append(lines[header[4]])
                    all_datas_with_daddy['Unique_id'].append(lines[header[5]])
                    all_datas_with_daddy['Peso'].append(lines[header[-1]])
                    all_datas_with_daddy['Outline_Number'].append(lines[header[8]])
                    all_datas_with_daddy['Level'].append(lines[header[9]])
                    if len(lines[header[8]]) > 1:
                        id_daddy = re.sub(r'[.][0-9]+$', '', lines[header[8]])
                    else:
                        if int(lines[header[8]]) >= 1:  # verifica se esse numero é maior que 0
                            id_daddy = '0'
                        else:
                            id_daddy = None
                    print(id_daddy)
                    all_datas_with_daddy['Trunc'].append(id_daddy)
                new_df = pd.DataFrame(all_datas_with_daddy)  # transforma o dict em df
                all_outlines = [lines for lines in arquivo[header[8]].unique()]  # pega todos os outline numbers
                separate_data = {}  # dicionario que vai mostrar as atividades e se elas tem filhas
                separate_data['Title'] = new_df.query(f'Level == "0"')  # pega somente o nome do projeto
                for out in all_outlines:  # percorre todos os outlines
                    search = new_df.query(f'Outline_Number == "{out}"')  # pega o unique id de acordo com o outline num
                    key = search['Unique_id']  # chave do dicionario que também é o id do pai
                    for i in key:
                        separate_data[i] = new_df.query(f'Trunc == "{out}"')  # pesquisa as filhas
                # removendo os dfs vazios
                for key in separate_data.copy():
                    if separate_data[key].empty:  # se tiver empty remove
                        separate_data.pop(key)
                not_wave = [key for key in separate_data]
                for key in separate_data.copy():  # percorre denovo para preparar os dados pra jogar pro banco
                    for i, lines in separate_data[key].iterrows():
                        outline_pai = lines['Trunc']
                        search_id_pai = new_df.query(f'Outline_Number == "{outline_pai}"')
                        uid_pai = search_id_pai['Unique_id']  # pega o unique id do pai
                        try:  # se der pra jogar pra inteiro não é None
                            uid_pai = int(uid_pai)
                        except TypeError:  # se der erro é pq é None
                            uid_pai = None
                        if lines['Unique_id'] in not_wave:  # verifica se a atividade está na lista de não onda
                            wave = 0  # se tiver n é onda
                        else:
                            wave = 1  # se não tiver é onda
                        initial_date = self.transform_date_for_datetime(lines['Inicio'])  # passa a data pra datetime
                        final_date = self.transform_date_for_datetime(lines['Termino'])  # --------
                        work = lines['Trabalho']  # pega ele aqui pra tirar o "H" na hora de cadastrar
                        self.register_pool_wave_project(lines['Nome'], initial_date, final_date, lines['Peso'],
                                                        lines['Critic'], lines['Unique_id'], lines['Outline_Number'],
                                                        lines['Level'], uid_pai, work[:-1], wave, id_os)  # registra
                    print("\n")
                print("Lidando com dependentes")
                for i, lines in arquivo.iterrows():  # percorre o dataframe novamente para registrar os dependentes
                    self.manipulating_ant_suc(lines[header[7]], lines[header[6]], lines[header[5]])
                if self.verif_proj(id_os) == 0:  # se for a primeira vez ja joga pra pool_wave (obs: ver a questão da aprovação)
                    self.tranf_datas_proj_for_wave(id_os)
                else:  # se for reinserção vai ter comparação dos dados
                    self.transf_datas_logs(id_os)  # copia os dados da pool wave para logs
                    self.alter_rev_pw(id_os)  # altera o numero de revisão ta pool wave
                    df_proj = pd.DataFrame(self.create_df_project(id_os))  # faz um dataframe com todos os dados ta tabela proj
                    df_db = pd.DataFrame(self.create_df_pw(id_os))  # faz um dataframe com todos os dados da tabela pool wave
                    self.verif_dfs(df_db, df_proj, datas_changed)  # verifica as diferenças entre os dfs
                    for key in datas_changed:  # percorre todas as chaves do dicionario de dados alterados
                        for keyzinha in datas_changed[key]:  # percorre as chaves filhas
                            if datas_changed[key][keyzinha]:  # se tiver algo dentro das chaves filhas
                                self.change_datas_db(key, keyzinha, datas_changed, df_proj, id_os)  # exec metodo de alterar dados
                            else:  # se tiver vazio tem nada pra fazer
                                pass
                    self.drop_datas_proj(id_os)  # remove todos os dados da tabela de project
            print("Fim do cadastramento da exec do script")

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
                        self.register_depend_project(unique_id, id_su, None, None, 'AFTER', None)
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
                            self.register_depend_project(unique_id, pick_only_num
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
                            self.register_depend_project(unique_id, pick_only_num, status2, int(search_only_days[0]), 'AFTER',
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
                        self.register_depend_project(unique_id, id_pre, None, None, 'BEFORE', None)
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
                            self.register_depend_project(unique_id, pick_only_num, status2, None, 'BEFORE', None)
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
                            self.register_depend_project(unique_id, pick_only_num, status2, int(search_only_days[0]), 'BEFORE',
                                                 signal)
                else:
                    print("Ta fora do padrao\n")
        except AttributeError:
            print("ID predecessor é nan\n")
        # fim do tratamento dos ids predecessores

    def register_pool_wave_project(self, name, initial, final, peso, critical, unique_id, hierarchy, level, id_daddy, hours, wave, os):
        """
        Método que cadastra os dados na TbPoolWave
        """
        try:
            if critical == 'Sim':
                num_critic = 1
            else:
                num_critic = 0

            if id_daddy == None:  # se o id pai vir como None cadastra sem ele
                register = TbPoolWaveProject(tb_powp_id_so=os, tb_powp_name=name, tb_powp_initial_date=initial,
                                             tb_powp_final_date=final, tb_powp_weigth=peso, tb_powp_is_wave=wave,
                                             tb_powp_is_critical_path=num_critic, tb_powp_hour=hours,
                                             tb_powp_uid=unique_id,
                                             tb_powp_hierarchy=hierarchy, tb_powp_level=level)
                register.save()
            else:  # se o id pai vier certo
                register = TbPoolWaveProject(tb_powp_id_so=os, tb_powp_name=name, tb_powp_initial_date=initial,
                                             tb_powp_final_date=final, tb_powp_weigth=peso, tb_powp_is_wave=wave,
                                             tb_powp_is_critical_path=num_critic, tb_powp_hour=hours,
                                             tb_powp_uid=unique_id, tb_powp_uid_father=id_daddy,
                                             tb_powp_hierarchy=hierarchy, tb_powp_level=level)
                register.save()
                print("Cadastrado com sucesso")
        except IntegrityError:
            print("Ja ta no banco")

    def tranf_datas_proj_for_wave(self, os):
        """
        Método que transfere os dados de uma tabela para outra de acordo com a os
        """
        # transferencia de dados da pool wave
        search_poll_wave_per_os = TbPoolWaveProject.objects.filter(tb_powp_id_so=os)  # pesquisa todas as task dos projeto pela os
        if search_poll_wave_per_os:  # se encontrar da pesquisa
            for objs in search_poll_wave_per_os:  # percorre todos
                status = 'ATIVO'  # só mandando pela primeira vez vai como ativo
                search_id_pow = TbPoolWave.objects.filter(tb_pow_unique_id=objs.tb_powp_uid_father)  # pesquisa a atividade pai
                if not search_id_pow:  # se não tiver pai cadastra sem ele
                    print("Ta sem pai")
                    try:
                        reg_transf = TbPoolWave(tb_pow_id_so=objs.tb_powp_id_so,
                                                tb_pow_name=objs.tb_powp_name, tb_pow_initial_date=objs.tb_powp_initial_date
                                                , tb_pow_final_date=objs.tb_powp_final_date,
                                                tb_pow_weigth=objs.tb_powp_weigth, tb_pow_status=status,
                                                tb_pow_is_wave=objs.tb_powp_is_wave,
                                                tb_pow_is_critical_path=objs.tb_powp_is_critical_path,
                                                tb_pow_hour=objs.tb_powp_hour, tb_pow_unique_id=objs.tb_powp_uid,
                                                tb_pow_hierarchy=objs.tb_powp_hierarchy, tb_pow_level=objs.tb_powp_level,
                                                tb_pow_rev=1)
                        reg_transf.save()
                    except IntegrityError:
                        print("Ja temos no banco")
                else:  # se tiver cadastra com ele
                    try:
                        reg_transf = TbPoolWave(tb_pow_id_pow=search_id_pow[0], tb_pow_id_so=objs.tb_powp_id_so,
                                                tb_pow_name=objs.tb_powp_name, tb_pow_initial_date=objs.tb_powp_initial_date
                                                , tb_pow_final_date=objs.tb_powp_final_date,
                                                tb_pow_weigth=objs.tb_powp_weigth, tb_pow_status=status,
                                                tb_pow_is_wave=objs.tb_powp_is_wave,
                                                tb_pow_is_critical_path=objs.tb_powp_is_critical_path,
                                                tb_pow_hour=objs.tb_powp_hour, tb_pow_unique_id=objs.tb_powp_uid,
                                                tb_pow_hierarchy=objs.tb_powp_hierarchy, tb_pow_level=objs.tb_powp_level,
                                                tb_pow_rev=1)
                        reg_transf.save()
                    except IntegrityError:
                        print("Ja temos no banco")
                print("Deletando")  # dps de usar o objeto, não precisamos mais dele, só deletar
                objs.delete()
        else:
            print("Nada encontrado")
        # fim da transferencia da pool wave

        search_depend_per_os = TbPoolWave.objects.filter(tb_pow_id_so=os)  # pesquisa na pool wave todas as atividades pela OS
        if search_depend_per_os:  # se encontrar
            for objs in search_depend_per_os:  # percorre todos
                search_depend = TbPoolWaveDependencyProject.objects.filter(tb_powdpr_uid=objs.tb_pow_unique_id)  # pesquisa se a atividade tem algum dependente
                if search_depend:  # se tiver
                    for dep in search_depend:  # percorre eles pois a atividade pode ter mais de uma dependente
                        search_id_poow = TbPoolWave.objects.filter(tb_pow_unique_id=dep.tb_powdpr_uid)  # pega a atividade pertencente
                        search_id_poow_depend = TbPoolWave.objects.filter(tb_pow_unique_id=dep.tb_powdpr_uid_depend)  # pega a dependente dela
                        if not search_id_poow or not search_id_poow_depend:  # se não encontrar nenhuma das 2 pesquisas acima da pau
                            print("Alguma das 2 pesquisas não foi localizada")
                            print(search_id_poow, search_id_poow_depend)
                            print(dep.tb_powdpr_uid, dep.tb_powdpr_uid_depend)
                            break
                        else:  # se encontrar cadastra
                            reg_transf_dep = TbPoolWaveDependency(tb_powdep_id_pow=search_id_poow[0],
                                                                  tb_powdep_id_pow_depend=search_id_poow_depend[0],
                                                                  tb_powdep_id_stde=dep.tb_powdpr_id_stde,
                                                                  tb_powdep_day=dep.tb_powdpr_day,
                                                                  tb_powdep_signal=dep.tb_powdpr_signal,
                                                                  tb_powdep_type=dep.tb_powdpr_type, tb_powdep_rev=1)
                            reg_transf_dep.save()
                        dep.delete()  # depois de cadastrar pode deletar
                else:
                    print("Essa atividade não tem dependentes")
        else:
            print("Nenhum objeto relacionado a essa OS na pool wave")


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
            try:
                hours = hours.replace('+00:00', '')
                hour, minute, second = hours.split(':')  # separa a hora
                data_finish = datetime(int(year), int(month), int(day), int(hour), int(minute), int(second))  # junta tudo
                return data_finish
            except:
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

    def register_depend_project(self, unique_id, unique_id_depend, status_en, days, tipo, signal):
        """
        Método que registra os dados na tabela tb_pool_wave_dependency
        """
        if not status_en:  # registrar quando vem somente o numero
            try:
                register_only_unique_id = TbPoolWaveDependencyProject(tb_powdpr_uid=unique_id,
                                                                      tb_powdpr_uid_depend=unique_id_depend,
                                                                      tb_powdpr_type=tipo)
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
                        register_with_status = TbPoolWaveDependencyProject(tb_powdpr_uid=unique_id,
                                                                           tb_powdpr_uid_depend=unique_id_depend,
                                                                           tb_powdpr_type=tipo,
                                                                           tb_powdpr_id_stde=search_fk_status[0])
                        register_with_status.save()
                    except IntegrityError:
                        print("Deu ruim pq ja ta tendo esse reg no banco")

                else:  # registra quando tem status e soma de dias
                    try:
                        register_with_sum = TbPoolWaveDependencyProject(tb_powdpr_uid=unique_id,
                                                                        tb_powdpr_uid_depend=unique_id_depend,
                                                                        tb_powdpr_type=tipo,
                                                                        tb_powdpr_id_stde=search_fk_status[0],
                                                                        tb_powdpr_day=days, tb_powdpr_signal=signal)
                        register_with_sum.save()
                    except IntegrityError:
                        print("Deu ruim pq ja ta tendo esse reg no banco")

    def verif_proj(self, os):
        """
        Método que verifica se o projeto está no banco
        """
        search_name_proj = TbPoolWave.objects.filter(Q(tb_pow_id_so=os), Q(tb_pow_level=0))
        if search_name_proj:
            return search_name_proj[0]
        else:
            return 0

    def create_df_project(self, os):
        """
        Método que cria um dataframe com todos os registros da tb_pool_wave_project de acordo com a OS
        """
        df_pj = {'Nome': [], 'Inicio': [], 'Fim': [], 'Peso': [], 'Wave': [], 'Critic': [], 'Trabalho': [],
                 'Unique_id': [], 'Unique_id_pai': [], 'Outline_number': [], 'Level': []}
        pick_datas_for_df = TbPoolWaveProject.objects.filter(tb_powp_id_so=os)
        for obj in pick_datas_for_df:
            if not obj.tb_powp_uid_father:
                id_pai = None
            else:
                id_pai = obj.tb_powp_uid_father
            df_pj['Nome'].append(obj.tb_powp_name)
            df_pj['Inicio'].append(obj.tb_powp_initial_date)
            df_pj['Fim'].append(obj.tb_powp_final_date)
            df_pj['Peso'].append(obj.tb_powp_weigth)
            df_pj['Wave'].append(obj.tb_powp_is_wave)
            df_pj['Critic'].append(obj.tb_powp_is_critical_path)
            df_pj['Trabalho'].append(obj.tb_powp_hour)
            df_pj['Unique_id'].append(obj.tb_powp_uid)
            df_pj['Unique_id_pai'].append(id_pai)
            df_pj['Outline_number'].append(obj.tb_powp_hierarchy)
            df_pj['Level'].append(obj.tb_powp_level)
        return df_pj

    def create_df_pw(self, os):
        """
        Método que cria um dataframe com todos os registros da tb_pool_wave de acordo com a OS
        """
        df_pw = {'Nome': [], 'Inicio': [], 'Fim': [], 'Peso': [], 'Wave': [], 'Critic': [], 'Trabalho': [],
                 'Unique_id': [], 'Unique_id_pai': [], 'Outline_number': [], 'Level': []}
        pick_datas_for_df_pw = TbPoolWave.objects.filter(tb_pow_id_so=os)
        for obj in pick_datas_for_df_pw:
            obj_pai = obj.tb_pow_id_pow
            try:  # tenta pegar o id do pai quando n é None
                unique_id_pai = obj_pai.tb_pow_unique_id
            except AttributeError:  # quando é None gera esse erro sendo tratado
                unique_id_pai = None
            df_pw['Nome'].append(obj.tb_pow_name)
            df_pw['Inicio'].append(obj.tb_pow_initial_date)
            df_pw['Fim'].append(obj.tb_pow_final_date)
            df_pw['Peso'].append(obj.tb_pow_weigth)
            df_pw['Wave'].append(obj.tb_pow_is_wave)
            df_pw['Critic'].append(obj.tb_pow_is_critical_path)
            df_pw['Trabalho'].append(obj.tb_pow_hour)
            df_pw['Unique_id'].append(obj.tb_pow_unique_id)
            df_pw['Unique_id_pai'].append(unique_id_pai)
            df_pw['Outline_number'].append(obj.tb_pow_hierarchy)
            df_pw['Level'].append(obj.tb_pow_level)
        return df_pw

    def verif_dfs(self, df_db, df_pj, da):
        """
        Método que ve a diferença entre os 2 dfs
        """
        all_uniques_pj = [unique for unique in df_pj['Unique_id']]  # pega todos os uniques ids
        for i, lines_db in df_db.iterrows():  # percorre todas as linhas do df quem do banco
            unique_id_db = lines_db['Unique_id']  # unique id
            search_unique = df_pj.query(f'Unique_id == "{unique_id_db}"')  # pesquisa a unique no df do proj
            if search_unique.empty:  # se a pesquisa retornar vazia é pq foi excluido
                da['Dropado'][unique_id_db] = unique_id_db
            else:  # se encontrar algo da pesquisa, verifica coluna por coluna
                # passando pra datetime para a comparação ser certeira
                hours_db_init = self.transform_date_for_datetime(str(lines_db['Inicio']))
                hour_search_init = self.transform_date_for_datetime(str(self.transform_serie_for_string(search_unique['Inicio'])))
                hours_db_finish = self.transform_date_for_datetime(str(lines_db['Fim']))
                hour_search_finish = self.transform_date_for_datetime(str(self.transform_serie_for_string(search_unique['Fim'])))
                if str(lines_db['Nome']) != self.transform_serie_for_string(search_unique['Nome']):  # compara nomes
                    da['Nome'][unique_id_db] = self.transform_serie_for_string(search_unique['Nome'])
                if hours_db_init != hour_search_init:  # compara horas de inicio
                    da['Inicio'][unique_id_db] = hour_search_init
                if hours_db_finish != hour_search_finish:  # compara horas de finalização
                    da['Fim'][unique_id_db] = hour_search_finish
                if float(lines_db['Peso']) != float(self.transform_serie_for_string(search_unique['Peso'])):  # compara peso
                    da['Peso'][unique_id_db] = float(self.transform_serie_for_string(search_unique['Peso']))
                if int(lines_db['Wave']) != int(self.transform_serie_for_string(search_unique['Wave'])):  # compara Wave
                    da['Wave'][unique_id_db] = int(self.transform_serie_for_string(search_unique['Wave']))
                if int(lines_db['Critic']) != int(self.transform_serie_for_string(search_unique['Critic'])):  # compara critic
                    da['Critic'][unique_id_db] = int(self.transform_serie_for_string(search_unique['Critic']))
                if float(lines_db['Trabalho']) != float(self.transform_serie_for_string(search_unique['Trabalho'])):  # compara tempo de trabalho
                    da['Trabalho'][unique_id_db] = float(self.transform_serie_for_string(search_unique['Trabalho']))
                if str(lines_db['Unique_id_pai']) != str(self.transform_serie_for_string(search_unique['Unique_id_pai'])):  # compara o id do pai
                    da['Unique_id_pai'][unique_id_db] = str(self.transform_serie_for_string(search_unique['Unique_id_pai']))
                if str(lines_db['Outline_number']) != self.transform_serie_for_string(search_unique['Outline_number']):  # compara o outline_number
                    da['Outline_number'][unique_id_db] = self.transform_serie_for_string(search_unique['Outline_number'])
                if int(lines_db['Level']) != int(self.transform_serie_for_string(search_unique['Level'])):  # compara o level
                    da['Level'][unique_id_db] = int(self.transform_serie_for_string(search_unique['Level']))
                all_uniques_pj.remove(lines_db['Unique_id'])  # reomve da lista quando finaliza as verifs
        if all_uniques_pj:  # se sobrar algum unique id é pq foi adicionado uma task nova
            print(f"Adicionado {len(all_uniques_pj)} atividades.")
            for uniques in all_uniques_pj:  # percorre as tasks adicionadas
                search_task = df_pj.query(f'Unique_id == "{uniques}"')
                da['adicionado'][uniques] = self.transform_serie_for_string(search_task['Unique_id'])
        else:
            print("Nenhuma atividade nova adicionada")

    def transform_serie_for_string(self, serie):
        """
        Método que transforma a serie em string
        """
        strr = []
        for string in serie:
            strr.append(string)
        return strr[0]

    def change_datas_db(self, key, keyzinha, dc, df_pj, os):
        """
        Método que mexe com todos os dados alterados para mandar pro banco
        """

        if key == 'Nome':  # se a chave do dict for nome
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto pra atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_name = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Inicio':  # se a chave do dict for inicio
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto pra atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_initial_date = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Fim':  # se a chave do dict for fim
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_final_date = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Peso':  # se a chave do dict for peso
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_weigth = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Wave':  # se a chave do dict for wave
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_is_wave = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Critic':  # se a chave do dict for critic
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_is_critical_path = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Trabalho':  # se a chave do dict for trabalho
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_hour = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Unique_id_pai':  # se a chave do dict for unique_id_pai
            search_id_daddy = TbPoolWave.objects.filter(tb_pow_unique_id=dc[key][keyzinha])  # pesquisa para pegar o id pai
            id_pai = search_id_daddy[0]  # pegou
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_id_pow = id_pai  # atualiza
                obj.save()
        elif key == 'Outline_number':  # se a chave do dict for outline_number
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_hierarchy = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Level':  # se a chave do dict for level
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha)  # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_level = dc[key][keyzinha]  # atualiza
                obj.save()
        elif key == 'Dropado':  # se a chave do dict for dropado
            search_register_update = TbPoolWave.objects.filter(tb_pow_unique_id=keyzinha) # procura o objeto para atualizar
            if not search_register_update:
                print("Nada")
            else:
                obj = search_register_update[0]
                obj.tb_pow_status = 'INATIVO'  # só muda o status dela para desativo
                obj.save()
        else:  # ultima opção é de atividade nova adicionada
            search_in_df_pj = df_pj.query(f'Unique_id == "{dc[key][keyzinha]}"')  # pesquisa o registro no df de proj com o unique id
            unique_id_pai = self.transform_serie_for_string(search_in_df_pj['Unique_id_pai'])  # transforma campo em str
            search_id_daddy = TbPoolWave.objects.filter(tb_pow_unique_id=unique_id_pai)  # pesquisa o objeto do id pai para mandar pro banco
            id_pai = search_id_daddy[0]
            date_init = self.transform_date_for_datetime(str(self.transform_serie_for_string(search_in_df_pj['Inicio'])))  # transforma em datetime
            date_finish = self.transform_date_for_datetime(str(self.transform_serie_for_string(search_in_df_pj['Fim'])))  # transforma em datetime
            obj_rev = self.verif_proj(os)  # pega so o numero da revisão do projeto para por junto na hora de inserir a nova atividade
            # registra a nova atividade no bancão
            register_new_task = TbPoolWave(tb_pow_id_so=os, tb_pow_id_pow=id_pai,
                                           tb_pow_name=self.transform_serie_for_string(search_in_df_pj['Nome']),
                                           tb_pow_initial_date=date_init, tb_pow_final_date=date_finish,
                                           tb_pow_weigth=self.transform_serie_for_string(search_in_df_pj['Peso']),
                                           tb_pow_status='ATIVO',
                                           tb_pow_is_critical_path=float(self.transform_serie_for_string(search_in_df_pj['Critic'])),
                                           tb_pow_hour=float(self.transform_serie_for_string(search_in_df_pj['Trabalho'])),
                                           tb_pow_unique_id=self.transform_serie_for_string(search_in_df_pj['Unique_id']),
                                           tb_pow_hierarchy=self.transform_serie_for_string(search_in_df_pj['Outline_number']),
                                           tb_pow_level=int(self.transform_serie_for_string(search_in_df_pj['Level'])),
                                           tb_pow_is_wave=int(self.transform_serie_for_string(search_in_df_pj['Wave'])),
                                           tb_pow_rev=obj_rev.tb_pow_rev)
            register_new_task.save()

    def transf_datas_logs(self, os):
        """
        Verifica se tem algo relacionado aquela OS na tabela de logs, se tiver deleta e salva, se não tiver so salva
        """
        search_logs_if_exists = TbPoolWaveLogs.objects.filter(tb_powl_pow_id_so=os)  # pesquisa se tem algo relacionado aquela OS
        if search_logs_if_exists:  # se tiver
            print("Ja tem logs desse proj")
            for objs_pw in search_logs_if_exists:  # percorre todos os objetos encontrados
                search_dep = TbPoolWaveDependencyLogs.objects.filter(tb_pwdl_powdep_pow_id=objs_pw.tb_powl_pow_id)  # pesquisa se o obj tem dependentes
                if search_dep:  # se tiver dependentes
                    for obj_depend in search_dep:  # percorre todos
                        obj_depend.delete()  # deleta
                else:  # se não tiver, faz nada
                    print("Esse objeto não tem dependente")
                objs_pw.delete()  # deleta o obj pai
        else:  # se não tiver nada relacionado ao numero da OS
            print("Tem não")

        search_proj_per_os = TbPoolWave.objects.filter(tb_pow_id_so=os)  # pesquisa todos os registro com essa OS
        if search_proj_per_os:  # se achar faz o que precisa
            for obj in search_proj_per_os:
                try:  # Tenta assim
                    fk = obj.tb_pow_id_pow.pk
                except AttributeError:  # se der erro vira None
                    fk = None
                register_pw_logs = TbPoolWaveLogs(tb_powl_pow_id=obj.tb_pow_id, tb_powl_pow_id_pow_id=fk,
                                                  tb_powl_pow_id_so=obj.tb_pow_id_so, tb_powl_pow_name=obj.tb_pow_name,
                                                  tb_powl_pow_initial_date=obj.tb_pow_initial_date,
                                                  tb_powl_pow_final_date=obj.tb_pow_final_date,
                                                  tb_powl_pow_weigth=obj.tb_pow_weigth, tb_powl_pow_status=obj.tb_pow_status,
                                                  tb_powl_pow_is_wave=obj.tb_pow_is_wave,
                                                  tb_powl_pow_is_critical_path=obj.tb_pow_is_critical_path,
                                                  tb_powl_pow_hour=obj.tb_pow_hour,
                                                  tb_powl_pow_unique_id=obj.tb_pow_unique_id,
                                                  tb_powl_pow_hierarchy=obj.tb_pow_hierarchy,
                                                  tb_powl_pow_level=obj.tb_pow_level, tb_powl_rev=obj.tb_pow_rev)
                register_pw_logs.save()
                # registra os dados na logs
            for obj in search_proj_per_os:  # percorre dnv só que agora para mexer com os dependentes
                search_depend = TbPoolWaveDependency.objects.filter(tb_powdep_id_pow=obj)  # pesquisa os dependentes com esse objeto
                if search_depend:  # se encontrar algum dependente desse objeto
                    for obj_depend in search_depend:  # percorre os que encontrar
                        obj_powdep_pow_id = obj_depend.tb_powdep_id_pow  # pega aqui primeiro por conta das heranças
                        obj_powdep_pow_depend_id = obj_depend.tb_powdep_id_pow_depend  # pega aqui primeiro por conta das heranças
                        try:
                            obj_status = obj_depend.tb_powdep_id_stde.pk  # pega aqui primeiro por conta das heranças
                        except AttributeError:
                            obj_status = None
                        register_dep = TbPoolWaveDependencyLogs(
                            tb_pwdl_powdep_id=obj_depend.tb_powdep_id,
                            tb_pwdl_powdep_pow_id=obj_powdep_pow_id.tb_pow_id,
                            tb_pwdl_powdep_pow_depend_id=obj_powdep_pow_depend_id.tb_pow_id,
                            tb_pwdl_powdep_stde_id=obj_status,
                            tb_pwdl_powdep_day=obj_depend.tb_powdep_day,
                            tb_pwdl_powdep_signal=obj_depend.tb_powdep_signal,
                            tb_pwdl_powdep_type=obj_depend.tb_powdep_type,
                            tb_pwdl_rev=obj_depend.tb_powdep_rev)
                        register_dep.save()
                        # registra os dados na logs
                else:
                    print("Não temos dependentes")
        else:
            print("Não localizado nenhum registro com essa OS")

    def alter_rev_pw(self, os):
        """
        Método que aumenta o numero de rev dast tabelas
        """
        search_datas = TbPoolWave.objects.filter(tb_pow_id_so=os)  # pesquisa os registros pela os
        if search_datas:  # se encontrar
            for objs in search_datas:  # percorre eles
                objs.tb_pow_rev = int(objs.tb_pow_rev) + 1  # aumenta 1
                objs.save()
            for objs in search_datas:  # percorre dnv para mexer com os dependentes
                search_depend = TbPoolWaveDependency.objects.filter(tb_powdep_id_pow=objs)  # pesquisa os dependentes do objeto
                if search_depend:  # se tiver dependentes
                    for obj_dep in search_depend:  # percorre eles
                        obj_dep.tb_powdep_rev = int(obj_dep.tb_powdep_rev) + 1  # aumenta 1
                        obj_dep.save()
                else:
                    print("Não temos dependentes desse objeto")
        else:
            print("Não temos nada relacionado a ess OS")

    def drop_datas_proj(self, os):
        """
        Método que remove todos os dados da tabela project
        """
        search_datas = TbPoolWaveProject.objects.filter(tb_powp_id_so=os)
        if search_datas:  # se encontrar dados na pesquisa
            for obj_pw in search_datas:  # percorre todos os objetos do query set
                search_depends = TbPoolWaveDependencyProject.objects.filter(tb_powdpr_uid=obj_pw.tb_powp_uid)  # pesquisa se o objeto tem dependentes
                if search_depends:  # se tiver dependentes
                    for obj_depend in search_depends:  # percorre todos os dependentes
                        obj_depend.delete()  # deleta eles
                else:
                    print("Esse objeto não tem dependentes")
                obj_pw.delete()  # deleta o objeto pai também
        else:
            print("Não encontramos nada com essa OS")
