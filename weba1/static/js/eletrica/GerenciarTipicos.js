
const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value

function SwitchAlertGt(text, error=false){
    let icon = error?'error':'success'
    swal({
        text: text,
        icon: icon,
        button: 'Fechar'
    })

}


function ClearDropzonesInsert(id_dropzone){
    let items_dropzone = document.getElementById(id_dropzone).children
    for (let i = 0; i <items_dropzone.length;i++){
        if(!Array.from(items_dropzone[i].classList).includes('dwgs_insert')){
            items_dropzone[i].remove()
        }
    }
}

function ParametrosEventDropzones(){
    return [{key_id_dropzone: 'cardzone_block_header', key_id_file: 'arquivo_dwg_header', key_formdata: 'block_header'},
    {key_id_dropzone: 'cardzone_block_celula', key_id_file: 'arquivo_dwg_celula', key_formdata: 'block_celula'},
    {key_id_dropzone: 'cardzone_block_tag', key_id_file: 'arquivo_dwg_tag', key_formdata: 'block_tag'}]
}

function DeleteFileDwg(button_del, input_file){
    button_del.parentElement.parentElement.parentElement.remove()
    document.getElementById(input_file).value = ''
}

function SendFileBlock(formData, key){
    formData.append('key', key)
    $.ajax({
        url: "/app/eletrica/GerenciarTipicos/", // Caminho do Ajax
        type: "POST", // http method
        headers:{'X-CSRFToken':csrftoken},
        dataType: "json",
        data: formData, // Envia form pela solicitação do POST
        processData: false,
        contentType: false,
        success: function (data) {
            $('#modal_load_celery').modal('show')
            InitProgressGerenciarTipicos(data['task_id'])

        },
        failure: function () {
            alert('Algo deu errado! verifique e tente novamente.')
        }
    })
}

function SendTamanhosBlocksInsert(id_block_insert, bloco_for_ids){
    let largura = document.getElementById('gt_insert_' + bloco_for_ids + '_larg').value !== ''?document.getElementById('gt_insert_' + bloco_for_ids + '_larg').value:null
    let altura = document.getElementById('gt_insert_' + bloco_for_ids + '_alt').value !== ''?document.getElementById('gt_insert_' + bloco_for_ids + '_alt').value:null
    $.ajax({
        type: "POST",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/SaveMedidasBlocksInsert/",
        dataType: 'json',
        data: {'datas_front': JSON.stringify({
                'alt': altura,
                'larg': largura,
                'id_block': id_block_insert
            })},
        success: function (data) {
            SwitchAlertGt(data['return'])
        },
        failure: function (error) {
        },
    });
}

function ShowDwgInScreen(id_block){
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/ShowDwgInScreen/" + id_block + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            document.getElementById('img_dwg').src = `data:image/png;base64,${data['dwg']}`
        },
        failure: function (error) {
        },
    });
}

function DeleteBlock(id_block){
    $.ajax({
        type: "DELETE",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/ShowDwgInScreen/" + id_block + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            swal({
                text: data['return'],
                icon: "success",
                button: 'Fechar'
            })
            $('div.swal-modal').addClass('bordas')
            $('button.swal-button').addClass('btn btn-primary px-5 rounded-pill')
            $('button.swal-button').click(function() {
              window.location.reload()
            });
            $('div.swal-text').addClass('text-center')
            $('div.swal-footer').addClass('d-flex justify-content-center')
        },
        failure: function (error) {
        },
    });
}

function HideModalLoadCelery(){
    $('#modal_load_celery').modal('hide')
}

