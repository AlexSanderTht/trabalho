/**
 * alerts.js
 * =========
 * Módulo A1Alert — exibe modais de alerta em HTML puro, sem dependência de Bootstrap JS ou jQuery.
 *
 * Dependências (devem ser carregadas antes deste arquivo):
 *   - Font Awesome 6 (ícones)
 *   - modal_alert.html incluído no DOM via {% include %}
 *
 * API pública:
 *   A1Alert.erro(mensagem)     — ícone vermelho, título "Erro"
 *   A1Alert.aviso(mensagem)    — ícone laranja, título "Atenção"
 *   A1Alert.sucesso(mensagem)  — ícone verde,   título "Sucesso"
 */

var A1Alert = (function () {

  var _CONFIG = {
    erro    : { titulo: 'Erro',    icone: 'fa-circle-xmark',        cor: '#dc3545' },
    aviso   : { titulo: 'Atenção', icone: 'fa-triangle-exclamation', cor: '#e67e00' },
    sucesso : { titulo: 'Sucesso', icone: 'fa-circle-check',         cor: '#28a745' },
  };

  var _overlay = null;

  function _init() {
    if (_overlay) return;
    _overlay = document.getElementById('a1alert-overlay');
    document.getElementById('a1alert-btn-ok').addEventListener('click', _hide);
    _overlay.addEventListener('click', function (e) {
      if (e.target === _overlay) _hide();
    });
  }

  function _hide() {
    _overlay.style.display = 'none';
  }

  function _show(tipo, mensagem) {
    _init();
    var cfg = _CONFIG[tipo];

    document.getElementById('a1alert-icon').className    = 'fa-solid fa-lg ' + cfg.icone;
    document.getElementById('a1alert-icon').style.color  = cfg.cor;
    document.getElementById('a1alert-title').textContent = cfg.titulo;
    document.getElementById('a1alert-title').style.color = cfg.cor;
    document.getElementById('a1alert-mensagem').textContent        = mensagem;
    document.getElementById('a1alert-btn-ok').style.backgroundColor = cfg.cor;

    _overlay.style.display = 'flex';
  }

  return {
    erro    : function (mensagem) { _show('erro',    mensagem); },
    aviso   : function (mensagem) { _show('aviso',   mensagem); },
    sucesso : function (mensagem) { _show('sucesso', mensagem); },
  };

})();
