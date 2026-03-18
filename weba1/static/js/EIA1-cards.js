/**
 * EIA1-cards.js
 * =============
 * Controla navegação dos cards, paginação/carrossel e animação de entrada da tela.
 */

/**
 * Vincula um botão a uma navegação na mesma aba, basicamente essa função serve para você generalizar
 * o window.open e poder ultilizado só mudando as variáveis de controle do mesmo.
 *
 * @param {string} buttonId - ID do botão no DOM.
 * @param {string} urlDeDestino - URL de destino.
 * @returns {void}
 */
function abre_diferentes_telas(buttonId, urlDeDestino) {
	const button = document.getElementById(buttonId);
	if (!button) {
		return;
	}

	button.addEventListener('click', function () {
		window.open(urlDeDestino, '_self');
	});
}

/**
 * Inicializa todos os botões de entrada/configuração dos cards.
 *
 * @returns {void}
 */
function initCardActions() {
	abre_diferentes_telas('openTabelaBtn', '/app/tabela/tabelaco/');
	abre_diferentes_telas('openA1ProBtn', '/app/eletrica/a1pro/');
	abre_diferentes_telas('openA1ProConfigBtn', '/app/eletrica/a1pro/configDevs/');
	abre_diferentes_telas('openCalcCabosConfigBtn', '/app/eletrica/a1pro/configDevs/');
	abre_diferentes_telas('openCalcCabosBtn', '/app/calc_cabos/IntermediaCalcCabos/');
	abre_diferentes_telas('openListaMateriaisBtn', '/app/eletrica/a1pro/ListaMateriasDiv.html/');
	abre_diferentes_telas('openDashboardsBtn', '/app/dashboards/');
	abre_diferentes_telas('openInstrumentationBtn', '/app/instrumentation/');
	abre_diferentes_telas('openEngenhariaBtn', '/app/engenharia/');
	abre_diferentes_telas('openSgqBtn', '/app/sgq/');
	abre_diferentes_telas('openPmoBtn', '/app/pmo/');
}

/**
 * Inicializa o carrossel de cards com dots e setas de navegação.
 *
 * @returns {void}
 */
function initCardsCarousel() {
	const container = document.querySelector('.brand-block > div');
	const prevBtn = document.getElementById('prevPage');
	const nextBtn = document.getElementById('nextPage');
	const dotsWrap = document.getElementById('pagerDots');
	if (!container || !prevBtn || !nextBtn || !dotsWrap) {
		return;
	}

	const cards = Array.from(container.children);
	if (!cards.length) {
		return;
	}

	const track = document.createElement('div');
	track.className = 'carousel-track';
	const computedGap = getComputedStyle(container).gap || container.style.gap || '24px';
	track.style.gap = computedGap;

	cards.forEach(card => {
		card.classList.add('carousel-card');
		track.appendChild(card);
	});

	container.innerHTML = '';
	container.classList.add('carousel-root');
	container.appendChild(track);

	const pageSize = 3;
	const totalPages = Math.max(1, Math.ceil(cards.length / pageSize));
	let page = 0;

	/**
	 * Constrói os indicadores visuais de páginas.
	 *
	 * @returns {void}
	 */
	function buildDots() {
		dotsWrap.innerHTML = '';
		for (let i = 0; i < totalPages; i++) {
			const dot = document.createElement('button');
			dot.type = 'button';
			dot.className = 'dot';
			dot.setAttribute('role', 'tab');
			dot.setAttribute('aria-label', `Página ${i + 1}`);
			dot.addEventListener('click', () => goTo(i));
			dotsWrap.appendChild(dot);
		}
	}

	/**
	 * Calcula o deslocamento horizontal da trilha para a página informada.
	 *
	 * @param {number} currentPage - Índice da página atual.
	 * @returns {number} Distância em pixels para translateX.
	 */
	function calcOffset(currentPage) {
		const first = track.querySelector('.carousel-card');
		if (!first) {
			return 0;
		}

		const width = first.getBoundingClientRect().width;
		const gap = parseFloat(getComputedStyle(track).gap) || 0;
		return currentPage * pageSize * (width + gap);
	}

	/**
	 * Renderiza posição da trilha e estado dos controles da paginação.
	 *
	 * @returns {void}
	 */
	function render() {
		track.style.transform = `translateX(-${calcOffset(page)}px)`;
		prevBtn.disabled = page === 0;
		nextBtn.disabled = page >= totalPages - 1;

		dotsWrap.querySelectorAll('.dot').forEach((dot, index) => {
			if (index === page) {
				dot.setAttribute('aria-current', 'true');
			} else {
				dot.removeAttribute('aria-current');
			}
		});
	}

	/**
	 * Navega para uma página específica do carrossel.
	 *
	 * @param {number} index - Índice da página alvo.
	 * @returns {void}
	 */
	function goTo(index) {
		page = ((index % totalPages) + totalPages) % totalPages;
		render();
	}

	prevBtn.addEventListener('click', event => {
		event.preventDefault();
		goTo(page - 1);
	});

	nextBtn.addEventListener('click', event => {
		event.preventDefault();
		goTo(page + 1);
	});

	let resizeTimer;
	window.addEventListener('resize', () => {
		clearTimeout(resizeTimer);
		resizeTimer = setTimeout(render, 120);
	});

	buildDots();
	render();
}

/**
 * Executa a transição de entrada da página, removendo o overlay após a animação.
 *
 * @returns {void}
 */
function initPageEnterTransition() {
	const overlay = document.getElementById('page-enter-overlay');
	const layout = document.querySelector('.login-layout');
	if (!overlay || !layout) {
		return;
	}

	requestAnimationFrame(() => {
		requestAnimationFrame(() => {
			overlay.classList.add('done');
			layout.classList.add('visible');
			overlay.addEventListener('transitionend', () => overlay.remove(), { once: true });
		});
	});
}

initCardActions();
initCardsCarousel();
initPageEnterTransition();