function InitProgressGerenciarTipicos(task_id){
    var progressUrl = `/celery-progress/${task_id}/`
    CeleryProgressBar.initProgressBar(progressUrl, {
          onSuccess: customSucess,
          onError: customError,
          onProgress: customProgress,
        })

        function customSucess(progressBarElement, progressBarMessageElement, result){
            progressBarElement.style.backgroundColor = '#76ce60';
            setTimeout(HideModalLoadCelery, 8000)
            SwitchAlertGt(result)
            document.querySelectorAll('.swal-button.swal-button--confirm')[0].onclick = FecharModalReturnDeleteTemplate
        }

        function customError(progressBarElement, progressBarMessageElement, excMessage){
            progressBarElement.style.backgroundColor = '#dc4f63';
            progressBarMessageElement.innerHTML = "Houve um erro inesperado. Entre em contato com o SEA e informe o número da tarefa: "
            + progressUrl;
            setTimeout(HideModalLoadCelery, 8000)
        }

        function customProgress(progressBarElement, progressBarMessageElement, progress){
            progressBarElement.style.backgroundColor = '#68a9ef';
            progressBarElement.style.width = progress.percent + "%";
            var description = progress.description || "";
            progressBarMessageElement.innerHTML = description
        }
}


function NavMenuTipicos(id_show){
    let all_ids = ['content_insert_blocks', 'content_templates', 'template_tipicos_band_eletro', 'content_talas', 'content_chumbs']
    if(id_show === 'content_templates'){
        document.getElementById('div_all_templates').hidden = false
    }else{
        document.getElementById('div_all_templates').hidden = true
    }
    for (let i = 0; i <all_ids.length;i++){
        document.getElementById(all_ids[i]).hidden = all_ids[i] === id_show?false:true
    }
}


async function CreateNovoItemTemplate(){
    let item = document.getElementById('templates_number_new_item').value
    if(item.length > 0){
        if(!VerifyCardItemExists(item)){
            let options_select = await CreateStrHtmlOptionsSelectGrupos()
            let html_card = `
                        <div id="card_item_${item}" class="col-5 bg-secondary radius_10 h-100 d-flex align-items-center mb-2 mx-1 animate__animated animate__zoomInDown">
                            <div class="col-2">
                                <b>${item}</b>
                                <input hidden id="card_item_id_${item}" value="${item}">
                            </div>

                            <div class="col-10 mb-2">
                                <div class="col-12">
                                    <button onclick="DeleteCardItemTemplatesGt(${item})" title="Remove Card" class="btn btn-outline-danger rounded-pill px-2 border-0 position-absolute" type="button" style="right:-26px;top:0px;"><i class="fas fa-times-circle fa-xl"></i></button>
                                    <br>
                                    <label class="text-right w-100">Grupos:</label>
                                    <select class="form-control form-control-sm" id="grupos_band_eletr_${item}" onclick="CreateStrHtmlOptionsSelectMateriaisGrupos(${item}, this.selectedOptions[0].value)">
                                        ${options_select}
                                    </select>
                                    <label class="text-right w-100">Materiais:</label>
                                    <select class="form-control form-control-sm" id="materiais_grupos_band_eletr_${item}" >
                                        <option value="0">---</option>
                                    </select>
                                </div>

                                <div class="col-12" >
                                    <label class="text-right w-100">Quantidade:</label>
                                    <input class="form-control form-control-sm" type="number" id="materiais_grupos_band_eletr_quant_${item}">
                                </div>
                            </div>
                        </div>`
            document.getElementById('templates_content_cards').insertAdjacentHTML('beforeend', html_card);
        }else {
            SwitchAlertGt("Já existe um item com esse número", true)
        }
    }

}

function VerifyCardItemExists(item){
    let all_items = document.getElementById(`card_item_${item}`)
    if (all_items === null)
        return false
    else
        return true
}

async function RequestAllGrupos(){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllSusGerenciarTipicosGrupos/",
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['all_sus']
        },
        failure: function (error) {
        },
    });
    return datas_return
}

async function RequestMaterialFromGrupos(id_grupo){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: `MaterialFromTipicosGrupos/${id_grupo}/`,
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['all_sus']
        },
        failure: function (error) {
        },
    });
    return datas_return
}

