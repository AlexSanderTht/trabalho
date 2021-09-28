from pandas import read_csv
from os import path as ospath, listdir
import re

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
                if len(outline_number) >= 3:  # condições para saber o id pai
                    if outline_number[-3] == '.':
                        id_daddy = aux_id_daddy[outline_number[:-3]]
                    else:
                        id_daddy = aux_id_daddy[outline_number[:-2]]
                else:
                    id_daddy = None
                name_task = lines[5]  # nome da task
                data_start = lines[6]  # data de inicio da task
                data_finish = lines[7]  # data de fim da task
                peso = lines[8]  # peso do task
                self.manipulating_ant_suc(unique_id_sucess, unique_id_pred)

    def manipulating_ant_suc(self, id_sucess, id_pred):
        # tratamento dos ids sucessores
        validator_ids = re.compile(r'[0-9]+([fsti]{2})?([+])?([0-9]+)?(d{1})?$', flags=re.I)  # verificador dos ids em regex
        try:
            all_ids_sucess = id_sucess.split(';')  # separa os ids que estão unidos por ;
            for id_su in all_ids_sucess:  # percorre todos os ids separados
                match_sucess = validator_ids.match(str(id_su))
                if match_sucess:  # se o id der match
                    print("Passou no verificador")
                    verify_only_num = re.compile(r'[0-9]+$', flags=re.I)  # regex para somente o numero
                    verify_num_str = re.compile(r'[0-9]+[fsti]{2}$', flags=re.I)  # regex para numeros e status
                    match_only_num = verify_only_num.match(id_su)
                    match_num_str = verify_num_str.match(id_su)
                    if match_only_num:  # se der match so com numeros
                        print("Temos somente número")
                        print(id_su)
                        # cadastrar aqui sem status
                    else:
                        search_stt = re.compile(r'[fsti]{2}', flags=re.I)
                        if match_num_str:  # se der match com numeros e letras
                            print("Temos numeros com status")
                            search = search_stt.findall(id_su)  # pega o status da variavel
                            # cadastrar aqui com status e verificar qual o status
                        else:  # se der match com soma de dias
                            print("Numero com somas de dias")
                            search = search_stt.findall(id_su)  # pega o status da variavel
                            # cadastrar aqui com status e verificar qual o status e pegar mais a soma de dias
                else:  # se o id não der match com o parão
                    print("Ta fora do padrao")
        except AttributeError:
            print("ID sucessor é nan")

        try:
            all_ids_pred = id_pred.split(';')
            for id_pre in all_ids_pred:
                match_pred = validator_ids.match(str(id_pre))
                if match_pred:
                    print("Passou no verificador")
                else:
                    print("Ta fora do padrao")
        except AttributeError:
            print("ID predecessor é nan")
        # fim do tratamento dos ids predecessores