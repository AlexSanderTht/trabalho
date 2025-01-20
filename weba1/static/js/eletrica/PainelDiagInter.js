let formFileDin = new FormData();


/* ------------------------------------------------ ABA CABEÇALHO --------------------------------------------------- */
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
    const painelSelecionado = document.getElementById('painel-origem-os').value;

    const formData = {
        'NUMERO A1': numeroA1,
        'NUMERO CLIENTE': numeroCliente,
        'DESCRICAO DO DOC': descricaoDocumento,
        'DESCRICAO AREA': descricaoArea,
        'DIAGRAMA FUNCIONAL': diagramaFuncional,
        'REVISAO A1': revisaoA1,
        'REVISAO CLIENTE': revisaoCliente,
        'ID_EQUIP_ELETRIC': painelSelecionado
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
    const painelSelecionado = document.getElementById('painel-origem-os').value;
    console.log("Painel selecionado:", painelSelecionado);
    $.ajax({
        type: "GET",
        data: {'ID_ORIGEM': painelSelecionado},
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
/* ------------------------------------------------ ABA CABEÇALHO --------------------------------------------------- */







/* ------------------------------------------------ ABA ACESSÓRIO --------------------------------------------------- */


function UpdateAndSendDwgAcess(){
        debugger;
        formFileDin.append('OS', JSON.stringify(getCookie('OS')))
        formFileDin.append('Area', JSON.stringify(getCookie('Area')))

        formFileDin.append('X', JSON.stringify(document.getElementById('X').value));
        formFileDin.append('Y', JSON.stringify(document.getElementById('Y').value));


        formFileDin.append('acessorios_nome_padrao',JSON.stringify(document.getElementById('acessorios-nome-padrao').selectedOptions[0].innerHTML));
        formFileDin.append('acessorios_nome_os', JSON.stringify(document.getElementById('acessorios-nome-os').selectedOptions[0].innerHTML));


        const X = document.getElementById('X').value;
        const Y = document.getElementById('Y').value;
        const area = getCookie('Area');
        const osnum = getCookie('OS');
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;

        $.ajax({
                type: "POST",
                url: "/app/eletrica/a1pro/PainelAcessorio/",
                headers:{'X-CSRFToken':csrf},
                dataType: "json",
                data: formFileDin,
                processData: false,
                contentType: false,
                success: function (data) {
                        console.log(data);
                        if(data['STATUS'].length === 0){
                            swalAlert_DOC(false, 'Arquivo .DWG do acessório salvo com sucesso!', 'success', false)
                        }
                        else{
                            swalAlert(false, `${data['STATUS']}`, 'warning', false)
                        }
                }
            })
}
function DeleteAcessorioOs(btn_del, name_os, name_std){
    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    btn_del.parentElement.parentElement.remove()

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/DeleteAcessorioOs/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        data: {'name_os': name_os, 'name_std': name_std},
        success: function (){
            debugger;
            location.reload();
        }
    });
}
/* ------------------------------------------------ ABA ACESSÓRIO --------------------------------------------------- */









/* ------------------------------------------------ ABA EQUIPAMENTO ------------------------------------------------- */
function IndicaSistemaFuncaoOs(id_pk){
    debugger;
    const painelSelecionado = '';
    $.ajax({
        type: "GET",
        data: {'ID_FUNCAO_GERAL': id_pk},
        dataType: "json",
        url: "/app/eletrica/a1pro/PainelEquipamento/",
        /*headers:{'X-CSRFToken': csrf},*/
        success: function(data){
        debugger;
            document.getElementById('code_tipico').value = data["code_tip"];

        }
    })
}
function UpdateAndSendDwgEquip(){

        debugger;
        formFileDin.append('OS', JSON.stringify(getCookie('OS')))
        formFileDin.append('Area', JSON.stringify(getCookie('Area')))
        formFileDin.append('funcao_nome_os_id', JSON.stringify(document.getElementById('funcao-nome-os').value))
        formFileDin.append('funcao_nome_os', JSON.stringify(document.getElementById('funcao-nome-os').selectedOptions[0].innerHTML))
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value

        $.ajax({
            type: "POST",
            url: "/app/eletrica/a1pro/PainelEquipamento/",

            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: formFileDin,
            processData: false,
            contentType: false,
            success: function (data) {
                console.log(data);
                if(data['STATUS'].length === 0){
                    swalAlert_DOC(false, 'Arquivo .DWG do acessório salvo com sucesso!', 'success', false)
                }
                else{
                    swalAlert(false, `${data['STATUS']}`, 'warning', false)
                }
            }
        })
}

function FiltroMotorPainel(){
        debugger;
        formFileDin.append('motor', JSON.stringify(document.getElementById('motor').value))
        formFileDin.append('painel', JSON.stringify(getCookie('Area')))
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value
}

function DeleteEquipOs(btn_del, id_fos, OS){
    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    btn_del.parentElement.parentElement.remove()

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/DeleteEquipOs/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        data: {'id_fos': id_fos, 'OS': OS},
        success: function (){
            debugger;
            location.reload();
        }
    });
}
/* ------------------------------------------------ ABA EQUIPAMENTO ------------------------------------------------- */







