let formFileDin = new FormData();

function GeraCadernoDiagInter(id_pk_painel, tag_painel){


    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    debugger;

    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/GeraDiagInter/GeraCadernoDiagInter/",
        headers:{'X-CSRFToken': csrf},
        dataType: "json",
        data: {'id_pk_painel': id_pk_painel, 'tag_painel': tag_painel},
        success: function (data) {
            if (tag_painel === '---'){
                swalAlert(false, `${data['STATUS']}`, 'warning', false)
            }
            else{
                InitProgressBarLc(data['task_id'])
            }}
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
            if (data.LISTA.length > 0){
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




function InitProgressBarLc(id_task){
    var progressUrl = `/celery-progress/${id_task}/`
    CeleryProgressBar.initProgressBar(progressUrl, {
      progressBarId: 'progress-bar-list-cabos',
      progressBarMessageId: 'progress-bar-message-list-cabos',
      onSuccess: customSucess,
      onError: customError,
      onProgress: customProgress,
    })

    function customSucess(progressBarElement, progressBarMessageElement, result){
        progressBarElement.style.backgroundColor = '#76ce60';
        progressBarMessageElement.innerHTML = 'Exportado!!'
        window.open('/app/calc_cabos/a1calccabos/DownloadFileReturnImport/' + id_task + '/', '_self')
    }

    function customError(progressBarElement, progressBarMessageElement, excMessage){
        progressBarElement.style.backgroundColor = '#dc4f63';
        progressBarMessageElement.innerHTML = "Houve um erro inesperado. Entre em contato com o SEA e informe o número da tarefa: "
        + progressUrl;
    }

    function customProgress(progressBarElement, progressBarMessageElement, progress){
        progressBarElement.style.backgroundColor = '#68a9ef';
        progressBarElement.style.width = progress.percent + "%";
        var description = progress.description || "";
        progressBarMessageElement.innerHTML = description
    }
}
