var v_json = JSON.stringify([]);  // Evita repetições do método para criar objeto json vazio

function list_options(element_id) {
    //Lista as opções de seleção do banco.
    var dict_dt = {'os-type': 0,
                   'area-type': $(`#${element_id}`).value,
                   'sub-area-type': [v_json, 'TbSubArea', JSON.stringify(['tb_sub_area.tb_sub_area_id', 'tb_sub_area.tb_sub_area_nome']), 'sub_area'],
                   'motor-status-type': [v_json, 'TbStatus', JSON.stringify(['tb_status.tb_stt_id', 'tb_status.tb_stt_nome']), 'motor_status'],
                   'tipo-partida-type': [v_json, 'TbTipoPartida', JSON.stringify(['tb_tipo_partida.tb_tp_id', 'tb_tipo_partida.tb_tp_nome']), 'tipo_partida'],
                   get 'pro-area'() {return this["area-type"]},
                   get 'pro-os'() {return this["os-type"]} };

    if (Object.keys(dict_dt).includes(element_id)){ // Se a chave do elemento está no dicionário, faz requisição por ajax
        var list_id = element_id+'-list';
        $.ajax({
            type: "GET",
            url: "list_options/",
            dataType: 'json',
            data: { 'search': dict_dt[element_id], 'key': element_id }
        }).done(function(data) {
            var options='';
            let resposta = data['resposta'];
            for (i in resposta[0]) { options += `<option value=${resposta[0][i]}>${resposta[0][i]}</option>` }
            $(`#${list_id}`).html(options);
        });
    }
}

function selected_option(element_id, option_value) {  //Apresenta os dados cadastrados conforme seleção.
    var dt = [];  // Lista dos valores selecionados
    var dict_dt = {'os-type': ['os', JSON.stringify({'tb_os_projeto.tb_os_p_id':option_value}), 'TbOsProjeto', v_json],
                   'area-type': ['area', JSON.stringify({'tb_area.tb_area_id':option_value}), 'TbArea', v_json],
                   'sub-area-type': ['sub_area', JSON.stringify({'tb_sub_area.tb_sub_area_id':option_value}), 'TbArea', v_json],
                   'motor-status-type': ['motor_status', JSON.stringify({'tb_status.tb_stt_id':option_value}), 'TbStatus', v_json],
                   'tipo-partida-type': ['tipo_partida', JSON.stringify({'tb_tipo_partida.tb_tp_id':option_value}), 'TbTipoPartida', v_json],
                   //get 'pro-os'() { return this["os-type"] },
                   'pro-os': [option_value, 'TbArea'],
                   get 'pro-area'() { return this["area-type"] } };

    if (Object.keys(dict_dt).includes(element_id)) { // Se a chave do elemento está no dicionário, faz requisição por AJAX
        var list_id = element_id + '-list';
        dt = dict_dt[element_id];

        $.ajax({
            type: "GET",
            url: "a1pro_select_insert/",
            dataType: 'json',
            data: { 'search': dt[0], 'table': dt[1], 'columns': dt[2], 'key': dt[3] }
        }).done(function (data) {
            console.log(data);
            var dict_result = {
                'os-type': [['os-num', 2], ['os-project-num', 3], ['os-project', 4], ['os-client', 5],
                            ['os-unid-fabril', 6], ['os-path', 7], ['os-sep', 8], ['os-client-initials', 9]],
                'area-type': [['area-desc', 2], ['area-cod', 3]],
                'sub-area-type': [['sub-area-desc', 2], ['sub-area-cod', 3]],
                'pro-os': [['pro-os-project-num', 3], ['pro-os-project', 4], ['pro-os-client', 5],
                           ['pro-os-unid-fabril', 6]],
                'pro-area': [['pro-area-desc', 2]],
                'motor-status-type': [['motor-status-desc', 1], ['motor-status-cod', 2]],
                'tipo-partida-type': [['tipo-partida-cod', 1], ['tipo-partida-desc', 2]]
            };
            if (Object.keys(dict_result).includes(element_id)) {
                let result = dict_result[element_id];
                for (it in result) { document.getElementById(result[it][0]).value = data[0][result[it][1]] }
                if (element_id == 'tipo-partida-type') {  // Caso especial
                    set_radio_value(document.getElementsByName('tipo-partida-options'), data[0][3]);
                } else if (element_id === 'pro-os') {  // Nesse caso, preenche os detalhes do projeto na tela inicial
                    let os_detail = ['pro-os-project', 'pro-os-project-num', 'pro-os-unid-fabril', 'pro-os-client'];
                    for (i in os_detail) {$(`#${os_detail[i]}`).value = data['detalhes'][i]}
                }
            }
        });
    }
}

