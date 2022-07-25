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

}

function FillLigsPerTypeEqp(tipo_eqp){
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

function FillSelectLigsListCabos(list_all_ligs){
    var options_select = ``
    for(let i = 0; i < list_all_ligs.length; i++){
        options_select += `<option value=${list_all_ligs[i]['id']}> ${list_all_ligs[i]['lig']}</option>`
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

