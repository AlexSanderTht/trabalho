window.onload = ChangeCheckBoxTypeDistancia('not-value')

function ChangeCheckBoxTypeDistancia(value){
    var AllCheckBox = document.querySelectorAll('[name="OptionsDistListCabos"]')
    for (let i = 0; i < AllCheckBox.length; i++){
        if(AllCheckBox[i].value === value){
            AllCheckBox[i].checked = true
            $('#ContentDist-'+value).show()
        }
        else{
            AllCheckBox[i].checked = false
            $('#ContentDist-'+AllCheckBox[i].value).hide()
        }
    }
}

function FillCargasPerTypeEqp(tipo_eqp){
    edit_modal('modal_load_a1pro', 'Fazendo a pesquisa...', true)
    $('#modal_load_a1pro').modal('show')
    var os = document.getElementById('list_cabos_os').title
    var area = document.getElementById('list_cabos_area').title
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/RetornaEquipOs/",
        dataType: 'json',
        data: {'OSA1PRO': os, 'AREAA1PRO': area, 'TIPOEQUIP': tipo_eqp},
        success: function (data){
            FillSelectCargaListCabos(data['Equips'])
            $('#modal_load_a1pro').modal('hide')
        },
        failure: function(error){
        },
    })

}

function FillSelectCargaListCabos(list_all_eqps){
    var options_select = ``
    for(let i = 0; i < list_all_eqps.length; i++){
        options_select += `<option value=${list_all_eqps[i]['id']}> ${list_all_eqps[i]['tag']}</option>`
    }
    $('#ListCabosCargasSearchSelect').html(options_select)
}

function CreateTagsCabosInOs(){
    edit_modal('modal_load_a1pro', 'Gerando as Tags...', true)
    $('#modal_load_a1pro').modal('show')
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/CreateTagsInOs/",
        dataType: 'json',
        data: {},
        success: function (data){
            $('#modal_load_a1pro').modal('hide')
            alert(data['return'])
        },
        failure: function(error){
        },
    })
}

