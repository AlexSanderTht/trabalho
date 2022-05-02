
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
            if (TipoEquip === 'Motores') {
                Equip = 'MO';
            } else if (TipoEquip === 'Transformadores') {
                Equip = 'TR';
            } else if (TipoEquip === 'Paineis') {
                Equip = 'PN';
            } else if (TipoEquip === 'Barramento'){
                Equip = 'BR'
            } else {
                Equip = 'CA';
            }
            working_buttons_types_paineis(true)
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
        ClearCarga()
        try {
            if(Equip!='PN'){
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
                working_buttons_types_paineis(true)
                //////////////////// DADOS CARGA /////////////////////////////////////////
                await FillFieldsEqp(InfoEqp, true)
            }
            else{
                working_buttons_types_paineis(false)
                BtnTypeEqpChecked('type-painel-btn-prin', 'type-painel-btn', 'secondary', 'warning')
                await WorkingWithAux('PRIN')
            }

         } catch (e) {
             alert(`Houve um problema: ${e.message} verifique FillInfoLigacaoEquip()`);
        }
         element_load_wheel.hide();
}

async function WorkingWithAux(TipoLig){
    var IdEqp = $('#CargasSearchSelect').val()
    if(IdEqp.length == 0){
        manipuling_modal_a1pro('Aviso!!', 'Para poder ver os dados por tipo de ligação favor selecionar um equipamento!!')
    }
    let DataAux = await GetDatasAux(IdEqp, TipoLig)
    ClearMotor()
    ClearCarga()
    if(TipoLig != 'PRIN'){
        LimitFieldsEqp(true, true)
        await FillFieldsEqp(DataAux, false)
    }
    else {
        LimitFieldsEqp(false, true)
        await FillFieldsEqp(DataAux, true)
    }
}

async function GetDatasAux(IdEqp, TipoLig){
    let request = await $.ajax({
        url: "/app/eletrica/a1pro/GetDatasAux/" + IdEqp + "/" + TipoLig + "/",
        method: "GET",
        data: {}
    })
    return request
}
function LimitFieldsEqp(block, checked_pn){
    let inputs_radio_carga = document.querySelectorAll('[name="eqp-datas-carga-type"]')
    for(let i = 0; i < inputs_radio_carga.length; i++){
        if (checked_pn == true){
            if('PN' == inputs_radio_carga[i].value){
                inputs_radio_carga[i].checked=true
            }
            else{
                inputs_radio_carga[i].checked=false
            }
        }
        inputs_radio_carga[i].disabled=true
    }
    document.getElementById('CargaTagCliente').disabled=block
    document.getElementById('CargaFluxograma').disabled=block
    document.getElementById('CargaLocalPlanta').disabled=block
    document.getElementById('CargaTagEqp').disabled=block
    document.getElementById('CargaProtecao').disabled=block
    document.getElementById('CargaFornecedor').disabled=block
    document.getElementById('CargaArea').disabled=block
    //document.getElementById('CargaAcessorios').disabled=block
    document.getElementById('CargaStatus').disabled=block
    document.getElementById('CargaCormaConstru').disabled=block
    document.getElementById('CargaFabricante').disabled=block
    document.getElementById('CargaRevisao').disabled=block
    document.getElementById('CargaDescEN').disabled=block
    document.getElementById('CargaObservacao').disabled=block
}
function CreateAcessInEqp(Acessorios){
    let options_acess_exists = ``
    for(id_key in Acessorios){
        options_acess_exists += `<option value="${id_key}" draggable="true" ondragstart="DragAcessForTrash(event, ${id_key})">${Acessorios[id_key]}</option>`
    }
    $('#AcessInEquip').html(options_acess_exists)
}

