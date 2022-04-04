async function change_os_a1procontrol(){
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
    var all_datas = await pick_all_persons_a1procontrol()
    var cont = 0
    let select = ''

    let content_container = ``
    for(id_person in all_datas['persons']){
        if (cont === 14){
            document.getElementById('container-all-persons').className+= ' content-persons-a1procontrol '
        }
        select = create_select_hierarchy(all_datas['hierarchy'], all_datas['hierarchys_per_person'], id_person)
        content_container += `
            <div class="row border-bottom border-dark">
                <div class="col-lg-9 mt-1 pl-4 align-self-center">
                    ${all_datas['persons'][id_person]}
                </div>

                <div class="col-lg-3 mt-1">
                    <select id="select-person-${id_person}" name="${id_person}" class="form-control form-control-sm mb-1" onchange="change_hierarchy(this.id)">
                        ${select}
                    </select>
                </div>
            </div>`
        cont = cont +1
    }
    $('#container-all-persons').html(content_container)
}

async function change_hierarchy(id){
    let hierarchy = document.getElementById(id)
    if(hierarchy.value!="none"){
        await $.ajax({
              type: "POST",
              url: "AllPersonsA1ProControl/" + $(`#procontrol-os`).val(),
              dataType: 'json',
              data: {'all_datas': JSON.stringify({'id_hierarchy': hierarchy.value,
                                                        'id_person': hierarchy.name})},
              success: function(data){
                  console.log(data['Sucesso'])
              },
              error: function () {
                  alert('pau na viola')
              }
        });
    }
}