
var InfoSistemas = []
window.onload = async function() {
 InfoSistemas = await GetInfoImports();
 PreencherOS();
};
function PreencherOS()
{
    var OSs = [];
    for(var i = 0; i < InfoSistemas.length; i++)
    {
        if(!OSs.includes(InfoSistemas[i].os))
        {
            OSs.push(InfoSistemas[i].os);
        }
    }
      var o = new Option("---------", "");
                  $(o).html("---------");
                  $("#SelectOS").append(o);
    OSs.sort();
    for(var i = 0; i < OSs.length; i++)
    {
         var o = new Option(OSs[i]);
                          $(o).html(OSs[i]);
                           $("#SelectOS").append(o);

    }

}
async function GetInfoImports(){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/PesquisarSistemas/PesquisarSistema/",
      method: "GET",
      data: { os: '*', sistema: '*' }
    });

   return request;

}
