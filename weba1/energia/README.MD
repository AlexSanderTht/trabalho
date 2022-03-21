# ENERGIA

## Contém todas as ferramentas da energia

### 1. A1Energia

##### Ferramenta congelada!

Aplicativo para A1Energia

#### Principais Funções/Métodos:
    (class) energia.a1_ferramentas_energia.A1EnergiaClass
    * Classe para estruturar o aplicativo da energia, por meio dela será possível:
        - Criar relatórios em PDF utilizando dados da API [gera_relatorio_pdf()]
        - Receber Token de autenticação [self.get_token()]
        - Exportar dados em dataframes para o BI [self.rel_performance()]
        - Eliminar consultas manuais aos dados das turbinas [self.cons_api()]

    (method) A1EnergiaClass.get_token()
    * Recebe o Token da API por meio dos métodos de autenticação