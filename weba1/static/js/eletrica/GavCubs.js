
async function handleCubs(){
    // pega todos os cubiculos
    var objs_cubs = {}
    var all_cubs = {}
    var num_os = document.getElementById('pro-os').value
    if (num_os == ""){
        return alert("Por Favor selecione uma OS!!")
    }
    await $.ajax({
          type: "GET",
          url: "Cubiculos/" + num_os,
          dataType: 'json',
          success: function (data){
              for(i in data){
                  objs_cubs['tb_cub_nome'] = data[i]['tb_cub_nome']
                  objs_cubs['tb_cub_id_eq_ele'] = data[i]['tb_cub_id_eq_ele']
                  all_cubs[data[i]['tb_cub_id']] = objs_cubs
                  objs_cubs = {}
              }
          },
          failure: function(error){
              alert("erro")
          },
    })
    return all_cubs
}

async function handleGavs(id_painel){
    // pega todos os cubiculos
    var objs_gavs = {}
    var all_gavs = {}
    var num_os = document.getElementById('pro-os').value
    await $.ajax({
          type: "GET",
          url: "Gavetas/" + num_os,
          dataType: 'json',
          success: function (data){
              for(i in data){
                  objs_gavs['tb_gav_nome'] = data[i]['tb_gav_nome']
                  objs_gavs['tb_gav_id_cub'] = data[i]['tb_gav_id_cub']
                  all_gavs[data[i]['tb_gav_id']] = objs_gavs
                  objs_gavs = {}
              }
          },
          failure: function(error){
              alert("erro")
          },
    })
    return all_gavs
}

async function handlePaineis(pn){
    // pega todos os paineis
    var objs_paineis = {}
    var all_paineis = {}
    var num_os = document.getElementById('pro-os').value
    if (num_os == ""){
        return alert("Por Favor selecione uma OS!!")
    }
    await $.ajax({
          type: "GET",
          url: "Paineis/" + num_os,
          dataType: 'json',
          success: function (data){
              for(i in data){
                  if(pn == 1){
                      if (data[i]['tb_eq_ele_tipo'] == 'PN'){
                          objs_paineis['tb_eq_ele_id_sub_area'] = data[i]['tb_eq_ele_id_sub_area']
                          objs_paineis['tb_eq_ele_id_stt'] = data[i]['tb_eq_ele_id_stt']
                          objs_paineis['tb_eq_ele_tag'] = data[i]['tb_eq_ele_tag']
                          objs_paineis['tb_eq_ele_tag_cliente'] = data[i]['tb_eq_ele_tag_cliente']
                          objs_paineis['tb_eq_ele_desc_pt'] = data[i]['tb_eq_ele_desc_pt']
                          objs_paineis['tb_eq_ele_desc_en'] = data[i]['tb_eq_ele_desc_en']
                          objs_paineis['tb_eq_ele_fluxograma'] = data[i]['tb_eq_ele_fluxograma']
                          objs_paineis['tb_eq_ele_local_planta'] = data[i]['tb_eq_ele_local_planta']
                          objs_paineis['tb_eq_ele_potencia_kw'] = data[i]['tb_eq_ele_potencia_kw']
                          objs_paineis['tb_eq_ele_potencia_kva'] = data[i]['tb_eq_ele_potencia_kva']
                          objs_paineis['tb_eq_ele_potencia_cv'] = data[i]['tb_eq_ele_potencia_cv']
                          objs_paineis['tb_eq_ele_tensao'] = data[i]['tb_eq_ele_tensao']
                          objs_paineis['tb_eq_ele_corrente'] = data[i]['tb_eq_ele_corrente']
                          objs_paineis['tb_eq_ele_fp'] = data[i]['tb_eq_ele_fp']
                          objs_paineis['tb_eq_ele_rendimento'] = data[i]['tb_eq_ele_rendimento']
                          objs_paineis['tb_eq_ele_forma_construtiva'] = data[i]['tb_eq_ele_forma_construtiva']
                          objs_paineis['tb_eq_ele_fabricante'] = data[i]['tb_eq_ele_fabricante']
                          objs_paineis['tb_eq_ele_fornecedor'] = data[i]['tb_eq_ele_fornecedor']
                          objs_paineis['tb_eq_ele_grau_protecao'] = data[i]['tb_eq_ele_grau_protecao']
                          objs_paineis['tb_eq_ele_obs'] = data[i]['tb_eq_ele_obs']
                          objs_paineis['tb_eq_ele_rev'] = data[i]['tb_eq_ele_rev']
                          objs_paineis['tb_eq_ele_fos'] = data[i]['tb_eq_ele_fos']
                          all_paineis[data[i]['tb_eq_ele_id']] = objs_paineis
                          objs_paineis = {}
                      }
                  }
                  else {
                      objs_paineis['tb_eq_ele_id_sub_area'] = data[i]['tb_eq_ele_id_sub_area']
                      objs_paineis['tb_eq_ele_id_stt'] = data[i]['tb_eq_ele_id_stt']
                      objs_paineis['tb_eq_ele_tag'] = data[i]['tb_eq_ele_tag']
                      objs_paineis['tb_eq_ele_tag_cliente'] = data[i]['tb_eq_ele_tag_cliente']
                      objs_paineis['tb_eq_ele_desc_pt'] = data[i]['tb_eq_ele_desc_pt']
                      objs_paineis['tb_eq_ele_desc_en'] = data[i]['tb_eq_ele_desc_en']
                      objs_paineis['tb_eq_ele_fluxograma'] = data[i]['tb_eq_ele_fluxograma']
                      objs_paineis['tb_eq_ele_local_planta'] = data[i]['tb_eq_ele_local_planta']
                      objs_paineis['tb_eq_ele_potencia_kw'] = data[i]['tb_eq_ele_potencia_kw']
                      objs_paineis['tb_eq_ele_potencia_kva'] = data[i]['tb_eq_ele_potencia_kva']
                      objs_paineis['tb_eq_ele_potencia_cv'] = data[i]['tb_eq_ele_potencia_cv']
                      objs_paineis['tb_eq_ele_tensao'] = data[i]['tb_eq_ele_tensao']
                      objs_paineis['tb_eq_ele_corrente'] = data[i]['tb_eq_ele_corrente']
                      objs_paineis['tb_eq_ele_fp'] = data[i]['tb_eq_ele_fp']
                      objs_paineis['tb_eq_ele_rendimento'] = data[i]['tb_eq_ele_rendimento']
                      objs_paineis['tb_eq_ele_forma_construtiva'] = data[i]['tb_eq_ele_forma_construtiva']
                      objs_paineis['tb_eq_ele_fabricante'] = data[i]['tb_eq_ele_fabricante']
                      objs_paineis['tb_eq_ele_fornecedor'] = data[i]['tb_eq_ele_fornecedor']
                      objs_paineis['tb_eq_ele_grau_protecao'] = data[i]['tb_eq_ele_grau_protecao']
                      objs_paineis['tb_eq_ele_obs'] = data[i]['tb_eq_ele_obs']
                      objs_paineis['tb_eq_ele_rev'] = data[i]['tb_eq_ele_rev']
                      objs_paineis['tb_eq_ele_fos'] = data[i]['tb_eq_ele_fos']
                      objs_paineis['tb_eq_ele_tipo'] = data[i]['tb_eq_ele_tipo']
                      all_paineis[data[i]['tb_eq_ele_id']] = objs_paineis
                      objs_paineis = {}
                  }

              }
              $('#gav-cub').modal('show')
          },
          failure: function(error){
              alert("erro")
          },
    })
    return all_paineis
}

