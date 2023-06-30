const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
CreateTablesCt()
function CreateTablesCt(){
     $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "ControleTipicosTables/",
        dataType: 'json',
        data: {},
        success: function (data) {
            FillTablesCt(data['tables'])
        },
        failure: function (error) {
        },
    });
}

function FillTablesCt(datas_tables){
    var tables_html = ``
    for(let tipo in datas_tables){
        let header = `<th scope="col" class="text-nowrap">${tipo}</th>`
        for(let areas in datas_tables[tipo]){
            if(areas !== 'item'){
                header += `<th scope="col" class="text-nowrap">${areas}</th>`
            }
        }
        let body = ``
        let items = datas_tables[tipo]['item']
        for(let i = 0; i < items.length; i++){
            let tr = ``
            for(let areas in datas_tables[tipo]){
                tr += `<td class="text-nowrap">${datas_tables[tipo][areas][i] !== null?datas_tables[tipo][areas][i]:'-'}</td>`
            }
            body += `<tr>${tr}</tr>`
        }
        let table = `
            <style>
             table thead th{
                padding-top: 0.75rem;
                padding-bottom: 0.75rem;
                letter-spacing: 1px;
                font-size: .65rem;
                color: #FFFFFF;
                text-transform: uppercase;
                vertical-align: bottom;
                background-color: #bbbbbb;
                border:transparent;
             }

            
            table td{
                font-size: .8125rem;
                white-space: nowrap;
                height: 40px;
                border:transparent;
            }
            </style>
            
            <div class="table-responsive" >
                <table  class=" table align-items-center table-flush  ">
                  <thead  class="thead-flush border-0">
                    <tr >  
                      ${header}
                    </tr>
                  </thead>
                  <tbody>
                     ${body}
                  </tbody>
                </table>
            </div>`
        tables_html += table
    }
    document.getElementById('tables_controle_tipicos').innerHTML = tables_html

}

function SwitchAlertCT(text, error=false){
    let icon = error?'error':'success'
    swal({
        text: text,
        icon: icon,
        button: 'Fechar'
    })
}
//FUNÇÕES DO MODAL DE AREAS
async function FillAllAreas(){
    let areas = await RequestAllAreas()
    let str_html_areas = ``
    for(let id_area in areas){
        str_html_areas += `<option value="${id_area}" onclick="ClickAreasSelected(${id_area})">${areas[id_area]}</option>`
    }
    $('#all_areas_gt').html(str_html_areas)
}

async function ShowModalAreas(){
    await FillAllAreas()
    $('#modal_areas_ct').modal('show')
}

async function RequestAllAreas(){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllAreasControleTipicos/",
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['areas']
        },
        failure: function (error) {
        },
    });
    return datas_return
}

function ClickAreasSelected(id_areas){
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "DatasAreasSelected/" + id_areas + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            document.getElementById('nome_areas_gt').value = data['area']['nome']
            document.getElementById('desc_areas_gt').value = data['area']['desc']
        },
        failure: function (error) {
        },
    });
}

function GetItemSelectedSelectMultiple(id_select_multiple){
    return $('#'+id_select_multiple).val()[0] !== undefined?$('#'+id_select_multiple).val()[0]:null
}

async function SendDatasAreas(){
    let nome = document.getElementById('nome_areas_gt').value
    let desc = document.getElementById('desc_areas_gt').value
    let id_areas_selected = GetItemSelectedSelectMultiple('all_areas_gt')
    if(nome.length > 0 && desc.length > 0){
        if(!VerifyAreasIfExists(nome, id_areas_selected)){
            await $.ajax({
                type: "POST",
                headers: {'X-CSRFToken': csrftoken},
                url: "DatasAreasSelected/",
                dataType: 'json',
                data: {'datas_front': JSON.stringify({
                        'nome': nome,
                        'id': id_areas_selected,
                        'desc': desc
                    })},
                success: function (data) {
                    SwitchAlertCT(data['return'])
                    FillAllAreas()
                },
                failure: function (error) {
                },
            });
        }
        else{
            SwitchAlertCT('Área ja existente!!', true)
        }
    }
    else{
        SwitchAlertCT('Preencha Todos os campos!', true)
    }
}

