
let sistemaLigacao, tipoFuncao, tipoCabo;
let reguaTerra, reguaNeutro, quantLinhasFase;
let mapaFormacoes = {};

/*
 * Requisição back-end. Carrega a tabela de configuração de bornes dado um id de função.
 *
 * @param {idFg} Inteiro da chave primaria da função geral. (int)
 * @returns {div} Quantidade de linhas referente ao sistema da função.
 */
function ajaxIdFuncaoGeral(idFg){
    debugger;
    $.ajax({

        type: "GET",
        data: {'id_fg': idFg},
        dataType: "json",
        url: "BornesConfigOs/",

        success: function (response){

            debugger;
            
            // Limpa o campo de material ao trocar de função
            const inputFormacaoCabo = document.getElementById('formacao-cabo1');
            if (inputFormacaoCabo) {
                inputFormacaoCabo.value = '';
            }
            
            sistemaLigacao   = response["sistema_ligacao"];
            tipoFuncao       = response["tipo_funcao"];
            tipoCabo         = response["tipo_cabo"];
            carregaCamposBornesConfig(sistemaLigacao, tipoFuncao, tipoCabo);

            reguaTerra       = response["terra"];
            reguaNeutro      = response["neutro"];
            quantLinhasFase  = response["quant_linhas"];
            carregaCamposLinhasBornesConfig(quantLinhasFase, reguaTerra, reguaNeutro);

            mapaFormacoes = {
                unipolar:   response["unipolar"],
                bipolar:    response["bipolar"],
                tripolar:   response["tripolar"],
                tetrapolar: response["tetrapolar"],
                pentapolar: response["pentapolar"],
                shield:     response["shield"],
            };

            const selectFormacao = document.getElementById('funcao-tipo-formacao');
            if (selectFormacao) {
                selectFormacao.value = "";
            }
            limparVeias();

            // Carrega bornes salvos se existirem
            if (response["bornes_salvos"] && Object.keys(response["bornes_salvos"]).length > 0) {
                carregarBornesSalvos(response["bornes_salvos"]);
            }

            // ❌ não chama carregaCamposViasCores aqui
            // carregaCamposViasCores(LinhasBornes, reguaTerra, reguaNeutro);
        }
    });
}

