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

$(document).ready(function () {
    DownloadPlano();
});

function ExcelPlanoDeCorte() {
    $('#baixar-bobinas').off('click').on('click', function (e) {
        const btn = $(this);
        btn.prop('disabled', true).text('Gerando...');
        const csrf = document.getElementsByName("csrfmiddlewaretoken")
        $.ajax({
                type: "GET",
                url: "/app/eletrica/a1pro/PlanoDeCorte/PlanoDeCorteToExcel/",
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
                link.download = 'Download_Plano_Corte.xlsx';

                document.body.appendChild(link);
                link.click();
                document.body.removeChild(link);
                URL.revokeObjectURL(link.href);
            },
            error: function(xhr, status, error) {
                alert('Erro ao gerar o arquivos');
            },
            complete: function() {
                btn.prop('disabled', false).text('Baixar Plano de Corte');


            }

        });
    });
}

$(document).ready(function () {
    ExcelPlanoDeCorte();
});
/* ------------------------------------------------ ABA GERAÇÃO ----------------------------------------------------- */


