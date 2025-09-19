# CLASSE QUE EXECUTA O CADASTRO NA TB_PDMS_PERSON
# AO EXECUTAR ELA SEU DIRETORIO PADRÃO É \\peroba\pdms\workhist
from os import path as ospath, listdir
from datetime import datetime
from a1hub.models import TbPdmsProject, TbPdmsStatus, TbPdmsPerson, TbPerson, TbLocalMap
from weba1.settings import host_glpi, password_glpi, user_glpi
from a1hub.defines import path_to_Y
from django.db import IntegrityError
from .pdms_pnc import RegisterTbPdmsRev
from pyodbc import connect
from celery import shared_task
#import matplotlib.pyplot as plt
#import numpy as np
#import cv2
import time
import os
import pandas as pd
from a1hub.utils import create_path
import base64
from django.db import connections
import io
import shutil


class DatasPdms:
    def __init__(self, diretorio):
        self.dir = diretorio  # diretorio onde esta localizado a pasta "Workhist"

    def open_arch(self):
        for paths in listdir(self.dir):  # percorre as pastas
            for arq in listdir(self.dir + '\\' + paths):  # percorre os arquivos
                arquivo = open(self.dir + '\\' + paths + '\\' + arq)  # abre cada arquivo
                for lines in arquivo.readlines():  # percorre cada linha de cada arquivo
                    lines = lines.replace("ï»¿", "").replace('Ã£', 'a').replace('Ã­-', 'i').replace('ÃƒÂ£','a')
                    print(lines + ": Linha")
                    try:
                        name, data_enter, save_work = lines.split(';')  # separação dos dados no arquivo
                    except:
                        continue
                    if name == 'a1' or name == 'A1' or 'curso' in name:
                        continue
                    data_session_enter = data_enter[15:]  # pega so da data da sesão entrada
                    data_save_work = save_work[9:]  # pega so da data da save work

                    #  Condição que define qual o id da tabela tb_pdms_status que vai ser
                    if save_work == '\n':
                        id_status = 1
                    else:
                        id_status = 2

                    # entra nessa condição quando save work n tem nada
                    if save_work == '\n':
                        try:
                            data_session_enter = self.transform_datetime_session_enter(data_session_enter)  # metodo que
                            # transforma a data pra datetime
                            search_id_person = TbPerson.objects.filter(
                                tb_per_id_ldap__contains=name)  # primeira pesquisa do id_person
                            if not search_id_person:  # se não encontrar nada faz a segunda pesquisa
                                try:
                                    nome, sobrenome = name.split('.')
                                    nome = nome.capitalize() + ' ' + sobrenome.capitalize()
                                    search_again = TbPerson.objects.filter(
                                        tb_per_name__contains=nome)  # faz a pesquisa pelo campo nome
                                    if not search_again:  # se não achar acaba
                                        continue
                                    else:
                                        id_person = search_again[0]
                                        search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                        fk_status = search_fk_status[0]
                                        search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                        if not search_fk_project:
                                            continue
                                        else:
                                            fk_project = search_fk_project[0]
                                            try:  # cadastrar dados na tabela
                                                register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                                  tb_pdms_person_id_project=fk_project,
                                                                                  tb_pdms_person_data=data_session_enter,
                                                                                  tb_pdms_person_id_person=id_person)
                                                register_tb_person.save()
                                            except IntegrityError:  # quando da erro
                                                continue
                                except ValueError:
                                    continue
                            else:
                                id_person = search_id_person[0]
                                search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                fk_status = search_fk_status[0]
                                search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                if not search_fk_project:
                                    continue
                                else:
                                    fk_project = search_fk_project[0]
                                    try:  # cadastrar dados na tabela
                                        register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                          tb_pdms_person_id_project=fk_project,
                                                                          tb_pdms_person_data=data_session_enter,
                                                                          tb_pdms_person_id_person=id_person)
                                        register_tb_person.save()
                                    except IntegrityError:  # quando da erro
                                        continue
                        except:
                            continue
                    # entra nessa condição quando existe o save work
                    else:
                        try:
                            data_save_work = self.transform_datetime_save_work(
                                data_save_work)  # metodo que transforma a data pra datetime
                            search_id_person = TbPerson.objects.filter(
                                tb_per_id_ldap__contains=name)  # primeira pesquisa do id_person
                            if not search_id_person:  # se não encontrar nada faz a segunda pesquisa
                                nome, sobrenome = name.split('.')
                                nome = nome.capitalize() + ' ' + sobrenome.capitalize()
                                search_again = TbPerson.objects.filter(
                                    tb_per_name__contains=nome)  # faz a pesquisa pelo campo nome
                                if not search_again:  # se não achar acaba
                                    continue
                                else:
                                    id_person = search_again[0]
                                    search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                    fk_status = search_fk_status[0]
                                    search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                    if not search_fk_project:
                                        continue
                                    else:
                                        fk_project = search_fk_project[0]
                                        try:  # cadastrar dados na tabela
                                            register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                              tb_pdms_person_id_project=fk_project,
                                                                              tb_pdms_person_data=data_save_work,
                                                                              tb_pdms_person_id_person=id_person)
                                            register_tb_person.save()
                                        except IntegrityError:  # quando da erro
                                            continue
                            else:
                                id_person = search_id_person[0]
                                search_fk_status = TbPdmsStatus.objects.filter(tb_pdms_status_id=id_status)
                                fk_status = search_fk_status[0]
                                search_fk_project = TbPdmsProject.objects.filter(tb_pdms_project_initials=paths)
                                if not search_fk_project:
                                    continue
                                else:
                                    fk_project = search_fk_project[0]
                                    try:  # cadastrar dados na tabela
                                        register_tb_person = TbPdmsPerson(tb_pdms_person_id_status=fk_status,
                                                                          tb_pdms_person_id_project=fk_project,
                                                                          tb_pdms_person_data=data_save_work,
                                                                          tb_pdms_person_id_person=id_person)
                                        register_tb_person.save()
                                    except IntegrityError:  # quando da erro
                                        continue
                        except:
                            continue

    def transform_datetime_session_enter(self, data_session_enter):
        """
        Método que transforma a data de entrada em datetime
        param data_session_enter: sessão entrada sem a formatação
        """
        dia_session_enter, mes_session_enter, ano_session_enter = data_session_enter.split('/')
        ano_session_enter, hora_session_enter = ano_session_enter.split(' ')
        hora_session_enter, minutos_session_enter = hora_session_enter.split(':')
        data_session_enter_final = datetime(int(ano_session_enter), int(mes_session_enter), int(dia_session_enter),
                                            int(hora_session_enter), int(minutos_session_enter))
        return data_session_enter_final

    def transform_datetime_save_work(self, data_save_work):
        """
        Método que transforma a data do save work em datetime
        param data_save_work: save work sem a formatação
        """
        dia_save_work, mes_save_work, ano_save_work = data_save_work.split('/')
        ano_save_work, hora_save_work = ano_save_work.split(' ')
        hora_save_work, minutos_save_work = hora_save_work.split(':')
        data_save_work_final = datetime(int(ano_save_work), int(mes_save_work), int(dia_save_work),
                                        int(hora_save_work), int(minutos_save_work))
        return data_save_work_final