function ajaxRegistrarReguaBornes(tabelaBornes, idFg){

    debugger;
    materialCadastrado = materialCadastradoFuncaoOs(idFg)

    if (!materialCadastrado) {
        alert("Cadastre o material da função antes de salvar os bornes.");
        return;
    }
    // 1) id_fg atual (função selecionada)
    const selectFuncao = document.getElementById('funcao-nome-os-borne');
    idFg = idFg || (selectFuncao ? selectFuncao.value : null);

    // 2) Formação selecionada
    const selectFormacao = document.getElementById('funcao-tipo-formacao');
    const formacao = selectFormacao ? selectFormacao.value : "";

    if (!formacao) {
        alert("Selecione uma formação antes de salvar.");
        return;
    }

    // 3) Código do material de acordo com a formação
    let codigoMaterial = null;
    const dadosFormacao = mapaFormacoes[formacao];
    if (dadosFormacao && Object.keys(dadosFormacao).length > 0) {
        const codigos = Object.keys(dadosFormacao);
        codigoMaterial = codigos[0];   // hoje só um por formação
    }

    // 4) RÉGUA FASE (regua + bornes "ativos")
    const reguaFaseOrigInput = document.getElementById('regua_fase_orig');
    const reguaFaseDestInput = document.getElementById('regua_fase_dest');

    const bornesFase = [];
    for (let i = 0; i < quantLinhasFase; i++) {
        const borneOrigEl = document.getElementById(`borne_orig_${i}`);
        const veiaOrigEl  = document.getElementById(`veia_orig_${i}`);
        const borneDestEl = document.getElementById(`borne_dest_${i}`);
        const veiaDestEl  = document.getElementById(`veia_dest_${i}`);

        // se a linha foi "desativada" (readOnly), não manda pro backend
        if (borneOrigEl && borneOrigEl.readOnly && borneDestEl && borneDestEl.readOnly) {
            continue;
        }

        bornesFase.push({
            index: i,
            borne_orig: borneOrigEl ? borneOrigEl.value : "",
            veia_orig:  veiaOrigEl  ? veiaOrigEl.value  : "",
            borne_dest: borneDestEl ? borneDestEl.value : "",
            veia_dest:  veiaDestEl  ? veiaDestEl.value  : ""
        });
    }

    const regua_fase = {
        regua_orig: reguaFaseOrigInput ? reguaFaseOrigInput.value : "",
        regua_dest: reguaFaseDestInput ? reguaFaseDestInput.value : "",
        bornes: bornesFase
    };

    // 5) RÉGUA TERRA (só se estiver ativa)
    let regua_terra;  // vamos adicionar só se for usada de fato
    const reguaTerraOrigEl = document.getElementById('regua_terra_orig');
    const reguaTerraDestEl = document.getElementById('regua_terra_dest');

    // Consideramos "ativa" se existe e NÃO está readOnly
    const terraAtiva = reguaTerra && reguaTerraOrigEl && !reguaTerraOrigEl.readOnly;

    if (terraAtiva) {
        const borneTerraOrigEl = document.getElementById('borne_terra_orig');
        const veiaTerraOrigEl  = document.getElementById('veia_terra_orig');
        const borneTerraDestEl = document.getElementById('borne_terra_dest');
        const veiaTerraDestEl  = document.getElementById('veia_terra_dest');

        regua_terra = {
            regua_orig: reguaTerraOrigEl ? reguaTerraOrigEl.value : "",
            regua_dest: reguaTerraDestEl ? reguaTerraDestEl.value : "",
            bornes: [
                {
                    borne_orig: borneTerraOrigEl ? borneTerraOrigEl.value : "",
                    veia_orig:  veiaTerraOrigEl  ? veiaTerraOrigEl.value  : "",
                    borne_dest: borneTerraDestEl ? borneTerraDestEl.value : "",
                    veia_dest:  veiaTerraDestEl  ? veiaTerraDestEl.value  : ""
                }
            ]
        };
    }

    // 6) RÉGUA NEUTRO (só se estiver ativa)
    let regua_neutro;
    const reguaNeutroOrigEl = document.getElementById('regua_neutro_orig');
    const reguaNeutroDestEl = document.getElementById('regua_neutro_dest');

    const neutroAtivo = reguaNeutro && reguaNeutroOrigEl && !reguaNeutroOrigEl.readOnly;

    if (neutroAtivo) {
        const borneNeutroOrigEl = document.getElementById('borne_neutro_orig');
        const veiaNeutroOrigEl  = document.getElementById('veia_neutro_orig');
        const borneNeutroDestEl = document.getElementById('borne_neutro_dest');
        const veiaNeutroDestEl  = document.getElementById('veia_neutro_dest');

        regua_neutro = {
            regua_orig: reguaNeutroOrigEl ? reguaNeutroOrigEl.value : "",
            regua_dest: reguaNeutroDestEl ? reguaNeutroDestEl.value : "",
            bornes: [
                {
                    borne_orig: borneNeutroOrigEl ? borneNeutroOrigEl.value : "",
                    veia_orig:  veiaNeutroOrigEl  ? veiaNeutroOrigEl.value  : "",
                    borne_dest: borneNeutroDestEl ? borneNeutroDestEl.value : "",
                    veia_dest:  veiaNeutroDestEl  ? veiaNeutroDestEl.value  : ""
                }
            ]
        };
    }

    // 7) Objeto final – só adicionamos chaves de régua que realmente existem / estão ativas
    tabelaBornes = {
        id_fg: idFg,
        formacao: formacao,
        codigo_material: codigoMaterial,
        regua_fase: regua_fase
    };

    if (terraAtiva) {
        tabelaBornes.regua_terra = regua_terra;
    }

    if (neutroAtivo) {
        tabelaBornes.regua_neutro = regua_neutro;
    }

    // 8) CSRF
    const csrfInput = document.querySelector('[name=csrfmiddlewaretoken]');
    const csrfToken = csrfInput ? csrfInput.value : '';

    console.log("Payload bornes:", tabelaBornes);

    $.ajax({
        type: "POST",
        url: "BornesConfigOs/",
        dataType: "json",
        data: {
            csrfmiddlewaretoken: csrfToken,
            id_fg: idFg,
            tabela_bornes: JSON.stringify(tabelaBornes),
        },
        success: function (response){

            debugger;
            resultMsg = response['result_msg']
            resultIcon = response['result_icon']
            swalAlert(false, resultMsg, resultIcon, false)
        }
    });
}

