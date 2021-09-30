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
<<<<<<< HEAD
=======
var PipeFlexTime = []
var StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4;
var TotalLinhasFiltro = 0;
var Cores = ["#00e676", "#689f38", "#00bfa5", "#00e5ff", "#0091ea",  "#0d47a1","#6200ea", "#d500f9", "#880e4f", "#d50000", "#ff6f00", "#3e2723", "#212121", "#c6ff00", "#4db6ac"]
var CoresCrescentes = ["rgb(253, 244, 51)", "rgb(167, 252, 62)", "rgb(51, 183, 170)", "rgb(52, 169, 220)", "rgb(52, 117, 181)", "rgb(138, 106, 174)", "rgb(184, 104, 175)", "rgb(234, 101, 173)", "rgb(242, 71, 81)", "rgb(247, 140, 81)", "rgb(251, 164, 80)", "rgb(255, 205, 68)", "rgb(253, 244, 51)", "rgb(167, 252, 62)", "rgb(51, 183, 170)", "rgb(52, 169, 220)", "rgb(52, 117, 181)", "rgb(138, 106, 174)", "rgb(184, 104, 175)", "rgb(234, 101, 173)", "rgb(242, 71, 81)", "rgb(247, 140, 81)", "rgb(251, 164, 80)", "rgb(255, 205, 68)", "rgb(253, 244, 51)", "rgb(167, 252, 62)", "rgb(51, 183, 170)", "rgb(52, 169, 220)", "rgb(52, 117, 181)", "rgb(138, 106, 174)", "rgb(184, 104, 175)", "rgb(234, 101, 173)", "rgb(242, 71, 81)", "rgb(247, 140, 81)", "rgb(251, 164, 80)", "rgb(255, 205, 68)", "rgb(253, 244, 51)", "rgb(167, 252, 62)", "rgb(51, 183, 170)", "rgb(52, 169, 220)", "rgb(52, 117, 181)", "rgb(138, 106, 174)", "rgb(184, 104, 175)", "rgb(234, 101, 173)", "rgb(242, 71, 81)", "rgb(247, 140, 81)", "rgb(251, 164, 80)", "rgb(255, 205, 68)"]
>>>>>>> devel
window.onload = async function() {
     var Hoje = new Date()
     var Data4Semanas = new Date()
     Data4Semanas.setDate(Data4Semanas.getDate() - 28)
     $("#DataInicial").val(Data4Semanas.toISOString().split('T')[0])
     $("#DataFinal").val(Hoje.toISOString().split('T')[0])
        OS = $("#OS").html();
        LinhasOS = await GetLinhasOS(OS)
        SistemasOS = await GetSistemasOS(OS)
        Statuses = await GetStatuses();
        SystemFlexTime = await GetSystemFlexTimeOS(OS)
        WorkSystemFlex = await GetWorkSystemFlexOS(OS)
        HourPersonFlex = await GetHourPersonFlexOS(OS)
        Person = await GetPersons()
        PipeFlexTime = await GetPipeFlexTime(OS)
        PreencherDados();
        PreencherFiltroArea(LinhasOS);
        $("#loaderGERAL").hide();
        $("#PaginaToda").show();

<<<<<<< HEAD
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
=======
};

>>>>>>> devel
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
<<<<<<< HEAD
    var StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4;
=======

>>>>>>> devel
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
<<<<<<< HEAD
=======