@shared_task(bind=True, name='engenharia.exec_pdms_pnc')
def exec_pdms_pnc(self, *args, **kwargs):
    """
    Função que executa tudo que precisa ser executado para os dados do pdms pnc
    """
    obj_env_workhist = DatasPdms(path_to_Y)
    obj_env_workhist.open_arch()  # mandando pro banco todos os dados dos arquivos
    obj_exec_pnc = RegisterTbPdmsRev(path_to_Y)
    obj_exec_pnc.walk_dataframe()  # faz toda a magica de controlar as licenças
    return f'Cadastrado com sucesso Data: {datetime.now()}'


def match_and_draw(frame, template, threshold=0.8):
    import cv2
    import numpy as np
    result = cv2.matchTemplate(frame, template, cv2.TM_CCOEFF_NORMED)
    locations = np.where(result >= threshold)

    h, w = template.shape[:-1]

    for pt in zip(*locations[::-1]):
        cv2.rectangle(frame, pt, (pt[0] + w, pt[1] + h), (0, 255, 0), 2)

    return frame


def is_rect_unique(rect, retangulos_unicos, tolerance=5):
    for existing_rect in retangulos_unicos:
        # Verifica se as coordenadas são semelhantes dentro da tolerância
        if (
            abs(existing_rect[0] - rect[0]) <= tolerance and
            abs(existing_rect[1] - rect[1]) <= tolerance
        ):
            return False  # O retângulo é considerado duplicado

    return True  # O retângulo é considerado único