function carregaCamposBornesConfig(sisLig, tipFunc, tipCab){

    document.getElementById('sistema-ligacao').value = sisLig;
    document.getElementById('tipo-funcao').value = tipFunc;
    document.getElementById('formacao-cabo').value = tipCab;

}

/*
 *
 *
 * @param
 * @returns
 */
function carregaCamposLinhasBornesConfig(quantLinFase, regT, regN) {

    let tbody = document.querySelector("#table-borne tbody");
    tbody.innerHTML = '';

    for (let i = 0; i < quantLinFase; i++){
        let newRow = document.createElement("tr");
        newRow.innerHTML = `
            <td class="border"><input type="text" class="form-control" id="borne_orig_${i}"></td>
            <td class="border"><input type="text" class="form-control" readonly id="veia_orig_${i}"></td>
            <td class="border"><input type="text" class="form-control" id="borne_dest_${i}"></td>
            <td class="border"><input type="text" class="form-control" readonly id="veia_dest_${i}"></td>
        `;
        tbody.appendChild(newRow);
    }

    /*
    *
    *
    * @param
    * @returns
    */
    function linhaRegua(nome, sufixo){
        let trRegua = document.createElement("tr");
        trRegua.classList.add("table-primary");   // pra ficar azul igual ao cabeçalho
        trRegua.innerHTML = `
            <td colspan="2" class="text-primary border">
                RÉGUA ${nome}: <input type="text" class="form-control" id="regua_${sufixo}_orig">
            </td>
            <td colspan="2" class="text-primary border">
                RÉGUA ${nome}: <input type="text" class="form-control" id="regua_${sufixo}_dest">
            </td>
        `;
        tbody.appendChild(trRegua);

        // linha de bornes/veias dessa régua
        let trDados = document.createElement("tr");
        trDados.innerHTML = `
            <td class="text-primary border"><input type="text" class="form-control" id="borne_${sufixo}_orig"></td>
            <td class="text-primary border"><input type="text" class="form-control" readonly id="veia_${sufixo}_orig"></td>
            <td class="text-primary border"><input type="text" class="form-control" id="borne_${sufixo}_dest"></td>
            <td class="text-primary border"><input type="text" class="form-control" readonly id="veia_${sufixo}_dest"></td>
        `;
        tbody.appendChild(trDados);
    }

    if (regT) {
        linhaRegua('TERRA', 'terra');
    }

    if (regN) {
        linhaRegua('NEUTRO', 'neutro');
    }
}

function limparVeias(){

    if (typeof quantLinhasFase === 'undefined') return;

    // linhas de fase
    for (let i = 0; i < quantLinhasFase; i++){
        const vo = document.getElementById(`veia_orig_${i}`);
        const vd = document.getElementById(`veia_dest_${i}`);
        const bo = document.getElementById(`borne_orig_${i}`);
        const bd = document.getElementById(`borne_dest_${i}`);

        if (vo) vo.value = "";
        if (vd) vd.value = "";

        if (bo) bo.readOnly = false;
        if (bd) bd.readOnly = false;
    }

    // terra / neutro – zera cores e desbloqueia campos
    const veiaTerraOrig   = document.getElementById('veia_terra_orig');
    const veiaTerraDest   = document.getElementById('veia_terra_dest');
    const veiaNeutroOrig  = document.getElementById('veia_neutro_orig');
    const veiaNeutroDest  = document.getElementById('veia_neutro_dest');

    if (veiaTerraOrig)  veiaTerraOrig.value  = "";
    if (veiaTerraDest)  veiaTerraDest.value  = "";
    if (veiaNeutroOrig) veiaNeutroOrig.value = "";
    if (veiaNeutroDest) veiaNeutroDest.value = "";

    const regTerraOrig    = document.getElementById('regua_terra_orig');
    const regTerraDest    = document.getElementById('regua_terra_dest');
    const borneTerraOrig  = document.getElementById('borne_terra_orig');
    const borneTerraDest  = document.getElementById('borne_terra_dest');

    if (regTerraOrig)   regTerraOrig.readOnly   = false;
    if (regTerraDest)   regTerraDest.readOnly   = false;
    if (borneTerraOrig) borneTerraOrig.readOnly = false;
    if (borneTerraDest) borneTerraDest.readOnly = false;

    const regNeutroOrig   = document.getElementById('regua_neutro_orig');
    const regNeutroDest   = document.getElementById('regua_neutro_dest');
    const borneNeutroOrig = document.getElementById('borne_neutro_orig');
    const borneNeutroDest = document.getElementById('borne_neutro_dest');

    if (regNeutroOrig)   regNeutroOrig.readOnly   = false;
    if (regNeutroDest)   regNeutroDest.readOnly   = false;
    if (borneNeutroOrig) borneNeutroOrig.readOnly = false;
    if (borneNeutroDest) borneNeutroDest.readOnly = false;
}

