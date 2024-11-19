let formFileSupBand = new FormData();

$(document).ready(function() {
    debugger;
    const osnum = getCookie('OS');
    const area = getCookie('Area');
    $.ajax({
        type: "GET",
        data: {'OSA1PRO': osnum, 'AREA': area},
        url: "/app/eletrica/a1pro/PaineisOrigemDiagramaInterligacao/",
        success: function (data){
            debugger;
            document.getElementById('painels_origem').innerHTML = `<option class="px-2 rounded text-truncate">---</option>`;
            for (let i = 0; i < data['PAINEIS ORIGEM'].length; i++) {
                let novoItem = data['PAINEIS ORIGEM'][i];
                let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                document.getElementById('painels_origem').innerHTML += new_option;
            }
            if (data['DIFERENCAS ENCONTRADAS'].length != 0){
                let mensagem = 'Favor consolidar Lista ou corrigir diferenças para cabos indicados abaixo:<br><br>'; // Inicia a mensagem com quebras de linha
                for (let i = 0; i < data['DIFERENCAS ENCONTRADAS'].length; i++){
                    mensagem += '<strong>' + String(i + 1) + '. </strong>' + data['DIFERENCAS ENCONTRADAS'][i] + '<br>'; // Formata cada erro
                }
                BigBoxAlert('Diferenças entre Lista de Cabos Consolidada e Ligações Cadastradas', mensagem, 'warning', false);
            }
            },
        });
});

function BigBoxAlert(titulo, texto, icone_img, btn) {
    swal({
        title: titulo,
        content: {
            element: "div",
            attributes: {
                innerHTML: `<div id="modal-content" style="max-height: 300px; overflow-y: scroll; overflow-x: hidden; scrollbar-width: thin; text-align: left;">${texto}</div>`
            },
        },
        icon: icone_img,
        buttons: btn,
    });

    // Estilizando o modal (opcional para posicionamento)
    $('div.swal-modal').css({
        'width': '40%',         // Aumenta a largura do modal
        'max-height': '80vh',   // Limita a altura máxima do modal
        'overflow': 'hidden',   // Garante que o modal não ultrapasse a tela
        'left': '10%',          // Move o modal 10% para a esquerda
        'transform': 'translateX(-10%)' // Ajusta a posição para que fique centralizado
    });

    // Ajusta o título e outros elementos, se necessário
    $('div.swal-title').addClass('h4');
    $('button.swal-button').addClass('btn btn-primary px-5 rounded-pill');
    $('div.swal-footer').addClass('d-flex justify-content-center');
}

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

    function DropRelatPdms(id_dropzone, id_input_file, key_form_data, xlsx=false, file_event=null){
        debugger;
        let container_drop_file = document.getElementById(id_dropzone)
        let input_file = document.getElementById(id_input_file)
        let file = file_event === null ? input_file.files[0]:file_event.files[0]
        let error_file = false
        let name_file_splited = file.name.split('.')
        let extension = name_file_splited[name_file_splited.length - 1]
        let image
        if(xlsx){
            if(extension !== 'xlsx'){
                error_file = true
            }
            image = "{% static 'XLS.png' %}"
        }
        else{
            if(extension !== 'dwg'){
                error_file = true
            }
            image = "{% static 'DWG.png' %}"
        }
        if(!error_file){
            //ClearDropsZonesBandEle(container_drop_file)
            formFileSupBand.append(key_form_data, file)
            container_drop_file.innerHTML += `<div class="col mx-auto my-1 input-group rounded-pill border input-group-sm bg-white shadow px-1 animate__animated animate__zoomInDown">
                                                <span type="text" title="${file.name}" class="col border-0 input-group-text bg-white text-truncate">${file.name}</span>
                                                <div class="input-group-append">
                                                     <button class="btn btn-outline-danger rounded-pill px-2 my-1 border-0" type="button" onclick="DeleteFileSupBandGtDocs(this, '${key_form_data}')">
                                                        <i class="fas fa-times-circle fa-lg"></i>
                                                        </button>
                                                    </div>
                                                </div>`
        }
        else{
            SwitchAlertGtDoc('Extensão de arquivo inválida!!', true)
        }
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

function ClearDropsZonesBandEle(container){
    let dropzone_childrens = container.children
    for(let i = 0; i <dropzone_childrens.length;i++){
        if(dropzone_childrens[i].id === ""){
            dropzone_childrens[i].remove()
        }
    }
}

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

function SalvarCabecalhoPainel() {
    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    const numeroA1 = document.getElementById('numero_a1').value;
    const numeroCliente = document.getElementById('numero_cliente').value;
    const descricaoDocumento = document.getElementById('descricao_documento').value;
    const descricaoArea = document.getElementById('descricao_area').value;
    const diagramaFuncional = document.getElementById('diagrama_funcional').value;
    const revisaoA1 = document.getElementById('revisao_a1').value;
    const revisaoCliente = document.getElementById('revisao_cliente').value;
    const painelSelecionado = document.getElementById('painels_origem').value;

    const formData = {
        'NUMERO A1': numeroA1,
        'NUMERO CLIENTE': numeroCliente,
        'DESCRICAO DO DOC': descricaoDocumento,
        'DESCRICAO AREA': descricaoArea,
        'DIAGRAMA FUNCIONAL': diagramaFuncional,
        'REVISAO A1': revisaoA1,
        'REVISAO CLIENTE': revisaoCliente,
        'TAG_CCM': painelSelecionado
    };

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/SalvarCabecalhoForca/",
        headers:{'X-CSRFToken': csrf},
        /*contentType: "application/json"*/
        dataType: "json",
        data: JSON.stringify(formData),
        success: function(data){
            swalAlert(false, 'Cabeçalho salvo com sucesso!', 'success', false);
            /*$('#CatalogoCabos').modal('hide'); */
        }
    });
}

