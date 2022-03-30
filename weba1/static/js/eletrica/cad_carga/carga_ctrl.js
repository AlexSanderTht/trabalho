var element_load_wheel = null
function load_element_load_wheel() {
    /**
     *Função para carregar o modal da load wheel
     */
    element_load_wheel = new bootstrap.Modal(document.getElementById("ModalLoadWheel"), {
        backdrop: 'static',
        keyboard: true
    });
}

var element_sim_nao_modal = null
function load_element_sim_nao_modal(Title, Body, YesButonFunction, NoButonFunction) {

document.getElementById('SimNaoModalTitle').innerHTML = Title;
document.getElementById('SimNaoModalBody').innerHTML = Body;
document.getElementById('SimNaoModalBotalSim').onclick = YesButonFunction
document.getElementById('SimNaomodalBotalNao').onclick = NoButonFunction
element_sim_nao_modal = new bootstrap.Modal(document.getElementById('SimNaoModal'), {
    backdrop: 'static',
    keyboard: true
});

}

async function RetornaEquipOs(tipo) {
    /**
     * Função assincrona que faz a busca dos equipamentos por os Busca na tabela de ligação e pega a origem
     * @param {string} tipo - Tipo do equipamento
     * @return {*} - Retorna uma procedure
     */
    const osnum = document.getElementById('OS').title;
    const area = document.getElementById('Area').title;

    let request = await $.ajax({
        url: "/app/eletrica/a1pro/RetornaEquipOs/",
        method: "GET",
        data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPOEQUIP': tipo}
    })
    return request
}

async function RetornaEquipDestTag(Tag, TipoEquip) {
/**
 * Fução assincrona que faz a busca dos equipamentos que estão linkados com a Origem selecionada.
 * @param {string} Tag - Tag do equipamento de origem
 * @param {string} TipoEquip - Tipo do equipamento
 * @return {*} - Retorna uma procedure
 */

const osnum = document.getElementById('OS').title;
const area = document.getElementById('Area').title;

let request = await $.ajax({
    url: "/app/eletrica/a1pro/RetornaEquipDestTag/",
    method: "GET",
    data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TAG': Tag, 'Tipo': TipoEquip}
})
return request
}

async function FillSearchFiled(TipoEquip, TipoGeral) {
    /**
     * Função que preenche as tags dos equipamentos selecionados no campo de origem
     * @param {String} TipoEquip - Tipo de equipamento
     * @param {String} TipoGeral - Tipo geral -> mais referente a tela
     */
    // ClearFields(false)

    if(!element_load_wheel){
        load_element_load_wheel()
    }

    element_load_wheel.show();
    try {
        var Equip = ''
        if (TipoEquip === 'Motores') {
            Equip = 'MO';
        } else if (TipoEquip === 'Transformadores') {
            Equip = 'TR';
        } else if (TipoEquip === 'Paineis') {
            Equip = 'PN';
        } else {
            Equip = 'CA';
        }
        let InfoEquip = await RetornaEquipOs(Equip);
        let EquipValues = ''
        let unique_array = ''
        InfoEquip = InfoEquip['Equips']
        // A variável abaixo seta apenas as tags únicas através do método map.
        unique_array = Array.from(new Set(InfoEquip.map(item => item.tag)))
        for (var i = 0; i < unique_array.length; i++) {
            EquipValues += `<option onclick="FillEquipDest('${unique_array[i]}', '${Equip}')" value=${unique_array[i]}> ${unique_array[i]}</option>`
        }
        document.getElementById(`${TipoGeral}SearchSelect`).innerHTML = EquipValues
    } catch (erro) {
        alert(`Houve um problema: ${erro.message} verifique FillSearchFiled()`);
    }

    element_load_wheel.hide();
}

async function FillSearchEquip(TipoEquip, TipoGeral) {
        /**
         * Função que preenche as tags dos equipamentos selecionados no campo de origem
         * @param {String} TipoEquip - Tipo de equipamento
         * @param {String} TipoGeral - Tipo geral -> mais referente a tela
         */
        // ClearFields(false)

        if(!element_load_wheel){
            load_element_load_wheel()
        }

        element_load_wheel.show();
        try {
            var Equip = ''
            if (TipoEquip === 'Motores') {
                Equip = 'MO';
            } else if (TipoEquip === 'Transformadores') {
                Equip = 'TR';
            } else if (TipoEquip === 'Paineis') {
                Equip = 'PN';
            } else {
                Equip = 'CA';
            }
            let InfoEquip = await RetornaEquipOs(Equip);
            let EquipValues = ''

            InfoEquip = InfoEquip['Equips']
            for (var i = 0; i < InfoEquip.length; i++) {
                EquipValues += `<option onclick="FillInfoLigacaoEquip(${InfoEquip[i]['id']})" value=${InfoEquip[i]['id']}> ${InfoEquip[i]['tag']}</option>`
            }
            document.getElementById(`${TipoGeral}SearchSelect`).innerHTML = EquipValues
        } catch (erro) {
            alert(`Houve um problema: ${erro.message} verifique FillSearchFiled()`);
        }

        element_load_wheel.hide();
    }