function carregaCamposViasCores(formacao){

    // limpa valores e desbloqueia linhas antes de aplicar a nova formação
    limparVeias();
    
    // Limpa o campo de material sempre que trocar de formação
    const inputFormacaoCabo = document.getElementById('formacao-cabo1');
    if (inputFormacaoCabo) {
        inputFormacaoCabo.value = '';
    }

    if (!formacao) {
        return;
    }

    // Busca no back-end se há bornes cadastrados para esta formação
    const selectFuncao = document.getElementById('funcao-nome-os-borne');
    const idFg = selectFuncao ? selectFuncao.value : null;
    
    if (idFg) {
        $.ajax({
            type: "GET",
            data: {'id_fg': idFg, 'formacao': formacao},
            dataType: "json",
            url: "BornesConfigOs/",
            success: function (response) {
                debugger;
                // Se existirem bornes salvos para esta formação
                if (response && response.bornes_salvos && Object.keys(response.bornes_salvos).length > 0) {
                    carregarBornesSalvos(response.bornes_salvos);
                    return; // Não precisa carregar as cores padrão
                }
                
                // Se o backend retornou apenas o código do material (sem bornes cadastrados)
                if (response && response.codigo_material) {
                    const inputFormacaoCabo = document.getElementById('formacao-cabo1');
                    if (inputFormacaoCabo) {
                        inputFormacaoCabo.value = response.codigo_material;
                    }
                }
                
                // Carrega as cores padrão (não sobrescreve o material se já foi preenchido)
                carregarCoresFormacao(formacao);
            },
            error: function() {
                // Em caso de erro, carrega as cores padrão
                carregarCoresFormacao(formacao);
            }
        });
    } else {
        // Se não há função selecionada, apenas carrega as cores padrão
        carregarCoresFormacao(formacao);
    }
}

