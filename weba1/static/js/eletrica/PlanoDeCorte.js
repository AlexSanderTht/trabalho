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
    swal({icon: 'info', buttons:{confirm:{text: "Sim", value: "Sim", className: "swal-button swal-button--confirm bg-danger"}, cancel: "Não",}, content: {element: "span", attributes: {innerHTML: `Deseja gerar o plano de corte?` + '<br> ao confirmar a <b>revisão 0</b> será <b>emitida</b>.',},},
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

function SearchSpecCoilPlanoDeCorte(id_pk){
    debugger;
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/PlanoDeCorteSearchSpecCoil/",
        dataType: 'json',
        data: {'id_pk': id_pk},
        success: function (data){
            debugger;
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

function FillDatasCarga(id_lig){
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/DatasCargaListCabos/" + id_lig + "/",
        dataType: 'json',
        data: {},
        success: function (data){
            FillFormsDatasCarga(data['DatasCarga'])
        },
        failure: function(error){
        },
    })
}

function FillPC(id_cabo){
    document.getElementById('id_oculto_cabo').value = id_cabo
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/DatasPlanoDC/" + id_cabo + "/",

        dataType: 'json',
        data: {},
        success: function (data){
            FillFormsDatasCabo(data['DatasCabo'])
        },
        failure: function(error){
        },
    })
}

function FillFormsDatasCabo(datas_cabo){
    document.getElementById('Isolacao_Cabos').value = datas_cabo['tag_carga']
    document.getElementById('Classe_isolacao_Cabos').value = datas_cabo['gav_carga']
    document.getElementById('Formacao_cabos').value = datas_cabo['tag_ali']
    document.getElementById('Tipo_formacao_cabos').value = datas_cabo['gav_ali']
    document.getElementById('section_cabos').value = datas_cabo['section']
    document.getElementById('manufacturer_cabos').value = datas_cabo['manufacturer']
    document.getElementById('length_cabos').value = datas_cabo['length']
    document.getElementById('cod_coil_cabos').value = datas_cabo['cod_coil']

    
}

async function FillLigsPerTypeEqp(tipo_eqp){
    ClearListaCabos(false)
    edit_modal('modal_load_a1pro', 'Fazendo a pesquisa...', true)
    document.querySelectorAll("div.position-relative > *")[0].style.visibility=''
    document.querySelectorAll("div.position-relative > *")[2].style.visibility=''
    document.querySelectorAll("div.position-relative > *")[0].classList.add('animate__zoomIn')
    document.querySelectorAll("div.position-relative > *")[2].classList.add('animate__zoomIn')
    $.ajax({

        type: "GET",
        url: "/app/eletrica/a1pro/NomesPlanoDeCorteExibir/",
        dataType: 'json',
        data: {'TIPOEQUIP': tipo_eqp},
        success: function (data){
            FillSelectLigsListCabos(data['AllLigs'])

            setTimeout(()=> {$('#modal_load_a1pro').modal('hide')}, 500)

            document.querySelectorAll("div.position-relative > *")[0].style.visibility='hidden'
            document.querySelectorAll("div.position-relative > *")[2].style.visibility='hidden'
            document.querySelectorAll("div.position-relative > *")[0].classList.remove('animate__zoomIn')
            document.querySelectorAll("div.position-relative > *")[2].classList.remove('animate__zoomIn')

        },
        failure: function(error){
        },
    })


}
function OnClickPC(id_lig){
    FillCabosListCabos(id_lig)
    FillDatasCarga(id_lig)
    ClearDatasCaboListaCabos()

    

}
function FillCabosListCabos(id_lig){
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/DatasCargaListCabos/" + id_lig + "/",
        dataType: 'json',
        data: {},
        success: function (data){
            FillSelectCabosListCabos(data['DatasCarga'])
        },
        failure: function(error){
        },
    })
}



function FillSelectCabosListCabos(all_nomes){
    document.querySelectorAll("div.position-relative > *")[2].style.visibility=''
    document.querySelectorAll("div.position-relative > *")[2].classList.add('animate__zoomIn')
    var options_select_cabos = ``
    for(let i = 0; i < all_nomes.length; i++){
        options_select_cabos += `<option value="${all_nomes[i]['id']}" onclick="FillPC(${all_nomes[i]['id']})">${all_nomes[i]['coil']}</option>`
    }
    $('#ListCabosCabosSearchSelect').html(options_select_cabos)
    setTimeout(()=>{
        document.querySelectorAll("div.position-relative > *")[2].style.visibility='hidden'
        document.querySelectorAll("div.position-relative > *")[2].classList.remove('animate__zoomIn')
    }, 500)
}

async function FillSelectLigsListCabos(list_all_ligs){
    var options_select = ``
    for(let i = 0; i < list_all_ligs.length; i++){
        options_select += `<option value=${list_all_ligs[i]['id']} onclick="OnClickPC(${list_all_ligs[i]['id']});"> ${list_all_ligs[i]['coil']}</option>`
    }
    $('#ListCabosCargasSearchSelect').html(options_select)
}

function CreateTagsCabosInOs(){
    $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/CreateTagsInOs/",
        dataType: 'json',
        data: {},
        success: function (data){
            var progressUrl = `/celery-progress/${data["task_id"]}/`
            CeleryProgressBar.initProgressBar(progressUrl, {
              progressBarId: 'progress-bar-list-cabos',
              progressBarMessageId: 'progress-bar-message-list-cabos',
              onSuccess: customSucess,
              onError: customError,
              onProgress: customProgress,
            })

            function customSucess(progressBarElement, progressBarMessageElement, result){
                progressBarElement.style.backgroundColor = '#76ce60';
                progressBarMessageElement.innerHTML = result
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
        },
        failure: function(error){
        },
    })
}