async function FillInfoLigacao(IdLigacao) {
    /**
     * Função para preencher todas as informações do Equipamento e também do Destino
     * @param {Int} IdLicacao - Id da tabela TbLicacao
     */
    element_load_wheel.show();
    try {
        let InfoLigacao = await RetornaLigacaoInfo(IdLigacao);
        const Origem = InfoLigacao['Origem']
        /////////////////////////////// area Origem ////////////////////////////////////
        const TipoEquip = Origem['TipoEquip']
        if (TipoEquip === 'MO') {
            document.getElementById('CargaCBMotor').checked = true;
        } else if (TipoEquip === 'PN') {
            document.getElementById('CargaCBPainel').checked = true;
        } else if (TipoEquip === 'CA') {
            document.getElementById('CargaCBCargaAuxiliar').checked = true;
        } else {
            document.getElementById('CargaCBTrafo').checked = true;
        }

        document.getElementById('CargaTag').value = Origem['tag']
        document.getElementById('CargaTag').title = IdLigacao

        $('#FuncaoCarga').val(Origem['funcao'])
        var event = new Event('change')
        document.querySelector("#FuncaoCarga").dispatchEvent(event)
        $('#CargaStatus').val(Origem['status'])

        let cub_nome = Origem['cub']
        let gav_nome = Origem['gav']

        if (cub_nome == null) {
            cub_nome = ''
        }
        if (gav_nome == null) {
            gav_nome = ''
        }

        document.getElementById('CargaCubiculoOrigem').value = cub_nome
        document.getElementById('CargaGavetaOrigem').value = gav_nome
        $('#CargaArea').val(Origem['Area'])
        $('#CargaSubArea').val(Origem['SubArea'])

        ////////////////////// Area Alimentador /////////////////////////////
        const Alimentador = InfoLigacao['Alimentador']
        const TipoEquipDest = Alimentador['TipoEquip']

        document.getElementById('CargaTagDestino').value = Alimentador['tag']

        if (TipoEquipDest === 'PN') {
            document.getElementById('CargaCBPainelDestino').checked = true;
        } else {
            document.getElementById('CargaCBTrafoDestino').checked = true;
        }
        let cub_nome_dest = Alimentador['cub']
        let gav_nome_dest = Alimentador['gav']

        document.getElementById('CargaCubiculoDestino').value = cub_nome_dest
        document.getElementById('CargaGavetaDestino').value = gav_nome_dest

        $('#CargaAreaDestino').val(Alimentador['Area'])
        $('#CargaSubAreaDestino').val(Alimentador['SubArea'])

    } catch (e) {
        alert(`Houve um problema: ${e.message} verifique FillInfoLigacao()`);
    }
    element_load_wheel.hide();
}

async function FillInfoLigacaoEquip(IdLigacao) {
        /**
         * Função para preencher todas as informações do Equipamento e também do Destino
         * @param {Int} IdLicacao - Id da tabela TbLicacao
         */
        element_load_wheel.show();
        try {
            let InfoLigacao = await RetornaLigacaoInfo(IdLigacao);

            //////////////////// DADOS CARGA /////////////////////////////////////////

            const DadosCarga = InfoLigacao['DadosCarga']
            document.getElementById('CargaTagCliente').value = DadosCarga['tagcliente']
            document.getElementById('CargaFluxograma').value = DadosCarga['fluxograma']
            document.getElementById('CargaLocalPlanta').value = DadosCarga['LocalPlanta']
            document.getElementById('CargaPotencia').value = DadosCarga['pot_kw']
            document.getElementById('CargaPotenciaAparente').value = DadosCarga['pot_kva']
            document.getElementById('CargaPotenciaCavalos').value = DadosCarga['pot_cv']
            document.getElementById('CargaCorrente').value = DadosCarga['corrente']
            document.getElementById('CargaTensao').value = DadosCarga['tensao']
            document.getElementById('CargaProtecao').value = DadosCarga['gr_protecao']
            document.getElementById('CargaFornecedor').value = DadosCarga['fornecedor']
            document.getElementById('CargaSinais').value = DadosCarga['sinais']
            document.getElementById('CargaAcessorios').value = DadosCarga['acessorio']
            document.getElementById('CargaCormaConstru').value = DadosCarga['forma_const']
            document.getElementById('CargaFabricante').value = DadosCarga['fabricante']
            document.getElementById('CargaRevisao').value = DadosCarga['rev']

            document.getElementById('CargaDescPT').value = DadosCarga['desc_pt']
            document.getElementById('CargaDescEN').value = DadosCarga['desc_en']
            document.getElementById('CargaObservacao').value = DadosCarga['obs']

            ///////////////////////// MOTOR ///////////////////////////////////////////
            const DadosMotor = InfoLigacao['Motor']
            variavel = DadosMotor;
            if (Object.keys(DadosMotor).length !== 0) {

                document.getElementById('CargRPM').value = DadosMotor['Rotacao']
                document.getElementById('CargaPolos').value = DadosMotor['NPolos']
                document.getElementById('CargaTipoRotor').value = DadosMotor['TipoRotor']
                document.getElementById('CargaTipoMotor').value = DadosMotor['TipoMotor']
                document.getElementById('CargaCarcaca').value = DadosMotor['Carcaca']
                document.getElementById('CargaIpIn').value = DadosMotor['IpIn']
                $('#CargaTipoPartida').val(DadosMotor['Partida'])
                change_tipo_partida()
            } else {
                ClearMotor();
            }
        } catch (e) {
            alert(`Houve um problema: ${e.message} verifique FillInfoLigacaoEquip()`);
        }
        element_load_wheel.hide();
    }

async function RetornaLigacaoInfo(IdLigacao) {
    /**
     * Função que faz a busca das informações do equipamento selecionado na parte de destino
     * @param {int} IdLigacao - Id da tabela TbLigacao
     * @return {*} - Retorna uma procedure
     */
    let request = await $.ajax({
        url: `/app/eletrica/a1pro/RetornaLigacaoInfo/${IdLigacao}/`,
        method: "GET",
        data: {}
    })
    return request
}

