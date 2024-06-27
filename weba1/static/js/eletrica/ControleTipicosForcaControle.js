    var hot;
    //--------------------- Função atualiza quantidade de options ---------------------//
    $(document).ready(function() {
        // Atualiza o valor de quantidade das cargas e tipicos
        setInterval(function() {
            $('#length_cargas_select_tipicos').text($('#cargas_select_tipicos option').filter(':visible').length);
            $('#length_detalhes_tipicos').text($('#detalhes_tipicos option').filter(':visible').length);
            $('#length_cargas_tipicos').text($('#cargas_tipicos option').filter(':visible').length);
            $('#length_cargas_select_tipicos_acessorios').text($('#cargas_select_tipicos-acessorios option').filter(':visible').length);
            $('#length_detalhes_tipicos_acessorios').text($('#detalhes_tipicos_acessorios option').filter(':visible').length);
            $('#length_cargas_tipicos-acessorios').text($('#cargas_tipicos-acessorios option').filter(':visible').length);
        }, 1000);
        /*$('#testModal').modal({
        backdrop: 'static',
        keyboard: false
        });*/
        // Aplica a primeira configuração de current_id, filter_value, tipo_carga, next_id
        filterOptionTipicos('tipo_carga_area', '1', 'MO', 'tipo_componente')

        // Seta a regra disable para os selects
        removeDisabledAtribute('tipo_carga_area', 'select_detalhes_tipicos');
        removeDisabledAtribute('tipo_componente_acessorios', 'select_detalhes_tipicos-acessorios')
    });

     //--------------------- Função de pesquisa em equipamentos e tipicos ---------------------//
    function filtrarOpcoes(carga, id) {
        let selectElement = document.getElementById(id);
        let options = selectElement.options;

        for (let i = 0; i < options.length; i++) {
            let option = options[i];
            let optionText = option.textContent.toLowerCase();

            if (optionText.indexOf(carga.toLowerCase()) === -1) {
                option.style.display = 'none';
            } else {
                option.style.display = '';
            }
        }
    }

    //--------------------- Função remove atributo disabled ---------------------//
    function removeDisabledAtribute(id_select, aba_tipico) {
        let teste = aba_tipico;
        debugger;
        let list_select = document.getElementById(teste).querySelectorAll('select');
        let list_id = $.map(list_select , function(element) {return element.id});
        let startingIndex = list_id.indexOf(id_select) + 1; // Encontra o índice do ID de partida posterior
        let selectsDesabilitados =document.getElementById(id_select);

        // Remove o atributo disabled do ID de partida
        selectsDesabilitados.removeAttribute("disabled");

        // Percorre os elementos a partir do índice encontrado e define o atributo 'disabled'
        for (var i = startingIndex; i < list_id.length; i++) {
          document.getElementById(list_id[i]).disabled = true;
          $('#'+list_id[i]).val('--')}
        }


    //--------------------- Função pega o valor do cookie com base no nome ---------------------//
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


    //--------------------- Função pega o valor do cookie com base no nome ---------------------//
    function registerNewTipic(cargas_sem_tipico, codigo_montado, tipo_tipico) {
        let options = document.getElementById(cargas_sem_tipico).selectedOptions
        let code = $.map($(codigo_montado)[0].children  , function(element) {
            return element.textContent}).join('')
        let values_motor=''
        let tagmotores = [];
        let dict_tip = {};

        if (options.length > 0) {
            if (tipo_tipico === 'equipamento' && ($('#componente_ligacao_equip')[0].selectedOptions[0].id === '--' || $('#componente_ligacao_equip')[0].disabled)) {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Selecione todas as configurações para continuar!', 'warning', false)
            } else if (tipo_tipico === 'acessorios' && ($('#material_acess_acessorios')[0].selectedOptions[0].id === '--' || $('#material_acess_acessorios')[0].disabled)) {
                swalAlert(false, 'Selecione todas as configurações para continuar!', 'warning', false)
            } else {
                // Cria nova option com base no código do tipico

                let new_option = `<option class="px-2 rounded text-truncate">${code}</option>`

                // Loop incrementa options com base nos equipamentos retornados
                let quant_options = options.length
                for (var i = 0; i < quant_options; i++) {
                    tagmotores.push(options[i].text);
                }
                const osnum = getCookie('OS');
                const area = getCookie('Area');

                dict_tip['os'] = osnum;
                dict_tip['area'] = area;
                dict_tip['tipo_tip'] = tipo_tipico
                dict_tip['codigo_tip'] = code;
                dict_tip['motores'] = tagmotores;

                sendDict(dict_tip, options, tipo_tipico);

            }
        } else {
            if ($('#tipo_rosca')[0].selectedOptions[0].id === '--' || $('#tipo_rosca')[0].disabled) {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Selecione todas as configurações para continuar!', 'warning', false)
            } else {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Selecione algum motor para continuar!', 'warning', false)
            }
        }
    }

    //--------------------- Função pega o valor do cookie com base no nome ---------------------//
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


    //--------------------- Função async busca equipamentos ---------------------//
    async function RetornaEquipOs(tipo) {
        /**
         * Função assincrona que faz a busca dos equipamentos por OS, na tabela de ligação e origem
         * @param {string} tipo - Tipo do equipamento
         * @return {*} - Retorna uma procedure
         */
        const osnum = getCookie('OS');
        const area = getCookie('Area');

        let request = await $.ajax({
            url: "/app/eletrica/a1pro/RetornaEquipOsCadastroForcaControle/",
            method: "GET",
            data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPOEQUIP': tipo}
        })
        return request
        /*return request['Equips']*/
}

    //--------------------- Função filtra options com base na carga ---------------------//
    async function filterOptionTipicos(current_id, value, tipo_carga, next_id){
        let data = await RetornaEquipOs(tipo_carga);
        /*let equipamentos = await RetornaEquipOs(tipo_carga);*/
        let equipamentos = data['Equips'];
        let acessorios = data['Acess']
        let tipicos_forca = data['TipicosForca']
        let tipicos_acessorios = data['TipicosAcessorios']
        let values_equip = '';
        let values_acessorios = '';
        let values_tipicos_forca = '';
        let values_tipicos_acessorios = '';
        debugger;
        // Loop incrementa options com base nos equipamentos retornados
        for (var i = 0; i < equipamentos.length; i++) {
            values_equip += `<option class="px-2 rounded text-truncate" value=${equipamentos[i]['id']}>${equipamentos[i]['tag']}</option>`
        }
        for (var i = 0; i < acessorios.length; i++) {
            values_acessorios += `<option class="px-2 rounded text-truncate" value="${acessorios[i]}">${acessorios[i]}</option>`;
        }
        for (var i = 0; i < tipicos_forca.length; i++) {
            values_tipicos_forca += `<option class="px-2 rounded text-truncate" value="${acessorios[i]}">${tipicos_forca[i]}</option>`;
        }
        for (var i = 0; i < tipicos_acessorios.length; i++) {
            values_tipicos_acessorios += `<option class="px-2 rounded text-truncate" value="${acessorios[i]}">${tipicos_acessorios[i]}</option>`;
        }

        // Preenche as cargas novamente
        document.getElementById('cargas_select_tipicos').innerHTML = values_equip
        document.getElementById('cargas_select_tipicos-acessorios').innerHTML = values_acessorios
        document.getElementById('detalhes_tipicos').innerHTML = values_tipicos_forca
        document.getElementById('detalhes_tipicos_acessorios').innerHTML = values_tipicos_acessorios

        // Busca o Primeiro option
        ajaxOptionNextLevel(current_id, value, tipo_carga, next_id)
        ajaxOptionNextLevel('tipo_componente_acessorios', value, tipo_carga, 'tipo_rosca_ligacao_acessorios')
    }

    //--------------------- Função busca próximo nível do select ---------------------//
    function ajaxOptionNextLevel(current_id, value, tipo_carga) {
        // Verifica se a seleção efetivamente é diferente de '--'
        if (value !== '--') {
            let list_select;
            if (current_id.endsWith('acessorio') || current_id.endsWith('acessorios')) {
                list_select = document.getElementById('select_detalhes_tipicos-acessorios').querySelectorAll('select');
            } else {
                list_select = document.getElementById('select_detalhes_tipicos').querySelectorAll('select');
            }
            let list_title = $.map(list_select , function(element) {if (element.selectedOptions[0]) {
                return element.selectedOptions[0].title.split(' | ')[0]}})
            $.ajax({
                url: "/app/eletrica/a1pro/NextLevelControleTipicosForca/", // Caminho do Ajax
                type: "GET", // http method
                dataType: "json",
                data: {'next_level': JSON.stringify({'code': list_title, 'current_id': current_id, 'value': value, 'tipo_carga': tipo_carga})}, // Envia form pela solicitação do GET
                success: function (data) {
                    if (Array.isArray(data['message'])) {
                        let itens = data['message']
                        let options_itens = '<option id="--" value="--" selected>---</option>'

                        // Limpa as options primeiramente
                        document.getElementById(current_id).innerHTML = ''

                        // Loop incrementa options com base nos itens retornados
                        for (var i = 0; i < itens.length; i++) {
                            options_itens += `<option title="${itens[i]['title']}"
                                            id="${itens[i]['id']}"
                                            data-carga-motora="${itens[i]['data-carga-motora']}">${itens[i]['value']}</option>`
                        }

                        // Preenche as options novamente
                        document.getElementById(current_id).innerHTML = options_itens
                    } else {
                        // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                        swalAlert(false, data['message']['error'], 'error', false)
                    }
                },
                failure: function () {
                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                    swalAlert(false, 'Algo deu errado ao buscar o próximo nível! verifique e tente novamente.', 'error', false)
                }
            })
        }
    }

    //--------------------- Função atualiza codigo do tipico ---------------------//
    function fillCodeTipico(){
        let code = document.getElementById('codigo-tipico')
        let list_select = document.getElementById('select_detalhes_tipicos').querySelectorAll('select')
        let list_title = $.map(list_select , function(element) {if (element.selectedOptions[0]) {
            return element.selectedOptions[0].title.split(' | ')[0]}})
        let filteredArray = list_title.filter(function(item) {return item.trim() !== ''});
        let maskedValue = "************";
        let value = '';

        // Adiciona o caractere '-' após o primeiro select
        if (filteredArray.length > 0) {
            filteredArray.splice(0, 0, 'M');
        }
        // Adiciona o caractere '-' após o primeiro select
        if (filteredArray.length > 1) {
            filteredArray.splice(2, 0, '-');
        }
        // Adiciona o caractere 'X' após o 6 caractere
        if (filteredArray.length > 5) {
            filteredArray.splice(6, 0, 'X');
        }
        // Adiciona o caractere 'X' após o 7 caractere
        if (filteredArray.length > 8) {
            filteredArray.splice(9, 0, 'X');
        }
        if (filteredArray.length > 10) {
            filteredArray.splice(11, 0, 'X0');
        }

        value = filteredArray.join('');

        for (let i = 0; i < value.length; i++) {
            (function(index) {
                let updatedValue = value.substr(0, index + 1) + maskedValue.substr(index + 1);
                let maskedHTML = '';

                for (let j = 0; j < updatedValue.length; j++) {
                    maskedHTML += `<span class="animate__animated animate__fadeIn">${updatedValue[j]}</span>`;
                }

                code.innerHTML = maskedHTML;
          })(i);
        }
    }


        //--------------------- Função atualiza codigo do tipico ---------------------//
    function fillCodeTipicoAcessorios(){
        let code = document.getElementById('codigo-tipico-acessorios')
        let list_select = document.getElementById('select_detalhes_tipicos-acessorios').querySelectorAll('select')
        let list_title = $.map(list_select , function(element) {if (element.selectedOptions[0]) {
            return element.selectedOptions[0].title.split(' | ')[0]}})
        let filteredArray = list_title.filter(function(item) {return item.trim() !== ''});
        let maskedValue = "************";
        let value = '';
        for (let i = 0; i < 2; i++) {
        }
        // Adiciona o caractere '-' após o primeiro select
        if (filteredArray.length > 0) {
            filteredArray.splice(0, 0, 'A');
        }
        if (filteredArray.length > 0) {
            filteredArray.splice(1, 0, 'X');
        }
        // Adiciona o caractere '-' após o primeiro select
        if (filteredArray.length > 1) {
            filteredArray.splice(2, 0, '-');
        }
        // Adiciona o caractere 'X' após o 6 caractere
        if (filteredArray.length > 3) {
            filteredArray.splice(4, 0, 'X');
        }
        // Adiciona o caractere 'X' após o 6 caractere
        if (filteredArray.length > 5) {
            filteredArray.splice(6, 0, 'X');
        }
        // Adiciona o caractere 'X' após o 7 caractere
        if (filteredArray.length > 6) {
            filteredArray.splice(8, 0, 'XXXX0');
        }


        value = filteredArray.join('');

        for (let i = 0; i < value.length; i++) {

            (function(index) {
                let updatedValue = value.substr(0, index + 1) + maskedValue.substr(index + 1);
                let maskedHTML = '';

                for (let j = 0; j < updatedValue.length; j++) {
                    maskedHTML += `<span class="animate__animated animate__fadeIn">${updatedValue[j]}</span>`;
                }

                code.innerHTML = maskedHTML;
          })(i);
        }
    }


    //--------------------- Função preenche inputs do popover ---------------------//
    function fillPopoverSelect(id_select){
        let option = document.getElementById(id_select).selectedOptions[0].id
        if (option !== '--') {
            let option_split = option.split('|')
            if (id_select === 'tipo_carga_area') {
                $('#code-area-new-item').val(option_split[0])
                $('#desc-area-new-item').val(option_split[1])
                $('#area-carga-motora').prop('checked', option_split[2].replace('0', '').replace('1', 'checked'))
            } else if (id_select === 'tipo_componente' || id_select === 'tipo_componente_acessorios') {
                $('#code-acess-new-item').val(option_split[0])
                $('#desc-acess-new-item').val(option_split[1])
                $('#acessorio-carga-motora').prop('checked', option_split[2].replace('0', '').replace('1', 'checked'))
            } else if (id_select === 'forma_alim') {
                $('#code-alim-new-item').val(option_split[0])
                $('#desc-alim-new-item').val(option_split[1])
                $('#dependency-alim-new-item').val(option_split[2])
            } else if (id_select === 'tipo_rosca_ligacao_motor' || id_select === 'tipo_rosca_ligacao_acessorios') {
                $('#code-tipo-rosca-ligacao-motor-item').val(option_split[0])
                $('#desc-tipo-rosca-ligacao-motor-item').val(option_split[1])
                $('#dependency-tipo-rosca-ligacao-motor').val(option_split[2])
            } else if (id_select === 'material_acess' || id_select === 'material_acess_acessorios') {
                $('#code-mat-acess-new-item').val(option_split[0])
                $('#desc-mat-acess-new-item').val(option_split[1])
                $('#dependency-mat-acess-new-item').val(option_split[2])
            } else if (id_select === 'componente_ligacao_equip') {
                $('#code-componente_ligacao_equip').val(option_split[0])
                $('#desc-componente_ligacao_equip').val(option_split[1])
                $('#dependency-componente_ligacao_equip').val(option_split[2])
            } else if (id_select === 'tipo_conduite' || id_select === 'tipo_conduite_acessorios') {
                $('#code-tipo-conduite-new-item').val(option_split[0])
                $('#desc-tipo-conduite-new-item').val(option_split[1])
                $('#dependency-tipo-conduite-new-item').val(option_split[2])
            } else if (id_select === 'tipo_rosca' || id_select === 'tipo_rosca_acessorios') {
                $('#code-tipo-rosca-new-item').val(option_split[0])
                $('#desc-tipo-rosca-new-item').val(option_split[1])
                $('#dependency-tipo-rosca-new-item').val(option_split[2])
            }
        }
    }

    //--------------------- Função adiciona novo item ---------------------//
    function EventDropItem(formId,nameForm,evento) {
        let array_data = document.getElementById(formId).querySelectorAll('input[data-type]')
        let values = {};
        let is_invalid_input = ''

        // Armazena o id do campo e ação
        values['id_tabela'] = nameForm
        values['acao'] = evento

        // Percorre o array de inputs
        for (let i = 0; i < array_data.length; i++) {
            let input = array_data[i];

            // Verifica tipo do input
            if (input.type === 'checkbox') {
                values[input.dataset.type] = input.checked // atribui o valor do checked à propriedade data-nome
            } else {
                if (input.value !== '') {
                    // Verifica se contém classe de validação
                    if (input.classList.contains('is-invalid')) {
                        input.classList.remove('is-invalid')
                    }
                    values[input.dataset.type] = input.value; // atribui o valor do input à propriedade data-nome
                } else {
                    input.classList.add('is-invalid')
                }
            }
        }
        // Cria array de inputs que contem classe is-invalid
        is_invalid_input = $.map(array_data, function(element) {return element.classList.contains('is-invalid')});

        // Verifica se possui inputs invalidos no form
        if (is_invalid_input.includes(true)) {
            // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
            swalAlert(false, 'O formulário apresenta erros! verifique e tente novamente.', 'error', false)
        } else {
            sendValuesToRegister(values)
        }
    }


    //--------------------- Função ajax para cadastrar novos detalhes tipicos ---------------------//
    function sendDict(dict, options, tipo_tipico) {
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
        $.ajax({
            url: "/app/eletrica/a1pro/CadastrarTipicosForca/", // Caminho do Ajax
            type: "POST", // http method
            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: {'new_item': JSON.stringify(dict)}, // Envia form pela solicitação do POST
            success: function (data) {

                if ('success' in data['message']) {

                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                    let string_erros = ''
                    for (let j=0; j < data['mensagem_erros'].length; j++) {
                        $('.swal2-popup').css('text-align', 'left');
                        string_erros = string_erros + data['mensagem_erros'][j];
                        }
                    if (data['lista_equipamentos'].length != 0) {
                        swalAlert(false, string_erros, 'error', false)
                    } else {
                        swalAlert(false, 'Típicos cadastrados com sucesso!', 'success', false)
                    }

                    let lista_tipicos = data['message']['tipicos'].length

                    let new_option = ''
                    for (let i=0; i < lista_tipicos; i++) {
                         console.log(data['message']['tipicos'][i]);
                         let new_option = `<option class="px-2 rounded text-truncate">${data['message']['tipicos'][i]}</option>`
                         let novoItem = data['message']['tipicos'][i];
                         if (tipo_tipico==='equipamento') {
                            if (!document.getElementById('detalhes_tipicos').innerHTML.includes(novoItem)) {
                                document.getElementById('detalhes_tipicos').innerHTML += new_option;
                            }
                         }
                         if (tipo_tipico==='acessorios') {
                            if (!document.getElementById('detalhes_tipicos_acessorios').innerHTML.includes(novoItem)) {
                                document.getElementById('detalhes_tipicos_acessorios').innerHTML += new_option;
                            }
                         }
                    }

                    /*for (let i=0; i < data['message']['tipicos_acessorios'].length; i++) {
                         console.log(data['message']['tipicos_acessorios'][i]);
                         let new_option = `<option class="px-2 rounded text-truncate">${data['message']['tipicos_acessorios'][i]}</option>`
                         document.getElementById('detalhes_tipicos_acessorios').innerHTML += new_option
                    }*/

                    for (let i = 0; i < data['message']['tipicos_acessorios'].length; i++) {
                        let novoItem = data['message']['tipicos_acessorios'][i];
                        if (!document.getElementById('detalhes_tipicos_acessorios').innerHTML.includes(novoItem)) {
                            let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                            document.getElementById('detalhes_tipicos_acessorios').innerHTML += new_option;
                        }
                    }



                    let values_motor =''
                    let listaequips = data['lista_equipamentos']
                    let quant_options = options.length
                    for (var i = 0; i < quant_options; i++) {
                        if (!listaequips.includes(options[i].text)) {
                            values_motor += `<option class="px-2 rounded text-truncate">${options[i].text}</option>`
                            options[i].remove()
                            quant_options = options.length
                            i = i - 1
                        }
                    }

                    /*debugger;
                    let testea = tipo_tipico
                    for (let i=0; i < data['message']['lista_equipamentos_acessorios'].length; i++) {
                         console.log(data['message']['lista_equipamentos_acessorios'][i]);
                         let new_option = `<option class="px-2 rounded text-truncate">${data['message']['lista_equipamentos_acessorios'][i]}</option>`
                         document.getElementById('cargas_select_tipicos-acessorios').innerHTML += new_option
                    }*/

                    for (let i = 0; i < data['message']['lista_equipamentos_acessorios'].length; i++) {
                        let novoItem = data['message']['lista_equipamentos_acessorios'][i];
                        if (!document.getElementById('cargas_select_tipicos-acessorios').innerHTML.includes(novoItem)) {
                            let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                            document.getElementById('cargas_select_tipicos-acessorios').innerHTML += new_option;
                        }
                    }





                    /*document.getElementById('cargas_tipicos').innerHTML += values_motor*/

                } else {
                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                    swalAlert(false, data['message']['error'], 'error', false)
                }
            },
            failure: function () {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false)
            }
        })
    }



    //--------------------- Função ajax para cadastrar novo item ---------------------//
    function sendValuesToRegister(dict) {
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
        $.ajax({
            url: "/app/eletrica/a1pro/ControleTipicosForcaControle/", // Caminho do Ajax
            type: "POST", // http method
            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: {'new_item': JSON.stringify(dict)}, // Envia form pela solicitação do POST
            success: function (data) {
                if ('success' in data['message']) {
                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                    swalAlert(false, data['message']['success'], 'success', false)
                    setTimeout(()=>{swal.close();window.location.reload();}, 2000)
                } else {
                    // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                    swalAlert(false, data['message']['error'], 'error', false)
                }
            },
            failure: function () {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false)
            }
        })
    }

    // --------------------- Alert para notificar usuario ---------------------//
    function swalAlert(titulo, texto, icone_img, btn){
        swal({
            title: titulo,
            text: texto,
            icon: icone_img,
            button: btn,
        })
        $('div.swal-modal').addClass('bordas')
        $('div.swal-title').addClass('h4')
        $('button.swal-button').addClass('btn btn-primary px-5 rounded-pill')
        $('div.swal-text').addClass('text-center')
        $('div.swal-footer').addClass('d-flex justify-content-center')
    }

    // --------------------- Exibe modal para confirmar ação ---------------------//
    document.addEventListener("DOMContentLoaded", function() {
    const detalhesTipicos = document.getElementById("detalhes_tipicos");
    const detalhesTipicosAcessorios = document.getElementById("detalhes_tipicos_acessorios");
    let valorSelecionado = "";
    detalhesTipicos.addEventListener("click", function() {
        const options = detalhesTipicos.selectedOptions;
        valorSelecionado = options[0].text;
        console.log("Valor selecionado:", valorSelecionado);
        ajax_pesquisa_tipico(valorSelecionado, 'equipamento');
    });

    detalhesTipicosAcessorios.addEventListener("click", function() {
        const options = detalhesTipicosAcessorios.selectedOptions;
        valorSelecionado = options[0].text;
        console.log("Valor selecionado:", valorSelecionado);
        ajax_pesquisa_tipico(valorSelecionado, 'acessorios');
    });

    });

     function ajax_pesquisa_tipico(tipico, tipo) {
        const osnum = getCookie('OS');
        const area = getCookie('Area');
        $.ajax({
            url: "/app/eletrica/a1pro/CadastrarTipicosForca/",
            method: "GET",
            data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPOTIPICO': tipo, 'TIPICO': tipico},
            success: function(data) {
                /*const testea = data['DIACABO'];
                const testeb = data['CARCACA'];
                const testec = data['QTECABO'];*/
                if (tipo === 'equipamento') {
                //$('#preenchimento_diametro_eletroduto').val(data['DIACABO']);
                //$('#preenchimento_diametro_caixa').val(data['CARCACA']);
                //$('#preenchumento_qte_cabos').val(data['QTECABO']);
                }
                let values_motor ='';
                for (var i=0; i < data['MOTORES'].length; i++) {
                    values_motor += `<option class="px-2 rounded text-truncate">${data['MOTORES'][i]}</option>`
                }
                if (tipo==='equipamento') {
                InfoParaMarkdows('tipo_carga_area', data['AREA']) //2 --
                InfoParaMarkdows('tipo_componente', data['TIPO INSTALACAO']) //3 --
                InfoParaMarkdows('forma_alim', data['POSICAO LIGACAO']) //4 --
                InfoParaMarkdows('tipo_rosca_ligacao_motor', data['TIPO ROSCA']) //5 --
                $('#preenchimento_diametro_eletroduto').val(data['DIACABO']); //6
                InfoParaMarkdows('material_acess', data['COMPONENTE ELETRODUTO']) //7 --
                InfoParaMarkdows('tipo_rosca', data['ROSCA CAIXA']) //8 --
                $('#preenchimento_diametro_caixa').val(data['CARCACA']); //9
                InfoParaMarkdows('componente_ligacao_equip', data['MATERIAL EQUIPAMENTO']); //10 --
                $('#preenchumento_qte_cabos').val(data['QTECABO']); //11

                document.getElementById('cargas_tipicos').innerHTML = values_motor
                }
                if (tipo==='acessorios') {
                $('#area_acessorio').val(data['AREA']); //2
                InfoParaMarkdows('tipo_componente_acessorios', data['TIPO INSTALACAO']) //3 --
                $('#posicao_ligacao_acessorio').val(data['POSICAO LIGACAO']); //4
                InfoParaMarkdows('tipo_rosca_ligacao_acessorios', data['TIPO ROSCA']); //5 --
                $('#diametro_eletr_acessorios').val(data['DIACABO']); //6
                InfoParaMarkdows('material_acess_acessorios', data['COMPONENTE ELETRODUTO']) //7 --
                $('#rosca_caixa_acessorio').val(data['ROSCA CAIXA']); //8
                $('#diametro_furo_caixa_acessorio').val(data['CARCACA']); //9
                $('#mat_componente_acessorio').val(data['MATERIAL EQUIPAMENTO']); //10
                $('#sequencial_numerico_acessorio').val('0'); //11

                document.getElementById('cargas_tipicos-acessorios').innerHTML = values_motor
                }
            },
            error: function (xhr, status, error) {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false);
            }
        });


    }

    function InfoParaMarkdows(id_markdown, dado) {
        let new_option = `<option class="px-2 rounded text-truncate">${dado}</option>`;
        document.getElementById(id_markdown).innerHTML = new_option;
    }


    function carrega_configuracoes_acessorios() {
        const osnum = getCookie('OS');
        const area = getCookie('Area');
        $.ajax({
            url: "/app/eletrica/a1pro/OpcoesIniciaisConfigsAcessorios/",
            method: "GET",
            data: {'OSA1PRO': osnum, 'AREAA1PRO': area},
            success: function(data) {
                let start_opt = `<option class="px-2 rounded text-truncate">---</option>`;
                document.getElementById('diametro_eletroduto_acessorio').innerHTML = start_opt;
                document.getElementById('diametro_rosca_caixa_acessorio').innerHTML = start_opt;
                document.getElementById('acessorios_os').innerHTML = '';
                for (let i = 0; i < data['DIAMETROS'].length; i++) {
                    let novoItem = data['DIAMETROS'][i];
                    let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                    document.getElementById('diametro_eletroduto_acessorio').innerHTML += new_option;
                    document.getElementById('diametro_rosca_caixa_acessorio').innerHTML += new_option;
                }

                for (let i = 0; i < data['LISTA_ACESSORIOS'].length; i++) {
                    let novoItem = data['LISTA_ACESSORIOS'][i];
                    let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                    document.getElementById('acessorios_os').innerHTML += new_option;
                }

                Consulta_DiametrosCadastrados(data['ACESSORIOS_CADASTRADOS'])
                }
                //
            },
        );

    }

    function pesquisa_acessorio() {
        const osnum = getCookie('OS');
        const area = getCookie('Area');
        let option = document.getElementById('acessorios_os').selectedOptions
        let tipo_acessorio = option[0].text
        let selectElement = document.getElementById('acessorios_os');

        $.ajax({
            url: "/app/eletrica/a1pro/PesquisaAcessorio/",
            method: "GET",
            data: {'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPO ACESSORIO': tipo_acessorio},
            success: function(data) {
                document.getElementById('descricao_acessorio').value = data['DESCRICAO'];
                document.getElementById('formacao_cabo_acessorio').value = data['FORMACAO'];
                document.getElementById('secao_cabo_acessorio').value = data['SECAO'];
                document.getElementById('classe_cabo_acessorio').value = data['ISOLACAO'];
                document.getElementById('classe_isolacao').value = data['CLASSE ISOLACAO'];
                InfoParaMarkdows('diametro_eletroduto_acessorio', data['DIAMETRO ELETRODUTO'])
                InfoParaMarkdows('diametro_rosca_caixa_acessorio', data['DIAMETRO CAIXA'])
                }
            },
        );

    }

    //--------------------- Função pega o valor do cookie com base no nome ---------------------//
    function PassagemAjax_DeletarTipicos(id_codigo_tipico, id_cargas, osnum, area, lista_opcoes) {
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
        const selectElement = document.getElementById(id_codigo_tipico)
        $.ajax({
            type: "DELETE",
            url: "/app/eletrica/a1pro/CadastrarTipicosForca/",
            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: JSON.stringify({'OSA1PRO': osnum, 'AREAA1PRO': area, 'TIPO TIPICOS': id_codigo_tipico, 'LISTA TIPICOS': lista_opcoes}),
            success: function(data) {

                for (let i = 0; i < data['motores sem carga'].length; i++) {
                    let novoItem = data['motores sem carga'][i];
                    let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                    document.getElementById(id_cargas).innerHTML += new_option;
                }
                document.getElementById('cargas_tipicos-acessorios').innerHTML = '';
                document.getElementById('cargas_tipicos').innerHTML = '';

                for (let i = 0; i < data['tipicos deletados'].length; i++) {
                    let itemToRemove = data['tipicos deletados'][i];
                    for (let j = 0; j < selectElement.options.length; j++) {
                        if (selectElement.options[j].text === itemToRemove) {
                            selectElement.remove(j);
                            break;
                        }
                    }
                }

                if (data['tipicos depedente']['RESET'] === true) {
                    document.getElementById('detalhes_tipicos_acessorios').innerHTML = '';
                    for (let i = 0; i < data['tipicos depedente']['LISTA'].length; i++) {
                    let novoItem = data['tipicos depedente']['LISTA'][i];
                    let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                    document.getElementById('detalhes_tipicos_acessorios').innerHTML += new_option;
                    }
                }
                let final_mensagem = '';
                let mensagem_completa = '';
                    if (data['status']==='success') {
                        final_mensagem = data['tipicos deletados'].join(', <br>');
                    }
                    if (data['status']==='error') {
                        final_mensagem = data['tipicos pendentes'].join(', <br>');
                    }
                    var mensagem_final = `${data['mensagem']}`
                swalAlert(false, mensagem_final, data['status'], false)
            }
        },
        );
    }


    function FiltroErros_DeletarTipicos(id_codigo_tipico, id_cargas) {
        const osnum = getCookie('OS');
        const area = getCookie('Area');
        let options = document.getElementById(id_codigo_tipico).selectedOptions;
        let lista_opcoes = []
        for (var i=0; i < options.length; i++) {
            lista_opcoes.push(options[i].text);
        }
        if (options.length === 0) {
                swalAlert(false, 'Erro: Nenhum detalhe típico selecionado', 'error', false)
        } else {
            let string_opcoes = lista_opcoes.join(', <br>');
            var text_swal = `<p>Deseja realmente excluir?<br> <b>${string_opcoes}</b> </p>`;

            swal({
                icon: 'warning',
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
                    PassagemAjax_DeletarTipicos(id_codigo_tipico, id_cargas, osnum, area, lista_opcoes)
                }
            });
        }
    }

    function DeletarTipicos(id_codigo_tipico, id_cargas) {

        FiltroErros_DeletarTipicos(id_codigo_tipico, id_cargas)
    }

    function Consulta_DiametrosCadastrados(listaVerde) {
        debugger;
        //listaVerde = ['RAQ', 'PTC', 'PTC3123'];
        //listaVerde=lista_cadastrados
        const selectElement = document.getElementById('acessorios_os');
        const options = selectElement.options;
        for (let i = 0; i < options.length; i++) {
            if (listaVerde.includes(options[i].text)) {
                options[i].style.color = 'green';
            } else {
                options[i].style.color = 'red';
            }

        }
    }


    function SalvarDiametrosAcessorio() {
        debugger;
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
        const optionsElementAcessorio = document.getElementById('acessorios_os').selectedOptions;
        let selectElementAcessorio;
        if (optionsElementAcessorio.length > 0) {
            selectElementAcessorio = optionsElementAcessorio[0].text;
        } else {
            swalAlert(false, 'Selecione algum acessório para continuar!', 'warning', false)
            return
        }
        const formacao_cabo = document.getElementById('formacao_cabo_acessorio').value;
        if (formacao_cabo==='---') {
            swalAlert(false, 'Acessório não encontrado! Favor cadastrar cabos e regular pendências do acessório.', 'warning', false)
            return
        }
        const DiametroEletroduto = document.getElementById('diametro_eletroduto_acessorio').selectedOptions[0].text;
        const DiametroCaixa = document.getElementById('diametro_rosca_caixa_acessorio').selectedOptions[0].text;
        if (DiametroEletroduto==='---') {
            swalAlert(false, 'Necessário selecionar diâmentro para eletroduto!', 'warning', false)
            return
        }
        if (DiametroCaixa==='---') {
            swalAlert(false, 'Necessário selecionar diâmetro para rosca do motor!', 'warning', false)
            return
        }
        const osnum = getCookie('OS');
        dict = {'OS': osnum, 'ACESSORIO': selectElementAcessorio, 'DIAMETRO ELETRODUTO': DiametroEletroduto, 'DIAMETRO CAIXA': DiametroCaixa}
        $.ajax({
            url: "/app/eletrica/a1pro/OpcoesIniciaisConfigsAcessorios/", // Caminho do Ajax
            type: "POST", // http method
            headers:{'X-CSRFToken':csrf},
            dataType: "json",
            data: {'cadastro_diametros': JSON.stringify(dict)}, // Envia form pela solicitação do POST
            success: function (data) {
                Consulta_DiametrosCadastrados(data['ACESSORIOS_CADASTRADOS'])
                swalAlert(false, data['MENSAGEM'], data['STATUS'], false)
            },
            failure: function () {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false)
            }
        })
    }

    function FecharConfigAcessorios() {
        const selectElement = document.getElementById('acessorios_os');
        const options = selectElement.options;
        let redOptionExists = false;

        for (let i = 0; i < options.length; i++) {
            if (options[i].style.color === 'red') {
                redOptionExists = true;
                break;
            }
        }

        if (redOptionExists) {
            swalAlert(false, 'Erro: Informar diâmetros para todos os acessórios, antes de continuar.', 'error', false);
        } else {
            $('#testModal').modal('hide');
        }
    }

    function ConsultaMateriais(codigo, descricao) {
        const codigo_material = document.getElementById(codigo).value;
        //if (codigo_material.length === 8) {
        $.ajax({
            url: "/app/eletrica/a1pro/ConfiguracaoMateriaisForca/",
            method: "GET",
            data: {'ID HTML': codigo, 'CODIGO MATERIAL': codigo_material},
            success: function(data) {
                debugger;
                if (data['STATUS']==='erro') {
                    updateValidationClass(codigo, false)
                } else {
                    updateValidationClass(codigo, true)
                }
                document.getElementById(descricao).innerHTML = data['DESCRICAO'];
            },
            error: function (xhr, status, error) {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false);
            }
        });
    //}
    }


    function updateValidationClass(item, isValid){
    let i = document.getElementById(item);
    if (isValid) {
        i.classList.remove('is-invalid');
        i.classList.add('is-valid');
    } else {
        i.classList.remove('is-valid');
        i.classList.add('is-invalid');
    }
    }

    function InputDadosTabela(data, modal, tabela, valores_validos) {
        debugger;
        const container = document.getElementById(tabela);
        hot = new Handsontable(container, {
            data: data,
            rowHeaders: false,
            colHeaders: false,
            contextMenu: true,
            rowHeights: 40,
            //colWidths: 85,
            colWidths: function(index) {
                // Encontre a largura máxima do conteúdo em cada coluna
                let maxWidth = 100; // Largura mínima inicial da coluna
                for (let i = 0; i < data.length; i++) {
                    // Measure the width of the content in the cell
                    let cellContent = data[i][index]; // Conteúdo da célula na coluna específica
                    let tempElement = document.createElement('div');
                    tempElement.style.position = 'absolute';
                    tempElement.style.visibility = 'hidden';
                    tempElement.style.width = 'auto';
                    tempElement.style.whiteSpace = 'nowrap'; // Evita quebra de linha
                    tempElement.textContent = cellContent;
                    document.body.appendChild(tempElement);
                    maxWidth = Math.max(maxWidth, tempElement.clientWidth);
                    document.body.removeChild(tempElement);
                }

                // Defina a largura da coluna com uma margem mínima
                return maxWidth > 100 ? maxWidth : 100;
            },
            cells: function(row, col, prop) {
                var cellProperties = {};
                if (row === 0 || col === 0) {
                    cellProperties.readOnly = true; // Define células da primeira linha e da primeira coluna como somente leitura
                    cellProperties.renderer = function(instance, td, row, col, prop, value, cellProperties) {
                    Handsontable.renderers.TextRenderer.apply(this, arguments);
                    td.style.fontWeight = 'bold'; // Aplica o negrito apenas na primeira linha e na primeira coluna
                    td.style.color = '#4169E1';
                    };
                }
            debugger;
            let teste = valores_validos;
            if (valores_validos.length != 0) {
                cellProperties.type = 'dropdown';
                cellProperties.source = valores_validos;
                cellProperties.strict = true;
                cellProperties.allowInvalid = false; // Não permite valores inválidos
            } else {
            ///////////////////////////////////////////////////

                /*validator: function(value, callback) {
                    const colunaAtual = this.col; // Obtém o índice da coluna atual
                    const colunasNumericas = [2, 3, 4, 5];
                    // Verifica se a coluna atual está na lista de colunas numéricas
                    if (colunasNumericas.includes(colunaAtual)) {
                        // Verifica se o valor é um número (float ou inteiro)
                        if (!isNaN(parseFloat(value)) && isFinite(value)) {
                            // Valor é numérico, pode ser aceito
                            callback(true);
                        } else {
                            // Valor não é numérico, não é aceito
                            callback(false);
                        }
                    } else {
                        // Coluna não está na lista de colunas numéricas, aceita qualquer valor
                        callback(true);
                    }
                }*/
            /////////////////////////////////////////////////
            }

            cellProperties.className = 'htCenter htMiddle';
            return cellProperties;
            }
        });

        // Redimensiona a Handsontable quando o modal é exibido
        $(modal).on('shown.bs.modal', function () {
            hot.render();
        });
    }

   function AtivarTabela() {

        $.ajax({
            url: "/app/eletrica/a1pro/DimensionamentoEletrodutoForca/",
            method: "GET",
            success: function(data) {
                InputDadosTabela(data['lista diametros'], '#CatalogoEletrodutos', 'handsontableContainer', data['lista opcoes'])
            },
            error: function (xhr, status, error) {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false);
            }
        });
    }

    function AtivarTabelaCarcaca() {
    //const DiametroEletroduto = document.getElementById('diametro_eletroduto_acessorio').selectedOptions[0].text;
    let option = document.getElementById('tipo_rosca_tabela').selectedOptions[0].text;
    $.ajax({
        url: "/app/eletrica/a1pro/DimensionamentoCarcacasForca/",
        method: "GET",
        data: {'TIPO ROSCA': option},
        success: function(data) {
            InputDadosTabela(data['lista carcacas'], '#CatalogoCarcacas', 'handsontableContainer1', [])
        },
        error: function (xhr, status, error) {
            // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
            swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false);
        }
    });
    }

    function showModal() {
        return new Promise((resolve) => {
            $('#CatalogoCarcacas').modal('show');
            $('#CatalogoCarcacas').on('shown.bs.modal', function () {
                resolve();
            });
        });
    }

    async function CarregaModalTabelaCarcacas() {
        await showModal();
        AtivarTabelaCarcaca();
    }

    function ResetCadastro(aba) {
        if (aba === 'equipamentos') {
            removeDisabledAtribute('tipo_carga_area', 'select_detalhes_tipicos')
            $('#preenchimento_diametro_eletroduto').val('Preenchimento automático'); //6
            $('#preenchimento_diametro_caixa').val('Preenchimento automático'); //9
            $('#preenchumento_qte_cabos').val('Preenchimento automático'); //11
        }
        if (aba === 'acessorios') {
            removeDisabledAtribute('tipo_componente_acessorios', 'select_detalhes_tipicos-acessorios')
            $('#area_acessorio').val('Preenchimento automático'); //2
            $('#posicao_ligacao_acessorio').val('Preenchimento automático'); //4
            $('#diametro_eletr_acessorios').val('Preenchimento automático'); //6
            $('#rosca_caixa_acessorio').val('Preenchimento automático'); //8
            $('#diametro_furo_caixa_acessorio').val('Preenchimento automático'); //9
            $('#mat_componente_acessorio').val('Preenchimento automático'); //10
            $('#sequencial_numerico_acessorio').val('Preenchimento automático'); //11
        }
    }

   function AcaoUpdateTabelaDimencionamento() {
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    extract_tab_eletrodutos = hot.getData();
    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/DimensionamentoEletrodutoForca/",
        headers:{'X-CSRFToken':csrf},
        dataType: "json",
        data: {'data': JSON.stringify(extract_tab_eletrodutos)},
        success: function(data) {
            swalAlert(false, data['DESCRICAO'], data['STATUS'], false);
        }
    });
   }

   function UpdateTabelaDimencionamento() {

    AlertaConfirmacao(AcaoUpdateTabelaDimencionamento, 'Desejá realmente alterar a tabela de dimencionamento de eletrodutos?');
   }


   function AlertaConfirmacao(acao, text_swal) {
    swal({
                icon: 'warning',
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
                    debugger;
                    acao();
                }
            });
   }

   function UpdateTabelaDimencionamentoCarcacas() {
    AlertaConfirmacao(AcaoUpdateTabelaCarcacas, 'Deseja realmente alterar a tabela de dimencionamento de carcaças?')
   }

   function AcaoUpdateTabelaCarcacas() {
    const filtro = document.getElementById('tipo_rosca_tabela').selectedOptions[0].text;
    const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
    extract_tab_carcacas = hot.getData();
    $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/DimensionamentoCarcacasForca/",
        headers:{'X-CSRFToken':csrf},
        dataType: "json",
        data: {'data': JSON.stringify({'TIPO ROSCA': filtro, 'TABELA': extract_tab_carcacas})},
        success: function(data) {
            swalAlert(false, data['DESCRICAO'], data['STATUS'], false);
        }
    });
   }

   function SalvarMateriais() {
   debugger;
        let resultado_verificacao = checkValidationClass('codigo_eletroduto');

        const osnum = getCookie('OS');
        const descricao_area = document.getElementById('area_materiais').selectedOptions[0].text;
        const codigo_eletroduto = document.getElementById('codigo_eletroduto').value;
        let dicionario = {'OSA1': osnum, 'AREA': descricao_area, 'ELETRODUTO': codigo_eletroduto};
        const csrf = document.getElementsByName('csrfmiddlewaretoken')[0].value;
        if (resultado_verificacao === false || descricao_area === '---') {
            swalAlert(false, 'Informe materiais válidos para todos os campos!', 'error', false);
            return
        }
        $.ajax({
        type: "POST",
        url: "/app/eletrica/a1pro/ConfiguracaoMateriaisForca/",
        headers:{'X-CSRFToken':csrf},
        dataType: "json",
        data: {'materiais': JSON.stringify(dicionario)},
        success: function(data) {
            swalAlert(false, data['DESCRICAO'], data['STATUS'], false);
        }
    });
   }

   function CarregaAreaMateriais() {
        $.ajax({
        type: "GET",
        url: "/app/eletrica/a1pro/CarregaAreaMateriaisForca/",
        success: function(data) {
            debugger;
            for (let i = 0; i < data['DESCRICOES AREAS'].length; i++) {
                    let novoItem = data['DESCRICOES AREAS'][i];
                    let new_option = `<option class="px-2 rounded text-truncate">${novoItem}</option>`;
                    document.getElementById('area_materiais').innerHTML += new_option;
            }
        }
       });
   }

   function checkValidationClass(item) {
    let i = document.getElementById(item);
    if (i.classList.contains('is-valid')) {
        return true;
    } else {
        return false;
    }
    }
