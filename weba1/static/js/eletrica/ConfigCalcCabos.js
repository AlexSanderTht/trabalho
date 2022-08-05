function FillFuncsAndShowModalConfigCC(){
    if(verify_selects_show_modal('config-calc-cabos')){
        $.ajax({
              type: "GET",
              url: "AllFuncOsInConfigCC/",
              dataType: 'json',
              success: function (data){
                  ClearConfigCC()
                  FillSelectFunc(data['AllFuncs'])
              },
              failure: function(error){
              },
        })
    }
}

function ChangeFuncFillTensao(option_selected){
    if(option_selected.value != "none"){
        document.getElementById('tensao-func-config-cc').value = option_selected.title
    }
    else{
        document.getElementById('tensao-func-config-cc').value = ''
    }
}
function FillSelectFunc(datas_func){
    var options_select_func = `<option value="none">Selecione uma Função!</option>`
    for (let i = 0; i < datas_func.length; i++){
        options_select_func += `<option value="${datas_func[i]['id']}" title="${datas_func[i]['tensao']}">${datas_func[i]['nome']}</option>`
    }
    $('#func-config-cc').html(options_select_func)
}

function SendFuncForVerifyNivelTensao(){
    var func_selected = $('#func-config-cc').val()
    if(func_selected != "none"){
        $.ajax({
              type: "GET",
              url: "NivelTensionFuncConfigCC/" + func_selected + "/",
              dataType: 'json',
              success: function (data){
                  $('#content_bt_or_mt').html(data['page_render'])
                  document.getElementById('nivel_tensao_func_config_cc').value = data['nivel_tensao']
                  if(data['datas_forms'] != null){
                      FillFormsConfigCCBT(data['datas_forms'])
                  }
              },
              failure: function(error){
              },
        })
    }
    else{
        ClearConfigCC()
    }
}

function ClearConfigCC(){
    $('#func-config-cc').val("none")
    document.getElementById('tensao-func-config-cc').value = ''
    document.getElementById('nivel_tensao_func_config_cc').value = ''
    $('#content_bt_or_mt').html(``)
}

function SendConfigCCBack(){
    var datas_config_cc = GetAndVerifyDatasConfigCCBt()
    if(typeof datas_config_cc === "string"){
        return alert(datas_config_cc)
    }
    $.ajax({
          type: "POST",
          url: "ConfigCalcCabos/",
          dataType: 'json',
          data: {'DatasFront': JSON.stringify(datas_config_cc)},
          success: function (data){
              alert(data['return'])
          }
    });
}

