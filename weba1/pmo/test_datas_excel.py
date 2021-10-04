import pandas as pd
from os import path as ospath, listdir
import re
from .models import TbPoolWave, TbPoolWaveDependency, TbStatusDependency
from datetime import datetime
from django.db import IntegrityError

class A1WaveDatasInit:

    def __init__(self, repositorio):
        self.dir = repositorio  # pasta onde se localiza os arquivos excel que precisam ser abertos

    def open_arch(self):
        """
        Método que pega a planilha, abre ela e separa os dados que precisamos"
        """
        for arq in listdir(self.dir):
            arquivo = pd.read_excel(ospath.join(self.dir, arq), engine='openpyxl')
            aux_id_daddy = {}
            datas_old = {}
            for lines in arquivo.itertuples():
                nome = lines[1]  # unique id
                date_init = self.transform_date_for_datetime(lines[2])  # data de inicio
                data_finish = self.transform_date_for_datetime(lines[3])  # data de termino
                critic = lines[4]  # numero critica que vem do pj
                hours = lines[5]  # tempo de atividade
                unique_id = lines[6]  # unique id
                unique_id_pred = lines[7]  # unique id do antecessor
                unique_id_sucess = lines[8]  # unique id do sucessor
                outline_number = lines[9]  # numeros de acordo com as hierarquias
                level = lines[10]  # nivel de cada atividade
                peso = lines[11]  # peso em porcentagem
                aux_id_daddy[outline_number] = unique_id  # dicionario auxiliar para encontrar o id pai
                if len(outline_number) > 1:  # se o outline number tiver mais doq 1 caractere
                    outline_number_id_daddy = re.sub(r'[.][0-9]+$', '', outline_number)  # pega o outline number do pai
                    id_daddy = aux_id_daddy[outline_number_id_daddy]  # pega o id do pai no dicionario auxiliar
                else:  # se o outline number tiver somente 1 caractere
                    if int(outline_number) >= 1:  # verifica se esse numero é maior que 0
                        id_daddy = aux_id_daddy['0']  # se for pega o unique da atividade mãe
                        print(outline_number)
                        print("Filhos da principal")
                    else:
                        print("Atividade principal")
                        id_daddy = None
                #self.register_pool_wave(nome, date_init, data_finish, peso, critic, unique_id, outline_number, level, id_daddy)
                self.manipulating_ant_suc(unique_id_sucess, unique_id_pred, unique_id)


    def manipulating_ant_suc(self, id_sucess, id_pred, unique_id):
        """
        Método que pega os ids sucessores e antecessores e trata eles para cadastrar no banco
        """
        # tratamento dos ids sucessores
        print(f"Id da atividade: {unique_id}")
        print(f"Id Sucessor: {id_sucess}, Id ant: {id_pred}")
        validator_ids = re.compile(r'[0-9]+([fsti]{2})?([+])?([0-9]+)?(d+)?$', flags=re.I)  # verificador dos ids em regex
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
                    else:
                        search_stt = re.compile(r'[fsti]{2}', flags=re.I)
                        if match_num_str:  # se der match com numeros e letras
                            print("Temos numeros com status")
                            search = search_stt.findall(id_su)  # pega o status da variavel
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

                        else:  # se der match com soma de dias
                            print("Numero com somas de dias")
                            search = search_stt.findall(id_su)  # pega o status da variavel
                            verify_days = re.findall(r'[0-9]+[a-z]+$', id_su, flags=re.I)
                            search_only_days = re.findall(r'[0-9]+', verify_days[0], flags=re.I)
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
                    else:
                        search_stt = re.compile(r'[fsti]{2}', flags=re.I)
                        if match_num_str:  # se der match com numeros e letras
                            print("Temos numeros com status")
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
                        else:  # se der match com soma de dias
                            print("Numero com somas de dias")
                            search = search_stt.findall(id_pre)  # pega o status da variavel
                            verify_days = re.findall(r'[0-9]+[a-z]+$', id_pre, flags=re.I)  # pega os dias junto com a
                            search_only_days = re.findall(r'[0-9]+', verify_days[0], flags=re.I)
                            # ultima string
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
                else:
                    print("Ta fora do padrao\n")
        except AttributeError:
            print("ID predecessor é nan\n")
        # fim do tratamento dos ids predecessores

    def register_pool_wave(self, name, initial, final, peso, critical, unique_id, hierarchy, level, id_daddy):
        """
        Método que cadastra os dados na TbPoolWave
        """
        try:
            if critical == 'Sim':
                num_critic = 1
            else:
                num_critic = 0

            if id_daddy == None:  # se o id pai vir como None cadastra sem ele
                register = TbPoolWave(tb_pow_name=name, tb_pow_initial_date=initial, tb_pow_final_date=final, tb_pow_weigth=peso
                                      , tb_pow_status='ATIVO', tb_pow_is_critical_path=num_critic, tb_pow_unique_id=unique_id,
                                      tb_pow_hierarchy=hierarchy, tb_pow_level=level, tb_pow_id_so=0)
                register.save()
            else:  # se o id pai vier certo
                search_id_daddy = TbPoolWave.objects.filter(tb_pow_unique_id=id_daddy)  # pesquisa o objeto de acordo com o unique id
                print(search_id_daddy)
                search_id_daddy = search_id_daddy[0]  # pega o objeto
                id_daddy = search_id_daddy  # pega o id do objeto
                register = TbPoolWave(tb_pow_name=name, tb_pow_initial_date=initial, tb_pow_final_date=final,
                                      tb_pow_weigth=peso, tb_pow_status='ATIVO', tb_pow_is_critical_path=num_critic,
                                      tb_pow_unique_id=unique_id,
                                      tb_pow_hierarchy=hierarchy, tb_pow_level=level, tb_pow_id_pow=id_daddy, tb_pow_id_so=0)
                register.save()
        except IntegrityError:
            print("Plau")

    def transform_date_for_datetime(self, data):
        """
        Método que transforma a data vinda como string para datetime
        """
        day, month, year, hour = data.split(' ')  # desfragmenta a data toda
        hours, minutes = hour.split(':')  # desfragmenta a hora
        mes = self.month_string_to_number(month)  # passa o mes para inteiro
        data_finish = datetime(int(year), int(mes), int(day), int(hours), int(minutes))  # faz a data toda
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

    def register_depend(self, unique_id, unique_id_depend, status_pt, status_en, days, tipo, signal):
        search_fk_id_pow = TbPoolWave.objects.filter(tb_pow_unique_id=unique_id)  # atividade pertencente
        search_fk_id_pow_depend = TbPoolWave.objects.filter(tb_pow_unique_id=unique_id_depend)  # atividade dependente

        if not (status_pt or status_en) and not days:
            try:  # registrar quando vem somente o numero
                register_only_unique_id = TbPoolWaveDependency(tb_powdep_id_pow=search_fk_id_pow,
                                                               tb_powdep_id_pow_depend=search_fk_id_pow_depend,
                                                               tb_powdep_type=tipo)
                register_only_unique_id.save()
            except IntegrityError:
                print("Deu ruim pq ja ta tendo esse reg no banco")

        else:
            if not days:  # registra quando vem somente o numero com o status
                try:
                    # falta os inserts no banco para pegar o fk do status
                    register_with_status = TbPoolWaveDependency(tb_powdep_id_pow=search_fk_id_pow,
                                                                tb_powdep_id_pow_depend=search_fk_id_pow_depend
                                                               ,tb_powdep_type=tipo)
                    register_with_status.save()
                except IntegrityError:
                    print("Deu ruim pq ja ta tendo esse reg no banco")

            else:  # registra quando tem status e soma de dias
                try:
                    register_with_sum = TbPoolWaveDependency(tb_powdep_id_pow=search_fk_id_pow,
                                                             tb_powdep_id_pow_depend=search_fk_id_pow_depend
                                                             , tb_powdep_day=days, tb_powdep_signal=signal, tb_powdep_type=tipo)
                    register_with_sum.save()
                except IntegrityError:
                    print("Deu ruim pq ja ta tendo esse reg no banco")
