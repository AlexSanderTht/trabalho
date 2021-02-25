function list_options(element_id) {
    //Lista as opções de seleção do banco.
    var search = '';
    var table = '';
    var columns = '';
    var key = '';
    if (element_id == 'os-type' || element_id == 'pro-os'){
        search = JSON.stringify({});
        table = 'TbOsProjeto';
        columns = JSON.stringify(['tb_os_projeto.tb_os_p_id', 'tb_os_projeto.tb_os_p_num']);
        key = 'os';
    }
    else if(element_id == 'area-type' || element_id == 'pro-area')
    {
        search = JSON.stringify({'tb_area.tb_area_id_os_p':'os'});
        table = 'TbArea';
        columns = JSON.stringify(['tb_area.tb_area_id', 'tb_area.tb_area_nome']);
        key = 'area';
    }
    else if(element_id == 'sub-area-type')
    {
        search = JSON.stringify({'tb_sub_area.tb_sub_area_id_area':'area'});
        table = 'TbSubArea';
        columns = JSON.stringify(['tb_sub_area.tb_sub_area_id', 'tb_sub_area.tb_sub_area_nome']);
        key = 'sub_area';
    }
    else if(element_id == 'motor-status-type')
    {
        search = JSON.stringify({});
        table = 'TbStatus';
        columns = JSON.stringify(['tb_status.tb_stt_id', 'tb_status.tb_stt_nome']);
        key = 'motor_status';
    }
    var list_id = element_id+'-list';
    $.ajax({
        type: "GET",
        url: "a1pro_list_options",
        dataType: 'json',
        data: {
            'search': search,
            'table': table,
            'columns': columns,
            'key': key,
        }
    }).done(function( data ) {
        console.log(data)
        var options='';
        for (i in data)
        {
            options += `<option value=${data[i][1]}>${data[i][1]}</option>`;
        }
        document.getElementById(list_id).innerHTML = options;
    });
}

function selected_option(element_id, option_value) {
    //Apresenta os dados cadastrados conforme seleção.
    var search = '';
    var table = '';
    var columns = '';
    var key = '';
    if (element_id == 'os-type' || element_id == 'pro-os'){
        key = 'os';
        search = JSON.stringify({'tb_os_projeto.tb_os_p_id':option_value});
        table = 'TbOsProjeto';
        columns = JSON.stringify([]);
    }
    else if (element_id == 'area-type' || element_id == 'pro-area'){
        key = 'area';
        search = JSON.stringify({'tb_area.tb_area_id':option_value});
        table = 'TbArea';
        columns = JSON.stringify([]);
    }
    else if (element_id == 'sub-area-type'){
        key = 'sub_area';
        search = JSON.stringify({'tb_sub_area.tb_sub_area_id':option_value});
        table = 'TbSubArea';
        columns = JSON.stringify([]);
    }
    else if(element_id == 'motor-status-type')
    {
        search = JSON.stringify({'tb_status.tb_stt_id':option_value});
        table = 'TbStatus';
        columns = JSON.stringify([]);
        key = 'motor_status';
    }
    $.ajax({
        type: "GET",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'search': search,
            'table': table,
            'columns': columns,
            'key': key,
        }
    }).done(function( data ) {
        console.log(data)
        if (element_id == 'os-type'){
            document.getElementById('os-num').value = data[0][2];
            document.getElementById('os-project-num').value = data[0][3];
            document.getElementById('os-project').value = data[0][4];
            document.getElementById('os-client').value = data[0][5];
            document.getElementById('os-unid-fabril').value = data[0][6];
            document.getElementById('os-path').value = data[0][7];
            document.getElementById('os-sep').value = data[0][8];
            document.getElementById('os-client-initials').value = data[0][9];
        }
        else if(element_id == 'area-type'){
            document.getElementById('area-desc').value = data[0][2];
            document.getElementById('area-cod').value = data[0][3];
        }
        else if(element_id == 'sub-area-type'){
            document.getElementById('sub-area-desc').value = data[0][2];
            document.getElementById('sub-area-cod').value = data[0][3];
        }
        else if(element_id == 'pro-os'){
            document.getElementById('pro-os-project-num').value = data[0][3];
            document.getElementById('pro-os-project').value = data[0][4];
            document.getElementById('pro-os-client').value = data[0][5];
            document.getElementById('pro-os-unid-fabril').value = data[0][6];
        }
        else if(element_id == 'pro-area'){
            document.getElementById('pro-area-desc').value = data[0][2];
        }
        else if(element_id == 'motor-status-type')
        {
            document.getElementById('motor-status-desc').value = data[0][1];
            document.getElementById('motor-status-cod').value = data[0][2];
        }
    });
}


