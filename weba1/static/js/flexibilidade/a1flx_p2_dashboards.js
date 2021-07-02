var tf;
var OS = "";
window.onload = async function() {
    OS = $("#OS").html();
    var Pipes = await GetPipesFlex();
    var Sistemas = await GetSistemasFlex();
    console.log(Pipes)
    CriarPlanilhaSistemas(Sistemas)
};
function CriarPlanilhaSistemas(Sistemas)
{
    var data = [];
    for(var i = 0; i < Sistemas.length; i++)
    {
        data.push([Sistemas[i].Sistema, Sistemas[i].Revisao, Sistemas[i].QtdLinhas, Sistemas[i].QtdLinhasCalculadas, Sistemas[i].RespProjetista, Sistemas[i].RespFlexibilidade, Sistemas[i].Retrabalho, Sistemas[i].DataF1, Sistemas[i].DataF2, Sistemas[i].DataF3, Sistemas[i].DataF4, Sistemas[i].Status, Sistemas[i].Horas.toString().replace('.',','), Sistemas[i].ConexaoSistema, Sistemas[i].Link]);
    }

    var table = jspreadsheet(document.getElementById('TabelaSistemas'), {
        hideIndex:true,
        data:data,
        selectionCopy: false,
        rowDrag: false,
        contextMenu: false,
        columns: [
            { type: 'text', title:'Sistema', readOnly:true,  },
            { type: 'text', title:'Revisão', readOnly:true,  },
            { type: 'text', title:'Qtd Linhas', readOnly:true, },
            { type: 'text', title:'Qtd Linhas Calculadas', readOnly:true, },
            { type: 'text', title:'Resp. Projetista', readOnly:true,  },
            { type: 'text', title:'Resp. Flex.', readOnly:true,  },
            { type: 'text', title:'Retrabalho', readOnly:true, },
            { type: 'text', title:'Liberado(F1)', readOnly:true, },
            { type: 'text', title:'Em Análise(F2)', readOnly:true,},
            { type: 'text', title:'Calculado(F3)', readOnly:true, },
            { type: 'text', title:'Ajustado(F4)', readOnly:true, },
            { type: 'text', title:'Status Atual', readOnly:true, },
            { type: 'text', title:'Horas Totais', readOnly:true, },
            { type: 'text', title:'Conexão', readOnly:true, },
            { type: 'text', title:'Link', readOnly:true,},

         ],
    });

    table.table.id = "TabelaSistemasT";
    var filtersConfig = {
        base_path: '/../static/js/flexibilidade/',
        state: {
          types: ['hash'],
          filters: true,
          page_number: true,
          page_length: true,
          sort: true
        },
        popup_filters: true,
        responsive: true,
         grid_layout: {
          width: '100%'
        },
        highlight_keywords: true,
        caseSensitive:true,
        paging: {
          results_per_page: ['Resultados: ', [25,50,150,300]]
        },
        btn_reset: true,
        loader: true,
        status_bar: true,
        col_0: 'none',
        col_1: 'checklist',
        col_2: 'checklist',
        col_3: 'checklist',
        col_4: 'checklist',
        col_5: 'checklist',
        col_6: 'checklist',
        col_7: 'checklist',
        col_8: 'checklist',
        col_9: 'checklist',
        col_10: 'checklist',
        col_11: 'checklist',
        col_12: 'checklist',
        col_13: 'checklist',
        col_14: 'checklist',
        col_15: 'checklist',
        col_widths: ['0px', '90px', '90px', '90px', '90px', '90px', '90px', '90px', '110px', '110px', '110px', '110px', '200px', '90px', '90px', '90px'],
        col_types : [ 'string','string', 'string', 'string', 'string', 'string', 'string', { type: 'date',locale: 'fr'},
        { type: 'date',locale: 'fr' }, { type: 'date', locale: 'fr' }, { type: 'date',locale: 'fr' }, 'string', 'string', 'string',{ type: 'formatted-number', decimal: ',', thousands: '.' }, 'string', 'string'],
          extensions:[
            {

                decimal_precision: [2, 2],

            }
        ]
    };
    tf = new TableFilter('TabelaSistemasT', filtersConfig);
    tf.onAfterFilter = onAfterFilter;
    tf.onFiltersLoaded = onAfterFilter;
    tf.init();


}
function onAfterFilter(o)
 {
    var LinhasFiltradas = tf.getValidRows();
    console.log(LinhasFiltradas);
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