function VerifyAreasIfExists(nome, id){
    let all_areas = RequestAllAreas()
    var exists = false
    for(let id_areas in all_areas){
        if(id !== null){
            if(id !== id_areas){
                if(nome === all_areas[id_areas]){
                    exists = true
                    break
                }
            }
        }
        else{
            if(nome === all_areas[id_areas]){
                exists = true
                break
            }
        }
    }
    return exists
}

async function DeleteAreas(){
    let areas_selected = GetItemSelectedSelectMultiple('all_areas_gt')
    if(areas_selected !== null){
        await $.ajax({
            type: "DELETE",
            headers: {'X-CSRFToken': csrftoken},
            url: "DatasAreasSelected/" + areas_selected + "/",
            dataType: 'json',
            data: {},
            success: function (data) {
                SwitchAlertCT(data['return'])
                FillAllAreas()
            },
            failure: function (error) {
            },
        });
    }
    else{
        SwitchAlertCT('Selecione uma Área para excluir!!', true)
    }
}

function ClearFieldsAreas(){
    document.getElementById('nome_areas_gt').value = ''
    document.getElementById('desc_areas_gt').value = ''
    $('#all_areas_gt').val(0)
}


function FilterSelectsCt(value, id_select){
    let options_select = document.getElementById(id_select).options
    let value_upper = value.toUpperCase()
    for(let i = 0; i < options_select.length; i++){
        let value_option_upper = options_select[i].innerHTML.toUpperCase()
        let hidden = value_option_upper.includes(value_upper)?false:true
        options_select[i].hidden = hidden
    }
}

//FIM FUNÇÕES DO MODAL DE AREAS



//FUNÇÕES MODAL TIPO DE SUS/FIX
async function RequestAllTiposSusFix(){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllDatasTiposSusFix/",
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['return']
        },
        failure: function (error) {
        },
    });
    return datas_return
}

async function ShowModalTiposSusFix(){
    let all_datas = await RequestAllTiposSusFix()
    FillSelectSustentacaoTiposSusFix(all_datas['sustentacao'])
    FillSelectAllTiposSusFix(all_datas['tipos'])
    ClearTiposSusFix()
    $('#modal_tp_sus_fix_ct').modal('show')
}



function FillSelectSustentacaoTiposSusFix(list_sus){
    var str_select_html = `<option value="0">Selecione uma Sustenção</option>`
    for(let i = 0; i < list_sus.length; i++){
        str_select_html += `<option value="${list_sus[i]}">${list_sus[i]}</option>`
    }
    document.getElementById('sustentacao_tipos_gt').innerHTML = str_select_html
}

function FillSelectAllTiposSusFix(all_tipos){
    var str_tipos_html = ``
    for(let i = 0; i < all_tipos.length; i++){
        str_tipos_html += `<option title="${all_tipos[i]['sus']}" value="${all_tipos[i]['id']}" onclick="ClickTiposSusFix(${all_tipos[i]['id']})">${all_tipos[i]['nome']}</option>`
    }
    document.getElementById('all_tipos_gt').innerHTML = str_tipos_html
}

function ChangeElementFilterAllDatas(id_select_all_datas, title_filter, id_element_search){
    let options_select = document.getElementById(id_select_all_datas).options
    let element_search = document.getElementById(id_element_search)
    for(let i = 0; i < options_select.length; i++){
        if(options_select[i].title === title_filter || title_filter === '0'){
            options_select[i].hidden = false
        }
        else{
            options_select[i].hidden = true
        }
    }
    element_search.disabled = title_filter === '0'?false:true
}

async function GetValuesTiposSusFix(){
    let nome = document.getElementById('nome_tipos_gt').value
    let sus = $('#sustentacao_tipos_gt').val()
    let tipo_selected = GetItemSelectedSelectMultiple('all_tipos_gt')
    var fields_error = []
    if(nome.length > 0 && nome.length <= 150){
        if(await VerifyTipoSusFixExists()){
            fields_error.push('Nome')
        }
    }
    else{
        fields_error.push('Nome')
    }
    if(sus === '0'){
        fields_error.push('Sustentação!')
    }
    if(fields_error.length === 0){
        return {
            'nome': nome,
            'sus': sus,
            'selected': tipo_selected
        }
    }
    else{
        return fields_error.join(' e ')
    }
}