function VerifyDatasCargas(Opcao) {
    /**
     * Função que faz a busca das informações do equipamento selecionado na parte de destino
     * @param {String} Opcao - Opção de seleção (Alterar ou Adicionar)
     * @return {*} - Retorna uma procedure
     */
    const Datascargas = GetDatasCargas();

    let request = $.ajax({
        url: `/app/eletrica/a1pro/VerifyDatas/`,
        method: "GET",
        data: {'data': JSON.stringify(Datascargas), 'Opcao': Opcao},
        contentType: "application/json; charset=utf-8"
    }).done(function (data) {
        alert(data['data'])
    })
    return request
}

async function FillEquipDest(TagOrig, TipoEquip) {
    /**
     * Função que preenche as tags dos equipamentos selecionados no campo de Destino
     * @param {String} TagOrig - Tag selecionada na origem
     * @param {String} TipoEquip - Tipo do equipamento
     */
    element_load_wheel.show();
    try {
        let EquipsDest = await RetornaEquipDestTag(TagOrig, TipoEquip);
        var EquipDestValues = ''
        EquipsDest = EquipsDest['Equips']
        for (var i = 0; i < EquipsDest.length; i++) {

            EquipDestValues += `<option onclick="FillInfoLigacao(${EquipsDest[i]['id']})" value=${EquipsDest[i]['id']}> ${EquipsDest[i]['Tag']}</option>`
        }
        document.getElementById(`DestinoSearchSelect`).innerHTML = EquipDestValues
    } catch (e) {
        alert(`Houve um problema: ${e.message} verifique FillEquipDest()`);
    }
    element_load_wheel.hide();
}

async function FillCubsGavs(type, value, GavOrCub) {
    let Tag = null;
    let IdList
    let CubValues = ''

    if (type === 'Alim') {
        Tag = document.getElementById('CargaTagDestino').value
        CubValues = document.getElementById('CargaCubiculoDestino').value

        if (GavOrCub === 'Cub') {
            IdList = 'CubAlimentador'
        } else {
            IdList = 'GavAlimentador'
        }
    } else {
    if (GavOrCub === 'Cub') {
        IdList = 'CubOrigem'
    } else {
        IdList = 'GavOrigem'
    }


    Tag = document.getElementById('CargaTag').value
    CubValues = document.getElementById('CargaCubiculoOrigem').value
}
if (GavOrCub === 'Cub') {
    try {
        let ListCubs = await SearchCub(Tag, value)
        ListCubs = ListCubs['data']
        let ListActualCubs = ``
        for (let i = 0; i < ListCubs.length; i++) {
            ListActualCubs += `<option>${ListCubs[i]}</option>`
        }
        document.getElementById(IdList).innerHTML = ListActualCubs
    } catch (e) {
        alert("Houve um problema na pesquisa dos cubiculos!")
        return null
    }

} else {
    try {
        let ListGavs = await SearchGav(Tag, CubValues, value)
        ListGavs = ListGavs['data']
        let ListActualGavs = ``
        for (let i = 0; i < ListGavs.length; i++) {
            ListActualGavs += `<option>${ListGavs[i]}</option>`
        }
        document.getElementById(IdList).innerHTML = ListActualGavs

    } catch (e) {
        alert("Houve um problema na pesquisa das gavetas!")
        return null
    }

}

}

async function SearchCub(Tag, value) {

    if (!value) {
        value = ' '
    }
    return $.ajax({
        url: `/app/eletrica/a1pro/SearchCub/${Tag}/${value}/`,
        method: "GET",
        data: {},
        contentType: "application/json; charset=utf-8"
    });
}

async function SearchGav(Tag, CubValue, value) {
    if (!value) {
        value = ' '
    }
    if (!CubValue) {
        CubValue = ' '
    }
    return $.ajax({
        url: `/app/eletrica/a1pro/SearchGav/${Tag}/${CubValue}/${value}/`,
        method: "GET",
        data: {},
        contentType: "application/json; charset=utf-8"
    });
}

function GetDatasCargas() {
    /**
     *  Função para enviar as informações alteradas para o backend com o intuito de atualizar os dados
     */
        ///////////////////////////////////// ORIGEM /////////////////////////////////

    const boolIsMotor = document.getElementById('CargaCBMotor').checked
    const boolIsPainel = document.getElementById('CargaCBPainel').checked
    const boolIsCargaAuxiliar = document.getElementById('CargaCBCargaAuxiliar').checked
    const boolIsTrafo = document.getElementById('CargaCBTrafo').checked
    const TagEquipOrig = document.getElementById('CargaTag').value
    const IdLigacao = document.getElementById('CargaTag').title
    const Namefuncao = $('#FuncaoCarga').val()
    const StatusCarga = $('#CargaStatus').val()
    const CubOrigName = document.getElementById('CargaCubiculoOrigem').value
    const GavOrigName = document.getElementById('CargaGavetaOrigem').value
    const AreaOrigem = $('#CargaArea').val()
    const SubAreaOrigem = $('#CargaSubArea').val()


    ////////////////////// Area Alimentador /////////////////////////////

    const TagEquipDest = document.getElementById('CargaTagDestino').value
    const boolIsPainelDest = document.getElementById('CargaCBPainelDestino').checked
    const boolIsTrafoDest = document.getElementById('CargaCBTrafoDestino').checked
    const CubDestName = document.getElementById('CargaCubiculoDestino').value
    const GavDestName = document.getElementById('CargaGavetaDestino').value
    const AreaDest = $('#CargaAreaDestino').val()
    const SubAreaDest = $('#CargaSubAreaDestino').val()

    const Alimentador = {
        'tag_alimentador': TagEquipDest,
        'tipo_alimentador': {'PN': boolIsPainelDest, 'TR': boolIsTrafoDest},
        'cub': CubDestName,
        'gav': GavDestName,
        'Area': AreaDest,
        'SubArea': SubAreaDest
    }

    const Origem = {
        'tipo_carga': {'PN': boolIsPainel, 'MO': boolIsMotor, 'CA': boolIsCargaAuxiliar, 'TR': boolIsTrafo},
        'tag_projeto': TagEquipOrig,
        'funcao': Namefuncao,
        'status': StatusCarga,
        'cub': CubOrigName,
        'gav': GavOrigName,
        'Area': AreaOrigem,
        'SubArea': SubAreaOrigem,
        'IdLigacao': IdLigacao
    }

    return {'Origem': Origem, 'Alimentador': Alimentador}
}

