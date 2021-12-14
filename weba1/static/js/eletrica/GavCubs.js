
function handleCubs(){
    var objs_cubs = {}
    var all_cubs = {}
    var num_os = document.getElementById('pro-os').value
    if (num_os == ""){
        return alert("Por Favor selecione uma OS!!")
    }
    $.ajax({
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
              return all_cubs
          },
          failure: function(error){
              alert("erro")
          },
    })
}

function handlePaineis(){
    var objs_paineis = {}
    var all_paineis = {}
    var num_os = document.getElementById('pro-os').value
    if (num_os == ""){
        return alert("Por Favor selecione uma OS!!")
    }
    $.ajax({
          type: "GET",
          url: "Paineis/" + num_os,
          dataType: 'json',
          success: function (data){
              for(i in data){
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
              return all_paineis

          },
          failure: function(error){
              alert("erro")
          },
    })
}

