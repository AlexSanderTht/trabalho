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

### 3. A1Aniv
Ferramenta responsável por verificar os aniversários dos colaboradores bem como enviar solicitações para eles.
#### Principais Funções/Métodos:
    (def)geral.aniv.main()
    * Função que verifica um TXT para verificar se o envio dos aniversáriantes já foi previamente feito para impedir que envios indesejador aconteçam
    
    (def)geral.aniv.fluxo_principal()
    * Função que verifica quem são os aniversáriantes do dia e envia para todos o email e para o aniveráriante a felicitação

    (def)geral.aniv.aniversariantes_casa()
    *  Função para enviar emails para os aniversáriantes de casa e também para envio de email para avisar o gestor

#### Rodando o script:
Com o celery ligado rodar as linhas abaixo
```python
from geral.aniv import main
main.delay()
```
caso se queira fazer um teste rodar com o paramtro debug em True

```python
main.delay(debug=True)
```