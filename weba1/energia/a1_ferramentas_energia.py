from a1hub.models import TbServiceOrder
from .utils import cadastra_json, nomes_turbinas
from pyodbc import connect
from pandas import DataFrame, read_csv
from requests import post, get
from json import dumps
from io import BytesIO
from PyPDF2 import PdfFileWriter, PdfFileReader
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime
from os import path as ospath
from .models import TbGeradorLog


class A1EnergiaClass:
    """
    Classe para estruturar o aplicativo da energia, por meio dela será possível:
        - Criar relatórios em PDF utilizando dados da API [gera_relatorio_pdf()]
        - Receber Token de autenticação [self.get_token()]
        - Exportar dados em dataframes para o BI [self.rel_performance()]
        - Eliminar consultas manuais aos dados das turbinas [self.cons_api()]
    """

    def __init__(self):
        self.token = self.get_token()  # Cria para classe o token da API
        self.turbinas = nomes_turbinas()  # Recebe os nomes de todas as turbinas
        self.colm = ['reason', 'data', 'time', 'pkw', 'str1', 'str2', 'str3', 'str4', 'sdla', 'faseR', 'faseS', 'faseT',
                     'stmdt', 'stmtt', 'sthea', 'sphea', 'tmdg', 'stmtg', 'vibrac', 'hoper', 'kwh', 'serialturbina']
        a = self.cons_api('U:/save_test_url')

    def rel_performance(self):
        # Conf primeira conexao ao banco de dados DBBIEnergia
        conexao = connect("DRIVER={SQL Server};SERVER=192.168.0.202;DATABASE=DBBIEnergia;USER=sa;PASSWORD=kXVgH5YkA7z08OEqdwTU")  # Login powerbi ODBC connector
        cursor = conexao.cursor()  # Cria cursor de comunicação com o banco acima
        cursor.execute('''SELECT reason, data, time, pkw, str1, str2, str3, str4, sdla, faseR, faseS, faseT, stmdt, stmtt,
                          sthea, sphea, tmdg, stmtg, vibrac, hoper, kwh, serialturbina FROM dbo.LOG''')  # Executa query
        cons = cursor.fetchall()  # Recebe os dados após execução da query
        list_cons = [list(conv_tup) for conv_tup in cons]
        conexao.close()

        conv_tup = DataFrame(list_cons, columns=self.colm)
        return conv_tup

    def get_token(self):
        """
        Recebe o Token da API por meio dos métodos de autenticação
        @return: (str) Token a API, serve para autorizar requisições futuras
        """
        header = {'Comap-Key': '0321e62e7dab477283fbd8b52e7b5452'}  # Informa a chave Comap para API
        body = {'username': 'vinicius.vaz', 'password': 'Vvsa1energia'}  # Informa pelo corpo da requisição o usuário
        req = post('https://api.websupervisor.net/v1/authenticate', data=dumps(body), headers=header)  # Realiza post
        return req.json()['applicationToken']  # Retorna apenas o Token da requisição post acima, permitindo consultas

    def cons_api(self, path):
        """
        Essa função irá consultar a API em busca dos arquivos CSV de cada unidade de geradores
        @param path: (str) Caminho de salvamento/backup do arquivo, tem a função de criar a pasta e arquivo em questão
        @return: (tipo) retorna (variável), (para o que serve)
        """
        header = {'Token': self.token, 'Comap-Key': '0321e62e7dab477283fbd8b52e7b5452'}  # Informa as chaves para API
        req = get('https://api.websupervisor.net/v1/units', headers=header)  # Realiza get das unidades
        units = req.json()['units']  # Recebe as units cadastradas para aquele usuário + token
        # Cria dicionário com os ids e urls das units, 2 requisições por unidade
        unit_urls = {unit['name']: get(unit['url'].replace('info', 'values'), headers=header) for unit in units}
        for unit, response in unit_urls.items():
            r1 = get(response.url.replace('values', 'files'), headers=header, stream=True)  # Recebe os arquivos
            for file in r1.json()['files']:  # Para cada arquivo recebido na requisição
                dt_str = datetime.strftime(datetime.now(), "%d_%m_%Y__%H_%M_%S")  # É a data atual em forma de string
                n_arq = file['fileName']
                dt_gera = datetime.strptime(n_arq.split('_')[0], '%Y-%m-%d')  # Data de criação
                if (datetime.now() - dt_gera).days <= 3:  # Restringe para baixar apenas os arquivos mais recentes
                    arq = path + "/" + n_arq.replace(unit, f'{unit}_{dt_str}')
                    req_down = get(f'https://api.websupervisor.net/v1/units/{response.url.split("/")[-2]}/download/{n_arq}',
                                   headers=header)  #Requisição para download do arquivo
                    with open(arq, 'wb') as report:
                        report.write(req_down.content)
                    tb_turb_obj = cadastra_json(self.url_json_to_dict(response.json(), dt_gera, arq), 'TbTurbinas')
                    self.csv_to_dict(arq, tb_turb_obj.tb_turb_id)
                    break
            # Cadastra ou atualiza os dados da turbina em tempo real

    def csv_to_dict(self, csv_path, turbina):
        """
        Converte o CSV informado no caminho para um dicionário no formato da tb_gerador_log.
        @input csv_path: (str)
            Caminho do csv contendo os dados de log da turbina.
        @input turbina: (modelObject)
            Objeto retornado após cadastro ou atualização da turbina.
        @return dict_log: (dict)
            Dicionário com a query para cadastro
        """
        # Organiza os dados na série temporal na inversa
        df_dt = read_csv(csv_path, sep=';').drop(['No', 'VBat', 'BBTemp', 'D+', 'SBI1', 'SBO2'], axis=1).iloc[::-1]
        df_dt.insert(0, 'tb_ge_log_id_turb', [turbina.tb_turb_id for i in df_dt.iterrows()])
        # Cria dicionário com mapeamento dos campos
        dict_ex = {'tb_ge_log_data': ['Date'], 'tb_ge_log_part': ['Partid']}  # Exceções no mapeamento
        list_ex = ['tb_ge_log_id', 'tb_ge_log_serialturbina', 'tb_ge_log_id_turb']
        campos = [field.name for field in TbGeradorLog._meta.get_fields() if not(field.name in list_ex)]
        cl = lambda col: col.lower().replace('-', '').replace('ç', 'c').replace(' ', '')  # Formata a coluna
        fc = lambda campo: campo.split('_')[-1].lower()  # Formata o campo
        dict_rename = {cp: [col for col in df_dt.columns.to_list() if cl(col) == fc(cp)] for cp in campos}
        dict_rename.update(dict_ex)
        dict_rename = {val[0]: key for key, val in dict_rename.items()}  # Troca a ordem para renomear o dataframe

        df_dt.rename(columns=dict_rename, inplace=True)
        for dt in df_dt.iterrows():  # Gerar dicionário para cadastro na função cadastra Json
            dict_json = {val: dt[1][val] if not(type(dt[1][val]) == str and ',' in dt[1][val]) else int(dt[1][val].replace(',', '.')) for val in dict_rename.values()}

            cadastra_json(dict_rename, 'TbGeradorLog')

    def url_json_to_dict(self, json_obj, data_cr, arquivo):
        """
        Função que transforma os JSON recebidos pelos requests em dicionários para cadastro da função cadastra_json.
        @input json_obj: (dict)
            Objeto contendo os valores recebidos
        @input data_cr: (datetime)
            datetime de quando a turbina foi criada
        @return dict_obj: (dict)
            Será dicionário adaptado aos campos da tabela selecionada para cadastro
        """
        os_id = TbServiceOrder.objects.filter(json_obj['name'].split(']')[0].replace('[', '')).first.id()
        dict_obj = {'tb_turb_id_os': os_id, 'tb_turb_name': json_obj['name'], 'tb_turb_application': 'MINT',
                    'tb_turb_data': data_cr, 'tb_turb_appver': self.find_in_json(['Service Info', 'Version'], json_obj),
                    'tb_turb_sernum': self.find_in_json(['Serial number'], json_obj), 'tb_turb_filename': arquivo}
        return dict_obj

    def find_in_json(self, list_attr, json_obj):
        """
        Função que transforma os JSON recebidos pelos requests em dicionários para cadastro da função cadastra_json.
        @input list_attr: (dict)
            Lista dos atributos a procurar
        @input json_obj: (datetime)
            Objeto contendo os valores recebidos
        @return dict_json: (dict)
            Será dicionário adaptado aos campos da tabela selecionada
        """
        for val in json_obj['values']:  # Para cada valor no objeto de valores
            if val['name'] == list_attr[0] and type(val) == dict:  # Verifica se o nome do valor é igual ao 1° da lista
                if len(list_attr) > 1:
                    return val['value'][list_attr[1]]
                else:
                    return val['value']

    def gera_relatorio_pdf(self, save_path, dict_pos):
        """
        Função que transforma os dados recebidos em relatórios em formato PDF
        @param save_path: (str)
            Caminho interno no servidor para savamento do relatório
        @param dict_pos: (dict)
            Dicionário contendo os textos e suas respectivas posições, e.g.:
            {'Relatorio': [x1, y1], 'figura': [x2, y2, 'caminho da figura'], 'grafico': [x3, y3, 'caminho do grafico']}
        @return saved: (str)
            Caminho onde o relatório foi salvo, utilizado para retornar um download no front-end ou anexar ao e-mail
        """
        # Cria um modelo de PDF com o canvas no qual todos os dados serão inseridos
        packet = BytesIO()
        can = canvas.Canvas(packet, pagesize=letter)  # Cria imagem para sobrepor no documento
        can.beginText(9, 9)  # Ponto inicial de posicionamento das palavras
        can.setFont("Arial", 12)  # Fonte a ser utilizada

        for key in dict_pos.keys():
            if 'grafico' in key or 'figura' in key:
                can.drawImage(dict_pos[key][0], dict_pos[key][1], dict_pos[key][2])
            else:
                can.drawString(dict_pos[key][0], dict_pos[key][1], key)

        can.showPage()  # Gera página do canvas com os dados acima
        can.save()  # Salva as alterações no canvas

        # Move o cluster do pacote com os dados do canvas para formato PDF
        packet.seek(0)
        novo_pdf = PdfFileReader(packet)  # Cria novo pdf a partir dos dados salvos na memória
        template_dir = r'C:\Users\vinicius.santos\Documents\POWER BI\PERFORMANCE TURBOGERADOR 1.pdf'  # ospath.dirname(ospath.dirname(ospath.abspath(__file__)))
        pdf_template = PdfFileReader(open(template_dir + '', "rb"))  # Lê o arquivo template
        relatorio = PdfFileWriter()
        # Adiciona a camada com os dados do programa numa folha em branco
        template = pdf_template.getPage(0)
        template.mergePage(novo_pdf.getPage(0))
        relatorio.addPage(template)  # Adiciona a página do template no relatório
        # Cria o caminho + nome do arquivo do relatório
        arquivo = f'{save_path}/Relatorio_{datetime.strftime(datetime.now(), "%d_%m_%Y__%H_%M_%S")}.pdf'
        try:  # Tentando salvar
            salvar_em = open(arquivo, "wb")  # Abre uma instância com o arquivo
            relatorio.write(salvar_em)  # Escreve relatório na pasta
            salvar_em.close()  # Fecha instância
            # os.startfile(arquivo)  # Abre o arquivo no leitor padrão de PDF do sistema - apenas para teste
        except Exception as ex:
            return ex  # Mudar para raise exception

    def envia_email(self):
        pass
