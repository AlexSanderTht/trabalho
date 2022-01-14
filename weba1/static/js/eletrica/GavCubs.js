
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
                          objs_paineis['tb_eq_ele_id_fos'] = data[i]['tb_eq_ele_id_fos']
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
                      objs_paineis['tb_eq_ele_id_fos'] = data[i]['tb_eq_ele_id_fos']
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
    document.getElementById('select-cubs').disabled=1
    document.getElementById('select-gav').disabled=1
    document.getElementById('gav-reserve').disabled=1
    document.getElementById('gav-reserve').checked = false
    var datas = await handlePaineis(1)
    var options = `<option value="none">Selecione um Painel</option>`
    var all_tags = []
    for(ids in datas){
        if (all_tags.includes(datas[ids]['tb_eq_ele_tag'])){
            //
        }
        else{
            all_tags.push(datas[ids]['tb_eq_ele_tag'])
            options += `<option value="${datas[ids]['tb_eq_ele_tag']}">${datas[ids]['tb_eq_ele_tag']}</option>`
        }
    }
    $('#select-paineis').html(options)
}

async function print_options_cubs_and_gavs() {
    var datas_cub = await pick_cubs()
    var datas_gav = await pick_gavs()
    var options_cubs = `<option value="none">----</option>`
    var options_gavs = `<option value="none">----</option>`
    var all_tags = []
    var class_btp = ''
    for(ids in datas_cub){
        if (all_tags.includes(datas_cub[ids]['tb_cub_nome'])){
            //
        }
        else{
            all_tags.push(datas_cub[ids]['tb_cub_nome'])
            options_cubs += `<option value=${datas_cub[ids]['tb_cub_nome']}>${datas_cub[ids]['tb_cub_nome']}</option>`
        }
    }
    all_tags = []
    for(ids in datas_gav){
        if (all_tags.includes(datas_gav[ids]['tb_gav_nome'])){
            //
        }
        else{
            if (datas_gav[ids]['carga'] == 1 || datas_gav[ids]['tb_gav_reserve'] == 1){
                class_btp = 'bg-success'
            }
            else{
                class_btp = 'bg-danger'
            }
            all_tags.push(datas_gav[ids]['tb_gav_nome'])
            options_gavs += `<option class="${class_btp}" value=${datas_gav[ids]['tb_gav_nome']}>${datas_gav[ids]['tb_gav_nome']}</option>`
        }
    }
    $('#select-cubs').html(options_cubs)
    $('#select-gav').html(options_gavs)
}

