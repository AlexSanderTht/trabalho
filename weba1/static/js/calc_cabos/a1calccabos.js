function ElementNavMenuActivated(TypeTensao) {
    var AllIdsElementsNavMenu = ['bt', 'mt']
    for (let i = 0; i < AllIdsElementsNavMenu.length; i++) {
        if (AllIdsElementsNavMenu[i] == TypeTensao) {
            document.getElementById('procalc-element-' + AllIdsElementsNavMenu[i] + '-nav-menu').className = 'nav-item nav-link active'
        } else {
            document.getElementById('procalc-element-' + AllIdsElementsNavMenu[i] + '-nav-menu').className = 'nav-item nav-link'
        }
    }
}

function CheckElementAndShowContent(TypeTensao) {
    var IdsContent = ['mt', 'bt']
    for (let i = 0; i < IdsContent.length; i++) {
        if (TypeTensao == IdsContent[i]) {
            $('#content-' + TypeTensao).show()
        } else {
            $('#content-' + IdsContent[i]).hide()
        }
    }
    ElementNavMenuActivated(TypeTensao)
}

const csrf = document.getElementsByName("csrfmiddlewaretoken")

function Fill_Tipo_Cabo(value) {
    let options_cabos = $.parseJSON(String(value.selectedOptions[0].value).replaceAll('\'', '"'))
    let string_html_options = '<option value="0">---</option>\n'
    for (let opt in options_cabos) {
        string_html_options += `<option value="${opt}">${options_cabos[opt]}</option>\n`
    }
    document.getElementById('tipo_cabo').innerHTML = string_html_options
}

function Calc_Tensao_Fase(value) {
    let result = parseFloat(value)
    if (!isNaN(result)) {
        document.getElementById('procalc-voltage-fase-neutral').value = (result / Math.sqrt(3)).toFixed(2)
    } else {
        document.getElementById('procalc-voltage-fase-neutral').value = 0
    }
}

function Tensao_origem(value, select) {
    if (select === 'ORIGEM') {
        document.getElementById("procalc-drop-voltage-orig").value = value
    }
    if (select === 'PARTIDA') {
        document.getElementById('procalc-drop-voltage-orig-start').value = value
    }

}

function ShowConformacaoCabos(tipo_cabo) {
    if (tipo_cabo === 'UNIPOLAR') {
        document.getElementById("conformacao_cabos_unipolar").hidden = false
    } else {
        document.getElementById("conformacao_cabos_unipolar").hidden = true
        $('#unipolar_conformacao').val(0)
    }
    $('#unipolar_espacameno').val(0)
}

function ShowEspacamentoUnipolar(conformacao) {
    if (conformacao === 'Justaposto espaçado Horizontal' || conformacao === 'Justaposto espaçado Vertical') {
        document.getElementById("disctancia_cabos_unipolar").hidden = false
    } else {
        document.getElementById("disctancia_cabos_unipolar").hidden = true
        $('#unipolar_espacameno').val(0)
    }
}

function VerifyFormsCalcBt(id_element, range_min, range_max) {
    var val_element = document.getElementById(id_element).value
    var list_class_element = Array.from(document.getElementById(id_element).classList)
    if (list_class_element.includes('bg-danger')) {
        RemoveClassIsInvalid(id_element)
    }
    if (isNaN(Number(val_element))) {
        ClassIsInvalid(id_element)
    } else {
        if (range_max != false) {
            if (Number(val_element) >= range_min && Number(val_element) <= range_max) {
                RemoveClassIsInvalid(id_element)
            } else {
                ClassIsInvalid(id_element)
            }
        } else {
            RemoveClassIsInvalid(id_element)
        }
    }
}