function GetAndVerifyDatasConfigCCBt(){
    var funcao = $('#func-config-cc').val()
    var maneira_instalar = $('#procalc-install-mode').val()
    var sistema = document.getElementById('procalc-system').selectedOptions[0].title
    var cabo = $('#procalc-cable').val()
    var tipo_cabo = document.getElementById('tipo_cabo').selectedOptions[0].innerHTML
    var temperatura_ambiente = $('#procalc-temperature-env').val()
    var select_conformacao_cabos = document.getElementById('unipolar_conformacao')
    var conformacao_cabos = {'id': select_conformacao_cabos.options[select_conformacao_cabos.selectedIndex].value, 'value': select_conformacao_cabos.options[select_conformacao_cabos.selectedIndex].innerHTML}
    var dist_unipolar = $('#unipolar_espacameno').val()
    var material_condutor = $('#material_condutor').val()
    var fator_agrup = document.getElementById('procalc-clustering-factor').value
    var corrente_curto = document.getElementById('procalc-circuit-current').value
    var harmonicos = document.getElementById('procalc-harmonic').value
    var sec_min = $('#procalc-sec-cond').val()
    var sec_max = $('#secao_maxima').val()
    var condutores_fase = document.getElementById('numero_condutores').value
    var disp_prot = GetDispProtSelected()
    var tempo_atuacao_disp_prot = document.getElementById('temp_dips_protecao').selectedOptions[0].innerHTML
    var corrente_nominal_disj = document.getElementById('corrente_disjuntor_nominal').value
    var corrente_curto_limitada = null
    var queda_tensao_circuito = document.getElementById('procalc-drop-voltage-circuit').value
    var queda_tensao_circuito_partida = document.getElementById('procalc-drop-voltage-circuit-start').value
    var errors = {'nao_selecionados': [], 'invalidos': []}
    if (funcao!= "none"){
        if(maneira_instalar === '0'){
            errors['nao_selecionados'].push('Maneira de instalar')
        }
        if(sistema === '0'){
            errors['nao_selecionados'].push('Sistema')
        }
        if(cabo === '0'){
            errors['nao_selecionados'].push('Cabo')
        }

        if(tipo_cabo === '---'){
            errors['nao_selecionados'].push('Tipo Cabo')
        }
        else{
            if(tipo_cabo === 'UNIPOLAR'){
                if(conformacao_cabos['id'] === '0'){
                    errors['nao_selecionados'].push('Conformação Cabos')
                }
                else{
                    if(conformacao_cabos['value'] === 'Justaposto espaçado Horizontal' || conformacao_cabos['value'] === 'Justaposto espaçado Vertical'){
                        if(dist_unipolar === '0'){
                            errors['nao_selecionados'].push('Distancia Unipolar')
                        }
                    }
                    else{
                        dist_unipolar = null
                    }
                }
            }
            else{
                conformacao_cabos = null
            }
        }

        if(temperatura_ambiente === '0'){
            errors['nao_selecionados'].push('Temperatura ambiente')
        }

        if(fator_agrup.length>0){
            if(VerifyValuesFloatConfigCC(fator_agrup,0, 1) === false){
                errors['invalidos'].push('Fator de agrupamento')
            }
        }
        else{
            errors['invalidos'].push('Fator de agrupamento')
        }

        if(corrente_curto.length>0){
            if(VerifyValuesFloatConfigCC(corrente_curto,0, 1000) === false){
                errors['invalidos'].push('Corrente de curto')
            }
        }
        else{
            errors['invalidos'].push('Corrente de curto')
        }

        if(harmonicos.length === 0){
            harmonicos = null
        }
        else{
            if(VerifyValuesFloatConfigCC(harmonicos, 0, 100) === false){
                errors['invalidos'].push('Harmonicos')
            }
        }


        if(condutores_fase.length>0){
            sec_min = null
            sec_max = null
        }
        else{
            if(sec_min === '0' || sec_max === '0'){
                errors['nao_selecionados'].push('Seção minima e maxima')
            }
            else{
                condutores_fase = null
            }
        }

        if(disp_prot === null){
            errors['nao_selecionados'].push('Dispositivo de proteção')
        }
        else{
            if(tempo_atuacao_disp_prot === '---'){
                errors['nao_selecionados'].push('Tempo atuação dispositivo de proteção')
            }

            if(corrente_nominal_disj.length>0){
                if(VerifyValuesFloatConfigCC(corrente_nominal_disj, 0, 1000) === false){
                    errors['invalidos'].push('Corrente Nominal Disjuntor')
                }
            }
            else{
                errors['invalidos'].push('Corrente Nominal Disjuntor')
            }

            if(disp_prot === 'LIMITADOR'){
                corrente_curto_limitada = document.getElementById('procalc-circuit-current-limit').value
                if(corrente_curto_limitada.length>0){
                    if(VerifyValuesFloatConfigCC(corrente_curto_limitada, 0, 1000) === false){
                        errors['invalidos'].push('Corrente de curto limitada')
                    }
                }
                else{
                    errors['invalidos'].push('Corrente de curto limitada')
                }
            }
            else if(disp_prot === 'OUTRO'){
                tempo_atuacao_disp_prot = document.getElementById('temp_dips_protecao_livre').value
                if(tempo_atuacao_disp_prot.length>0){
                    if(VerifyValuesFloatConfigCC(tempo_atuacao_disp_prot, 0, false) === false){
                        errors['invalidos'].push('Tempo atuação disp. proteção')
                    }
                }
                else{
                    errors['invalidos'].push('Tempo atuação disp. proteção')
                }
            }
        }

        if(queda_tensao_circuito.length>0){
            if(VerifyValuesFloatConfigCC(queda_tensao_circuito, 0, 100) === false){
                errors['invalidos'].push('Queda de tensão do circuito')
            }
        }
        else{
           errors['invalidos'].push('Queda de tensão do circuito')
        }

        if(queda_tensao_circuito_partida.length>0){
            if(VerifyValuesFloatConfigCC(queda_tensao_circuito_partida, 0, 100) === false){
                errors['invalidos'].push('Queda de tensão do circuito na partida')
            }
        }
        else{
            errors['invalidos'].push('Queda de tensão do circuito na partida')
        }


    }
    else {
        errors.push('Função não selecionada')
    }

    if(errors['nao_selecionados'].length === 0 && errors['invalidos'].length === 0){
        return {
            'funcao': funcao,
            'maneira_instalar': maneira_instalar,
            'sistema': sistema,
            'cabo': cabo,
            'tipo_cabo': tipo_cabo,
            'temperatura_ambiente': temperatura_ambiente,
            'conformacao_cabos': conformacao_cabos,
            'dist_unipolar': dist_unipolar,
            'material_cond': material_condutor,
            'fator_agrup': fator_agrup,
            'corrente_curto': corrente_curto,
            'harmonicos': harmonicos,
            'sec_min': sec_min,
            'sec_max': sec_max,
            'condutores_fase': condutores_fase,
            'disp_prot': disp_prot,
            'tempo_atuacao_disp_prot': tempo_atuacao_disp_prot,
            'corrente_nominal_disj': corrente_nominal_disj,
            'corrente_curto_limitada': corrente_curto_limitada,
            'queda_tensao_circuito': queda_tensao_circuito,
            'queda_tensao_circuito_partida': queda_tensao_circuito_partida
        }
    }
    else{
        var string_return = ''
        if(errors["nao_selecionados"].length > 0){
            string_return += 'Formularios não selecionados:\n' + errors["nao_selecionados"].join(',\n')
        }
        if(errors['invalidos'].length > 0){
            string_return += '\n\nInvalidos:\n' + errors["invalidos"].join(',\n')
        }
        return string_return
    }
}

