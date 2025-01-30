from eletrica.integracao_comos import export_to_comos
import re
from celery import shared_task

@shared_task(bind=True, name='comos_a1pro.rotina_exportacao_comos')
def rotina_exportacao_comos():

    # Caminho correto do arquivo
    caminho_arquivo = r"C:\Temp\dicionario_aplicacao_comos_a1pro.txt"

    # Abrir o arquivo e ler as linhas
    with open(caminho_arquivo, "r", encoding="utf-8") as file:
        linhas = file.readlines()

    # Extrair os números usando regex
    lista_os = [int(re.search(r"OS-(\d+)", linha).group(1)) for linha in linhas if re.search(r"OS-(\d+)", linha)]

    for os in lista_os:
        export_to_comos(os)