function OpenModalAreYouSureExclude() {
const id_ligacao = document.getElementById('CargaTag').title
if (id_ligacao) {
    const Title = 'Exclusão!'
    const Body = 'Você tem certeza que deseja excluir?'
    const YesButonFunction = DeleteLigacao;
    load_element_sim_nao_modal(Title, Body, YesButonFunction, null);
    element_sim_nao_modal.show()
} else {
    alert("Não há uma ligação selecionada!")
}
}

function OpenModalAreYouSureAlterar() {
    const id_ligacao = document.getElementById('CargaTag').title
    if (id_ligacao) {
        const Title = 'Alteração!'
        const Body = 'Você quer Alterar todos os Alimentadores?'
        const YesButonFunction = ChangeAllLicacao;
        const NoButtonFunction = ChangeUniqueLigacao;
        load_element_sim_nao_modal(Title, Body, YesButonFunction, NoButtonFunction);
        element_sim_nao_modal.show()
    } else {
        alert("Não há uma ligação selecionada!")
    }
}

function DeleteLigacao() {
    const id_ligacao = document.getElementById('CargaTag').title

    $.ajax({
        url: `/app/eletrica/a1pro/DeleteLigacao/${id_ligacao}/`,
        method: "GET",
        data: {},
        contentType: "application/json; charset=utf-8"
    }).done(function (data) {

        alert(data['data'])
        document.location.reload(true)
    })

}

function ChangeUniqueLigacao(){
    VerifyDatasCargas('MudarUnicaLigacao')
    // document.location.reload(true)
}

function ChangeAllLicacao(){
    VerifyDatasCargas('MudarTodasLigacao')
    // document.location.reload(true)
}



function ClearMotor() {
    /**
     * Função para limpar as informações do motor
     */
    document.getElementById('CargRPM').value = ''
    document.getElementById('CargaPolos').value = ''
    document.getElementById('CargaTipoRotor').value = ''
    document.getElementById('CargaTipoMotor').value = ''
    document.getElementById('CargaCarcaca').value = ''
    document.getElementById('CargaIpIn').value = ''
    document.getElementById('CargaPartidaDescricao').value = ''
    document.getElementById('CargaPartidaTipo').value = ''
    $('#CargaTipoPartida').val('---')
}

function ClearCarga() {
    /**
     *Função para limpar as informações do Equipamento
     */
    document.getElementById('CargaTagCliente').value = ''
    document.getElementById('CargaFluxograma').value = ''
    document.getElementById('CargaLocalPlanta').value = ''
    document.getElementById('CargaPotencia').value = ''
    document.getElementById('CargaPotenciaAparente').value = ''
    document.getElementById('CargaPotenciaCavalos').value = ''
    document.getElementById('CargaCorrente').value = ''
    document.getElementById('CargaTensao').value = ''
    document.getElementById('CargaProtecao').value = ''
    document.getElementById('CargaFornecedor').value = ''
    document.getElementById('CargaSinais').value = ''
    document.getElementById('CargaAcessorios').value = ''
    document.getElementById('CargaCormaConstru').value = ''
    document.getElementById('CargaFabricante').value = ''
    document.getElementById('CargaRevisao').value = ''
    document.getElementById('CargaDescPT').value = ''
    document.getElementById('CargaDescEN').value = ''
    document.getElementById('CargaObservacao').value = ''
}

function ClearAlimentador() {
    /**
     * Função para limpar as informações do Alimentador
     */
    document.getElementById('CargaTagDestino').value = ''
    document.getElementById('CargaCBPainelDestino').checked = false;
    document.getElementById('CargaCBTrafoDestino').checked = false;
    document.getElementById('CargaCubiculoDestino').value = ''
    document.getElementById('CargaGavetaDestino').value = ''
    $('#CargaAreaDestino').val('---')
    $('#CargaSubAreaDestino').val('---')
}

function ClearOrigem() {
    /**
     *Função para limpar as informações da Origem
     */
    document.getElementById('CargaCBMotor').checked = false;
    document.getElementById('CargaCBPainel').checked = false;
    document.getElementById('CargaCBCargaAuxiliar').checked = false;
    document.getElementById('CargaCBTrafo').checked = false;
    document.getElementById('CargaTag').value = ''
    document.getElementById('CargaTag').title = ''
    $('#FuncaoCarga').val('---')
    $('#CargaStatus').val('---')
    document.getElementById('CargaCubiculoOrigem').value = ''
    document.getElementById('CargaGavetaOrigem').value = ''
    $('#CargaArea').val('---')
    $('#CargaSubArea').val('---')
    document.getElementById('TipoFuncaoCarga').value = ''
}

function ClearFieldsEquip(all) {
    /**
     * Função que limpa todos os campos e pelo parametro consegue-se limpar também os campos de busca
     * @param {boolean} all - Se true limpa tudo, Se false Limpa apenas as informações da ligação
     */
    if (all === true) {
        document.getElementById(`CargasSearchSelect`).innerHTML = ''
    }
    ClearCarga()
    ClearMotor()
}

