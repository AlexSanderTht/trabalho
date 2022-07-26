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

function FillDatasCarga(id_lig){
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/DatasCargaListCabos/" + id_lig + "/",
        dataType: 'json',
        data: {},
        success: function (data){
            FillFormsDatasCarga(data['DatasCarga'])
        },
        failure: function(error){
        },
    })
}

function FillFormsDatasCarga(datas_carga){
    document.getElementById('PotenciaCargaListCabos').value = datas_carga['pot']
    document.getElementById('TensaoCargaListCabos').value = datas_carga['tensao']
    document.getElementById('FuncaoCargaListCabos').value = datas_carga['func']
    document.getElementById('TpartidaCargaListCabos').value = datas_carga['tipo_partida']
    document.getElementById('DescCargaListCabos').value = datas_carga['desc']
    document.getElementById('StatusLigListaCabos').value = datas_carga['status_lig']
}

function FillDatasCabo(id_cabo){
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/DatasCaboListCabos/" + id_cabo + "/",
        dataType: 'json',
        data: {},
        success: function (data){
            FillFormsDatasCabo(data['DatasCabo'])
        },
        failure: function(error){
        },
    })
}

function FillFormsDatasCabo(datas_cabo){
    document.getElementById('TagCargaListCabos').value = datas_cabo['tag_carga']
    document.getElementById('CubGavCargaListCabos').value = datas_cabo['gav_carga']
    document.getElementById('TagAliListCabos').value = datas_cabo['tag_ali']
    document.getElementById('CubGavAliListCabos').value = datas_cabo['gav_ali']
    document.getElementById('ClassIsolListCabos').value = datas_cabo['class_isol']
    document.getElementById('IsolListCabos').value = datas_cabo['isol']
    document.getElementById('FormacaoListCabos').value = datas_cabo['formacao']
    document.getElementById('SecListCabos').value = datas_cabo['secao']
    document.getElementById('QuantCabosListCabos').value = datas_cabo['quant']
    document.getElementById('RevListCabos').value = datas_cabo['rev']
}

function FillLigsPerTypeEqp(tipo_eqp){
    ClearListaCabos(false)
    edit_modal('modal_load_a1pro', 'Fazendo a pesquisa...', true)
    $('#modal_load_a1pro').modal('show')
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/LigsInListCabos/",
        dataType: 'json',
        data: {'TIPOEQUIP': tipo_eqp},
        success: function (data){
            FillSelectLigsListCabos(data['AllLigs'])
            $('#modal_load_a1pro').modal('hide')
        },
        failure: function(error){
        },
    })

}
function OnClickCargaListCabos(id_lig){
    FillCabosListCabos(id_lig)
    FillDatasCarga(id_lig)
    ClearDatasCaboListaCabos()
}
function FillCabosListCabos(id_lig){
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/CabosInLigListCabos/" + id_lig + "/",
        dataType: 'json',
        data: {},
        success: function (data){
            FillSelectCabosListCabos(data['AllCabosInLig'])
        },
        failure: function(error){
        },
    })
}

function FillSelectCabosListCabos(all_cabos){
    var options_select_cabos = ``
    for(let id_cabo in all_cabos){
        options_select_cabos += `<option value="${id_cabo}" onclick="FillDatasCabo(${id_cabo})">${all_cabos[id_cabo]}</option>`
    }
    $('#ListCabosCabosSearchSelect').html(options_select_cabos)
}

function FillSelectLigsListCabos(list_all_ligs){
    var options_select = ``
    for(let i = 0; i < list_all_ligs.length; i++){
        options_select += `<option value=${list_all_ligs[i]['id']} onclick="OnClickCargaListCabos(${list_all_ligs[i]['id']})"> ${list_all_ligs[i]['lig']}</option>`
    }
    $('#ListCabosCargasSearchSelect').html(options_select)
}

function CreateTagsCabosInOs(){
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/CreateTagsInOs/",
        dataType: 'json',
        data: {},
        success: function (data){
            var progressUrl = `/celery-progress/${data["task_id"]}/`
            CeleryProgressBar.initProgressBar(progressUrl, {
              progressBarId: 'progress-bar-list-cabos',
              progressBarMessageId: 'progress-bar-message-list-cabos',
              onSuccess: customSucess,
              onError: customError,
              onProgress: customProgress,
            })

            function customSucess(progressBarElement, progressBarMessageElement, result){
                progressBarElement.style.backgroundColor = '#76ce60';
                progressBarMessageElement.innerHTML = result
            }

            function customError(progressBarElement, progressBarMessageElement, excMessage){
                progressBarElement.style.backgroundColor = '#dc4f63';
                progressBarMessageElement.innerHTML = "Houve um erro inesperado. Entre em contato com o SEA e informe o número da tarefa: "
                + progressUrl;
            }

            function customProgress(progressBarElement, progressBarMessageElement, progress){
                progressBarElement.style.backgroundColor = '#68a9ef';
                progressBarElement.style.width = progress.percent + "%";
                var description = progress.description || "";
                progressBarMessageElement.innerHTML = description
            }
        },
        failure: function(error){
        },
    })
}

function ClearDatasCargaListaCabos(){
    document.getElementById('PotenciaCargaListCabos').value = ''
    document.getElementById('TensaoCargaListCabos').value = ''
    document.getElementById('FuncaoCargaListCabos').value = ''
    document.getElementById('TpartidaCargaListCabos').value = ''
    document.getElementById('DescCargaListCabos').value = ''
    document.getElementById('StatusLigListaCabos').value = ''
}

function ClearDatasCaboListaCabos(){
    document.getElementById('TagCargaListCabos').value = ''
    document.getElementById('CubGavCargaListCabos').value = ''
    document.getElementById('TagAliListCabos').value = ''
    document.getElementById('CubGavAliListCabos').value = ''
    document.getElementById('ClassIsolListCabos').value = ''
    document.getElementById('IsolListCabos').value = ''
    document.getElementById('FormacaoListCabos').value = ''
    document.getElementById('SecListCabos').value = ''
    document.getElementById('QuantCabosListCabos').value = ''
    document.getElementById('RevListCabos').value = ''
}

function ClearListaCabos(all){
    if (all){
        $('#ListCabosCargasSearchSelect').html(``)
        $('#ListCabosCabosSearchSelect').html(``)
    }
    ClearDatasCargaListaCabos()
    ClearDatasCaboListaCabos()
}


