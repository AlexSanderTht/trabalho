/* ------------------------------------------------ ABA GERAÇÃO ----------------------------------------------------- */
function EscolheOpcao(){
    document.addEventListener("DOMContentLoaded", function () {
        const dropdown = document.getElementById("dropdownVariables");
        const variaveis = ["Opção 1", "Opção 2", "Opção 3"];
    
        variaveis.forEach(variavel => {
            const option = document.createElement("option");
            option.value = variavel;
            option.textContent = variavel;
            dropdown.appendChild(option);
        });
    });
}

function handleSelection(value) {
    console.log("Você selecionou:", value);
}

function Download_PlanoDC() {
    $('#baixar-bobinas').off('click').on('click', function (e) {
        const btn = $(this);
        btn.prop('disabled', true).text('Gerando...');
        $.ajax({
            url: '/app/eletrica/a1pro/PlanoDeCorte/PlanoDeCorteToExcel/',
            method: 'GET',
            xhr: function () {
                const xhr = new XMLHttpRequest();
                xhr.responseType = 'blob';
                return xhr;
            },
            success: function(response, status, xhr) {
                const blob = new Blob([response], {
                    type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
                });

                const link = document.createElement('a');
                link.href = URL.createObjectURL(blob);
                link.download = 'Download_bobinas.xlsx';

                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                URL.revokeObjectURL(link.href);
            },
            error: function(xhr, status, error) {
                alert('Erro ao gerar o arquivos');
            },
            complete: function() {
                btn.prop('disabled', false).text('Baixar Bobinas');


            }

        });
    });
}

$(document).ready(function () {
    Download_PlanoDC();
});
function ExcelPlanoDeCorte() {

        const csrf = document.getElementsByName("csrfmiddlewaretoken")
        $.ajax({
                type: "GET",
                url: "/app/eletrica/a1pro/PlanoDeCorte/PlanoDeCorteToExcel/",
                headers:{'X-CSRFToken': csrf},
                dataType: "json",
                data: {'teste': 'teste'},
                success: function (data) {
                }
            })
}
/* ------------------------------------------------ ABA GERAÇÃO ----------------------------------------------------- */


