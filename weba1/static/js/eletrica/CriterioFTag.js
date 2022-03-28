function working_with_nav_menu(id_element, all_containers){
    for(let i = 0; i < all_containers.length; i++){
        if (all_containers[i] == id_element){
            $('#'+all_containers[i]).show()
            document.getElementById(all_containers[i]+'-nav').className = 'nav-item active'
            working_footer_crit_tag(all_containers[i])
        }
        else{
            document.getElementById(all_containers[i]+'-nav').className = 'nav-item'
            $('#'+all_containers[i]).hide()
        }
    }
}
function mani_modal_caracteres(first_header, second_header){
    $('#modal-caracteres-header').html(first_header)
    $('#modal-caracteres-second-header').html(second_header+'° Caractere')
    $('#modal-caracteres').modal('show')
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

async function pick_datas_acess_for_fill_selects(){
    let datas = await GetAcessOs($('#pro-os').val())
    fill_selects_crit_tag(datas, 'select-acess-crit-tag')
}

async function pick_datas_sinais_for_fill_selects(){
    let datas = await GetSinaisOs($('#pro-os').val())
    fill_selects_crit_tag(datas, 'select-sinais-crit-tag')
}
function fill_selects_crit_tag(datas, id_select){
    let options = ``
    $('#'+id_select).html('')
    for(keys in datas){
        options += `<option value="${keys}">${datas[keys]}</option>`
    }
    $('#'+id_select).html(options)
}

function working_footer_crit_tag(id_container){
    if(id_container == 'crit-tag-alimentacao'){
        let buttons = `<button type="button" class="btn btn-warning">Atualizar</button>
                       <button type="button" class="btn btn-warning" onclick="$('#criterios_tag').modal('hide')">Fechar</button>`
        $('#crit-tag-footer').html(buttons)
    }
    else{
        let buttons = `<button type="button" class="btn btn-warning" onclick="$('#criterios_tag').modal('hide')">Fechar</button>`
        $('#crit-tag-footer').html(buttons)
    }
}


