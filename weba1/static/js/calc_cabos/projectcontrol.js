

const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value
function GetNomeValueNewProj(){
    let nome_proj = document.getElementById('new_proj_name').value
    if (nome_proj.length === 0){
        nome_proj = null
    }
    return nome_proj
}

function CreateNewProj(){
    let nome_proj = GetNomeValueNewProj()
    if(nome_proj!==null){
        $.ajax({
          type: "POST",
          headers: {'X-CSRFToken': csrf},
          url: window.location.href,
          dataType: 'json',
          data: {'nome_projeto': nome_proj},
          success: function (data){
              alert(data['return'])
          }
        });
    }
}

function DeleteProject(id_proj){
    $.ajax({
      type: "DELETE",
      headers: {'X-CSRFToken': csrf},
      url: 'DeleteProjectCalcCabos/' + id_proj + '/',
      dataType: 'json',
      data: {},
      success: function (data){
          alert(data['return'])
      }
    });
}

function CopyProj(id_proj_copy){
    document.getElementById('transf_datas_proj').value = id_proj_copy
    DisabledAllCheckBoxProj(false, id_proj_copy)
    manipuling_modal_a1pro('Projeto Copiado', 'O projeto foi copiado para a área de transferencia, selecione em qual projeto gostaria de colar!!')
}

function PasteProj(id_proj_paste){
    var id_copy = document.getElementById('transf_datas_proj').value
    document.getElementById('transf_datas_proj').value=''
    $.ajax({
      type: "GET",
      headers: {'X-CSRFToken': csrf},
      url: 'CopyContentProjectCalcCabos/' + id_copy + '/' + id_proj_paste + '/',
      dataType: 'json',
      data: {},
      success: function (data){
          DisabledAllCheckBoxProj(true, null)
          manipuling_modal_a1pro('Colado!', data['return'])
      }
    });
}

function DisabledAllCheckBoxProj(disabled, value){
    var all_checkbox = document.querySelectorAll('[name="checkbox_selecao_proj"]')
    for(let i = 0; i < all_checkbox.length; i++){
        if(disabled === true){
            all_checkbox[i].disabled=disabled
            all_checkbox[i].checked = false
        }
        else{
            if(all_checkbox[i].value != value){
                all_checkbox[i].disabled=disabled
            }
        }
    }
}

function OnloadScreenProjectControl(){
    if(window.location.href === "http://127.0.0.1:8000/app/calc_cabos/projectcontrolcc/"){
        DisabledAllCheckBoxProj(true, null)
    }
}

function FilterProjProjectControl(nome_pojeto){
    var all_names_proj = document.querySelectorAll(".search_name_proj")
    for(let i = 0; i < all_names_proj.length; i++){
        let name_proj = all_names_proj[i].textContent
        if(name_proj.includes(nome_pojeto)){
            all_names_proj[i].parentElement.hidden = false
        }
        else{
            all_names_proj[i].parentElement.hidden = true
        }
    }
}

window.onload = OnloadScreenProjectControl()