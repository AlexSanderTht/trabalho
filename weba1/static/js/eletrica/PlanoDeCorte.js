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
    swal({icon: 'info', buttons:{confirm:{text: "Sim", value: "Sim", className: "swal-button swal-button--confirm bg-danger"}, cancel: "Não",}, content: {element: "span", attributes: {innerHTML: `Deseja gerar o plano de corte?` + '<br> Ao confirmar a <b>revisão 0</b> será <b>gerada</b>.',},},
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

function ConsolidarPlanoDeCorte(){
    const csrf = document.getElementsByName("csrfmiddlewaretoken")
    swal({icon: 'info', buttons:{confirm:{text: "Sim", value: "Sim", className: "swal-button swal-button--confirm bg-danger"}, cancel: "Não",}, content: {element: "span", attributes: {innerHTML: `Deseja CONSOLIDAR o plano de corte?` + '<br> Ao confirmar a <b>revisão 0</b> será <b>CONSOLIDADA.</b>.',},},
    }).then((value) => {
        debugger;
        if (value === 'Sim') {
        $.ajax({
            url: "/app/eletrica/a1pro/PlanoDeCorteConsolidarLivres/",
            type: "POST",
            headers:{'X-CSRFToken':csrf[0].value},
            dataType: "json",
        })
        }
    })
}
/* ------------------------------------------------------------------------------------------------------------------ */



/* ------------------------------------------------ ABA DADOS DOCS -------------------------------------------------- */



/* ------------------------------------------------------------------------------------------------------------------ */



/* ------------------------------------------------ ABAS PLANO DE CORTE --------------------------------------------- */
function SearchCabosInCoilPlanoDeCorte(id_pk){
    debugger;
}

document.addEventListener('DOMContentLoaded', function () {
const itemsPerPage = 65;
const items = Array.from(document.querySelectorAll('.bobina-item'));
const totalPages = Math.ceil(items.length / itemsPerPage);
let currentPage = 1;

const pageIndicator = document.getElementById('pageIndicator');
const prevButton = document.getElementById('prevPage');
const nextButton = document.getElementById('nextPage');

    function showPage(page) {
      items.forEach((item, index) => {
        const start = (page - 1) * itemsPerPage;
        const end = start + itemsPerPage;
        item.classList.toggle('d-none', !(index >= start && index < end));
      });

      pageIndicator.textContent = `Página ${page} de ${totalPages}`;
      prevButton.disabled = page === 1;
      nextButton.disabled = page === totalPages;
    }

    prevButton.addEventListener('click', () => {
      if (currentPage > 1) {
        currentPage--;
        showPage(currentPage);
      }
    });

    nextButton.addEventListener('click', () => {
      if (currentPage < totalPages) {
        currentPage++;
        showPage(currentPage);
      }
    });

    showPage(currentPage);
});
function onclickPlanoC(id_pk){
    debugger;
    SearchSpecCoilPlanoDeCorte(id_pk)
    FiltraCaboseLista(id_pk)
}
function SearchSpecCoilPlanoDeCorte(id_pk){
    debugger;
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/PlanoDeCorteSearchSpecCoil/",
        dataType: 'json',
        data: {'id_pk': id_pk},
        success: function (data){
            document.getElementById('isolacao').value = data["ISOLAÇÃO"];
            document.getElementById('classe').value = data["CLASSE ISOLAÇÃO"];
            document.getElementById('formacao').value = data["FORMAÇÃO"];
            document.getElementById('tipo-formacao').value = data["TIPO FORMAÇÃO"];
            document.getElementById('secao').value = data["SEÇÃO"];
            document.getElementById('codigo-a1').value = data["CÓDIGO MATERIAL"];
            document.getElementById('fabricante').value = data["FABRICANTE"];
            document.getElementById('tamanho-total').value = data["TAMANHO_TOTAL"];
            document.getElementById('corte-cabo').value = data["CORTE_TOTAL"];
            debugger;
        },
    })
}

document.addEventListener("DOMContentLoaded", function () {
    const bobinas = document.querySelectorAll('.bobina-item');

    bobinas.forEach(item => {
        item.addEventListener('click', function () {
        // Remove seleção anterior (opcional: se quiser apenas um selecionado por vez)
        bobinas.forEach(b => b.classList.remove('selected'));

        // Adiciona a classe "selected" ao item clicado
        this.classList.add('selected');
        });
    });
});

function ajustarColunas() {
    const container = document.getElementById("bobinas-container");
    const largura = container.clientWidth;

    if (largura > 1344) {
      container.style.gridTemplateColumns = `repeat(7, 240px)`;
    } else {
      container.style.gridTemplateColumns = `repeat(5, 240px)`;
    }
  }

  window.addEventListener('load', ajustarColunas);
  window.addEventListener('resize', ajustarColunas);
/* ------------------------------------------------------------------------------------------------------------------ */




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


/* ------------------------------------------------ ABA GERAÇÃO ----------------------------------------------------- */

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
function ExcelPlanoDeCorte() {

    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: '/app/eletrica/a1pro/PlanoDeCorte/PlanoDeCorteExibir/',
        dataType: 'json',
        success: function (df) {
            console.log(df)
            let tbody = document.querySelector('#TableBobinasPlanoDeCorte_excel tbody');
            tbody.innerHTML = '';
            if (Array.isArray(df.data)) {


                df.data.forEach(row => {
                    const rowHTML = `
                        <tr onclick=OnClickBobinaCadastrada(${row.COIL}, this)">
                            <td class="text-center py-1">${row.COIL}</td>
                            <td class="text-center py-1">${row.CIRCUIT_TAG}</td>
                            <td class="text-center py-1">${row.TYPE}</td>
                            <td class="text-center py-1">${row.INSULATION_CLASS}</td>
                            <td class="text-center py-1">${row.CONSTRUCTION}</td>
                            <td class="text-center py-1">${row.SECTION}</td>
                            <td class="text-center py-1">${row.VEIAS}</td>
                            <td class="text-center py-1">${row.CODE}</td>
                            <td class="text-center py-1">${row.FROM}</td>
                            <td class="text-center py-1">${row.COMP}</td>
                            <td class="text-center py-1">${row.NOTE}</td>
                            <td class="text-center py-1">${row.REV}</td>
                

                        </tr>
                    `;
                    tbody.insertAdjacentHTML('beforeend', rowHTML);
                });
                ApplyTableFilter()
            } else {
                console.error("Os dados retornados não são um array:", df);
            }
            
            },
            error: function (error) {
                console.error("Erro ao carregar os dados:", error);
            }
        });
    }

    
$(document).ready(function () {
    ExcelPlanoDeCorte();

})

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

<<<<<<< HEAD
=======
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
}

function selectCaboCard(card) {
    document.querySelectorAll('.cabo-card').forEach(el => el.classList.remove('selected'));
    card.classList.add('selected');
}



/* ------------------------------------------------ ABA GERAÇÃO ----------------------------------------------------- */

>>>>>>> Feature_A1Ferramentas_A1PRO_02_07_2025_plano_de_corte_implementacao_cabos