async function FillFieldsEqp(InfoEqp, All){
    const DadosEqp = InfoEqp['Eqp']
    CreateAcessInEqp(DadosEqp['acessorios'])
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
    if(All == true){
        $('#CargaStatus').val(DadosEqp['status'])
    }
    //document.getElementById('CargaAcessorios').value = DadosEqp['acessorio']
    document.getElementById('CargaCormaConstru').value = DadosEqp['forma_construtiva']
    document.getElementById('CargaFabricante').value = DadosEqp['fabricante']
    document.getElementById('CargaRevisao').value = DadosEqp['rev']
    document.getElementById('CargaDescPT').value = DadosEqp['desc_pt']
    document.getElementById('CargaDescEN').value = DadosEqp['desc_en']
    document.getElementById('CargaObservacao').value = DadosEqp['obs']
    if(All == true){
        $('#CargaArea').val(DadosEqp['area'])
        await change_area_eqps()
        $('#CargaSubArea').val(DadosEqp['sub_area'])
    }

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

async function SendDatasEqp() {
    /**
     * Função que faz a busca das informações do equipamento selecionado na parte de destino
     * @param {String} Opcao - Opção de seleção (Alterar ou Adicionar)
     * @return {*} - Retorna uma procedure
     */
    const DatasEqp = VerifyAndGetDatasEqp();
    if(typeof (DatasEqp) == 'string'){
        return manipuling_modal_a1pro('Dados inválidos!!', DatasEqp)
    }
    await $.ajax({
        url: `/app/eletrica/a1pro/DatasEqp/`,
        method: "GET",
        data: {'data': JSON.stringify(DatasEqp)},
        contentType: "application/json; charset=utf-8"
    }).done(function (data) {
        manipuling_modal_a1pro('Aviso!!', data['data'])
    })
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
function VerifyAndGetDatasMotor(){
    var datas_with_error = []
    var TPartida = $('#CargaTipoPartida').val()
    var IpIn = document.getElementById('CargaIpIn').value
    var Carcaca = document.getElementById('CargaCarcaca').value
    var TMotor = document.getElementById('CargaTipoMotor').value
    var TRotor = document.getElementById('CargaTipoRotor').value
    var NPolos = document.getElementById('CargaPolos').value
    var RPM = document.getElementById('CargRPM').value
    if(TPartida=="none"){
        datas_with_error.push('Selecione um Tipo de partida')
    }
    if(IpIn.length>30){
        datas_with_error.push('IpIn atingiu a quantidade maxima de caracteres')
    }
    if(Carcaca.length>100){
        datas_with_error.push('Carcaça atingiu a quantidade maxima de caracteres')
    }
    if(TMotor.length>30){
        datas_with_error.push('Tipo Motor atingiu a quantidade maxima de caracteres')
    }
    if(TRotor.length>30){
        datas_with_error.push('Tipo Rotor atingiu a quantidade maxima de caracteres')
    }
    if(isNaN(Number(NPolos))==false){
        if(NPolos.length>11){
            datas_with_error.push('N°Polos inválido')
        }
    }
    else {
        datas_with_error.push('N°Polos precisa ser numérico')
    }
    if(isNaN(Number(RPM))==false){
        if(RPM.length>11){
            datas_with_error.push('Rotação inválida')
        }
    }
    else {
        datas_with_error.push('Rotação precisa ser numérica')
    }

    if(datas_with_error.length>0){
        return datas_with_error.join(', ')
    }
    else{
        return {
            'TPartida': TPartida,
            'IpIn': IpIn,
            'Carcaca': Carcaca,
            'TMotor': TMotor,
            'TRotor': TRotor,
            'NPolos': NPolos,
            'Rot': RPM
        }
    }
}
function VerifyAndGetDatasEqp() {
    /**
     *  Função para enviar as informações alteradas para o backend com o intuito de atualizar os dados
     */
        ///////////////////////////////////// CAMPOS OBRIGATORIOS /////////////////////////////////
    var datas_with_error = []
    var checkbox_type_equip = document.querySelectorAll('[name="eqp-datas-carga-type"]')
    var type_selected = ''
    for(let i = 0; i < checkbox_type_equip.length; i++){
        if(checkbox_type_equip[i].checked){
            type_selected = checkbox_type_equip[i].value
        }
    }
    const TagEquip = document.getElementById('CargaTagEqp').value
    const Status = $('#CargaStatus').val()
    const Area = $('#CargaArea').val()
    const SubArea = $('#CargaSubArea').val()
    const IdEqp = $('#CargasSearchSelect').val()
    ////////////////////// FIM CAMPOS OBRIGATORIOS /////////////////////////////

    ////////////////////// CAMPOS NÃO OBRIGATORIOS /////////////////////////////
    const TagCliente = document.getElementById('CargaTagCliente').value
    const Fluxograma = document.getElementById('CargaFluxograma').value
    const LocalPlanta = document.getElementById('CargaLocalPlanta').value
    const PotKW = document.getElementById('CargaPotencia').value
    const PotKVA = document.getElementById('CargaPotenciaAparente').value
    const PotCV = document.getElementById('CargaPotenciaCavalos').value
    const PotA = document.getElementById('CargaCorrente').value
    const Tensao = document.getElementById('CargaTensao').value
    const GrProt = document.getElementById('CargaProtecao').value
    const Fornecedor = document.getElementById('CargaFornecedor').value
    const FormaConstru = document.getElementById('CargaCormaConstru').value
    const Fabricante = document.getElementById('CargaFabricante').value
    const Rev = document.getElementById('CargaRevisao').value
    const DescPT = document.getElementById('CargaDescPT').value
    const DescEN = document.getElementById('CargaDescEN').value
    const Obs = document.getElementById('CargaObservacao').value
    const Acessorios = PickAcessInEquip()

    var TypePn = 'PRIN'
    //-----------------VERIFICANDO CADA CAMPO CONFORME SEU TIPO NO BANCO ---------------------------------//
    if (type_selected == ''){
        datas_with_error.push('Selecione um Tipo de equipamento')
    }
    if(type_selected=='PN'){
        TypePn = pick_type_pn_selected()
    }
    if(TypePn == 'PRIN'){
        if(TagEquip.length == 0 || TagEquip.length >99){
        datas_with_error.push('Tag inválida')
        }
        if(Status=="none"){
            datas_with_error.push('Selecione um Status')
        }
        if(Area=="none"){
            datas_with_error.push('Selecione uma Area')
        }
        if(SubArea=="none"){
            datas_with_error.push('Selecione uma SubArea')
        }
        if(TagCliente.length>99){
            datas_with_error.push('Tag Cliente inválida')
        }
        if(Fluxograma.length>50){
            datas_with_error.push('Fluxograma inválido')
        }
        if(LocalPlanta.length>50){
            datas_with_error.push('Local Planta inválido')
        }
        if(GrProt.length>50){
            datas_with_error.push('Grau Proteção inválido')
        }
        if(Fornecedor.length>100){
            datas_with_error.push('Fornecedor inválido')
        }
        if(FormaConstru.length>50){
            datas_with_error.push('Forma construtiva inválida')
        }
        if(Fabricante.length>50){
            datas_with_error.push('Fabricante inválido')
        }
        if(isNaN(Number(Rev))==false){
            if(Rev.length>11){
                datas_with_error.push('Revisão inválida')
            }
        }
        else {
            datas_with_error.push('Revisão precisa ser numérica')
        }
        if(Obs.length>50){
            datas_with_error.push('Observação inválida')
        }
    }
    if(isNaN(Number(PotKW))==true){
        datas_with_error.push('Potencia(KW) inválida')
    }
    if(isNaN(Number(PotKVA))==true){
        datas_with_error.push('Potencia(KVA) inválida')
    }
    if(isNaN(Number(PotCV))==true){
        datas_with_error.push('Potencia(CV) inválida')
    }
    if(isNaN(Number(PotA))==true){
        datas_with_error.push('Corrente(A) inválida')
    }
    if(isNaN(Number(Tensao))==true){
        datas_with_error.push('Tensão(V) inválida')
    }
    //-----------------------FIM DA VERIFICAÇÃO------------------------------//

    if(datas_with_error.length>0){
        return datas_with_error.join(', ')
    }
    else{
        var DadosMotor = ''
        if(type_selected=='MO'){
            DadosMotor = VerifyAndGetDatasMotor()
            if(typeof (DadosMotor) == 'string'){
                return DadosMotor
            }
        }
        return {
            'Eqp': {
                'Acessorios': Acessorios,
                'IdEqp': IdEqp,
                'TagEqp': TagEquip,
                'TipoEqp': type_selected,
                'Status': Status,
                'Area': Area,
                'SubArea': SubArea,
                'TagCliente': TagCliente,
                'Fluxograma': Fluxograma,
                'LocalPlanta': LocalPlanta,
                'PotKW': PotKW,
                'PotKVA': PotKVA,
                'PotCV': PotCV,
                'PotA': PotA,
                'Tensao': Tensao,
                'GrProt': GrProt,
                'Fornecedor': Fornecedor,
                'FConst': FormaConstru,
                'Fabricante': Fabricante,
                'Rev': Rev,
                'DescPT': DescPT,
                'DescEN': DescEN,
                'Obs': Obs,
                'TypePn': TypePn
            },
            'Motor': DadosMotor
        }
    }
}

function pick_type_pn_selected(){
    var list_elements = document.querySelectorAll('[name="type-painel-btn"]')
    var type_selected = ''
    for(let i = 0; i < list_elements.length; i++){
        if(list_elements[i].className.includes('secondary')){
            type_selected = list_elements[i].value
            break
        }
        else{
            type_selected = 'PRIN'
        }
    }
    return type_selected

}
function OpenModalAreYouSureExclude() {
    const id_eqp = $('#CargasSearchSelect').val()
    if (id_eqp.length == 1) {
        const Title = 'Exclusão!'
        const Body = 'Você tem certeza que deseja excluir esse equipamento ?\nDeletando ele você perdera tudo relacionado ao mesmo'
        const YesButonFunction = DeleteLigacao;
        load_element_sim_nao_modal(Title, Body, YesButonFunction, null);
        element_sim_nao_modal.show()
    } else {
        manipuling_modal_a1pro('Se liga!!', 'Selecione um único equipamento!!')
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
    $.ajax({
        url: `/app/eletrica/a1pro/DeleteEqp/` + $('#CargasSearchSelect').val() + '/',
        method: "GET",
        data: {},
        contentType: "application/json; charset=utf-8"
    }).done(function (data) {
        manipuling_modal_a1pro('Sucesso!', data['data'])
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
    $('#CargaStatus').val("none")
    document.getElementById('CargaCormaConstru').value = ''
    document.getElementById('CargaFabricante').value = ''
    document.getElementById('CargaRevisao').value = ''
    document.getElementById('CargaDescPT').value = ''
    document.getElementById('CargaDescEN').value = ''
    document.getElementById('CargaObservacao').value = ''
    $('#CargaSubArea').html(``)
    document.getElementById('CargaSubArea').disabled=true
    $('#CargaArea').val("none")
    $('#AcessInEquip').html(``)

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

    LimitFieldsEqp(false, false)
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

function BtnTypeEqpChecked(id, name, color_checked, color_default){
    var list_elements = document.querySelectorAll("[name=" + name + "]")
    var class_list= 'tablinks btn btn-'
    if (id!='not-id') {
        for (let i = 0; i < list_elements.length; i++) {
            if (list_elements[i].id == id) {
                document.getElementById(list_elements[i].id).className = class_list + color_checked
            } else {
                document.getElementById(list_elements[i].id).className = class_list + color_default
            }
        }
    }
    else{
        for (let i = 0; i < list_elements.length; i++) {
            document.getElementById(list_elements[i].id).className = class_list + color_default
        }
    }
}

async function OnclickAcessEquip(){
    $('#ModalAcessEquip').modal('show')
    var AllAcess = await GetAllAcessEquip()
    await FillAcessEquip(AllAcess['AllAcess'])
}
async function FillAcessEquip(AllAcessOs){
    $('#AllAcessInEquip').html('')
    var OptionAllAcess = ''
    for(IdAcess in AllAcessOs){
        OptionAllAcess += `<option value="${IdAcess}" draggable="true" ondragstart="DragStartAdcAcess(event, ${IdAcess}, '${AllAcessOs[IdAcess]}')">${AllAcessOs[IdAcess]}</option>`
    }
    $('#AllAcessInEquip').html(OptionAllAcess)
}

async function GetAllAcessEquip(){
    return $.ajax({
        url: `/app/eletrica/a1pro/AcessEquipOs/`,
        method: "GET",
        data: {},
        contentType: "application/json; charset=utf-8"
    });
}

function DragStartAdcAcess(event, id_acess, name_acess){
    event.dataTransfer.setData('id_acess', id_acess+'#'+name_acess)
}

function DropAdcAcess(event){
    event.preventDefault()
    let acess = event.dataTransfer.getData('id_acess').split('#')
    var AllAcessExists = PickAcessInEquip()
    let id_acess = acess[0]
    if(AllAcessExists.includes(id_acess)){
        alert('Acessório ja existente nesse equipamento')
    }
    else{
        let name_acess = acess[1]
        let option_new_acess = `<option value="${id_acess}" draggable="true" ondragstart="DragAcessForTrash(event, ${id_acess})">${name_acess}</option>`
        document.getElementById('AcessInEquip').innerHTML += option_new_acess
    }
    changecolor_gerents(event, 'white', 'AcessInEquip')
}

function PickAcessInEquip(){
    var AllOptionEqps = document.getElementById('AcessInEquip').children
    var ListIdsAcessAdc = []
    for (let i = 0; i < AllOptionEqps.length; i++){
        ListIdsAcessAdc.push(AllOptionEqps[i].value)
    }
    return ListIdsAcessAdc
}

function DragAcessForTrash(event, id_acess){
    event.dataTransfer.setData('TrashAcess', id_acess)
}

function DropAcessForTrash(event){
    event.preventDefault()
    var IdAcess = event.dataTransfer.getData('TrashAcess')
    var AllOptionEqps = document.getElementById('AcessInEquip').children
    for (let i = 0; i < AllOptionEqps.length; i++){
        if(IdAcess == AllOptionEqps[i].value){
            AllOptionEqps[i].remove()
        }
    }
}