/* ------------------------------------------------ ABA SINAIS ------------------------------------------------------ */
function UpdateAndSendDwgSinal(){

        debugger;
        formFileDin.append('OS', JSON.stringify(getCookie('OS')))
        formFileDin.append('sinais_nome_os_id', JSON.stringify(document.getElementById('sinais-nome-os').value))
        formFileDin.append('sinais_nome_os', JSON.stringify(document.getElementById('sinais-nome-os').selectedOptions[0].innerHTML))
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value

        $.ajax({
            type: "POST",
            url: "/app/eletrica/a1pro/PainelSinais/",

            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: formFileDin,
            processData: false,
            contentType: false,
            success: function (data) {
                console.log(data);
                if(data['STATUS'].length === 0){
                    debugger;
                    swalAlert_DOC(false, 'Arquivo .DWG do acessório salvo com sucesso!', 'success', false)
                }
                else{
                    swalAlert(false, `${data['STATUS']}`, 'warning', false)
                }
            }
        })
}
function DeleteSinaisOs(btn_del, id_fos_sig, OS){

    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    btn_del.parentElement.parentElement.remove()

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/DeleteSinaisOs/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        data: {'id_fos_sig': id_fos_sig, 'OS': OS},
        success: function (){
            debugger;
            location.reload();
        }
    });
}
/* ------------------------------------------------ ABA SINAIS ------------------------------------------------------ */







/* ------------------------------------------------ ABA TEMPLATES -------------------------------------------------- */
function DeleteTempleteOs(btn_del, id_template, OS){

    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    btn_del.parentElement.parentElement.remove()

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/DeleteTemplateOs/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        data: {'id_template': id_template, 'OS': OS},
        success: function (){
            debugger;
            location.reload();
        }
    });
}

function UpdateAndSendDwgTemplate(){

        debugger;
        formFileDin.append('OS', JSON.stringify(getCookie('OS')))
        formFileDin.append('template_nome_os_id', JSON.stringify(document.getElementById('template-nome-os').value))
        formFileDin.append('template_nome_os', JSON.stringify(document.getElementById('template-nome-os').selectedOptions[0].innerHTML))
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value

        $.ajax({
            type: "POST",
            url: "/app/eletrica/a1pro/PainelTemplate/",

            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: formFileDin,
            processData: false,
            contentType: false,
            success: function (data) {
                console.log(data);
                if(data['STATUS'].length === 0){
                    debugger;
                    swalAlert_DOC(false, 'Arquivo .DWG do acessório salvo com sucesso!', 'success', false)
                }
                else{
                    swalAlert(false, `${data['STATUS']}`, 'warning', false)
                }
            }
        })
}

function UpdateTemplates(tipo){

        debugger;
        formFileDin.append('OS', JSON.stringify(getCookie('OS')))
        formFileDin.append('TIPO_CAPA', JSON.stringify(tipo))
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value

        $.ajax({
            type: "POST",
            url: "/app/eletrica/a1pro/PainelTemplateGeral/",

            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: formFileDin,
            processData: false,
            contentType: false,
            success: function (data) {
                console.log(data);
                if(data['STATUS'].length === 0){
                    debugger;
                    swalAlert_DOC(false, 'Arquivo .DWG do acessório salvo com sucesso!', 'success', false)
                }
                else{
                    swalAlert(false, `${data['STATUS']}`, 'warning', false)
                }
            }
        })
}
/* ------------------------------------------------ ABA TEMPLATES --------------------------------------------------- */








/* ------------------------------------------------ GERAL ----------------------------------------------------------- */
jQuery(document).ready(function($) {
        debugger;
        let params = ReturnParamsDropFilesInDropzoneInterligacaoPainel()
        /*let params = { 'acessorio_dwg': {'id_input': 'uploaded-file', 'key_form_data': 'FileAcessorio', 'xlsx': false}}*/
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
              debugger;
              DropRelatPdms(id_dropzone, params[id_dropzone]['id_input'], params[id_dropzone]['key_form_data'], params[id_dropzone]['xlsx'], file)
            })

            $('#'+id_dropzone).on('dragleave', function(event_2) {
              event_2.preventDefault();
              event_2.stopPropagation();
              $(this).removeClass('upload-hover-blue');
            })
        }
});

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
            ClearDropsZonesBandEle(container_drop_file)
            formFileDin.append(key_form_data, file)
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

