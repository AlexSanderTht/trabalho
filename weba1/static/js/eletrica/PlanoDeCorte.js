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