async function VerifyTipoSusFixExists(name, id_selected){
    let tipos_sus_fix = await RequestAllTiposSusFix()
    var exists = false
    for(let id_tipo in tipos_sus_fix){
        if(id_selected !== null){
            if(id_selected !== id_tipo){
                if(name === tipos_sus_fix[id_tipo]){
                    exists = true
                    break
                }
            }
        }
        else{
            if(name === tipos_sus_fix[id_tipo]){
                exists = true
                break
            }
        }
    }
    return exists
}

async function SendValuesTiposSusFix(){
    let values = await GetValuesTiposSusFix()
    if(typeof values === "string"){
        return SwitchAlertCT('Campos inválidos: ' + values, true)
    }
    await $.ajax({
        type: "POST",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllDatasTiposSusFix/",
        dataType: 'json',
        data: {'datas_front': JSON.stringify({
                values
            })},
        success: function (data) {
            SwitchAlertCT(data['return'])
            FillAllTiposSusFix()
        },
        failure: function (error) {
        },
    });
}

async function FillAllTiposSusFix(){
    let tipos = await RequestAllTiposSusFix()
    FillSelectAllTiposSusFix(tipos['tipos'])
}

function ClickTiposSusFix(id_tipo){
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "DatasTiposSusFix/" + id_tipo + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            document.getElementById('nome_tipos_gt').value = data['return']['nome']
            $('#sustentacao_tipos_gt').val(data['return']['sus'])
            ChangeElementFilterAllDatas('all_tipos_gt', document.getElementById('sustentacao_tipos_gt').selectedOptions[0].value, 'search_tipos_gt')
        },
        failure: function (error) {
        },
    });
}

async function DeleteTipoSusFix(){
    let tipo = GetItemSelectedSelectMultiple('all_tipos_gt')
    if(tipo !== null){
        await $.ajax({
            type: "DELETE",
            headers: {'X-CSRFToken': csrftoken},
            url: "DatasTiposSusFix/" + tipo + "/",
            dataType: 'json',
            data: {},
            success: function (data) {
                SwitchAlertCT(data['return'])
                FillAllTiposSusFix()
            },
            failure: function (error) {
            },
        });
    }
    else{
        SwitchAlertCT('Selecione um Tipo de Sustentação/Fixação para remover', true)
    }
}

function ClearTiposSusFix(){
    $('#all_tipos_gt').val(0)
    document.getElementById('nome_tipos_gt').value = ''
    $('#sustentacao_tipos_gt').val('0')
    ChangeElementFilterAllDatas('all_tipos_gt', document.getElementById('sustentacao_tipos_gt').selectedOptions[0].value, 'search_tipos_gt')
}

//FIM FUNÇÕES MODAL TIPO DE SUS/FIX


//FUNÇÕES MODAL ITEMS SUS/FIX
async function RequestAllItemsSusFix(){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllDatasItemsSusFix/",
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['all_datas']
        },
        failure: function (error) {
        },
    });
    return datas_return
}

function FillSelectAllItemsSusFix(all_items){
    var options_select_html = ``
    for(let i = 0; i < all_items.length; i++){
        options_select_html += `<option value="${all_items[i]['id']}" onclick="ClickItemsSusFix(${all_items[i]['id']})" title="${all_items[i]['tipo']}">${all_items[i]['nome']}</option>`
    }
    document.getElementById('all_items_gt').innerHTML = options_select_html
}

function FillSelectTiposInItemsSusFix(all_tipos){
    var options_select_html = `<option value="0">Selecione um Tipo de Sustentação/Fixação</option>`
    for(let id_tipo in all_tipos){
        options_select_html += `<option value="${id_tipo}">${all_tipos[id_tipo]}</option>`
    }
    document.getElementById('tipo_items_gt').innerHTML = options_select_html
}

