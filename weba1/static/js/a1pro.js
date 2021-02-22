function list_options(element_id) {
    //Lista as opções de seleção do banco.
    var search = '';
    var table = '';
    var columns = '';
    if (element_id == 'os-type' || element_id == 'pro-os'){
        search = JSON.stringify({});
        table = 'TbOsProjeto';
        columns = JSON.stringify(['tb_os_projeto.tb_os_p_num']);
    }
    else if(element_id == 'area-type' || element_id == 'pro-area')
    {
        search = JSON.stringify({'tb_os_projeto.tb_os_p_num':document.getElementById('pro-os').value});
        table = 'TbArea';
        columns = JSON.stringify(['tb_area.tb_area_nome']);
    }
    else if(element_id == 'sub-area-type')
    {
        search = JSON.stringify({'tb_area.tb_area_nome':document.getElementById('area-cod').value});
        table = 'TbSubArea';
        columns = JSON.stringify(['tb_sub_area.tb_sub_area_nome']);
    }
    var list_id = element_id+'-list';
    $.ajax({
        type: "GET",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'search': search,
            'table': table,
            'columns': columns,
        }
    }).done(function( data ) {
        console.log(data)
        var options='';
        for (i in data)
        {
            options += `<option value=${data[i][0]}>${data[i][0]}</option>`;
        }
        document.getElementById(list_id).innerHTML = options;
    });
}

function selected_option(element_id, option_value) {
    //Apresenta os dados cadastrados conforme seleção.
    var search = '';
    var table = '';
    var columns = '';
    if (element_id == 'os-type' || element_id == 'pro-os'){
        search = JSON.stringify({'tb_os_projeto.tb_os_p_num':option_value});
        table = 'TbOsProjeto';
        columns = JSON.stringify([]);
    }
    else if (element_id == 'area-type'){
        search = JSON.stringify({'tb_area.tb_area_nome':option_value});
        table = 'TbArea';
        columns = JSON.stringify([]);
    }
    else if (element_id == 'sub-area-type'){
        search = JSON.stringify({'tb_sub_area.tb_sub_area':option_value});
        table = 'TbSubArea';
        columns = JSON.stringify([]);
    }
    $.ajax({
        type: "GET",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'search': search,
            'table': table,
            'columns': columns,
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
    });
}

function find_id(columns, table, search){
   var request = new XMLHttpRequest();
   request.open('GET', `a1pro_select_insert?columns=${columns}&table=${table}&search=${search}`, false);
   request.send();
   data = JSON.parse(request.responseText);
   return data[0][0]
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
    }
    // Corrigir.
    var str_html = `<input type="hidden" name="table" value=${table}>\n
                    <input type="hidden" name="search" value=${search}>`
    document.getElementById(form_id).innerHTML = str_html;
    document.getElementById(form_id).submit();
}


function import_data(token, owner_id){
    //Insere os dados no banco.
    console.log(owner_id)
    var data = {};
    var table = '';
    var alert_id = '';
    var alert_desc = '';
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
        alert_desc = ' A OS ';
    }
    else if (owner_id == 'left-area'){
        let os_columns = JSON.stringify(['tb_os_projeto.tb_os_p_id']);
        let os_table = 'TbOsProjeto';
        let os_search = JSON.stringify({'tb_os_projeto.tb_os_p_num':document.getElementById('pro-os').value});
        data = JSON.stringify({
        'tb_area_nome': document.getElementById('area-cod').value,
        'tb_area_desc': document.getElementById('area-desc').value,
        'tb_area_id_os_p': find_id(os_columns, os_table, os_search),
        });
        table = 'TbArea';
        alert_id = 'area-alert';
        alert_desc = ' A área ';
    }
    else if (owner_id == 'left-sub-area'){
        let os_columns = JSON.stringify(['tb_area.tb_area_id']);
        let os_table = 'TbArea';
        let os_search = JSON.stringify({'tb_os_projeto.tb_os_p_num':document.getElementById('pro-os').value});
        data = JSON.stringify({
        'tb_sub_area_nome': document.getElementById('sub-area-cod').value,
        'tb_sub_area_desc': document.getElementById('sub-area-desc').value,
        'tb_sub_area_id_area': find_id(os_columns, os_table, os_search),
        });
        table = 'TbSubArea';
        alert_id = 'sub-area-alert';
        alert_desc = ' A sub-área ';
    }
    $.ajax({
        type: "POST",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'data': data,
            'table': table,
        }
    }).done(function( data ) {
        console.log(data['status'])
        var str_html = '<div class="alert alert-warning alert-dismissible fade show" role="alert" >\n' +
                       '    <strong>Atenção!</strong>'+alert_desc+data['status']+'\n' +
                       '    <button type="button" id="alert-button" class="close" data-dismiss="alert" aria-label="Close">\n' +
                       '    <span aria-hidden="true">&times;</span>\n' +
                       '    </button>\n' +
                       '</div>';
        document.getElementById(alert_id).innerHTML = str_html;
        setTimeout(function () {
            document.getElementById('alert-button').click();
        }, 1000)
    });
}


function exclude_selected_data(token, owner_id){
    //Exclui do banco o dado selecionado.
    var table = '';
    var data = ''
    var alert_id = '';
    var alert_desc = '';
    if (owner_id == 'right-os') {
        table = 'TbOsProjeto';
        data = JSON.stringify({'tb_os_p_num':document.getElementById('os-type').value});
        alert_id = 'os-alert';
        alert_desc = ' A OS ';
    }
    else if (owner_id == 'right-area'){
        table = 'TbArea]';
        data = JSON.stringify({'tb_area.tb_area_nome':`'${document.getElementById('area-type').value}'`});
        alert_id = 'area-alert';
        alert_desc = ' A area ';
    }
    else if (owner_id == 'right-sub-area'){
        table = 'TbSubArea';
        data = JSON.stringify({'tb_sub_area.tb_sub_area_nome':`'${document.getElementById('sub-area-type').value}'`});
        alert_id = 'sub-area-alert';
        alert_desc = ' A sub-area ';
    }
    $.ajax({
        type: "POST",
        url: "a1pro_exclude",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'table': table,
            'data':data,
        }
    }).done(function( data ) {
        console.log(data['status'])
        var str_html = '<div class="alert alert-warning alert-dismissible fade show" role="alert" >\n' +
                       '    <strong>Atenção!</strong>'+alert_desc+data['status']+'\n' +
                       '    <button type="button" class="close" data-dismiss="alert" id="alert-button" aria-label="Close">\n' +
                       '    <span aria-hidden="true">&times;</span>\n' +
                       '    </button>\n' +
                       '</div>';
        document.getElementById(alert_id).innerHTML = str_html;
        setTimeout(function () {
            document.getElementById('alert-button').click();
        }, 1000)
    });
}




