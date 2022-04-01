async function change_os_a1procontrol(){
    let os = $(`#procontrol-os`).val()
    if(os!="none"){
        document.getElementById('procontrol-filter').disabled=false
        $('#container-all-persons').show()
        $('#container-no-persons').hide()
        $('#alter_perm_a1procontrol').show()
        document.getElementById('alter_perm_a1procontrol').textContent = 'Alterar permissões na OS: ' + os
        await fill_all_items_a1procontrol()
    }
    else{
        $('#container-all-persons').hide()
        $('#container-no-persons').show()
        $('#alter_perm_a1procontrol').hide()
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
var hierarchy_persons_per_os

function create_select_hierarchy(datas_hierarchy, hiearchyperson, id_person){
    var id_selected = hiearchyperson[id_person]
    var select = ''
    if (id_selected!=undefined){
        for(ids in datas_hierarchy){
            select = `<option value="none">Selecione a hierarquia</option>`
            if(ids == id_selected){
                select += `<option value="${ids}" selected >${datas_hierarchy[ids]}</option>`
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
    hierarchy_persons_per_os = all_datas['hierarchys_per_person']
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
                <div class="col-lg-2 my-auto text-center">
                    <input type="checkbox" name="checkbox-person" id="checkbox-person-${id_person}" disabled>
                </div>

                <div class="col-lg-7 mt-1 pl-4 align-self-center">
                    ${all_datas['persons'][id_person]}
                </div>

                <div class="col-lg-3 mt-1">
                    <select id="select-person-${id_person}" class="form-control form-control-sm mb-1" onchange="change_hierarchy(${id_person})">
                        ${select}
                    </select>
                </div>
            </div>`
        cont = cont +1
    }
    $('#container-all-persons').html(content_container)
}

function change_hierarchy(id_element){
    var hierarchy_selected = $('#select-person-' + id_element).val()
    if(hierarchy_selected!="none"){
        document.getElementById('checkbox-person-' + id_element).checked=true
    }
    else{
        document.getElementById('checkbox-person-' + id_element).checked=false
    }
}

function pick_datas_hierarchy(){
    var checkbox_selecteds = document.querySelectorAll('input[name=]:checked')
}