def detect_image(img_path, img_main, limiar=0.8, nivel_piso=1):
    """Detects image in the file."""
    # img_main = r'C:\A1fer\htdocs\a1ferramentas\weba1\static\models\1.png'
    # img_path = r'C:\A1fer\htdocs\a1ferramentas\weba1\static\models\chairs'

    # Cria pasta temporária
    # tmp = create_path()
    tmp = r'C:\A1fer\htdocs\a1ferramentas\weba1\static\models\chairsN' + img_path['level_select']

    # Exclui cada arquivo na lista
    if os.path.exists(tmp):
        try:
            # Iterar sobre os arquivos e subdiretórios no nível abaixo do diretório
            for item in os.listdir(tmp):
                item_path = os.path.join(tmp, item)

                # Verifica se é um diretório (subdiretório)
                if os.path.isdir(item_path):
                    # Remove subdiretório
                    shutil.rmtree(item_path)
                else:
                    # Remove arquivo
                    os.remove(item_path)

        except Exception as e:
            print(f"Erro ao remover o diretório {tmp}: {e}")
    else:
        # Criar o diretório se não existir
        os.makedirs(tmp)

    # Itera sobre cada arquivo no MultiValueDict
    for key, file in img_path.items():
        # Verifique se é um arquivo de imagem (opcional)
        if key.startswith('image'):
            # Constroi o caminho do arquivo temporário com a extensão .png
            temp_file_path = os.path.join(tmp, f"{key}.png")
            if key == 'imagem_proj':
                projeto_dir = os.path.join(tmp, 'projeto')
                os.makedirs(projeto_dir, exist_ok=True)  # Cria o diretório se não existir
                temp_file_path = os.path.join(projeto_dir, f"{key}.png")
                img_main = temp_file_path

            # Salva o conteúdo do arquivo na pasta temporária
            with open(temp_file_path, 'wb') as temp_file:
                temp_file.write(file.read())

    # Carrega a imagem do projeto
    import cv2
    import numpy as np
    planta_baixa = cv2.imread(img_main)

    # Inicializa a lista de retângulos
    retangulos = []

    # Inicializa um contador
    contador = 1

    # Inicializa um conjunto para armazenar retângulos únicos
    retangulos_unicos = set()

    for filename in os.listdir(tmp):
        if filename.endswith(".png") or filename.endswith(".jpg"):
            objeto_busca = cv2.imread(os.path.join(tmp, filename), cv2.IMREAD_GRAYSCALE)

            # Converte a imagem principal para tons de cinza
            planta_baixa_gray = cv2.cvtColor(planta_baixa, cv2.COLOR_BGR2GRAY)

            # Lista para armazenar as imagens
            # list_imagens = [objeto_busca]
            list_imagens = [objeto_busca, cv2.flip(objeto_busca, 1), cv2.flip(objeto_busca, 0), cv2.flip(objeto_busca, -1)]

            for index, imagem in enumerate(list_imagens):
                print(f'imagem {index} iniciada')
                start_time = time.time()

                # Realize a correspondência de modelo
                resultado = cv2.matchTemplate(planta_baixa_gray, imagem, cv2.TM_CCOEFF)

                # Busca limites de imagem
                min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(resultado)

                # Defina um limiar para identificar onde o símbolo corresponde
                size_limiar = max_val * limiar

                # Comprimento e altura do objeto
                w, h = imagem.shape[::-1]

                # Encontre onde o símbolo corresponde na imagem da planta baixa
                loc = np.where(resultado >= size_limiar)

                # Desenhe uma moldura em torno de cada correspondência
                for pt in zip(*loc[::-1]):
                    pt1 = (pt[0], pt[1])  # Coordenadas superiores esquerda
                    pt2 = (pt[0] + w, pt[1] + h)  # Coordenadas inferiores direita

                    # Verifica se o retângulo já foi adicionado
                    if is_rect_unique((pt1[0], pt1[1]), retangulos_unicos, 5):

                        # Adiciona o retângulo à lista de retângulos
                        retangulo_info = {
                            'level_select': 'N' + img_path['level_select'],
                            'x': pt1[0],
                            'y': pt1[1],
                            'width': w,
                            'height': h,
                            'main_width': planta_baixa_gray.shape[1],
                            'main_height': planta_baixa_gray.shape[0],
                        }

                        retangulos.append(retangulo_info)

                        # Adiciona o retângulo ao conjunto de retângulos únicos
                        # retangulos_unicos.add((pt1[0], pt1[1], w, h))
                        retangulos_unicos.add((pt1[0], pt1[1]))

                        # Desenha o retângulo na imagem
                        cv2.rectangle(planta_baixa, pt1, pt2, (255, 0, 0), 2)

                        # Adicione o valor do contador no centro do retângulo
                        texto_x = pt1[0] + int(w / 2) - 10  # Ajuste o valor 10 conforme necessário para centrar o texto
                        texto_y = pt1[1] - 5  # posição vertical do texto

                        # Adicione o valor do contador no topo do retângulo
                        cv2.putText(planta_baixa, str(contador), (texto_x, texto_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5,
                                    (0, 0, 255), 2)

                        # Incremente o contador para o próximo retângulo
                        contador += 1

                end_time = time.time()  # Marca o tempo de término
                elapsed_time = end_time - start_time  # Calcula o tempo decorrido

                print(f'imagem {index} percorrida. {elapsed_time} segundos, de {start_time} até: {end_time}')

    # Exiba a imagem com matplotlib
    # plt.figure(dpi=300)  # Ajuste o DPI conforme necessário
    # plt.imshow(cv2.cvtColor(planta_baixa, cv2.COLOR_BGR2RGB))
    # plt.show()

    # 1. Ordena a lista de dicionários com base nas chaves 'y' e 'x'
    retangulos_ordenados = sorted(retangulos, key=lambda r: (r['y'], r['x']))

    # 2. Adiciona a coluna 'contador' aos dicionários
    for i, retangulo in enumerate(retangulos_ordenados):
        retangulo['contador'] = i + 1  # Ajuste o índice inicial conforme necessário

    register_locals_map(retangulos_ordenados, 'recognize', nivel_piso=nivel_piso)

    # Converte a imagem para base64
    _, buffer = cv2.imencode('.png', planta_baixa)
    base64_image = base64.b64encode(buffer).decode('utf-8')

    return {'base64': base64_image, 'retangulos': retangulos}


def register_locals_map(retangulos, action, nivel_piso):
    """
    Função registra a localização dos retângulos reconhecidos
    """
    # Deleta todos os dados
    if action == 'recognize':
        TbLocalMap.objects.filter(tb_local_map_level=retangulos[0]['level_select']).delete()

    # Redefine o AUTO_INCREMENT
    # with connections['a1hub_db'].cursor() as cursor:
    #     cursor.execute(f"ALTER TABLE tb_local_map AUTO_INCREMENT = 1")

    # Percorre os retângulos encontrados
    for location in retangulos:
        # Busca Objeto com localizações
        obj_map = TbLocalMap.objects.filter(tb_local_map_level='N' + str(nivel_piso),
                                            tb_local_map_count=location['contador'],
                                            tb_local_map_pos_x=location['x'],
                                            tb_local_map_pos_y=location['y'],
                                            tb_local_map_width=location['width'],
                                            tb_local_map_height=location['height'],
                                            tb_local_map_main_width=location['main_width'],
                                            tb_local_map_main_height=location['main_height'])

        # Verifica se o objeto existe
        if obj_map.exists():
            obj_map = obj_map[0]
            obj_map.tb_local_map_level = 'N' + str(nivel_piso)
            obj_map.tb_local_map_count = location['contador']
            obj_map.tb_local_map_pos_x = location['x']
            obj_map.tb_local_map_pos_y = location['y']
            obj_map.tb_local_map_width = location['width']
            obj_map.tb_local_map_height = location['height']
            obj_map.tb_local_map_main_width = location['main_width']
            obj_map.tb_local_map_main_height = location['main_height']

        else:
            obj_map = TbLocalMap(tb_local_map_level='N' + str(nivel_piso),
                                 tb_local_map_count=location['contador'],
                                 tb_local_map_pos_x=location['x'],
                                 tb_local_map_pos_y=location['y'],
                                 tb_local_map_width=location['width'],
                                 tb_local_map_height=location['height'],
                                 tb_local_map_main_width=location['main_width'],
                                 tb_local_map_main_height=location['main_height'])
        obj_map.save()


def image_to_base64(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def obj_glpi_machine(ldap_user):
    """
    Função retorna DataFrame da query de ticket/chamados,
    titulo, usuário e data de abertura do chamado.
    """
    # Conecta ao banco de dados Carpo via ODBC
    conexao = connect(
        "DRIVER={MySQL ODBC 3.51 DRIVER};SERVER="+host_glpi+";DATABASE=glpi;USER="+user_glpi+";PASSWORD="+password_glpi)

    # Passa a Query necessária para a instrução de leitura
    df = pd.read_sql_query(f'''SELECT  
            u.name AS Nome,
            c.name AS Machine
        FROM glpi.glpi_computers AS c
        LEFT JOIN glpi.glpi_states AS s ON c.states_id=s.id
        LEFT JOIN glpi.glpi_users AS u ON c.users_id=u.id
        WHERE s.name LIKE '%Ativo%'
        AND u.name LIKE '%{ldap_user}%';''', conexao)  # Executa query Carpo
    conexao.close()  # Fecha a conexão
    return df
