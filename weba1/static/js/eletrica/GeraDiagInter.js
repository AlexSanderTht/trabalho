let formFileSupBand = new FormData();


function GerarDiagramaInterligacao(){
    debugger;
    const area = getCookie('Area');
    const osnum = getCookie('OS');
    const numero_a1 = document.getElementById('numero_a1').value;
    const numero_cliente = document.getElementById('numero_cliente').value;
    const descricao_documento = document.getElementById('descricao_documento').value;
    const descricao_area = document.getElementById('descricao_area').value;
    const diagrama_funcional = document.getElementById('diagrama_funcional').value;
    const revisao_a1 = document.getElementById('revisao_a1').value;
    const revisao_cliente = document.getElementById('revisao_cliente').value;
    let painel_origem = document.getElementById('painels_origem').selectedOptions[0].text;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    dicionario_cabecalho = {'OSA1PRO': osnum,
                            'AREA': area,
                            'NUMERO A1': numero_a1,
                            'NUMERO CLIENTE': numero_cliente,
                            'DESCRICAO DOCUMENTO': descricao_documento,
                            'DESCRICAO AREA': descricao_area,
                            'DIAGRAMA FUNCIONAL': diagrama_funcional,
                            'REVISAO A1': revisao_a1,
                            'REVISAO CLIENTE': revisao_cliente,
                            'PAINEL ORIGEM': painel_origem}
    //let list_files_error = VerifyFilesDiagramaInterligacao()
    //if (list_files_error != 0){
    //    return
    //}
    formFileSupBand.append('dicionario_cabecalho', JSON.stringify(dicionario_cabecalho));

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/GerarDiagramaInterligacao/",
        headers:{'X-CSRFToken':csrf},
        dataType: "json",
        data: formFileSupBand,
        processData: false,
        contentType: false,
        success: function (data) {
            $('#modal_load_celery').modal('show')
            InitProgressGerarTipicos(data['task_id'])
        },
        failure: function () {
                alert('Algo deu errado! verifique e tente novamente.')
        }
    })
}

window.onload = async function() {

    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;

    await $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/GeraDiagInter/ListaNaoConsolidada/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        success: function (data) {
            console.log(data);
            debugger;
        }
    });
}



    function getCookie(name) {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.startsWith(name + '=')) {
                return cookie.substring(name.length + 1);
            }
        }
        return null;
    }


   jQuery(document).ready(function($) {
        debugger;
        let params = ReturnParamsDropFilesInDropzoneInterligacao()
        for(let id_dropzone in params){
            $('#'+id_dropzone).on('dragover', function(event_2) {
              event_2.preventDefault();
              event_2.stopPropagation();
              $(this).addClass('upload-hover-blue');
            })

            $('#'+id_dropzone).on('drop', function(event_2) {
              event_2.preventDefault();
              event_2.stopPropagation();
              $(this).removeClass('upload-hover-blue');
              let file = event_2.originalEvent.dataTransfer;
              // A função abaixo altera o conteudo do campo dropdown
              DropRelatPdms(id_dropzone, params[id_dropzone]['id_input'], params[id_dropzone]['key_form_data'], params[id_dropzone]['xlsx'], file)
            })

            $('#'+id_dropzone).on('dragleave', function(event_2) {
              event_2.preventDefault();
              event_2.stopPropagation();
              $(this).removeClass('upload-hover-blue');
            })
        }
   });



function DeleteFileSupBandGtDocs(btn_del, key_form_data){
    btn_del.parentElement.parentElement.remove()
    formFileSupBand.delete(key_form_data)
}

function VerifyFilesDiagramaInterligacao(){
    let keys_exists_in_form_data = {'FileCapa': 'FileCapa', 'FileIndice': 'FileIndice', 'FileLogoA1': 'FileLogoA1', 'FileLogoCliente': 'FileLogoCliente'}
    let list_files_error = []
    for(let key_form_data in keys_exists_in_form_data){
        if(!Array.from(formFileSupBand.keys()).includes(key_form_data)){
            list_files_error.push(keys_exists_in_form_data[key_form_data])
        }
    }
    return list_files_error
}

/* ----------------------------------------- BOTÃO SALVAR ----------------------------------------- */


/* ----------------------------------------- DROPZONE ATUALIZAÇÃO ----------------------------------------- */


/* ----------------------------------------- PAINEL ACESSÓRIOS ----------------------------------------- */


function ShowScreenPainelDiagInter(){
    debugger;
    window.open('PainelDiagInter/', '_self');
}



