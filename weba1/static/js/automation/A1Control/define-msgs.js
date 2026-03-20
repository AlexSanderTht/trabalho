/**
 * define_msgs.js
 * ==============
 * Centraliza todas as mensagens exibidas ao usuário no A1Control.
 *
 * Deve ser carregado ANTES de A1Control.js.
 * As constantes são usadas como parâmetros nas chamadas A1Alert.erro() / .aviso() / .sucesso().
 */

var MSGS = {

  // ── Validações de upload ──────────────────────────────────────────────────
  ARQUIVO_NAO_SELECIONADO : 'Selecione um arquivo antes de enviar.',
  EXTENSAO_INVALIDA       : 'O arquivo deve ser do tipo XML (.xml).',
  XML_INVALIDO            : 'O arquivo não é um XML válido. Verifique o conteúdo antes de enviar.',

  // ── Erros de comunicação ──────────────────────────────────────────────────
  ERRO_REQUISICAO : 'Ocorreu um erro ao enviar o arquivo. Tente novamente.',
  ERRO_SSE        : 'Conexão com o servidor perdida durante o processamento.',

};
