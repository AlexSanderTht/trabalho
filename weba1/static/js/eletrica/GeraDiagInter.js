let formFileDin = new FormData();

function GeraCadernoDiagInter(id_pk_painel, tag_painel){
    console.log(id_pk_painel);
    console.log(tag_painel);
    console.log("amigo estou aqui");
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    debugger;

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/GeraDiagInter/GeraCadernoDiagInter/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        data: {'id_pk_painel': id_pk_painel, 'tag_painel': tag_painel},
        success: function (){
            debugger;
        }
    });
}

window.onload = async function () {

    debugger;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    const button = document.querySelector('[data-target="#ListaNaoConsolidada"]');

    await $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/GeraDiagInter/ListaNaoConsolidada/",
        headers: { 'X-CSRFToken': csrf },
        dataType: "json",
        beforeSend: function () {


            // Desativa o botão
            button.disabled = true;
        },
        success: function (data) {
            debugger;
            // Seleciona o div onde os dados serão exibidos
            const infoConsolidadaDiv = document.getElementById('infoConsolidada');
            // Insere os itens retornados pela resposta do backend
            if (data.LISTA.length > 0) {
                data.LISTA.forEach(item => {
                    infoConsolidadaDiv.insertAdjacentHTML('beforeend', `
                        <div class="alert alert-info" role="alert">
                            ${item}
                        </div>
                    `);
                });
            }
             else {
                infoConsolidadaDiv.insertAdjacentHTML('beforeend', `

                        <div class="alert alert-info" role="alert" >
                            Nada encontrado.
                        </div>
                    `);
            }
        },
        error: function (xhr, status, error) {
            console.error('Erro na requisição:', status, error);

            // Exibe mensagem de erro
            const infoConsolidadaDiv = document.getElementById('infoConsolidada');
            infoConsolidadaDiv.innerHTML = `
                <div class="alert alert-danger" role="alert">
                    Erro ao carregar os dados. Tente novamente mais tarde.
                </div>
            `;
        },
        complete: function () {
            // Reativa o botão após carregar ou falhar
            button.disabled = false;
            const divWrapper = document.getElementById('spinner-wrapper');
            divWrapper.style.display = 'none';
        }
    });
};

function ShowScreenPainelDiagInter(){
    debugger;
    window.open('PainelDiagInter/', '_self');
}