function ClearFields(all) {
    /**
     * Função que limpa todos os campos e pelo parametro consegue-se limpar também os campos de busca
     * @param {boolean} all - Se true limpa tudo, Se false Limpa apenas as informações da ligação
     */
    if (all === true) {
        document.getElementById(`CargasSearchSelect`).innerHTML = ''
        document.getElementById(`DestinoSearchSelect`).innerHTML = ''
    }
    ClearOrigem()
    ClearAlimentador()
}


// async function RetornaEquipOs(tipo) {
//     /**
//      * Função assincrona que faz a busca dos equipamentos por os Busca na tabela de ligação e pega a origem
//      * @param {string} tipo - Tipo do equipamento
//      * @return {*} - Retorna uma procedure
//      */
//     const osnum = document.getElementById('OS').title;
//     const area = document.getElementById('Area').title;
//
//     let request = await $.ajax({
//         url: "/app/eletrica/a1pro/RetornaEquipOs/",
//         method: "GET",
//         data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPOEQUIP': tipo}
//     })
//     return request
// }

// async function RetornaEquipDestTag(Tag, TipoEquip) {
//     /**
//      * Fução assincrona que faz a busca dos equipamentos que estão linkados com a Origem selecionada.
//      * @param {string} Tag - Tag do equipamento de origem
//      * @param {string} TipoEquip - Tipo do equipamento
//      * @return {*} - Retorna uma procedure
//      */
//
//     const osnum = document.getElementById('OS').title;
//     const area = document.getElementById('Area').title;
//
//     let request = await $.ajax({
//         url: "/app/eletrica/a1pro/RetornaEquipDestTag/",
//         method: "GET",
//         data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TAG': Tag, 'Tipo': TipoEquip}
//     })
//     return request
// }

// async function RetornaLigacaoInfo(IdLigacao) {
//     /**
//      * Função que faz a busca das informações do equipamento selecionado na parte de destino
//      * @param {int} IdLigacao - Id da tabela TbLigacao
//      * @return {*} - Retorna uma procedure
//      */
//     let request = await $.ajax({
//         url: `/app/eletrica/a1pro/RetornaLigacaoInfo/${IdLigacao}/`,
//         method: "GET",
//         data: {}
//     })
//     return request
// }

// function VerifyDatasCargas(Opcao) {
//     /**
//      * Função que faz a busca das informações do equipamento selecionado na parte de destino
//      * @param {String} Opcao - Opção de seleção (Alterar ou Adicionar)
//      * @return {*} - Retorna uma procedure
//      */
//     const Datascargas = GetDatasCargas();
//
//     let request = $.ajax({
//         url: `/app/eletrica/a1pro/VerifyDatas/`,
//         method: "GET",
//         data: {'data': JSON.stringify(Datascargas), 'Opcao': Opcao},
//         contentType: "application/json; charset=utf-8"
//     }).done(function (data) {
//         alert(data['data'])
//     })
//     return request
// }

// var element_load_wheel = null

// function load_element_load_wheel() {
//     /**
//      *Função para carregar o modal da load wheel
//      */
//     element_load_wheel = new bootstrap.Modal(document.getElementById("ModalLoadWheel"), {
//         backdrop: 'static',
//         keyboard: true
//     });
// }

// var element_sim_nao_modal = null

// function load_element_sim_nao_modal(Title, Body, YesButonFunction, NoButonFunction) {
//
//     document.getElementById('SimNaoModalTitle').innerHTML = Title;
//     document.getElementById('SimNaoModalBody').innerHTML = Body;
//     document.getElementById('SimNaoModalBotalSim').onclick = YesButonFunction
//     document.getElementById('SimNaomodalBotalNao').onclick = NoButonFunction
//     element_sim_nao_modal = new bootstrap.Modal(document.getElementById('SimNaoModal'), {
//         backdrop: 'static',
//         keyboard: true
//     });
//
// }

// async function FillSearchFiled(TipoEquip, TipoGeral) {
//     /**
//      * Função que preenche as tags dos equipamentos selecionados no campo de origem
//      * @param {String} TipoEquip - Tipo de equipamento
//      * @param {String} TipoGeral - Tipo geral -> mais referente a tela
//      */
//     ClearFields(false)
//
//     if(!element_load_wheel){
//         load_element_load_wheel()
//     }
//
//     element_load_wheel.show();
//     try {
//         var Equip = ''
//         if (TipoEquip === 'Motores') {
//             Equip = 'MO';
//         } else if (TipoEquip === 'Transformadores') {
//             Equip = 'TR';
//         } else if (TipoEquip === 'Paineis') {
//             Equip = 'PN';
//         } else {
//             Equip = 'CA';
//         }
//         let InfoEquip = await RetornaEquipOs(Equip);
//
//         var EquipValues = ''
//         InfoEquip = InfoEquip['Equips']
//
//         for (var i = 0; i < InfoEquip.length; i++) {
//             EquipValues += `<option onclick="FillEquipDest('${InfoEquip[i]}', '${Equip}'); ClearFields(false)" value=${InfoEquip[i]}> ${InfoEquip[i]}</option>`
//         }
//
//         document.getElementById(`${TipoGeral}SearchSelect`).innerHTML = EquipValues
//     } catch (erro) {
//         alert(`Houve um problema: ${erro.message} verifique FillSearchFiled()`);
//         console.log(erro.message)
//     }
//
//     element_load_wheel.hide();
// }

// var variavel = []

