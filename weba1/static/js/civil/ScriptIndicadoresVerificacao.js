var Usuarios;
$( document ).ready(function() {

});
document.addEventListener("DOMContentLoaded", async function(){
    Usuarios = await PegarUsuarios()
    document.getElementById("SelectOS").removeAttribute("disabled");
});
$('#SelectOS').change(function() {
 SelectOSChanged();
});
async function SelectOSChanged()
{
    $("#loaderProgresso").show();


    $("#loaderProgresso").hide();
}
$('#Disciplinas').change(function() {
CheckSelections();

});
$('#TipoVerifica').change(function() {
    CheckSelections();

});
function PreencherSelectLVES(Disciplina, TipoVerifica){

  var Disc = $("#Disciplinas option:selected").text();
    var Tip = $("#TipoVerifica option:selected").text();
    var DataReturn = [];
    var request = $.ajax({
      url: "/app/civil/RetornarLVEVerificacao/",
      method: "GET",
      data: { Disciplina : Disc, TipoVerifica: Tip }
    });

    request.done(function( dt ) {

                $("#ListaAutoVerificacoes").empty();
             var o = new Option("---------", "");
                  $(o).html("---------");
                  $("#ListaAutoVerificacoes").append(o);
              dt.forEach((Sist) => {
                    var o = new Option(Sist.Titulo, Sist.id);
                          $(o).html(Sist.CodigoDocumento + " - " + Sist.Titulo);
                           $("#ListaAutoVerificacoes").append(o);
                     })
    });

    request.fail(function( jqXHR, textStatus ) {
      console.log( "Request failed: " + textStatus );
    });


}
const checkbox = document.getElementById('TodasAsDatas')

checkbox.addEventListener('change', (event) => {
  if (event.currentTarget.checked) {
    document.getElementById("DataFrom").removeAttribute("disabled");
    document.getElementById("DataTo").removeAttribute("disabled");
  } else {
       document.getElementById("DataFrom").setAttribute("disabled", "disabled");
           document.getElementById("DataTo").setAttribute("disabled", "disabled");
  }
})
 function ValidarData(element) {
        var date = Date.parse(element.value.toString());
        if (isNaN(date))
            return null
        else
            return date
    }
function Buscar()
{
    var LVE = $("#ListaAutoVerificacoes option:selected").text();
    var OS = $("#SelectOS option:selected").text();
    var TodasASDatas = false;
    var DatasValidas = false;
    const cb = document.getElementById('TodasAsDatas');
    if(cb.checked)
    {
        TodasASDatas = false;
        DatasValidas = false;
        const DataFrom = document.getElementById('DataFrom');
        const DataTo = document.getElementById('DataTo');
        var dataFrom = ValidarData(DataFrom)
        var dataTo = ValidarData(DataTo)
        if(dataFrom == null || dataTo == null)
        {
            var HTML = `<div class="alert alert-danger" role="alert">
              Utilize datas válidas!
            </div>`;
             $("#error-Data").html(HTML);
             DatasValidas = false;
        }
        else
        {
          $("#error-Data").html("");
          DatasValidas = true;
        }
    }
    else
    {
        TodasASDatas = true;
        DatasValidas = true;
        $("#error-Data").html("");
    }
    if(LVE == "---------")
    {
        var HTML = `<div class="alert alert-danger" role="alert">
          Selecione uma LVE!
        </div>`;
        $("#error-LVE").html(HTML);
    }
    else
    {
        $("#error-LVE").html("");
    }
    if(OS == "---------")
    {
        var HTML = `<div class="alert alert-danger" role="alert">
          Selecione uma OS!
        </div>`;
        $("#error-OS").html(HTML);
    }
    else
    {
        $("#error-OS").html("");
    }

    if(DatasValidas && LVE != "---------" && OS != "---------")
    {
        alert("Validações OK!")
    }
}
function CheckSelections()
{
    var Disciplina = $("#Disciplinas option:selected").text();
    var TipoVerifica = $("#TipoVerifica option:selected").text();
     $("#ListaAutoVerificacoes").empty();
    if(Disciplina != "---------" && TipoVerifica != "---------")
    {
        PreencherSelectLVES(Disciplina, TipoVerifica);
    }
    else
    {
      $("#ListaAutoVerificacoes").empty();
      var o = new Option("---------", "");
      $(o).html("---------");
      $("#ListaAutoVerificacoes").append(o);
    }
}
async function PegarUsuarios(){

    let request;
      request = await $.ajax({
      url: "/app/civil/RetornarUsuariosLista/",
      method: "GET",
      data: { }
    });

   return request;
}

async function RetornarTodasAtividadesOS(IDOS){

    let request;
      request = await $.ajax({
      url: "/app/civil/RetornarAtividadesPorOSeUsuario/",
      method: "GET",
      data: {"OS": IDOS, "Usuario": "Todos" }
    });

   return request;
}
$(function() {


    // This function gets cookie with a given name
    function getCookie(name) {
        var cookieValue = null;
        if (document.cookie && document.cookie != '') {
            var cookies = document.cookie.split(';');
            for (var i = 0; i < cookies.length; i++) {
                var cookie = jQuery.trim(cookies[i]);
                // Does this cookie string begin with the name we want?
                if (cookie.substring(0, name.length + 1) == (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    var csrftoken = getCookie('csrftoken');

    /*
    The functions below will create a header with csrftoken
    */

    function csrfSafeMethod(method) {
        // these HTTP methods do not require CSRF protection
        return (/^(GET|HEAD|OPTIONS|TRACE)$/.test(method));
    }
    function sameOrigin(url) {
        // test that a given url is a same-origin URL
        // url could be relative or scheme relative or absolute
        var host = document.location.host; // host + port
        var protocol = document.location.protocol;
        var sr_origin = '//' + host;
        var origin = protocol + sr_origin;
        // Allow absolute or scheme relative URLs to same origin
        return (url == origin || url.slice(0, origin.length + 1) == origin + '/') ||
            (url == sr_origin || url.slice(0, sr_origin.length + 1) == sr_origin + '/') ||
            // or any other URL that isn't scheme relative or absolute i.e relative.
            !(/^(\/\/|http:|https:).*/.test(url));
    }

    $.ajaxSetup({
        beforeSend: function(xhr, settings) {
            if (!csrfSafeMethod(settings.type) && sameOrigin(settings.url)) {
                // Send the token to same-origin, relative URLs only.
                // Send the token only if the method warrants CSRF protection
                // Using the CSRFToken value acquired earlier
                xhr.setRequestHeader("X-CSRFToken", csrftoken);
            }
        }
    });

});
function sortByKey(array, key) {
    return array.sort(function(a, b) {
        var x = a[key]; var y = b[key];
        return ((x < y) ? -1 : ((x > y) ? 1 : 0));
    });
}