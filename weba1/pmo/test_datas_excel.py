from pandas import read_csv
from os import path as ospath, listdir
import re
from .models import TbPoolWave
from datetime import datetime

class A1WaveDatasInit:

    def __init__(self, repositorio):
        self.dir = repositorio  # pasta onde se localiza os arquivos excel que precisam ser abertos

    def open_arch(self):
        """
        Método que pega a planilha, abre ela e separa os dados que precisamos"
        """
        for arq in listdir(self.dir):
            arquivo = read_csv(ospath.join(self.dir, arq), encoding='utf-8', sep=";", error_bad_lines=True)
            arquivo_dropado = arquivo.drop(['ID', 'Duration', 'Baseline_Start', 'Baseline_Finish',
                                            'Percent_Avanço_Físico',
                                            'Percent_Complete', 'Percent_Avanço_Previsto', 'Predecessors', 'Successors',
                                            'Peso___entrada_de_dados_(Número1)'], axis=1)  # remove as colunas que não precisamos
            aux_id_daddy = {}
            for lines in arquivo_dropado.itertuples():
                unique_id = lines[1]  # unique id
                unique_id_pred = lines[2]  # unique id do predecessor
                unique_id_sucess = lines[3]  # unique id do sucessor
                outline_number = lines[4]  # numero referente a ordem da task
                aux_id_daddy[outline_number] = unique_id  # dicionario auxiliar para encontrar o id pai
                if len(outline_number) > 1:  # se o outline number tiver mais doq 1 caractere
                    outline_number_id_daddy = re.sub(r'[.][0-9]+$', '', outline_number)  # pega o outline number do pai
                    id_daddy = aux_id_daddy[outline_number_id_daddy]  # pega o id do pai no dicionario auxiliar
                else:  # se o outline number tiver somente 1 caractere
                    id_daddy = None
                name_task = lines[5]  # nome da task
                data_start = self.transform_date_for_datetime(lines[6])  # data de inicio da task
                data_finish = self.transform_date_for_datetime(lines[7])  # data de fim da task
                print(data_start)
                print(data_finish)
                peso = lines[8]  # peso do task
                #self.manipulating_ant_suc(unique_id_sucess, unique_id_pred)

    def manipulating_ant_suc(self, id_sucess, id_pred):
        """
        Método que pega os ids sucessores e antecessores e trata eles para cadastrar no banco
        """
        # tratamento dos ids sucessores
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
        if id_daddy == None:  # se o id pai vir como None cadastra sem ele
            register = TbPoolWave(tb_pow_name=name, tb_pow_initial_date=initial, tb_pow_final_date=final, tb_pow_weigth=peso
                                  , tb_pow_status='ATIVO', tb_pow_is_critical_path=critical, tb_pow_unique_id=unique_id,
                                  tb_pow_hierarchy=hierarchy, tb_pow_level=level)
            register.save()
        else:  # se o id pai vier certo
            search_id_daddy = TbPoolWave.objects.filter(tb_pow_unique_id=id_daddy)  # pesquisa o objeto de acordo com o unique id
            search_id_daddy = search_id_daddy[0]  # pega o objeto
            id_daddy = search_id_daddy.tb_pow_id  # pega o id do objeto
            register = TbPoolWave(tb_pow_name=name, tb_pow_initial_date=initial, tb_pow_final_date=final,
                                  tb_pow_weigth=peso, tb_pow_status='ATIVO', tb_pow_is_critical_path=critical,
                                  tb_pow_unique_id=unique_id,
                                  tb_pow_hierarchy=hierarchy, tb_pow_level=level, tb_pow_id_pow=id_daddy)
            register.save()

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
            raise ValueError('Not a month')
