document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.dropdown-item[data-toggle="tab"]').forEach(function (el) {
        el.addEventListener('click', function (e) {
            e.preventDefault();
            const tabTarget = el.getAttribute('href');
            const tabPane = document.querySelector(tabTarget);

            if (tabPane) {
                // Remove 'active' e 'show' de todas as abas
                document.querySelectorAll('.tab-pane').forEach(p => {
                    p.classList.remove('active', 'show');
                });

                // Remove classe 'active' de todos os botões de aba (inclusive os principais)
                document.querySelectorAll('.nav-link').forEach(link => {
                    link.classList.remove('active');
                });

                // Remove classe 'active' de todos os itens do dropdown
                document.querySelectorAll('.dropdown-item').forEach(item => {
                    item.classList.remove('active');
                });

                // Ativa o conteúdo da aba clicada
                tabPane.classList.add('active', 'show');

                // Ativa o link clicado
                el.classList.add('active');
            }
        });
    });
});


/* ------------------------------------------------ ABA GERAÇÃO ----------------------------------------------------- */
function GeneratePlanoDeCorte(){
    debugger;
    const csrf = document.getElementsByName("csrfmiddlewaretoken")
    const rev = document.getElementById('rev_consolidado').value;
    swal({
    icon: 'info',
    buttons: {
        confirm: {
            text: "Sim",
            value: "Sim",
            className: "swal-button swal-button--confirm bg-danger"
        },
        cancel: "Não",
    },
    content: {
        element: "span",
        attributes: {
            innerHTML: `Deseja gerar o plano de corte?<br> ao confirmar a <b>revisão ${rev}</b> será <b>emitida e será gerado um informativo com os cabos pendentes para download</b>.`,
        },
    },
    }).then((value) => {
        debugger;
        if (value === 'Sim') {
        $.ajax({
            url: "/app/eletrica/a1pro/PlanoDeCorteRender/",
            type: "POST",
            headers:{'X-CSRFToken':csrf[0].value},
            dataType: "json",
            success: function (data) {
                var progressUrl = `/celery-progress/${data["task_id"]}/`
                CeleryProgressBarPlanCorte.initProgressBar(progressUrl, {
                    progressBarId: 'progress-bar-plan-corte',
                    progressBarMessageId: 'progress-bar-message-plan-corte',
                    onSuccess: customSucess,
                    onError: customError,   
                    onProgress: onProgressCustom
                })

                
                /*
                function customSucess(progressBarElement, progressBarMessageElement, result){
                    let chave = Object.keys(result)[0];
                    let valor = result[chave];

                    if (chave === 'success') {
                        progressBarMessageElement.innerHTML = "Sucesso";
                        progressBarElement.style.backgroundColor = '#76ce60';

                        // Argumentos possíveis (tipo, mensagem, timeout em milissegundos)
                        messageNotification(chave, valor);
                    } if (chave === 'info') {
                        progressBarMessageElement.innerHTML = "Sucesso";
                        progressBarElement.style.backgroundColor = '#76ce60';
                        swalAlert(false, valor[1], 'success', false);
                        $('div.swal-text').addClass('font_size_0_8 list-tags-cabo-container')

                        // Faz download do arquivo
                        let diretorioURL = valor[0].split('\\');
                        window.open("/app/eletrica/a1pro/PlanoDeCorte/Render/DownloadPlanoDeCorte/" + diretorioURL[diretorioURL.length-1], '_self');

                    } else {
                        progressBarMessageElement.innerHTML = "Houve um erro inesperado!";
                        progressBarElement.style.backgroundColor = '#dc4f63';
                        if (Array.isArray(valor)) {
                            valor = valor.join(', \n');
                        }

                        // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                        swalAlert(false, valor, chave, false);
                        $('div.swal-text').addClass('font_size_0_8 list-tags-cabo-container')
                    }

                    setTimeout(() => {
                        document.getElementById("progress-box-plan-corte").hidden = true;

                        if (chave === 'success' || chave === 'info') {
                            window.location.reload(true);
                        }
                    }, 3000);
                }

                function onProgressCustom(progressBarElement, progressBarMessageElement, progress) {
                    progressBarElement.style.backgroundColor = '#68a9ef';
                    progressBarMessageElement.innerHTML = progress.description || "";
                    progressBarElement.style.width = progress.percent + "%";
                }

                function customError(progressBarElement, progressBarMessageElement, excMessage) {
                    let chave = Object.keys(excMessage)[0];
                    let valor = excMessage[chave];
                    progressBarMessageElement.innerHTML = "Houve um erro inesperado!";
                    progressBarElement.style.backgroundColor = '#dc4f63';

                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                    swalAlert(false, valor, chave, false);
                }
                */
            },
            failure: function () {
                // Argumentos possíveis (tipo, mesagem, timeout(milisegundos))
                messageNotification('error','Algo deu errado! verifique e tente novamente.')
            }
        })
        }
    })
}


