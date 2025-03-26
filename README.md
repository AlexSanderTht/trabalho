# A1 FERRAMENTAS 

## Contém as ferramentas da A1 em uma plataforma Web 

O backend está sendo desenvolvido em python e a webframework utilizada é o django. 
O frontend está sendo feito com html, css, bootstrap e javascript.

Dentre as áreas beneficiadas pelas ferramentas, temos:

#### Ferramentas Gerais: 
    1. A1RevExcel: Ferramenta que compara planilhas de excel (incluindo abas), retornando o que mudou entre as revisões.
    2. A1RevPDF: Ferramenta para comparação de PDFs, evitando horas de profissionais comparando o que mudou de uma revisão para outra.

#### Ferramentas da Engenharia:
    1. A1Listas: Gera listas gerais, tendo como base queries do COMOS.
    2. A1MatList: Produz listas de materiais, por meio de templates específicos e queries do COMOS.
    3. A1Tip: Produz típicos construtivos em .DWG e Excel.
    4. ConvertDoc: Converte automáticamente documentos de engenharia, garantindo a integridade e segurança dos documentos da engenharia;
    
#### Ferramentas da Elétrica:
    1. A1PRO: Sistema de projetos elétricos, integrada com banco de dados e ferramentas de cálculos e dimensionamentos elétricos.
    
#### Ferramentas da Civil: Sistema de controle de atividades
    1. Atividades:
        a) Cadastrar Atividade: Permite ao usuário cadastrar atividades de Civil;
        b) Lista de Atividades: Lista as atividades gerais da equipe;
        c) Minhas Atividades: Lista apenas as atividades do colaborador logado na sessão; 
        
    2. Relatórios:
        a) Indicadores de Verificação (Geral): 
        b) Indicadores de verificação (Pessoal):
        c) Notas das atividades: Acesso às atividades do A1CIV;
        d) Progresso: Relatório de progresso da OS no A1CIV;
        
    3. Configurações:
        a) Gerenciar Ordens de Serviço: Gerenciamento de OS e LVEs do A1CIV
        b) LVEs:

#### Ferramentas da Flexibilidade:
    1. Apoio Técnico:
        a) Calculadora de vãos: Calculadora de vãos para o setor de flexibilidade;
        b) Calculadora de Liras: Calculadora de liras em linhas de tubulações desenvolvida ao setor de flexibilidade;
        c) Calculadora de Rigidez: Calculadora de rigidez cilindrica e esférica em sistemas de flexibilidade;
        d) Calculadora de Dilatação: Calculadora de dilatação térmica em sistemas de flexibilidade;
        f) Calculadora de Suporte: Calculadora de flexibilidade em suportes de tubulações;
        g) Calculadora de Vasos: Calculadora de vassos de pressão seus relatórios de flexibilidade;
        h) Calculadora de Vasos Externos: Calculadora de vassos de pressão externos e contempla relatórios detalhados de flexibilidade;
        
    2. Gerenciamento:
        a) Controle de Sistemas: Ferramenta para controle das tarefas do setor de flexibilidade - Uso interno.
        b) Requisições: Ferramenta para cadastro das pendências de flexibilidade - Uso interno;
        c) Cadastro de Sistemas: 
        d) Dashboards Flex: Ferramenta para controle dos dados do setor de flexibilidade, com consultas a diversas fontes de dados afim de gerar um relatório unificado integrador.
        
    3. Relatórios 3D:
        a) Pesquisar Sistemas: Ferramenta para pesquisa de sistemas de flexibilidade;
        b) Pesquisar Sistemas por Linha: Ferramenta para pesquisa de sistemas de flexibilidade;
        c) Pesquisar Sistemas por Suporte: Ferramenta para pesquisa de sistemas de flexibilidade;
        d) Upload de Sistemas: Ferramenta para upload de sistemas de flexibilidade;
        e) Definição de Suportes Primários: Permite configurar suportes primários;
    
#### Ferramentas da Documentação:
    1. A1ListDoc: Ferramenta voltada ao cadastro de documentos externos, provenientes de guias de remessas (GRs), executando diversas verificações para validar revisões, datas, disciplinas, etc...
    2. A1ListDoc DashBoards: Auxilia na visualização dos dados gerados pelo uso do ListDoc.
    3. A1RoboDoc: Verifica se as informações do documento estão conforme cadastro no greendocs.
    4. A1RoboDoc DashBoards: Auxilia na visualização dos dados gerados pelo uso do Robodoc, tem caráter de acesso da documentação e gerencial.
    5. A1Templates: Ferramenta utilizada pela documentação no mapeamento de templates de clientes.

