/**
 * A1Control.js
 * ============
 * Módulo responsável pela interface principal do A1 Control no ambiente de Automação.
 *
 * Responsabilidades:
 * - Executa a animação de transição de entrada da página.
 * - Navega para a tela de parâmetros via renderParam().
 * - Gerencia a seleção de módulos (Construction DCS / As Built) e a exibição do painel de submódulo.
 * - Controla o upload de arquivos via input de arquivo e drag-and-drop na drop zone.
 *
 * Dependências:
 * - jQuery (vendor/jquery-3.6)
 * - Bootstrap 4.1 (vendor/bootstrap-4.1)
 * - A1CONTROL_URLS (objeto definido inline no HTML com as URLs Django {% url %})
 * - MSGS       (define-msgs.js  — mensagens centralizadas)
 * - A1Alert    (alerts.js       — modais de alerta estilizados)
 */

/* ── Transição de entrada ── */
(function () {
  var ov = document.getElementById('page-enter-overlay');
  if (!ov) return;
  requestAnimationFrame(function () {
    requestAnimationFrame(function () {
      ov.classList.add('done');
      ov.addEventListener('transitionend', function () { ov.remove(); }, { once: true });
    });
  });
})();


/**
 * Navega para a tela de parâmetros do A1Control.
 *
 * Usa a URL definida em A1CONTROL_URLS.renderParam (injetada via template Django)
 * para redirecionar o usuário dentro da mesma aba.
 *
 * @returns {void}
 */
function renderParam() {
  window.open(A1CONTROL_URLS.renderParam, '_self');
}


/**
 * Mapa de submódulos disponíveis, indexados pela chave data-module do botão.
 *
 * Cada entrada expõe o título exibido no painel lateral ao selecionar o módulo.
 *
 * @type {Object.<string, {title: string}>}
 */
var SUBMODULES = {
  'construction-dcs': { title: 'Construction DCS — Importar arquivo' },
  'as-built':         { title: 'As Built — Importar arquivo' }
};

var activeModule = null;
var selectedFile = null;   // File object atualmente selecionado
var panel        = document.getElementById('submodule-panel');
var sideNameEl   = document.getElementById('side-module-name');
var dropZone     = document.getElementById('drop-zone');
var fileInput    = document.getElementById('file-input');
var fileNameEl   = document.getElementById('dz-file-name');

/**
 * Lê o valor de um cookie pelo nome.
 * Usado para obter o csrftoken do Django antes de POST requests.
 *
 * @param {string} name
 * @returns {string|null}
 */
function getCookie(name) {
  if (!document.cookie) return null;
  var match = document.cookie.split(';')
    .map(function (c) { return c.trim(); })
    .find(function (c) { return c.startsWith(name + '='); });
  return match ? decodeURIComponent(match.split('=')[1]) : null;
}


/**
 * Registra o arquivo selecionado na drop zone, exibindo o nome no painel.
 *
 * @param {File} file - Objeto File selecionado pelo usuário.
 * @returns {void}
 */
function setFile(file) {
  selectedFile = file;
  fileNameEl.textContent = file.name;
  dropZone.classList.add('has-file');
}

fileInput.addEventListener('change', function () {
  if (this.files && this.files[0]) setFile(this.files[0]);
});

dropZone.addEventListener('dragover', function (e) {
  e.preventDefault();
  this.classList.add('drag-over');
});
dropZone.addEventListener('dragleave', function () {
  this.classList.remove('drag-over');
});
dropZone.addEventListener('drop', function (e) {
  e.preventDefault();
  this.classList.remove('drag-over');
  var files = e.dataTransfer.files;
  if (files && files[0]) setFile(files[0]);
});

document.querySelectorAll('.btn-module[data-module]').forEach(function (btn) {
  btn.addEventListener('click', function (e) {
    e.preventDefault();
    var key = this.getAttribute('data-module');

    if (activeModule === key) {
      panel.classList.remove('open');
      this.classList.remove('active');
      activeModule = null;
      resetProgresso();
      return;
    }

    document.querySelectorAll('.btn-module').forEach(function (b) { b.classList.remove('active'); });
    this.classList.add('active');
    sideNameEl.textContent = SUBMODULES[key].title;
    fileInput.value = '';
    fileNameEl.textContent = '';
    dropZone.classList.remove('has-file');
    selectedFile = null;
    resetProgresso();
    panel.classList.add('open');
    activeModule = key;
  });
});