function carregarCoresFormacao(formacao) {
    // Carrega as cores padrão da formação selecionada
    const dadosFormacao = mapaFormacoes[formacao];

    if (!dadosFormacao || Object.keys(dadosFormacao).length === 0) {
        return;
    }

    const codigos = Object.keys(dadosFormacao);
    const codCabo = codigos[0];
    const cores   = (dadosFormacao[codCabo] || []).slice(); // cópia

    if (!cores.length) {
        return;
    }

    const totalLinhasLogicas =
        quantLinhasFase +
        (reguaTerra ? 1 : 0) +
        (reguaNeutro ? 1 : 0);

    // ----------- CASO UNIPOLAR -----------
    if (formacao === 'unipolar') {
        const cor = cores[0];

        // fases
        for (let i = 0; i < quantLinhasFase; i++){
            const vo = document.getElementById(`veia_orig_${i}`);
            const vd = document.getElementById(`veia_dest_${i}`);
            if (vo) vo.value = cor;
            if (vd) vd.value = cor;
        }

        // terra / neutro (se existirem)
        const veiaTerraOrig  = document.getElementById('veia_terra_orig');
        const veiaTerraDest  = document.getElementById('veia_terra_dest');
        const veiaNeutroOrig = document.getElementById('veia_neutro_orig');
        const veiaNeutroDest = document.getElementById('veia_neutro_dest');

        if (veiaTerraOrig)  veiaTerraOrig.value  = cor;
        if (veiaTerraDest)  veiaTerraDest.value  = cor;
        if (veiaNeutroOrig) veiaNeutroOrig.value = cor;
        if (veiaNeutroDest) veiaNeutroDest.value = cor;

        // todas as linhas são usadas → nenhuma precisa ser bloqueada
        // (se por acaso tiver mais linhas que condutores num unipolar, você pode
        //  decidir bloquear manualmente depois, mas pelo seu cenário isso não ocorre)

        // Preenche o campo de material apenas se ainda estiver vazio
        const inputFormacaoCabo = document.getElementById('formacao-cabo1');
        if (inputFormacaoCabo && codCabo && !inputFormacaoCabo.value) {
            inputFormacaoCabo.value = codCabo;
        }

        return;
    }

    // ----------- CASOS MULTIPOLARES -----------

    let idxCor   = 0; // índice na lista de cores
    let linhasUsadas = 0; // número de "linhas lógicas" que receberam cor

    // 1) linhas de fase
    for (let i = 0; i < quantLinhasFase && idxCor < cores.length; i++, idxCor++){
        const cor = cores[idxCor];
        const vo  = document.getElementById(`veia_orig_${i}`);
        const vd  = document.getElementById(`veia_dest_${i}`);
        if (vo) vo.value = cor;
        if (vd) vd.value = cor;
        linhasUsadas++;
    }

    // 2) régua TERRA
    if (reguaTerra && idxCor < cores.length) {
        const corTerra = cores[idxCor];
        const veiaTerraOrig = document.getElementById('veia_terra_orig');
        const veiaTerraDest = document.getElementById('veia_terra_dest');
        if (veiaTerraOrig) veiaTerraOrig.value = corTerra;
        if (veiaTerraDest) veiaTerraDest.value = corTerra;
        idxCor++;
        linhasUsadas++;
    }

    // 3) régua NEUTRO
    if (reguaNeutro && idxCor < cores.length) {
        const corNeutro = cores[idxCor];
        const veiaNeutroOrig = document.getElementById('veia_neutro_orig');
        const veiaNeutroDest = document.getElementById('veia_neutro_dest');
        if (veiaNeutroOrig) veiaNeutroOrig.value = corNeutro;
        if (veiaNeutroDest) veiaNeutroDest.value = corNeutro;
        idxCor++;
        linhasUsadas++;
    }

    // bloqueia todas as linhas que NÃO receberam cor
    bloquearLinhasNaoUsadas(linhasUsadas, totalLinhasLogicas);

    // Preenche o campo de material apenas se ainda estiver vazio
    const inputFormacaoCabo = document.getElementById('formacao-cabo1');
    if (inputFormacaoCabo && codCabo && !inputFormacaoCabo.value) {
        inputFormacaoCabo.value = codCabo;
    }
}

function preencherVeiasReguas(corTerra, corNeutro){
    // TERRA
    if (reguaTerra && corTerra) {
        const veiaTerraOrig = document.getElementById('veia_terra_orig');
        const veiaTerraDest = document.getElementById('veia_terra_dest');
        if (veiaTerraOrig) veiaTerraOrig.value = corTerra;
        if (veiaTerraDest) veiaTerraDest.value = corTerra;
    }

    // NEUTRO
    if (reguaNeutro && corNeutro) {
        const veiaNeutroOrig = document.getElementById('veia_neutro_orig');
        const veiaNeutroDest = document.getElementById('veia_neutro_dest');
        if (veiaNeutroOrig) veiaNeutroOrig.value = corNeutro;
        if (veiaNeutroDest) veiaNeutroDest.value = corNeutro;
    }
}

function bloquearLinhasNaoUsadas(linhasUsadas, totalLinhasLogicas){

    // índice lógico:
    // 0 .. quantLinhasFase-1  -> linhas de fase
    // quantLinhasFase        -> régua TERRA (se existir)
    // quantLinhasFase + 1    -> régua NEUTRO (se existir)

    for (let idx = linhasUsadas; idx < totalLinhasLogicas; idx++){

        if (idx < quantLinhasFase) {
            // linha de fase "sobrando"
            const bo = document.getElementById(`borne_orig_${idx}`);
            const bd = document.getElementById(`borne_dest_${idx}`);
            if (bo) bo.readOnly = true;
            if (bd) bd.readOnly = true;
            // veias já estão vazias e readonly pelo HTML
        } else {
            // linhas de régua
            let offset = idx - quantLinhasFase;

            if (reguaTerra && offset === 0) {
                // RÉGUA TERRA
                const regO = document.getElementById('regua_terra_orig');
                const regD = document.getElementById('regua_terra_dest');
                const bo   = document.getElementById('borne_terra_orig');
                const bd   = document.getElementById('borne_terra_dest');

                if (regO) regO.readOnly = true;
                if (regD) regD.readOnly = true;
                if (bo)   bo.readOnly   = true;
                if (bd)   bd.readOnly   = true;

            } else {
                // pode ser NEUTRO
                offset -= (reguaTerra ? 1 : 0);
                if (reguaNeutro && offset === 0) {
                    const regO = document.getElementById('regua_neutro_orig');
                    const regD = document.getElementById('regua_neutro_dest');
                    const bo   = document.getElementById('borne_neutro_orig');
                    const bd   = document.getElementById('borne_neutro_dest');

                    if (regO) regO.readOnly = true;
                    if (regD) regD.readOnly = true;
                    if (bo)   bo.readOnly   = true;
                    if (bd)   bd.readOnly   = true;
                }
            }
        }
    }
}