// async function FillEquipDest(TagOrig, TipoEquip) {
//     /**
//      * Função que preenche as tags dos equipamentos selecionados no campo de Destino
//      * @param {String} TagOrig - Tag selecionada na origem
//      * @param {String} TipoEquip - Tipo do equipamento
//      */
//     element_load_wheel.show();
//     // try {
//         let EquipsDest = await RetornaEquipDestTag(TagOrig, TipoEquip);
//         var EquipDestValues = ''
//         EquipsDest = EquipsDest['Equips']
//         for (var i = 0; i < EquipsDest.length; i++) {
//
//             EquipDestValues += `<option onclick="FillInfoLigacao(${EquipsDest[i]['id']})" value=${EquipsDest[i]['id']}> ${EquipsDest[i]['Tag']}</option>`
//         }
//         document.getElementById(`DestinoSearchSelect`).innerHTML = EquipDestValues
//     console.log(EquipsDest)
//     console.log(EquipDestValues)
//     // } catch (e) {
//     //     alert(`Houve um problema: ${e.message} verifique FillEquipDest()`);
//         // console.log(e.message)
//     // }
//     element_load_wheel.hide();
//
// }

// async function FillInfoLigacao(IdLigacao) {
//     /**
//      * Função para preencher todas as informações do Equipamento e também do Destino
//      * @param {Int} IdLicacao - Id da tabela TbLicacao
//      */
//     element_load_wheel.show();
//     try {
//         let InfoLigacao = await RetornaLigacaoInfo(IdLigacao);
//         const Origem = InfoLigacao['Origem']
//         /////////////////////////////// area Origem ////////////////////////////////////
//         const TipoEquip = Origem['TipoEquip']
//         if (TipoEquip === 'MO') {
//             document.getElementById('CargaCBMotor').checked = true;
//         } else if (TipoEquip === 'PN') {
//             document.getElementById('CargaCBPainel').checked = true;
//         } else if (TipoEquip === 'CA') {
//             document.getElementById('CargaCBCargaAuxiliar').checked = true;
//         } else {
//             document.getElementById('CargaCBTrafo').checked = true;
//         }
//
//         document.getElementById('CargaTag').value = Origem['tag']
//         document.getElementById('CargaTag').title = IdLigacao
//
//         $('#FuncaoCarga').val(Origem['funcao'])
//         var event = new Event('change')
//         document.querySelector("#FuncaoCarga").dispatchEvent(event)
//         $('#CargaStatus').val(Origem['status'])
//
//         let cub_nome = Origem['cub']
//         let gav_nome = Origem['gav']
//
//         if (cub_nome == null) {
//             cub_nome = ''
//         }
//         if (gav_nome == null) {
//             gav_nome = ''
//         }
//
//         document.getElementById('CargaCubiculoOrigem').value = cub_nome
//         document.getElementById('CargaGavetaOrigem').value = gav_nome
//         $('#CargaArea').val(Origem['Area'])
//         $('#CargaSubArea').val(Origem['SubArea'])
//
//         ////////////////////// Area Alimentador /////////////////////////////
//         const Alimentador = InfoLigacao['Alimentador']
//         const TipoEquipDest = Alimentador['TipoEquip']
//
//         document.getElementById('CargaTagDestino').value = Alimentador['tag']
//
//         if (TipoEquipDest === 'PN') {
//             document.getElementById('CargaCBPainelDestino').checked = true;
//         } else {
//             document.getElementById('CargaCBTrafoDestino').checked = true;
//         }
//         let cub_nome_dest = Alimentador['cub']
//         let gav_nome_dest = Alimentador['gav']
//
//         document.getElementById('CargaCubiculoDestino').value = cub_nome_dest
//         document.getElementById('CargaGavetaDestino').value = gav_nome_dest
//
//         $('#CargaAreaDestino').val(Alimentador['Area'])
//         $('#CargaSubAreaDestino').val(Alimentador['SubArea'])
//
//         //////////////////// DADOS CARGA /////////////////////////////////////////
//
//         const DadosCarga = InfoLigacao['DadosCarga']
//         document.getElementById('CargaTagCliente').value = DadosCarga['tagcliente']
//         document.getElementById('CargaFluxograma').value = DadosCarga['fluxograma']
//         document.getElementById('CargaLocalPlanta').value = DadosCarga['LocalPlanta']
//         document.getElementById('CargaPotencia').value = DadosCarga['pot_kw']
//         document.getElementById('CargaPotenciaAparente').value = DadosCarga['pot_kva']
//         document.getElementById('CargaPotenciaCavalos').value = DadosCarga['pot_cv']
//         document.getElementById('CargaCorrente').value = DadosCarga['corrente']
//         document.getElementById('CargaTensao').value = DadosCarga['tensao']
//         document.getElementById('CargaProtecao').value = DadosCarga['gr_protecao']
//         document.getElementById('CargaFornecedor').value = DadosCarga['fornecedor']
//         document.getElementById('CargaSinais').value = DadosCarga['sinais']
//         document.getElementById('CargaAcessorios').value = DadosCarga['acessorio']
//         document.getElementById('CargaCormaConstru').value = DadosCarga['forma_const']
//         document.getElementById('CargaFabricante').value = DadosCarga['fabricante']
//         document.getElementById('CargaRevisao').value = DadosCarga['rev']
//
//         document.getElementById('CargaDescPT').value = DadosCarga['desc_pt']
//         document.getElementById('CargaDescEN').value = DadosCarga['desc_en']
//         document.getElementById('CargaObservacao').value = DadosCarga['obs']
//
//         ///////////////////////// MOTOR ///////////////////////////////////////////
//         const DadosMotor = InfoLigacao['Motor']
//         variavel = DadosMotor;
//         if (Object.keys(DadosMotor).length !== 0) {
//
//             document.getElementById('CargRPM').value = DadosMotor['Rotacao']
//
//             document.getElementById('CargaPolos').value = DadosMotor['NPolos']
//
//             document.getElementById('CargaTipoRotor').value = DadosMotor['TipoRotor']
//             document.getElementById('CargaTipoMotor').value = DadosMotor['TipoMotor']
//             document.getElementById('CargaCarcaca').value = DadosMotor['Carcaca']
//             document.getElementById('CargaIpIn').value = DadosMotor['IpIn']
//             $('#CargaTipoPartida').val(DadosMotor['Partida'])
//             change_tipo_partida()
//         } else {
//             ClearMotor();
//         }
//     } catch (e) {
//         alert(`Houve um problema: ${e.message} verifique FillInfoLigacao()`);
//     }
//     element_load_wheel.hide();
// }