async function ShowModalItemsSusFix(){
    let datas_items = await RequestAllItemsSusFix()
    FillSelectAllItemsSusFix(datas_items['items_sus_fix'])
    FillSelectTiposInItemsSusFix(datas_items['tipos_sus_fix'])
    $('#modal_items_sus_fix_ct').modal('show')
}

async function VerifyItemSusFixExists(nome, id_selected){
    let datas_items = await RequestAllItemsSusFix()
    let all_items = datas_items['items_sus_fix']
    var exists = false
    for(let id_item in all_items){
        if(id_selected !== null){
            if(id_selected !== id_item){
                if(nome === all_items[id_item]){
                    exists = true
                    break
                }
            }
        }
        else{
            if(nome === all_items[id_item]){
                exists = true
                break
            }
        }
    }
    return exists
}

async function GetValuesItemSusFix(){
    let nome = document.getElementById('nome_items_gt').value
    let tipo = $('#tipo_items_gt').val()
    let item_selected = GetItemSelectedSelectMultiple('all_items_gt')
    var fields_error = []
    if(nome.length > 0 && nome.length <= 150){
        if(await VerifyItemSusFixExists()){
            fields_error.push('Nome')
        }
    }
    else{
        fields_error.push('Nome')
    }

    if(tipo === '0'){
        fields_error.push('Tipo de Sustentação/Fixação')
    }

    if(fields_error.length === 0){
        return {
            'nome': nome,
            'tipo': tipo,
            'selected': item_selected
        }
    }
    else{
        return fields_error.join(' e ')
    }
}

async function FillAllItemsSusFix(){
    let datas_items = await RequestAllItemsSusFix()
    let all_items = datas_items['items_sus_fix']
    FillSelectAllItemsSusFix(all_items)
}

async function SendValuesItemsSusFix(){
    let values = await GetValuesItemSusFix()
    if(typeof values === "string"){
        return SwitchAlertCT('Campos inválidos: ' + values, true)
    }
    await $.ajax({
        type: "POST",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllDatasItemsSusFix/",
        dataType: 'json',
        data: {'datas_front': JSON.stringify({
                values
            })},
        success: function (data) {
            SwitchAlertCT(data['return'])
            FillAllItemsSusFix()
        },
        failure: function (error) {
        },
    });
}

function ClickItemsSusFix(id_item){
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "DatasItemsSusFix/" + id_item + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            document.getElementById('nome_items_gt').value = data['return']['nome']
            $('#tipo_items_gt').val(data['return']['tipo'])
            ChangeElementFilterAllDatas('all_items_gt', document.getElementById('tipo_items_gt').selectedOptions[0].value, 'search_items_gt')
        },
        failure: function (error) {
        },
    });
}

async function DeleteItemSusFix(){
    let id_item = GetItemSelectedSelectMultiple('all_items_gt')
    if(id_item !== null){
        await $.ajax({
            type: "DELETE",
            headers: {'X-CSRFToken': csrftoken},
            url: "DatasItemsSusFix/" + id_item + "/",
            dataType: 'json',
            data: {},
            success: function (data) {
                SwitchAlertCT(data['return'])
                FillAllItemsSusFix()
            },
            failure: function (error) {
            },
        });
    }
    else{
        SwitchAlertCT('Selecione um Item para remover!!', true)
    }

}

function ClearItemsSusFix(){
    document.getElementById('nome_items_gt').value = ''
    $('#tipo_items_gt').val('0')
    $('#all_items_gt').val(0)
    ChangeElementFilterAllDatas('all_items_gt', document.getElementById('tipo_items_gt').selectedOptions[0].value, 'search_items_gt')
}


//FIM FUNÇÕES MODAL ITEMS SUS/FIX



//FUNÇÕES MODAL MATERIAIS SUS/FIX

async function RequestAllMateriaisSusFix(){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllDatasMateriaisSusFix/",
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['return']
        },
        failure: function (error) {
        },
    });
    return datas_return
}

