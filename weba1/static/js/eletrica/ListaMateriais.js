const csrftokenlst_mat = document.getElementsByName('csrfmiddlewaretoken')[0].value

function ClickBtnAdcMatAdc(){
    let content = document.getElementById('lst_mat_content_adc_mats_adc')
    if(!content.hidden){
        content.hidden = true
    }
    else{
        content.hidden = false
    }
}


function AddFilterTalasLstMat(){
    let filter = document.getElementById('lst_mat_adc_filter').value
    if(filter.length > 0){
        if(!VerifyIfFilterTalaExists(filter)){
            let str_html_new_filter = `<div class="row">
                                            <div class="col-2">
                                                <i class="fa-solid fa-xmark hover_btn_mais_lst_mat_mats_adc" onclick="DelFilterTalasLstMat(this)"></i>
                                            </div>
                                            <div class="col-10">
                                                ${filter}
                                            </div>
                                       </div>`
            document.getElementById('lst_mat_all_filters_adc').innerHTML += str_html_new_filter
        }

    }
}

function DelFilterTalasLstMat(btn_del){
    btn_del.parentElement.parentElement.remove()
}

function GetArrayWithAllFiltersTala(){
    let all_filters = document.getElementById('lst_mat_all_filters_adc')
    return Array.from($.map(all_filters.children, function(element) {return element.children[1].innerText}));
}

function VerifyIfFilterTalaExists(filter){
    let all_filters = GetArrayWithAllFiltersTala()
    let filter_exists = false
    if(all_filters.includes(filter)){
        filter_exists = true
    }
    return filter_exists
}

function AddMatAdcTalaListMat(){
    let cod = document.getElementById('lst_mat_code_new_mat_adc').value
    let quant = document.getElementById('lst_mat_quant_new_mat_adc').value
    if(cod.length > 0 && quant !== ''){
        if(!VerifyIfMatAdcLstMatExists(cod)){
            let str_html_new_mat = `<div class="row">
                                      <div class="col-9 pr-0 border-right text-center">
                                          <div class="row">
                                              <div class="col-2">
                                                  <i class="fa-solid fa-xmark hover_btn_mais_lst_mat_mats_adc" onclick="DelMatAdcTalaListMat(this)"></i>
                                              </div>
                                              <div class="col-10 d-flex justify-content-start">
                                                  ${cod}
                                              </div>
                                          </div>
            
                                      </div>
            
                                      <div class="col-3 text-center">
                                          ${quant}
                                      </div>
                                  </div>`
            document.getElementById('lst_mat_content_all_mats_adc').innerHTML += str_html_new_mat
        }
    }
}

function DelMatAdcTalaListMat(btn_del){
    btn_del.parentElement.parentElement.parentElement.parentElement.remove()
}

function VerifyIfMatAdcLstMatExists(code){
    let all_mats = ReturnMatsAdcLstMat()
    var mat_exists = false
    for (let i = 0; i <all_mats.length;i++){
        if(all_mats[i]['CODE'] === code){
            mat_exists = true
            break
        }
    }
    return mat_exists
}

function ReturnMatsAdcLstMat(){
    let content = document.getElementById('lst_mat_content_all_mats_adc')
    return Array.from($.map(content.children, function(element) {return {'CODE': element.children[0].children[0].children[1].innerText,
        'QUANT': element.children[1].innerText}}))
}

function ClearDropsZones(container){
    let dropzone_childrens = container.children
    for(let i = 0; i <dropzone_childrens.length;i++){
        if(dropzone_childrens[i].id === ""){
            dropzone_childrens[i].remove()
        }
    }
}

function SwitchAlertLstMat(text, error=false){
    let icon = error?'error':'success'
    swal({
        text: text,
        icon: icon,
        button: 'Fechar'
    })
}

async function ShowModalTalasLstMat(tipo_tala){
    ClearModalTalasLstMat()
    await GetDatasInTala(tipo_tala)
    document.getElementById('tala_selected').innerHTML = tipo_tala
    $('#modal_filter_code_lst_mat').modal('show')
}


async function GetDatasInTala(tipo_tala){
    let datas_tala = await RequestDatasInTala(tipo_tala)
    let datas_filtros = datas_tala['filtros']
    let datas_mats_adc = datas_tala['mats_adc']
    let input_add_filter = document.getElementById('lst_mat_adc_filter')
    let input_code_add_mat_adc = document.getElementById('lst_mat_code_new_mat_adc')
    let input_quant_add_mat_adc = document.getElementById('lst_mat_quant_new_mat_adc')
    for (let i = 0; i <datas_filtros.length;i++){
        input_add_filter.value = datas_filtros[i]
        AddFilterTalasLstMat()
        input_add_filter.value = ''
    }
    for (let i = 0; i <datas_mats_adc.length;i++){
        input_code_add_mat_adc.value = datas_mats_adc[i]['code']
        input_quant_add_mat_adc.value = datas_mats_adc[i]['quant']
        AddMatAdcTalaListMat()
        input_code_add_mat_adc.value = ''
        input_quant_add_mat_adc.value = ''
    }

}

async function RequestDatasInTala(tipo_tala){
    var datas_return
    await $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftokenlst_mat},
        url: "DatasInTalaLstMat/" + tipo_tala + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            datas_return = data['datas_in_tala']
        },
        failure: function (error) {
        },
    });
    return datas_return
}


function SendDatasTalaLstMat(){
    let tala = document.getElementById('tala_selected').innerHTML
    let filtros = GetArrayWithAllFiltersTala()
    let mats_adc = ReturnMatsAdcLstMat()
    $.ajax({
        type: "POST",
        headers: {'X-CSRFToken': csrftokenlst_mat},
        url: "DatasInTalaLstMat/" + tala + "/",
        dataType: 'json',
        data: {'datas_front': JSON.stringify({
                'filtros': filtros,
                'mats_adc': mats_adc,
            })},
        success: function (data) {
            SwitchAlertLstMat(data['return'])
        },
        failure: function (error) {
        },
    });
}

function ClearModalTalasLstMat(){
    document.getElementById('lst_mat_content_all_mats_adc').innerHTML = ''
    document.getElementById('lst_mat_all_filters_adc').innerHTML = ''
}
