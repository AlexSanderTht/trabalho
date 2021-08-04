var tf;
var OS = "";
var Areas = []
var TextoEmBranco = "(Em Branco)";
var LinhasOS = []
var AreasSelecionadas = []
var Statuses = []
var SistemasOS = []
var WorkSystemFlex = []
var SystemFlexTime = []
var HourPersonFlex = []
var Person = []
window.onload = async function() {

    OS = $("#OS").html();
    //var Pipes = await GetPipesFlex();
    //var Sistemas = await GetSistemasFlex();
    LinhasOS = await GetLinhasOS(OS)
    SistemasOS = await GetSistemasOS(OS)
    Statuses = await GetStatuses();
    SystemFlexTime = await GetSystemFlexTimeOS(OS)
    WorkSystemFlex = await GetWorkSystemFlexOS(OS)
    HourPersonFlex = await GetHourPersonFlexOS(OS)
    Person = await GetPersons()
    //console.log(LinhasOS)
    //console.log(Statuses)
    CriarTabelaStatusLinhas();
    PreencherDados();
    PreencherFiltroArea(LinhasOS);
    //console.log(Pipes)
    //CriarPlanilhaSistemas(Sistemas);
    //CriarPlanilhaLinhas(Pipes);
    $("#loaderGERAL").hide();
    $("#PaginaToda").show();

};
function RetornaSistema(Linha)
{
    for(var i= 0; i < SistemasOS.length; i++)
    {
        if(SistemasOS[i].tb_sf_id == Linha.tb_pf_id_sf)
        {
            return SistemasOS[i].tb_sf_name
        }
    }
}
function PreencherDados()
{
 $("#loaderFiltros").show();
    var QtdLinhasF0 = 0;
    var QtdLinhasF1 = 0;
    var QtdLinhasF1R = 0;
    var QtdLinhasF2 = 0;
    var QtdLinhasF3 = 0;
    var QtdLinhasF4 = 0;
    var StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4;
    var LinhasFiltradas = []
    for(var i = 0; i < Statuses.length; i++)
    {
        if(Statuses[i].tb_st_id_disc == 3 && Statuses[i].tb_st_work_status=="Aguardando Tubulação (F0)")
        {
            StatusF0 = Statuses[i];
        }
        else if(Statuses[i].tb_st_id_disc == 3 && Statuses[i].tb_st_work_status=="Liberado para cálculo (F1)")
        {
            StatusF1 = Statuses[i];
        }
        else if(Statuses[i].tb_st_id_disc == 3 && Statuses[i].tb_st_work_status=="Para revisão (F1.1)")
        {
            StatusF1R = Statuses[i];
        }
        else if(Statuses[i].tb_st_id_disc == 3 && Statuses[i].tb_st_work_status=="Em análise (F2)")
        {
            StatusF2 = Statuses[i];
        }
        else if(Statuses[i].tb_st_id_disc == 3 && Statuses[i].tb_st_work_status=="Calculado (F3)")
        {
            StatusF3 = Statuses[i];
        }
         else if(Statuses[i].tb_st_id_disc == 3 && Statuses[i].tb_st_work_status=="Tubulação ajustada (F4)")
        {
            StatusF4 = Statuses[i];
        }
    }
    var SistemasFiltro = []
    if(AreasSelecionadas.length == 0)
    {
        for(var i = 0;i < LinhasOS.length; i++)
        {
            Sistema = RetornaSistema(LinhasOS[i])
            LinhasFiltradas.push(LinhasOS[i])
            if(!SistemasFiltro.includes(Sistema)) SistemasFiltro.push(Sistema);
            if(LinhasOS[i].tb_pf_id_st == StatusF0.tb_st_id) QtdLinhasF0++;
            if(LinhasOS[i].tb_pf_id_st == StatusF1.tb_st_id) QtdLinhasF1++;
            if(LinhasOS[i].tb_pf_id_st == StatusF1R.tb_st_id) QtdLinhasF1R++;
            if(LinhasOS[i].tb_pf_id_st == StatusF2.tb_st_id) QtdLinhasF2++;
            if(LinhasOS[i].tb_pf_id_st == StatusF3.tb_st_id) QtdLinhasF3++;
            if(LinhasOS[i].tb_pf_id_st == StatusF4.tb_st_id) QtdLinhasF4++;

        }
    }
    else
    {
        for(var i = 0;i < LinhasOS.length; i++)
        {
            if(AreasSelecionadas.includes(LinhasOS[i].tb_pf_area) || (!LinhasOS[i].tb_pf_area) && AreasSelecionadas.includes(TextoEmBranco))
            {
                Sistema = RetornaSistema(LinhasOS[i])
                LinhasFiltradas.push(LinhasOS[i])
                if(!SistemasFiltro.includes(Sistema)) SistemasFiltro.push(Sistema);
                if(LinhasOS[i].tb_pf_id_st == StatusF0.tb_st_id) QtdLinhasF0++;
                if(LinhasOS[i].tb_pf_id_st == StatusF1.tb_st_id) QtdLinhasF1++;
                if(LinhasOS[i].tb_pf_id_st == StatusF1R.tb_st_id) QtdLinhasF1R++;
                if(LinhasOS[i].tb_pf_id_st == StatusF2.tb_st_id) QtdLinhasF2++;
                if(LinhasOS[i].tb_pf_id_st == StatusF3.tb_st_id) QtdLinhasF3++;
                if(LinhasOS[i].tb_pf_id_st == StatusF4.tb_st_id) QtdLinhasF4++;
            }
        }
    }
    PreencherTabelaStatusLinhas(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4);
    PreencherGraficoProgresso(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4);
    CriarGraficoHorasLinhaRev(SistemasFiltro, StatusF3, StatusF4)
    CriarTabelaDetalhesSistemas(SistemasFiltro, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
    CriarListaLinhas(LinhasFiltradas, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
     $("#LinCalculadas").html(QtdLinhasF3 + QtdLinhasF4)
    $("#QtdTotLinhas").html(QtdLinhasF0 + QtdLinhasF1 + QtdLinhasF1R + QtdLinhasF2)
     $("#loaderFiltros").hide();
}
function RetornaStatus(ID)
{
    for(var i = 0; i < Statuses.length; i++)
    {
        if(Statuses[i].tb_st_id == ID)
        {
            return Statuses[i];
        }

    }
    return null
}
function CriarListaLinhas(Pipes, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
{
        var TabLinhas = document.getElementById("TabelaLinhas");
        TabLinhas.innerHTML = "";
    var myTableDiv = document.getElementById("TabelaLinhas");
        var fieldTitles = ["Sistema", "Linha", "Remark", "Status", "Area"  ]
        var table = document.createElement('TABLE');
        table.id = "TabelaLinhasT";
         table.classList.add("TabelaFlex");
        let thead = document.createElement('thead');
        let thr = document.createElement('tr');
        fieldTitles.forEach((fieldTitle) => {
            let th = document.createElement('th');
            th.appendChild(document.createTextNode(fieldTitle));
            thr.appendChild(th);
        });
        thead.appendChild(thr);
        table.appendChild(thead);
        var tableBody = document.createElement('TBODY');
        tableBody.classList.add("tbodyTab")
        table.appendChild(tableBody);
        tableBody.setAttribute("style", "max-height: 380px; overflow-y: scroll;");
        //console.log(Pipes)
        for (var i = 0; i < Pipes.length; i++)
        {
            var tr = document.createElement('TR');
            var Sistema = RetornaSistema(Pipes[i])
            tableBody.appendChild(tr);
              tr.onmouseover = function() {
                       this.style.backgroundColor = "#FF9A0080";
                    }
                    tr.onmouseleave = function() {
                       this.style.backgroundColor = 'white';
                    }

                var tdSistema = document.createElement('TD');
                if(Sistema)
                {
                    tdSistema.appendChild(document.createTextNode(Sistema));
                }
                else
                {
                    tdSistema.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdSistema);

                var tdLinha = document.createElement('TD');
                if(Pipes[i].tb_pf_tag_flex)
                {
                    tdLinha.appendChild(document.createTextNode(Pipes[i].tb_pf_tag_flex));
                }
                else
                {
                    tdLinha.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdLinha);

                var tdRemark = document.createElement('TD');
                if(Pipes[i].tb_pf_remark)
                {
                    tdRemark.appendChild(document.createTextNode(Pipes[i].tb_pf_remark));
                }
                else
                {
                    tdRemark.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdRemark);

                var Status = RetornaStatus(Pipes[i].tb_pf_id_st)
                var tdStatus = document.createElement('TD');
                if(Status)
                {
                    tdStatus.appendChild(document.createTextNode(Status.tb_st_work_status));
                }
                else
                {
                    tdStatus.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdStatus);

                var tdArea = document.createElement('TD');
                if(Pipes[i].tb_pf_area)
                {
                    tdArea.appendChild(document.createTextNode(Pipes[i].tb_pf_area));
                }
                else
                {
                    tdArea.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdArea);

          //  tr.addEventListener("mouseout", RestoreBackgroundColor(tr));

           /* Object.keys(Pipes[i]).forEach(e =>{
                  var td = document.createElement('TD');
                  //td.width = '75';

                  if(Pipes[i][e])
                  {
                      td.appendChild(document.createTextNode(Pipes[i][e]));
                    tr.appendChild(td);
                  }
                  else
                  {
                      td.appendChild(document.createTextNode(""));
                  tr.appendChild(td);
                  }
            })*/
        }
        myTableDiv.appendChild(table);
            $('#TabelaLinhasT').excelTableFilter({captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' }});

}
function CriarTabelaDetalhesSistemas(SistemasFiltro, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
{
    $("#TabelaSistemas").html("")
    var SistemasFiltroRevisoes = []
    for(var i = 0; i < SistemasOS.length; i++)
    {
        if(SistemasFiltro.includes(SistemasOS[i].tb_sf_name))
        {
            SistemasFiltroRevisoes.push(SistemasOS[i])
        }
    }
    SistemasFiltroRevisoes.sort(function (a, b) {
    let x = a.tb_sf_name.toUpperCase(),
        y = b.tb_sf_name.toUpperCase();
    return x == y ? 0 : x > y ? 1 : -1;
    });
    var DadosDetalhesSistemas = []
    for(var i = 0; i < SistemasFiltroRevisoes.length; i++)
    {
        var WorkSysFlex = RetornaDadosWorkSystem(SistemasFiltroRevisoes[i])
        if(WorkSysFlex)
        {
            var NomeSistema = SistemasFiltroRevisoes[i].tb_sf_name;
            var Rev = SistemasFiltroRevisoes[i].tb_sf_rev;
            var QtdLinhas = WorkSysFlex.tb_wsf_total_lines
            var QtdLinhasCalculadas = WorkSysFlex.tb_wsf_calc_lines
            var RespProjetista = RetornaInicialUser(WorkSysFlex.tb_wsf_id_per_request)
            var RespFlex = RetornaInicialUser(WorkSysFlex.tb_wsf_id_per_resp_analyze)
            var Retrabalho = WorkSysFlex.tb_wsf_rework
            var Datas = RetornaDataStatusEHoras(SistemasFiltroRevisoes[i], StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
            var StatusAtual = StatusF0.tb_st_work_status
            var DataF1 = null;
            var DataF2 = null;
            var DataF3 = null;
            var DataF4 = null;
            if(Datas[0] != null)
            {
                DataF1 = Datas[0]
                StatusAtual = StatusF1.tb_st_work_status
            }
            if(Datas[1] != null)
            {
                DataF1 = Datas[1]
                StatusAtual = StatusF1R.tb_st_work_status
            }
              if(Datas[2] != null)
            {
                DataF2 = Datas[2]
                StatusAtual = StatusF2.tb_st_work_status
            }
               if(Datas[3] != null)
            {
                DataF3 = Datas[3]
                StatusAtual = StatusF3.tb_st_work_status
            }
               if(Datas[4] != null)
            {
                DataF4 = Datas[4]
                StatusAtual = StatusF4.tb_st_work_status
            }
            var Horas= RetornaHorasSistema(SistemasFiltroRevisoes[i])
            var Conexao = WorkSysFlex.tb_wsf_conn_sf
            var Link = WorkSysFlex.tb_wsf_link
            DadosDetalhesSistemas.push({
                "Sistema": NomeSistema,
                "Revisao": Rev,
                "QtdLinhasTot": QtdLinhas,
                "QtdLinhasCalc":QtdLinhasCalculadas,
                "RespProj": RespProjetista,
                "RespFlex": RespFlex,
                "Retrabalho":Retrabalho,
                "DataF1": DataF1,
                "DataF2": DataF2,
                "DataF3": DataF3,
                "DataF4": DataF4,
                "StatusAtual": StatusAtual,
                "Horas": Horas,
                "Conexao": Conexao,
                "Link": Link})
           }
    }
    var myTableDiv = document.getElementById("TabelaSistemas");
        var fieldTitles = ["Sistema", "Revisão", "Qtd Linhas", "Qtd Linhas Calculadas", "Resp. Projetista", "Resp. Flex.", "Retrabalho",
           "Liberado (F1)", "Em Análise (F2)", "Calculado (F3)", "Ajustado (F4)","Status Atual",  "Horas Totais",  "Conexão","Link"  ]
        var table = document.createElement('TABLE');
        table.border = '0.1';
        table.id = "TabelaSistemasT";
        table.classList.add("TabelaFlex");
        table.setAttribute("style", "max-height: 400px;");
        let thead = document.createElement('thead');
        let thr = document.createElement('tr');
        fieldTitles.forEach((fieldTitle) => {
            let th = document.createElement('th');
            th.appendChild(document.createTextNode(fieldTitle));
            thr.appendChild(th);
        });
        thead.appendChild(thr);
        table.appendChild(thead);
        var tableBody = document.createElement('TBODY');
        tableBody.classList.add("tbodyTab")
        table.appendChild(tableBody);

        for (var i = 0; i < DadosDetalhesSistemas.length; i++)
        {

            var tr = document.createElement('TR');
            tableBody.appendChild(tr);
              tr.onmouseover = function() {
                       this.style.backgroundColor = "#FF9A0080";
                    }
                    tr.onmouseleave = function() {
                       this.style.backgroundColor = 'white';
                    }
/*                     "Sistema": NomeSistema,
                "Revisao": Rev,
                "QtdLinhasTot": QtdLinhas,
                "QtdLinhasCalc":QtdLinhasCalculadas,
                "RespProj": RespProjetista,
                "RespFlex": RespFlex,
                "Retrabalho":Retrabalho,
                "DataF1": DataF1,
                "DataF2": DataF2,
                "DataF3": DataF3,
                "DataF4": DataF4,
                "StatusAtual": StatusAtual,
                "Horas": Horas,
                "Conexao": Conexao,
                "Link": Link})*/

                var tdSistema = document.createElement('TD');
                tdSistema.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["Sistema"]));
                tr.appendChild(tdSistema);

                var tdRevisao = document.createElement('TD');
                tdRevisao.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["Revisao"]));
                tr.appendChild(tdRevisao);

                var tdQtdLinhasTot = document.createElement('TD');
                tdQtdLinhasTot.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["QtdLinhasTot"]));
                tr.appendChild(tdQtdLinhasTot);

                var tdQtdLinhasCalc = document.createElement('TD');
                tdQtdLinhasCalc.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["QtdLinhasCalc"]));
                tr.appendChild(tdQtdLinhasCalc);

                var tdRespProjetista = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["RespProj"])
                {
                    tdRespProjetista.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["RespProj"]));
                }
                else
                {
                    tdRespProjetista.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdRespProjetista);
                
                var tdRespFlex = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["RespFlex"])
                {
                    tdRespFlex.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["RespFlex"]));
                }
                else
                {
                    tdRespFlex.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdRespFlex);
                
                var tdRetrabalho = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["Retrabalho"])
                {
                    tdRetrabalho.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["Retrabalho"]));
                }
                else
                {
                    tdRetrabalho.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdRetrabalho);
                
                 var tdDataF1 = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["DataF1"])
                {
                    var Data = new Date(DadosDetalhesSistemas[i]["DataF1"])
                    var DataFormatada = Data.getDate() + '/' + (Data.getMonth()+1) + "/" + Data.getFullYear()
                    tdDataF1.appendChild(document.createTextNode(DataFormatada));
                }
                else
                {
                    tdDataF1.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdDataF1);
                
                  var tdDataF2 = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["DataF2"])
                {
                    var Data = new Date(DadosDetalhesSistemas[i]["DataF2"])
                    var DataFormatada = Data.getDate() + '/' + (Data.getMonth()+1) + "/" + Data.getFullYear()
                    tdDataF2.appendChild(document.createTextNode(DataFormatada));
                }
                else
                {
                    tdDataF2.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdDataF2);
                
                  var tdDataF3 = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["DataF3"])
                {
                   var Data = new Date(DadosDetalhesSistemas[i]["DataF3"])
                    var DataFormatada = Data.getDate() + '/' + (Data.getMonth()+1) + "/" + Data.getFullYear()
                    tdDataF3.appendChild(document.createTextNode(DataFormatada));
                }
                else
                {
                    tdDataF3.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdDataF3);
                
                  var tdDataF4 = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["DataF4"])
                {
                    var Data = new Date(DadosDetalhesSistemas[i]["DataF4"])
                    var DataFormatada = Data.getDate() + '/' + (Data.getMonth()+1) + "/" + Data.getFullYear()
                    tdDataF4.appendChild(document.createTextNode(DataFormatada));
                }
                else
                {
                    tdDataF4.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdDataF4);

                var tdStatusAtual = document.createElement('TD');
                tdStatusAtual.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["StatusAtual"]));
                tr.appendChild(tdStatusAtual);

                var tdHoras = document.createElement('TD');
                tdHoras.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["Horas"]));
                tr.appendChild(tdHoras);

                  var tdConexao = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["Conexao"])
                {
                    tdConexao.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["Conexao"]));
                }
                else
                {
                    tdConexao.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdConexao);

                   var tdLink = document.createElement('TD');
                if(DadosDetalhesSistemas[i]["Link"])
                {
                    tdLink.appendChild(document.createTextNode(DadosDetalhesSistemas[i]["Link"]));
                }
                else
                {
                    tdLink.appendChild(document.createTextNode(''));
                }
                tr.appendChild(tdLink);

            /*Object.keys(DadosDetalhesSistemas[i]).forEach(e =>{
                  var td = document.createElement('TD');
                  //td.width = '75';
                  td.appendChild(document.createTextNode(DadosDetalhesSistemas[i][e]));
                  tr.appendChild(td);
            })*/
        }
        myTableDiv.appendChild(table);


 $('#TabelaSistemasT').excelTableFilter({captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' }});
     InicializarRodape(true);
    //console.log(DadosDetalhesSistemas)
}
function RetornaHorasSistema(Sistema)
{
    var Horas = 0;
    for(var i = 0; i < HourPersonFlex.length; i++)
    {
        if(HourPersonFlex[i].tb_hpf_id_sf == Sistema.tb_sf_id)
        {
            Horas += HourPersonFlex[i].tb_hpf_hour
        }

    }
    return Horas;
}
function RetornaDataStatusEHoras(Sistema, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
{
    var F1 = null;
    var F1R = null;
    var F2 = null;
    var F3 = null;
    var F4 = null;
    for(var i = 0; i < SystemFlexTime.length; i++)
    {
        if(SystemFlexTime[i].tb_sft_id_sf == Sistema.tb_sf_id)
        {
            if(SystemFlexTime[i].tb_sft_id_st == StatusF1.tb_st_id)
            {
                F1 = SystemFlexTime[i].tb_sft_time_update;
            }
            if(SystemFlexTime[i].tb_sft_id_st == StatusF1R.tb_st_id)
            {
                F1R = SystemFlexTime[i].tb_sft_time_update;
            }
            if(SystemFlexTime[i].tb_sft_id_st == StatusF2.tb_st_id)
            {
                F2 = SystemFlexTime[i].tb_sft_time_update;
            }
            if(SystemFlexTime[i].tb_sft_id_st == StatusF3.tb_st_id)
            {
                F3 = SystemFlexTime[i].tb_sft_time_update;
            }
            if(SystemFlexTime[i].tb_sft_id_st == StatusF4.tb_st_id)
            {
                F4 = SystemFlexTime[i].tb_sft_time_update;
            }
            if((F1 != null || F1R != null) && F2 != null && F3 != null && F4 != null)
            {
                break;
            }

        }

    }
    return [F1, F1R, F2, F3, F4]

}
function RetornaInicialUser(ID)
{
    for(var i = 0; i < Person.length; i++)
    {
        if(Person[i].tb_per_id == ID)
        {
            return Person[i].tb_per_initials
        }

    }
}
function RetornaDadosWorkSystem(Sistema)
{
    for(var i = 0; i < WorkSystemFlex.length; i++)
    {
        if(WorkSystemFlex[i].tb_wsf_id_sf == Sistema.tb_sf_id)
        {
            return WorkSystemFlex[i];
        }
    }

}
function CriarGraficoHorasLinhaRev(SistemasFiltro, StatusF3, StatusF4)
{
var QtdLinhasR0R1 = 0;
var QtdLinhasDemais = 0;
var QtdHorasR0R1 = 0;
var QtdHorasDemais = 0;
var QtdLinhasTotal = 0;
var QtdHorasTotal = 0;
var SistemasFiltroRevisoes = []
    for(var i = 0; i < SistemasOS.length; i++)
    {
        if(SistemasFiltro.includes(SistemasOS[i].tb_sf_name))
        {
            SistemasFiltroRevisoes.push(SistemasOS[i])
        }
    }
     var RevLinhasHoras = []
     for(var i = 0; i < SistemasFiltroRevisoes.length; i++)
     {
        var Rev = SistemasFiltroRevisoes[i].tb_sf_rev
        var QtdLinhas = 0;
        var Horas = 0;
        var MaiorStatus;
        var MaiorData = null;
        for(var j = 0; j < SystemFlexTime.length; j++)
        {
            if(SystemFlexTime[j].tb_sft_id_sf == SistemasFiltroRevisoes[i].tb_sf_id)
            {
                if(MaiorData == null || SystemFlexTime[j].tb_sft_time_update > MaiorData)
                {
                    MaiorData = SystemFlexTime[j].tb_sft_time_update
                    MaiorStatus = SystemFlexTime[j].tb_sft_id_st
                }
            }
        }
        if(MaiorStatus == StatusF3.tb_st_id || MaiorStatus == StatusF4.tb_st_id)
        {
            for(var j = 0; j < WorkSystemFlex.length; j++)
            {
                if(WorkSystemFlex[j].tb_wsf_id_sf == SistemasFiltroRevisoes[i].tb_sf_id)
                {
                    QtdLinhas = WorkSystemFlex[j].tb_wsf_calc_lines
                    break;
                }
            }
            for(var j = 0; j < HourPersonFlex.length; j++)
            {
                if(HourPersonFlex[j].tb_hpf_id_sf == SistemasFiltroRevisoes[i].tb_sf_id)
                {
                    Horas += HourPersonFlex[j].tb_hpf_hour
                }
            }
            if(QtdLinhas > 0)
            {
                QtdLinhasTotal += QtdLinhas
                QtdHorasTotal += Horas
                if(Rev == 0 || Rev == 1)
                {
                    QtdLinhasR0R1 += QtdLinhas
                    QtdHorasR0R1 += Horas
                }
                else
                {
                    QtdLinhasDemais += QtdLinhas
                    QtdHorasDemais += Horas
                }
                var Achou = false;
                for(var j = 0; j < RevLinhasHoras.length; j++)
                {
                    if(RevLinhasHoras[j].Rev == Rev)
                    {
                        RevLinhasHoras[j].QtdLinhas += QtdLinhas
                        RevLinhasHoras[j].Horas += Horas
                        Achou = true;
                    }
                }
                if(Achou == false)
                {
                    var InfoNova = {"Rev":Rev, "QtdLinhas": QtdLinhas, "Horas": Horas}
                    RevLinhasHoras.push(InfoNova);
                }
            }
        }

     }
     RevLinhasHoras.sort(function(a,b){
        var keyA = a.Rev,
        keyB = b.Rev;
        if (keyA < keyB) return -1;
        if (keyA > keyB) return 1;
        return 0;
     });
     var DadosGrafico = []
     for(var i = 0; i < RevLinhasHoras.length; i++)
     {
        DadosGrafico.push({label: "R" + RevLinhasHoras[i].Rev, data:[Math.round(RevLinhasHoras[i].Horas/RevLinhasHoras[i].QtdLinhas*100)/100]})
     }
     if(DadosGrafico.length == 0)
     {
        DadosGrafico.push({label: "Sem Linhas Calculadas", data:[1]})
     }
     var HorasLinhaTotal = Math.round(QtdHorasTotal/QtdLinhasTotal*100)/100
     if(HorasLinhaTotal)
     {
        $("#HorasLinhaGeral").html(HorasLinhaTotal)
     }
     else
     {
        $("#HorasLinhaGeral").html("Sem linhas calculadas")
     }
     var HorasLinhaR0R1 = Math.round(QtdHorasR0R1/QtdLinhasR0R1*100)/100
     if(HorasLinhaR0R1)
     {
        $("#HorasLinhaR0R1").html(HorasLinhaR0R1)
     }
     else
     {
        $("#HorasLinhaR0R1").html("Sem linhas calculadas")
     }
     var HorasLinhasDemais = Math.round(QtdHorasDemais/QtdLinhasDemais*100)/100
     if(HorasLinhasDemais)
     {
        $("#HorasLinhaDemais").html(HorasLinhasDemais)
     }
     else
     {
        $("#HorasLinhaDemais").html("Sem linhas calculadas")
     }
    //console.log(DadosGrafico)
    var legendContainer = document.getElementById("legendGraficoHorasLinha")
     var legendSettings = {
				//position: "nw",
                show: true,
                noColumns: 1,
                container: legendContainer,
                position: "ne",
                margin: 15,
                labelFormatter: function(label, series){
                            //console.log(series)
                            if(label == "Sem Linhas Calculadas")
                            {
                                return '<div style="font-size:8pt;text-align:left;padding:2px;">' + label +'</div>';
                            }
                            else
                                return '<div style="font-size:8pt;text-align:left;padding:2px;">' + label + ' ' + series.data[0][1]+'h</div>';
                        }

            };
    $.plot('#graficoHorasLinha', DadosGrafico, {
    series: {
        pie: {
            show: true,
        },
    },
    legend: legendSettings,
    grid: {
        hoverable: true,

    },
     tooltip: {
        show: true,
        content: "%s"
      }

   });
}
function PreencherGraficoProgresso(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4)
{
    var QtdNaoCalculadas = QtdLinhasF0 + QtdLinhasF1 + QtdLinhasF1R + QtdLinhasF2;
    var QtdCalculadas = QtdLinhasF3 + QtdLinhasF4;

    var Data = [{label: "Linhas Calculadas", data:[QtdCalculadas]},
                {label: "Linhas Não Calculadas", data:[QtdNaoCalculadas]}]
     var legendContainer = document.getElementById("legendGraficoProgresso")
     var legendSettings = {
				//position: "nw",
                show: true,
                noColumns: 1,
                container: legendContainer,
                position: "ne",
                margin: 15,
                labelFormatter: function(label, series){
                            //console.log(series)
                                return '<div style="font-size:8pt;text-align:left;padding:2px;">' + label + ' ' + series.percent.toFixed(1)+'%</div>';
                        }

            };
    $.plot('#graficoProgresso', Data, {
    series: {
        pie: {
            innerRadius: 0.7,
            show: true,


        },
    },
    legend: legendSettings,
    grid: {
        hoverable: true,

    },
     tooltip: {
        show: true,
        content: "%s"
      }

   });
}
function PreencherTabelaStatusLinhas(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
{
    var TotalLinhas = QtdLinhasF0+QtdLinhasF1+QtdLinhasF1R+QtdLinhasF2+QtdLinhasF3+QtdLinhasF4
    var ProgressoF0 = (QtdLinhasF0 / TotalLinhas)
    var ProgressoF1 = (QtdLinhasF1  / TotalLinhas)
    var ProgressoF1R = (QtdLinhasF1R / TotalLinhas)
    var ProgressoF2 = (QtdLinhasF2  / TotalLinhas)
    var ProgressoF3 = (QtdLinhasF3  / TotalLinhas)
    var ProgressoF4 = (QtdLinhasF4  / TotalLinhas)
    var ProgressoTotal = (QtdLinhasF0*StatusF0.tb_st_weitgh + QtdLinhasF1*StatusF1.tb_st_weitgh + QtdLinhasF1R*StatusF1R.tb_st_weitgh + QtdLinhasF2*StatusF2.tb_st_weitgh + QtdLinhasF3*StatusF3.tb_st_weitgh + QtdLinhasF4*StatusF4.tb_st_weitgh)/TotalLinhas;


    document.getElementById("BPF0").style.width = Math.round(ProgressoF0*200) + "px"
    document.getElementById("BPF0").style.textAlign = "center"
    document.getElementById("BPF0").style.alignItems = "center"
    document.getElementById("BPF0").style.display = "grid"
    document.getElementById("BPF0").style.overflow = "hidden"
    document.getElementById("BPF0").innerHTML = Math.round(ProgressoF0 * 100) + "%"
    document.getElementById("TPF0").innerHTML = QtdLinhasF0

    document.getElementById("BPF1").style.width = Math.round(ProgressoF1*200) + "px"
    document.getElementById("BPF1").style.textAlign = "center"
    document.getElementById("BPF1").style.alignItems = "center"
    document.getElementById("BPF1").style.display = "grid"
    document.getElementById("BPF1").style.overflow = "hidden"
    document.getElementById("BPF1").innerHTML = Math.round(ProgressoF1 * 100) + "%"
    document.getElementById("TPF1").innerHTML = QtdLinhasF1

    document.getElementById("BPF1R").style.width = Math.round(ProgressoF1R*200) + "px"
    document.getElementById("BPF1R").style.textAlign = "center"
    document.getElementById("BPF1R").style.alignItems = "center"
    document.getElementById("BPF1R").style.display = "grid"
    document.getElementById("BPF1R").style.overflow = "hidden"
    document.getElementById("BPF1R").innerHTML = Math.round(ProgressoF1R * 100) + "%"
    document.getElementById("TPF1R").innerHTML = QtdLinhasF1R

    document.getElementById("BPF2").style.width = Math.round(ProgressoF2*200) + "px"
    document.getElementById("BPF2").style.textAlign = "center"
    document.getElementById("BPF2").style.alignItems = "center"
    document.getElementById("BPF2").style.display = "grid"
    document.getElementById("BPF2").style.overflow = "hidden"
    document.getElementById("BPF2").innerHTML = Math.round(ProgressoF2 * 100) + "%"
    document.getElementById("TPF2").innerHTML = QtdLinhasF2

    document.getElementById("BPF3").style.width = Math.round(ProgressoF3*200) + "px"
    document.getElementById("BPF3").style.textAlign = "center"
    document.getElementById("BPF3").style.alignItems = "center"
    document.getElementById("BPF3").style.display = "grid"
    document.getElementById("BPF3").style.overflow = "hidden"
    document.getElementById("BPF3").innerHTML = Math.round(ProgressoF3 * 100) + "%"
    document.getElementById("TPF3").innerHTML = QtdLinhasF3

    document.getElementById("BPF4").style.width = Math.round(ProgressoF4*200) + "px"
    document.getElementById("BPF4").style.textAlign = "center"
    document.getElementById("BPF4").style.alignItems = "center"
    document.getElementById("BPF4").style.display = "grid"
    document.getElementById("BPF4").style.overflow = "hidden"
    document.getElementById("BPF4").innerHTML = Math.round(ProgressoF4 * 100) + "%"
    document.getElementById("TPF4").innerHTML = QtdLinhasF4

    document.getElementById("BPGeral").style.width = Math.round(ProgressoTotal*200) + "px"
    document.getElementById("BPGeral").style.textAlign = "center"
    document.getElementById("BPGeral").style.alignItems = "center"
    document.getElementById("BPGeral").style.display = "grid"
    document.getElementById("BPGeral").style.overflow = "hidden"
    document.getElementById("BPGeral").innerHTML = Math.round(ProgressoTotal * 100) + "%"
}
function CriarTabelaStatusLinhas()
{
    var StatusLinhas = document.getElementById("StatusLinhas");
    StatusLinhas.innerHTML = "";
    var Container = document.createElement("div")
    Container.classList.add("container")
    StatusLinhas.appendChild(Container)
    var LinhaF0 = document.createElement("div")
    LinhaF0.classList.add("row")
    LinhaF0.classList.add("align-items-center")
    LinhaF0.style.marginBottom = "5px"
    var LinhaF1 = document.createElement("div")
    LinhaF1.classList.add("row")
    LinhaF1.classList.add("align-items-center")
    LinhaF1.style.marginBottom = "5px"
    var LinhaF1R = document.createElement("div")
    LinhaF1R.classList.add("row")
    LinhaF1R.classList.add("align-items-center")
    LinhaF1R.style.marginBottom = "5px"
    var LinhaF2 = document.createElement("div")
    LinhaF2.classList.add("row")
    LinhaF2.classList.add("align-items-center")
    LinhaF2.style.marginBottom = "5px"
    var LinhaF3 = document.createElement("div")
    LinhaF3.classList.add("row")
    LinhaF3.classList.add("align-items-center")
    LinhaF3.style.marginBottom = "5px"
    var LinhaF4 = document.createElement("div")
    LinhaF4.classList.add("row")
    LinhaF4.classList.add("align-items-center")
    LinhaF4.style.marginBottom = "5px"
    var LinhaProgTotal = document.createElement("div")
    LinhaProgTotal.classList.add("row")
    LinhaProgTotal.classList.add("align-items-center")
    LinhaProgTotal.style.marginBottom = "5px"
    Container.appendChild(LinhaF0)
    Container.appendChild(LinhaF1)
    Container.appendChild(LinhaF1R)
    Container.appendChild(LinhaF2)
    Container.appendChild(LinhaF3)
    Container.appendChild(LinhaF4)
    Container.appendChild(LinhaProgTotal)

    var Col1F0 = document.createElement("div")
    Col1F0.style.width="200px"
    Col1F0.style.paddingRight = "5px"
    LinhaF0.appendChild(Col1F0)
    var Col2F0 = document.createElement("div")
    Col2F0.classList.add("col")
    Col2F0.style.display = "contents"
    LinhaF0.appendChild(Col2F0)

        var Col1F1 = document.createElement("div")
    Col1F1.style.width="200px"
    Col1F1.style.paddingRight = "5px"
    LinhaF1.appendChild(Col1F1)
        var Col2F1 = document.createElement("div")
    Col2F1.classList.add("col")
    Col2F1.style.display = "contents"
    LinhaF1.appendChild(Col2F1)

        var Col1F1R = document.createElement("div")
    Col1F1R.style.width="200px"
    Col1F1R.style.paddingRight = "5px"
    LinhaF1R.appendChild(Col1F1R)
        var Col2F1R = document.createElement("div")
    Col2F1R.classList.add("col")
    Col2F1R.style.display = "contents"
    LinhaF1R.appendChild(Col2F1R)

        var Col1F2 = document.createElement("div")
    Col1F2.style.width="200px"
    Col1F2.style.paddingRight = "5px"
    LinhaF2.appendChild(Col1F2)
     var Col2F2 = document.createElement("div")
    Col2F2.classList.add("col")
    Col2F2.style.display = "contents"
    LinhaF2.appendChild(Col2F2)

        var Col1F3 = document.createElement("div")
    Col1F3.style.width="200px"
    Col1F3.style.paddingRight = "5px"
    LinhaF3.appendChild(Col1F3)
            var Col2F3 = document.createElement("div")
    Col2F3.classList.add("col")
    Col2F3.style.display = "contents"
    LinhaF3.appendChild(Col2F3)

        var Col1F4 = document.createElement("div")
    Col1F4.style.width="200px"
    Col1F4.style.paddingRight = "5px"
    LinhaF4.appendChild(Col1F4)
        var Col2F4 = document.createElement("div")
    Col2F4.classList.add("col")
    Col2F4.style.display = "contents"
    LinhaF4.appendChild(Col2F4)

        var Col1Totais = document.createElement("div")
    Col1Totais.style.width="200px"
    Col1Totais.style.paddingRight = "5px"
    LinhaProgTotal.appendChild(Col1Totais)
        var Col2Totais = document.createElement("div")
    Col2Totais.classList.add("col")
    Col2Totais.style.display = "contents"
    LinhaProgTotal.appendChild(Col2Totais)

    Col1F0.innerHTML = "F0 (Aguardando Tubulação)"
    Col1F0.style.textAlign = "right"
    Col1F1.innerHTML = "F1 (Liberado para cálculo)"
    Col1F1.style.textAlign = "right"
    Col1F1R.innerHTML = "F1.1 (Para revisão)"
    Col1F1R.style.textAlign = "right"
    Col1F2.innerHTML = "F2 (Em análise)"
    Col1F2.style.textAlign = "right"
    Col1F3.innerHTML = "F3 (Calculado)"
    Col1F3.style.textAlign = "right"
    Col1F4.innerHTML = "F4 (Tubulação Ajustada)"
    Col1F4.style.textAlign = "right"
    Col1Totais.innerHTML = "Progresso Geral"
    Col1Totais.style.textAlign = "right"

    var BarraProgressoF0 = document.createElement("div")
    BarraProgressoF0.style.backgroundColor = "yellow"
    BarraProgressoF0.style.width = "200px"
    BarraProgressoF0.style.height = "30px"
    BarraProgressoF0.id = "BPF0"
    Col2F0.appendChild(BarraProgressoF0)
    var TextoProgressoF0 = document.createElement("div")
    TextoProgressoF0.innerHTML = "10"
    TextoProgressoF0.style.paddingLeft = "10px"
    TextoProgressoF0.id = "TPF0"
    Col2F0.appendChild(TextoProgressoF0)

    var BarraProgressoF1 = document.createElement("div")
    BarraProgressoF1.style.backgroundColor = "orange"
    BarraProgressoF1.style.width = "200px"
    BarraProgressoF1.style.height = "30px"
    BarraProgressoF1.id = "BPF1"
    Col2F1.appendChild(BarraProgressoF1)
    var TextoProgressoF1 = document.createElement("div")
    TextoProgressoF1.innerHTML = "10"
    TextoProgressoF1.style.paddingLeft = "10px"
    TextoProgressoF1.id = "TPF1"
    Col2F1.appendChild(TextoProgressoF1)

        var BarraProgressoF1R = document.createElement("div")
    BarraProgressoF1R.style.backgroundColor = "orange"
    BarraProgressoF1R.style.width = "200px"
    BarraProgressoF1R.style.height = "30px"
    BarraProgressoF1R.id = "BPF1R"
    Col2F1R.appendChild(BarraProgressoF1R)
    var TextoProgressoF1R = document.createElement("div")
    TextoProgressoF1R.innerHTML = "10"
    TextoProgressoF1R.style.paddingLeft = "10px"
    TextoProgressoF1R.id = "TPF1R"
    Col2F1R.appendChild(TextoProgressoF1R)

    var BarraProgressoF2 = document.createElement("div")
    BarraProgressoF2.style.backgroundColor = "red"
    BarraProgressoF2.style.width = "200px"
    BarraProgressoF2.style.height = "30px"
    BarraProgressoF2.id = "BPF2"
    Col2F2.appendChild(BarraProgressoF2)
    var TextoProgressoF2 = document.createElement("div")
    TextoProgressoF2.innerHTML = "10"
    TextoProgressoF2.style.paddingLeft = "10px"
    TextoProgressoF2.id = "TPF2"
    Col2F2.appendChild(TextoProgressoF2)

    var BarraProgressoF3 = document.createElement("div")
    BarraProgressoF3.style.backgroundColor = "#92D050"
    BarraProgressoF3.style.width = "200px"
    BarraProgressoF3.style.height = "30px"
    BarraProgressoF3.id = "BPF3"
    Col2F3.appendChild(BarraProgressoF3)
    var TextoProgressoF3 = document.createElement("div")
    TextoProgressoF3.innerHTML = "10"
    TextoProgressoF3.style.paddingLeft = "10px"
    TextoProgressoF3.id = "TPF3"
    Col2F3.appendChild(TextoProgressoF3)

    var BarraProgressoF4 = document.createElement("div")
    BarraProgressoF4.style.backgroundColor = "#00B0F0"
    BarraProgressoF4.style.width = "200px"
    BarraProgressoF4.style.height = "30px"
    BarraProgressoF4.id = "BPF4"
    Col2F4.appendChild(BarraProgressoF4)
    var TextoProgressoF4 = document.createElement("div")
    TextoProgressoF4.innerHTML = "10"
    TextoProgressoF4.style.paddingLeft = "10px"
    TextoProgressoF4.id = "TPF4"
    Col2F4.appendChild(TextoProgressoF4)

    var BarraProgressoGeral = document.createElement("div")
    BarraProgressoGeral.style.backgroundColor = "#B1A0C7"
    BarraProgressoGeral.style.width = "200px"
    BarraProgressoGeral.style.height = "30px"
    BarraProgressoGeral.id = "BPGeral"
    Col2Totais.appendChild(BarraProgressoGeral)
    var TextoProgressoGeral = document.createElement("div")
    //TextoProgressoGeral.innerHTML = "10"
    TextoProgressoGeral.style.paddingLeft = "10px"
    TextoProgressoGeral.id = "TPGeral"
    Col2Totais.appendChild(TextoProgressoGeral)



}
function AreaClicked(obj)
{
   //alert(obj.innerText)
   var Selecionado = obj.getAttribute('data-selecionado')
   if(Selecionado == 0)
   {
        obj.setAttribute('data-selecionado', 1);
        obj.classList.add("list-group-item-dark");
        //selecionar
        //mudar background para escuro
   }
   else
   {
         obj.setAttribute('data-selecionado', 0);
         obj.classList.remove("list-group-item-dark");
        //des-selecionar
        //mudar background para claro

   }

}
function PreencherFiltroArea(Pipes)
{
    for(var i = 0; i < Pipes.length; i++)
    {
        if(!Areas.includes(Pipes[i].tb_pf_area))
        {
            Areas.push(Pipes[i].tb_pf_area)
        }
    }

    var DivAreas = document.getElementById("AreasList")
    var DivParent = DivAreas.parentElement;
    var Colunas = 1;
    var Container = document.createElement("div")
    Container.classList.add("container")
    DivAreas.appendChild(Container)
    var Row;
    for(var i = 0; i < Areas.length; i++)
    {
        if(Colunas > 5 || i==0)
        {
            Row = document.createElement("div");
            Row.classList.add("row");
            Row.style["padding-top"] = "10px";
            Container.appendChild(Row);
            var Col = document.createElement("div");
            Col.classList.add("col-sm");
            Row.appendChild(Col);
            var A = document.createElement("a");
            A.className = "list-group-item list-group-item-action BotoesAreas CursPointer";
            A.setAttribute('data-selecionado', "0")
            A.setAttribute("onclick","AreaClicked(this)");
            Col.appendChild(A)
            if(Areas[i])
            {
                A.innerHTML = Areas[i];
            }
            else
            {
                 A.innerHTML = TextoEmBranco;
            }
            Colunas = 1;
        }
        else
        {

            var Col = document.createElement("div");
            Col.classList.add("col-sm");
            Row.appendChild(Col);
            Row.style["padding-top"] = "10px";
            var A = document.createElement("a");
            A.className = "list-group-item list-group-item-action BotoesAreas CursPointer";
            A.setAttribute('data-selecionado', "0")
            Col.appendChild(A)
            A.setAttribute("onclick","AreaClicked(this)");
            if(Areas[i])
            {
                A.innerHTML = Areas[i];
            }
            else
            {
                 A.innerHTML = TextoEmBranco;
            }
            Colunas++;
        }
    }
    var LinhaInferior = document.createElement("div");
    LinhaInferior.innerHTML=`<div class="list-group-item-warning card-footer CursPointer"><b>Aplicar Filtros</b>`;
    DivParent.append(LinhaInferior)
    LinhaInferior.setAttribute("onclick","AplicarFiltro()");

}
function AplicarFiltro()
{

    AreasSelecionadas = []
    var Botoes = document.getElementsByClassName("BotoesAreas")
    for(var i = 0; i < Botoes.length; i++)
    {
        if(Botoes[i].getAttribute('data-selecionado') == 1)
        {

                AreasSelecionadas.push(Botoes[i].innerText);

        }
    }
    $("#collapseOne").collapse('hide')
    PreencherDados();

}
function InicializarRodape(PrimeiraExecucao = false)
{
    var table = document.getElementById("TabelaSistemasT");
    var Rodape = document.getElementById("RodapeSistemas")
    Rodape.innerHTML = "";
    let tb = document.createElement('table');
    tb.classList.add("TabelaFlex");
    let thead = document.createElement('thead');
    let tr = document.createElement('tr');
    let td1 = document.createElement('td');
    let td2 = document.createElement('td');
    let td3 = document.createElement('td');
    let td4 = document.createElement('td');
    let td5 = document.createElement('td');
    let td6 = document.createElement('td');
    let td7 = document.createElement('td');
    let td8 = document.createElement('td');
    let td9 = document.createElement('td');
    let td10 = document.createElement('td');
    let td11 = document.createElement('td');
    let td12 = document.createElement('td');
    let td13 = document.createElement('td');
    let td14 = document.createElement('td');
    let td15 = document.createElement('td');
    thead.appendChild(tr);
    tb.appendChild(thead);
    Rodape.appendChild(tb)
    tr.appendChild(td1);
    tr.appendChild(td2);
    tr.appendChild(td3);
    tr.appendChild(td4);
    tr.appendChild(td5);
    tr.appendChild(td6);
    tr.appendChild(td7);
    tr.appendChild(td8);
    tr.appendChild(td9);
    tr.appendChild(td10);
    tr.appendChild(td11);
    tr.appendChild(td12);
    tr.appendChild(td13);
    tr.appendChild(td14);
    tr.appendChild(td15);
    tr.style.backgroundColor = "gray";

    var LinhasTotais = 0;
    var LinhasCalculadas = 0;
    var TotalHoras = 0.0;
    var table = document.getElementById("TabelaSistemasT");
    for(var i = 1; i < table.rows.length; i++)
    {
        if($(table.rows[i]).is(':visible') || PrimeiraExecucao==true)
        {
            LinhasTotais += parseInt(table.rows[i].cells[2].textContent);
            LinhasCalculadas += parseInt(table.rows[i].cells[3].textContent);
            TotalHoras+= parseFloat(table.rows[i].cells[12].textContent);
        }
    }
    td1.innerHTML = "Total: ";
    td1.style.color = "white";
    td3.innerHTML = LinhasTotais;
    td3.style.color = "white";
    td4.innerHTML = LinhasCalculadas;
    td4.style.color = "white";
    td13.innerHTML = TotalHoras;
    td13.style.color = "white";
    td1.onmouseover = function() {
                       this.style.color = "black";
                    }
    td1.onmouseleave = function() {
       this.style.color = 'white';
    }
    td3.onmouseover = function() {
                       this.style.color = "black";
                    }
    td3.onmouseleave = function() {
       this.style.color = 'white';
    }
    td4.onmouseover = function() {
                       this.style.color = "black";
                    }
    td4.onmouseleave = function() {
       this.style.color = 'white';
    }
    td13.onmouseover = function() {
                       this.style.color = "black";
                    }
    td13.onmouseleave = function() {
       this.style.color = 'white';
    }
}

function CriarPlanilhaLinhas(Pipes)
{
        var myTableDiv = document.getElementById("TabelaLinhas");
        var fieldTitles = ["Sistema", "Linha", "Remark", "Status", "Area"  ]
        var table = document.createElement('TABLE');
        table.id = "TabelaLinhasT";
         table.classList.add("TabelaFlex");
        let thead = document.createElement('thead');
        let thr = document.createElement('tr');
        fieldTitles.forEach((fieldTitle) => {
            let th = document.createElement('th');
            th.appendChild(document.createTextNode(fieldTitle));
            thr.appendChild(th);
        });
        thead.appendChild(thr);
        table.appendChild(thead);
        var tableBody = document.createElement('TBODY');
        tableBody.classList.add("tbodyTab")
        table.appendChild(tableBody);
        tableBody.setAttribute("style", "max-height: 380px; overflow-y: scroll;");
        for (var i = 0; i < Pipes.length; i++)
        {
            var tr = document.createElement('TR');

            tableBody.appendChild(tr);
              tr.onmouseover = function() {
                       this.style.backgroundColor = "#FF9A0080";
                    }
                    tr.onmouseleave = function() {
                       this.style.backgroundColor = 'white';
                    }

          //  tr.addEventListener("mouseout", RestoreBackgroundColor(tr));
            Object.keys(Pipes[i]).forEach(e =>{
                  var td = document.createElement('TD');
                  //td.width = '75';

                  if(Pipes[i][e])
                  {
                      td.appendChild(document.createTextNode(Pipes[i][e]));
                    tr.appendChild(td);
                  }
                  else
                  {
                      td.appendChild(document.createTextNode(""));
                  tr.appendChild(td);
                  }



            })
        }
        myTableDiv.appendChild(table);
            $('#TabelaLinhasT').excelTableFilter({captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' }});

    $("#loaderTabelaLinhas").hide();
}

function CriarPlanilhaSistemas(Sistemas)
{
        var myTableDiv = document.getElementById("TabelaSistemas");
        var fieldTitles = ["Sistema", "Revisão", "Qtd Linhas", "Qtd Linhas Calculadas", "Resp. Projetista", "Resp. Flex.", "Retrabalho",
           "Liberado (F1)", "Em Análise (F2)", "Calculado (F3)", "Ajustado (F4)","Status Atual",  "Horas Totais",  "Conexão","Link"  ]
        var table = document.createElement('TABLE');
        table.border = '0.1';
        table.id = "TabelaSistemasT";
        table.classList.add("TabelaFlex");
        table.setAttribute("style", "max-height: 400px;");
        let thead = document.createElement('thead');
        let thr = document.createElement('tr');
        fieldTitles.forEach((fieldTitle) => {
            let th = document.createElement('th');
            th.appendChild(document.createTextNode(fieldTitle));
            thr.appendChild(th);
        });
        thead.appendChild(thr);
        table.appendChild(thead);
        var tableBody = document.createElement('TBODY');
        tableBody.classList.add("tbodyTab")
        table.appendChild(tableBody);

        for (var i = 0; i < Sistemas.length; i++)
        {
            var tr = document.createElement('TR');
            tableBody.appendChild(tr);
              tr.onmouseover = function() {
                       this.style.backgroundColor = "#FF9A0080";
                    }
                    tr.onmouseleave = function() {
                       this.style.backgroundColor = 'white';
                    }
            Object.keys(Sistemas[i]).forEach(e =>{
                  var td = document.createElement('TD');
                  //td.width = '75';
                  td.appendChild(document.createTextNode(Sistemas[i][e]));
                  tr.appendChild(td);
            })
        }
        myTableDiv.appendChild(table);

    var data = [];
    for(var i = 0; i < Sistemas.length; i++)
    {
        data.push([Sistemas[i].Sistema, Sistemas[i].Revisao, Sistemas[i].QtdLinhas, Sistemas[i].QtdLinhasCalculadas, Sistemas[i].RespProjetista, Sistemas[i].RespFlexibilidade, Sistemas[i].Retrabalho, Sistemas[i].DataF1, Sistemas[i].DataF2, Sistemas[i].DataF3, Sistemas[i].DataF4, Sistemas[i].Status, Sistemas[i].Horas.toString().replace('.',','), Sistemas[i].ConexaoSistema, Sistemas[i].Link]);
    }
 $('#TabelaSistemasT').excelTableFilter({captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' }});
     InicializarRodape(true);
    $("#loaderTabelaSistema").hide();
}
async function GetSistemasOS(OS){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaSistemasOS/",
      method: "GET",
      data: { os: OS }
    });

   return request;
}
async function GetHourPersonFlexOS(OS){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaHourPersonFlexOS/",
      method: "GET",
      data: { os: OS }
    });

   return request;
}
async function GetWorkSystemFlexOS(OS){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaWorkSystemFlexOS/",
      method: "GET",
      data: { os: OS }
    });

   return request;
}
async function GetSystemFlexTimeOS(OS){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaSystemFlexTimeOS/",
      method: "GET",
      data: { os: OS }
    });

   return request;
}
async function GetPersons(){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaPerson/",
      method: "GET",
      data: {  }
    });

   return request;

}
async function GetStatuses(){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaStatus/",
      method: "GET",
      data: {  }
    });

   return request;

}
async function GetPipesFlex(){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaPipeFlexPorOS/",
      method: "GET",
      data: { os: OS }
    });

   return request;

}
async function GetSistemasFlex(){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/P2RetornaSistemasPorOS/",
      method: "GET",
      data: { os: OS }
    });

   return request;

}
async function GetLinhasOS(OrdemSer){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaLinhasOS/",
      method: "GET",
      data: { 'OS': OrdemSer }
    });

   return request;

}
var tables = document.getElementsByTagName('table');
for (var i=0; i<tables.length;i++){
 resizableGrid(tables[i]);
}

