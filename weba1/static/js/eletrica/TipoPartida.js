async function handle_datas(url, tb_name, id_modal){
    // Função generica que pega os dados tanto de tipo de partida quanto motos status
    var field_name = tb_name + '_nome'
    var field_id = tb_name + '_id'
    var field_desc = tb_name + '_desc'
    var field_tipo = tb_name + '_tipo'
    var obj = {}
    var all_objs = {}

    await $.ajax({
          type: "GET",
          url: url,
          dataType: 'json',
          success: function (data){
              for(i in data){
                  obj[field_name] = data[i][field_name]
                  obj[field_desc] = data[i][field_desc]
                  if (data[i][field_desc]){
                      obj[field_tipo] = data[i][field_tipo]
                  }
                  all_objs[data[i][field_id]] = obj
                  obj = {}
              }
              $(id_modal).modal('show')
          },
          failure: function(error){
              alert("erro")
         },
    })
    return all_objs
}

async function print_options_search(url, tb_name, id_select, id_modal, elements){
    // Função generica que mostra as options tanto de tipo de partida quanto motor status
    var all_objs = await handle_datas(url, tb_name, id_modal)
    var field_name = tb_name + '_nome'
    var options = ''
    for(var idzao in all_objs){
        options += `<option value="${idzao}" onclick="display_datas('${idzao}', '${url}', '${tb_name}', '${id_modal}', '${elements}')">${all_objs[idzao][field_name]}</option>`
    }
    $(id_select).html(options)
}

async function display_datas(id, url, tb_name, id_modal, elements){
    // Função generica que preenche os formularios ao clicar em umas das opções
    var field_nome = tb_name + '_nome'
    var field_desc = tb_name + '_desc'
    var field_tipo = tb_name + '_tipo'
    var form_cdg = elements + '-cod'
    var form_desc = elements + '-desc'
    var forms_tipo = document.getElementsByName('tipo-partida-options')
    var all_datas = await handle_datas(url, tb_name, id_modal)
    if (all_datas[id][field_tipo]){
        for (var i = 0; i < forms_tipo.length; i++) {
            if (forms_tipo[i].value.toUpperCase() == all_datas[id][field_tipo]){
                forms_tipo[i].checked = true
            }
        }
    }
    document.getElementById(form_cdg).value=all_datas[id][field_nome]
    document.getElementById(form_desc).value=all_datas[id][field_desc]
}

async function filter_options(tb_name, id_search, url, id_modal, elements, id_select){
    var field_name = tb_name + '_nome'
    var search = document.getElementById(id_search).value
    var options = ''
    var all_datas = await handle_datas(url, tb_name, id_modal)
    for(id in all_datas){
        if(all_datas[id][field_name].toUpperCase().includes(search.toUpperCase())){
            options += `<option value="${id}" onclick="display_datas('${id}', '${url}', '${tb_name}', '${id_modal}', '${elements}')">${all_datas[id][field_name]}</option>`
        }
    }
    $(id_select).html(options)
}

function reset_forms(elements, tipo){
    var forms_tipo = document.getElementsByName('tipo-partida-options')
    var form_cgd = elements + '-cod'
    var form_desc = elements + '-desc'
    var form_search = elements + '-search'
    document.getElementById(form_cgd).value=""
    document.getElementById(form_desc).value=""
    document.getElementById(form_search).value=""
    if(tipo == 1){
         for (var i = 0; i < forms_tipo.length; i++) {
            if (forms_tipo[i].checked){
                forms_tipo[i].checked = false
            }
        }
    }
}

function clean_with_backspace(elements, tipo){
    var form_search = elements + '-search'
    const search = document.getElementById(form_search)
    search.addEventListener('keydown', function(event) {
    const key = event.key;
    if (key === "Backspace") {
        reset_forms(elements, tipo)
        }
    });
}