async function CreateStrHtmlOptionsSelectGrupos(){
    let list_sus = await RequestAllGrupos() //retorna tupla onde a posição 0 é o id e a posição 1 é o nome
    let str_options = `<option value="0">---</option>`
    for (let i = 0; i <list_sus.length;i++){
        str_options += `<option value="${list_sus[i][0]}">${list_sus[i][1]}</option>`
    }
    return str_options
}

async function CreateStrHtmlOptionsSelectMateriaisGrupos(num_item, id_grupo){
    let select_material = document.getElementById(`materiais_grupos_band_eletr_${num_item}`)
    let str_options = `<option value="0">---</option>`
    if(id_grupo === '0' || id_grupo === 0){

        select_material.innerHTML = str_options
        return false
    }
    let list_sus = await RequestMaterialFromGrupos(id_grupo) //retorna tupla onde a posição 0 é o id e a posição 1 é o nome
    for (let i = 0; i <list_sus.length;i++){
        str_options += `<option value="${list_sus[i][0]}">${list_sus[i][1]}</option>`
    }
    select_material.innerHTML = str_options
    return true
}

function DeleteCardItemTemplatesGt(item){
    document.getElementById(`card_item_${item}`).remove()
}

function DeleteFileTemplate(btn_del){
    btn_del.parentElement.parentElement.parentElement.remove()
    FilesTemplate.delete('FileTemplate')
    document.getElementById('arquivo_dwg_templates').value = ''
}


function ClassIsInvalidGt(item){
    let class_list = Array.from(item.classList)
    if(!class_list.includes('is-invalid')){
        item.classList.add('is-invalid')
    }
}

// --------------------- Função Remove validação ---------------------//
function RemoveClassIsInvalidGt(item){
    let class_list = Array.from(item.classList)
    if(class_list.includes('is-invalid')){
        item.classList.remove('is-invalid')
    }
}

function VerifyCodeCardOk(input){
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/a1pro/ControleTipicos/VerifyMaterialCodeArea/",
        dataType: 'json',
        data: {'datas_front':JSON.stringify({'code': input.value})},
        success: function (data) {
            let ok = data['ok']
            let title = '0'
            if(ok){
                RemoveClassIsInvalidGt(input)
                title = '1'
            }
            else{
                ClassIsInvalidGt(input)
            }
            input.title = title
        },
        failure: function (error) {
        },
    });
}

function SendFileDwgTemplate(){

    let lst_files_dwg = []
    let items_dropzone_dwg = document.getElementById('cardzone_files_template').children

    for (let i = 0; i <items_dropzone_dwg.length;i++){
        if(items_dropzone_dwg[i].id === ''){
            lst_files_dwg.push(items_dropzone_dwg[i].title)
        }
    }
    let datas_file = GetDatasFileDwgTemplates()
    if(typeof datas_file === "string"){
        return SwitchAlertGt(datas_file, true)
    }
    FilesTemplate.append('datas_file', JSON.stringify(datas_file))
    FilesTemplate.append('list_dwgs', JSON.stringify(lst_files_dwg))
    if(FilesTemplate.get('FileTemplate')!==null){
        $.ajax({
            url: "/app/eletrica/GerenciarTipicos/Templates/", // Caminho do Ajax
            type: "POST", // http method
            headers:{'X-CSRFToken':csrftoken},
            dataType: "json",
            data: FilesTemplate, // Envia form pela solicitação do POST
            processData: false,
            contentType: false,
            success: function (data) {
                $('#modal_load_celery').modal('show')
                localStorage.setItem("screen_load", "content_templates")
                InitProgressGerenciarTipicos(data['task_id'])
            },
            failure: function () {
                alert('Algo deu errado! verifique e tente novamente.')
            }
        })
    }
    else{
        SwitchAlertGt('Envie um arquivo para Inserir ou Atualizar um template!!', true)
    }

}


