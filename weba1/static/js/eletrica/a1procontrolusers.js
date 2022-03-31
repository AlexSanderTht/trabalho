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
window.onload = $(`#procontrol-os`).val("none")

async function pick_all_persons_a1procontrol(){
    let datas = {}
    await $.ajax({
        type: "GET",
        url: "AllPersonsA1ProControl/",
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

function create_select_hierarchy(data){
    let select = `<option value="none" selected>Selecione a hierarquia</option>`
    for(ids in data){
        select += `<option value="${ids}">${data[ids]}</option>`
    }
    return select
}

async function fill_all_items_a1procontrol(){
    var all_datas = await pick_all_persons_a1procontrol()
    let select = create_select_hierarchy(all_datas['hierarchy'])
    let content_container = ``
    for(id_person in all_datas['persons']){
        content_container += `
            <div class="row border-bottom border-dark">
                <div class="col-lg-2 my-auto text-center">
                    <input type="checkbox" value="" id="checkbox-person-${id_person}" disabled>
                </div>

                <div class="col-lg-7 mt-1 pl-4 align-self-center">
                    ${all_datas['persons'][id_person]}
                </div>

                <div class="col-lg-3 mt-1">
                    <select id="select-person-${id_person}" class="form-control form-control-sm mb-1">
                        ${select}
                    </select>
                </div>
            </div>`
    }
    $('#container-all-persons').html(content_container)
}