function resizableGrid(table) {
 var row = table.getElementsByTagName('tr')[0],
 cols = row ? row.children : undefined;
 if (!cols) return;

 //table.style.overflow = 'hidden';

 var tableHeight = table.offsetHeight;

 for (var i=0;i<cols.length;i++){
  var div = createDiv(tableHeight);
  cols[i].appendChild(div);
  cols[i].style.position = 'relative';
  setListeners(div);
 }

 function setListeners(div){
  var pageX,curCol,nxtCol,curColWidth,nxtColWidth;

  div.addEventListener('mousedown', function (e) {
   curCol = e.target.parentElement;
   nxtCol = curCol.nextElementSibling;
   pageX = e.pageX;

   var padding = paddingDiff(curCol);

   curColWidth = curCol.offsetWidth - padding;
   if (nxtCol)
    nxtColWidth = nxtCol.offsetWidth - padding;
  });

  div.addEventListener('mouseover', function (e) {
   e.target.style.borderRight = '2px solid #ffc107';
  })

  div.addEventListener('mouseout', function (e) {
   e.target.style.borderRight = '';
  })

  document.addEventListener('mousemove', function (e) {
   if (curCol) {
    var diffX = e.pageX - pageX;

    if (nxtCol)
     nxtCol.style.width = (nxtColWidth - (diffX))+'px';

    curCol.style.width = (curColWidth + diffX)+'px';
   }
  });

  document.addEventListener('mouseup', function (e) {
   curCol = undefined;
   nxtCol = undefined;
   pageX = undefined;
   nxtColWidth = undefined;
   curColWidth = undefined
  });
 }

 function createDiv(height){
  var div = document.createElement('div');
  div.style.top = 0;
  div.style.right = 0;
  div.style.width = '5px';
  div.style.position = 'absolute';
  div.style.cursor = 'col-resize';
  div.style.userSelect = 'none';
  div.style.height = height + 'px';
  return div;
 }

 function paddingDiff(col){

  if (getStyleVal(col,'box-sizing') == 'border-box'){
   return 0;
  }

  var padLeft = getStyleVal(col,'padding-left');
  var padRight = getStyleVal(col,'padding-right');
  return (parseInt(padLeft) + parseInt(padRight));

 }

 function getStyleVal(elm,css){
  return (window.getComputedStyle(elm, null).getPropertyValue(css))
 }
};