function GetArrayAllCardsTemplates(){
    let list_of_itens = []
    let list_of_cards =  document.querySelectorAll("[id^='card_item_id_']")
    for(let i =0; i < list_of_cards.length; i++){
        list_of_itens.push(list_of_cards[i].value)
    }
    let obj_itens = {}
    let id_grupo = 0
    let id_materiais = 0
    let quantidade = 0
    let num_item = 0
    for(let j =0; j < list_of_itens.length; j++){
        num_item = list_of_itens[j]

        id_grupo = document.getElementById(`grupos_band_eletr_${list_of_itens[j]}`).selectedOptions[0].value
        id_materiais = document.getElementById(`materiais_grupos_band_eletr_${list_of_itens[j]}`).selectedOptions[0].value
        quantidade = document.getElementById(`materiais_grupos_band_eletr_quant_${list_of_itens[j]}`).value

        obj_itens[num_item] = {'id_grupo': id_grupo, 'id_materiais': id_materiais, 'quantidade': quantidade}
    }
    return obj_itens
}


function GetDatasFileDwgTemplates(){
    let items = GetArrayAllCardsTemplates()
    let dict_erros = {}
    let template_selected = document.getElementById('template_exists_selected').value !== ''?document.getElementById('template_exists_selected').value:null
    if(items !== null){
        let x_footer = document.getElementById('templates_x_footer').value
        let y_footer = document.getElementById('templates_y_footer').value
        let x_table = document.getElementById('templates_x_table').value
        let y_table = document.getElementById('templates_y_table').value
        let x_logo = document.getElementById('templates_x_logo').value
        let y_logo = document.getElementById('templates_y_logo').value
        let vista_em_planta = document.getElementById('tamplates_vista_em_planta').checked
        let fixacao_em_perfil = document.getElementById('tamplates_radio_perfil').checked
        let list_errors = []

        for (let key in items){

            if(items[key]['id_grupo'] === '0'){
                list_errors.push(`Erro no item ${key} -> Grupo não selecionado\n`)
            }
            if(items[key]['id_materiais'] === '0'){
                list_errors.push(`Erro no item ${key} -> Material não selecionado\n`)
            }
        }

        if(list_errors.length > 0){
            let  str_erros = 'Items inválidos:\n'
            for(let i=0;i < list_errors.length; i++){
                str_erros += list_errors[i]
            }
            return str_erros
        }
        else{
            return {
                'items': items,
                'template_selected': template_selected,
                'x_footer': x_footer,
                'y_footer': y_footer,
                'x_table': x_table,
                'y_table': y_table,
                'x_logo': x_logo,
                'y_logo': y_logo,
                'vista_em_planta': vista_em_planta,
                'fixacao_em_perfil': fixacao_em_perfil,
            }
        }
    }
    else{
        return 'Envie algum arquivo para que possamos salvar!!'
    }

}

async function ClickTemplatesSaveGt(id_template){
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/TemplateDwgImage/" + id_template + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            document.getElementById('img_dwg_template').src = `data:image/png;base64,${data['dwg']}`
        },
        failure: function (error) {
        },
    });
    await FillFileTemplateExistsInDropzone(id_template)
}

function DeleteTemplateSaveGt(id_template){
    $.ajax({
        type: "DELETE",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/TemplateDwgImage/" + id_template + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            SwitchAlertGt(data['return'])
            localStorage.setItem("screen_load", "content_templates")
            document.querySelectorAll('.swal-button.swal-button--confirm')[0].onclick = FecharModalReturnDeleteTemplate
        },
        failure: function (error) {
        },
    });
}

function FecharModalReturnDeleteTemplate(){
    window.location.reload()
}

async function GetDatasTemplateExistsGt(id_template){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/DatasTemplateSelectedGt/" + id_template + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['items']
        },
        failure: function (error) {
        },
    });
    return datas_return
}