async function print_options_painel(){
    var datas = await handlePaineis(1)
    var options = ''
    var all_tags = []
    for(ids in datas){
        if (all_tags.includes(datas[ids]['tb_eq_ele_tag'])){
            //
        }
        else{
            all_tags.push(datas[ids]['tb_eq_ele_tag'])
            options += `<option data-value="${ids}" value=${datas[ids]['tb_eq_ele_tag']}></option>`
        }

    }
    $('#paineis-options').html(options)
}

async function print_options_cubs() {
    var datas = await select_painel()
    var options = ''
    var all_tags = []
    for(ids in datas){
        if (all_tags.includes(datas[ids]['tb_cub_nome'])){
            //
        }
        else{
            all_tags.push(datas[ids]['tb_cub_nome'])
            options += `<option data-value="${ids}" value=${datas[ids]['tb_cub_nome']}></option>`
        }
    }
    $('#cubs-options').html(options)
}

async function select_cub(){
    var objs_gav = {}
    var all_gav = {}
    var cub = document.getElementById('select-cubs').value
    await $.ajax({
          type: "GET",
          url: "Gavetas/" + cub,
          dataType: 'json',
          success: function (data){
              document.getElementById('select-gav').readOnly=false
              for(i in data){
                  objs_gav['tb_gav_nome'] = data[i]['tb_gav_nome']
                  objs_gav['tb_gav_id_cub'] = data[i]['tb_gav_id_cub']
                  all_gav[data[i]['tb_gav_id']] = objs_gav
                  objs_gav = {}
              }
          },
          failure: function(error){
              alert("erro")
          },
    })
    return all_gav
}

async function print_options_gav() {
    var datas = await select_cub()
    var options = ''
    for(ids in datas){
        //if (all_tags.includes(datas[ids]['tb_gav_nome'])){
            //
        //}
        //else{
            //all_tags.push(datas[ids]['tb_gav_nome'])
        options += `<option data-value="${ids}" value=${datas[ids]['tb_gav_nome']}></option>`
        //}
    }
    $('#gav-options').html(options)
}

async function clean_cub_gav(all){
    if(all == 1){
        document.getElementById('select-paineis').value=""
        document.getElementById('select-cubs').value=""
        document.getElementById('select-gav').value=""
        document.getElementById('select-cubs').readOnly=true
        document.getElementById('select-gav').readOnly=true
        $('#select-cargas').html('')
    }
    else{
        document.getElementById('select-cubs').value=""
        document.getElementById('select-gav').value=""
    }
}

function clean_with_bs(all, element){
    const input = document.getElementById(element)
    input.addEventListener('keydown', function(event) {
        const key = event.key; // const {key} = event; ES6+
        if (key === "Backspace") {
            clean_cub_gav(all)
        }
    });
}

async function select_painel(){
    var objs_cub = {}
    var all_cub = {}
    var painel = document.getElementById('select-paineis').value
    await $.ajax({
          type: "GET",
          url: "Cubiculos/" + painel,
          dataType: 'json',
          success: function (data){
              document.getElementById('select-cubs').readOnly=false
              for(i in data){
                  objs_cub['tb_cub_nome'] = data[i]['tb_cub_nome']
                  objs_cub['tb_cub_id_eq_ele'] = data[i]['tb_cub_id_eq_ele']
                  all_cub[data[i]['tb_cub_id']] = objs_cub
                  objs_cub = {}
              }
          },
          failure: function(error){
              alert("erro")
          },
    })
    return all_cub
}


