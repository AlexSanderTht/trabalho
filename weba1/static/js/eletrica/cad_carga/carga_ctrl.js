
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

async function FilterPainelOs(TipoPainel){
    /**
     * Aqui acontece toda a magina do filtro de tipos de paineis, onde é pego os dados de acordo com o seu tipo de painel e preenche o select dos paineis
     * @TipoPainel {string} - Tipo do painel
     */
    ClearFieldsEquip(true)
    var DatasPaineis = await RetornaPaineisOs(TipoPainel)
    var OptionsPaineisFiltereds = ``
    for(let i = 0; i < DatasPaineis['PAINEIS'].length; i++){
        let paineis = DatasPaineis['PAINEIS'][i]
        OptionsPaineisFiltereds += `<option onclick="FillInfoEquip(${paineis['id']}, 'PN')" value=${paineis['id']}> ${paineis['tag']}</option>`
    }
    document.getElementById(`CargasSearchSelect`).innerHTML = OptionsPaineisFiltereds

}

async function RetornaPaineisOs(TipoPainel){
    /**
     * Funçãozona cabrera que faz uma request GET com o back-end com o tipo de painel retornar os paineis filtrados
     * @TipoPainel {string} - Tipo do Painel
     * @return {*} - Retorna uma procedure
     */
    const osnum = document.getElementById('OS').title;
    const area = document.getElementById('Area').title;
    let request = await $.ajax({
        url: "/app/eletrica/a1pro/FilterPaineisOs/",
        method: "GET",
        data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPOPAINEL': TipoPainel}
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

function onload_page_eqp(){
    /**
     * Executa as funções abaixo ao carregar a pagina html
     */
    verify_hierarchy_in_screen('eqp');
    load_element_load_wheel();
    working_buttons_types_paineis(true);
    ClearCarga();
}

async function FillSearchEquip(TipoEquip, TipoGeral) {
        /**
         * Função que preenche as tags dos equipamentos selecionados no campo de origem
         * @param {String} TipoEquip - Tipo de equipamento
         * @param {String} TipoGeral - Tipo geral -> mais referente a tela
         */

        //ClearFields(true)
        ClearFieldsEquip(true)
        disabled_radios_carga(false)
        if(!element_load_wheel){
            load_element_load_wheel()
        }
        element_load_wheel.show();
        try {
            var Equip = ''
            let hide = true
            if (TipoEquip === 'Motores') {
                Equip = 'MO';
            } else if (TipoEquip === 'Transformadores') {
                Equip = 'TR';
            } else if (TipoEquip === 'Paineis') {
                Equip = 'PN';
                hide = false
            } else if (TipoEquip === 'Barramento'){
                Equip = 'BR'
            } else {
                Equip = 'CA';
            }
            working_buttons_types_paineis(hide)
            let InfoEquip = await RetornaEquipOs(Equip);
            let EquipValues = ''

            InfoEquip = InfoEquip['Equips']
            for (var i = 0; i < InfoEquip.length; i++) {
                EquipValues += `<option onclick="FillInfoEquip(${InfoEquip[i]['id']}, '${Equip}')" value=${InfoEquip[i]['id']}> ${InfoEquip[i]['tag']}</option>`
            }
            document.getElementById(`${TipoGeral}SearchSelect`).innerHTML = EquipValues
        } catch (erro) {
            alert(`Houve um problema: ${erro.message} verifique FillSearchFiled()`);
        }

        element_load_wheel.hide();
    }

function disabled_radios_carga(disabled){
    let inputs_radio_carga = document.querySelectorAll('[name="eqp-datas-carga-type"]')
    for(let i = 0; i < inputs_radio_carga.length; i++){
       inputs_radio_carga[i].disabled=disabled
    }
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
async function FillInfoEquip(IdEqp, Equip) {
        /**
         * Função para preencher todas as informações do Equipamento e também do Destino
         * @param {Int} IdLicacao - Id da tabela TbLicacao
         */
        element_load_wheel.show();
        try {
            let InfoEqp = await RetornaEqpInfo(IdEqp);
            let inputs_radio_carga = document.querySelectorAll('[name="eqp-datas-carga-type"]')
            for(let i = 0; i < inputs_radio_carga.length; i++){
               if(Equip == inputs_radio_carga[i].value){
                   inputs_radio_carga[i].checked=true
               }
               else{
                   inputs_radio_carga[i].checked=false
               }
               inputs_radio_carga[i].disabled=true
            }
            //////////////////// DADOS CARGA /////////////////////////////////////////

            const DadosEqp = InfoEqp['Eqp']
            document.getElementById('CargaTagCliente').value = DadosEqp['tag_cliente']
            document.getElementById('CargaFluxograma').value = DadosEqp['fluxograma']
            document.getElementById('CargaLocalPlanta').value = DadosEqp['local_planta']
            document.getElementById('CargaPotencia').value = DadosEqp['pot_kw']
            document.getElementById('CargaPotenciaAparente').value = DadosEqp['pot_kva']
            document.getElementById('CargaPotenciaCavalos').value = DadosEqp['pot_cv']
            document.getElementById('CargaCorrente').value = DadosEqp['corrente']
            document.getElementById('CargaTagEqp').value = DadosEqp['tag_eqp']
            document.getElementById('CargaTensao').value = DadosEqp['tensao']
            document.getElementById('CargaProtecao').value = DadosEqp['grau_prot']
            document.getElementById('CargaFornecedor').value = DadosEqp['fornecedor']
            document.getElementById('CargaStatus').value = DadosEqp['status']
            //document.getElementById('CargaAcessorios').value = DadosEqp['acessorio']
            document.getElementById('CargaCormaConstru').value = DadosEqp['forma_construtiva']
            document.getElementById('CargaFabricante').value = DadosEqp['fabricante']
            document.getElementById('CargaRevisao').value = DadosEqp['rev']
            document.getElementById('CargaDescPT').value = DadosEqp['desc_pt']
            document.getElementById('CargaDescEN').value = DadosEqp['desc_en']
            document.getElementById('CargaObservacao').value = DadosEqp['obs']
            $('#CargaArea').val(DadosEqp['area'])
            await change_area_eqps()
            $('#CargaSubArea').val(DadosEqp['sub_area'])

            ///////////////////////// MOTOR ///////////////////////////////////////////
            if (InfoEqp['Motor']){
                const DadosMotor = InfoEqp['Motor']
                document.getElementById('CargRPM').value = DadosMotor['rotacao']
                document.getElementById('CargaPolos').value = DadosMotor['npolos']
                document.getElementById('CargaTipoRotor').value = DadosMotor['tipo_rotor']
                document.getElementById('CargaTipoMotor').value = DadosMotor['tipo_motor']
                document.getElementById('CargaCarcaca').value = DadosMotor['carcaca']
                document.getElementById('CargaIpIn').value = DadosMotor['ip_in']
                $('#CargaTipoPartida').val(DadosMotor['Partida'])
                change_tipo_partida()
            }
            else{
                ClearMotor();
            }
         } catch (e) {
             alert(`Houve um problema: ${e.message} verifique FillInfoLigacaoEquip()`);
        }
         element_load_wheel.hide();
    }

async function RetornaEqpInfo(id_eqp){
    /**
     * Função que faz a busca das informações do equipamento selecionado
     * @param {int} id_eqp - Id da tabela TbEquipEletric
     * @return {*} - Retorna uma procedure
     */
    let request = await $.ajax({
        url: `/app/eletrica/a1pro/RetornaEqpInfo/${id_eqp}/`,
        method: "GET",
        data: {}
    })
    return request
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
    let inputs_radio_carga = document.querySelectorAll('[name="eqp-datas-carga-type"]')
    for(let i = 0; i < inputs_radio_carga.length; i++){
        inputs_radio_carga[i].checked=false
    }
    disabled_radios_carga(false)
    document.getElementById('CargaTagCliente').value = ''
    document.getElementById('CargaFluxograma').value = ''
    document.getElementById('CargaLocalPlanta').value = ''
    document.getElementById('CargaPotencia').value = ''
    document.getElementById('CargaPotenciaAparente').value = ''
    document.getElementById('CargaPotenciaCavalos').value = ''
    document.getElementById('CargaCorrente').value = ''
    document.getElementById('CargaTensao').value = ''
    document.getElementById('CargaProtecao').value = ''
    document.getElementById('CargaTagEqp').value = ''
    document.getElementById('CargaFornecedor').value = ''
    document.getElementById('CargaStatus').value = ''
    document.getElementById('CargaAcessorios').value = ''
    document.getElementById('CargaCormaConstru').value = ''
    document.getElementById('CargaFabricante').value = ''
    document.getElementById('CargaRevisao').value = ''
    document.getElementById('CargaDescPT').value = ''
    document.getElementById('CargaDescEN').value = ''
    document.getElementById('CargaObservacao').value = ''
    $('#CargaSubArea').html(``)
    document.getElementById('CargaSubArea').disabled=true
    $('#CargaArea').val("none")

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

function working_buttons_types_paineis(hide){
    /**
     * Manipula os botões dos tipos de paineis, esconde ou mostra
     * @hide {boolean} - Se quiser esconder os botões é true, se quiser mostrar é false
     */
    var buttons_type = document.querySelectorAll('[name="type-painel-btn"]')
    for(let i = 0; i < buttons_type.length; i++){
        if (hide == true){
            $('#'+buttons_type[i].id).hide()
        }
        else{
            $('#'+buttons_type[i].id).show()
        }
    }
}

async function change_area_eqps(){
    var area = $('#CargaArea').val()
    if (area!='none'){
        let DatasReturn = await GetSubAreasPerOs(area)
        create_options_sub_area_in_eqps(DatasReturn['sub_areas'])
    }
}

function create_options_sub_area_in_eqps(sub_areas){
    $('#CargaSubArea').html(``)
    if(sub_areas.length>0){
        document.getElementById('CargaSubArea').disabled=false
        var options_sub_area = `<option value="none">Selecione a Sub Area</option>`
        for(let i = 0; i < sub_areas.length; i++){
            options_sub_area += `<option value="${sub_areas[i]}">${sub_areas[i]}</option>`
        }
        $('#CargaSubArea').html(options_sub_area)

    }
    else{
        $('#CargaSubArea').html(`<option value="nada">Nenhuma Sub Area nessa Area</option>`)
    }
}
async function GetSubAreasPerOs(area){
    var datas = {}
    await $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/SubAreasPerArea/" + area,
        dataType: 'json',
        success: function (data){
            datas = data
        },
        failure: function(error){
            alert("erro")
        },
    })
    return datas
}

function BtnTypeEqpChecked(id){
    var list_ids = ['btn-motor-eqp', 'btn-transf-eqp', 'btn-paineis-eqp', 'btn-caux-eqp', 'btn-berra-eqp']
    var class_list_default = 'tablinks btn btn-secondary'
    var class_list_selected = 'tablinks btn btn-dark'
    if (id!='not-id') {
        for (let i = 0; i < list_ids.length; i++) {
            if (list_ids[i] == id) {
                document.getElementById(list_ids[i]).className = class_list_selected
            } else {
                document.getElementById(list_ids[i]).className = class_list_default
            }
        }
    }
    else{
        for (let i = 0; i < list_ids.length; i++) {
            document.getElementById(list_ids[i]).className = class_list_default
        }
    }
}