async function CreateItemsHtmlInTemplateFileExists(dict_item){
    let num_item = dict_item['num_item']
    let quant = dict_item['quantidade']
    //let options_select = await CreateSelectCardExistTemplates(dict_item['SUS'])
    let options_select = await CreateStrHtmlOptionsSelectGrupos()

    let card_html = `<div id="card_item_${num_item}" class="col-5 bg-secondary radius_10 h-100 d-flex align-items-center mb-2 mx-1 animate__animated animate__zoomInDown">
                            <div class="col-2">
                                <b>${num_item}</b>
                                <input hidden id="card_item_id_${num_item}" value="${num_item}">
                            </div>

                            <div class="col-10 mb-2">
                                <div class="col-12">
                                    <button onclick="DeleteCardItemTemplatesGt(${num_item})" title="Remove Card" class="btn btn-outline-danger rounded-pill px-2 border-0 position-absolute" type="button" style="right:-26px;top:0px;"><i class="fas fa-times-circle fa-xl"></i></button>
                                    <br>
                                    <label class="text-right w-100">Grupos:</label>
                                    <select class="form-control form-control-sm" id="grupos_band_eletr_${num_item}" onclick="CreateStrHtmlOptionsSelectMateriaisGrupos(${num_item}, this.selectedOptions[0].value)">
                                        ${options_select}
                                    </select>
                                    <label class="text-right w-100">Materiais:</label>
                                    <select class="form-control form-control-sm" id="materiais_grupos_band_eletr_${num_item}" >
                                        <option value="0">---</option>
                                    </select>
                                </div>

                                <div class="col-12" >
                                    <label class="text-right w-100">Quantidade:</label>
                                    <input class="form-control form-control-sm" type="number" id="materiais_grupos_band_eletr_quant_${num_item}" value="${quant}">
                                </div>
                            </div>
                        </div>`

    return card_html
}

function ClearDropZoneTemplate(clear_id=false){
    if(clear_id){
        document.getElementById('template_exists_selected').value = ''
        document.getElementById('img_dwg_template').src = ''
        document.getElementById('templates_content_cards').innerHTML = ''
    }
    FilesTemplate.delete('FileTemplate')
    document.getElementById('templates_content_cards').innerHTML = ''
}

var FilesTalasChumbs = new FormData()
function DropArquivosTalasChumbs(talas_chumbs, dwg_image, file_drop=null){
    let ids_elements = talas_chumbs === 'TALAS'? {'input': 'arquivo_dwg_tala', 'forms_file': 'forms_files_talas', 'key_form_data': 'FilesTala', 'content_files': 'content_files_talas', 'value_data_name_file': 'name_file_tala'}: {'input': 'arquivo_dwg_chumbs', 'forms_file': 'forms_files_chumbs', 'key_form_data': 'FilesChumbs', 'content_files': 'content_files_chumbs', 'value_data_name_file': 'name_file_chumbs'}
    let form_file = document.getElementById(ids_elements['forms_file']);
    let input_file = document.getElementById(ids_elements['input']);
    let element_content_files = document.getElementById(ids_elements['content_files'])
    let content_element_content = ``
    let files = file_drop === null ? input_file.files : file_drop.files
    let id_selected = GetIdSelectedTalasChumbs(talas_chumbs)
    let error_file;
    let name_file_splited;
    let extension ;
    let list_files_error = []

    for (let i = 0; i <files.length;i++){
        let file = files[i]
        error_file = false
        name_file_splited = file.name.split('.')
        extension = name_file_splited[name_file_splited.length - 1]
        extension = extension.toUpperCase()
        if(extension !== 'DWG'){
            error_file = true
        }
        if(id_selected === null){

        }
        if(!error_file) {
            let str_file_html = `
                                <div class="col-xs-12 col-sm-12 col-md-12 col-lg-12 mx-auto input-group rounded-pill border input-group-sm bg-white shadow px-1 animate__animated animate__zoomInDown hover_dwgs_gerenciar_tipicos mb-2">
                                    <div class="input-group-prepend my-auto px-1">
                                        <img class="imgdwg" src="${dwg_image}">
                                    </div>
                                    <span type="text" title="${file.name}" class="col border-0 input-group-text bg-white text-truncate" data-name-file="${ids_elements['value_data_name_file']}">${file.name}</span>
                                    <div class="input-group-append">
                                        <button class="btn btn-outline-danger rounded-pill px-2 my-1 mb-2 border-0" type="button">
                                            <i class="fas fa-times-circle fa-lg" onclick="DeleteFileInLstFilesTalasChumbs(this)"></i>
                                        </button>
                                    </div>
                                </div>`
            if(id_selected === null){
                content_element_content += str_file_html
                FilesTalasChumbs.append(ids_elements['key_form_data'], file)
                form_file.hidden = false
            }
            else{
                if(i === files.length - 1){
                    content_element_content += str_file_html
                    FilesTalasChumbs.append(ids_elements['key_form_data'], file)
                }
            }

        }
        else{
            if(id_selected === null){
                list_files_error.push(file.name)
            }
            else{
                if(i === files.length - 1){
                    list_files_error.push(file.name)
                }
            }

        }
    }
    if(list_files_error.length > 0){
        return SwitchAlertCT('Arquivo(s) inválido(s): ' + list_files_error.join(', '), true)
    }
    else{
        element_content_files.innerHTML = content_element_content
    }
}

