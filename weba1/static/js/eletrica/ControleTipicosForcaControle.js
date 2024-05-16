    //--------------------- Função atualiza quantidade de options ---------------------//
    $(document).ready(function() {
        // Atualiza o valor de quantidade das cargas e tipicos
        setInterval(function() {
            $('#length_cargas_select_tipicos').text($('#cargas_select_tipicos option').filter(':visible').length);
            $('#length_detalhes_tipicos').text($('#detalhes_tipicos option').filter(':visible').length);
            $('#length_cargas_tipicos').text($('#cargas_tipicos option').filter(':visible').length);
        }, 1000);

        // Aplica a primeira configuração de current_id, filter_value, tipo_carga, next_id
        filterOptionTipicos('tipo_carga_area', '1', 'MO', 'tipo_componente')

        // Seta a regra disable para os selects
        removeDisabledAtribute('tipo_carga_area')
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
    function removeDisabledAtribute(id_select){
        let list_select = document.getElementById('select_detalhes_tipicos').querySelectorAll('select');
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
            if (tipo_tipico === 'equipamento' && ($('#tipo_rosca')[0].selectedOptions[0].id === '--' || $('#tipo_rosca')[0].disabled)) {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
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
            url: "/app/eletrica/a1pro/RetornaEquipOs/",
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
        let values_equip = '';
        let values_acessorios = '';

        // Loop incrementa options com base nos equipamentos retornados
        for (var i = 0; i < equipamentos.length; i++) {
            values_equip += `<option class="px-2 rounded text-truncate" value=${equipamentos[i]['id']}>${equipamentos[i]['tag']}</option>`
        }
        for (var i = 0; i < acessorios.length; i++) {
            values_acessorios += `<option class="px-2 rounded text-truncate" value="${acessorios[i]}">${acessorios[i]}</option>`;
        }

        // Preenche as cargas novamente
        document.getElementById('cargas_select_tipicos').innerHTML = values_equip
        document.getElementById('cargas_select_tipicos-acessorios').innerHTML = values_acessorios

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
        valorSelecionado = options[0].text; // Aqui você pode usar options[0].value se preferir o valor
        console.log("Valor selecionado:", valorSelecionado);
        ajax_pesquisa_tipico(valorSelecionado, 'equipamento');
        // Você pode usar o valor selecionado como desejar aqui
    });

    detalhesTipicosAcessorios.addEventListener("click", function() {
        const options = detalhesTipicosAcessorios.selectedOptions;
        valorSelecionado = options[0].text; // Aqui você pode usar options[0].value se preferir o valor
        console.log("Valor selecionado:", valorSelecionado);
        ajax_pesquisa_tipico(valorSelecionado, 'acessorios');
        // Você pode usar o valor selecionado como desejar aqui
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
                $('#preenchimento_diametro_eletroduto').val(data['DIACABO']);
                $('#preenchimento_diametro_caixa').val(data['CARCACA']);
                $('#preenchumento_qte_cabos').val(data['QTECABO']);
                }
                let values_motor ='';
                for (var i=0; i < data['MOTORES'].length; i++) {
                    values_motor += `<option class="px-2 rounded text-truncate">${data['MOTORES'][i]}</option>`
                }
                if (tipo==='equipamento') {
                document.getElementById('cargas_tipicos').innerHTML = values_motor
                }
                if (tipo==='acessorios') {
                document.getElementById('cargas_tipicos-acessorios').innerHTML = values_motor
                }
            },
            error: function (xhr, status, error) {
                // Chama o swal passando os seguintes parametros swalAlert(titulo, texto, icone, btn)
                swalAlert(false, 'Algo deu errado ao buscar códigos! verifique e tente novamente.', 'error', false);
            }
        });


    }