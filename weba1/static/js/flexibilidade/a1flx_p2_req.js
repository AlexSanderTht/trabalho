var LinhasRevisar = []
var IDSys;
var SisFlex;
var RevA;
var IDAtual;

async function NovaRequisicao(id_sys_flex,sis_flex, rev)
{

    if(IDAtual != id_sys_flex)
    {
        LinhasRevisar = []
    }
    IDAtual= id_sys_flex
    IDSys = id_sys_flex;
    SisFlex = sis_flex;
    RevA = rev;
    if (id_sys_flex) // Se existe ID para aquele sistema de flexibilidade
    {
        var Linhas = await GetDadosLinhaSistema(id_sys_flex)
        console.log(Linhas)
        if(rev == 0)
        {
            LinhasRevisar = []
            for(var i = 0; i < Linhas.length; i++)
            {
                LinhasRevisar.push({"IDLinha":Linhas[i].IDLinha, "Operacao": "Calculo Novo"})
            }
            await AtualizarSistema(id_sys_flex,sis_flex, rev, LinhasRevisar)
        }
        else
        {
            if($( "#TabelaLinhasDoSistema" ).html() != "")
            {
                $('#TabelaLinhasDoSistema').DataTable().clear().destroy(false);
                $('#TabelaLinhasDoSistema').empty();
                $("#TabelaLinhasDoSistema tbody").empty();
                $("#TabelaLinhasDoSistema thead").empty();
            }
            var ListaDeLinhas = [];
             if(LinhasRevisar.length > 0)
             {
                for(var i = 0; i < LinhasRevisar.length; i++)
                 {
                    var CheckBox;
                    if(LinhasRevisar[i].Operacao == "Revisar Linha")
                    {
                        CheckBox = `<input type="checkbox" class="CheckLinhas" data-id-Linha="${LinhasRevisar[i].IDLinha}" checked>`
                    }
                    else
                    {
                        CheckBox = `<input type="checkbox" class="CheckLinhas" data-id-Linha="${LinhasRevisar[i].IDLinha}">`
                    }
                    ListaDeLinhas.push([LinhasRevisar[i].TagLinha, CheckBox]);

                 }
             }
             else
             {
                 for(var i = 0; i < Linhas.length; i++)
                 {
                    var CheckBox = `<input type="checkbox" class="CheckLinhas" data-id-Linha="${Linhas[i].IDLinha}">`
                    ListaDeLinhas.push([Linhas[i].Tag, CheckBox]);

                 }
             }
            $('#TabelaLinhasDoSistema').DataTable( {
                data: ListaDeLinhas,
                "autoWidth": false,
                 "columnDefs": [
                    { "width": "20%", "targets": 1 }
                  ],
                columns: [
                    { title: "Tag" },
                    { title: "Selecionar", width: "50px" },

                ],
                columnDefs: [
                    // Center align the header content of column 1
                   { className: "dt-center", targets: [ 0, 1 ] },

                ],
                   "lengthMenu": [[10, 25, 50, -1], [10, 25, 50, "Tudo"]],
                 "pageLength": 10,
                      "language": {
                  "emptyTable": "Nenhuma Linha Encontrada.",
                  "zeroRecords": "Nenhuma Linha Encontrada.",
                  "search": "Pesquisar",
                    "paginate": {
                    "first":      "Primeira",
                    "last":       "Última",
                    "next":       "Próxima",
                    "previous":   "Anterior",

                    },
                    "lengthMenu":     "Mostrar _MENU_ ",
                      "info":           "Mostrando _START_ à _END_ de _TOTAL_",
                      "infoEmpty":      "Sem linhas",
                      "infoFiltered":   "(de _MAX_)",
                }


                } );
                table = $('#TabelaLinhasDoSistema').DataTable();
                $('#button').click( function () {
                    table.row('.selected').remove().draw( false );
                } );

                var Els = document.getElementsByName("TabelaLinhasDoSistema_length");
                for(var i = 0; i < Els.length; i++)
                {
                    Els[i].style.width = "75px"
                }

            $("#ModalSelecionarLinhas").modal("show")
        }


    }
    else
    {
        return alert('Sistema não encontrado, revise os campos "Sistema" e "revisão"')
    }

}
async function AtualizarSistemaLinhasFiltradas()
{
    var id_sys_flex = IDSys;
    var sis_flex = SisFlex;
    var rev = RevA;
    LinhasRevisar = []

    var LinhasSelect = document.getElementsByClassName("CheckLinhas")
    var tableLinhas = $('#TabelaLinhasDoSistema').DataTable();
    tableLinhas.rows().every(function(index, element) {
      var row = $(this.node());
      var LinhaTag = row.find('td').eq(0)[0].innerText;
      var statusElement = row.find('td').eq(1); // Index 6 - the 7th column in the table
      //console.log(statusElement[0].firstChild)
      var isChecked = statusElement[0].firstChild.checked;
      var IDLinha = statusElement[0].firstChild.getAttribute('data-id-linha')
      if(isChecked == true)
      {
         LinhasRevisar.push({"TagLinha":LinhaTag, "IDLinha":IDLinha, "Operacao": "Revisar Linha"})
      }
      else
      {
         LinhasRevisar.push({"TagLinha":LinhaTag, "IDLinha":IDLinha, "Operacao": "Sem Alterações"})
      }
    });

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
                        await $.ajax({
                            type: "POST",
                            url: "atualizar/",
                            dataType: 'json',
                            data: form,
                            contentType: false,
                            processData: false,

                        }).done(function (data){ alert(data['response']) })
                    }

}
async function AtualizarSistema(id_sys_flex,sis_flex, rev, LinhasRevisar)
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
                        await $.ajax({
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