function clear_inputs(owner_id) {
    //Limpa as informações da tela.
    if (owner_id == 'left-os'){
        document.getElementById('os-num').value = '';
        document.getElementById('os-client').value = '';
        document.getElementById('os-project-num').value = '';
        document.getElementById('os-unid-fabril').value = '';
        document.getElementById('os-path').value = '';
        document.getElementById('os-sep').value = '';
        document.getElementById('os-client-initials').value = '';
        document.getElementById('os-project').value = '';
        document.getElementById('os-project').value = '';
        document.getElementById('os-type').value = '';
    }
    else if (owner_id == 'left-area'){
        document.getElementById('area-cod').value = '';
        document.getElementById('area-desc').value = '';
        document.getElementById('area-type').value = '';
    }
    else if (owner_id == 'left-sub-area'){
        document.getElementById('sub-area-cod').value = '';
        document.getElementById('sub-area-desc').value = '';
        document.getElementById('sub-area-type').value = '';
    }
    else if(owner_id == 'left-motor-status')
    {
        document.getElementById('motor-status-desc').value = '';
        document.getElementById('motor-status-cod').value = '';
        document.getElementById('motor-status-type').value = '';
    }
}


function export_data(owner_id){
    //Faz download do arquivo com os dados do banco.
    var table = '';
    var search = '';
    var form_id = '';
    if (owner_id == 'left-os'){
        table = 'TbOsProjeto';
        search = JSON.stringify({});
        form_id = 'os-form';
    }
    else if (owner_id == 'left-area'){
        search = JSON.stringify({});
        table = 'TbArea';
        form_id = 'area-form';
    }
    else if (owner_id == 'left-sub-area'){
        search = JSON.stringify({});
        table = 'TbSubArea';
        form_id = 'sub-area-form';
    }
    else if(element_id == 'motor-status-type')
    {
        search = JSON.stringify({});
        table = 'TbStatus';
        form_id = 'motor-status-form';
    }
    // Corrigir.
    /*var myForm = document.getElementById(form_id);
    var formData = new FormData(myForm);
    formData.append('table', table);
    formData.append('search', search);
    myForm.submit();*/
    var str_html = `<input type="hidden" name="table" value=${table}>\n
                    <input type="hidden" name="search" value=${search}>`
    document.getElementById(form_id).innerHTML = str_html;
    document.getElementById(form_id).submit();
}


function display_alert(alert_desc, alert_status, alert_id){
    var str_html = '<div class="alert alert-warning alert-dismissible fade show" role="alert" >\n' +
                       '    <strong>Atenção!</strong> A informação'+alert_desc+alert_status+'\n' +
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
    console.log(owner_id)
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
        alert_desc = 'da OS ';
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
        alert_desc = 'da área ';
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
        alert_desc = 'da sub-área ';
        key = 'sub_area';
    }
    else if (owner_id == 'left-motor-status'){
        data = JSON.stringify({
        'tb_stt_desc': document.getElementById('motor-status-desc').value,
        'tb_stt_nome': document.getElementById('motor-status-cod').value,
        });
        table = 'TbStatus';
        alert_id = 'motor-status-alert';
        alert_desc = ' do status do motor ';
        key = 'motor_status';
    }

    $.ajax({
        type: "POST",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'data': data,
            'table': table,
            'key': key,
        }
    }).done(function( data ) {
        console.log(data);
        display_alert(alert_desc, data['status'], alert_id);
    });
}


function exclude_selected_data(token, owner_id){
    //Exclui do banco o dado selecionado.
    var table = '';
    var key = ''
    var alert_id = '';
    var alert_desc = '';
    if (owner_id == 'right-os') {
        table = 'TbOsProjeto';
        key = 'os';
        alert_id = 'os-alert';
        alert_desc = 'da OS ';
    }
    else if (owner_id == 'right-area'){
        table = 'TbArea';
        key = 'area';
        alert_id = 'area-alert';
        alert_desc = 'da area ';
    }
    else if (owner_id == 'right-sub-area'){
        table = 'TbSubArea';
        key = 'sub_area';
        alert_id = 'sub-area-alert';
        alert_desc = 'da sub-area ';
    }
    else if (owner_id == 'right-motor-status'){
        table = 'TbStatus';
        key = 'motor_status';
        alert_id = 'motor-status-alert';
        alert_desc = ' do status do motor ';
    }
    $.ajax({
        type: "POST",
        url: "a1pro_exclude",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'table': table,
            'key': key,
        }
    }).done(function( data ) {
        console.log(data);
        display_alert(alert_desc, data['status'], alert_id);
    });
}




