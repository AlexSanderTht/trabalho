var LinhasRevisar = []

async function NovaRequisicao(id_sys_flex,sis_flex, rev)
{

    if (id_sys_flex) {  // Se existe ID para aquele sistema de flexibilidade
                    var Linhas = await GetDadosLinhaSistema(id_sys_flex)
                    console.log(Linhas)
                    var LinhasRevisar = []
                    if(rev == 0)
                    {
                        for(var i = 0; i < Linhas.length; i++)
                        {
                            LinhasRevisar.push({"IDLinha":Linhas[i].IDLinha, "Operacao": "Calculo Novo"})
                        }
                        AtualizarSistema(id_sys_flex,sis_flex, rev, LinhasRevisar)
                    }


    }
    else
    {
        return alert('Sistema não encontrado, revise os campos "Sistema" e "revisão"')
    }
}
function AtualizarSistema(id_sys_flex,sis_flex, rev, LinhasRevisar)
{
                    var isometrico = document.getElementById('arq-iso').value;
                    var arquivo_pd2c = document.getElementById('arq-pd2').value;
                    let observacao = document.getElementById('observacao').value;
                    let demanda = document.getElementById('demanda').value;
                    if (!(isometrico) || !(arquivo_pd2c))
                    {
                        return alert('Os Campos de arquivo são obrigatórios')
                    }
                     else
                     {
                        let nw_req = [id_sys_flex, isometrico, arquivo_pd2c, observacao, demanda, login];
                        let form = new FormData($("#form")[0]);
                        form.append("LinhasRevisar", JSON.stringify(LinhasRevisar))
                        $.ajax({
                            type: "POST",
                            url: "atualizar/",
                            dataType: 'json',
                            data: form,
                            contentType: false,
                            processData: false,

                        }).done(function (data){ alert(data['response']) })
                    }

}
async function GetDadosLinhaSistema(IDSistema){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/requisicao/RetornaLinhasSistema/",
      method: "GET",
      data: { ID: IDSistema }
    });

   return request;

}
