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
    for (let i = 0; i <all_ids.length;i++){
        document.getElementById(all_ids[i]).hidden = all_ids[i] === id_show?false:true

    }
}


async function CreateNovoItemTemplate(){
    let item = document.getElementById('templates_number_new_item').value
    if(item.length > 0){
        if(!VerifyCardItemExists(item)){
            let options_select = await CreateStrHtmlOptionsSelectSus()
            let html_card = `
                        <div class="col-5 bg-secondary radius_10 h-100 d-flex align-items-center mb-2 mx-1 animate__animated animate__zoomInDown">
                            <div class="col-2">
                                <b>${item}</b>
                            </div>

                            <div class="col-10 mb-2">
                                <div class="col-12">
                                    <label class="text-right w-100">Sustentação: <button onclick="DeleteCardItemTemplatesGt(this)" title="Remove Card" class="btn btn-outline-danger rounded-pill px-2 border-0 position-absolute" type="button" style="right:-26px;top:0px;"><i class="fas fa-times-circle fa-xl"></i></button></label>
                                    <select class="form-control form-control-sm" id="" onchange="ChangeSustentacaoInCard(this)">
                                      ${options_select}
                                      <option value="code">Código Material</option>
                                    </select>
                                </div>

                                <div class="col-12" hidden>
                                    <label class="text-right w-100">Code:</label>
                                    <input class="form-control form-control-sm" type="text" onchange="VerifyCodeCardOk(this)" title="0">
                                    <div class="col-12 p-0">
                                        <label class="text-right w-100">Quantidade:</label>
                                        <input class="form-control form-control-sm" type="number">
                                    </div>
                                </div>
                            </div>
                        </div>`
            document.getElementById('templates_content_cards').innerHTML += html_card
        }
    }

}

function ChangeSustentacaoInCard(elemento_select){
    let sus = elemento_select.selectedOptions[0].value
    let hidden = sus === 'code'?false:true
    let element_pai = elemento_select.parentElement
    if(!hidden){
        element_pai.nextElementSibling.classList.remove('hidden')
    }
    element_pai.nextElementSibling.hidden = hidden
}


function GetArrayAllCardsTemplates(){
    let content_cards = document.getElementById('templates_content_cards')
    if(content_cards !== null){
        return $.map(content_cards.children, function(element) {return {'ITEM': element.children[0].children[0].innerHTML,
            'SUS': element.children[1].children[0].children[1].selectedOptions[0].value,
            'CODE': element.children[1].children[1].children[1].value,
            'CODE_OK': element.children[1].children[1].children[1].title,
            'QNT': element.children[1].children[1].children[2].children[1].value}});
    }
    else{
        return null
    }

}


function VerifyCardItemExists(item){
    let all_items = GetArrayAllCardsTemplates()
    let exists = false
    for (let i = 0; i <all_items.length;i++){
        if(all_items[i]['ITEM'] === item){
            exists = true
            break
        }
    }
    return exists
}

async function RequestAllSustentacoes(){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllSusGerenciarTipicos/",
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

async function CreateStrHtmlOptionsSelectSus(sus_selected=null){
    let list_sus = await RequestAllSustentacoes()
    let str_options = `<option value="0">---</option>`
    for (let i = 0; i <list_sus.length;i++){
        let selected = sus_selected!==null?sus_selected === list_sus[i]?'selected':'':''
        str_options += `<option value="${list_sus[i]}" ${selected}>${list_sus[i]}</option>`
    }
    return str_options
}

function DeleteCardItemTemplatesGt(btn_del){
    btn_del.parentElement.parentElement.parentElement.parentElement.remove()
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
        let num_fix = document.getElementById('templates_new_num_fix').value
        let num_perf = document.getElementById('templates_new_num_perf').value
        let medidas = {
            'X Rodapé': x_footer,
            'Y Rodapé': y_footer,
            'X Tabela': x_table,
            'Y Tabela': y_table,
            'N° Fixação': num_fix,
            'N° Perfilados': num_perf,
            'X Logo': x_logo,
            'Y Logo': y_logo
        }
        for (let i = 0; i <items.length;i++){
            var list_errors = []
            if(items[i]['SUS'] === '0'){
                list_errors.push('Sustentação')
            }
            else{
                if(items[i]['SUS'] === 'code'){
                    if(items[i]['CODE_OK'] === '0' || items[i]['CODE'] === ''){
                        list_errors.push('Codigo')
                    }
                    else{
                        if(items[i]['QNT'] === ''){
                            list_errors.push('Quantidade')
                        }
                    }
                }
            }
            if(list_errors.length > 0){
                dict_erros[items[i]['ITEM']] = list_errors
            }
        }

        for(let medida in medidas){
            var list_errors = []
            if(medidas[medida] === ''){
                list_errors.push('Número invalido')
            }
            if (list_errors.length > 0){
                dict_erros[medida] = list_errors
            }
        }
        if(Object.keys(dict_erros).length > 0){
            var str_erros = 'Items inválidos:\n'
            for(let item in dict_erros){
                str_erros += item + ': ' + dict_erros[item].join(' e ') + '\n'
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
                'num_fix': num_fix,
                'num_perf': num_perf,
                'x_logo': x_logo,
                'y_logo': y_logo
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
    let class_hidden_row_code = dict_item['SUS'] === 'code'?'':'hidden'
    let options_select = await CreateSelectCardExistTemplates(dict_item['SUS'])
    let card_html = `<div class="col-5 bg-secondary radius_10 h-100 d-flex align-items-center mb-2 mx-1 animate__animated animate__zoomInDown">
                        <div class="col-2">
                            <b>${dict_item['ITEM']}</b>
                        </div>

                        <div class="col-10 mb-2">
                            <div class="col-12">
                                <label class="text-right w-100">Sustentação: <button onclick="DeleteCardItemTemplatesGt(this)" title="Remove Card" class="btn btn-outline-danger rounded-pill px-2 border-0 position-absolute" type="button" style="right:-26px;top:0px;"><i class="fas fa-times-circle fa-xl"></i></button></label>
                                <select class="form-control form-control-sm" id="" onchange="ChangeSustentacaoInCard(this)">
                                   ${options_select}
                                </select>
                            </div>

                            <div class="col-12 ${class_hidden_row_code}">
                                <label class="text-right w-100">Code:</label>
                                <input class="form-control form-control-sm" type="text" onchange="VerifyCodeCardOk(this)" title="1" value="${dict_item['CODE']}">
                                <div class="col-12 p-0">
                                    <label class="text-right w-100">Quantidade:</label>
                                    <input class="form-control form-control-sm" type="number" value="${dict_item['QNT']}">
                                </div>
                            </div>
                        </div>
                    </div>`

    return card_html
}

async function CreateSelectCardExistTemplates(sus){
    let str_options = await CreateStrHtmlOptionsSelectSus(sus)
    let selected_code = sus === 'code'?'selected':''
    str_options += `<option value="code" ${selected_code}>Código Material</option>`
    return str_options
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