function FillSelectAreasInMateriaisSusFix(areas){
    let options_areas_html = `<option value="0">Selecione uma Área</option>`
    for(let id_area in areas){
        options_areas_html += `<option value="${id_area}">${areas[id_area]}</option>`
    }
    document.getElementById('area_materiais_gt').innerHTML = options_areas_html
}

function FillSelectItemsInMateriaisSusFix(items){
    let options_items_html = `<option value="0">Selecione um Item de Sustentação/Fixação</option>`
    for(let i = 0; i < items.length; i++){
        options_items_html += `<option value="${items[i]['id']}" title="${items[i]['tipo']}">${items[i]['nome']}</option>`
    }
    document.getElementById('items_materiais_gt').innerHTML = options_items_html
}

function FillSelectTiposInMateriaisSusFix(tipos){
    var str_options = `<option value="0">Selecione um Tipo</option>`
    for(let id_tipo in tipos){
        str_options += `<option value="${id_tipo}">${tipos[id_tipo]}</option>`
    }
    document.getElementById('tipo_filtro_items_materiais_gt').innerHTML = str_options
}

async function ShowModalMateriasSusFix(){
    let datas_materiais = await RequestAllMateriaisSusFix()
    FillSelectAreasInMateriaisSusFix(datas_materiais['areas'])
    FillSelectItemsInMateriaisSusFix(datas_materiais['items'])
    FillSelectTiposInMateriaisSusFix(datas_materiais['tipos'])
    $('#modal_materiais_sus_fix_ct').modal('show')
}

function ChangeTipoMateriaisSusFix(){
    let tipo_selected = $('#tipo_filtro_items_materiais_gt').val()
    let all_items = document.getElementById('items_materiais_gt').options
    if(tipo_selected !== '0'){
        for(let i = 0; i < all_items.length; i++){
            if(all_items[i].title === tipo_selected || all_items[i].value === '0'){
                all_items[i].hidden = false
            }
            else{
                all_items[i].hidden = true
            }
        }
        document.getElementById('items_materiais_gt').disabled = false
    }
    else{
        for(let i = 0; i < all_items.length; i++){
            all_items[i].hidden = false
        }
        document.getElementById('items_materiais_gt').disabled = true
        $('#items_materiais_gt').val('0')

    }
}
function VerifyCodeMaterialOk(code){
    let ok = true
    if(code.length === 0 || code.length > 60){
        ok = false
    }
    return ok
}

function VerifyQuantMaterialOk(quant){
    let ok = true
    if(quant.length === 0){
        ok = false
    }
    return ok
}

function GetAndVerifyDatasMateriaisSusFix(){
    let areas = $('#area_materiais_gt').val()
    let item = $('#items_materiais_gt').val()
    let code = document.getElementById('cdg_materiais_gt')
    let quant = document.getElementById('qnt_materiais_gt').value
    let fields_error = []
    if(areas === '0'){
        fields_error.push('Área')
    }

    if(item === '0'){
        fields_error.push('Items de Sustentação/Fixação')
    }

    if(VerifyCodeMaterialOk(code.value) === false){
        fields_error.push('Código Material')
    }
    else{
        if(code.title === '0'){
            fields_error.push('Código Material (Código não encontrado no banco)')
        }
    }


    if(VerifyQuantMaterialOk(quant) === false){
        fields_error.push('Quantidade')
    }

    if(fields_error.length === 0){
        return {
            'areas': areas,
            'item': item,
            'code': code.value,
            'quant': quant
        }
    }
    else{
        return fields_error.join(', ')
    }
}

function SendDatasMaterialSusFix(){
    let values = GetAndVerifyDatasMateriaisSusFix()
    if(typeof values === "string"){
        return SwitchAlertCT('Campos Inválidos: ' + values, true)
    }
    $.ajax({
        type: "POST",
        headers: {'X-CSRFToken': csrftoken},
        url: "AllDatasMateriaisSusFix/",
        dataType: 'json',
        data: {'datas_front': JSON.stringify({
                values
            })},
        success: function (data) {
            SwitchAlertCT(data['return'])
        },
        failure: function (error) {
        },
    });

}