function DeleteFileInLstFilesTalasChumbs(btn_del){
    btn_del.parentElement.parentElement.parentElement.remove()
}



function SendFilesDwgTalasChumbs(talas_chumbs){
    let datas_talas = GetAndVerifDatasFilesTalasChumbs(talas_chumbs)
    if(typeof datas_talas === "string"){
        return SwitchAlertGt(datas_talas, true)
    }
    FilesTalasChumbs.delete('datas_forms')
    FilesTalasChumbs.append('datas_forms', JSON.stringify(datas_talas))
    $.ajax({
        url: "/app/eletrica/GerenciarTipicos/TalasChumbs/", // Caminho do Ajax
        type: "POST", // http method
        headers:{'X-CSRFToken':csrftoken},
        dataType: "json",
        data: FilesTalasChumbs, // Envia form pela solicitação do POST
        processData: false,
        contentType: false,
        success: function (data) {
            $('#modal_load_celery').modal('show')
            localStorage.setItem("screen_load", ReturnIdContainerTalasChumbs(talas_chumbs))
            InitProgressGerenciarTipicos(data['task_id'])
        },
        failure: function () {
            alert('Algo deu errado! verifique e tente novamente.')
        }
    })

}

function ReturnKeyInFormData(talas_chumbs){
    return talas_chumbs === 'TALAS'? 'FilesTala' : 'FilesChumbs'
}