function ConsolidarPlanoDeCorte()
    {
        debugger;
        const csrf = document.getElementsByName("csrfmiddlewaretoken")[0].value;
        swal({
            icon: 'info',
            buttons: {
                confirm: {
                    text: "Sim",
                    value: "Sim",
                    className: "swal-button swal-button--confirm bg-danger"
                },
                cancel: "Não",
            },
            content: {
                element: "span",
                attributes: {
                    innerHTML: "Deseja consolidar o plano de corte paizão?",
                },
            },
        }).then((value) => {
            if (value === 'Sim') {
                $.ajax({
                    url: "/app/eletrica/a1pro/PlanoDeCorteConsolidarLivres/",
                    type: "POST",
                    headers: { 'X-CSRFToken': csrf },
                    dataType: "json",
                    beforeSend: function () {
                        document.getElementById("progress-box-plan-corte").hidden = false;
                    },
                    success: function (data) {
                        if (data.status === true) {
                            swalAlert('Sucesso', data.mensagem || 'Plano de corte consolidado com sucesso, cria e poucas', 'success', false);
                            setTimeout(() => {
                                window.location.reload(true);
                            }, 2000);
                        } else {
                            swalAlert('Erro', data.mensagem || 'Erro ao consolidar o plano de corte.', 'error', false);
                        }
                        document.getElementById("progress-box-plan-corte").hidden = true;
                    },
                    error: function () {
                        swalAlert('Erro', 'Erro ao gerar essa parada ', 'error', false);
                        document.getElementById("progress-box-plan-corte").hidden = true;
                    }
                });
            }
        });
    } 


function DownloadPlanoDeCorte() {
   debugger;
    const csrf = document.getElementsByName("csrfmiddlewaretoken")
    swal({icon: 'info', buttons:{confirm:{text: "Sim", value: "Sim", className: "swal-button swal-button--confirm bg-danger"}, cancel: "Não",}, content: {element: "span", attributes: {innerHTML: `Deseja Baixar o plano de corte atualizado?` ,},},
    }).then((value) => {
        debugger;
        if (value === 'Sim') {
        $.ajax({
            url: '/app/eletrica/a1pro/PlanoDeCorteToExcel/',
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
                btn.prop('disabled', false).html('<i class="fa-solid fa-circle-check"></i> Baixar Plano de Corte ');



            }

        });
    };
})}
$(document).ready(function () {
    Download_PlanoDC();
});



/* ------------------------------------------------------------------------------------------------------------------ */



/* ------------------------------------------------ ABA DADOS DOCS -------------------------------------------------- */



/* ------------------------------------------------------------------------------------------------------------------ */



/* ------------------------------------------------ ABAS PLANO DE CORTE --------------------------------------------- */
function SearchCabosInCoilPlanoDeCorte(id_pk){
    debugger;
}

function setupPagination(containerSelector, itemSelector, prevBtnId, nextBtnId, indicatorId, itemsPerPage = 65) {
    //pega o opção das páginas e joga bonitinho uma para as livres e outra para a consolidadas
    //pré-setada para 65 itens dividitos em px totais da tela 
    //cada if denota um valor único da
    const container = document.querySelector(containerSelector);
    if (!container) return;
    const items = Array.from(container.querySelectorAll(itemSelector));
    const totalPages = Math.ceil(items.length / itemsPerPage);
    let currentPage = 1;

    const pageIndicator = document.getElementById(indicatorId);
    const prevButton = document.getElementById(prevBtnId);
    const nextButton = document.getElementById(nextBtnId);

    function showPage(page) {
        items.forEach((item, index) => {
            const start = (page - 1) * itemsPerPage;
            const end = start + itemsPerPage;
            item.classList.toggle('d-none', !(index >= start && index < end));
        });
        if (pageIndicator) pageIndicator.textContent = `Página ${page} de ${totalPages}`;
        if (prevButton) prevButton.disabled = page === 1;
        if (nextButton) nextButton.disabled = page === totalPages;
    }

    if (prevButton) {
        prevButton.addEventListener('click', () => {
            if (currentPage > 1) {
                currentPage--;
                showPage(currentPage);
            }
        });
    }

    if (nextButton) {
        nextButton.addEventListener('click', () => {
            if (currentPage < totalPages) {
                currentPage++;
                showPage(currentPage);
            }
        });
    }

    showPage(currentPage);
}

