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
    document.getElementById("id_oculto_cabo").value = id_cabo
    $.ajax({
        type: "GET",
        url: "/app/eletricaa1pro/DatasCargaListCabos/" + id_cabo + "/",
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
    document.getElementById('TagCargaListCabos').value = datas_cabo['tag_carga']
    document.getElementById('CubGavCargaListCabos').value = datas_cabo['gav_carga']
    document.getElementById('TagAliListCabos').value = datas_cabo['tag_ali']
    document.getElementById('CubGavAliListCabos').value = datas_cabo['gav_ali']
    document.getElementById('ClassIsolListCabos').value = datas_cabo['class_isol']
    document.getElementById('IsolListCabos').value = datas_cabo['isol']
    document.getElementById('FormacaoListCabos').value = datas_cabo['formacao']
    document.getElementById('SecListCabos').value = datas_cabo['secao']
    document.getElementById('QuantCabosListCabos').value = datas_cabo['quant']
    document.getElementById('FormacaoFTagListCabos').value = datas_cabo['form_f_tag']
    document.getElementById('DistCalcListCabos').value = datas_cabo['dist_calc']
    document.getElementById('DistRotaPdms').value = datas_cabo['dist_rota']
    document.getElementById('RotaListCabos').value = datas_cabo['rota']
    document.getElementById('bobina').value = datas_cabo['bobina']
    document.getElementById('DistTipoInstalacao').value = datas_cabo['tipo_instalacao']
    document.getElementById('DistTipoInstalacaoManual').value = datas_cabo['tipo_instalacao_man']
    document.getElementById('CheckComElet').checked = datas_cabo['comp_elet_check']
    document.getElementById('DistCompElet').value = datas_cabo['comp_elet']
    document.getElementById('CompoEletManual').value = datas_cabo['com_elet_manual']
    document.getElementById('DistManualListCabos').value = datas_cabo['dist_manual']
    document.getElementById('CheckBoxDistManualListCabos').checked = datas_cabo['dist_manual_checked']
    document.getElementById('CheckBoxTipoInstalacao').checked = datas_cabo['tipo_instalacao_check']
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


function ClearListaCabos(all){
    if (all){
        $('#ListCabosCargasSearchSelect').html(``)
        $('#ListCabosCabosSearchSelect').html(``)
    }

}

function GetDadosPC(){
    let id_cabo = document.getElementById("id_oculto_cabo").value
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
                btn.prop('disabled', false).html('<i class="fa-solid fa-circle-check"></i> Baixar Plano de Corte ');



            }

        });
    });
}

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
