# ELÉTRICA

## Contém todas as ferramentas da elétrica

### 1. A1Pro

##### Ferramenta ainda em desenvolvimento!

Auxilia nos projetos da elétrica.

#### Principais Funções/Métodos:
    (def) eletrica.utils.find_area_sub_area_by_os_tag()
    * Função para achar area e subarea de uma tag cadastrada em uma determinada OS

    (def) eletrica.utils.check_data_front()
    * Função para agrupar todas as verificações formando uma string unica que voltará para o FrontEnd

    (def) eletrica.utils.insert_or_update_equip()
    * Função para fazer as verificações necessárias e inserir uma nova ligação

    (def) eletrica.utils.exclude_conection()
    * Função que exclui a ligação e passa pelos seguintes passos
        - excluir a ligação
        - mover gavetas para outro painel com o mesmo nome (origem e destino)
        - excluir gavetas do painel atual (origem e destino)
        - Exclui equipamentos (origem e destino)

    (def) eletrica.utils.export_plan()
    * Função para montar o mapa de preenchimento e inserir dentro da planilha os valores que estão no banco de dados há algumas outras informações sobre map_plan_import_equipamentos em defines.py

    (def) eletrica.utils.import_cargas()
    * Função para inserir as cargas dentro do banco de dados
    
    
    