function ClearDropsZonesBandEle(container){
    let dropzone_childrens = container.children
    for(let i = 0; i <dropzone_childrens.length;i++){
        if(dropzone_childrens[i].id === ""){
            dropzone_childrens[i].remove()
        }
    }
}

function ReturnParamsDropFilesInDropzoneInterligacaoPainel(){
    debugger;
    return{
        'acessorio_dwg': {'id_input': 'uploaded-file-1', 'key_form_data': 'FileAcessorio', 'xlsx': false},
        'sistema_tipo_dwg': {'id_input': 'uploaded-file-2', 'key_form_data': 'FileEquip', 'xlsx':false},
        'sinal_dwg': {'id_input': 'uploaded-file-3', 'key_form_data': 'FileSinal', 'xlsx':false},
        'templete_dwg': {'id_input': 'uploaded-file-4', 'key_form_data': 'FileTemplate', 'xlsx':false},
        'capa_dwg': {'id_input': 'uploaded-file-5', 'key_form_data': 'FileCapa', 'xlsx':false},
        'indice_dwg': {'id_input': 'uploaded-file-6', 'key_form_data': 'FileIndice', 'xlsx':false},
        'logoa1_dwg': {'id_input': 'uploaded-file-7', 'key_form_data': 'FileLogoa1', 'xlsx':false}
    }
}

function PreencheImgDwg(pk, tipo){
    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/ViewImgDwgDiagramInter/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        data: {'pk': pk, 'tipo': tipo},
        success: function (data){
            debugger;
            document.getElementById('img_dwg_template').src = `data:image/png;base64,${data['img']}`
        }
    });
}

$(document).on('click', '.dropdown-menu a', function (e) {
    e.preventDefault();

    // Remove a classe 'active' de todas as abas
    $('.nav-link').removeClass('active');
    $('.tab-pane').removeClass('active show');

    // Adiciona a classe 'active' à aba clicada
    var target = $(this).attr('href');
    $(this).addClass('active');
    $(target).addClass('active show');
});
/* ------------------------------------------------ GERAL ----------------------------------------------------------- */















/* ------------------------------------------------ MORTO ----------------------------------------------------------- */
function PresetAcessorios(){
    debugger;
    $('#modal_tipo_material').on('shown.bs.modal', function (){
        $('#modal_tipo_material').trigger('focus')
    })
}
function DeleteFileSupBandGtDocs(btn_del, key_form_data){
    btn_del.parentElement.parentElement.remove()
    formFileDin.delete(key_form_data)
}
function SwitchAlertGt(text, error=false){
    let icon = error?'error':'success'
    swal({
        text: text,
        icon: icon,
        button: 'Fechar'
    })
}
function EnviarDwgAcessorio(){
    // debugger;

    formFileDin.append('OS', JSON.stringify(getCookie('OS')))
    formFileDin.append('Area', JSON.stringify(getCookie('Area')))
    formFileDin.append('X', JSON.stringify(document.getElementById('X').value));
    formFileDin.append('Y', JSON.stringify(document.getElementById('Y').value));
    formFileDin.append('nome', JSON.stringify(document.getElementById('nome-acessorio').value));

    const X = document.getElementById('X').value;
    const Y = document.getElementById('Y').value;
    const area = getCookie('Area');
    const osnum = getCookie('OS');
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].vaFVlue;
    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/PresetAcessorios/",
        headers:{'X-CSRFToken':csrf},
        dataType: "json",
        data: formFileDin,
        processData: false,
        contentType: false,
        success: function (data) {
            SwitchAlertGt("Cadastrado!", false)
            // $('#modal_load_celery').modal('show')
            // InitProgressGerarTipicos(data['task_id'])
        },
        failure: function () {
                alert('Algo deu errado! verifique e tente novamente.')
        }
    })
}
function getCookie(name) {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++){
            var cookie = cookies[i].trim();
            if (cookie.startsWith(name + '=')){
                return cookie.substring(name.length + 1);
            }
        }
        return null;
    }
function AdicionarAcessorioOs(){

    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    const acessorio = document.getElementById('acessorios').value;
    const OS = JSON.stringify(getCookie('OS'))

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/PainelAcessorio/",
        headers:{'X-CSRFToken': csrf},
        /*contentType: "application/json"*/
        dataType: "json",
        data: {'OS': OS, 'acessorio': acessorio},
        success: function(data) {
            location.reload();
        }
    });
}
/* ------------------------------------------------ MORTO ----------------------------------------------------------- */
