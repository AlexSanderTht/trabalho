window.onload = function () {
    load_element_load_wheel()
}

async function RetornaEquipOs(tipo) {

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
    const osnum = document.getElementById('OS').title;
    const area = document.getElementById('Area').title;

    let request = await $.ajax({
        url: "/app/eletrica/a1pro/RetornaEquipDestTag/",
        method: "GET",
        data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TAG': Tag, 'Tipo': TipoEquip}
    })
    return request
}

async function RetornaLigacaoInfo(IdLigacao) {

    let request = await $.ajax({
        url: `/app/eletrica/a1pro/RetornaLigacaoInfo/${IdLigacao}/`,
        method: "GET",
        data: {}
    })
    return request
}
var element_load_wheel = []
function load_element_load_wheel() {
    element_load_wheel = new bootstrap.Modal(document.getElementById("ModalLoadWheel"), {
        backdrop: 'static',
        keyboard: true
    });
}
async function FillSearchFiled(TipoEquip, TipoGeral) {
    ClearFields(false)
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

        var EquipValues = ''
        InfoEquip = InfoEquip['Equips']

        for (var i = 0; i < InfoEquip.length; i++) {
            EquipValues += `<option onclick="FillEquipDest('${InfoEquip[i]}', '${Equip}')" value=${InfoEquip[i]}> ${InfoEquip[i]}</option>`
        }

        document.getElementById(`${TipoGeral}SearchSelect`).innerHTML = EquipValues
    } catch (erro) {
        alert(`Houve um problema: ${erro.message}`);
    }

    element_load_wheel.hide();
}

var variavel = []

async function FillEquipDest(TagOrig, TipoEquip) {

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
        alert(`Houve um problema: ${e.message}`);
    }
    element_load_wheel.hide();

}

async function FillInfoLigacao(IdLigacao) {
    element_load_wheel.show();
    //try {
        let InfoLigacao = await RetornaLigacaoInfo(IdLigacao);
        console.log(InfoLigacao)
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
        console.log(DadosMotor)
        variavel = DadosMotor;
        if (Object.keys(DadosMotor).length !== 0) {

            document.getElementById('CargRPM').value = DadosMotor['Rotacao']

            document.getElementById('CargaPolos').value = DadosMotor['NPolos']

            document.getElementById('CargaTipoRotor').value = DadosMotor['TipoRotor']
            document.getElementById('CargaTipoMotor').value = DadosMotor['TipoMotor']
            document.getElementById('CargaCarcaca').value = DadosMotor['Carcaca']
            document.getElementById('CargaCarcaca').value = DadosMotor['Carcaca']
            $('#CargaTipoPartida').val(DadosMotor['Partida'])
            change_tipo_partida()
        } else {
            ClearMotor();
        }
    //} catch (e) {
        //alert(`Houve um problema: ${e.message}`);
    //}
    element_load_wheel.hide();
}


function ClearMotor(){
    document.getElementById('CargRPM').value = ''
    document.getElementById('CargaPolos').value = ''
    document.getElementById('CargaTipoRotor').value = ''
    document.getElementById('CargaTipoMotor').value = ''
    document.getElementById('CargaCarcaca').value = ''
    document.getElementById('CargaCarcaca').value = ''
    document.getElementById('CargaPartidaDescricao').value = ''
    document.getElementById('CargaPartidaTipo').value = ''
    $('#CargaTipoPartida').val('---')
}

function ClearCarga() {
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
    document.getElementById('CargaTagDestino').value = ''
    document.getElementById('CargaCBPainelDestino').checked = false;
    document.getElementById('CargaCBTrafoDestino').checked = false;
    document.getElementById('CargaCubiculoDestino').value = ''
    document.getElementById('CargaGavetaDestino').value = ''
    $('#CargaAreaDestino').val('---')
    $('#CargaSubAreaDestino').val('---')
}

function ClearOrigem() {
    document.getElementById('CargaCBMotor').checked = false;
    document.getElementById('CargaCBPainel').checked = false;
    document.getElementById('CargaCBCargaAuxiliar').checked = false;
    document.getElementById('CargaCBTrafo').checked = false;
    document.getElementById('CargaTag').value = ''
    $('#FuncaoCarga').val('---')
    $('#CargaStatus').val('---')
    document.getElementById('CargaCubiculoOrigem').value = ''
    document.getElementById('CargaGavetaOrigem').value = ''
    $('#CargaArea').val('---')
    $('#CargaSubArea').val('---')
    document.getElementById('TipoFuncaoCarga').value = ''
}

function ClearFields(all){
    if(all === true){
        document.getElementById(`CargasSearchSelect`).innerHTML = ''
        document.getElementById(`DestinoSearchSelect`).innerHTML = ''
    }
    ClearOrigem()
    ClearAlimentador()
    ClearCarga()
    ClearMotor()
}