async function pick_gavs(){
    var objs_gav = {}
    var all_gav = {}
    var painel = $('#select-paineis').val();
    if (painel == 'none'){
        document.getElementById('select-cubs').disabled=1
        document.getElementById('select-gav').disabled=1
        document.getElementById('gav-reserve').disabled=1
        document.getElementById('gav-reserve').checked = false
        document.getElementById('btn-del-gav-cub').disabled=1
    }
    await $.ajax({
          type: "GET",
          url: "Gavetas/" + painel,
          dataType: 'json',
          success: function (data){
              for(i in data){
                  objs_gav['tb_gav_nome'] = data[i]['tb_gav_nome']
                  objs_gav['tb_gav_id_cub'] = data[i]['tb_gav_id_cub']
                  objs_gav['tb_gav_reserve'] = data[i]['tb_gav_reserve']
                  objs_gav['carga'] = data[i]['carga']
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

async function pick_cubs(){
    var objs_cub = {}
    var all_cub = {}
    var painel = $('#select-paineis').val();
    if (painel != 'none'){
        await $.ajax({
          type: "GET",
          url: "Cubiculos/" + painel,
          dataType: 'json',
          success: function (data){
              document.getElementById('select-cubs').disabled=0
              document.getElementById('select-gav').disabled=0
              document.getElementById('gav-reserve').disabled=1
              document.getElementById('gav-reserve').checked = false
              document.getElementById('btn-del-gav-cub').disabled=1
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
    }

    return all_cub
}

async function gav_selected(){
    await print_cub_per_gav()
    var gav = $('#select-gav').val();
    var painel = $('#select-paineis').val();
    var cub = $('#select-cubs').val();
    var reserve = ''
    var id = ''
    var dict_return = {}
    await $.ajax({
          type: "POST",
          url: "GavReserve/" + 0,
          dataType: 'json',
          data: {'gav': gav,
                 'painel': painel,
                 'cub': cub},
          success: function (data){
              if (data['carga']){
                  document.getElementById('gav-reserve').disabled = true
              }
              else{
                  for (i in data){
                  id = data[i]['tb_gav_id']
                  if (data[i]['tb_gav_reserve'] != 1){
                      document.getElementById('gav-reserve').disabled=0
                      document.getElementById('gav-reserve').checked = false
                      reserve = 0
                  }
                  else {
                      document.getElementById('gav-reserve').disabled=0
                      document.getElementById('gav-reserve').checked = true
                      reserve = 1
                      break
                  }
              }
              }
          },
          failure: function(error){
              alert("erro")
          },
    })
    dict_return['id'] = id
    dict_return['reserve'] = reserve
    return dict_return
}

async function gavs_per_cub(){
    var obj_gavs = {}
    var all_gavs = {}
    var painel = $('#select-paineis').val();
    var cub = $('#select-cubs').val();
    if (cub == 'none'){
        return 0
    }
    await $.ajax({
          type: "GET",
          url: "GavPerCub/"+ painel + "/" + cub,
          dataType: 'json',
          success: function (data){
              for(i in data){
                  obj_gavs['tb_gav_nome'] = data[i]['tb_gav_nome']
                  obj_gavs['tb_gav_id_cub'] = data[i]['tb_gav_id_cub']
                  obj_gavs['tb_gav_reserve'] = data[i]['tb_gav_reserve']
                  obj_gavs['carga'] = data[i]['carga']
                  all_gavs[data[i]['tb_gav_id']] = obj_gavs
                  obj_gavs = {}
              }
              document.getElementById('btn-del-gav-cub').disabled=0
          },
          failure: function(error){
              alert("erro")
          },
    })
    return all_gavs
}

async function print_options_gav_per_cub(){
    var gavs = await gavs_per_cub()
    var options_gavs = `<option value="none">----</option>`
    var all_tags = []
    var class_btp = ''
    if (gavs == 0){
        return await print_options_cubs_and_gavs()
    }
    for(ids in gavs){
        if (all_tags.includes(gavs[ids]['tb_gav_nome'])){
            //
        }
        else{
            if (gavs[ids]['carga'] == 1 || gavs[ids]['tb_gav_reserve'] == 1){
                class_btp = 'bg-success'
            }
            else{
                class_btp = 'bg-danger'
            }
            all_tags.push(gavs[ids]['tb_gav_nome'])
            options_gavs += `<option class="${class_btp}" value=${gavs[ids]['tb_gav_nome']}>${gavs[ids]['tb_gav_nome']}</option>`
        }
    }
    $('#select-gav').html(options_gavs)
}

async function pick_gav(){
    var obj_cub = {}
    var all_cub = {}
    var gav = $('#select-gav').val();
    var painel = $('#select-paineis').val();
    if (gav == 'none'){
        return 0
    }
    await $.ajax({
          type: "GET",
          url: "CubPerGav/"+ painel + "/" + gav,
          dataType: 'json',
          success: function (data){
              for(i in data){
                  obj_cub['tb_cub_nome'] = data[i]['tb_cub_nome']
                  obj_cub['tb_cub_id_eq_ele'] = data[i]['tb_cub_id_eq_ele']
                  all_cub[data[i]['tb_cub_id']] = obj_cub
                  obj_cub = {}
              }
              document.getElementById('btn-del-gav-cub').disabled=0
          },
          failure: function(error){
              alert("erro")
          },
    })
    return all_cub
}

async function print_cub_per_gav(){
    var cub = await pick_gav()
    if (cub == 0){
        return await print_options_cubs_and_gavs()
    }
    var option_cub = `<option value="none">----</option>`
    for (id in cub){
        option_cub += `<option value=${cub[id]['tb_cub_nome']} selected>${cub[id]['tb_cub_nome']}</option>`
    }
    $('#select-cubs').html(option_cub)
}

async function change_reserve(){
    var datas_func = await gav_selected()
    var reserve = ''
    if (datas_func['reserve'] == 0){
        reserve = 1
    }
    else {
        reserve = 0
    }
    await $.ajax({
          type: "PUT",
          url: "GavReserve/" + datas_func['id'],
          dataType: 'json',
          data: {'reserve': reserve},
          success: function (data){
              if (data['sucess']){
                  alert(data['sucess'])
                  gav_selected()
              }
              else{
                  alert(data['error'])
              }
          },
          failure: function(error){
              alert("erro")
          },
    })
    await print_options_cubs_and_gavs()
}

function show_modal(){
    var painel = $('#select-paineis').val();
    if (painel == 'none'){
        return alert("Por favor selecione um Painel!!")
    }
    else{
        document.getElementById('select-paineis').disabled=1
        $('#register-gav-cub').show()
    }
}

async function print_cubs_reg(){
    var cubs = await pick_cubs()
    var all_tags = []
    var options = ""
    for(ids in cubs){
        if (all_tags.includes(cubs[ids]['tb_cub_nome'])){
            //
        }
        else{
            all_tags.push(cubs[ids]['tb_cub_nome'])
            options += `<option value=${cubs[ids]['tb_cub_nome']}>${cubs[ids]['tb_cub_nome']}</option>`
        }
    }
    document.getElementById('select-gav').disabled=1
    document.getElementById('select-cubs').disabled=1
    $('#options-cub-reg').html(options)
}

function clean_forms_register(){
    document.getElementById('form-register-cub').value=""
    document.getElementById('form-register-gav').value=""
}

async function register_cubs(){
    var sucess = 0
    var cub = document.getElementById('form-register-cub').value
    var painel = $('#select-paineis').val()
    const regex = /\W|_/
    if (cub == ""){
        return alert("Digite um novo cubículo ou selecione um!!")
    }
    if (regex.test(cub)){
        clean_forms_register()
        return alert("Não pode conter caracteres especiais no nome do Cubículo!!")
    }
    await $.ajax({
          type: "POST",
          url: "RegCub/",
          dataType: 'json',
          data: {'cub': cub,
                 'painel': painel},
          success: function (data){
              if (data['success']){
                  sucess = 1
              }
              else if(data['passa']){
                  sucess = 1
              }
              else{
                  alert(data['erro'])
              }
          },
          failure: function(error){
              alert("Erro Inesperado")
          },
    })
    return sucess
}

async function register_gavs(){
    var func_cub = await register_cubs()
    if (func_cub == 1){
        var reserve = ''
        var painel = $('#select-paineis').val()
        var cub = document.getElementById('form-register-cub').value
        var gav = document.getElementById('form-register-gav').value
        var checkbox = document.getElementById('gav-reserve-reg')
        const regex = /\W|_/
        if(checkbox.checked){
            reserve = 1
        }
        else{
            reserve = 0
        }

        if (gav == ""){
            return alert("Verifique se o campo de Gaveta está preenchido corretamente!!")
        }
        if (regex.test(gav)){
            clean_forms_register()
            return alert("Não pode conter caracteres especiais no nome da Gaveta!!")
        }
        await $.ajax({
          type: "POST",
          url: "RegGav/",
          dataType: 'json',
          data: {'cub': cub,
                 'painel': painel,
                 'gav': gav,
                 'reserve': reserve},
          success: function (data){
              if (data['success']){
                  alert(data['success'])
                  clean_forms_register()
              }
              else{
                  alert(data['erro'])
              }
          },
          failure: function(error){
              alert("Erro Inesperado")
          },
        })
    }
}

async function verif_cub_del(){
    var painel = $('#select-paineis').val()
    var cub = $('#select-cubs').val();
    await $.ajax({
          type: "POST",
          url: "DelCub/",
          dataType: 'json',
          data: {'cub': cub,
                 'painel': painel},
          success: function (data){
              if (data['success']){
                  return del_cub()
              }
              else if(data['reserve']){
                  return manipuling_modal(data['reserve'], '#content-modal-del', '#modal-del')
              }
              else{
                  // aqui excluir mostrando o modal e deletando filhos antes
                  return manipuling_modal(data['erro'], '#content-modal-del', '#modal-del')
              }
          },
          failure: function(error){
              alert("Erro Inesperado")
          },
    })
}

function manipuling_modal(msg, element_body, modal){
    var content = `<p>${msg}</p>`
    $(element_body).html(content)
    $(modal).modal('show')
}

async function del_cub(){
    var cub =  $('#select-cubs').val()
    var painel = $('#select-paineis').val()
    await $.ajax({
          type: "DELETE",
          url: "DelCub/",
          dataType: 'json',
          data: {'cub_del': cub,
                 'painel_del': painel},
          success: function (data){
              if(data['success']){
                  $('#modal-del').modal('hide')
                  alert(data['success'])
              }
              else{
                  $('#modal-del').modal('hide')
                  alert(data['erro'])
              }
              return print_options_cubs_and_gavs()
          },
          failure: function(error){
              $('#modal-del').modal('hide')
              alert("Erro Inesperado")
          },
    })
}

async function verif_gav_del(){
    var painel = $('#select-paineis').val()
    var cub = $('#select-cubs').val();
    var gav = $('#select-gav').val();
    await $.ajax({
          type: "POST",
          url: "DelGav/",
          dataType: 'json',
          data: {'cub': cub,
                 'painel': painel,
                 'gav': gav},
          success: function (data){
              if (data['carga']){
                  // avisa modal se tiver carga
                  return manipuling_modal(data['carga'], '#content-modal-del-gav', '#modal-del-gav')
              }
              else if(data['reserve']){
                  // modal avisando da reserva
                  return manipuling_modal(data['reserve'], '#content-modal-del-gav', '#modal-del-gav')
              }
              else if (data['success']){
                  // sucesso sem modal so alerta
                  return del_gav()
              }
              else{
                  // ERRO
                  return alert(data['erro'])
              }
          },
          failure: function(error){
              alert("Erro Inesperado")
          },
    })

}

async function what_func(){
    if ($('#select-gav').val() == 'none'){
        return await verif_cub_del()
    }
    else{
        return await verif_gav_del()
    }
}

async function del_gav(){
    var painel = $('#select-paineis').val()
    var cub = $('#select-cubs').val();
    var gav = $('#select-gav').val();
    await $.ajax({
          type: "DELETE",
          url: "DelGav/",
          dataType: 'json',
          data: {'cub': cub,
                 'painel': painel,
                 'gav': gav},
          success: function (data){
              if (data['success']){
                  $('#modal-del-gav').modal('hide')
                  alert(data['success'])
              }
              else{
                  $('#modal-del-gav').modal('hide')
                  alert(data['erro'])
              }
              return print_options_cubs_and_gavs()
          },
          failure: function(error){
              $('#modal-del-gav').modal('hide')
              alert("Erro Inesperado")
          },
    })
}