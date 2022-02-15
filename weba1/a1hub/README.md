A1MaterialGroup classe para criar novos grupos na tb_group da db_materials a partir de um depara 
onde são copiados os subitens desse grupo 
Instancia e uso:
```python
from a1hub.a1mat import A1MaterialGroup
Gp = A1MaterialGroup('path_ate_o_arquivo_excel')
lista_de_problemas = Gp.copy_sub_group_items_db_materials()
Gp.close()
```
lista_de_problemas é uma lista contendo os novos códigos que já existiam no banco de dados

O arquivo de importação deve ser um excel com 2 colunas (de para).

| group_code_actual | group_code_new |
| --- | --- |
| `código atual` | `código novo em que se deseja a cópia`