function GetAndVerifDatasFilesTalasChumbs(talas_chumbs){
    let key_in_form_data = ReturnKeyInFormData(talas_chumbs)
    let word_patterns_in_ids = talas_chumbs === 'TALAS'? 'tala' : 'chumbs'
    let value_data_name_file = talas_chumbs === 'TALAS'? 'name_file_tala' : 'name_file_chumbs'
    let x_rodape = document.getElementById(word_patterns_in_ids + '_x_footer').value === '' ? 0 : document.getElementById(word_patterns_in_ids + '_x_footer').value
    let y_rodape = document.getElementById(word_patterns_in_ids + '_y_footer').value === '' ? 0 : document.getElementById(word_patterns_in_ids + '_y_footer').value
    let x_table = document.getElementById(word_patterns_in_ids + '_x_table').value === '' ? 0 : document.getElementById(word_patterns_in_ids + '_x_table').value
    let y_table = document.getElementById(word_patterns_in_ids + '_y_table').value === '' ? 0 : document.getElementById(word_patterns_in_ids + '_y_table').value
    let x_logo = document.getElementById(word_patterns_in_ids + '_x_logo').value === '' ? 0 : document.getElementById(word_patterns_in_ids + '_x_logo').value
    let y_logo = document.getElementById(word_patterns_in_ids + '_y_logo').value === '' ? 0 : document.getElementById(word_patterns_in_ids + '_y_logo').value
    let names_files = ReturnListNameFilesInDropZone(value_data_name_file)
    let id_file_selected = GetIdSelectedTalasChumbs(talas_chumbs)
    var errors = []
    if(FilesTalasChumbs.get(key_in_form_data) === null){
        errors.push('Arquivo DWG')
    }
    else{
        if(names_files.length === 0){
            errors.push('Arquivo DWG')
        }
    }
    if(errors.length === 0){
        return {
            'names_files': names_files,
            'x_rodape': x_rodape,
            'y_rodape': y_rodape,
            'x_table': x_table,
            'y_table': y_table,
            'x_logo': x_logo,
            'y_logo': y_logo,
            'key_form_data': key_in_form_data,
            'tala_chumbs': talas_chumbs,
            'id_file_selected': id_file_selected
        }
    }
    else{
        return 'Tem algo de errado com: ' + errors.join(', ')
    }

}

function ClickTalasChumbsExists(id_talas_chumbs, img_jinja){
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/TalasChumbs/" + id_talas_chumbs + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            ClearDropzoneTalasChumbs(data['tipo'])
            ShowImgDwgInTalasChumbs(data['img'], data['tipo'])
            FillDatasFileTalasChumbsInDropzone(data['medidas'], data['name_file'], data['tipo'], img_jinja, id_talas_chumbs)
        },
        failure: function (error) {
        },
    });
}

function MarkIdSelectedTalasChumbs(talas_chumbs, id){
    let id_input = talas_chumbs === 'TALAS' ? 'tala_exists_selected' : 'chumbs_exists_selected'
    document.getElementById(id_input).value = id
}

function GetIdSelectedTalasChumbs(talas_chumbs){
    let id_input = talas_chumbs === 'TALAS' ? 'tala_exists_selected' : 'chumbs_exists_selected'
    return document.getElementById(id_input).value === '' ? null : document.getElementById(id_input).value
}
function ReturnListNameFilesInDropZone(value_data_name_file){
    let elements_names_files = document.querySelectorAll("[data-name-file="+value_data_name_file+"]")
    let names_files = []
    for (let i = 0; i <elements_names_files.length;i++){
        names_files.push(elements_names_files[i].innerText)
    }
    return names_files
}

function ShowImgDwgInTalasChumbs(img_base_64, talas_chumbs){
    let id_element_img = talas_chumbs === 'TALAS' ? 'img_dwg_tala' : 'img_dwg_chumbs'
    document.getElementById(id_element_img).src = `data:image/png;base64,${img_base_64}`
}