/*
 * Carrega os bornes salvos no banco de dados para a função selecionada.
 * 
 * @param {bornesSalvos} Objeto com os bornes cadastrados organizados por formação
 * @returns void
 */
function carregarBornesSalvos(bornesSalvos) {
    // Procurar qual formação tem dados
    let formacaoComDados = null;
    let dadosFormacao = null;
    
    for (let formacao in bornesSalvos) {
        if (bornesSalvos[formacao] && bornesSalvos[formacao].reguas && Object.keys(bornesSalvos[formacao].reguas).length > 0) {
            formacaoComDados = formacao;
            dadosFormacao = bornesSalvos[formacao];
            break;
        }
    }
    
    if (!formacaoComDados || !dadosFormacao) {
        return; // Não há dados salvos
    }
    
    // Selecionar a formação no dropdown
    const selectFormacao = document.getElementById('funcao-tipo-formacao');
    if (selectFormacao) {
        selectFormacao.value = formacaoComDados;
    }
    
    // Preencher o código do material no campo formacao-cabo1
    const inputFormacaoCabo = document.getElementById('formacao-cabo1');
    if (inputFormacaoCabo && dadosFormacao.codigo_material) {
        inputFormacaoCabo.value = dadosFormacao.codigo_material;
    }
    
    const reguas = dadosFormacao.reguas;
    
    // Preencher régua FASE
    if (reguas.fase) {
        const reguaFaseData = reguas.fase;
        
        // Preencher cabeçalho da régua origem
        const reguaFaseOrigInput = document.getElementById('regua_fase_orig');
        if (reguaFaseOrigInput && reguaFaseData.regua_orig) {
            reguaFaseOrigInput.value = reguaFaseData.regua_orig;
        }
        
        // Preencher cabeçalho da régua destino
        const reguaFaseDestInput = document.getElementById('regua_fase_dest');
        if (reguaFaseDestInput && reguaFaseData.regua_dest) {
            reguaFaseDestInput.value = reguaFaseData.regua_dest;
        }
        
        // Preencher bornes da fase
        if (reguaFaseData.bornes && Array.isArray(reguaFaseData.bornes)) {
            reguaFaseData.bornes.forEach((borne, index) => {
                const borneOrigEl = document.getElementById(`borne_orig_${index}`);
                const veiaOrigEl = document.getElementById(`veia_orig_${index}`);
                const borneDestEl = document.getElementById(`borne_dest_${index}`);
                const veiaDestEl = document.getElementById(`veia_dest_${index}`);
                
                if (borneOrigEl && borne.borne_orig) {
                    borneOrigEl.value = borne.borne_orig;
                }
                if (veiaOrigEl && borne.veia_orig) {
                    veiaOrigEl.value = borne.veia_orig;
                }
                if (borneDestEl && borne.borne_dest) {
                    borneDestEl.value = borne.borne_dest;
                }
                if (veiaDestEl && borne.veia_dest) {
                    veiaDestEl.value = borne.veia_dest;
                }
            });
        }
    }
    
    // Preencher régua TERRA
    if (reguas.terra && reguaTerra) {
        const reguaTerraData = reguas.terra;
        
        const reguaTerraOrigInput = document.getElementById('regua_terra_orig');
        if (reguaTerraOrigInput && reguaTerraData.regua_orig) {
            reguaTerraOrigInput.value = reguaTerraData.regua_orig;
        }
        
        const reguaTerraDestInput = document.getElementById('regua_terra_dest');
        if (reguaTerraDestInput && reguaTerraData.regua_dest) {
            reguaTerraDestInput.value = reguaTerraData.regua_dest;
        }
        
        if (reguaTerraData.bornes && reguaTerraData.bornes.length > 0) {
            const borne = reguaTerraData.bornes[0];
            
            const borneTerraOrigEl = document.getElementById('borne_terra_orig');
            const veiaTerraOrigEl = document.getElementById('veia_terra_orig');
            const borneTerraDestEl = document.getElementById('borne_terra_dest');
            const veiaTerraDestEl = document.getElementById('veia_terra_dest');
            
            if (borneTerraOrigEl && borne.borne_orig) {
                borneTerraOrigEl.value = borne.borne_orig;
            }
            if (veiaTerraOrigEl && borne.veia_orig) {
                veiaTerraOrigEl.value = borne.veia_orig;
            }
            if (borneTerraDestEl && borne.borne_dest) {
                borneTerraDestEl.value = borne.borne_dest;
            }
            if (veiaTerraDestEl && borne.veia_dest) {
                veiaTerraDestEl.value = borne.veia_dest;
            }
        }
    }
    
    // Preencher régua NEUTRO
    if (reguas.neutro && reguaNeutro) {
        const reguaNeutroData = reguas.neutro;
        
        const reguaNeutroOrigInput = document.getElementById('regua_neutro_orig');
        if (reguaNeutroOrigInput && reguaNeutroData.regua_orig) {
            reguaNeutroOrigInput.value = reguaNeutroData.regua_orig;
        }
        
        const reguaNeutroDestInput = document.getElementById('regua_neutro_dest');
        if (reguaNeutroDestInput && reguaNeutroData.regua_dest) {
            reguaNeutroDestInput.value = reguaNeutroData.regua_dest;
        }
        
        if (reguaNeutroData.bornes && reguaNeutroData.bornes.length > 0) {
            const borne = reguaNeutroData.bornes[0];
            
            const borneNeutroOrigEl = document.getElementById('borne_neutro_orig');
            const veiaNeutroOrigEl = document.getElementById('veia_neutro_orig');
            const borneNeutroDestEl = document.getElementById('borne_neutro_dest');
            const veiaNeutroDestEl = document.getElementById('veia_neutro_dest');
            
            if (borneNeutroOrigEl && borne.borne_orig) {
                borneNeutroOrigEl.value = borne.borne_orig;
            }
            if (veiaNeutroOrigEl && borne.veia_orig) {
                veiaNeutroOrigEl.value = borne.veia_orig;
            }
            if (borneNeutroDestEl && borne.borne_dest) {
                borneNeutroDestEl.value = borne.borne_dest;
            }
            if (veiaNeutroDestEl && borne.veia_dest) {
                veiaNeutroDestEl.value = borne.veia_dest;
            }
        }
    }
    
    // Carrega apenas as cores das veias (não faz nova requisição AJAX)
    // Já temos os dados salvos, só precisamos das cores do material
    carregarCoresFormacao(formacaoComDados);
}


