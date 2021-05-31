
var InfoSistemas = []
window.onload = async function() {
 InfoSistemas = await GetInfoImports();
 console.log(InfoSistemas);
};

async function GetInfoImports(){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/PesquisarSistemas/PesquisarSistema/",
      method: "GET",
      data: { os: '*', sistema: '*' }
    });

   return request;

}
