$(document).ready(function() {
    const osnum = getCookie('OS');
    const area = getCookie('Area');
    $.ajax({
        type: "GET",
        data: {'OSA1PRO': osnum},
        url: "/app/eletrica/a1pro/PaineisOrigemDiagramaInterligacao/",
        success: function (data){
            document.getElementById('painels_origem').innerHTML = `<option class="px-2 rounded text-truncate">---</option>`;
            for (let i = 0; i < data['PAINEIS ORIGEM'].length; i++) {
                let novoItem = data['PAINEIS ORIGEM'][i];
                let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                document.getElementById('painels_origem').innerHTML += new_option;
            }
            },
        });
});


function GerarDiagramaInterligacao() {
    const area = getCookie('Area');
    const osnum = getCookie('OS');
    const numero_a1 = document.getElementById('numero_a1').value;
    const numero_cliente = document.getElementById('numero_cliente').value;
    const descricao_documento = document.getElementById('descricao_documento').value;
    const descricao_area = document.getElementById('descricao_area').value;
    const diagrama_funcional = document.getElementById('diagrama_funcional').value;
    const revisao_a1 = document.getElementById('revisao_a1').value;
    const revisao_cliente = document.getElementById('revisao_cliente').value;
    let painel_origem = document.getElementById('painels_origem').selectedOptions[0].text;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    dicionario_cabecalho = {'OSA1PRO': osnum,
                            'AREA': area,
                            'NUMERO A1': numero_a1,
                            'NUMERO CLIENTE': numero_cliente,
                            'DESCRICAO DOCUMENTO': descricao_documento,
                            'DESCRICAO AREA': descricao_area,
                            'DIAGRAMA FUNCIONAL': diagrama_funcional,
                            'REVISAO A1': revisao_a1,
                            'REVISAO CLIENTE': revisao_cliente,
                            'PAINEL ORIGEM': painel_origem}
    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/GerarDiagramaInterligacao/",
        headers:{'X-CSRFToken':csrf},
        dataType: "json",
        data: {'data': JSON.stringify(dicionario_cabecalho)},
        success: function(data) {
        }
    });
}


    function getCookie(name) {
        var cookies = document.cookie.split(';');
        for (var i = 0; i < cookies.length; i++) {
            var cookie = cookies[i].trim();
            if (cookie.startsWith(name + '=')) {
                return cookie.substring(name.length + 1);
            }
        }
        return null;
    }


