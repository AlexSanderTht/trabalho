function clicked(name){
    $(`#${name}`).click();
    }

function selectedFolder(e, name) {
    var theFiles = e.target.files;
    var relativePath = theFiles[0].webkitRelativePath;
    document.getElementById(name).value = relativePath;
}


function select(token) {
        $.ajax({
            type: "POST",
            url: "",
            dataType: 'json',
            data: { 'csrfmiddlewaretoken': token,
                    'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
                    'query': document.getElementById('query').value },
        }).done(function( data ) {
            document.getElementById('l0').innerText = data[0][0];
        });
    }

function list_os_projeto() {
    $.ajax({
        type: "GET",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'query': 'select tb_os_num from dbo.tb_os_projeto',
        }
    }).done(function( data ) {
        var options='';
        for (i in data)
        {
            options += '<option value='+data[i][0]+'>'+data[i][0]+'</option>';
        }
        document.getElementById('os-num-list').innerHTML = options;
    });
}

function select_os_projeto(os) {
    $.ajax({
        type: "GET",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'query': 'select * from dbo.tb_os_projeto where dbo.tb_os_projeto.tb_os_num ='+os,
        }
    }).done(function( data ) {
        document.getElementById('os-num').value = data[0][1];
        document.getElementById('os-client').value = data[0][2];
        document.getElementById('os-project-num').value = data[0][3];
        document.getElementById('os-unid-fabril').value = data[0][4];
        document.getElementById('os-path').value = data[0][5];
        document.getElementById('os-sep').value = data[0][6];
        document.getElementById('os-client-initials').value = data[0][7];
        document.getElementById('os-project').value = data[0][8];
    });
}

function import_data(token, owner_id){
    var data = {};
    var table = '';
    var alert_id = '';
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
    }
    $.ajax({
        type: "POST",
        url: "a1pro_select_insert",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'data': data,
            'table': table,
        }
    }).done(function( data ) {
        console.log(data['status'])
        var str_html = '<div class="alert alert-warning alert-dismissible fade show" role="alert" >\n' +
                       '    <strong>Atenção!</strong> A OS '+data['status']+'\n' +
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


function clear_inputs(owner_id) {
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
}


function export_data(owner_id){
    var query = ''
    var form_id = ''
    if (owner_id == 'left-os'){
        query = 'select * from dbo.tb_os_projeto';
        form_id = 'os-form';
    }
    var con = 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3';
    var str_html = '<input type="hidden" name="con" value="'+con+'">\n'+
                   '<input type="hidden" name="query" value="'+query+'">'
    document.getElementById(form_id).innerHTML = str_html;
    document.getElementById(form_id).submit();
}


function exclude_selected_data(token, owner_id){
    var data = {};
    var table = '';
    var table_id_column = '';
    var table_son = '';
    var alert_id = '';
    if (owner_id == 'right-os') {
        data = JSON.stringify({
            'tb_os_num': document.getElementById('os-num').value,
        });
        table = '[dbo].[tb_os_projeto]';
        table_id_column = 'tb_os_id';
        table_son = '[dbo].[tb_area]';
        alert_id = 'os-alert';
    }
    $.ajax({
        type: "POST",
        url: "a1pro_export_exclude",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'data': data,
            'table': table,
            'table_id_column': table_id_column,
            'table_son': table_son,
        }
    }).done(function( data ) {
        console.log(data['status'])
        var str_html = '<div class="alert alert-warning alert-dismissible fade show" role="alert" >\n' +
                       '    <strong>Atenção!</strong> A OS '+data['status']+'\n' +
                       '    <button type="button" class="close" data-dismiss="alert" id="alert-button" aria-label="Close">\n' +
                       '    <span aria-hidden="true">&times;</span>\n' +
                       '    </button>\n' +
                       '</div>';
        document.getElementById(alert_id).innerHTML = str_html;
        console.log(document.getElementById('alert-button')).click();
    });
}

function get_path(text){
    console.log(text)
    $.ajax({
        type: "GET",
        url: "a1pro_get_path",
        dataType: 'json',
        data: {
            'path': text,
        }
    }).done(function( data ) {
        var options='';
        for (i in data)
        {
            options += '<option value='+data[i]+'>'+data[i]+'</option>';
        }
        document.getElementById('acess-list').innerHTML = options;
    });
}

function select_path(text){
    console.log(text)
    var new_text = document.getElementById('acess-bandeja-cabo').value + text + '\\';
    document.getElementById('acess-bandeja-cabo').value = new_text;
    get_path(new_text);
}

function clear_path(){
    document.getElementById('acess-bandeja-cabo').value = '';
    var options='';
    for (i in ['P:', 'Q:'])
    {
        options += '<option value='+data[i]+'>'+data[i]+'</option>';
    }
    if (options){
        document.getElementById('acess-list').innerHTML = options;
    }
}

