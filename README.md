# 🧭 Regras de Criação de Branches e Commits

Este documento define o padrão de **nomenclatura de branches** e **boas práticas de commits** adotado pela equipe.  
O objetivo é garantir **organização, rastreabilidade e clareza** no histórico do projeto.

---

## 🪵 1. Regras para Criação de Branches

### 🔹 Padrão de nome

Todas as branches devem seguir o formato:

tipo_iniciais_dia_mes_ano__descricao

### 📘 Exemplos:

features_MCCD_05_11_2025__implementacao_login

bugfix_MCCD_05_11_2025__corrigir_erro_autenticacao


### 🔹 Tipos permitidos:

| Prefixo     | Uso recomendado |
|-------------|----------------|
| `features_` | Para novas funcionalidades, implementações e melhorias. |
| `bugfix_`   | Para correção de erros, falhas ou ajustes pontuais. |

### 🔹 Convenções adicionais:

- Utilize **apenas letras minúsculas** e **underscores (`_`)**, exceto as iniciais que devem ser maiúscula.
- Após data, usar dois **underscores.
- Evite acentos, espaços ou caracteres especiais.  
- A **descrição** deve ser curta e objetiva (até 6 palavras).  
- **Somente o líder técnico** deve criar novas branches.  
  - Desenvolvedores **não devem criar branches** diretamente.  
  - O fluxo de trabalho será controlado pelo líder, que informará qual branch utilizar.

---

## 🧾 2. Regras para Commits

Cada **tarefa** atribuída pelo líder técnico deve gerar **pelo menos um commit** contendo:

1. Uma descrição clara e formal do que foi feito.  
2. Pontuação correta e uso de português formal.  
3. Foco no **resultado da alteração**, não no processo.
4. Após o termino da atividade, uma nova branch deve ser criada.

### 🔹 Estrutura recomendada:

[Tipo de alteração] Descrição clara e completa.

### 🔹 Exemplos de mensagens de commit:

[Implementação] Adicionada a tela de autenticação com validação de credenciais.

[Correção] Ajustado o cálculo de imposto para evitar erro de arredondamento.

[Refatoração] Melhorada a estrutura da classe de conexão ao banco de dados.

[Documentação] Atualizado o README com instruções de instalação.


### 🔹 Boas práticas adicionais:

- Evite mensagens genéricas como “ajustes”, “update”, “mudanças”, etc.  
- Use o verbo **no particípio** (“adicionado”, “corrigido”, “implementado”).  
- Cada commit deve representar uma **unidade lógica de trabalho**.  
- Antes de commitar, **revise e teste o código**.  

---

## 🔄 3. Exemplo completo de fluxo

1. O líder cria a branch: feature_MCCD_05_11_2025__cadastro_de_usuarios
2. O desenvolvedor trabalha na task atribuída.
3. Após finalizar, cria o commit:  
[Implementação] Adicionada funcionalidade de cadastro de usuários com validação de email.
4. O commit é enviado para revisão.

---

## 🧩 4. Resumo rápido

| Item | Regra                         |
|------|-------------------------------|
| Prefixos de branch | `features_`, `bugfix_`        |
| Formato da branch | `tipo_iniciais_dia_mes_ano__descricao` |
| Idioma e tom | Português formal              |
| Pontuação | Obrigatória                   |
| Um commit por tarefa | ✅                             |
| Quem cria branch | Apenas o líder técnico        |
---
# EIA1 FERRAMENTAS 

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
* Para clonar execute o seguinte comando no Git Bash dentro do local citado acima: `git clone https://git.a1.ind.br/a1pro/eia1ferramentas.git`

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
C:\A1Fer\htdocs\a1pro\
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

* Criar pasta `logs` dentro de `C:\A1Fer\htdocs\a1pro\weba1\`

* Para rodar o servidor, no diretório `C:\A1Fer\htdocs\a1pro\weba1\` com a venv ativada execute o comando `python manage.py runserver`.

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