document.addEventListener('DOMContentLoaded', function () {
    setupPagination('#bobinas-container', '.bobina-item', 'prevPage', 'nextPage', 'pageIndicator');
    setupPagination('#bobinas-container1', '.bobina-item', 'prevPage1', 'nextPage1', 'pageIndicator1');
});
function onclickPlanoC(id_pk){
    debugger;
    SearchSpecCoilPlanoDeCorte(id_pk)
    FiltraCaboseLista(id_pk)
}


document.addEventListener('DOMContentLoaded', function () {
    const abaLivres = document.querySelector('a[href="#bobinas-livres"]');
    if (abaLivres) {
        abaLivres.addEventListener('click', function () {
            limparCamposBobina('livre_');
            limparCamposBobina('consolidada_')
            limparCabosContainers();
            
        });
    }
    const abaConsolidadas = document.querySelector('a[href="#bobinas-consolidadas"]');
    if (abaConsolidadas) {
        abaConsolidadas.addEventListener('click', function () {
            limparCamposBobina('livre_');
            limparCamposBobina('consolidada_');
            limparCabosContainers();
        });
}
});

function limparCamposBobina(prefix) {
    const campos = [
        'isolacao', 'classe', 'formacao', 'tipo-formacao',
        'codigo-a1', 'secao', 'fabricante', 'tamanho-total', 'corte-cabo'
    ];
    campos.forEach(id => {
        const campo = document.getElementById(prefix + id);
        if (campo) campo.value = '';
    });
}

function limparCabosContainers(){
    const containers = ['cabos-container', 'cabos-container1'];
    containers.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.innerHTML = '';
    });
}
function SearchSpecCoilPlanoDeCorte(id_pk){
    debugger;
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/PlanoDeCorteSearchSpecCoil/",
        dataType: 'json',
        data: {'id_pk': id_pk},
        success: function (data){
            document.getElementById('livre_isolacao').value = data["ISOLAÇÃO"];
            document.getElementById('livre_classe').value = data["CLASSE ISOLAÇÃO"];
            document.getElementById('livre_formacao').value = data["FORMAÇÃO"];
            document.getElementById('livre_tipo-formacao').value = data["TIPO FORMAÇÃO"];
            document.getElementById('livre_secao').value = data["SEÇÃO"];
            document.getElementById('livre_codigo-a1').value = data["CÓDIGO MATERIAL"];
            document.getElementById('livre_fabricante').value = data["FABRICANTE"];
            document.getElementById('livre_tamanho-total').value = data["TAMANHO_TOTAL"];
            document.getElementById('livre_corte-cabo').value = data["CORTE_TOTAL"];
            document.getElementById('consolidada_isolacao').value = data["ISOLAÇÃO"];
            document.getElementById('consolidada_classe').value = data["CLASSE ISOLAÇÃO"];
            document.getElementById('consolidada_formacao').value = data["FORMAÇÃO"];
            document.getElementById('consolidada_tipo-formacao').value = data["TIPO FORMAÇÃO"];
            document.getElementById('consolidada_secao').value = data["SEÇÃO"];
            document.getElementById('consolidada_codigo-a1').value = data["CÓDIGO MATERIAL"];
            document.getElementById('consolidada_fabricante').value = data["FABRICANTE"];
            document.getElementById('consolidada_tamanho-total').value = data["TAMANHO_TOTAL"];
            document.getElementById('consolidada_corte-cabo').value = data["CORTE_TOTAL"];
            debugger;
        },
    })
}

document.addEventListener("DOMContentLoaded", function () {
    const bobinas = document.querySelectorAll('.bobina-item');

    bobinas.forEach(item => {
        item.addEventListener('click', function () {
        bobinas.forEach(b => b.classList.remove('selected'));

        // Adiciona a classe "selected" ao item clicado
        this.classList.add('selected');
        });
    });
});

