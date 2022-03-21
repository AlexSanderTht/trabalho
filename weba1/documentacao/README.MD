# DOCUMENTAÇÃO

## Contém todas as ferramentas da documentação

### 1. ListDoc
Ferramenta voltada ao cadastro de documentos externos, provenientes de guias de remessas (GRs), executando diversas verificações para validar revisões, datas, disciplinas, etc...

#### Principais Funções/Métodos:
    (class) documentacao.a1ferramentas_a1listdoc.A1FerListDoc
    * Classe com todos os métodos que dão funcionalidade ao List Doc

    (method) A1FerListDoc.gera_ld()
    * Essa função gera uma LD com os dados provenientes da lista de documentos da ANDRITZ, com a formatação A1

    (method) A1FerListDoc.upload_lds()
    * Tal função realiza upload dos dois tipos de listas no greendocs, tanto as Novas quantos as com revisão letra em formato de LD
    
### 2. ListDoc(DashBoards)
Auxilia na visualização dos dados gerados pelo uso do ListDoc.

#### Principais Funções/Métodos:
    (def) documentacao.utils.dashboards_data()
    * Função que pega todos os dados que manda para o dashboard com os filtros selecionados.
### 3. RoboDoc
Verifica se as informações do documento estão conforme cadastro no greendocs.

#### Principais Funções/Métodos:
    (class) documentacao.a1ferramentas_a1robodoc.A1FerRoboDoc
    * Classe com todos os métodos que dão funcionalidade ao RoboDoc

    (method) A1FerRoboDoc.check_files()
    * Verifica os documentos que estão em pendência faz o download e verifica se as informações estão corretas, ao final retorna um relatório do que foi revisado.

    (method) A1FerRoboDoc.get_response()
    * Pega as informações do greendocs para o documento informado.

    (method) A1FerRoboDoc.get_text_error()
    * Faz uma varredura no dicionário fornecido verificando se cada valor está no texto, inclui o erro a lista caso o valor não seja encontrado.

    (method) A1FerRoboDoc.robodoc_emails()
    * Envia o email para o endereço informado com o texto passado.

    (method) A1FerRoboDoc.put_text()
    * Atualiza o campo de revisão da crítica.

    (method) A1FerRoboDoc.upload_files()
    * Aumenta o número da revisão e faz o upload do documento.

### 4. RoboDoc(DashBoards)
Auxilia na visualização dos dados gerados pelo uso do Robodoc, tem caráter de acesso da documentação e gerencial.

#### Principais Funções/Métodos:
    (def) documentacao.utils.dashboards_data()
    * Função que pega todos os dados que manda para o dashboard com os filtros selecionados.

    (def) documentacao.utils.get_history()
    * Função que pega o historico de acordo com os filtros

### 5. A1Templates
Ferramenta utilizada pela documentação no mapeamento de templates de clientes.

#### Principais Funções/Métodos:
    (def) documentacao.a1ferramentas_a1templates.cria_template()
    * Função que realiza upload do template

    (def) documentacao.a1ferramentas_a1templates.get_campos()
    * Pega os campos cadastrados no greendocs

    (def) documentacao.utils.cad_crops()
    * Cadastra vários crops usando o ID e os cortes