function FillDatasFileTalasChumbsInDropzone(medidas, name_file, talas_chumbs, img_jinja, id_selected){
    MarkIdSelectedTalasChumbs(talas_chumbs, id_selected)
    let dict_aux = talas_chumbs === 'TALAS' ? {'pattern_in_id': 'tala', 'value_data_name_file': 'name_file_tala', 'id_element_files': 'content_files_talas', 'form_files': 'forms_files_talas'} : {'pattern_in_id': 'chumbs', 'value_data_name_file': 'name_file_chumbs', 'id_element_files': 'content_files_chumbs', 'form_files': 'forms_files_chumbs'}
    let inner_html_file = `
                        <div class="col-xs-12 col-sm-12 col-md-12 col-lg-12 mx-auto input-group rounded-pill border input-group-sm bg-white shadow px-1 animate__animated animate__zoomInDown hover_dwgs_gerenciar_tipicos mb-2">
                            <div class="input-group-prepend my-auto px-1">
                                <img class="imgdwg" src="${img_jinja}">
                            </div>
                            <span type="text" title="${name_file}" class="col border-0 input-group-text bg-white text-truncate" data-name-file="${dict_aux['value_data_name_file']}">${name_file}</span>
                            <div class="input-group-append">
                                <button class="btn btn-outline-danger rounded-pill px-2 my-1 mb-2 border-0" type="button">
                                    <i class="fas fa-times-circle fa-lg" onclick=""></i>
                                </button>
                            </div>
                        </div>`
    document.getElementById(dict_aux['pattern_in_id'] + '_x_footer').value = medidas['x_footer']
    document.getElementById(dict_aux['pattern_in_id'] + '_y_footer').value = medidas['y_footer']
    document.getElementById(dict_aux['pattern_in_id'] + '_x_table').value = medidas['x_table']
    document.getElementById(dict_aux['pattern_in_id'] + '_y_table').value = medidas['y_table']
    document.getElementById(dict_aux['pattern_in_id'] + '_x_logo').value = medidas['x_logo']
    document.getElementById(dict_aux['pattern_in_id'] + '_y_logo').value = medidas['y_logo']
    document.getElementById(dict_aux['form_files']).hidden = false
    // document.getElementById(dict_aux['id_element_files']).innerHTML = inner_html_file
}

function ClearDropzoneTalasChumbs(talas_chumbs){
    let dict_aux = talas_chumbs === 'TALAS' ? {'pattern_in_id': 'tala', 'form_files': 'forms_files_talas', 'id_element_files': 'content_files_talas', 'id_element_img': 'img_dwg_tala'} : {'pattern_in_id': 'chumbs', 'form_files': 'forms_files_chumbs', 'id_element_files': 'content_files_chumbs', 'id_element_img': 'img_dwg_chumbs'}
    let key_form_data = ReturnKeyInFormData(talas_chumbs)
    document.getElementById(dict_aux['id_element_img']).src = ''
    FilesTalasChumbs.delete(key_form_data)
    document.getElementById(dict_aux['form_files']).hidden = true
    document.getElementById(dict_aux['id_element_files']).innerHTML = ''
    document.getElementById(dict_aux['pattern_in_id'] + '_x_footer').value = ''
    document.getElementById(dict_aux['pattern_in_id'] + '_y_footer').value = ''
    document.getElementById(dict_aux['pattern_in_id'] + '_x_table').value = ''
    document.getElementById(dict_aux['pattern_in_id'] + '_y_table').value = ''
    document.getElementById(dict_aux['pattern_in_id'] + '_x_logo').value = ''
    document.getElementById(dict_aux['pattern_in_id'] + '_y_logo').value = ''
    MarkIdSelectedTalasChumbs(talas_chumbs, '')

}

function DeleteFileTalasChumbsExists(id){
    $.ajax({
        type: "DELETE",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/GerenciarTipicos/TalasChumbs/" + id + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            SwitchAlertGt(data['return'])
            localStorage.setItem("screen_load", ReturnIdContainerTalasChumbs(data['tipo']))
            document.querySelectorAll('.swal-button.swal-button--confirm')[0].onclick = FecharModalReturnDeleteTemplate
        },
        failure: function (error) {
        },
    });
}

function ReturnIdContainerTalasChumbs(talas_chumbs){
    return talas_chumbs === 'TALAS' ? 'content_talas' : 'content_chumbs'
}

function FilterFilesExistsTalasChumbs(id_content_files, value_input){
    let elements_files = document.getElementById(id_content_files).children
    for (let i = 0; i <elements_files.length;i++){
        let name_file = elements_files[i].title.toUpperCase()
        if(name_file.includes(value_input.toUpperCase())){
            elements_files[i].hidden = false
        }
        else{
            elements_files[i].hidden = true
        }
    }
}




NavMenuTipicos(localStorage.getItem("screen_load") !== null?localStorage.getItem("screen_load"):'content_insert_blocks')