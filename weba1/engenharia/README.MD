# ENGENHARIA

## Contém todas as ferramentas da engenharia

### 1. A1Listas
Gera as listas de instrumentos, linhas, válvulas manuais e comprar a partir das querys do comos.

#### Principais Funções/Métodos:
    (def)engenharia.a1ferramentas_a1listas.gerar_lista()
    * Ao final retorna um workbook do openpyxl e um dataframe do pandas.

    (def)geral.utils.revisar_excel()
    * Realiza a revisão entre dois arquivos xlsx.

    (def)engenharia.a1ferramentas_a1listas.verificar_lista_compra()
    * Gera lista de compras

### 2. A1MatList
Gera as listas de secundários, primários e isolamento.

#### Principais Funções/Métodos:
    (def)engenharia.a1ferramentas_a1mat_listas.lst_pri()
    * Gera a nova revisão da lista de primários.

    (def)engenharia.a1ferramentas_a1mat_listas.new_revision()
    * Prepara o template para receber a nova revisão.Seleciona as abas, cria a coluna da nova revisão e insere o código da linha caso não exista.

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_pri_sheet0()
    * Primeira aba da lista de primários.

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_pri_sheet1()
    * Segunda aba da lista de primários.

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_pri_sheet2()
    * Terceira aba da lista de primários.

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_pri_sheet3()
    * Quarta aba da lista de primários.

    (def)geral.utils.revisar_excel()
    * Realiza a revisão entre dois arquivos xlsx.

    (def)engenharia.a1ferramentas_a1mat_listas.mat_sec()
    * Gera a nova revisão de materiais secundários.

    (def)engenharia.a1ferramentas_a1mat_listas.output_mat_sec_sheet0()
    * Primeira aba de materiais secundários. (General Report, Relatório Geral)

    (def)engenharia.a1ferramentas_a1mat_listas.output_mat_sec_sheet1()
    * Segunda aba de materiais secundários. (Appendix I Review Report, Anexo I Relat Revisões)

    (def)engenharia.a1ferramentas_a1mat_listas.output_mat_sec_sheet2()
    * Terceira aba de materiais secundários. (Appendix II Total Support Report, Anexo II Relat Total Suporte)

    (def)engenharia.a1ferramentas_a1mat_listas.lst_sec()
    * Gera a nova revisão de materiais secundários.

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_sec_sheet0()
    * Primeira aba da lista de secundários. (General Report, Relatório Geral)

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_sec_sheet1()
    *  Segunda aba da lista secundários. (Appendix I Review Report, Anexo I Relat Revisões)

    (def)engenharia.a1ferramentas_a1mat_listas.lst_iso()
    * Gera a nova revisão da lista de isolamento.

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_iso_sheet0()
    * Primeira aba da lista de isolamento. (General Report, Relatório Geral)

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_iso_sheet1()
    * Segunda aba da lista de isolamento. (Appendix II Line Report, Anexo II Relat Total Linha)

    (def)engenharia.a1ferramentas_a1mat_listas.output_lst_iso_sheet2()
    * Terceira aba da lista de isolamento. (Appendix III Iso List, Anexo III Lista Iso)

    (def)engenharia.a1ferramentas_a1mat_listas.mat_lst()
    * Gera a nova revisão de materiais secundários + lista de secundários

<<<<<<< HEAD
    (def)engenharia.a1ferramentas_a1mat_listas.cad_new_code('path_ate_o_arquivo')
    * Cadastra novos códigos dos suportes primários no banco
Instância e uso:
```python
    from engenharia.a1ferramentas_a1mat_listas import cad_new_code
    cad_new_code(r'path_ate_o_arquivo\new_codes.txt')
```
O arquivo deve seguir o padrão:

| tb_psup_code | tb_psup_pt_desc | tb_psup_eng_desc | tb_psup_h | tb_psup_l | tb_psup_weight |tb_psup_dimension |
| --- | --- | --- | --- | --- | --- | --- |
| SAS504-36in-100-0 | APOIO 26" A 54" - LINHAS EM AÃ‡O INOX | SUPPORT DN 26" TO 54" - INOX STEEL PIPE LINES | 100 | 0 | 99.6 | 36in |
| SBC100-12in-500-0 | ABRAÃ‡ADEIRA PARA CARONA DN 1" A 64" - LINHAS EM AÃ‡O CARBONO E INOX | LIFT CLAMP DN 1" TO 64" - CARBON STEEL/SS PIPE LINES | 500 | 0 | 6.34 | 12in |

=======
>>>>>>> 38b45015c2e657ec314fc13d39bf7d207dc82d1d
### 3. A1Tip
Gera a lista de típicos para a elétrica.

#### Principais Funções/Métodos:
    (def)engenharia.a1ferramentas_a1tip.tip()
    * Função que executa todos os processos para gera a lista de tipicos

    (def)engenharia.a1ferramentas_a1tip.soma_tip()
    * Recebe um diretório contendo arquivos em dwg e xlsx, após retorna um dataframe com os típicos somados.

    (def)engenharia.a1ferramentas_a1tip.imprimir_tip()
    * Divide os materias por abas atribuindo uma familia para cada aba.
    
    (def)geral.utils.revisar_excel()
    * Realiza a revisão entre dois arquivos xlsx.

### 4. ConvertDocs
Realiza a conversão de documentos de dxf para dwg, dwg para pdf e também mescla os pdfs.

#### Principais Funções/Métodos:
    (def)engenharia.convertdocs.dxf_to_dwg()
    * Função que converte dxf para dwg

    (def)engenharia.convertdocs.path_format()
    * Verifica se é um arquivo ou uma pasta.

    (def)engenharia.convertdocs.dwg_to_pdf()
    * Função que converte dwg para pdf

    (def)engenharia.convertdocs.pdf_merge()
    * # Função brabíssima que mescla os PDFs, gerando o book

    