function ajustarColunas() {
    const container = document.getElementById("bobinas-container");
    const container1 = document.getElementById("bobinas-container1");
    const container2 = document.getElementById("bobinas-container2")
    const container3 = document.getElementById("bobinas-container3")
    const largura = container.clientWidth;

    if (largura > 1344) {
      container.style.gridTemplateColumns = `repeat(7, 240px)`;
      container1.style.gridTemplateColumns = `repeat(7, 240px)`;
      container2.style.gridTemplateColumns = `repeat(7, 240px)`;
      container3.style.gridTemplateColumns = `repeat(7, 240px)`;
    } else {
      container.style.gridTemplateColumns = `repeat(5, 240px)`;
      container1.style.gridTemplateColumns = `repeat(5, 240px)`;
      container2.style.gridTemplateColumns = `repeat(5, 240px)`;
      container3.style.gridTemplateColumns = `repeat(5, 240px)`;

    }
  }

  window.addEventListener('load', ajustarColunas);
  window.addEventListener('resize', ajustarColunas);

function fixZoomDiv() {
    const container = document.getElementById('bobinas-container3');
    // Só aplica se o zoom for diferente de 100%
    if (window.devicePixelRatio !== 1) {
        const scale = 1 / window.devicePixelRatio;
        container.style.transform = `scale(${scale})`;
        container.style.transformOrigin = 'top left';
    } else {
        container.style.transform = '';
        container.style.transformOrigin = '';
    }
}

window.addEventListener('resize', fixZoomDiv);
window.addEventListener('load', fixZoomDiv);


window.onload = ChangeCheckBoxTypeDistancia('not-value')

function ChangeCheckBoxTypeDistancia(value){
    var AllCheckBox = document.querySelectorAll('[name="OptionsDistListCabos"]')
    for (let i = 0; i < AllCheckBox.length; i++){
        if(AllCheckBox[i].value === value){
            AllCheckBox[i].checked = true
            $('#ContentDist-'+value).show()
        }
        else{
            AllCheckBox[i].checked = false
            $('#ContentDist-'+AllCheckBox[i].value).hide()
        }
    }
}





