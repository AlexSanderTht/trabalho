# GERAL

## Contém todas as ferramentas gerais

### 1. A1RevExcel
Indica as células no excel onde houve alteração entre duas revisões.

#### Principais Funções/Métodos:
    (def)geral.a1ferramentas_a1rev.rev_xlsx()
    * Revisa o arquivo xlsx. Em amarelo aparecem as mudanças, demais cores são da revisão atual que não são removidas.

    (def)geral.a1ferramentas_a1rev.fc_extrato()
    * Prepara o template para revisar fc e extrato.
    
    (def)geral.utils.carregar_excel()
    * Carrega os arquivos de revisão.

    (def)geral.utils.revisar_excel()
    * Realiza a revisão entre dois arquivos xlsx.

### 2. A1RevPdf
Encontra as diferenças entre duas revisões de arquivos pdf, marca em verde o que entrou e em vermelho o que saiu.

#### Principais Funções/Métodos:
    (def)geral.a1ferramentas_a1rev_pdf.compare_path()
    * Realiza a comparação entre pares de documentos com o mesmo, que estejam em pastas diferentes.
    
    (def)geral.a1ferramentas_a1rev_pdf.convert_files()
    * Compara dois arquivos em jpg utilizando técnicas de processamento de imagem, ao final salva em vermelho o que saiu e em verde o que entrou.  

    (def)geral.a1ferramentas_a1rev_pdf.compare_files2()
    *  Compara dois arquivos em jpg utilizando técnicas de processamento de imagem, ao final salva em vermelho o que saiu e em verde o que entrou.