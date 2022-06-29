function VerifyFieldsFloat(id_element){
    var val_element = document.getElementById(id_element).value
    if(isNaN(Number(val_element))){
        document.getElementById(id_element).className+= ' is-invalid '
    }
    else{
        document.getElementById(id_element).classList.remove('is-invalid')
    }
}

function CleanFormsTbr(){
    document.getElementById('tensao_tbr').value=""
    document.getElementById('fator_agrupamento').value=""
    document.getElementById('corrente_continua').value=""
    RemoveFileExcelDroped()
}
function SendTbrBack(){
    var AllDatas = GetTbrDatas()
    if(typeof AllDatas === "string"){
        return alert(AllDatas)
    }
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: window.location.pathname,
              processData: false,
              contentType: false,
              data: AllDatas,
              success: function (data) {
                  var progressUrl = `/celery-progress/${data["task_id"]}/`
                  CeleryProgressBar.initProgressBar(progressUrl, {
                      progressBarId: 'progress-bar-tbr',
                      progressBarMessageId: 'progress-bar-message-tbr',
                      onSuccess: customSucess,
                      onError: customError,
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

              }
            });

}

function DropFileExcelTbr(){
    var file = document.getElementById('file_tbr').files[0]
    var container_file = `
                    <p class="font-italic text-center w-100 mb-0">Arquivo selecionado</p>
                    <div class="col-8 mx-auto my-2 input-group input-group-sm">
                        <span type="text" class="col form-control bg-white input-group-text">${file.name}</span>
                        <div class="input-group-append">
                            <button class="btn btn-outline-secondary border bg-white" type="button" onclick="RemoveFileExcelDroped()">
                                <i class="fa-solid fa-x text-danger">X</i>
                            </button>
                        </div>
                    </div>`
    $('#files-uploads-tbr').html(container_file)
    $('#content-file-not-droped').hide()
}

function RemoveFileExcelDroped(){
    $('#files-uploads-tbr').html(``)
    $('#content-file-not-droped').show()
    document.getElementById('file_tbr').value=''
}

function GetTbrDatas(){
    var errors = []
    var tensao = document.getElementById('tensao_tbr').value
    var fagrup = document.getElementById('fator_agrupamento').value
    var cc = document.getElementById('corrente_continua').value
    var type_equip = $('#tipo_equip_tbr').val()
    var file_import = document.getElementById('file_tbr').files[0]

    if(tensao.length === 0){
        errors.push('Preencha o campo de tensão!!')
    }
    else {
        if(isNaN(Number(tensao))){
            errors.push('Tensão só aceita números!!')
        }
    }

    if(fagrup.length === 0){
        errors.push('Preencha o campo de Fator de agrupamento!!')
    }
    else{
        if(isNaN(Number(fagrup))){
            errors.push('Fator de agrupamento só aceita números!!')
        }
    }

    if(cc.length === 0){
        errors.push('Preencha o campo de Corrente contínua!!')
    }
    else{
        if(isNaN(Number(cc))){
            errors.push('Corrente continua só aceita números!!')
        }
    }

    if(file_import === undefined){
        errors.push('Para cadastrar uma TBR precisamos do arquivo excel dela!!')
    }

    if(errors.length>0){
        return errors.join(', ')
    }
    else{
        let form_data = new FormData()
        let json_datas = {'cc': cc,
                          'type_eqp': type_equip,
                          'fagrup': fagrup,
                          'tensao': tensao}
        form_data.append('file', file_import)
        form_data.append('json', JSON.stringify(json_datas))
        return form_data
    }
}

function DeleteTbr(id_tbr){
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    $.ajax({
              type: "DELETE",
              headers:{'X-CSRFToken':csrftoken},
              url: "/app/eletrica/a1pro/DeleteTbr/" + id_tbr + "/",
              dataType: 'json',
              data: {},
              success: function (data) {
                  manipuling_modal_a1pro('Deletada!', data['finish'], true)
              }
            });
}