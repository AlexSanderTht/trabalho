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
            progressBarMessageElement.innerHTML = result
            setTimeout(HideModalLoadCelery, 8000)
            window.location.reload()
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
    let all_ids = ['content_insert_blocks', 'content_templates', 'template_tipicos_band_eletro']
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

function AddNameInTipicoTemplates(){
    let form_nome_tipico = document.getElementById('templates_new_name_tipico')
    if(form_nome_tipico.value.length > 0){
        document.getElementById('templates_nome_tipico').innerHTML = form_nome_tipico.value
        form_nome_tipico.value = ''
    }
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
    let datas_file = GetDatasFileDwgTemplates()
    if(typeof datas_file === "string"){
        return SwitchAlertGt(datas_file, true)
    }
    FilesTemplate.append('datas_file', JSON.stringify(datas_file))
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
        let nome_tipico = document.getElementById('templates_nome_tipico').innerHTML
        let x_footer = document.getElementById('templates_x_footer').value
        let y_footer = document.getElementById('templates_y_footer').value
        let x_table = document.getElementById('templates_x_table').value
        let y_table = document.getElementById('templates_y_table').value
        let x_logo = document.getElementById('templates_x_logo').value
        let y_logo = document.getElementById('templates_y_logo').value
        let vista_em_planta = document.getElementById('tamplates_vista_em_planta').checked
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
                'nome': nome_tipico,
                'items': items,
                'template_selected': template_selected,
                'x_footer': x_footer,
                'y_footer': y_footer,
                'x_table': x_table,
                'y_table': y_table,
                'x_logo': x_logo,
                'y_logo': y_logo,
                'vista_em_planta': vista_em_planta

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
    }
    FilesTemplate.delete('FileTemplate')
    let content_dropzone = document.getElementById('cardzone_files_template').children
    for (let i = 0; i <content_dropzone.length;i++){
        let class_list = Array.from(content_dropzone[i].classList)
        if(!class_list.includes('dwgs_insert')){
            content_dropzone[i].remove()
        }
    }
}




NavMenuTipicos(localStorage.getItem("screen_load") !== null?localStorage.getItem("screen_load"):'content_insert_blocks')