function SendCalcBack() {
    let os = document.getElementById('os_calc').value
    let area = document.getElementById('area_calc').value
    let circuito = document.getElementById('procalc-circuito').value
    let id_maneira_instalacao = document.getElementById("procalc-install-mode").selectedOptions[0].value
    let id_sistema = document.getElementById("procalc-system").selectedOptions[0].title
    let id_cabo = document.getElementById("procalc-cable").selectedOptions[0].value
    let comprimento = document.getElementById("procalc-length").value
    let id_tipo_cabo = document.getElementById("tipo_cabo").selectedOptions[0].value
    let id_temperatura = document.getElementById("procalc-temperature-env").selectedOptions[0].value
    let id_conformacao = document.getElementById('unipolar_conformacao').selectedOptions[0].value
    let id_unipolar_espacameno = document.getElementById('unipolar_espacameno').selectedOptions[0].value
    let tensao = document.getElementById("procalc-voltage-fase").value
    let corrente = document.getElementById("corrente_calc").value
    let secao_maxima = document.getElementById("secao_maxima").value
    let tempo_acionamento_dipositivo_protecao = document.getElementById("temp_dips_protecao").selectedOptions[0].value
    let corrente_partida = document.getElementById("corrente_calc_partida").value
    let fator_agrupamento = document.getElementById("procalc-clustering-factor").value
    let corrente_cc = document.getElementById("procalc-circuit-current").value
    let corrente_cc_limitada = document.getElementById("procalc-circuit-current-limit").value
    let queda_tensao_origem = document.getElementById("procalc-drop-voltage-circuit").value
    let queda_tensao_partida = document.getElementById("procalc-drop-voltage-circuit-start").value
    let material_condutor = document.getElementById('material_condutor').selectedOptions[0].value
    let e_motor = false
    let desequilibrado = document.getElementById('check_box_desequilibrado').checked
    let secao_minima = document.getElementById('procalc-sec-cond').selectedOptions[0].value
    let numero_condutor = document.getElementById('numero_condutores').value
    let fator_potencia = document.getElementById('fator_potencia').value
    let fator_potencia_partida = document.getElementById('fator_potencia_partida').value
    let harmonico = document.getElementById('procalc-harmonic').value
    let corrente_disjutor = document.getElementById('corrente_disjuntor_nominal').value
    let corrente_regulada = null
    let tipo_partida = null
    let disjuntor = disjuntor_selected()
    let ctrl = verifica_campos_e_valida()
    if (ctrl) {
        if($('#procalc-tipo-carga').val() === 'MOTOR'){
            e_motor = true
            tipo_partida = $('#procalc_tipo_partida').val()
        }
        if(document.getElementById('check_box_corrente_regulada').checked){
            corrente_regulada = document.getElementById('procalc-corrente-regulada').value
        }
        if (disjuntor === 'Outro') {
            tempo_acionamento_dipositivo_protecao = document.getElementById('temp_dips_protecao_livre').value
        }
        let dict_data = {
            'os': os,
            'area': area,
            'id_maneira_instalacao': id_maneira_instalacao,
            'id_sistema': id_sistema,
            'material_condutor': material_condutor,
            'id_cabo': id_cabo,
            'comprimento': comprimento,
            'id_uni_multi': id_tipo_cabo,
            'id_temperatura': id_temperatura,
            'id_unipolar_espacameno': id_unipolar_espacameno,
            'id_conformacao': id_conformacao,
            'tensao': tensao,
            'corrente': corrente,
            'corrente_partida': corrente_partida,
            'fator_agrupamento': fator_agrupamento,
            'corrente_cc': corrente_cc,
            'corrente_cc_limitada': corrente_cc_limitada,
            'queda_tensao_origem': queda_tensao_origem,
            'queda_tensao_partida': queda_tensao_partida,
            'harmonico': harmonico,
            'secao_minima': secao_minima,
            'secao_maxima': secao_maxima,
            'numero_condutor': numero_condutor,
            'e_motor': e_motor,
            'fator_potencia': fator_potencia,
            'fator_potencia_partida': fator_potencia_partida,
            'tempo_disp_protecao': tempo_acionamento_dipositivo_protecao,
            'disjuntor': disjuntor,
            'e_desequilibrado': desequilibrado,
            'corrente_disjutor': corrente_disjutor,
            'tipo_partida': tipo_partida,
            'corrente_regulada': corrente_regulada,
            'circuito': circuito
        }

        $.ajax({
            type: 'POST',
            url: "/app/calc_cabos/a1calccabos/",
            enctype: 'multipart/form-data',
            data: {'data': JSON.stringify(dict_data), 'csrfmiddlewaretoken': csrf[0].value},
        }).done(function (data) {
            console.log(data)
            if (data['status']) {
                document.getElementById('download_file_memorial').action = `/app/calc_cabos/download_memoraial_bt/${data['data']}`
                document.getElementById('download_file_memorial').submit();
            } else {
                alert(data['data'])
            }
        })
    }
}

// --------------------- Função Adiciona validação ---------------------//
function ClassIsInvalid(item){
    let i = document.getElementById(item)
    let class_list = Array.from(i.classList)
    if(!class_list.includes('is-invalid')){
        i.classList.add('is-invalid')
    }
}

