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