function ClearDatasCaboListaCabos(){
    document.getElementById('id_oculto_cabo').value = ''
    document.getElementById('Isolacao_Cabos').value = ''
    document.getElementById('Classe_isolacao_Cabos').value = ''
    document.getElementById('Formacao_cabos').value = ''
    document.getElementById('Tipo_formacao_cabos').value = ''
    document.getElementById('section_cabos').value = ''
    document.getElementById('manufacturer_cabos').value = ''
    document.getElementById('length_cabos').value = ''
    document.getElementById('cod_coil_cabos').value = ''


}

function ClearListaCabos(all){
    if (all){
        $('#ListCabosCargasSearchSelect').html(``)
        $('#ListCabosCabosSearchSelect').html(``)
    }
    ClearDatasCaboListaCabos()

}

function GetDadosPC(){
    let id_cabo = document.getElementById('id_oculto_cabo').value
    var dist_manual = document.getElementById('DistManualListCabos').value
    var dist_tipo_instalacao = document.getElementById('DistTipoInstalacaoManual').value
    var dist_comp_elet_manual = document.getElementById('CompoEletManual').value
    var rota = document.getElementById('RotaListCabos').value
    var error = []
    var checkbox_dist_manual = 0
    var checkbox_tipo_inst = 0
    var checkbox_comp_elet = 0
    debugger;
    var id_lig = $('#ListCabosCargasSearchSelect').val()[df_index_first_element_array]
    if(id_lig === undefined){
        error.push('Selecione uma ligação para fazer suas manipulações!')
    }
    if(document.getElementById('CheckBoxDistManualListCabos').checked){
        checkbox_dist_manual = 1
    }
    if(document.getElementById('CheckBoxTipoInstalacao').checked){
        checkbox_tipo_inst = 1
    }
    if(document.getElementById('CheckComElet').checked){
        checkbox_comp_elet = 1
    }

    if(rota.length === 0){
        rota = null
    }

    if(dist_manual.length>0){
        if(isNaN(Number(dist_manual))){
            error.push('Campo de distancia manual só aceita numeros!!')
        }
    }
    else{
        dist_manual = null
    }

    if(error.length === 0){
        return {'dist_manual': dist_manual, 'rota': rota,
                'dist_manual_checkbox': checkbox_dist_manual, 'id_lig': id_lig,
                'id_cabo': id_cabo, 'dist_comp_elet_manual': dist_comp_elet_manual,
                'dist_tipo_instalacao': dist_tipo_instalacao,
                'checkbox_tipo_inst': checkbox_tipo_inst,
                'checkbox_comp_elet': checkbox_comp_elet
                }
    }
    else{
        return error.join(', ')
    }
}

function SendDatasCaboBack(){
    debugger;
    var datas_cabo = GetDadosPC()
    if(typeof datas_cabo === "string"){
        return alert(datas_cabo)
    }

    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    $.ajax({
        type: "POST",
        headers:{'X-CSRFToken':csrftoken},
        url: "/app/eletrica/a1pro/InfoCabosInLigListCabos/" + datas_cabo['id_lig'] + "/" + datas_cabo['id_cabo'] + "/",
        dataType: 'json',
        data: {'DatasFront': JSON.stringify(datas_cabo)},
        success: function (data){
            alert(data['return'])
        },
        failure: function(error){
        },
    })

}

function DistanciasLig(id_lig){
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    document.querySelectorAll("div.position-relative > *")[2].style.visibility=''
    document.querySelectorAll("div.position-relative > *")[2].classList.add('animate__zoomIn')
    $.ajax({
        type: "GET",
        headers: {'X-CSRFToken': csrftoken},
        url: "/app/eletrica/a1pro/DistanciasInLig/" + id_lig + "/",
        dataType: 'json',
        data: {},
        success: function (data) {
            FillDistanciasLig(data['datas_dist_lig'])
            setTimeout(()=>{
                document.querySelectorAll("div.position-relative > *")[2].style.visibility='hidden'
                document.querySelectorAll("div.position-relative > *")[2].classList.remove('animate__zoomIn')
            }, 500)
        },
        failure: function (error) {
        },
    });
}


function ShowModalSelectCols(){
    ClearColsSelectedExportLc()
    $('#modal_select_cols').modal('show')
}

const selectOrigemPlanoC = document.getElementById("ListCabosCargasSearchSelect");
selectOrigemPlanoC.addEventListener("keydown", (event) => {
    let id_cabo = selectOrigemPlanoC.options[selectOrigemPlanoC.selectedIndex].value
    if (event.key === "ArrowUp" && id_cabo !== '') {
        id_cabo = selectOrigemPlanoC.options[selectOrigemPlanoC.selectedIndex-1].value
        OnClickPC(id_cabo);
    } else if (event.key === "ArrowDown" && id_cabo !== '') {
        id_cabo = selectOrigemPlanoC.options[selectOrigemPlanoC.selectedIndex+1].value
        OnClickPC(id_cabo);
    }
});

const selectDestinoPlanoC = document.getElementById("ListCabosCabosSearchSelect");
selectDestinoPlanoC.addEventListener("keydown", (event) => {
    let id_cabo = selectDestinoPlanoC.options[selectDestinoPlanoC.selectedIndex].value
    if (event.key === "ArrowUp" && id_cabo !== '') {
        id_cabo = selectDestinoPlanoC.options[selectDestinoPlanoC.selectedIndex-1].value
        FillPC(id_cabo);
    } else if (event.key === "ArrowDown" && id_cabo !== '') {
        id_cabo = selectDestinoPlanoC.options[selectDestinoPlanoC.selectedIndex+1].value
        FillPC(id_cabo);
    }
});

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