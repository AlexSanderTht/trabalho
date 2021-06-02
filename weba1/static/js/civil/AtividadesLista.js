var Usuario = "";
var TotalItens = 0;
$( document ).ready(function() {
       Usuario = $("#UsuarioCheck").html();
        $("#QtdAtividades").html("(0)")
//PegarIntegracoes(Usuario);

});

async function PegarIntegracoes(Usuario)
{
    var SemConcluidos = true;
    var Estudos = await RetornaEstudos(SemConcluidos);
    var Calculos = await RetornaCalculos(SemConcluidos);
    var Modelos = await RetornaModelos(SemConcluidos);
    var Documentos = await RetornaDocumentos(SemConcluidos);
    var Verificacoes = await RetornaVerificacoes(SemConcluidos);
    var ItensIntegracaoT = await RetornaItensIntegracao(SemConcluidos);
    var IntegracoesT = await RetornaIntegracoes(SemConcluidos);
    var StatusIntegracao = await RetornaStatusIntegracao();
    var Integracoes = [];
    var ItensIntegracao = [];
    if(SemConcluidos)
    {

         for(var i = 0; i < ItensIntegracaoT.length; i++)
        {
             var StatusIInt;
            for(var j = 0; j < StatusIntegracao.length; j++)
            {
                if(StatusIntegracao[j].id == ItensIntegracaoT[i].StatusIntegracao)
                {
                    StatusIInt = StatusIntegracao[j].Status;
                    break;
                }
            }
            if(StatusIInt == "Aguardando Resposta")
            {
                ItensIntegracao.push(ItensIntegracaoT[i]);
            }
        }
    }
    else
    {
        ItensIntegracao = ItensIntegracaoT;
    }
    if(SemConcluidos)
    {
        for(var i = 0; i < IntegracoesT.length; i++)
        {
            if(IntegracoesT[i].StatusAutomatico != "Integr. Aprovadas")
            {
                Integracoes.push(IntegracoesT[i]);
            }
        }
    }
    else
    {
        Integracoes = IntegracoesT;
    }

    TotalItens = Estudos.length + Calculos.length + Modelos.length + Documentos.length + Verificacoes.length + Integracoes.length + ItensIntegracao.length;

              $("#QtdAtividades").html("(" + TotalItens + ")")


}
async function RetornarAtividades(){
 let request;
      request = await $.ajax({
      url: "/RetornarTDAtividades/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaOSs(){
 let request;
      request = await $.ajax({
      url: "/RetornaOSs/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaStatusIntegracao(){
 let request;
      request = await $.ajax({
      url: "/RetornaStatusIntegracao/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaStatusVerificacao(){
 let request;
      request = await $.ajax({
      url: "/RetornarStatusVerificacoes/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaStatusDocumentos(){
 let request;
      request = await $.ajax({
      url: "/RetornarStatusDocumento/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaStatusModelos(){
 let request;
      request = await $.ajax({
      url: "/RetornarStatusModelo/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaStatusEstudos(){
 let request;
      request = await $.ajax({
      url: "/RetornarStatusEstudo/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaStatusCalculos(){
 let request;
      request = await $.ajax({
      url: "/RetornarStatusCalculo/",
      method: "GET",
      data: {}
    });

   return request;
}
async function RetornaIntegracoes(SemConcluidos){
 let request;
      request = await $.ajax({
      url: "/RetornaIntegracaoPorUsuario/",
      method: "GET",
      data: { Usuario: $("#UsuarioCheck").html(), SemConcluidos: SemConcluidos}
    });

   return request;
}
async function RetornaItensIntegracao(SemConcluidos){
 let request;
      request = await $.ajax({
      url: "/RetornaItensIntegracaoPorUsuario/",
      method: "GET",
      data: { Usuario: $("#UsuarioCheck").html(), SemConcluidos: SemConcluidos}
    });

   return request;
}
async function RetornaVerificacoes(SemConcluidos){
 let request;
      request = await $.ajax({
      url: "/RetornaVerificacoesPorUsuario/",
      method: "GET",
      data: { Usuario: $("#UsuarioCheck").html(), SemConcluidos: SemConcluidos}
    });

   return request;
}
async function RetornaDocumentos(SemConcluidos){
 let request;
      request = await $.ajax({
      url: "/RetornaDocumentosPorUsuario/",
      method: "GET",
      data: { Usuario: $("#UsuarioCheck").html(), SemConcluidos: SemConcluidos}
    });

   return request;
}

async function RetornaEstudos(SemConcluidos){
 let request;
      request = await $.ajax({
      url: "/RetornaEstudosPorUsuario/",
      method: "GET",
      data: { Usuario: $("#UsuarioCheck").html(), SemConcluidos: SemConcluidos}
    });

   return request;
}
async function RetornaCalculos(SemConcluidos){
 let request;
      request = await $.ajax({
      url: "/RetornaCalculosPorUsuario/",
      method: "GET",
      data: { Usuario: $("#UsuarioCheck").html(), SemConcluidos: SemConcluidos}
    });

   return request;
}
async function RetornaModelos(SemConcluidos){
 let request;
      request = await $.ajax({
      url: "/RetornaModelosPorUsuario/",
      method: "GET",
      data: { Usuario: $("#UsuarioCheck").html(), SemConcluidos: SemConcluidos}
    });

   return request;
}