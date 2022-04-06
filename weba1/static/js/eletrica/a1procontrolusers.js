async function change_os_a1procontrol(){
    // Função acionada quando muda de os, manipula os containers e pega os dados de requisições
    let os = $(`#procontrol-os`).val()
    if(os!="none"){
        document.getElementById('procontrol-filter').disabled=false
        $('#container-all-persons').show()
        $('#container-no-persons').hide()
        await fill_all_items_a1procontrol()
    }
    else{
        $('#container-all-persons').hide()
        $('#container-no-persons').show()
        document.getElementById('procontrol-filter').disabled=true
    }
}
window.onload = $(`#procontrol-os`).val("none");$('#alter_perm_a1procontrol').hide()

async function pick_all_persons_a1procontrol(){
    // Usada somente para pegar todos os dados da url e retornar eles
    let datas = {}
    await $.ajax({
        type: "GET",
        url: "AllPersonsA1ProControl/" + $(`#procontrol-os`).val(),
        dataType: 'json',
        success: function (data){
            datas = data
      },
      failure: function(error){
          alert("erro")
      },
    })
    return datas
}

function create_select_hierarchy(datas_hierarchy, hiearchyperson, id_person){
    // Cria o select por pessoa e manda selecionado com base a hierarquia dela salva no banco
    var id_selected = hiearchyperson[id_person]
    var select = ''
    if (id_selected!=undefined){
        select = `<option value="none">Selecione a hierarquia</option>`
        for(ids in datas_hierarchy){
            if(ids == id_selected){
                select += `<option value="${ids}" selected>${datas_hierarchy[ids]}</option>`
            }
            else {
                select += `<option value="${ids}">${datas_hierarchy[ids]}</option>`
            }
        }
    }
    else{
        select = `<option value="none" selected>Selecione a hierarquia</option>`
        for(ids in datas_hierarchy){
            select += `<option value="${ids}">${datas_hierarchy[ids]}</option>`
        }
    }
    return select
}

async function fill_all_items_a1procontrol(){
    // Cria o conteudo do container, verifica se tem filtros, se tiver faz o container com o filtro e se não tiver manda os dados de todas as pessoas
    let filter = false
    var all_datas = await pick_all_persons_a1procontrol()
    var cont = 0
    let select = ''
    let content_container = ``
    let form_text_filter = document.getElementById('procontrol-filter').value
    if (form_text_filter.length > 0){
        filter = true
    }
    if (filter == false){
        for(id_person in all_datas['persons']){
            if (cont === 14){
                document.getElementById('container-all-persons').className+= ' content-persons-a1procontrol '
            }
            select = create_select_hierarchy(all_datas['hierarchy'], all_datas['hierarchys_per_person'], id_person)
            content_container += increment_str_container(all_datas['persons'][id_person], id_person, select)
            cont = cont +1
        }
    }
    else{
        for(id_person in all_datas['persons']){
            if (cont === 14){
                document.getElementById('container-all-persons').className+= ' content-persons-a1procontrol '
            }
            if(all_datas['persons'][id_person].toUpperCase().includes(form_text_filter.toUpperCase())){
                select = create_select_hierarchy(all_datas['hierarchy'], all_datas['hierarchys_per_person'], id_person)
                content_container += increment_str_container(all_datas['persons'][id_person], id_person, select)
                cont = cont +1
            }
        }
    }
    $('#container-all-persons').html(content_container)
}

async function change_hierarchy(id){
    // Ao trocar de hierarquia ja manda pro back end e cadastra no banco a nova hierarquia da pessoa
    let hierarchy = document.getElementById(id)
    if(hierarchy.value!="none"){
        await $.ajax({
              type: "POST",
              url: "AllPersonsA1ProControl/" + $(`#procontrol-os`).val(),
              dataType: 'json',
              data: {'all_datas': JSON.stringify({'id_hierarchy': hierarchy.value,
                                                        'id_person': hierarchy.name})},
              success: function(data){
                  manipuling_modal_a1pro('Hierarquia criada na os: '+ $(`#procontrol-os`).val(), data['Sucesso'])
              },
              error: function () {
                  alert('pau na viola')
              }
        });
    }
}

function increment_str_container(name_person, id_person, select){
    // Função usada somente para incrementar a string de criação dos elementos html no container
    let str_container = `
            <div class="row border-bottom border-dark">
                <div class="col-lg-9 mt-1 pl-4 align-self-center">
                    ${name_person}
                </div>

                <div class="col-lg-3 mt-1">
                    <select id="select-person-${id_person}" name="${id_person}" class="form-control form-control-sm mb-1" onchange="change_hierarchy(this.id)">
                        ${select}
                    </select>
                </div>
            </div>`
    return str_container
}