import time
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from bs4 import BeautifulSoup
import pandas as pd

# Configuração do Selenium
selenium_service = Service(r'C:\Users\vinicius.santos.A1\Documents\jvs\geckodriver.exe')  # Caminho para o geckodriver
firefox_binary_path = r"C:\Program Files\Mozilla Firefox\firefox.exe"  # Substitua pelo caminho correto

options = webdriver.FirefoxOptions()
options.headless = True
options.binary_location = firefox_binary_path

driver = webdriver.Firefox(service=selenium_service, options=options)

# URL do site que você deseja extrair os dados
url = "https://www.ons.org.br/paginas/energia-agora/carga-e-geracao"

# Função para extrair os dados
def extrair_dados():
    # Navegar para a página
    driver.get(url)

    # Aguardar a atualização dos dados (por exemplo, 1 minuto)
    time.sleep(5)

    # Obter o conteúdo atualizado da página
    html_content = driver.page_source

    # Processar o conteúdo com o BeautifulSoup
    soup = BeautifulSoup(html_content, 'html.parser')

    # Extrair os dados desejados
    table_data = []
    rows = soup.select('DIV.chartmedia > DIV > DIV > DIV > DIV > TABLE > * > TR')

    for row in rows:
        column1 = row.select_one(':nth-child(1)').text
        column2 = row.select_one(':nth-child(2)').text
        table_data.append([column1, column2])

    # Fechar o navegador
    driver.quit()

    # Converter a lista de dados em um DataFrame
    df = pd.DataFrame(table_data, columns=["Column1", "Column2"])
    print(df)


# Chamada da função para extrair os dados
extrair_dados()
