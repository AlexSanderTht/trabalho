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

function ClearFieldsEqpOrigem(All){
    /**
     * Função para limpar as informações do Alimentador
     */
    if (All == true){
        document.getElementById('CargaCBPainelOrigem').checked = false;
        document.getElementById('CargaCBTrafoOrigem').checked = false;
        document.getElementById('CargaCBBarramentoOrigem').checked = false;
        $('#CargaTagDestino').html(`<option value="none">Selecione um Tipo de equipamento!!</option>`)
    }
    document.getElementById('TensaoOrigem').value = ''
    document.getElementById('CargaCubiculoOrigem').value = ''
    document.getElementById('CargaGavetaOrigem').value = ''
    $('#CargaAreaOrigem').val("none")
    $('#CargaSubAreaOrigem').val("none")
}

function CleanFieldsEqpDest(All) {
    /**
     *Função para limpar as informações da Origem
     */
    if(All == true){
        document.getElementById('CargaCBMotor').checked = false;
        document.getElementById('CargaCBPainel').checked = false;
        document.getElementById('CargaCBCargaAuxiliar').checked = false;
        document.getElementById('CargaCBTrafo').checked = false;
        document.getElementById('CargaCBBarramento').checked = false;
        $('#CargaTag').html(`<option value="none">Selecione um Tipo de equipamento!!</option>`)
    }
    $('#FuncaoCarga').val("none")
    $('#CargaStatus').val("none")
    document.getElementById('CargaCubiculoDest').value = ''
    document.getElementById('CargaGavetaDest').value = ''
    document.getElementById('TensaoCarga').value = ''
    document.getElementById('TensaoCargaPrin').value = ''
    document.getElementById('TensaoCargaAux').value = ''
    document.getElementById('TensaoCargaCom').value = ''
    $('#CargaArea').val("none")
    $('#CargaSubArea').val("none")
    document.getElementById('TipoFuncaoCarga').value = ''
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
    CleanFieldsEqpDest()
    ClearAlimentador()
}

async function CreateSelectDestino(TipoEquip){
    var AllEquips = await RetornaEquipOs(TipoEquip)
    CleanFieldsEqpDest(false)
    WorkingTypesPn(false, 'Dest')
    FillSelectEqpDest(AllEquips['Equips'], TipoEquip)
}

function FillSelectEqpDest(Equips, TipoEquip){
    var options_eqps_dest = `<option value="none" selected>Selecione o Equipamento</option>`
    for(let i = 0; i < Equips.length; i++){
        options_eqps_dest += `<option value="${Equips[i]['id']}" onclick="ChangeEqpDest(${Equips[i]['id']}, '${TipoEquip}')">${Equips[i]['tag']}</option>`
    }
    $('#CargaTag').html(options_eqps_dest)
}

async function ChangeEqpDest(IdEquip, TypeEquip){
    var DatasEqp = await GetDatasEqpDest(IdEquip)
    if(TypeEquip == 'PN'){
        WorkingTypesPn(true, 'Dest')
        CheckButtonsTypePn('TypePrinDestCheck', 'Dest')
    }
    else{
        WorkingTypesPn(false, 'Dest')
    }
    CleanFieldsEqpDest(false)
    FillFieldsEqpDest(DatasEqp['DatasEqp'])
}

async function GetDatasEqpDest(IdEquip){
    return $.ajax({
        url: `/app/eletrica/a1pro/DatasEqpDest/` + IdEquip + '/',
        method: "GET",
        data: {},
        contentType: "application/json; charset=utf-8"
    });
}

function FillFieldsEqpDest(DatasEqp){
    document.getElementById('TensaoCarga').value = DatasEqp['tensao']
    $('#CargaStatus').val(DatasEqp['status'])
    $('#CargaArea').val(DatasEqp['area'])
    $('#CargaSubArea').val(DatasEqp['subarea'])
    document.getElementById('TensaoCargaPrin').value = DatasEqp['tensao']
    document.getElementById('TensaoCargaAux').value = DatasEqp['aux']
    document.getElementById('TensaoCargaCom').value = DatasEqp['com']
}

function WorkingTypesPn(show, DestOrig){
    if(show == true){
        document.getElementById('TypeCom' + DestOrig).style.visibility = "visible";
        document.getElementById('TypePrin' + DestOrig).style.visibility = "visible";
        document.getElementById('TypeAux' + DestOrig).style.visibility = "visible";
    }
    else{
        document.getElementById('TypeCom' + DestOrig).style.visibility = "hidden";
        document.getElementById('TypePrin' + DestOrig).style.visibility = "hidden";
        document.getElementById('TypeAux' + DestOrig).style.visibility = "hidden";
    }
}

function OnloadPageLig(){
    WorkingTypesPn(false, 'Dest')
    WorkingTypesPn(false, 'Orig')
    CleanFieldsEqpDest(true)
    ClearFieldsEqpOrigem(true)
}

function CheckButtonsTypePn(id, DestOrig){
    var list_ids_buttons = ['TypePrin'+DestOrig+'Check', 'TypeAux'+DestOrig+'Check', 'TypeCom'+DestOrig+'Check']
    var class_name = 'input-group-text'
    for(let i = 0; i < list_ids_buttons.length; i++){
        if (list_ids_buttons[i] == id){
            document.getElementById(list_ids_buttons[i]).className = class_name + ' bg-secondary'
        }
        else{
            document.getElementById(list_ids_buttons[i]).className = class_name + ' bg-warning'
        }
    }
}

async function CreateSelectOrigem(TypeEquip){
    var AllEquips = await RetornaEquipOs(TypeEquip)
    ClearFieldsEqpOrigem(false)
    WorkingTypesPn(false, 'Orig')
    FillSelectEqpOrigem(AllEquips['Equips'], TypeEquip)

}

function FillSelectEqpOrigem(Equips, TipoEquip){
    var options_eqp_orig = `<option value="none" selected>Selecione o Equipamento</option>`
    for(let i = 0; i < Equips.length; i++){
        options_eqp_orig += `<option value="${Equips[i]['id']}" onclick="ChangeEqpOrigem(${Equips[i]['id']}, '${TipoEquip}')">${Equips[i]['tag']}</option>`
    }
    $('#CargaTagOrigem').html(options_eqp_orig)
}

async function ChangeEqpOrigem(IdEquip, TypeEquip){
    var DatasEqp = await GetDatasEqpDest(IdEquip)
    if (TypeEquip == 'PN'){
        WorkingTypesPn(true, 'Orig')
        CheckButtonsTypePn('TypePrinDestCheck', 'Orig')
    }
    else{
        WorkingTypesPn(false, 'Orig')
    }
    ClearFieldsEqpOrigem(false)
    FillFieldsEqpOrigem(DatasEqp['DatasEqp'])
}

function FillFieldsEqpOrigem(Equip){
    $('#CargaAreaOrigem').val(Equip['area'])
    $('#CargaSubAreaOrigem').val(Equip['subarea'])
    document.getElementById('TensaoOrigem').value = Equip['tensao']
    document.getElementById('TensaoOrigemPrin').value = Equip['tensao']
    document.getElementById('TensaoOrigemAux').value = Equip['aux']
    document.getElementById('TensaoOrigemCom').value = Equip['com']
}
$(document).ready(function() {
    OnloadPageLig()
});