/**
 * Verifica se existe material cadastrado antes de permitir o cadastro de bornes/réguas.
 * 
 * @param {number} idFg - ID da função geral (não utilizado diretamente, mas mantido por compatibilidade)
 * @returns {boolean} - true se há material cadastrado, false caso contrário
 */
function materialCadastradoFuncaoOs(idFg){
    // 1. Verifica se há uma formação selecionada
    const selectFormacao = document.getElementById('funcao-tipo-formacao');
    const formacao = selectFormacao ? selectFormacao.value : "";
    
    if (!formacao) {
        console.warn("Nenhuma formação selecionada");
        return false;
    }
    
    // 2. Verifica se há dados no mapa de formações carregado do backend
    const dadosFormacao = mapaFormacoes[formacao];
    
    if (!dadosFormacao || Object.keys(dadosFormacao).length === 0) {
        console.warn(`Nenhum material cadastrado para a formação: ${formacao}`);
        return false;
    }
    
    // 3. Verifica se existe pelo menos um código de material válido
    const codigos = Object.keys(dadosFormacao);
    if (codigos.length === 0 || !codigos[0]) {
        console.warn("Código de material inválido ou inexistente");
        return false;
    }
    
    // 4. Validação adicional: verifica se o campo visual está preenchido na interface
    const inputFormacaoCabo = document.getElementById('formacao-cabo1');
    if (!inputFormacaoCabo || !inputFormacaoCabo.value.trim()) {
        console.warn("Campo de material (formacao-cabo1) está vazio");
        return false;
    }
    
    // Todas as validações passaram - há material cadastrado
    console.log(`✓ Material cadastrado encontrado: ${codigos[0]}`);
    return true;
}