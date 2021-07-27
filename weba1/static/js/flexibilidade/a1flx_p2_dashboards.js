var tf;
var OS = "";
var Areas = []
var TextoEmBranco = "(Em Branco)";
var LinhasOS = []
window.onload = async function() {

    OS = $("#OS").html();
    var Pipes = await GetPipesFlex();
    var Sistemas = await GetSistemasFlex();
    LinhasOS = await GetLinhasOS(OS)
    console.log(LinhasOS)
    PreencherStatusLinhas();
    PreencherArea(Pipes);
    //console.log(Pipes)
    CriarPlanilhaSistemas(Sistemas);
    CriarPlanilhaLinhas(Pipes);
    $("#loaderGERAL").hide();
    $("#PaginaToda").show();
    alert("a")
};
function PreencherStatusLinhas()
{
    var StatusLinhas = document.getElementById("StatusLinhas");
    StatusLinhas.innerHtml = "";
    var Container = document.createElement("div")
    Container.classList.add("container")
    StatusLinhas.appendChild(Container)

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
function PreencherArea(Pipes)
{
    for(var i = 0; i < Pipes.length; i++)
    {
        if(!Areas.includes(Pipes[i].Area))
        {
            Areas.push(Pipes[i].Area)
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
                 A.innerHTML = "(Em Branco)";
            }
            Colunas++;
        }
    }
    var LinhaInferior = document.createElement("div");
    LinhaInferior.innerHTML=`<div class="list-group-item-warning card-footer CursPointer"><b>Aplicar Filtros</b></div>`;
    DivParent.append(LinhaInferior)
    LinhaInferior.setAttribute("onclick","AplicarFiltro()");

}
function AplicarFiltro()
{
    var Selecionados = []
    var Botoes = document.getElementsByClassName("BotoesAreas")
    for(var i = 0; i < Botoes.length; i++)
    {
        if(Botoes[i].getAttribute('data-selecionado') == 1)
        {
            if(Botoes[i].innerText == TextoEmBranco)
            {
                Selecionados.push("");
            }
            else
            {
                Selecionados.push(Botoes[i].innerText);
            }

        }
    }
    console.log(Selecionados);
    $("#collapseOne").collapse('hide')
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
