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