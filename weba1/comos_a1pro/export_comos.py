from eletrica.integracao_comos import export_to_comos
import re
from celery import shared_task

#@shared_task(bind=True, name='comos_a1pro.rotina_exportacao_comos')
def rotina_exportacao_comos():

    # Caminho correto do arquivo
    caminho_arquivo = r"C:\Temp\dicionario_aplicacao_comos_a1pro.txt"

    # Abrir o arquivo e ler as linhas
    with open(caminho_arquivo, "r", encoding="utf-8") as file:
        linhas = file.readlines()

    # Inicializar uma lista para armazenar os números das OS
    lista_os = []

    # Iterar sobre as linhas do arquivo
    for linha in linhas:
        # Verificar se a linha começa com 'Include_OS='
        if linha.startswith('Include_OS='):
            # Remover o prefixo 'Include_OS=' e dividir a linha em partes separadas por vírgula
            partes = linha[len('Include_OS='):].strip().split(',')
            # Extrair os números das OS usando regex
            for parte in partes:
                match = re.search(r'OS-(\d+)', parte)
                if match:
                    lista_os.append(int(match.group(1)))

    for os in lista_os:
        export_to_comos(os)