function PreencherCamposPainel(){
    debugger;
    const painelSelecionado = document.getElementById('painels_origem').value;
    /*const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;*/
    console.log("Painel selecionado:", painelSelecionado);
    $.ajax({
        type: "GET",
        data: {'TAG_PAINEL_ORIGEM': painelSelecionado},
        dataType: "json",
        url: "/app/eletrica/a1pro/SalvarCabecalhoForca/",
        /*headers:{'X-CSRFToken': csrf},*/
        success: function(data) {
            debugger;
            /*swalAlert(false, 'blabla sucesso!', 'success', false);*/
            if (data[painelSelecionado] !== '---') {
                data = data[painelSelecionado];
                document.getElementById('numero_a1').value = data['numero_a1'];
                document.getElementById('numero_cliente').value = data['numero_cliente'];
                document.getElementById('descricao_documento').value = data['descricao_documento'];
                document.getElementById('descricao_area').value = data['descricao_area'];
                document.getElementById('diagrama_funcional').value =  data['diagrama_funcional'];
                document.getElementById('revisao_a1').value = data['revisao_a1'];
                document.getElementById('revisao_cliente').value = data['revisao_cliente'];
                }
            else {
                document.getElementById('numero_a1').value = '';
                document.getElementById('numero_cliente').value = '';
                document.getElementById('descricao_documento').value = '';
                document.getElementById('descricao_area').value = '';
                document.getElementById('diagrama_funcional').value = '';
                document.getElementById('revisao_a1').value = '';
                document.getElementById('revisao_cliente').value = '';
                }
        }
    })
}

/* ----------------------------------------- DROPZONE ATUALIZAÇÃO ----------------------------------------- */

function ReturnParamsDropFilesInDropzoneInterligacao(){
    return{
        'capa_dwg_1': {'id_input': 'uploaded-file-1', 'key_form_data': 'FileCapa', 'xlsx': false},
        'capa_dwg_2': {'id_input': 'uploaded-file-2', 'key_form_data': 'FileIndice', 'xlsx':false},
        'capa_dwg_3': {'id_input': 'uploaded-file-3', 'key_form_data': 'FileLogoA1', 'xlsx': false},
        'capa_dwg_4': {'id_input': 'uploaded-file-4', 'key_form_data': 'FileLogoCliente', 'xlsx': false}
    }
}

/* ----------------------------------------- PAINEL ACESSÓRIOS ----------------------------------------- */

function ShowScreenPainelAcessorio(){
    debugger;
    /*let os_selected = $('#pro-os').val()*/
     window.open('PainelAcessorio/', '_self')
}




