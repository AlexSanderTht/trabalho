function FillFuncsAndShowModalConfigCC(){
    if(verify_selects_show_modal('config-calc-cabos')){
        $.ajax({
              type: "GET",
              url: "AllFuncOsInConfigCC/",
              dataType: 'json',
              success: function (data){
                  FillSelectFunc(data['AllFuncs'])
                  ClearConfigCC()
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
              },
              failure: function(error){
              },
        })
    }
    else{
        $('#content_bt_or_mt').html(``)
        document.getElementById('tensao-func-config-cc').value = ''
    }
}

function ClearConfigCC(){
    $('#func-config-cc').val("none")
    document.getElementById('tensao-func-config-cc').value = ''
}