/* ── Botão Enviar ──────────────────────────────────────────────────────────── */
document.getElementById('btn-enviar').addEventListener('click', function () {

  // ── Validação frontend: arquivo selecionado ──────────────────────────────
  if (!selectedFile) {
    A1Alert.aviso(MSGS.ARQUIVO_NAO_SELECIONADO);
    return;
  }

  // ── Validação frontend: extensão .xml ───────────────────────────────────
  if (!selectedFile.name.toLowerCase().endsWith('.xml')) {
    A1Alert.erro(MSGS.EXTENSAO_INVALIDA);
    return;
  }

  // ── Lê o arquivo e envia via POST ────────────────────────────────────────
  var reader = new FileReader();

  reader.onload = function (e) {
    var xmlContent = e.target.result;

    // Validação frontend: tenta fazer parse do XML antes de enviar
    var parser  = new DOMParser();
    var xmlDoc  = parser.parseFromString(xmlContent, 'application/xml');
    var errNode = xmlDoc.querySelector('parsererror');
    if (errNode) {
      A1Alert.erro(MSGS.XML_INVALIDO);
      return;
    }

    // Envio ao backend
    fetch(A1CONTROL_URLS.enviar, {
      method:  'POST',
      headers: {
        'Content-Type': 'application/xml',
        'X-CSRFToken':  getCookie('csrftoken'),
      },
      body: xmlContent,
    })
    .then(function (res) { return res.json(); })
    .then(function (data) {
      if (data.status !== 'ok') {
        A1Alert.erro(data.mensagem || MSGS.ERRO_REQUISICAO);
        return;
      }
      iniciarProgresso(data.job_id);
    })
    .catch(function (err) {
      console.error('[A1Control] Erro na requisição:', err);
      A1Alert.erro(MSGS.ERRO_REQUISICAO);
    });
  };

  reader.readAsText(selectedFile);
});


/* ── Progresso SSE ───────────────────────────────────────────────────────── */

/**
 * Inicia a conexão SSE e exibe a barra de progresso.
 * @param {string} jobId - UUID retornado pelo POST /enviar/
 */
function iniciarProgresso(jobId) {
  document.getElementById('side-envio').style.display      = 'none';
  document.getElementById('side-progresso').style.display  = '';
  document.getElementById('side-concluido').style.display  = 'none';
  document.getElementById('progress-fill').style.width     = '0%';
  document.getElementById('progress-pct').textContent      = '0%';
  document.getElementById('progress-step-msg').textContent = '';

  var progressUrl = A1CONTROL_URLS.progressoTpl.replace('JOB_ID', jobId);
  var source = new EventSource(progressUrl);

  source.onmessage = function (e) {
    if (e.data === 'done') {
      source.close();
      mostrarConcluido();
      return;
    }
    var payload = JSON.parse(e.data);
    document.getElementById('progress-fill').style.width       = payload.percent + '%';
    document.getElementById('progress-pct').textContent        = payload.percent + '%';
    document.getElementById('progress-step-msg').textContent   = payload.msg;
  };

  source.onerror = function () {
    source.close();
    A1Alert.erro(MSGS.ERRO_SSE);
    resetProgresso();
  };
}

/**
 * Exibe o estado de conclusão com o botão de download.
 */
function mostrarConcluido() {
  document.getElementById('side-progresso').style.display = 'none';
  document.getElementById('side-concluido').style.display = '';
  document.getElementById('btn-download').href = A1CONTROL_URLS.download;
}

/**
 * Volta o painel lateral ao estado inicial (botão Enviar visível).
 */
function resetProgresso() {
  document.getElementById('side-envio').style.display     = '';
  document.getElementById('side-progresso').style.display = 'none';
  document.getElementById('side-concluido').style.display = 'none';
}