#### A1Hub:
    1. Lançar WorkLoad: Ferramenta para lançamento de workloads do gestor aos integrantes de sua equipe.
    2. DashBoard WorkLoad: Visualização gráfica dos dados do usuário.

#### Manual:
    Apresenta os manuais das ferramentas descritas acima.

# Instalação

Python 3.8 -> baixar e instalar:
* https://www.python.org/downloads/release/python-380/

Pycharm -> baixar e instalar:
* https://www.jetbrains.com/pt-br/pycharm/download/#section=windows

Git -> baixar e instalar:
* https://git-scm.com/downloads

Mysql odbc 3.51 -> baixar e instalar:
* https://downloads.mysql.com/archives/c-odbc/
* Na pasta ``` P:\SEA\desenvolvimento\Requirements_A1fer ``` há esse pluging.

Redis -> Gerenciador de tarefas baixar ele no link:
* https://github.com/microsoftarchive/redis/releases/tag/win-3.0.504

Apache Lounge -> Baixar no link, descompactar e seguir as instruções no readme.txt (somente se precisar refazer no servidor)
* https://www.apachelounge.com/download/

Instalar Microsoft C++ Build Tools:
* https://visualstudio.microsoft.com/pt-br/visual-cpp-build-tools/

Clonar diretório do projeto.
* Criar uma pasta com o nome de "A1Fer" no seu Disco Local, e dentro dessa pasta criar outra pasta com o nome de "htdocs" que é o onde você ira clonar seu projeto.
* Para clonar execute o seguinte comando no Git Bash dentro do local citado acima: `git clone https://git.a1.ind.br/sea/a1ferramentas.git`

* Criar uma venv python executando o comando no diretório C:\A1Fer\:
```
py -3.8 -m venv venv
```
* Ativar a venv.

* Atualizar o pip para a versão 23.3:
```
python -m pip install --upgrade pip==23.3.1
```

* Ir para o diretório 
```
C:\A1Fer\htdocs\a1ferramentas\
```

* Após a criação e ativação da venv executar o comando:

```
pip install -r requirements.txt
```

**Se for exibida alguma linha vermelha de erro na instalação de alguma das bibliotecas, instale-a sozinha ao terminar o procedimento, se der ruim vai precisar contatar um senior em GIT.** 

* Para instalar uma biblioteca unicamente execute o comando: `pip intall <Nome da biblioteca>`

* Copiar todos os arquivos do diretório `P:\SEA\desenvolvimento\Requirements_A1fer` para a pasta `htdocs` do seu diretório do A1 Ferramentas, não copiar a pasta ``` nao copiar -  pasta de bat```.

* Copiar o conteúdo da pasta ``` nao copiar -  pasta de bat``` no mesmo nível do diretório `htdocs`.

* Setar as variáveis de ambiente `A1_HUB_BLOCK_ROBODOC`, `A1_HUB_ROBODOC_MAX_REQUEST`, `A1_HUB_DEBUG_EMAIL`, `A1_HUB_ENV`, `A1_HUB_HOST`, `A1_SECRET_KEY` e `ALLOWED_HOSTS`.

* Criar pasta `logs` dentro de `C:\A1Fer\htdocs\a1ferramentas\weba1\`

* Para rodar o servidor, no diretório `C:\A1Fer\htdocs\a1ferramentas\weba1\` com a venv ativada execute o comando `python manage.py runserver`.

* Para ligar o celery utilizar a bat `task.bat`.


# Configuração para o Servidor ( se caso precise criar do zero )

1. Decompacte o Apache no C:\ e entrar na pasta.
* Para iniciar o apache como serviço, rodar o comando no CMD: `bin\httpd.exe -k install`
* Para startar o serviço, rodar o comando no CMD:`httpd.exe -k start`
* Para pausar o serviço, rodar o comando no CMD: `httpd.exe -k stop`

2. Criar o arquivo `host.conf` no caminho: `C:\Apache24\conf\extra\`

3. Copiar o conteúdo do arquivo `httpd.conf.template` e colar no arquivo criado no passo anterior.
4. Executar o comando `mod_wsgi-express module-config` no CMD e compara as variáveis, se estiverem diferentes
substituir as do arquivo `host.conf`.
5. Editar o arquivo `https.conf` colocando o comando abaixo:
````
# Configuração do Host
Include conf/extra/host.conf
````
Agora no diretório do projeto `C:\a1review\review` executar os comandos:
```
Python manage.py collectstatic
```

Na pasta do apache rodar o comando no CMD `httpd.exe -k restart`