function clear_radio(element) {
    for (var i=0; i < element.length; i++){ element[i].checked = false; }
}

function get_radio_value(element) {
    for (var i=0; i < element.length; i++){ if (element[i].checked){ return element[i].value } }
    return null;
}

function set_radio_value(element, value) {
    for (var i=0; i < element.length; i++){ if (element[i].value === value){ element[i].checked = true } }
}

function clear_inputs(owner_id) {
    console.log(owner_id);
    //Limpa as informações da tela.
    var dict_ids = {'left-os': ['os-num', 'os-client', 'os-project-num', 'os-unid-fabril', 'os-path', 'os-sep',
                                'os-client-initials', 'os-project', 'os-type'],
                    'left-area': ['area-cod', 'area-desc', 'area-type'],
                    'left-sub-area': ['sub-area-cod', 'sub-area-desc', 'sub-area-type'],
                    'left-motor-status': ['motor-status-desc', 'motor-status-cod', 'motor-status-type'],
                    'left-tipo-partida': ['tipo-partida-type', 'tipo-partida-cod', 'tipo-partida-desc']};

    if(owner_id === 'left-tipo-partida') { clear_radio(document.getElementsByName('tipo-partida-options')) }
    for (idd in dict_ids[owner_id]) { document.getElementById(dict_ids[owner_id][idd]).value = '' }
}

function export_file(owner_id){
    console.log(owner_id);
    //Faz download do arquivo com os dados do banco.
    var dict_dt = {'data-os': [v_json, 'TbOsProjeto',  'os-form'],
                   'data-area': [v_json, 'TbArea', 'area-form'],
                   'data-sub-area': [v_json, 'TbSubArea', 'sub-area-form'],
                   'data-motor-status': [v_json, 'TbStatus', 'sub-area-form'],
                   'tipo-partida-type': [v_json, 'TbTipoPartida', 'motor-status-form']};

    if (Object.keys(dict_dt).includes(owner_id)) {
        let result = dict_dt[owner_id];
        for (it in result) { document.getElementById(result[it][0]).value = data[0][result[it][1]] }
        var form_id = result[2]+"-export";
        var str_html = `<input type="hidden" name="table" value=${result[1]}>\n
                        <input type="hidden" name="search" value=${result[0]}>`;
        document.getElementById(form_id).html(str_html);  //innerHTML = str_html;
        document.getElementById(form_id).submit();
    }
}

function import_file(token, owner_id, e){
    console.log(owner_id);
    //Faz download do arquivo com os dados do banco.
    var table = '';
    var search = '';
    var alert_id = '';
    var alert_desc = '';
    var owner_ids = {'data-os': [v_json, 'TbOsProjeto', 'os-alert', 'da OS'],
                     'data-area': [v_json, 'TbArea', 'area-alert', 'da área'],
                     'data-sub-area': [v_json, 'TbSubArea', 'sub-area-alert', 'da sub-área'],
                     'data-motor-status': [v_json, 'TbStatus', 'motor-status-alert', 'do status do motor'],
                     'data-tipo-partida': [v_json, 'TbTipoPartida', 'tipo-partida-alert', 'do tipo de partida']};

    if(Object.keys(owner_ids).includes(owner_id)) {  // Se o id dono do arquivo estiver no dicionário com os demais ids
        search = owner_ids[owner_id][0];
        table = owner_ids[owner_id][1];
        alert_id = owner_ids[owner_id][2];
        alert_desc = owner_ids[owner_id][3];
        var formData = new FormData();
        formData.append('csrfmiddlewaretoken', token);
        formData.append('search', search);
        formData.append('table', table);
        formData.append('file' , e.target.files[0]);
        $.ajax({
            type: "POST",
            url: "a1pro_import_file/",
            dataType: 'json',
            data: formData,
            contentType : false,
            processData : false
        }).done(function( data ) {
            let message = ` Informações: ${alert_desc}.\n\n Status: ${data['status']}`;
            display_alert(message, alert_id);
        });
    }

}

function display_alert(message, alert_id) {
    var str_html = '<div class="alert alert-warning alert-dismissible fade show" role="alert" >\n' +
                       '    <strong>Atenção!</strong>'+message+'\n' +
                       '    <button type="button" id="alert-button" class="close" data-dismiss="alert" aria-label="Close">\n' +
                       '    <span aria-hidden="true">&times;</span>\n' +
                       '    </button>\n' +
                       '</div>';
    document.getElementById(alert_id).innerHTML = str_html;
    setTimeout(function () {
        document.getElementById('alert-button').click();
    }, 1000);
}

