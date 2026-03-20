/**
 * param.js
 * ========
 * Módulo responsável pela tela de configuração de parâmetros do A1 Control.
 *
 * Responsabilidades:
 * - Executa a animação de transição de entrada da página.
 * - Mantém o catálogo PARAMS_DATA com fabricantes, modelos, versões, estruturas e
 *   opções de I/O e lógica de sistemas DCS suportados.
 * - Popula o dropdown de fabricantes com valores únicos na inicialização.
 * - Implementa cascata de dropdowns: Fabricante → Modelo → Versão / Estrutura / I/O / Lógica.
 * - Reseta os dropdowns dependentes ao alterar a seleção pai.
 *
 * Dependências:
 * - jQuery (vendor/jquery-3.6)
 * - Bootstrap 4.1 (vendor/bootstrap-4.1)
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
 * Catálogo de sistemas DCS suportados para configuração de parâmetros.
 *
 * Cada entrada define fabricante, modelo, versões disponíveis, estruturas de hardware
 * e indicadores de suporte a I/O e lógica para geração de documentação XML.
 *
 * @type {Array.<{fabricante: string, modelo: string, versoes: string[], estruturas: string[], io: string[], logic: string[]}>}
 */
const PARAMS_DATA = [
  {
    fabricante: 'Yokogawa',
    modelo: 'CENTUM VP',
    versoes: ['R5.03', 'R6.0'],
    estruturas: ['FCS', 'Node'],
    io: ['Sim', 'Não'],
    logic: ['Sim', 'Não'],
  },
  {
    fabricante: 'Schneider Electric',
    modelo: 'EcoStruxure Foxboro DCS',
    versoes: ['IA/Series', 'Evo'],
    estruturas: ['Compound', 'Controller (FCP/CP/ZCP)', 'FBM'],
    io: ['Sim', 'Não'],
    logic: ['Sim', 'Não'],
  },
  {
    fabricante: 'ABB',
    modelo: 'System 800xA',
    versoes: ['5.0', '6.0', '6.1', '6.2'],
    estruturas: ['AC 800M', 'Select I/O'],
    io: ['Sim', 'Não'],
    logic: ['Sim', 'Não'],
  },
  {
    fabricante: 'ABB',
    modelo: 'Advant Controller AC450',
    versoes: [],
    estruturas: ['AC 800M', 'Select I/O'],
    io: ['Sim', 'Não'],
    logic: ['Sim', 'Não'],
  },
  {
    fabricante: 'Honeywell',
    modelo: 'Experion PKS',
    versoes: ['R431', 'R520.2'],
    estruturas: ['C300', 'Series 8', 'Series C I/O'],
    io: ['Sim', 'Não'],
    logic: ['Sim', 'Não'],
  },
  {
    fabricante: 'Emerson',
    modelo: 'DeltaV',
    versoes: ['V14.3', 'v15.3', 'v16'],
    estruturas: ['Controller', 'PK Controller', 'S-series I/O'],
    io: ['Sim', 'Não'],
    logic: ['Sim', 'Não'],
  },
  {
    fabricante: 'Valmet',
    modelo: 'DNA / DNAe',
    versoes: ['8.x', '9.x', '10.x'],
    estruturas: ['ACN', 'Controller', 'M-series I/O'],
    io: ['Sim', 'Não'],
    logic: ['Sim', 'Não'],
  },
];

const selFabricante = document.getElementById('sel-fabricante');
const selModelo     = document.getElementById('sel-modelo');
const selVersao     = document.getElementById('sel-versao');
const selEstrutura  = document.getElementById('sel-estrutura');

/**
 * Reseta um elemento <select> para o estado desabilitado sem opções válidas.
 *
 * Remove todas as opções existentes, insere o placeholder padrão e desabilita
 * o dropdown para impedir seleção antes de ser populado com dados reais.
 *
 * @param {HTMLSelectElement} sel - Elemento select a ser resetado.
 * @returns {void}
 */
function resetSelect(sel) {
  sel.innerHTML = '<option value="">— Selecione —</option>';
  sel.disabled = true;
}


/**
 * Popula um elemento <select> com a lista de opções fornecida.
 *
 * Substitui o conteúdo atual pelo placeholder padrão seguido das opções
 * geradas. Desabilita o dropdown quando a lista estiver vazia.
 *
 * @param {HTMLSelectElement} sel     - Elemento select a ser preenchido.
 * @param {string[]}          options - Valores e rótulos a inserir como <option>.
 * @returns {void}
 */
function fillSelect(sel, options) {
  sel.innerHTML = '<option value="">— Selecione —</option>';
  options.forEach(function (opt) {
    const el = document.createElement('option');
    el.value = opt;
    el.textContent = opt;
    sel.appendChild(el);
  });
  sel.disabled = options.length === 0;
}

/**
 * Inicializa os dropdowns na carga da página.
 *
 * Extrai os fabricantes únicos de PARAMS_DATA, popula o dropdown de fabricante
 * e reseta todos os dropdowns dependentes para garantir estado limpo inicial.
 */
(function () {
  const fabricantes = [...new Set(PARAMS_DATA.map(d => d.fabricante))];
  fillSelect(selFabricante, fabricantes);
  selFabricante.disabled = false;
  resetSelect(selModelo);
  resetSelect(selVersao);
  resetSelect(selEstrutura);
})();

selFabricante.addEventListener('change', function () {
  const fab = this.value;
  resetSelect(selVersao);
  resetSelect(selEstrutura);

  const modelos = PARAMS_DATA.filter(d => d.fabricante === fab).map(d => d.modelo);
  fillSelect(selModelo, modelos);
});

selModelo.addEventListener('change', function () {
  const entry = PARAMS_DATA.find(d => d.fabricante === selFabricante.value && d.modelo === this.value);
  resetSelect(selEstrutura);

  if (!entry) { resetSelect(selVersao); return; }
  fillSelect(selVersao, entry.versoes);
  fillSelect(selEstrutura, entry.estruturas);
});


/* ── Botão Salvar ──────────────────────────────────────────────────── */

const CAMPOS = [
  { sel: selFabricante, label: 'Fabricante' },
  { sel: selModelo,     label: 'Modelo / Plataforma' },
  { sel: selVersao,     label: 'Versão / Release' },
  { sel: selEstrutura,  label: 'Estrutura Nativa' },
];

document.getElementById('btn-salvar').addEventListener('click', function () {
  const faltando = CAMPOS.filter(function (c) {
    return !c.sel.disabled && !c.sel.value;
  }).map(function (c) { return c.label; });

  if (faltando.length === 0) {
    A1Alert.sucesso('Parâmetros salvos com sucesso!');
    return;
  }

  const lista = faltando.map(function (l) { return '• ' + l; }).join('\n');
  A1Alert.erro('Preencha os campos obrigatórios antes de salvar:\n\n' + lista);
});
