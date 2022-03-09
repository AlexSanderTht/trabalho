function verify_selects_show_modal(id_modal){
    // Funçãozinha para usar genericamente na ferramenta sem o uso de cookies
    const os_value = $('#pro-os').val();
    const area_value = $('#pro-area').val();
    if(os_value === 'none' || os_value === ''){
        alert("Selecione a OS!");
        return false
    }
    else if(area_value === 'none' || area_value === '') {
        alert("Selecione a AREA!");
        return false
    }
    else {
        $('#'+id_modal).modal('show')
        return true
    }
}

async function get_datas_class_isol(){
    // Função que pega todos os dados pertinentes do back end pro front
    var datas = {}
    if(verify_selects_show_modal('isolacao') === true){
        let os = $('#pro-os').val();
        await $.ajax({
          type: "GET",
          url: "ClasseIsol/" + os,
          dataType: 'json',
          success: function (data){
              datas = data
          },
          failure: function(error){
          },
         })
    }
    return datas
}

async function fill_all_selects(){
    // Executa todas as funções que preenche os selects
    var datas = await get_datas_class_isol()
    await fill_select_func(datas['funcaoOS'])
    await fill_selects_isol(datas['isol'])
    await fill_selects_ci(datas['CI'])
}
async function fill_select_func(data){
    // Preenche o select de função
    var dict_datas = data
    var options_funcs = `<option value="none">Selecione uma Função</option>`
    for(ids in dict_datas){
        options_funcs += `<option value="${ids}">${dict_datas[ids]}</option>`
    }
    document.getElementById('func-class-isol').innerHTML = options_funcs
}

async function fill_selects_isol(data){
    // Preenche todos os selects de isolação
    var dict_datas = data
    var options_funcs = `<option value="none">Selecione uma Isolação</option>`
    for(ids in dict_datas){
        options_funcs += `<option value="${ids}">${dict_datas[ids]}</option>`
    }
    document.getElementById('bt-isol').innerHTML = options_funcs
    document.getElementById('mt-isol').innerHTML = options_funcs
    document.getElementById('nt-isol').innerHTML = options_funcs
    document.getElementById('tr-isol').innerHTML = options_funcs
}

async function fill_selects_ci(data){
    // Funçãozinha que preenche todos os formularios de classe de isolação
    var dict_datas = data
    var options_bt = `<option value="none">Selecione uma Classe de Isolação</option>`
    var options_mt = `<option value="none">Selecione uma Classe de Isolação</option>`
    var options_tr = `<option value="none">Selecione uma Classe de Isolação</option>`
    var options_nt = `<option value="none">Selecione uma Classe de Isolação</option>`
    for(var i = 0; i < dict_datas['id'].length; i++){
        if(dict_datas['type'][i] == 'BT'){
            options_bt += `<option value="${dict_datas['id'][i]}">${dict_datas['class_isol'][i]}</option>`
        }
        else if(data['type'][i] == 'MT'){
            options_mt += `<option value="${dict_datas['id'][i]}">${dict_datas['class_isol'][i]}</option>`
        }
        else if(data['type'][i] == 'NEUTRO'){
            options_nt += `<option value="${dict_datas['id'][i]}">${dict_datas['class_isol'][i]}</option>`
        }
        else {
            options_tr += `<option value="${dict_datas['id'][i]}">${dict_datas['class_isol'][i]}</option>`
        }
    }
    document.getElementById('tr-class-isol').innerHTML = options_tr
    document.getElementById('nt-class-isol').innerHTML = options_nt
    document.getElementById('bt-class-isol').innerHTML = options_bt
    document.getElementById('mt-class-isol').innerHTML = options_mt
}