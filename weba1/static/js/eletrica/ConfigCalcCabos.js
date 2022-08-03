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

function FillSelectFunc(datas_func){
    var options_select_func = `<option value="none">Selecione uma Função!</option>`
    for(let id_func in datas_func){
        options_select_func += `<option value="${id_func}">${datas_func[id_func]}</option>`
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
                  document.getElementById('tensao-func-config-cc').value = data['tensao_func']
                  document.getElementById('nivel_tensao_func_config_cc').value = data['nivel_tensao']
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
    var corrente_curto_limitada = document.getElementById('procalc-circuit-current-limit').value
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
                if(corrente_curto_limitada.length>0){
                    if(VerifyValuesFloatConfigCC(corrente_curto_limitada, 0, 1000) === false){
                        errors['invalidos'].push('Corrente de curto limitada')
                    }
                }
                else{
                    errors['invalidos'].push('Corrente de curto limitada')
                }
            }
            else{
                corrente_curto_limitada = null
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