>>>>>>> devel
    PreencherTabelaStatusLinhas(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4);
    PreencherGraficoProgresso(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4);
    CriarGraficoHorasLinhaRev(SistemasFiltro, StatusF3, StatusF4)
    CriarTabelaDetalhesSistemas(SistemasFiltro, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
    CriarListaLinhas(LinhasFiltradas, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
<<<<<<< HEAD
     $("#LinCalculadas").html(QtdLinhasF3 + QtdLinhasF4)
    $("#QtdTotLinhas").html(QtdLinhasF0 + QtdLinhasF1 + QtdLinhasF1R + QtdLinhasF2)
     $("#loaderFiltros").hide();
=======
    $("#LinhasCalculadasCard").html(QtdLinhasF3 + QtdLinhasF4)
    $("#TotalLinhasCard").html(QtdLinhasF0 + QtdLinhasF1 + QtdLinhasF1R + QtdLinhasF2 + QtdLinhasF3 + QtdLinhasF4)
     $("#loaderFiltros").hide();
    TotalLinhasFiltro = QtdLinhasF0 + QtdLinhasF1 + QtdLinhasF1R + QtdLinhasF2 +  QtdLinhasF3 + QtdLinhasF4;
     CriarGraficoStatusSemana()
}
function convertDateToUTC(date) { return new Date(date.getUTCFullYear(), date.getUTCMonth(), date.getUTCDate(), date.getUTCHours(), date.getUTCMinutes(), date.getUTCSeconds()); }
function weeksBetween(d1, d2) {
    return Math.round((d2 - d1) / (7 * 24 * 60 * 60 * 1000));
}
function FiltrarStatusXSemana()
{
    CriarGraficoStatusSemana()
}
function ProcessarData(PipeFlexFiltrado, DataAtual)
{
    var Linhas = []
    for(var i = 0; i < PipeFlexFiltrado.length; i++)
    {
         var Status = RetornaStatus(PipeFlexFiltrado[i].tb_pft_id_st)
        var Data = new Date(PipeFlexFiltrado[i].tb_pft_time_update)
        //console.log(Data-DataAtual)
        if(Data <= DataAtual)
        {
            var Achou = false;
            for(var j= 0; j < Linhas.length; j++)
            {
                if(Linhas[j].IDLinha == PipeFlexFiltrado[i].tb_pft_id_pf)
                {
                    Achou = true;

                    if(Linhas[j].Status.tb_st_weitgh < Status.tb_st_weitgh)
                    {
                        Linhas[j].Status = Status;
                    }
                    break;
                }
            }
            if(Achou == false)
            {
                Linhas.push({"IDLinha": PipeFlexFiltrado[i].tb_pft_id_pf, "Status": Status})
            }

        }

    }
    var QTDF0 = 0;
    var QTDF1 = 0;
    var QTDF1R = 0;
    var QTDF2 = 0;
    var QTDF3 = 0;
    var QTDF4 = 0;
    for(var i = 0; i < Linhas.length; i++)
    {
        if(Linhas[i].Status.tb_st_id == StatusF0.tb_st_id) QTDF0++;
        if(Linhas[i].Status.tb_st_id == StatusF1.tb_st_id) QTDF1++;
        if(Linhas[i].Status.tb_st_id == StatusF1R.tb_st_id) QTDF1R++;
        if(Linhas[i].Status.tb_st_id == StatusF2.tb_st_id) QTDF2++;
        if(Linhas[i].Status.tb_st_id == StatusF3.tb_st_id) QTDF3++;
        if(Linhas[i].Status.tb_st_id == StatusF4.tb_st_id) QTDF4++;
    }
    return {"Data": new Date(DataAtual), "F0": QTDF0, "F1": QTDF1, "F1R": QTDF1R, "F2": QTDF2, "F3": QTDF3, "F4": QTDF4}
}
function CriarGraficoStatusSemana()
{
     $("#ErrosData").html('')
    if($("#DataInicial").val() && $("#DataFinal").val())
    {

        var DataInicial = convertDateToUTC(new Date($("#DataInicial").val()))
        var DataFinal = convertDateToUTC(new Date($("#DataFinal").val()))
        if(DataFinal < DataInicial)
        {
             $("#ErrosData").html(`<div class="alert alert-danger" role="alert">
            A data final deve ser maior que a inicial!
            </div>`)
        }
        else
        {
            var PipeFlexFiltrado = [];
            if(AreasSelecionadas.length == 0)
            {
                PipeFlexFiltrado = PipeFlexTime;
            }
            else
            {
                for(var i = 0; i < PipeFlexTime.length; i++)
                {
                    for(var j = 0; j < LinhasOS.length; j++)
                    {
                        if(PipeFlexTime[i].tb_pft_id_pf == LinhasOS[j].tb_pf_id)
                        {
                            if(AreasSelecionadas.includes(LinhasOS[j].tb_pf_area) || (!LinhasOS[j].tb_pf_area) && AreasSelecionadas.includes(TextoEmBranco))
                            {
                                PipeFlexFiltrado.push(PipeFlexTime[i])
                            }
                            break;
                        }
                    }
                }
            }
            var Semanas = []
            if(DataInicial.getDay() != 1)
            {
                Semanas.push(ProcessarData(PipeFlexFiltrado, DataInicial))
                while(DataInicial.getDay() != 1)
                {
                    DataInicial.setDate(DataInicial.getDate() + 1)
                }
            }
            var DataAtual = new Date(DataInicial.getTime());

            while(DataAtual <= DataFinal)
            {
                Semanas.push(ProcessarData(PipeFlexFiltrado, DataAtual))
                DataAtual.setDate(DataAtual.getDate() + 7)

            }
            if(DataFinal.getDay() != 1)
            {
                Semanas.push(ProcessarData(PipeFlexFiltrado, DataFinal))
            }
            var DadosF0 = []
            var DadosF1 = []
            var DadosF1R = []
            var DadosF2 = []
            var DadosF3 = []
            var DadosF4 = []
            var ValoresF0 = []
            var ValoresF1 = []
            var ValoresF1R = []
            var ValoresF2 = []
            var ValoresF3 = []
            var ValoresF4 = []
            var ValoresProgresso = []
            for(var i = 0; i < Semanas.length; i++)
            {
                ValoresF0.push({x: Semanas[i].Data, y: Semanas[i].F0})
                ValoresF1.push({x: Semanas[i].Data, y: Semanas[i].F1})
                ValoresF1R.push({x: Semanas[i].Data,y: Semanas[i].F1R})
                ValoresF2.push({x: Semanas[i].Data,y: Semanas[i].F2})
                ValoresF3.push({x: Semanas[i].Data,y: Semanas[i].F3})
                ValoresF4.push({x: Semanas[i].Data,y: Semanas[i].F4})
                ValoresProgresso.push({x: Semanas[i].Data,y: (Semanas[i].F0 * StatusF0.tb_st_weitgh) + (Semanas[i].F1 * StatusF1.tb_st_weitgh) + (Semanas[i].F1R * StatusF1R.tb_st_weitgh) + (Semanas[i].F2 * StatusF2.tb_st_weitgh) + (Semanas[i].F3 * StatusF3.tb_st_weitgh) + (Semanas[i].F4 * StatusF4.tb_st_weitgh)})
                DadosF0.push({"Semana": Semanas[i].Data, "Data": Semanas[i].F0})
                DadosF1.push({"Semana": Semanas[i].Data, "Data": Semanas[i].F1})
                DadosF1R.push({"Semana": Semanas[i].Data, "Data": Semanas[i].F1R})
                DadosF2.push({"Semana": Semanas[i].Data, "Data": Semanas[i].F2})
                DadosF3.push({"Semana": Semanas[i].Data, "Data": Semanas[i].F3})
                DadosF4.push({"Semana": Semanas[i].Data, "Data": Semanas[i].F4})
            }

         var SF0 = {
              label: 'F0',
              data: ValoresF0,
              backgroundColor: "#e7eb9d",
              borderColor: "#e7eb9d",
              fill: false,
              pointHoverRadius: 8,
              pointHoverBackgroundColor: 'white',
              hoverBorderWidth : '5'
         }
         var SF1 = {
              label: 'F1',
              data: ValoresF1,
              backgroundColor: "#f8b65e",
              borderColor: "#f8b65e",
              fill: false,
              pointHoverRadius: 8,
              pointHoverBackgroundColor: 'white',
              hoverBorderWidth : '5'
         }
         var SF1R = {
              label: 'F1.1',
              data: ValoresF1R,
              backgroundColor: "#cea774",
              borderColor: "#cea774",
              fill: false,
              pointHoverRadius: 8,
              pointHoverBackgroundColor: 'white',
              hoverBorderWidth : '5'
         }
         var SF2 = {
              label: 'F2',
              data: ValoresF2,
              backgroundColor: "#ff6060",
              borderColor: "#ff6060",
              fill: false,
              pointHoverRadius: 8,
              pointHoverBackgroundColor: 'white',
              hoverBorderWidth : '5'
         }
         var SF3 = {
              label: 'F3',
              data: ValoresF3,
              backgroundColor: "#6efa75",
              borderColor: "#6efa75",
              fill: false,
              pointHoverRadius: 8,
              pointHoverBackgroundColor: 'white',
              hoverBorderWidth : '5'
         }
         var SF4 = {
              label: 'F4',
              data: ValoresF4,
              backgroundColor: "#6e90fa",
              borderColor: "#6e90fa",
              fill: false,
              pointHoverRadius: 8,
              pointHoverBackgroundColor: 'white',
              hoverBorderWidth : '5'
         }
         var SFProgresso = {
              label: 'Progresso',
              data: ValoresProgresso,
              backgroundColor: "#444e4a",
              borderColor: "#444e4a",
              fill: false,
              pointHoverRadius: 8,
              pointHoverBackgroundColor: 'white',
              hoverBorderWidth : '5'
         }
         var ContainerGrafico = document.getElementById("GraficoStatusSemana")
         ContainerGrafico.innerHTML = ""
         var Canvas = document.createElement('canvas');
         Canvas.style.width = "50%"
         Canvas.style.height = "250px"
         Canvas.height = "250px"
         ContainerGrafico.append(Canvas)
         var chart = new Chart(Canvas, {
            type: 'line',
            data: {datasets: [SFProgresso, SF0, SF1, SF1R, SF2, SF3, SF4]},
            options:
            {
                interaction: {
                  intersect: false,
                  mode: 'index',
                },
                plugins:
                {
                    title:
                    {
                        display: true,
                        text: "Status X Semanas",
                        font: {
                            size: 14
                        },
                        color: "#000000"
                    },
                    tooltip: {
                        callbacks: {
                          label: function(tooltipItems, data) {
                                if(tooltipItems.datasetIndex === 0)
                                {
                                    var Porcentagem = (Math.round((parseFloat(tooltipItems.formattedValue.replace(',','.'))*10000/TotalLinhasFiltro))/100)
                                    return "Progresso: " + Porcentagem + "%";
                                }
                                else
                                {
                                   return(tooltipItems.dataset.label + ": " + tooltipItems.formattedValue + " Linhas")
                                }
                            },
                            title: function(tooltipItems, data) {
                                    var DataDados = tooltipItems[0].dataset.data[tooltipItems[0].dataIndex].x
                                return DataDados.getUTCDate() + "/" + parseInt(DataDados.getUTCMonth()+1) + "/" + DataDados.getUTCFullYear()
                            },
                        }
                      },
                },

                scales:
                {
                    x:
                    {
                        type: 'timeseries',
                        ticks:{
                            source: 'data'
                        }
                    }
                },
                responsive: true,
                maintainAspectRatio: false,
            }
        });

            //console.log(Semanas)
            /*console.log(DadosF0)
            console.log(DadosF1)
            console.log(DadosF1R)
            console.log(DadosF2)
            console.log(DadosF3)
            console.log(DadosF4)*/

        }
    }
    else
    {
        $("#ErrosData").html(`<div class="alert alert-danger" role="alert">
        Preencha as datas corretamente!
        </div>`)
    }
>>>>>>> devel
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
<<<<<<< HEAD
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
=======
    var TabLinhas = document.getElementById("TabelaLinhas");
    TabLinhas.innerHTML = "";
    var myTableDiv = document.getElementById("TabelaLinhas");
    var fieldTitles = ["Sistema", "Linha", "Remark", "Status", "Area"  ]
    var table = document.createElement('TABLE');
    table.id = "TabelaLinhasT";
    table.classList.add("TabelaFlex");
    table.style.height="250px"
    let thead = document.createElement('thead');
    thead.style.display = "table"
    thead.style.tableLayout = "fixed"
    let thr = document.createElement('tr');
    fieldTitles.forEach((fieldTitle) => {
        let th = document.createElement('th');
        th.appendChild(document.createTextNode(fieldTitle));
        thr.appendChild(th);
    });
    let DivScr = document.createElement('td');
    DivScr.appendChild(document.createTextNode(""));
    thr.appendChild(DivScr);
    DivScr.style.width = "16.5px"
    DivScr.style.backgroundColor = "#343a40"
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
        tr.style.display = "table"
        tr.style.tableLayout = "fixed"
        var Sistema = RetornaSistema(Pipes[i])
        tableBody.appendChild(tr);

        tr.onmouseover = function ()
        {
            this.style.backgroundColor = "#FF9A0080";
        }

        tr.onmouseleave = function ()
        {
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

        if (Status)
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

    }
    myTableDiv.appendChild(table);
        $('#TabelaLinhasT').excelTableFilter({captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' }});
>>>>>>> devel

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
<<<<<<< HEAD
=======
            if (StatusAtual == "Aguardando Tubulação (F0)") StatusAtual = "Ag. Tubulação (F0)"
            if (StatusAtual == "Liberado para cálculo (F1)") StatusAtual = "Lib. p/ Cálculo (F1)"
            if (StatusAtual == "Tubulação ajustada (F4)") StatusAtual = "Tub. ajustada (F4)"

>>>>>>> devel
            var Horas= RetornaHorasSistema(SistemasFiltroRevisoes[i])
            var Conexao = WorkSysFlex.tb_wsf_conn_sf
            var Link = WorkSysFlex.tb_wsf_link
            DadosDetalhesSistemas.push({
<<<<<<< HEAD
=======
                "ID": SistemasFiltroRevisoes[i].tb_sf_id,
>>>>>>> devel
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
<<<<<<< HEAD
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
=======
    var fieldTitles = ["Sistema", "Revisão", "Qtd Linhas", "Qtd Linhas Calculadas", "Resp. Projetista", "Resp. Flex.", "Retrabalho",
        "Liberado (F1)", "Em Análise (F2)", "Calculado (F3)", "Ajustado (F4)","Status Atual",  "Horas Totais",  "Conexão","Link"  ]
    var table = document.createElement('TABLE');
    table.border = '0.1';
    table.id = "TabelaSistemasT";
    table.classList.add("TabelaFlex");
    table.setAttribute("style", "max-height: 250px;");
    let thead = document.createElement('thead');
    thead.style.display = "table"
    thead.style.tableLayout = "fixed"
    let thr = document.createElement('tr');

    fieldTitles.forEach((fieldTitle) => {
        let th = document.createElement('th');
        th.appendChild(document.createTextNode(fieldTitle));
        thr.appendChild(th);
           
    });
    let DivScr = document.createElement('td');
    DivScr.appendChild(document.createTextNode(""));
    thr.appendChild(DivScr);
    DivScr.style.width="16.5px"
    DivScr.style.backgroundColor = "#343a40"
    thead.appendChild(thr);
    table.appendChild(thead);
    var tableBody = document.createElement('TBODY');
    tableBody.classList.add("tbodyTab")
    table.appendChild(tableBody);

    for (var i = 0; i < DadosDetalhesSistemas.length; i++)
    {

        var tr = document.createElement('TR');
        tr.style.display = "table"
        tr.style.tableLayout = "fixed"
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
            tdLink.classList.add("Status")
            var TxtLink = `<button type="button" onclick="MostrarModalReportsSistema(${DadosDetalhesSistemas[i]["ID"]})" class="btn btn-primary btn-block btnReports" style="margin-bottom: 1px">Acessar</button>`
            var DivLink = document.createElement("div")
            DivLink.innerHTML = TxtLink
            DivLink.style.overflow = "hidden"
            DivLink.style.maxHeight = "18px"
            DivLink.title = "Acessar Reports";
            tdLink.appendChild(DivLink);
            tr.appendChild(tdLink);
     
    }
    myTableDiv.appendChild(table);
>>>>>>> devel


 $('#TabelaSistemasT').excelTableFilter({captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' }});
     InicializarRodape(true);
    //console.log(DadosDetalhesSistemas)
}
<<<<<<< HEAD
=======
async function MostrarModalReportsSistema(IDSistema) {
    $("#loaderTabelaReports").modal("show")
    var DivTabela = document.getElementById("ModalReportsSistemaTabela");
    DivTabela.innerHTML = "";
    var Sistema;
    for (var i = 0; i < SistemasOS.length; i++)
    {
        if (SistemasOS[i].tb_sf_id == IDSistema)
        {
            Sistema = SistemasOS[i];
            break;
        }
    }

    AtualizarDisponibilidadeModelo3D(IDSistema);
    $("#TituloModalReportSistema").html(`Reports do Sistema ${Sistema.tb_sf_name} - R${Sistema.tb_sf_rev}`)
    $("#ModalReportsSistema").modal('show')
    await CarregarTabelaArquivos(IDSistema);
    $("#loaderTabelaReports").modal("hide")
}
async function CarregarTabelaArquivos(IDSistema) {


    $("#id_NomeDoArquivo").val("")
    $("#DescricaoArquivo").val("")
    $('#id_NomeDoArquivolbl').html("Selecione um arquivo");
    var StatusSistema = RetornaStatusSistema(IDSistema);
    var Arquivos = await GetArquivosSistema(IDSistema);
    if (Arquivos.length == 0)
    {
        Arquivos.push({ "tb_frf_desc": "Sem arquivos cadastrados!" });
    }
    var DivTabela = document.getElementById("ModalReportsSistemaTabela");
    DivTabela.innerHTML = "";
    var LarguraDados = 75;
    var LarguraData = 120;
    var LarguraResponsavel = 120;
    var fieldTitles = ["Descrição", "Responsável", "Data", "Extensão", "Download"];
    if (!StatusSistema.includes("F3") && !StatusSistema.includes("F4"))
    {
        fieldTitles.push("Excluir")
        $("#UploadArquivoReport").show()
    }
    else
    {
        $("#UploadArquivoReport").hide()
    }
    var table = document.createElement('TABLE');
    var TitulosDados = ["Extensão", "Data", "Download", "Excluir"];
    var TitulosFiltrar = ["Descrição", "Responsável", "Data", "Extensão",];

    table.border = '0.1';
    table.id = "TabelaArquivosReportsT";
    table.classList.add("TabelaFlex");
    table.setAttribute("style", "max-height: 130px;");
    let thead = document.createElement('thead');
    thead.classList.add("LarguraHead");
    thead.style.display = "table";
    thead.style.tableLayout = "fixed";
    thead.style.fontSize = "80%";
    let thr = document.createElement('tr');

    fieldTitles.forEach((fieldTitle) => {
        let th = document.createElement('th');
        th.appendChild(document.createTextNode(fieldTitle));
        thr.appendChild(th);
        if (TitulosDados.includes(fieldTitle))
            th.style.width = LarguraDados + "px";
        if (fieldTitle == "Responsável")
            th.style.width = LarguraResponsavel + "px";
        if (fieldTitle == "Data")
            th.style.width = LarguraData + "px";
        if (TitulosFiltrar.includes(fieldTitle))
            th.classList.add("TabelaArquivoFiltrar");

    });

    thead.appendChild(thr);
    table.appendChild(thead);
    var tableBody = document.createElement('TBODY');
    tableBody.classList.add("tbodyTab");
    table.appendChild(tableBody);
    for (var i = 0; i < Arquivos.length; i++)
    {
        var tr = document.createElement('TR');
        tr.style.display = "table";
        tr.style.tableLayout = "fixed";
        tr.style.fontSize = "80%";
        tableBody.appendChild(tr);

        tr.onmouseover = function () {
            this.style.backgroundColor = "#FF9A0080";
        };

        tr.onmouseleave = function () {
            this.style.backgroundColor = 'white';
        };



        var tdDesc = document.createElement('TD');
        var TxtDesc = "";
        if (Arquivos[i].tb_frf_desc)
            TxtDesc = Arquivos[i].tb_frf_desc;
        var DivDesc = document.createElement("div");
        DivDesc.innerHTML = TxtDesc;
        DivDesc.style.overflow = "hidden";
        DivDesc.style.textOverflow = "Ellipsis";
        DivDesc.style.maxHeight = "18px";
        DivDesc.title = TxtDesc;
        DivDesc.style.whiteSpace = "nowrap";
        tdDesc.appendChild(DivDesc);
        tdDesc.dataset.valor = TxtDesc;
        tr.appendChild(tdDesc);

        var tdResp = document.createElement('TD');
        if (Arquivos[i].tb_frf_pers)
        {
            tdResp.appendChild(document.createTextNode(RetornaInicialUser(Arquivos[i].tb_frf_pers)));
        }

        else
        {
            tdResp.appendChild(document.createTextNode(''));
        }
        tdResp.width = LarguraResponsavel + "px";
        tr.appendChild(tdResp);

        var TdData = document.createElement('TD');
        var TxtData = "";
        if (Arquivos[i].tb_frf_dt_up)
        {
            var Data = new Date(Arquivos[i].tb_frf_dt_up);
            TxtData = Data.toLocaleDateString() + " " + Data.toLocaleTimeString();
        }
        TdData.classList.add("Status");
        var DivData = document.createElement("div");
        DivData.innerHTML = TxtData;
        DivData.style.overflow = "hidden";
        DivData.style.textOverflow = "Ellipsis";
        DivData.style.maxHeight = "18px";
        DivData.title = TxtData;
        DivData.style.whiteSpace = "nowrap";
        TdData.appendChild(DivData);
        TdData.style.width = LarguraData + "px";
        tr.appendChild(TdData);

        var TdExt = document.createElement('TD');
        if (Arquivos[i].tb_frf_file)
        {
            var Extensao = Arquivos[i].tb_frf_file.split('.').pop().toUpperCase();
            TdExt.appendChild(document.createTextNode(Extensao));
        }

        else
        {
            TdExt.appendChild(document.createTextNode(''));
        }
        TdExt.width = LarguraDados + "px";
        tr.appendChild(TdExt);


        if (Arquivos[i].tb_frf_file)
        {
            var tdDownload = document.createElement('TD');
            var txtDownload = `<a href="/app/flexibilidade/DownloadArquivoReport/${Arquivos[i].tb_frf_id}/" download target="_blank" style="margin-top: 1px">Download</a>`
            var DivDownload = document.createElement("div")
            DivDownload.innerHTML = txtDownload
            DivDownload.style.overflow = "hidden"
            DivDownload.style.maxHeight = "18px"
            DivDownload.title = "Baixar Arquivo";
            DivDownload.style.whiteSpace = "nowrap"
            DivDownload.style.marginLeft = "5px"
            DivDownload.style.marginRight = "5px"
            tdDownload.appendChild(DivDownload);
            tdDownload.style.width = LarguraDados + "px"
            tr.appendChild(tdDownload);
        }
        else
        {
            var tdDownload = document.createElement('TD');
            tdDownload.appendChild(document.createTextNode(''));
            tdDownload.width = LarguraDados + "px";
            tr.appendChild(tdDownload);
        }
        if (!StatusSistema.includes("F3") && !StatusSistema.includes("F4"))
        {
            if (Arquivos[i].tb_frf_file)
            {
                var tdExcluir = document.createElement('TD');
                var TxtExcluir = `<button type="button" onclick="ExcluirArquivo(${Arquivos[i].tb_frf_id}, ${IDSistema})" class="btn btn-danger btn-block btnHist">Excluir</button>`
                var DivExcluir = document.createElement("div")
                DivExcluir.innerHTML = TxtExcluir
                DivExcluir.style.overflow = "hidden"
                DivExcluir.style.maxHeight = "18px"
                DivExcluir.title = "Excluir Arquivo";
                DivExcluir.style.whiteSpace = "nowrap"
                DivExcluir.style.marginLeft = "5px"
                DivExcluir.style.marginRight = "5px"
                tdExcluir.appendChild(DivExcluir);
                tdExcluir.style.width = LarguraDados + "px"
                tr.appendChild(tdExcluir);
            }
            else
            {
                var tdExcluir = document.createElement('TD');
                tdExcluir.appendChild(document.createTextNode(''));
                tdExcluir.width = LarguraDados + "px";
                tr.appendChild(tdExcluir);
            }
        }
    }
    DivTabela.appendChild(table);

    $('#TabelaArquivosReportsT').excelTableFilter({ columnSelector: '.TabelaArquivoFiltrar', captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' } });



}
async function AtualizarDisponibilidadeModelo3D(IDSistema) {
    var TodosInfoImports = await RetornaTodosInfoImports()
    var Sistema;
    var BotaoMostrar3D = document.getElementById("BotaoAcessarReport3D")
    var InputDisponibilidade = document.getElementById("StatusReport3D")
    for (var i = 0; i < SistemasOS.length; i++)
    {
        if (SistemasOS[i].tb_sf_id == IDSistema)
        {
            Sistema = SistemasOS[i];
            break;
        }
    }
    if (Sistema.tb_sf_id_inim)
    {
        BotaoMostrar3D.disabled = false;
        InputDisponibilidade.value = "Disponível"
        InputDisponibilidade.classList.remove("InputDisponibilidade3DNAO")
        InputDisponibilidade.classList.add("InputDisponibilidade3DSIM")
       


        for (var i = 0; i < TodosInfoImports.length; i++)
        {
            if (TodosInfoImports[i].id == Sistema.tb_sf_id_inim)
            {
                var Link = `/app/flexibilidade/DetalhesSistema/${TodosInfoImports[i].os}/${TodosInfoImports[i].sistema}/${TodosInfoImports[i].revisão}/`
                document.getElementById("BotaoAcessarReport3D").onclick = function () { window.open(Link, '_blank') }
            }
        }
        //document.getElementById("BotaoAcessarReport3D").onclick = function () { window.open(`/app/flexibilidade/DetalhesSistema/${}`, '_blank') }
        //contem 3d
    }
    else
    {
        BotaoMostrar3D.disabled = true;
        InputDisponibilidade.value = "Indisponível"
        InputDisponibilidade.classList.remove("InputDisponibilidade3DSIM")
        InputDisponibilidade.classList.add("InputDisponibilidade3DNAO")
       

        //não contém 3D
    }

}
>>>>>>> devel
function RetornaHorasSistema(Sistema)
{
    var Horas = 0;
    for(var i = 0; i < HourPersonFlex.length; i++)
    {
        if(HourPersonFlex[i].tb_hpf_id_sf == Sistema.tb_sf_id)
        {
            Horas += HourPersonFlex[i].tb_hpf_hour
        }
<<<<<<< HEAD

=======
>>>>>>> devel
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
<<<<<<< HEAD
     var DadosGrafico = []
     for(var i = 0; i < RevLinhasHoras.length; i++)
     {
        DadosGrafico.push({label: "R" + RevLinhasHoras[i].Rev, data:[Math.round(RevLinhasHoras[i].Horas/RevLinhasHoras[i].QtdLinhas*100)/100]})
     }
     if(DadosGrafico.length == 0)
     {
        DadosGrafico.push({label: "Sem Linhas Calculadas", data:[1]})
=======

     var LabelsRevs = []
     var DadosRevs = []
     var CoresBackground = []
     for(var i = 0; i < RevLinhasHoras.length; i++)
     {
        LabelsRevs.push("R" + RevLinhasHoras[i].Rev)
        DadosRevs.push(Math.round(RevLinhasHoras[i].Horas/RevLinhasHoras[i].QtdLinhas*100)/100)
        CoresBackground.push(CoresCrescentes[i+2])
     }
     if(DadosRevs.length == 0)
     {
        LabelsRevs.push("Sem Linhas Calculadas")
        DadosRevs.push(1)
        CoresBackground.push(CoresCrescentes[2])
>>>>>>> devel
     }
     var HorasLinhaTotal = Math.round(QtdHorasTotal/QtdLinhasTotal*100)/100
     if(HorasLinhaTotal)
     {
<<<<<<< HEAD
        $("#HorasLinhaGeral").html(HorasLinhaTotal)
     }
     else
     {
        $("#HorasLinhaGeral").html("Sem linhas calculadas")
=======
         $("#HorasLinhaGeralCard").html(HorasLinhaTotal)
         $("#HorasLinhaGeralCard").prop('title', "");
     }
     else
     {
         $("#HorasLinhaGeralCard").html("0")
         $("#HorasLinhaGeralCard").prop('title', "Sem Linhas Calculadas");
>>>>>>> devel
     }
     var HorasLinhaR0R1 = Math.round(QtdHorasR0R1/QtdLinhasR0R1*100)/100
     if(HorasLinhaR0R1)
     {
<<<<<<< HEAD
        $("#HorasLinhaR0R1").html(HorasLinhaR0R1)
     }
     else
     {
        $("#HorasLinhaR0R1").html("Sem linhas calculadas")
=======
         $("#HorasLinhaR0R1Card").html(HorasLinhaR0R1)
         $("#HorasLinhaR0R1Card").prop('title', "");
     }
     else
     {
         $("#HorasLinhaR0R1Card").html("0")
         $("#HorasLinhaR0R1Card").prop('title', "Sem Linhas Calculadas em R0 ou R1");
>>>>>>> devel
     }
     var HorasLinhasDemais = Math.round(QtdHorasDemais/QtdLinhasDemais*100)/100
     if(HorasLinhasDemais)
     {
<<<<<<< HEAD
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
=======
         $("#HorasLinhaRS").html(HorasLinhasDemais)
         $("#HorasLinhaRS").prop('title', "");
     }
     else
     {
         $("#HorasLinhaRS").html("0")
         $("#HorasLinhaRS").prop('title', "Sem Linhas Calculadas em R2 ou Maior");
     }
    //console.log(DadosGrafico)
    const data = {
          labels: LabelsRevs,
          datasets: [{
            label: 'Horas/Linha por Revisão',
            data: DadosRevs,
            backgroundColor: CoresBackground,
            hoverOffset: 10,
            hoverBorderWidth: 5
          }]
        };
    var ContainerGrafico = document.getElementById("graficoHorasLinha")
         ContainerGrafico.innerHTML = ""
         var Canvas = document.createElement('canvas');
         Canvas.style.width = "50%"
         Canvas.style.height = "200px"
         Canvas.height = "200px"
         ContainerGrafico.append(Canvas)
         var chart = new Chart(Canvas, {
            type: 'pie',
            data: data,
            options:
            {
              responsive: true,
              maintainAspectRatio: false,
               layout: {
                  padding: {
                       bottom: 10,
                       top: 10,
                       right: 10,
                       left: 10
                  }
               },
            plugins:
            {
                tooltip: {
                    callbacks: {
                        label: function (tooltipItems, data)
                        {
                            return (tooltipItems.label + ": " + tooltipItems.formattedValue + "h")
                        }
                    }
                },
                title:
                {
                    display: false,
                    text: "Horas / Linha por revisão",
                    font: {
                        size: 14
                    },
                    color: "#000000"
                },
                  legend: {
                        display: false,
                        position: 'top',
                        labels: {
                            generateLabels: function(chartb) {
                                var data = chartb.data;
                                if (data.labels.length && data.datasets.length) {
                                    return data.labels.map(function(label, i) {
                                        var ds = data.datasets[0];
                                        var meta = chartb.getDatasetMeta(0);
                                        // We get the value of the current label
                                        var value = chartb.config._config.data.datasets[0].data[i];
                                        var Porcentagem = (Math.round((parseFloat(value)*10000/TotalLinhasFiltro))/100)
                                        return {
                                            // Instead of `text: label,`
                                            // We add the value to the string
                                                text: label + ": " + value + "h ",
                                                fillStyle: CoresBackground[i],
                                                lineWidth: 0,
                                                hidden: isNaN(ds.data[i]) || meta.data[i].hidden,
                                                index: i
                                        };
                                    });
                                } else {
                                    return [];
                                }
                            }
                        }
                    }
              },
             }
        });

>>>>>>> devel
}
function PreencherGraficoProgresso(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4)
{
    var QtdNaoCalculadas = QtdLinhasF0 + QtdLinhasF1 + QtdLinhasF1R + QtdLinhasF2;
    var QtdCalculadas = QtdLinhasF3 + QtdLinhasF4;
<<<<<<< HEAD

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
=======
    var LabelsProg = ["Linhas Calculadas", "Linhas Não Calculadas"]
    var DadosProg = [QtdCalculadas, QtdNaoCalculadas];
    var CoresBackground = [Cores[4], "#ff6060"]

             const data = {
          labels: LabelsProg,
          datasets: [{
            label: 'Progresso',
            data: DadosProg,
            backgroundColor: CoresBackground,
            hoverOffset: 10,
            hoverBorderWidth: 5
          }]
        };
    var ContainerGrafico = document.getElementById("graficoProgresso")
         ContainerGrafico.innerHTML = ""
         var Canvas = document.createElement('canvas');
         Canvas.style.height = "200px"
         Canvas.height = "200px"
         ContainerGrafico.append(Canvas)
         var chart = new Chart(Canvas, {
            type: 'doughnut',
            data: data,
            options:{
             cutout: 50,
              responsive: true,
              maintainAspectRatio: false,
              layout: {
                  padding: {
                      bottom: 10,
                      top: 10,
                      right: 10,
                      left: 10
                  }
               },
               plugins:
               {
                   tooltip: {
                       callbacks: {
                           label: function (tooltipItems, data) {

                               var value = tooltipItems.formattedValue;
                               var Porcentagem = (Math.round((parseFloat(value) * 10000 / TotalLinhasFiltro)) / 100)
                               return (tooltipItems.label + ": " + tooltipItems.formattedValue + " (" + Porcentagem + "%)")
                           },
                         
                       }
                   },
                  legend: {
                        display: false,
                        position: 'top',
                        labels: {
                            generateLabels: function(chartb) {
                                var data = chartb.data;
                                if (data.labels.length && data.datasets.length) {
                                    return data.labels.map(function(label, i) {
                                        var ds = data.datasets[0];
                                        var meta = chartb.getDatasetMeta(0);
                                        // We get the value of the current label
                                        var value = chartb.config._config.data.datasets[0].data[i];
                                        var Porcentagem = (Math.round((parseFloat(value)*10000/TotalLinhasFiltro))/100)
                                        return {
                                            // Instead of `text: label,`
                                            // We add the value to the string
                                                text: label + ": " + value + " (" + Porcentagem + "%)",
                                                fillStyle: CoresBackground[i],
                                                lineWidth: 0,
                                                hidden: isNaN(ds.data[i]) || meta.data[i].hidden,
                                                index: i
                                        };
                                    });
                                } else {
                                    return [];
                                }
                            }
                        }
                    }
              },


              }
        });
    /*$.plot('#graficoProgresso', Data, {
>>>>>>> devel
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

<<<<<<< HEAD
   });
}
function PreencherTabelaStatusLinhas(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
{
=======
   }
   );*/
}
function PreencherTabelaStatusLinhas(QtdLinhasF0, QtdLinhasF1,QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
{

>>>>>>> devel
    var TotalLinhas = QtdLinhasF0+QtdLinhasF1+QtdLinhasF1R+QtdLinhasF2+QtdLinhasF3+QtdLinhasF4
    var ProgressoF0 = (QtdLinhasF0 / TotalLinhas)
    var ProgressoF1 = (QtdLinhasF1  / TotalLinhas)
    var ProgressoF1R = (QtdLinhasF1R / TotalLinhas)
    var ProgressoF2 = (QtdLinhasF2  / TotalLinhas)
    var ProgressoF3 = (QtdLinhasF3  / TotalLinhas)
<<<<<<< HEAD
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
=======
    var ProgressoF4 = (QtdLinhasF4 / TotalLinhas)
    if (QtdLinhasF0 == 0) QtdLinhasF0 = 0.0001;
    if (QtdLinhasF1 == 0) QtdLinhasF1 = 0.0001;
    if (QtdLinhasF1R == 0) QtdLinhasF1R = 0.0001;
    if (QtdLinhasF2 == 0) QtdLinhasF2 = 0.0001;
    if (QtdLinhasF3 == 0) QtdLinhasF3 = 0.0001;
    if (QtdLinhasF4 == 0) QtdLinhasF4 = 0.0001;
    var ProgressoTotal = (QtdLinhasF0*StatusF0.tb_st_weitgh + QtdLinhasF1*StatusF1.tb_st_weitgh + QtdLinhasF1R*StatusF1R.tb_st_weitgh + QtdLinhasF2*StatusF2.tb_st_weitgh + QtdLinhasF3*StatusF3.tb_st_weitgh + QtdLinhasF4*StatusF4.tb_st_weitgh);
    var DadosProg = [QtdLinhasF0, QtdLinhasF1, QtdLinhasF1R, QtdLinhasF2, QtdLinhasF3, QtdLinhasF4, ProgressoTotal]
    var CoresBackground = ["#e7eb9d", "#f8b65e", "#cea774", "#ff6060", "#6efa75", "#6e90fa", "#444e4a"]
    var LabelsProg = ["F0 (Ag. Tubulação)", "F1 (Lib. p/ cálculo)", "F1.1 (Para revisão)","F2 (Em análise)", "F3 (Calculado)","F4 (Tub. Ajustada)", "Progresso Geral"  ]
     const data = {
          labels: LabelsProg,
          datasets: [{
            label: 'Progresso',
            data: DadosProg,
            backgroundColor: CoresBackground,
            hoverOffset: 10,
            hoverBorderWidth: 2
          }]
        };
    var ContainerGrafico = document.getElementById("StatusLinhas")
         ContainerGrafico.innerHTML = ""
         var Canvas = document.createElement('canvas');
         Canvas.style.height = "200px"
         Canvas.height = "200px"
         ContainerGrafico.append(Canvas)
         var chart = new Chart(Canvas, {
            type: 'bar',
            data: data,
            options:
            {
                responsive: true,
                maintainAspectRatio: false,
                layout: {
                  
               },
                events: [],
                animation: {
                    duration: 1,
                    onComplete: function (chartInstance) {
                        var ctx = chartInstance.chart.ctx;
                        ctx.textAlign = 'left';
                        ctx.textBaseline = 'middle';
                         this.data.datasets.forEach(function(dataset, i) {
                        var meta = chartInstance.chart._metasets[i];
                        meta.data.forEach(function(bar, index) {
                            if (dataset.data[index] > 0) {
                               if(index == 6)
                               {
                                    var data = dataset.data[index];
                                    var Porcentagem = (Math.round((parseFloat(data)*10000/TotalLinhasFiltro))/100)
                                    ctx.fillText(Porcentagem + "%", meta.data[index].x + 4, meta.data[index].y + 1);
                               }
                               else
                               {
                                   var data = Math.round(dataset.data[index]);
                                    var Porcentagem = (Math.round((parseFloat(data)*10000/TotalLinhasFiltro))/100)
                                    ctx.fillText(data + " (" + Porcentagem + "%)", meta.data[index].x + 4, meta.data[index].y + 1);
                                }
                            }
                        });
                    })
                },
                },
                plugins:
                {
                    legend:
                    {
                        display: false,
                    },
                     tooltip: {
                        enabled: false,
                        callbacks: {
                          label: function(tooltipItems, data) {
                                if(tooltipItems.label == "Progresso Geral")
                                {
                                    var Porcentagem = (Math.round((parseFloat(tooltipItems.formattedValue.replace(',','.'))*10000/TotalLinhasFiltro))/100)
                                    return Porcentagem + "%";
                                }
                                else
                                {
                                    var Porcentagem = (Math.round((parseFloat(tooltipItems.formattedValue.replace(',','.'))*10000/TotalLinhasFiltro))/100)
                                   return(tooltipItems.formattedValue + " Linhas ("+Porcentagem+"%)")
                                }
                            },
                        }
                      },


                },
                 scales: {
                  x: {
                  suggestedMax: TotalLinhas,
                  display: false,
                    grid: {
                      display: false,
                      drawBorder: false,
                      drawOnChartArea: false,
                      drawTicks: false,
                    }
                  },
                   y: {
                    grid: {
                      display: false,
                      drawBorder: false,
                      drawOnChartArea: false,
                      drawTicks: false,
                    }
                  }},
                 indexAxis: 'y',
                 responsive: true,
                 maintainAspectRatio: false,
                 elements:
                {
                  bar:
                  {
                    borderWidth: 2,
                  }
                },
              }
        });

}

>>>>>>> devel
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
        if(Colunas > 2 || i==0)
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
    thead.style.display = "table"
    thead.style.border = "0"
    thead.style.tableLayout = "fixed"
    thead.style.fontSize = "80%"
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
    let td16 = document.createElement('td');
    let td17 = document.createElement('td');
    td16.style.width = '8px'
    td17.style.width = '8px'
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
    tr.appendChild(td16);
    tr.appendChild(td17);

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

<<<<<<< HEAD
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
=======
function RetornaStatusSistema(IDSistema) {
    var Sistema;
    for (var i = 0; i < SistemasOS.length; i++)
    {
        if (SistemasOS[i].tb_sf_id == IDSistema)
        {
            Sistema = SistemasOS[i];
            break;
        }
    }
    var Datas = RetornaDataStatusEHoras(Sistema, StatusF0, StatusF1, StatusF1R, StatusF2, StatusF3, StatusF4)
    var StatusAtual = StatusF0.tb_st_work_status
    if (Datas[0] != null)
    {
        StatusAtual = StatusF1.tb_st_work_status
    }
    if (Datas[1] != null)
    {
        StatusAtual = StatusF1R.tb_st_work_status
    }
    if (Datas[2] != null)
    {
        StatusAtual = StatusF2.tb_st_work_status
    }
    if (Datas[3] != null)
    {
        StatusAtual = StatusF3.tb_st_work_status
    }
    if (Datas[4] != null)
    {
        StatusAtual = StatusF4.tb_st_work_status
    }
    return StatusAtual;
>>>>>>> devel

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
async function GetArquivosSistema(IDSistema) {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/RetornaArquivosReportSistema/",
        method: "GET",
        data: { IDSIS: IDSistema }
    });

    return request;
}
async function GetHourPersonFlexOS(OS){

<<<<<<< HEAD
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
=======
 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaHourPersonFlexOS/",
      method: "GET",
      data: { os: OS }
    });
>>>>>>> devel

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
async function RetornaTodosInfoImports() {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/TodosInfoImports/",
        method: "GET",
        data: {}
    });

    return request;
}
<<<<<<< HEAD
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
=======
>>>>>>> devel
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
<<<<<<< HEAD
=======
async function GetPipeFlexTime(OS){

 let request;
      request = await $.ajax({
      url: "/app/flexibilidade/flxdash/RetornaPipeFlexTime/",
      method: "GET",
      data: { os: OS }
    });

   return request;

}
>>>>>>> devel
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
