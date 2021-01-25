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
        url: "query",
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
        document.getElementById('list_os_projeto').innerHTML = options;
    });
}

function select_os_projeto(os) {
    $.ajax({
        type: "GET",
        url: "query",
        dataType: 'json',
        data: {
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'query': 'select * from dbo.tb_os_projeto where dbo.tb_os_projeto.tb_os_num ='+os,
        }
    }).done(function( data ) {
        document.getElementById('os_num').value = data[0][1];
        document.getElementById('client').value = data[0][2];
        document.getElementById('project_num').value = data[0][3];
        document.getElementById('unid_fabril').value = data[0][4];
        document.getElementById('os_path').value = data[0][5];
        document.getElementById('sep').value = data[0][6];
        document.getElementById('client_initials').value = data[0][7];
        document.getElementById('project').value = data[0][8];
    });
}

function insert_os_projeto(token){
    var data =  JSON.stringify({'tb_os_num':document.getElementById('os_num').value,
                'tb_os_cliente':document.getElementById('client').value,
                'tb_os_num_proj':document.getElementById('project_num').value,
                'tb_os_uni_fabril':document.getElementById('unid_fabril').value,
                'tb_os_path':document.getElementById('os_path').value,
                'tb_os_caracter_tag':document.getElementById('sep').value,
                'tb_os_cod_cliente':document.getElementById('client_initials').value,
                'tb_os_projeto':document.getElementById('project').value,
    });
    $.ajax({
        type: "POST",
        url: "query",
        dataType: 'json',
        data: {
            'csrfmiddlewaretoken': token,
            'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
            'data': data,
            'table': '[dbo].[tb_os_projeto]',
        }
    }).done(function( data ) {
        console.log(data)
    });
}

function view_owner(owner){
    console.log(owner);
}
