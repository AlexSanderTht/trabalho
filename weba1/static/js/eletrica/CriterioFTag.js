function working_with_nav_menu(id_element, all_containers){
    for(let i = 0; i < all_containers.length; i++){
        if (all_containers[i] == id_element){
            $('#'+all_containers[i]).show()
            document.getElementById(all_containers[i]+'-nav').className = 'nav-item active'
        }
        else{
            document.getElementById(all_containers[i]+'-nav').className = 'nav-item'
            $('#'+all_containers[i]).hide()
        }
    }
}
function mani_modal_caracteres(first_header, second_header, TipoCabo){
    document.getElementById('tipo-cabo-selected-ftag').value=TipoCabo
    $('#modal-caracteres-header').html(first_header)
    $('#modal-caracteres-second-header').html(second_header+'° Caractere')
    $('#modal-caracteres').modal('show')
}

function check_only_1_element(id_element, queryselector){
    let all_element = document.querySelectorAll("[name=" + queryselector + "]")
    for(let i = 0; i < all_element.length; i++){
        if(all_element[i].id == id_element){
            all_element[i].checked=true
        }
        else{
            all_element[i].checked=false
        }
    }
}

async function GetAcessOs(os){
    let all_acess = ''
    await $.ajax({
      type: "GET",
      url: "AcessOsinFTag/" + os,
      dataType: 'json',
      success: function (data){
          all_acess = data
      },
      failure: function(error){
      },
    })
    return all_acess
}

async function GetSinaisOs(os){
    let all_sinais = ''
    await $.ajax({
      type: "GET",
      url: "SinaisOsinFTag/" + os,
      dataType: 'json',
      success: function (data){
          all_sinais = data
      },
      failure: function(error){
      },
    })
    return all_sinais
}

async function pick_datas_acess_for_fill_selects(){
    let datas = await GetAcessOs($('#pro-os').val())
    fill_selects_crit_tag(datas, 'select-acess-crit-tag')
}

async function pick_datas_sinais_for_fill_selects(){
    let datas = await GetSinaisOs($('#pro-os').val())
    fill_selects_crit_tag(datas, 'select-sinais-crit-tag')
}
function fill_selects_crit_tag(datas, id_select){
    let options = ``
    $('#'+id_select).html('')
    for(let keys in datas){
        options += `<option value="${keys}">${datas[keys]}</option>`
    }
    $('#'+id_select).html(options)
}



function SendFTagBack(TipoCabo){
    var DatasSend = null
    var TipoCaboParametro = ConvertTipoCaboPatternDBorFunc(TipoCabo, false)
    if(TipoCabo === df_tipo_cabo_ali || TipoCabo === df_tipo_cabo_neutro || TipoCabo === df_tipo_cabo_terra){
        DatasSend = GetDatasFTagAliOrNeutroOrTerra(TipoCaboParametro)
    }
    else{
        DatasSend = GetDatasFTagSinal(TipoCaboParametro)
    }
    if(typeof DatasSend === "string"){
        return alert(DatasSend)
    }
    $.ajax({
        type: "POST",
        url: "FormacaoTag/",
        dataType: 'json',
        data: {'AllDatas': JSON.stringify(DatasSend)},
        success: function (data){
            alert(data['return'])
        },
        failure: function(error){
        },
    })

}

function GetDatasFTagSinal(TipoCabo){
    var errors = []
    var first_caractere = document.getElementById('first-caractere-'+TipoCabo).value
    if(first_caractere.length>0){
        if(first_caractere>1){
            errors.push('1° só é permitido 1 digito!!')
        }
    }
    else{
        errors.push('Cadastra o primeiro caractere ai!')
    }
    if (errors.length>0){
        return errors.join(', ')
    }
    else{
        return {'tag': null, 'first_carac': first_caractere, 'tipo_cabo': ConvertTipoCaboPatternDBorFunc(TipoCabo, true)}
    }
}
function GetDatasFTagAliOrNeutroOrTerra(TipoCabo){
    var errors = []
    var tag = GetValueTagSelectedCheckbox('checkbox-tag-'+TipoCabo)
    var first_caractere = document.getElementById('crit-tag-'+TipoCabo+'-first-carac').value
    if(tag === null){
        errors.push('Selecione de onde vai vir a Tag, Alimentador ou Carga!!')
    }
    if(first_caractere.length>0){
        if(first_caractere.length>1){
            errors.push('Campo de 1° Caractere só aceita um unico digito!!')
        }
    }
    else{
        errors.push('Preencha o 1° Caractere!')
    }
    if(errors.length>0){
        return errors.join(', ')
    }
    else{
        return {'tag': tag, 'first_carac': first_caractere, 'tipo_cabo': ConvertTipoCaboPatternDBorFunc(TipoCabo, true)}
    }
}