// --------------------- Função Remove validação ---------------------//
function RemoveClassIsInvalid(item){
    let i = document.getElementById(item)
    let class_list = Array.from(i.classList)
    if(class_list.includes('is-invalid')){
        i.classList.remove('is-invalid')
    }
}

function verifica_campos_e_valida() {
    let circuito = document.getElementById('procalc-circuito').value
    let harmonico = document.getElementById('procalc-clustering-factor').value
    let id_maneira_instalacao = document.getElementById("procalc-install-mode").selectedOptions[0].value
    let id_sistema = document.getElementById("procalc-system").selectedOptions[0].title
    let id_cabo = document.getElementById("procalc-cable").selectedOptions[0].value
    let comprimento = document.getElementById("procalc-length").value
    let id_tipo_cabo = document.getElementById("tipo_cabo").selectedOptions[0].value
    let id_temperatura = document.getElementById("procalc-temperature-env").selectedOptions[0].value
    let id_conformacao = document.getElementById('unipolar_conformacao').selectedOptions[0].value
    let id_unipolar_espacameno = document.getElementById('unipolar_espacameno').selectedOptions[0].value
    let tensao = document.getElementById("procalc-voltage-fase").value
    let corrente = document.getElementById("corrente_calc").value
    let corrente_partida = document.getElementById("corrente_calc_partida").value
    let fator_agrupamento = document.getElementById("procalc-clustering-factor").value
    let corrente_cc = document.getElementById("procalc-circuit-current").value
    let queda_tensao_origem = document.getElementById("procalc-drop-voltage-circuit").value
    let queda_tensao_partida = document.getElementById("procalc-drop-voltage-circuit-start").value
    let e_motor = false
    let check_box_corrente_ajustada = document.getElementById('check_box_corrente_regulada').checked
    let titulo_tipo_cabo = document.getElementById("tipo_cabo").selectedOptions[0].innerText
    let titulo_conformacao_cabos = document.getElementById("unipolar_conformacao").selectedOptions[0].innerText
    let fator_potencia = document.getElementById('fator_potencia').value
    let fator_potencia_partida = document.getElementById('fator_potencia_partida').value
    let tempo_atuacao_disp = document.getElementById('temp_dips_protecao').selectedOptions[0].innerHTML
    let corrente_nominal = document.getElementById('corrente_disjuntor_nominal').value
    let corrente_disjutor = document.getElementById('corrente_disjuntor_nominal').value
    let corrente_regulada = document.getElementById('procalc-corrente-regulada').value
    let disp_prot = disjuntor_selected()
    let ctrl = true

    if (circuito.length === 0) {
        ClassIsInvalid('procalc-circuito')
        ctrl = false
    }
    else{
        RemoveClassIsInvalid('procalc-circuito')
    }


    if($('#procalc-tipo-carga').val() === 'MOTOR'){
        e_motor = true
    }
    if(check_box_corrente_ajustada){
        if(isNaN(Number(corrente_regulada))){
            ClassIsInvalid('procalc-corrente-regulada')
            ctrl = false
        }
        else{
            RemoveClassIsInvalid("procalc-corrente-regulada")
        }
    }
    if (corrente_nominal.length > 0) {
        if (isNaN(Number(corrente_nominal)) || Number(corrente_nominal) > 1000 || Number(corrente_nominal) < corrente) {
            ClassIsInvalid("corrente_disjuntor_nominal")
            ctrl = false
        } else {RemoveClassIsInvalid("corrente_disjuntor_nominal")}
    }

    if (disp_prot === 'Outro') {
        tempo_atuacao_disp = document.getElementById('temp_dips_protecao_livre').value
        if (isNaN(Number(tempo_atuacao_disp)) || Number(tempo_atuacao_disp) < 0) {
            ClassIsInvalid("procalc-clustering-factor")
            ctrl = false
        } else {RemoveClassIsInvalid("procalc-clustering-factor")}
    } else {RemoveClassIsInvalid('temp_dips_protecao_livre')}

    if (isNaN(Number(harmonico)) || Number(harmonico) > 100) {
        ClassIsInvalid("procalc-clustering-factor")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-clustering-factor")}

    if (id_maneira_instalacao === '0') {
        ClassIsInvalid("procalc-install-mode")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-install-mode")}

    if (id_sistema === '0') {
        ClassIsInvalid("procalc-system")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-system")}

    if (id_cabo === '0') {
        ClassIsInvalid("procalc-cable")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-cable")}

    if (id_tipo_cabo === '0') {
        ClassIsInvalid("tipo_cabo")
        ctrl = false
    } else {RemoveClassIsInvalid("tipo_cabo")}

    if (id_temperatura === '0') {
        ClassIsInvalid("procalc-temperature-env")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-temperature-env")}

    if (isNaN(Number(comprimento)) || Number(comprimento) === 0) {
        ClassIsInvalid("procalc-length")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-length")}

    if (isNaN(Number(tensao)) || Number(tensao) === 0 || Number(tensao) > 1000) {
        ClassIsInvalid("procalc-voltage-fase")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-voltage-fase")}

    if(isNaN(Number(corrente)) || Number(corrente) === 0){
        ClassIsInvalid("corrente_calc")
        ctrl = false
    } else {RemoveClassIsInvalid("corrente_calc")}

    if(e_motor === true){
        if((isNaN(Number(corrente_partida)) || Number(corrente_partida) === 0)){
            ClassIsInvalid("corrente_calc_partida")
            ctrl = false
        } else {RemoveClassIsInvalid("corrente_calc_partida")}

        if((isNaN(Number(fator_potencia_partida)) || Number(fator_potencia_partida)>1)){
            ClassIsInvalid("fator_potencia_partida")
            ctrl = false
        } else {RemoveClassIsInvalid("fator_potencia_partida")}
    }
    if(isNaN(Number(fator_agrupamento)) || Number(fator_agrupamento) === 0 || Number(fator_agrupamento)>1){
        ClassIsInvalid("procalc-clustering-factor")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-clustering-factor")}

    if(isNaN(parseFloat(corrente_cc)) || Number(corrente_cc) === 0){
        ClassIsInvalid("procalc-circuit-current")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-circuit-current")}

    if((isNaN(Number(queda_tensao_origem))) || Number(queda_tensao_origem) === 0 || Number(queda_tensao_origem)>100){
        ClassIsInvalid("procalc-drop-voltage-circuit")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-drop-voltage-circuit")}

    if((isNaN(Number(queda_tensao_partida)) || Number(queda_tensao_partida)>100 || Number(queda_tensao_partida) === 0) && e_motor){
        ClassIsInvalid("procalc-drop-voltage-circuit-start")
        ctrl = false
    } else {RemoveClassIsInvalid("procalc-drop-voltage-circuit-start")}

    if(id_tipo_cabo !== '0' && id_conformacao === '0' && titulo_tipo_cabo === 'UNIPOLAR'){
        ClassIsInvalid("unipolar_conformacao")
        ctrl = false
    } else {RemoveClassIsInvalid("unipolar_conformacao")}

    if(id_tipo_cabo !== '0' && id_conformacao !== '0' && id_unipolar_espacameno === '0' && (titulo_conformacao_cabos === 'Justaposto espaçado Horizontal' || titulo_conformacao_cabos === 'Justaposto espaçado Vertical')) {
        ClassIsInvalid("unipolar_espacameno")
        ctrl = false
    } else {RemoveClassIsInvalid("unipolar_espacameno")}

    if(isNaN(Number(fator_potencia)) || Number(fator_potencia)>1 || fator_potencia.length === 0){
        ClassIsInvalid("fator_potencia")
        ctrl = false
    } else {RemoveClassIsInvalid("fator_potencia")}

    if (tempo_atuacao_disp === '---') {
        ctrl = false;
        alert("Necessário selecionar o tempo de atuação do dispositivo de proteção")
    } else {
        if (disjuntor_selected() === 'Disjuntor Limitador') {
            if (Number(corrente_disjutor) > 225) {
                ctrl = false;
                alert("Corrente imputada é imcompativel com o Disjuntor")
            }
        } else if (disjuntor_selected() === 'Caixa Moldada') {
            if (Number(corrente_disjutor) > 1200) {
                ctrl = false;
                alert("Corrente imputada é imcompativel com o Disjuntor")
            }
        } else if (disjuntor_selected() === 'Caixa Aberta') {
            if (Number(corrente_disjutor) < 400 && Number(corrente_disjutor) > 4000) {
                ctrl = false;
                alert("Corrente imputada é imcompativel com o Disjuntor")
            }
        }
    }
    return ctrl
}

function secao_minima() {
    let secao = document.getElementById('procalc-sec-cond').selectedOptions[0].value
    if (secao !== '0') {
        document.getElementById('numero_condutores').value = ''
    }
}

function numero_condutores() {
    $('#procalc-sec-cond').val('0')
}

function fill_temperatura(material) {
    let list_options = document.getElementById('procalc-temperature-env').options
    for (let i = 0; i < list_options.length; i++) {
        if (list_options[i].title === material || list_options[i].value === '0') {
            list_options[i].hidden = false
        } else {
            list_options[i].hidden = true
        }
    }
}

function SelectDisjuntorLimitado() {
    document.getElementById('corrente_limitada').hidden = false
    document.getElementById('temp_dips_protecao').hidden = false
    document.getElementById('temp_dips_protecao').innerHTML = `<option>---</option>
                                                               <option>0.010</option>`
    document.getElementById('temp_dips_protecao_livre').hidden = true
}

function SelectDisjuntorCaixaMoldada() {
    document.getElementById('corrente_limitada').hidden = true
    document.getElementById('temp_dips_protecao').hidden = false
    document.getElementById('temp_dips_protecao').innerHTML = `<option>---</option>
                                                               <option>0.020</option>
                                                               <option>0.030</option>`
    document.getElementById('temp_dips_protecao_livre').hidden = true
}

function SelectDisjuntorCaixaaberta() {
    document.getElementById('corrente_limitada').hidden = true
    document.getElementById('temp_dips_protecao').hidden = false
    document.getElementById('temp_dips_protecao').innerHTML = `<option>---</option>
                                                               <option>0.040</option>
                                                               <option>0.060</option>`
    document.getElementById('temp_dips_protecao_livre').hidden = true
}

function SelectDispProtOutro() {
    document.getElementById('temp_dips_protecao').hidden = true
    document.getElementById('temp_dips_protecao_livre').hidden = false
    document.getElementById('corrente_limitada').hidden = true
}

function disjuntor_selected() {
    let disjuntor_caixa_aberta = document.getElementById('disjuntor_caixa_aberto').checked
    let disjuntor_caixa_moldada = document.getElementById('disjuntor_caixa_moldada').checked
    let disjuntor_limitador = document.getElementById('disjuntor_limitador').checked
    let outro = document.getElementById('disjuntor_outro').checked
    if (disjuntor_caixa_aberta) {
        return 'Caixa Aberta'
    }
    if (disjuntor_caixa_moldada) {
        return 'Caixa Moldada'
    }
    if (disjuntor_limitador) {
        return 'Disjuntor Limitador'
    }
    if (outro) {
        return 'Outro'
    }
    return ''
}

function load_image(id) {
    $.ajax({
        type: 'GET',
        url: `/app/calc_cabos/load_img_bt/${id}`,
        enctype: 'multipart/form-data',
        data: {},
    }).done(function (data) {
        if (data['status']) {
            document.getElementById('descritivo_modo_instalacao').hidden = false;
            document.getElementById('imagem').src = `data:image/png;base64,${data['data']}`
            document.getElementById('numero_metodo_instalacao').value = data['numero_MI']
            document.getElementById('texto_modo_instalacao').value = data['desc']
        } else {
            document.getElementById('descritivo_modo_instalacao').hidden = true;
        }

        console.log(data)
    })

}

function ShowTableGrouping() {
    let table = document.getElementById("table_grouping")
    let eye_open = document.getElementById("botao_eye")
    let eye_close = document.getElementById("botao_eye_closed")
    if (eye_close.hidden !== true) {
        table.hidden = false
        eye_open.hidden = false
        eye_close.hidden = true
    } else {
        table.hidden = true
        eye_open.hidden = true
        eye_close.hidden = false
    }
}

function SetVelueGrounping(value) {
    document.getElementById("procalc-clustering-factor").value = value
}

function ChangeManeiraInstalar() {
    var id_modo_instal = $('#procalc-install-mode').val()
    if (id_modo_instal != '0') {
        $.ajax({
            type: "GET",
            headers: {'X-CSRFToken': csrf},
            url: "/app/calc_cabos/a1calccabos/CreateTableFAgrupNBR/" + id_modo_instal,
            dataType: 'json',
            data: {},
            success: function (data) {
                CreateTableFAgrupNBR(data['table'])
            },
            failure: function (error) {
            },
        })
    } else {
        $('#table_grouping').html('')
    }
}

function CreateTableFAgrupNBR(datas_table) {
    let tb_html = `
        <table class="table-bordered font_size_0_8">
            <thead>
                <tr>
                    <th rowspan="2" width="30px">Ref.</th>
                    <th rowspan="2">Forma de agrupamento dos condutores</th>
                    <th colspan="12">Número de circuitos ou de cabos multipolares</th>
                </tr>
                <tr>
                    <th width="30px">1</th>
                    <th width="30px">2</th>
                    <th width="30px">3</th>
                    <th width="30px">4</th>
                    <th width="30px">5</th>
                    <th width="30px">6</th>
                    <th width="30px">7</th>
                    <th width="30px">8</th>
                    <th width="50px">9 a 11</th>
                    <th width="50px">12 a 15</th>
                    <th width="50px">16 a 19</th>
                    <th>>=20</th>
                </tr>
            </thead>
            <tbody class="bg-white">
                <tr>
                    <th scope="row">${datas_table['ref_num']}</th>
                    <td>${datas_table['desc']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['1']})" class="tb_f_agrup">${datas_table['1']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['2']})" class="tb_f_agrup">${datas_table['2']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['3']})" class="tb_f_agrup">${datas_table['3']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['4']})" class="tb_f_agrup">${datas_table['4']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['5']})" class="tb_f_agrup">${datas_table['5']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['6']})" class="tb_f_agrup">${datas_table['6']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['7']})" class="tb_f_agrup">${datas_table['7']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['8']})" class="tb_f_agrup">${datas_table['8']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['9/11']})" class="tb_f_agrup">${datas_table['9/11']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['12/15']})" class="tb_f_agrup">${datas_table['12/15']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['16/19']})" class="tb_f_agrup">${datas_table['16/19']}</td>
                    <td onclick="SetVelueGrounping(${datas_table['20']})" class="tb_f_agrup">${datas_table['20']}</td>
                </tr>
            </tbody>
        </table>
    `
    $('#table_grouping').html(tb_html)
}

function ChangeTipoCarga(){
    var tipo_carga = $('#procalc-tipo-carga').val()
    if(tipo_carga === 'MOTOR'){
        document.getElementById('procalc-row-dados-motor').hidden = false
        document.getElementById('procalc_label_tipo_partida').hidden = false
        document.getElementById('procalc_col_tipo_partida').hidden = false
    }
    else{
        document.getElementById('procalc-row-dados-motor').hidden = true
        document.getElementById('procalc_label_tipo_partida').hidden = true
        document.getElementById('procalc_col_tipo_partida').hidden = true
    }
}

function CheckCorrenteRegulada(){
    let checkbox = document.getElementById('check_box_corrente_regulada')
    if(checkbox.checked){
        document.getElementById('corrente_regulada').hidden=false
    }
    else{
        document.getElementById('corrente_regulada').hidden=true
    }
}

function VerifyCorrentePartida(value){
    var tipo_partida = document.getElementById('procalc_tipo_partida').selectedOptions[0]
    var value_corrente = Number(document.getElementById('corrente_calc').value)
    var title = ''
    if(isNaN(Number(value))){
        ClassIsInvalid('corrente_calc_partida')
    }
    else{
        RemoveClassIsInvalid('corrente_calc_partida')
        if(tipo_partida.value === 'DIRETA'){
            if(Number(value) >= value_corrente * 6){
                RemoveClassBgWng('corrente_calc_partida')
            }
            else{
                AddClassBgWng('corrente_calc_partida')
                title = 'O valor da corrente de partida bem aceito para esse tipo de partida é maior ou igual a 6x a corrente nominal'
            }
        }
        else{
            if(Number(value) <= value_corrente * 3){
                RemoveClassBgWng('corrente_calc_partida')
            }
            else{
                AddClassBgWng('corrente_calc_partida')
                title = 'O valor da corrente de partida bem aceito para esse tipo de partida é menor ou igual a 3x a corrente nominal'
            }
        }
    }
    document.getElementById('corrente_calc_partida').title=title
}

function AddClassBgWng(id_element){
    let i = document.getElementById(id_element)
    let class_list = Array.from(i.classList)
    if(!class_list.includes('bg-warning')){
        i.classList.add('bg-warning')
    }
}

function RemoveClassBgWng(id_element){
    let i = document.getElementById(id_element)
    let class_list = Array.from(i.classList)
    if(class_list.includes('bg-warning')){
        i.classList.remove('bg-warning')
    }
}

window.onload = CheckElementAndShowContent('bt')