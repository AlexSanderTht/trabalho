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
    console.log(nome_proj)
    if(nome_proj!==null){
        $.ajax({
          type: "POST",
          headers: {'X-CSRFToken': csrf},
          url: window.location.href,
          dataType: 'json',
          data: {'nome_projeto': nome_proj},
          success: function (data){
              setTimeout(()=>{
                  alert(data['return'])
                  document.location.reload(true)}, 1500)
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
      success: function (data) {
          setTimeout(()=>{
              alert(data['return'])
              window.location.reload(true)},1500)
      },
    });
}

function OcultarProj(id_proj){
    console.log(id_proj)
    $.ajax({
      type: "POST",
      headers: {'X-CSRFToken': csrf},
      url: 'HideProjectCalcCabos/' + id_proj + '/',
      dataType: 'json',
      data: {},
      success: function (data){
          document.location.reload(true)
      },
    });
}


function CopyProj(id_proj_copy){
    let background = document.querySelectorAll(".bg_blue_rgb")

    // Caso selecionado outro item remove a cor e fundo azul do icone selecionado anteriormente.
    if (background.length > 0) {
        for(let i = 0; i < background.length; i++) {
            background[i].children[3].children[0].classList.remove('text-primary')
            background[i].children[3].children[0].classList.add('text-secondary')
            background[i].classList.remove('bg_blue_rgb')
        }
    }
    // Pega o nome do projeto selecionado
    let name_proj = $('#'+id_proj_copy)[0].children[1].innerHTML

    // Remove a cor padrão do icone e adiciona a cor azul ao fundo e ao icone selecionado
    $('#'+id_proj_copy)[0].children[3].children[0].classList.remove('text-secondary')
    $('#'+id_proj_copy)[0].children[3].children[0].classList.add('text-primary')
    $('#'+id_proj_copy)[0].classList.add('bg_blue_rgb')

    // passa valor do id para campo input para salvar e usaar posteriormente
    document.getElementById('transf_datas_proj').value=id_proj_copy

    manipuling_modal_a1pro('Projeto ' + name_proj + ' Copiado', 'Selecione em qual projeto gostaria de colar!!')
}

function PasteProj(id_proj_paste){
    let background = document.querySelectorAll(".bg_green_rgb")

    // Caso selecionado outro item remove a cor e fundo azul do icone selecionado anteriormente.
    if (background.length > 0) {
        for(let i = 0; i < background.length; i++) {
            background[i].children[4].children[0].classList.add('text-secondary')
            background[i].children[4].children[0].classList.remove('text-success')
            background[i].classList.remove('bg_green_rgb')
        }
    }
    // Remove a cor padrão do icone e adiciona a cor azul ao fundo e ao icone selecionado
    $('#'+id_proj_paste)[0].children[4].children[0].classList.remove('text-secondary')
    $('#'+id_proj_paste)[0].children[4].children[0].classList.add('text-success')
    $('#'+id_proj_paste)[0].classList.add('bg_green_rgb')

    var id_copy = document.getElementById('transf_datas_proj').value
    document.getElementById('transf_datas_proj').value=''
    $.ajax({
      type: "GET",
      headers: {'X-CSRFToken': csrf},
      url: 'CopyContentProjectCalcCabos/' + id_copy + '/' + id_proj_paste + '/',
      dataType: 'json',
      data: {},
      success: function (data){
          // DisabledAllCheckBoxProj(true, null)
          manipuling_modal_a1pro('Colado!', data['return'])
          window.location.reload(true)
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
    console.log(nome_pojeto)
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

$(document).ready(function () {
    let table_proj = $('#TableProjectCalc').DataTable({
        "sDom": "<'row'<'col-sm-12 col-lg-2 offset-lg-10 align-self-end form-inline my-2'l><'d-none'Bf>>" +
                    "<'row'<'col-sm-12 col-lg-12'tr>>" +
                    "<'row mt-2'<'col-sm-12 col-lg-5 text-right'i><'col-sm-12 col-lg-7'p>>",
        "scrollY":    "475px",
        "scrollCollapse": true,
        "paging": true,
        "bFilter": false,
        "language": {
            "showing": 'Exibir',
            "emptyTable": "Nenhum Arquivo Encontrado.",
            "paginate": {
                "first":      "Primeiro",
                "last":       "Último",
                "next":       "Próximo",
                "previous":   "Anterior"
            },
            "info": "Exibindo de _START_ a _END_ de _TOTAL_ entradas",
            "lengthMenu": "Exibir: _MENU_",
        },

    });
    table_proj.column().order().draw()
    $('div.dataTables_length').addClass('d-flex justify-content-end')
    $('div.dataTables_length select').addClass('ml-2')
    $('div.dataTables_scrollBody').addClass('overflow_firefox overflow_chrome')
    $('div.dataTables_scrollHeadInner table').addClass('mb-0')
});

window.onload = OnloadScreenProjectControl()