function GetValueTagSelectedCheckbox(name){
    let all_element = document.querySelectorAll("[name=" + name + "]")
    var element_checked = null
    for(let i = 0; i < all_element.length; i++){
        if(all_element[i].checked){
            element_checked = all_element[i].value
        }
    }
    return element_checked
}

function VerifyFormsSizeOne(id_element){
    var element = document.getElementById(id_element)
    if(element.value.length>1){
        element.className+=' is-invalid '
    }
    else {
        element.classList.remove('is-invalid')
    }
}

function ConvertTipoCaboPatternDBorFunc(TipoCabo, PatternDB){
    var TipoCaboParametro = null
    var AllDatas = {'ali': df_tipo_cabo_ali,
                    'neutro': df_tipo_cabo_neutro,
                    'terra': df_tipo_cabo_terra,
                    'acess': df_tipo_cabo_acess,
                    'sinal': df_tipo_cabo_sinal}
    for(let key in AllDatas){
        var Condition = key
        var Val = AllDatas[key]
        if(PatternDB === false){
            Condition = AllDatas[key]
            Val = key
        }
        if(TipoCabo === Condition){
            TipoCaboParametro = Val
            break
        }
    }
    return TipoCaboParametro
}

async function FillFTagExistsInOs(){
    var DatasFTag = await RequestDatasFTag()
    DatasFTag = DatasFTag['AllFTag']

    if(Object.keys(DatasFTag).includes(df_tipo_cabo_ali)){
        FillAliOrNeutroOrTerra(DatasFTag[df_tipo_cabo_ali], df_tipo_cabo_ali)
    }
    else{
        ClearAliOrNeutroOrTerra(df_tipo_cabo_ali)
    }

    if(Object.keys(DatasFTag).includes(df_tipo_cabo_neutro)){
        FillAliOrNeutroOrTerra(DatasFTag[df_tipo_cabo_neutro], df_tipo_cabo_neutro)
    }
    else{
        ClearAliOrNeutroOrTerra(df_tipo_cabo_neutro)
    }

    if(Object.keys(DatasFTag).includes(df_tipo_cabo_terra)){
        FillAliOrNeutroOrTerra(DatasFTag[df_tipo_cabo_terra], df_tipo_cabo_terra)
    }
    else {
        ClearAliOrNeutroOrTerra(df_tipo_cabo_terra)
    }

    if(Object.keys(DatasFTag).includes(df_tipo_cabo_sinal)){
        FillSinalOrAcessFTag(df_tipo_cabo_sinal, DatasFTag[df_tipo_cabo_sinal])
    }
    else{
        ClearSinalOrAcess(df_tipo_cabo_sinal)
    }

    if(Object.keys(DatasFTag).includes(df_tipo_cabo_acess)){
        FillSinalOrAcessFTag(df_tipo_cabo_acess, DatasFTag[df_tipo_cabo_acess])
    }
    else{
        ClearSinalOrAcess(df_tipo_cabo_acess)
    }

}

async function RequestDatasFTag(){
    let request = $.ajax({
        url: `FormacaoTag/`,
        method: "GET",
        data: {}
    })
    return request
}

function FillAliOrNeutroOrTerra(Datas, TipoCabo){
    var TipoCaboFormatHTML = ConvertTipoCaboPatternDBorFunc(TipoCabo, false)
    var NameQuerySelector = 'checkbox-tag-'+TipoCaboFormatHTML
    var AllCheckBox = document.querySelectorAll("[name=" + NameQuerySelector + "]")
    for(let i = 0; i < AllCheckBox.length; i++){
        if(AllCheckBox[i].value===Datas['tag']){
            AllCheckBox[i].checked=true
        }
        else{
            AllCheckBox[i].checked=false
        }
    }
    document.getElementById('crit-tag-'+TipoCaboFormatHTML+'-first-carac').value=Datas['first_carac']
}

function ClearAliOrNeutroOrTerra(TipoCabo){
    var TipoCaboFormatHTML = ConvertTipoCaboPatternDBorFunc(TipoCabo, false)
    var NameQuerySelector = 'checkbox-tag-'+TipoCaboFormatHTML
    var AllCheckBox = document.querySelectorAll("[name=" + NameQuerySelector +"]")
    for(let i = 0; i < AllCheckBox.length; i++){
        AllCheckBox[i].checked=false
    }
    document.getElementById('crit-tag-'+TipoCaboFormatHTML+'-first-carac').value=''
}

function FillSinalOrAcessFTag(TipoCabo, Datas){
    var TipoCaboFormatHTML = ConvertTipoCaboPatternDBorFunc(TipoCabo, false)
    document.getElementById('first-caractere-'+TipoCaboFormatHTML).value=Datas['first_carac']
}

function ClearSinalOrAcess(TipoCabo){
    var TipoCaboFormatHTML = ConvertTipoCaboPatternDBorFunc(TipoCabo, false)
    document.getElementById('first-caractere-'+TipoCaboFormatHTML).value=''
}