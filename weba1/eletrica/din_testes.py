



import os

def listar_arquivos(pasta):
    # Percorre todos os arquivos e subpastas dentro de 'pasta'
    for caminho_diretorio, subpastas, arquivos in os.walk(pasta):
        for arquivo in arquivos:
            caminho_completo = os.path.join(caminho_diretorio, arquivo)
            print(caminho_completo)

# Exemplo de uso
pasta = '/caminho/para/sua/pasta'
listar_arquivos(pasta)