// function ClearMotor() {
//     /**
//      * Função para limpar as informações do motor
//      */
//     document.getElementById('CargRPM').value = ''
//     document.getElementById('CargaPolos').value = ''
//     document.getElementById('CargaTipoRotor').value = ''
//     document.getElementById('CargaTipoMotor').value = ''
//     document.getElementById('CargaCarcaca').value = ''
//     document.getElementById('CargaIpIn').value = ''
//     document.getElementById('CargaPartidaDescricao').value = ''
//     document.getElementById('CargaPartidaTipo').value = ''
//     $('#CargaTipoPartida').val('---')
// }

// function GetDatasCargas() {
//     /**
//      *  Função para enviar as informações alteradas para o backend com o intuito de atualizar os dados
//      */
//         ///////////////////////////////////// ORIGEM /////////////////////////////////
//
//     const boolIsMotor = document.getElementById('CargaCBMotor').checked
//     const boolIsPainel = document.getElementById('CargaCBPainel').checked
//     const boolIsCargaAuxiliar = document.getElementById('CargaCBCargaAuxiliar').checked
//     const boolIsTrafo = document.getElementById('CargaCBTrafo').checked
//     const TagEquipOrig = document.getElementById('CargaTag').value
//     const IdLigacao = document.getElementById('CargaTag').title
//     const Namefuncao = $('#FuncaoCarga').val()
//     const StatusCarga = $('#CargaStatus').val()
//     const CubOrigName = document.getElementById('CargaCubiculoOrigem').value
//     const GavOrigName = document.getElementById('CargaGavetaOrigem').value
//     const AreaOrigem = $('#CargaArea').val()
//     const SubAreaOrigem = $('#CargaSubArea').val()
//
//
//     ////////////////////// Area Alimentador /////////////////////////////
//
//     const TagEquipDest = document.getElementById('CargaTagDestino').value
//     const boolIsPainelDest = document.getElementById('CargaCBPainelDestino').checked
//     const boolIsTrafoDest = document.getElementById('CargaCBTrafoDestino').checked
//     const CubDestName = document.getElementById('CargaCubiculoDestino').value
//     const GavDestName = document.getElementById('CargaGavetaDestino').value
//     const AreaDest = $('#CargaAreaDestino').val()
//     const SubAreaDest = $('#CargaSubAreaDestino').val()
//
//     //////////////////// DADOS CARGA /////////////////////////////////////////
//
//     const TagCliente = document.getElementById('CargaTagCliente').value
//     const Fluxograma = document.getElementById('CargaFluxograma').value
//     const LocalPlanta = document.getElementById('CargaLocalPlanta').value
//     const Potencia = document.getElementById('CargaPotencia').value
//     const PotenciaAparente = document.getElementById('CargaPotenciaAparente').value
//     const PotenciaCavalos = document.getElementById('CargaPotenciaCavalos').value
//     const Corrente = document.getElementById('CargaCorrente').value
//     const Tensao = document.getElementById('CargaTensao').value
//     const Protecao = document.getElementById('CargaProtecao').value
//     const Fonecedor = document.getElementById('CargaFornecedor').value
//     const Sinais = document.getElementById('CargaSinais').value
//     const Acessorios = document.getElementById('CargaAcessorios').value
//     const FormaConstrutiva = document.getElementById('CargaCormaConstru').value
//     const Fabricante = document.getElementById('CargaFabricante').value
//     const Revisao = document.getElementById('CargaRevisao').value
//     const DescPt = document.getElementById('CargaDescPT').value
//     const DescEn = document.getElementById('CargaDescEN').value
//     const Observacao = document.getElementById('CargaObservacao').value
//
//     ///////////////////////// MOTOR ///////////////////////////////////////////
//     const Rotacao = document.getElementById('CargRPM').value
//     const NPolos = document.getElementById('CargaPolos').value
//     const TipoRotor = document.getElementById('CargaTipoRotor').value
//     const TipoMotor = document.getElementById('CargaTipoMotor').value
//     const Carcaca = document.getElementById('CargaCarcaca').value
//     const IpIN = document.getElementById('CargaIpIn').value
//     const PartidaNome = $('#CargaTipoPartida').val()
//
//     const DadosMotor = {
//         'rpm': Rotacao, 'n_polos': NPolos, 't_rotor': TipoRotor,
//         'tipo_motor': TipoMotor, 'carcaca': Carcaca, 'tipo_partida': PartidaNome, 'ip_in': IpIN
//     }
//
//     const DadosCarga = {
//         'tag_cliente': TagCliente, 'fluxograma': Fluxograma, 'localizacao': LocalPlanta,
//         'pot_kw': Potencia, 'pot_kva': PotenciaAparente, 'pot_cv': PotenciaCavalos,
//         'corrente': Corrente, 'tensao': Tensao, 'grau_protecao': Protecao,
//         'fornecedor': Fonecedor, 'desc_pt': DescPt,
//         'desc_en': DescEn, 'forma_constru': FormaConstrutiva, 'fabricante': Fabricante,
//         'ver': Revisao, 'obs': Observacao, 'tipo_sinal': Sinais, 'acessorio': Acessorios
//     }
//
//     const Alimentador = {
//         'tag_alimentador': TagEquipDest,
//         'tipo_alimentador': {'PN': boolIsPainelDest, 'TR': boolIsTrafoDest},
//         'cub': CubDestName,
//         'gav': GavDestName,
//         'Area': AreaDest,
//         'SubArea': SubAreaDest
//     }
//
//     const Origem = {
//         'tipo_carga': {'PN': boolIsPainel, 'MO': boolIsMotor, 'CA': boolIsCargaAuxiliar, 'TR': boolIsTrafo},
//         'tag_projeto': TagEquipOrig,
//         'funcao': Namefuncao,
//         'status': StatusCarga,
//         'cub': CubOrigName,
//         'gav': GavOrigName,
//         'Area': AreaOrigem,
//         'SubArea': SubAreaOrigem,
//         'IdLigacao': IdLigacao
//     }
//
//     return {'Origem': Origem, 'Alimentador': Alimentador, 'DadosCarga': DadosCarga, 'Motor': DadosMotor}
// }

