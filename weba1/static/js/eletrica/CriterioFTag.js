function mani_modal_caracteres(first_header, second_header){
    $('#modal-caracteres-header').html(first_header)
    $('#modal-caracteres-second-header').html(second_header+'° Caractere')
    $('#modal-caracteres').modal('show')
}

function mani_modal_config_tag(first_header, second_header){
    let all_buttons = document.getElementById('div-buttons-caracteres').children
    for(let i = 0; i < all_buttons.length; i++){
        all_buttons[i].onclick = function () {mani_modal_caracteres(second_header, all_buttons[i].value)};
    }
    $('#modal-cong-tag-header').html(first_header)
    $('#modal-cong-tag-second-header').html(second_header)
    $('#modal-conf-tag').modal('show')
}

function check_only_1_element(id_element, queryselector){
    let all_element = document.querySelectorAll("[name=" + queryselector + "]")
    for(let i = 0; i < all_element.length; i++){
        if(all_element[i].id == id_element){
            all_element[i].checked=true
        }
        else{
            all_element[i].checked=false
        }
    }
}

async function GetAcessOs(os){
    let all_acess = ''
    await $.ajax({
      type: "GET",
      url: "AcessOsinFTag/" + os,
      dataType: 'json',
      success: function (data){
          all_acess = data
      },
      failure: function(error){
      },
    })
    return all_acess
}

async function GetSinaisOs(os){
    let all_sinais = ''
    await $.ajax({
      type: "GET",
      url: "SinaisOsinFTag/" + os,
      dataType: 'json',
      success: function (data){
          all_sinais = data
      },
      failure: function(error){
      },
    })
    return all_sinais
}

// async function verify_os_and_env_datas(){
//     if(verify_selects_show_modal('criterios_tag') === true){
//         var all_Acess = await GetAcessOs($('#pro-os').val())
//         var all_Sinais = await GetSinaisOs($('#pro-os').val())
//
//     }
// }

function fill_selects_config_tag(datas, id_select){
    let options = ``
    $('#'+id_select).html('')
    for(keys in datas){
        options += `<option value="${keys}">${datas[keys]}</option>`
    }
    $('#'+id_select).html(options)
}

async function press_button_sinais(){
    let all_Sinais = await GetSinaisOs($('#pro-os').val())
    fill_selects_config_tag(all_Sinais, 'select-conf-tag')
    mani_modal_config_tag('Cabos de Sinais', 'Sinais')
}

async function press_button_acess(){
    let all_Acess = await GetAcessOs($('#pro-os').val())
    fill_selects_config_tag(all_Acess, 'select-conf-tag')
    mani_modal_config_tag('Cabos Auxiliares', 'Auxiliares')
}