function SendValuesToRegistration(action) {
        debugger;
        const csrf = document.getElementsByName("csrfmiddlewaretoken")
        var text_swal = action !== 'update' ? `Deseja gerar o plano de corte?` +
            '<br> ao confirmar a <b>revisão 0</b> será <b>emitida</b>!' : `Deseja realmente <b>atualizar</b> o plano de corte?!`;
        var dict_update = '';
        if (action === 'update') {
            dict_update = readCoilsAndCables()
            swal({
                icon: 'info',
                buttons: {
                    confirm: {
                        text: "Sim",
                        value: "Sim",
                        className: "swal-button swal-button--confirm bg-danger"
                    },
                    cancel: "Não",
                },
                content: {
                    element: "span",
                    attributes: {
                        innerHTML: text_swal,
                    },
                },
            }).then((value) => {
                if (value === 'Sim') {
                    $.ajax({
                        url: "/app/eletrica/a1pro/PlanoDeCorte/Render/", // Caminho do Ajax
                        type: "POST", // http method
                        headers:{'X-CSRFToken':csrf[0].value},
                        dataType: "json",
                        data: {'dict': JSON.stringify(dict_update)}, // Envia form pela solicitação do POST
                        beforeSend: function(){
                            document.getElementById("progress-box-plan-corte").hidden = false;
                        },
                        success: function (data) {
                            var progressUrl = `/celery-progress/${data["task_id"]}/`
                            CeleryProgressBarPlanCorte.initProgressBar(progressUrl, {
                                progressBarId: 'progress-bar-plan-corte',
                                progressBarMessageId: 'progress-bar-message-plan-corte',
                                onSuccess: customSucess,
                                onError: customError,
                                onProgress: onProgressCustom
                            })

                            function customSucess(progressBarElement, progressBarMessageElement, result){
                                let chave = Object.keys(result)[0];
                                let valor = result[chave];

                                if (chave === 'success') {
                                    progressBarMessageElement.innerHTML = "Sucesso";
                                    progressBarElement.style.backgroundColor = '#76ce60';

                                    // Argumentos possíveis (tipo, mensagem, timeout em milissegundos)
                                    messageNotification(chave, valor);
                                } if (chave === 'info') {
                                    progressBarMessageElement.innerHTML = "Sucesso";
                                    progressBarElement.style.backgroundColor = '#76ce60';
                                    swalAlert(false, valor[1], 'success', false);
                                    $('div.swal-text').addClass('font_size_0_8 list-tags-cabo-container')

                                    // Faz download do arquivo
                                    let diretorioURL = valor[0].split('\\');
                                    window.open("/app/eletrica/a1pro/PlanoDeCorte/Render/DownloadPlanoDeCorte/" + diretorioURL[diretorioURL.length-1], '_self');

                                } else {
                                    progressBarMessageElement.innerHTML = "Houve um erro inesperado!";
                                    progressBarElement.style.backgroundColor = '#dc4f63';
                                    if (Array.isArray(valor)) {
                                        valor = valor.join(', \n');
                                    }

                                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                                    swalAlert(false, valor, chave, false);
                                    $('div.swal-text').addClass('font_size_0_8 list-tags-cabo-container')
                                }

                                setTimeout(() => {
                                    document.getElementById("progress-box-plan-corte").hidden = true;

                                    if (chave === 'success' || chave === 'info') {
                                        window.location.reload(true);
                                    }
                                }, 3000);
                            }

                            function onProgressCustom(progressBarElement, progressBarMessageElement, progress) {
                                progressBarElement.style.backgroundColor = '#68a9ef';
                                progressBarMessageElement.innerHTML = progress.description || "";
                                progressBarElement.style.width = progress.percent + "%";
                            }

                            function customError(progressBarElement, progressBarMessageElement, excMessage) {
                                let chave = Object.keys(excMessage)[0];
                                let valor = excMessage[chave];
                                progressBarMessageElement.innerHTML = "Houve um erro inesperado!";
                                progressBarElement.style.backgroundColor = '#dc4f63';

                                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                                swalAlert(false, valor, chave, false);
                            }
                        },
                        failure: function () {
                            // Argumentos possíveis (tipo, mesagem, timeout(milisegundos))
                            messageNotification('error','Algo deu errado! verifique e tente novamente.')
                        }
                    })
                }
            })
        }
        if (action !== 'update') {
            dict_update = action
            swal({
                icon: 'info',
                buttons: {
                    confirm: {
                        text: "Sim",
                        value: "Sim",
                        className: "swal-button swal-button--confirm bg-danger"
                    },
                    cancel: "Não",
                },
                content: {
                    element: "span",
                    attributes: {
                        innerHTML: text_swal,
                    },
                },
            }).then((value) => {
                if (value === 'Sim') {
                    $.ajax({
                        url: "/app/eletrica/a1pro/PlanoDeCorte/Render/", // Caminho do Ajax
                        type: "POST", // http method
                        headers:{'X-CSRFToken':csrf[0].value},
                        dataType: "json",
                        data: {'dict': JSON.stringify(dict_update)}, // Envia form pela solicitação do POST
                        beforeSend: function(){
                            document.getElementById("progress-box-plan-corte").hidden = false;
                        },
                        success: function (data) {

                            function customSucess(progressBarElement, progressBarMessageElement, result){
                                    let chave = Object.keys(result)[0];
                                    let valor = result[chave];

                                    if (chave === 'success') {
                                        progressBarMessageElement.innerHTML = "Sucesso";
                                        progressBarElement.style.backgroundColor = '#76ce60';

                                        // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                                        swalAlert(false, valor[1], 'success', false);
                                        $('div.swal-text').addClass('font_size_0_8 list-tags-cabo-container')

                                        // Faz download do arquivo
                                        let diretorioURL = valor[0].split('\\');
                                        window.open("/app/eletrica/a1pro/PlanoDeCorte/Render/DownloadPlanoDeCorte/" + diretorioURL[diretorioURL.length-1], '_self');

                                    } else {
                                        progressBarMessageElement.innerHTML = "Houve um erro inesperado!";
                                        progressBarElement.style.backgroundColor = '#dc4f63';
                                        if (Array.isArray(valor)) {
                                            valor = valor.join(', \n');
                                        }

                                        // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                                        swalAlert(false, valor, chave, false);
                                        $('div.swal-text').addClass('font_size_0_8 list-tags-cabo-container')
                                    }

                                    setTimeout(() => {
                                        document.getElementById("progress-box-plan-corte").hidden = true;

                                        if (chave === 'success' || chave === 'info') {
                                            window.location.reload(true);
                                        }
                                    }, 3000);
                                }

                                function onProgressCustom(progressBarElement, progressBarMessageElement, progress) {
                                    progressBarElement.style.backgroundColor = '#68a9ef';
                                    progressBarMessageElement.innerHTML = progress.description || "";
                                    progressBarElement.style.width = progress.percent + "%";
                                }

                                function customError(progressBarElement, progressBarMessageElement, excMessage) {
                                    let chave = Object.keys(excMessage)[0];
                                    let valor = excMessage[chave];
                                    progressBarMessageElement.innerHTML = "Houve um erro inesperado!";
                                    progressBarElement.style.backgroundColor = '#dc4f63';

                                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                                    swalAlert(false, valor, chave, false);
                                }
                            if(data['status'] === true){
                                let progressUrl = `/celery-progress/${data["task_id"]}/`
                                CeleryProgressBarPlanCorte.initProgressBar(progressUrl, {
                                    progressBarId: 'progress-bar-plan-corte',
                                    progressBarMessageId: 'progress-bar-message-plan-corte',
                                    onSuccess: customSucess,
                                    onError: customError,
                                    onProgress: onProgressCustom
                                })

                            }else {
                                swalAlert('Problema na geração', data['mensage'], 'error', false)
                            }

                        },
                        failure: function () {
                            // Argumentos possíveis (tipo, mesagem, timeout(milisegundos))
                            messageNotification('error','Algo deu errado! verifique e tente novamente.')
                        }
                    })
                }
            })
        }
    }