function FillFormsConfigCCBT(datas_forms){
    var sistema = document.getElementById('procalc-system')
    var tipo_cabo = document.getElementById('tipo_cabo')
    var confomacao_cabos = document.getElementById('unipolar_conformacao')
    var content_conformacao = null
    var all_radios_dp = document.querySelectorAll('[name="disp_prot_config_cc"]')
    $('#procalc-install-mode').val(datas_forms['maneira_install'])
    for (let i = 0; i < sistema.options.length; i++){
        if(sistema.options[i].title == datas_forms['sistema']){
            sistema.selectedIndex = i
            break
        }
    }
    Fill_Tipo_Cabo(sistema)
    $('#procalc-cable').val(datas_forms['cabo'])
    for(let i = 0; i < tipo_cabo.options.length; i++){
        if(tipo_cabo.options[i].innerHTML == datas_forms['tipo_cabo']){
            tipo_cabo.selectedIndex = i
            break
        }
    }
    $('#procalc-temperature-env').val(datas_forms['temperatura_ambiente'])
    ShowConformacaoCabos(datas_forms['tipo_cabo'])
    for(let i = 0; i < confomacao_cabos.options.length; i++){
        if(confomacao_cabos.options[i].value == datas_forms['conformacao_cabos']){
            confomacao_cabos.selectedIndex = i
            content_conformacao = confomacao_cabos.options[i].innerHTML
            break
        }
    }
    ShowEspacamentoUnipolar(content_conformacao)
    $('#unipolar_espacameno').val(datas_forms['dist_unipolar'])
    $('#material_condutor').val(datas_forms['material_cond'])
    document.getElementById('procalc-clustering-factor').value = datas_forms['fator_agrup']
    document.getElementById('procalc-circuit-current').value = datas_forms['corrente_curto']
    document.getElementById('procalc-harmonic').value = datas_forms['harmonicos']
    if(datas_forms['cond_fase'] != null){
        document.getElementById('numero_condutores').value = datas_forms['cond_fase']
    }
    else{
        $('#procalc-sec-cond').val(datas_forms['sec_min'])
        $('#secao_maxima').val(datas_forms['sec_max'])
    }
    for(let i = 0; i < all_radios_dp.length; i++){
        if(all_radios_dp[i].value == datas_forms['dp']){
            all_radios_dp[i].checked = true
        }
        else{
            all_radios_dp[i].checked = false
        }
    }
    if(datas_forms['dp'] === 'CAIXA ABERTA'){
        SelectDisjuntorCaixaaberta()
    }
    else if(datas_forms['dp'] === 'CAIXA MOLDADA'){
        SelectDisjuntorCaixaMoldada()
    }
    else if(datas_forms['dp'] === 'OUTRO'){
        SelectDispProtOutro()
    }
    else{
        SelectDisjuntorLimitado()
    }
    if(datas_forms!="OUTRO"){
        var dp_tempo_atuacao = document.getElementById('temp_dips_protecao')
        for(let i = 0; i < dp_tempo_atuacao.options.length; i++){
            if(Number(dp_tempo_atuacao.options[i].innerHTML) === Number(datas_forms['dp_tempo_atuacao'])){
                dp_tempo_atuacao.selectedIndex = i
                break
            }
        }
    }
    else{
        document.getElementById('temp_dips_protecao_livre').value = datas_forms['dp_tempo_atuacao']
    }
    document.getElementById('corrente_disjuntor_nominal').value = datas_forms['corrente_nom']
    document.getElementById('procalc-circuit-current-limit').value = datas_forms['corrente_curto_lim']
    document.getElementById('procalc-drop-voltage-circuit').value = datas_forms['queda_tensao_circuito']
    Tensao_origem(datas_forms['queda_tensao_circuito'], 'ORIGEM')
    document.getElementById('procalc-drop-voltage-circuit-start').value = datas_forms['queda_tensao_partida']
    Tensao_origem(datas_forms['queda_tensao_partida'], 'PARTIDA')
}

function GetDispProtSelected(){
    var all_radios = document.querySelectorAll('[name="disp_prot_config_cc"]')
    var element_selected = null
    for (let i = 0; i < all_radios.length; i++){
        if(all_radios[i].checked){
            element_selected = all_radios[i].value
            break
        }
    }
    return element_selected
}

function VerifyValuesFloatConfigCC(value, range_min, range_max){
    var valid = true
    if (isNaN(Number(value))){
        valid = false
    }
    else{
        if(range_max!=false) {
            if(Number(value)>=range_min && Number(value)<=range_max){
                valid = true
            }
            else{
                valid = false
            }
        }
    }
    return valid
}