function ClearMateriaisSusFix(){
    $('#area_materiais_gt').val('0')
    $('#tipo_filtro_items_materiais_gt').val('0')
    ChangeTipoMateriaisSusFix()
    document.getElementById('cdg_materiais_gt').value = ''
    document.getElementById('cdg_materiais_gt').title = ''
    document.getElementById('qnt_materiais_gt').value = ''
    RemoveClassIsInvalid('cdg_materiais_gt')
}

function ChangeAreasAndItemsMateriaisSusFix(){
    let area = $('#area_materiais_gt').val()
    let items = $('#items_materiais_gt').val()
    if(area !== '0' && items !== '0'){
        $.ajax({
            type: "GET",
            headers: {'X-CSRFToken': csrftoken},
            url: "ReturnDatasMateriaisSusFixExists/",
            dataType: 'json',
            data: {'id_area': area, 'id_item': items},
            success: function (data) {
                let datas_return = data['datas_material']
                document.getElementById('cdg_materiais_gt').value = datas_return['code']
                document.getElementById('qnt_materiais_gt').value = datas_return['quant']
                VerifyMaterialCode(document.getElementById('cdg_materiais_gt'))
            },
            failure: function (error) {
            },
        });
    }
    else{
        document.getElementById('cdg_materiais_gt').value = ''
        document.getElementById('qnt_materiais_gt').value = ''
    }
}

function GetDatasForDeleteMaterialSusFix(){
    let area = $('#area_materiais_gt').val()
    let items = $('#items_materiais_gt').val()
    let fields_error = []
    if(area === '0'){
        fields_error.push('Áreas')
    }
    if(items === '0'){
        fields_error.push('Items')
    }
    if(fields_error.length === 0){
        return {
            'id_area': area,
            'id_items': items
        }
    }
    else{
        return fields_error.join(' e ')
    }
}

function DeleteMaterialSusFix(){
    let datas = GetDatasForDeleteMaterialSusFix()
    if (typeof datas === "string"){
        return SwitchAlertCT('Selecione os campos: ' + datas + ' para verificar a possibilidade de remoção!!', true)
    }
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "DeleteMaterialSusFix/",
        dataType: 'json',
        data: {'datas_front':JSON.stringify(datas)},
        success: function (data) {
            SwitchAlertCT(data['msg_return'], data['error'])
        },
        failure: function (error) {
        },
    });

}

function VerifyMaterialCode(element_material_code){
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "VerifyMaterialCodeArea/",
        dataType: 'json',
        data: {'datas_front':JSON.stringify({'code': element_material_code.value})},
        success: function (data) {
            let ok = data['ok']
            let title = '0'
            if(ok){
                RemoveClassIsInvalid(element_material_code.id)
                title = '1'
            }
            else{
                ClassIsInvalid(element_material_code.id)
            }
            element_material_code.title = title
        },
        failure: function (error) {
        },
    });
}


function ClassIsInvalid(item){
    let i = document.getElementById(item)
    let class_list = Array.from(i.classList)
    if(!class_list.includes('is-invalid')){
        i.classList.add('is-invalid')
    }
}

// --------------------- Função Remove validação ---------------------//
function RemoveClassIsInvalid(item){
    let i = document.getElementById(item)
    let class_list = Array.from(i.classList)
    if(class_list.includes('is-invalid')){
        i.classList.remove('is-invalid')
    }
}

function ReloadPageCloseModal(){
    window.location.reload()
}
function CopyMateriaisOs(){
    let os_copy_selected = $('#ct_select_copy_os').val()
    if(os_copy_selected !== '0'){
       $.ajax({
            type: "GET",
            headers: {'X-CSRFToken': csrftoken},
            url: "CopyOsControleTipicos/" + os_copy_selected + "/",
            dataType: 'json',
            data: {},
            success: function (data) {
                SwitchAlertCT(data['return'])
                document.querySelectorAll('.swal-button.swal-button--confirm')[0].onclick = ReloadPageCloseModal
            },
            failure: function (error) {
            },
        });
    }
    else{
        SwitchAlertCT('Selecione uma OS para copiar!!', true)
    }

}