function ConsolidarPlanoDeCorte()
    {
        debugger;
        const csrf = document.getElementsByName("csrfmiddlewaretoken")[0].value;
        swal({
            icon: 'info',
            buttons: {
                confirm: {
                    text: "Sim",
                    value: "Sim",
                    className: "swal-button swal-button--confirm bg-danger"
                },
                cancel: "Não",
            },
            content: {
                element: "span",
                attributes: {
                    innerHTML: "Deseja consolidar o plano de corte paizão?",
                },
            },
        }).then((value) => {
            if (value === 'Sim') {
                $.ajax({
                    url: "/app/eletrica/a1pro/PlanoDeCorteConsolidarLivres/",
                    type: "POST",
                    headers: { 'X-CSRFToken': csrf },
                    dataType: "json",
                    beforeSend: function () {
                        document.getElementById("progress-box-plan-corte").hidden = false;
                    },
                    success: function (data) {
                        if (data.status === true) {
                            swalAlert('Sucesso', data.mensagem || 'Plano de corte consolidado com sucesso, cria e poucas', 'success', false);
                            setTimeout(() => {
                                window.location.reload(true);
                            }, 2000);
                        } else {
                            swalAlert('Erro', data.mensagem || 'Erro ao consolidar o plano de corte.', 'error', false);
                        }
                        document.getElementById("progress-box-plan-corte").hidden = true;
                    },
                    error: function () {
                        swalAlert('Erro', 'Erro ao gerar essa parada ', 'error', false);
                        document.getElementById("progress-box-plan-corte").hidden = true;
                    }
                });
            }
        });
    } 

function FiltraCaboseLista(id_pk){
    debugger;
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/CabosPlanoDeCorte/" + id_pk + "/",
        dataType: 'json',
        data: {},
        success: function (data){
            SelecionaCabosPL(data['DatasCarga'])
        },
        failure: function(error){
        },
    })
}


function SelecionaCabosPL(all_nomes){
    let html = '';
    for(let i = 0; i < all_nomes.length; i++){
        html += `<div class="cabo-card" data-id="${all_nomes[i]['id']}" onclick="FillPC(${all_nomes[i]['id']});selectCaboCard(this)">
                    <b>${all_nomes[i]['coil']}</b>
                    <small class="text-muted" style="margin-left:10px;">
                    Comprimento: <span class="text-success">${all_nomes[i]['compri']}</span>
            </small>
                </div>`;
    }
    document.getElementById('cabos-container').innerHTML = html;
    document.getElementById('cabos-container1').innerHTML = html;
}

function selectCaboCard(card) {
    document.querySelectorAll('.cabo-card').forEach(el => el.classList.remove('selected'));
    card.classList.add('selected');
}