// function OpenModalAreYouSureExclude() {
//     const id_ligacao = document.getElementById('CargaTag').title
//     if (id_ligacao) {
//         const Title = 'Exclusão!'
//         const Body = 'Você tem certeza que deseja excluir?'
//         const YesButonFunction = DeleteLigacao;
//         load_element_sim_nao_modal(Title, Body, YesButonFunction, null);
//         element_sim_nao_modal.show()
//     } else {
//         alert("Não há uma ligação selecionada!")
//     }
// }

// function OpenModalAreYouSureAlterar() {
//     const id_ligacao = document.getElementById('CargaTag').title
//     if (id_ligacao) {
//         const Title = 'Alteração!'
//         const Body = 'Você quer Alterar todos os Alimentadores?'
//         const YesButonFunction = ChangeAllLicacao;
//         const NoButtonFunction = ChangeUniqueLigacao;
//         load_element_sim_nao_modal(Title, Body, YesButonFunction, NoButtonFunction);
//         element_sim_nao_modal.show()
//     } else {
//         alert("Não há uma ligação selecionada!")
//     }
// }

// function DeleteLigacao() {
//     const id_ligacao = document.getElementById('CargaTag').title
//
//     $.ajax({
//         url: `/app/eletrica/a1pro/DeleteLigacao/${id_ligacao}/`,
//         method: "GET",
//         data: {},
//         contentType: "application/json; charset=utf-8"
//     }).done(function (data) {
//
//         alert(data['data'])
//         document.location.reload(true)
//     })
//
// }

// function ChangeUniqueLigacao(){
//     VerifyDatasCargas('MudarUnicaLigacao')
//     document.location.reload(true)
// }
//
// function ChangeAllLicacao(){
//     VerifyDatasCargas('MudarTodasLigacao')
//     document.location.reload(true)
// }
//
// async function FillCubsGavs(type, value, GavOrCub) {
//     let Tag = null;
//     let IdList
//     let CubValues = ''
//
//     if (type === 'Alim') {
//         Tag = document.getElementById('CargaTagDestino').value
//         CubValues = document.getElementById('CargaCubiculoDestino').value
//
//         if (GavOrCub === 'Cub') {
//             IdList = 'CubAlimentador'
//         } else {
//             IdList = 'GavAlimentador'
//         }
//     } else {
//         if (GavOrCub === 'Cub') {
//             IdList = 'CubOrigem'
//         } else {
//             IdList = 'GavOrigem'
//         }
//
//
//         Tag = document.getElementById('CargaTag').value
//         CubValues = document.getElementById('CargaCubiculoOrigem').value
//     }
//     if (GavOrCub === 'Cub') {
//         try {
//             let ListCubs = await SearchCub(Tag, value)
//             ListCubs = ListCubs['data']
//             let ListActualCubs = ``
//             for (let i = 0; i < ListCubs.length; i++) {
//                 ListActualCubs += `<option>${ListCubs[i]}</option>`
//             }
//             document.getElementById(IdList).innerHTML = ListActualCubs
//         } catch (e) {
//             alert("Houve um problema na pesquisa dos cubiculos!")
//             return null
//         }
//
//     } else {
//         try {
//             let ListGavs = await SearchGav(Tag, CubValues, value)
//             ListGavs = ListGavs['data']
//             let ListActualGavs = ``
//             for (let i = 0; i < ListGavs.length; i++) {
//                 ListActualGavs += `<option>${ListGavs[i]}</option>`
//             }
//             document.getElementById(IdList).innerHTML = ListActualGavs
//
//         } catch (e) {
//             alert("Houve um problema na pesquisa das gavetas!")
//             return null
//         }
//
//     }
//
// }

// async function SearchCub(Tag, value) {
//
//     if (!value) {
//         value = ' '
//     }
//     return $.ajax({
//         url: `/app/eletrica/a1pro/SearchCub/${Tag}/${value}/`,
//         method: "GET",
//         data: {},
//         contentType: "application/json; charset=utf-8"
//     });
// }

// async function SearchGav(Tag, CubValue, value) {
//     if (!value) {
//         value = ' '
//     }
//     if (!CubValue) {
//         CubValue = ' '
//     }
//     return $.ajax({
//         url: `/app/eletrica/a1pro/SearchGav/${Tag}/${CubValue}/${value}/`,
//         method: "GET",
//         data: {},
//         contentType: "application/json; charset=utf-8"
//     });
//
// }

