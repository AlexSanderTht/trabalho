function list_options(element_id) {
    //Lista as opções de seleção do banco.
    var search = '';
    var table = '';
    var columns = '';
    if (element_id == 'os-type' || element_id == 'pro-os'){
        search = JSON.stringify({});
        table = 'TbOsProjeto';
        columns = JSON.stringify(['tb_os_projeto.tb_os_p_num'])
    }
    else if(element_id == 'area-type' || element_id == 'pro-area')
    {
        query = 'select dbo.tb_area.tb_area_nome from dbo.tb_area inner join dbo.tb_os_projeto '+
                'on dbo.tb_area.tb_os_id = dbo.tb_os_projeto.tb_os_id where dbo.tb_os_projeto.tb_os_num = '+
                document.getElementById('pro-os').value;
    }
    else if(element_id == 'sub-area-type')
    {
        query = query.concat('select dbo.tb_sub_area.tb_sub_area_nome from dbo.tb_sub_area inner join dbo.tb_area ',
                             'on dbo.tb_sub_area.tb_area_id = dbo.tb_area.tb_area_id ',
                              "where dbo.tb_area.tb_area_nome = ",
                              `'${document.getElementById('area-cod').value}'`);
    }
    list_id = element_id+'-list';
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
            options += '<option value='+data[i][0]+'>'+data[i][0]+'</option>';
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
        columns = JSON.stringify([])
    }
    else if (element_id == 'area-type'){
        query = "select * from dbo.tb_area where dbo.tb_area.tb_area_nome = "+"'"+option_value+"'";
    }
    else if (element_id == 'sub-area-type'){
        query = "select * from dbo.tb_sub_area where dbo.tb_sub_area.tb_sub_area_nome = "+"'"+option_value+"'";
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
            document.getElementById('os-num').value = data[0][1];
            document.getElementById('os-client').value = data[0][2];
            document.getElementById('os-project-num').value = data[0][3];
            document.getElementById('os-unid-fabril').value = data[0][4];
            document.getElementById('os-path').value = data[0][5];
            document.getElementById('os-sep').value = data[0][6];
            document.getElementById('os-client-initials').value = data[0][7];
            document.getElementById('os-project').value = data[0][8];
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
            document.getElementById('pro-os-client').value = data[0][2];
            document.getElementById('pro-os-project-num').value = data[0][3];
            document.getElementById('pro-os-unid-fabril').value = data[0][4];
            document.getElementById('pro-os-project').value = data[0][8];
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
}


function export_data(owner_id){
    //Faz download do arquivo com os dados do banco.
    var query = ''
    var form_id = ''
    if (owner_id == 'left-os'){
        query = 'select * from dbo.tb_os_projeto';
        form_id = 'os-form';
    }
    else if (owner_id == 'left-area'){
        query = 'select * from dbo.tb_area';
        form_id = 'area-form';
    }
    else if (owner_id == 'left-sub-area'){
        query = 'select * from dbo.tb_sub_area';
        form_id = 'sub-area-form';
    }
    var con = 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3';
    var str_html = '<input type="hidden" name="con" value="'+con+'">\n'+
                   '<input type="hidden" name="query" value="'+query+'">'
    document.getElementById(form_id).innerHTML = str_html;
    document.getElementById(form_id).submit();
}


function import_data(token, owner_id){
    //Insere os dados no banco.
    console.log(owner_id)
    var unique_key = '';
    var data = {};
    var owner_data = [];//{table:, table_id_column:, table_key:, table_value:}
    var table = '';
    var alert_id = '';
    var alert_desc = '';
    if (owner_id == 'left-os') {
        data = JSON.stringify({
            'tb_os_num': document.getElementById('os-num').value,
            'tb_os_cliente': document.getElementById('os-client').value,
            'tb_os_num_proj': document.getElementById('os-project-num').value,
            'tb_os_uni_fabril': document.getElementById('os-unid-fabril').value,
            'tb_os_path': document.getElementById('os-path').value,
            'tb_os_caracter_tag': document.getElementById('os-sep').value,
            'tb_os_cod_cliente': document.getElementById('os-client-initials').value,
            'tb_os_projeto': document.getElementById('os-project').value,
        });
        table = '[dbo].[tb_os_projeto]';
        alert_id = 'os-alert';
        alert_desc = ' A OS ';
        owner_data = JSON.stringify([]);
        unique_key = 'tb_os_num';
    }
    else if (owner_id == 'left-area'){
        data = JSON.stringify({
        'tb_area_nome': document.getElementById('area-cod').value,
        'tb_area_desc': document.getElementById('area-desc').value,
        });
        owner_data = JSON.stringify(
            [{'table':'[dbo].[tb_os_projeto]', 'table_id_column':'tb_os_id',
             'table_key':'tb_os_num', 'table_value':document.getElementById('pro-os').value}])
        table = '[dbo].[tb_area]';
        alert_id = 'area-alert';
        alert_desc = ' A área ';
        unique_key = 'tb_area_nome';
    }
    else if (owner_id == 'left-sub-area'){
        data = JSON.stringify({
        'tb_sub_area_nome': document.getElementById('sub-area-cod').value,
        'tb_sub_area_desc': document.getElementById('sub-area-desc').value,
        });
        owner_data = JSON.stringify(
            [{'table':'[dbo].[tb_area]', 'table_id_column':'tb_area_id',
             'table_key':'tb_area_nome', 'table_value':"'"+document.getElementById('area-type').value+"'"}])
        table = '[dbo].[tb_sub_area]';
        alert_id = 'sub-area-alert';
        alert_desc = ' A sub-área ';
        unique_key = 'tb_sub_area_nome';
    }
    $.ajax({
        type: "POST",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'data': data,
            'owner_data': owner_data,
            'table': table,
            'unique_key': unique_key,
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
    var table_id_column = '';
    var table_key = '';
    var table_value = '';
    var list_table_son = [];
    var alert_id = '';
    var alert_desc = '';
    if (owner_id == 'right-os') {
        table = '[dbo].[tb_os_projeto]';
        table_id_column = 'tb_os_id';
        table_key = 'tb_os_num';
        table_value = document.getElementById('os-type').value;
        list_table_son = JSON.stringify(['[dbo].[tb_area]']);
        alert_id = 'os-alert';
        alert_desc = ' A OS ';
    }
    else if (owner_id == 'right-area'){
        table = '[dbo].[tb_area]';
        table_id_column = 'tb_area_id';
        table_key = 'tb_area_nome';
        table_value = "'"+document.getElementById('area-type').value+"'";
        list_table_son = JSON.stringify(['[dbo].[tb_sub_area]']);
        alert_id = 'area-alert';
        alert_desc = ' A area ';
    }
    else if (owner_id == 'right-sub-area'){
        table = '[dbo].[tb_sub_area]';
        table_id_column = 'tb_sub_area_id';
        table_key = 'tb_sub_area_nome';
        table_value = "'"+document.getElementById('sub-area-type').value+"'";
        list_table_son = JSON.stringify([]);
        alert_id = 'sub-area-alert';
        alert_desc = ' A sub-area ';
    }
    $.ajax({
        type: "POST",
        url: "a1pro_exclude",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'table': table,
            'table_id_column': table_id_column,
            'table_key': table_key,
            'table_value': table_value,
            'list_table_son': list_table_son,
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