function import_data(token, owner_id){
    //Insere os dados no banco.
    console.log(owner_id);
    var data = {};
    var table = '';
    var alert_id = '';
    var alert_desc = '';
    var key = '';
    if (owner_id == 'left-os') {
        data = JSON.stringify({
            'tb_os_p_num': document.getElementById('os-num').value,
            'tb_os_p_num_proj': document.getElementById('os-project-num').value,
            'tb_os_p_desc_proj': document.getElementById('os-project').value,
            'tb_os_p_cliente': document.getElementById('os-client').value,
            'tb_os_p_uni_fabril': document.getElementById('os-unid-fabril').value,
            'tb_os_p_path': document.getElementById('os-path').value,
            'tb_os_p_caracter_tag': document.getElementById('os-sep').value,
            'tb_os_p_cod_cliente': document.getElementById('os-client-initials').value,
        });
        table = 'TbOsProjeto';
        alert_id = 'os-alert';
        alert_desc = 'da OS';
        key = 'os';
    }
    else if (owner_id == 'left-area'){
        data = JSON.stringify({
        'tb_area_nome': document.getElementById('area-cod').value,
        'tb_area_desc': document.getElementById('area-desc').value,
        'tb_area_id_os_p': 'os',
        });
        table = 'TbArea';
        alert_id = 'area-alert';
        alert_desc = 'da área';
        key = 'area';
    }
    else if (owner_id == 'left-sub-area'){
        data = JSON.stringify({
        'tb_sub_area_nome': document.getElementById('sub-area-cod').value,
        'tb_sub_area_desc': document.getElementById('sub-area-desc').value,
        'tb_sub_area_id_area': 'area',
        });
        table = 'TbSubArea';
        alert_id = 'sub-area-alert';
        alert_desc = 'da sub-área';
        key = 'sub_area';
    }
    else if (owner_id == 'left-motor-status'){
        data = JSON.stringify({
        'tb_stt_desc': document.getElementById('motor-status-desc').value,
        'tb_stt_nome': document.getElementById('motor-status-cod').value,
        });
        table = 'TbStatus';
        alert_id = 'motor-status-alert';
        alert_desc = 'do status do motor';
        key = 'motor_status';
    }
    else if (owner_id == 'left-tipo-partida'){
        var tipo = get_radio_value(document.getElementsByName('tipo-partida-options'));
        if (tipo == null){
            tipo = 'Não usado';
        }
        data = JSON.stringify({
        'tb_tp_nome': document.getElementById('tipo-partida-cod').value,
        'tb_tp_desc': document.getElementById('tipo-partida-desc').value,
        'tb_tp_tipo': tipo,
        });
        table = 'TbTipoPartida';
        alert_id = 'tipo-partida-alert';
        alert_desc = 'do tipo de partida';
        key = 'tipo_partida';
    }
    $.ajax({
        type: "POST",
        url: "a1pro_select_insert/",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'data': data,
            'table': table,
            'key': key,
        }
    }).done(function( data ) {
        console.log(data);
        let message = ` Informações ${alert_desc}. ${data['status']}`;
        display_alert(message, alert_id);
    });
}


function exclude_selected_data(token, owner_id){
    console.log(owner_id);
    //Exclui do banco o dado selecionado.
    var dict_dt = {'right-os': ['TbOsProjeto', 'os', 'os-alert', 'da OS'],
                   'right-area': ['TbArea', 'area', 'area-alert', 'da area'],
                   'right-sub-area': ['TbSubArea', 'sub_area', 'sub-area-alert', 'da sub-area'],
                   'right-motor-status': ['TbStatus', 'motor_status', 'motor-status-alert', 'do status do motor'],
                   'right-tipo-partida': ['TbTipoPartida', 'tipo_partida', 'tipo-partida-alert', 'do tipo de partida']};

    if (Object.keys(dict_dt).includes(owner_id)) {
            let dt = dict_dt[owner_id];
            $.ajax({
                type: "POST",
                url: "a1pro_exclude/",
                dataType: 'json',
                data: { 'csrfmiddlewaretoken': token, 'table': dt[0], 'key': dt[1] }
            }).done(function( data ) {
                console.log(data);
                let message = ` Informações ${dt[3]}. ${data['status']}`;
                display_alert(message, dt[2]);
            });
    }
}
