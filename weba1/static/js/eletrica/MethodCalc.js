function ShowMethodCalc(){
    if(verify_selects_show_modal('modal-ask-method-calc')){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        $.ajax({
              type: "GET",
              headers:{'X-CSRFToken':csrftoken},
              url: "/app/eletrica/a1pro/MethodCalc/",
              dataType: 'json',
              data: {},
              success: function (data) {
                  FillFormsMethodCalc(data['DatasMethodCalc'])
              }
            });
    }
}

function FillFormsMethodCalc(datas_mc){
    var all_checkbox = document.querySelectorAll('[name="method-calc"]')
    for (let i = 0; i < all_checkbox.length; i++){
        if(all_checkbox[i].value === datas_mc['Method']){
            all_checkbox[i].checked=true
        }
        else{
            all_checkbox[i].checked=false
        }
    }
    document.getElementById('method-calc-dist-media').value=datas_mc['Dist']
}

function RegisterMethodCalc(){
    var DatasMethodCalc = GetDatasMethodCalc()
    if (typeof DatasMethodCalc === "string"){
        return alert(DatasMethodCalc)
    }
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    $.ajax({
          type: "POST",
          headers:{'X-CSRFToken':csrftoken},
          url: "/app/eletrica/a1pro/MethodCalc/",
          dataType: 'json',
          data: {'DatasMethodCalc': JSON.stringify(DatasMethodCalc)},
          success: function (data) {
              alert(data['return'])
          }
        });

}

function GetDatasMethodCalc(){
    var errors = []
    var all_checkbox = document.querySelectorAll('[name="method-calc"]')
    var method_selected = null
    for (let i = 0; i < all_checkbox.length; i++){
        if(all_checkbox[i].checked === true){
            method_selected = all_checkbox[i].value
        }
    }
    var dist = document.getElementById('method-calc-dist-media').value
    if(method_selected === null){
        errors.push('Selecione um método de cálculo!')
    }
    if(dist.length>0){
        if(isNaN(Number(dist))){
            errors.push('Distancia só aceita números')
        }
    }
    else{
        errors.push('Digita uma distancia ai!')
    }

    if(errors.length>0){
        return errors.join(', ')
    }
    else{
        return {'Dist': dist, 'Method': method_selected}
    }
}