
function set_storage_session(key, value){
    /** função para salvar valores na sessão
     * @key {String} nome da chave
     * @value {String} valor da chave
    * */
    sessionStorage.setItem(key, value);
    return true;
}

function get_storage_session(key){
    /** função para salvar valores na sessão
     * @key {String} nome da chave que foi salva
     * @return {String} valor salvo na sessão
    * */
    return sessionStorage.getItem(key);
}

function set_cookies(key, value, days){
    /** função para salvar valores nos cookies
     * @key {String} nome da chave
     * @value {String} valor da chave
    * */

    var expires = "";
    if (days) {
        var date = new Date();
        date.setTime(date.getTime() + (days*24*60*60*1000));
        expires = "; expires=" + date.toUTCString();
    }
    document.cookie = key + "=" + (value || "")  + expires + "; path=/; SameSite=Lax; Secure";
    return true;
}

async function cookies_os(){
    let value_os = $('#pro-os').val();
    if (value_os!="none"){
        set_cookies('OS', value_os,1)
        let datas_tools = await verify_tools_user()
        disblock_all_elements(datas_tools['list_hierarchy'])
        block_only_elements_acess(datas_tools['list_hierarchy'], datas_tools['names_tools'])
        set_cookies('hierarchy', datas_tools['name_hierarchy'], 1)
    }
}

function block_only_elements_acess(all_elements, elements_pert){
    for(let i = 0; i < all_elements.length; i++){
        if(elements_pert.includes(all_elements[i])){
            $('#'+all_elements[i].replaceAll(' ', '-')+'-dropdown').show()
        }
        else {
            $('#'+all_elements[i].replaceAll(' ', '-')+'-dropdown').hide()
        }
    }
}

function verify_hierarchy_in_screen(screen){
    /**
     * Verifica a hierarquia do usuario pelos cookies, para limitar as ferramentas dele
     * @screen {string} - Tela que vai bloquear os botões, ligações ou equipamentos
     */
    var cookie_hierarchy = get_cookie('hierarchy')
    if(cookie_hierarchy == 'USUÁRIO DA DISCIPLINA'){
        block_buttons_eqp_lig(true, screen)
    }
    else{
        block_buttons_eqp_lig(false, screen)
    }
}

function get_cookie(cookie_name){
    let all_cookies = document.cookie.split(';')
    var cookie_value = ''
    for(let i = 0; i < all_cookies.length; i++){
        if(all_cookies[i].includes(cookie_name)){
            cookie_value = all_cookies[i].split('=')[1]
            break
        }
    }
    return cookie_value
}
function block_buttons_eqp_lig(disabled, lig_or_eqp){
    /**
     * Manipula os botões dentro das telas de ligação ou equipamentos
     * @disabled {boolean} - Para desabilitar os botoes basta por true, e habilitar false
     * @lig_or_eqp {string} - 'lig' OU 'eqp'
     */
    document.getElementById('btn-'+lig_or_eqp+'-alterar').disabled=disabled
    document.getElementById('btn-'+lig_or_eqp+'-adc').disabled=disabled
    document.getElementById('btn-'+lig_or_eqp+'-excluir').disabled=disabled
    document.getElementById('btn-'+lig_or_eqp+'-import').disabled=disabled
}

function disblock_all_elements(list_elements){
    /**
     * desbloqueia todos as ferramentas do a1pro
     * @list_elements {array} - Lista com todas as ferramentas do a1pro que veio do banco de dados
     */
    for(let i = 0; i < list_elements.length; i++){
        $('#'+list_elements[i].replaceAll(' ', '-')+'-dropdown').show()
    }
}
async function verify_tools_user(){
    let datas = {}
    await $.ajax({
        type: "GET",
        url: "VerifyToolsUserA1Pro/",
        dataType: 'json',
        success: function (data){
            datas = data
      },
      failure: function(error){
          alert("erro")
      },
    })
    return datas
}

function save_session_by_id(key,id){
    /** função para guardar as informações na sessão pelo ID
     * @key {String} nome da chave
     * @id {int} id recebido
     */
    const value = document.getElementById(id).value;
    set_storage_session(key, value);
    if (key === 'OSA1PRO'){
        set_storage_session('AREAA1PRO', null);
    }
}

function check_os_and_area(tela){
    /**#função que verifica que há uma os e uma area válida antes de preencher
     * @id_modal {String} Nome do id que vai ser chamado o modal
     * @return {Boolean} false para falha e true para funcionou
     */
    const os_value = $('#pro-os').val();
    const area_value = $('#pro-area').val();
    var url = ''
    if(os_value === 'none' || os_value === ''){
        alert("Selecione a OS!");
        return false
    }else if(area_value === 'none' || area_value === ''){
        alert("Selecione a AREA!");
        return false
    }
    else{
        console.log(document.cookie)
        set_cookies('OS', os_value, 1)
        set_cookies('Area', area_value, 1)
        if (tela == 'cargas'){
            url = `/app/eletrica/a1pro/TelaCarga/`
        }
        else {
            url = `/app/eletrica/a1pro/TelaEquips/`
        }
        window.open(url, '_self')
        //window.location.href = `/app/eletrica/a1pro/TelaCarga/`
        //const element = new bootstrap.Modal(document.getElementById(id_modal), {
        //    backdrop:'static',
        //    keyboard: true
        //});
        //element.show()
    }
}

const dict_valid = {};


function list_options(element_id, select=false) {
    //Lista as opções de seleção do banco.
    var dict_dt = {'os-type': [0, 'TbOsProjeto'],
                   'area-type': [$(`#pro-os`).val(), 'TbArea'],
                   'sub-area-type': [$(`#area-type`).val(), 'TbSubArea'],
                   'motor-status-type': [0, 'TbStatus'],
                   'tipo-partida-type': [0, 'TbTipoPartida'],
                   get 'pro-area'() {return this["area-type"]},
                   get 'pro-os'() {return this["os-type"]}};

    if (Object.keys(dict_dt).includes(element_id)){ // Se a chave do elemento está no dicionário, faz requisição por ajax
        var list_id = element_id+'-list';
        if (element_id == 'pro-area' && select == true){
            if ($(`#pro-os`).val() == 'none'){
                $(`#${element_id}`).html(`<option value="none">---</option>`)
                return false
            }
        }
        $.ajax({
            type: "GET",
            url: "list_options/",
            dataType: 'json',
            data: {'table': dict_dt[element_id][1], 'find': dict_dt[element_id][0]}
        }).done(function(data) {
            if( data[0] === 'erro' ){
                alert(data[1])
            } else {
                var options='';
                if(select == true){
                    list_id = element_id
                    options += `<option value="none">---</option>`
                }
                let resposta = data['resposta'];
                console.log(resposta);
                for (i in resposta) { options += `<option value=${resposta[i]}>${resposta[i]}</option>` }
                $(`#${list_id}`).html(options);
                dict_valid[element_id] = resposta;
            }
        });
    }
}


window.onload = list_options('pro-os', select=true)

function selected_option(element_id, option_value) {  //Apresenta os dados cadastrados conforme seleção.
    var dict_dt = {'os-type': 'TbOsProjeto',
                   'area-type': 'TbArea',
                   'sub-area-type': 'TbSubArea',
                   'motor-status-type': 'TbStatus',
                   'tipo-partida-type': 'TbTipoPartida',
                   get 'pro-os'() { return this["os-type"] },
                   get 'pro-area'() { return this["area-type"] } };

    console.log(`Inclui ${dict_valid[element_id].includes($(`${element_id}`).val())}`);

    if (Object.keys(dict_dt).includes(element_id) && Object.keys(dict_valid).includes(element_id) ) { // Se a chave do elemento está no dicionário, faz requisição por AJAX
        $.ajax({
            type: "GET",
            url: "select_insert/",
            dataType: 'json',
            data: { 'find': option_value, 'table': dict_dt[element_id] }
        }).done(function (data) {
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
                for (it in result[0]) { document.getElementById(result[it][0]).value = data[0][result[it][1]] }
                if (element_id === 'tipo-partida-type') {  // Caso especial
                    set_radio_value(document.getElementsByName('tipo-partida-options'), data[0][3]);
                } /*else if (element_id === 'pro-os') {  // Nesse caso, preenche os detalhes do projeto na tela inicial
                    let os_detail = ['pro-os-project', 'pro-os-project-num', 'pro-os-unid-fabril', 'pro-os-client'];
                    for (i in os_detail) {$(`#${os_detail[i]}`).value = data['detalhes'][i]}
                }*/
            }
        });
    }
}

function clear_radio(element) { for (var i=0; i < element.length; i++){ element[i].checked = false; } }

function get_radio_value(element) {
    for (var i=0; i < element.length; i++){ if (element[i].checked){ return element[i].value } }
    return null;
}

function set_radio_value(element, value) {
    for (var i=0; i < element.length; i++){ if (element[i].value === value){ element[i].checked = true } }
}

function clear_inputs(owner_id) {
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
    var dict_dt = {'data-os': ['TbOsProjeto',  'os-form'],
                   'data-area': ['TbArea', 'area-form'],
                   'data-sub-area': ['TbSubArea', 'sub-area-form'],
                   'data-motor-status': ['TbStatus', 'sub-area-form'],
                   'tipo-partida-type': ['TbTipoPartida', 'motor-status-form']};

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
    var owner_ids = {'data-os': ['TbOsProjeto', 'os-alert', 'da OS'],
                     'data-area': ['TbArea', 'area-alert', 'da área'],
                     'data-sub-area': ['TbSubArea', 'sub-area-alert', 'da sub-área'],
                     'data-motor-status': ['TbStatus', 'motor-status-alert', 'do status do motor'],
                     'data-tipo-partida': ['TbTipoPartida', 'tipo-partida-alert', 'do tipo de partida']};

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
    setTimeout(function () { document.getElementById('alert-button').click() }, 1000);
}

function import_data(token, owner_id){
    // Dicionário com os ids apontando para uma lista
    var dict_dados = {'left-os': ['TbOsProjeto', ['os-num', 'os-project-num', 'os-project', 'os-client',
                                                  'os-unid-fabril', 'os-path', 'os-sep', 'os-client-initials']],
                      'left-area': ['TbArea', ['area-cod', 'area-desc']],
                      'left-sub-area': ['TbSubArea', ['sub-area-cod', 'sub-area-desc']],
                      'left-motor-status': ['TbStatus', ['motor-status-desc', 'motor-status-cod']],
                      'left-tipo-partida': ['TbTipoPartida', ['tipo-partida-cod', 'tipo-partida-desc', 'tipo-partida-options']]};

    //TODO: TRATAR NO BACK-END O TIPO DA PARTIDA tipo = 'Não usado'; SE O RADIOVALUE FOR 0

    if (Object.keys(dict_dados).includes(owner_id)){
        var table = dict_dados[owner_id][0];
        var data = [];
        let items = dict_dados[owner_id][1];
        for (itt in items) {data.push(items[itt])};
        $.ajax({
            type: "POST",
            url: "a1pro_select_insert/",
            dataType: 'json',
            data: {'csrfmiddlewaretoken': token, 'data': data, 'table': table}
        }).done(function( data ) {
            console.log(data);
            let message = ` Informações ${table}. ${data['status']}`;
            display_alert(message, alert_id);
        });
    }
}

function exclude_selected_data(token, owner_id){
    //Exclui do banco o dado selecionado.
    let dict_dt = {'right-os': ['TbOsProjeto', 'os', 'os-alert', 'da OS'],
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
                                // CADASTRO DA OS

// Ramon Peretti

// função para cadastrar os no banco
function import_data_tb_os() {
    const num = document.getElementById('os-num').value
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    const sep = document.getElementById('os-sep').value
    const client = document.getElementById('os-client').value
    const project = document.getElementById('os-project').value
    const num_proj = document.getElementById('os-project-num').value
    const initials_client = document.getElementById('os-client-initials').value
    const unid_fabril = document.getElementById('os-unid-fabril').value
    const path = document.getElementById('os-path').value

    if (sep.length > 5){
        document.getElementById('os-sep').value=""
        return alert('Digite no maximo 5 caracteres no Separador!')
    }

    if (isNaN(num)){
        document.getElementById('os-num').value=""
        return alert('Campo Número não é permitido letras ou caracteres especiais!')
    }

    if (initials_client.length > 5){
        document.getElementById('os-client-initials').value=""
        return alert('Digite no maximo 5 caracteres nas Iniciais!')
    }

    if (num == "" || sep == "" || client == "" || project == "" || num_proj == "" || initials_client == "" || unid_fabril == "" || path == "" ){
        return alert('Digite todos os campos!')
    }

    $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "register_os/",
              dataType: 'json',
              data: {'num': num,
                     'sep': sep,
                     'client': client,
                     'project': project,
                     'num_proj': num_proj,
                     'initials_client': initials_client,
                     'unid_fabril': unid_fabril,
                     'path': path},
              success: function (data){
                  alert('Dados cadastrados com sucesso!');
                  clean_forms()
              },
              error: function (){
                  alert('Não pode cadastrar uma OS ja existente')
                  document.getElementById('os-num').value=""
              }

          });
}

// função para limpar os formularios
function clean_forms() {
    document.getElementById('os-num').value=""
    document.getElementById('os-sep').value=""
    document.getElementById('os-client').value=""
    document.getElementById('os-project').value=""
    document.getElementById('os-project-num').value=""
    document.getElementById('os-client-initials').value=""
    document.getElementById('os-unid-fabril').value=""
    document.getElementById('os-path').value=""
    document.getElementById('os-type').value=""
    document.getElementById('os-type').readOnly=false
    document.getElementById('os-num').readOnly=false

}

// Função para bloquear o formulario search ao comecar a digitar no formulario de numero de os
function block_search(){
    document.getElementById('os-type').readOnly=true
}


// Classe para manipulação de dados da OS
class Update_datas{
    constructor() {
        this.num_os = this.catch_num_os()
    }

    catch_num_os(){
        console.log(document.getElementById('os-type').value)
        return document.getElementById('os-type').value

    }

    take_front_end(){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "search_os/",
              dataType: 'json',
              data: {'num_os': this.num_os},
              success: function (data){
                  if(data['erro']){
                      return alert(data['erro'])
                  }
                  else {
                      document.getElementById('os-num').value = data['num']
                      document.getElementById('os-num').readOnly = true
                      document.getElementById('os-sep').value = data['sep']
                      document.getElementById('os-client').value = data['client']
                      document.getElementById('os-project').value = data['project']
                      document.getElementById('os-project-num').value = data['num_proj']
                      document.getElementById('os-client-initials').value = data['initials']
                      document.getElementById('os-unid-fabril').value = data['unid']
                      document.getElementById('os-path').value = data['path']
                  }
              }
          });
    }

    // Método para atualizar a OS
    update_datas(){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        const sep = document.getElementById('os-sep').value
        const client = document.getElementById('os-client').value
        const project = document.getElementById('os-project').value
        const num_proj = document.getElementById('os-project-num').value
        const initials_client = document.getElementById('os-client-initials').value
        const unid_fabril = document.getElementById('os-unid-fabril').value
        const path = document.getElementById('os-path').value
        const search = document.getElementById('os-type').value

        if (sep.length > 5){
            document.getElementById('os-sep').value=""
            return alert('Digite no maximo 5 caracteres no Separador!')
        }

        if (initials_client.length > 5){
            document.getElementById('os-client-initials').value=""
            return alert('Digite no maximo 5 caracteres nas Iniciais!')
        }

        $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "update_os/",
              dataType: 'json',
              data: {'num': search,
                     'sep': sep,
                     'client': client,
                     'project': project,
                     'num_proj': num_proj,
                     'initials_client': initials_client,
                     'unid_fabril': unid_fabril,
                     'path': path},
              success: function (data){
                  alert('Dados atualizados com sucesso!');
                  clean_forms()
              }

          });
    }

    // Método para excluir a os caso ela não tenha area cadastrada
    drop_os(){
        const search = document.getElementById('os-type').value
        if (search == ""){
            return alert("Selecione a OS para poder excluir")
        }
        $.ajax({
              type: "GET",
              url: "drop_os/",
              dataType: 'json',
              data: {'num': this.num_os},
              success: function (data){
                  if (data['erro']){
                      alert("Não podemos excluir uma OS com uma area cadastrada")
                      clean_forms()
                  }
                  else{
                      console.log(data)
                      alert("Os excluida com sucesso!")
                      clean_forms()
                  }
              }
          });

    }

}

function send_back_front_end(){
    var obj = new Update_datas();
    obj.take_front_end()
}

function exec_update_method(){
    var obj = new Update_datas()
    obj.update_datas()
}

function drop_os(){
    var obj = new Update_datas()
    obj.drop_os()
}

                                    // FIM DO CADASTRO DA OS


                                    // INICIO DO CADASTRAMENTO DE AREA
// função para cadastrar a area
function register_area(){
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    const cdg = document.getElementById('area-cod').value
    var desc = document.getElementById('area-desc').value
    const os = document.getElementById('pro-os').value

    for(i in cdg){
        if(cdg[i] == " "){
            return alert("Um código não pode conter espaço!")
        }
    }
    if (os === "") {
        return alert("Por favor selecione uma Os para cadastrar uma nova area!")
    }

    if (cdg.length > 10){
        return alert("Só é permitido cadastrar um codigo de no maximo 10 caracteres!")
    }

    if (cdg == "" || desc == "" ){
        return alert("Por favor preencha os campos para poder cadastrar!")
    }
     $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "register_area/",
              dataType: 'json',
              data: { 'codigo': cdg,
                      'desc': desc,
                      'os': os },
              success: function (data){
                  if (data['erro_desc']){
                      document.getElementById('area-desc').value = ""
                      return alert(data['erro_desc'])
                  }
                  if(data['erro']){
                      clean_forms_area()
                      return alert(data['erro'])
                  }
                  if(data['cdg']){
                      alert('Dados cadastrados com sucesso!');
                      clean_forms_area()
                  }
              }

          });
}

// função para limpar os formularios da area
function clean_forms_area(){
    document.getElementById('area-cod').value = ""
    document.getElementById('area-desc').value = ""
    document.getElementById('area-type').value = ""
    document.getElementById('area-type').readOnly=false
    document.getElementById('area-cod').readOnly=false
}

// função que lista as opções de area para selecionar
function list_options_area(){
    var list_id = 'area-type-list'
    var os = document.getElementById('pro-os').value
     $.ajax({
              type: "GET",
              url: "list_options_area/" + os,
              dataType: 'json',
              success: function (data) {
                  var options='';
                  let all_cdg = data['ids']
                  for (i in all_cdg) {
                      options += `<option value=${all_cdg[i]}>${all_cdg[i]}</option>`
                  }
                  $(`#${list_id}`).html(options);
              }
     });
}

// Classe para manipular os formularios
class ManipulationFormsArea{
    constructor() {
        this.cdg_area = this.catch_cdg_area()
    }

    catch_cdg_area(){
        return document.getElementById('area-type').value
    }
    //Método que pega os campos de acordo com o codigo da area e insere nos formularios
    take_front_end(){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "manipulation_forms_area/",
              dataType: 'json',
              data : {'cdg': this.cdg_area},
              success: function (data){
                  if(data['erro']){
                      return alert(data['erro'])
                  }
                  else{
                      document.getElementById('area-desc').value=data['desc']
                      document.getElementById('area-cod').value=data['cdg']
                  }
              }
          });
    }
    // Método atualiza os campos alterados
    update_datas(){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        const cdg = document.getElementById('area-cod').value
        const desc = document.getElementById('area-desc').value
        $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "update_area/",
              dataType: 'json',
              data: { 'codigo': cdg,
                      'desc': desc,
                      'cdg_search': this.cdg_area},
              success: function (data){
                  if (data['erro_desc']){
                      document.getElementById('area-desc').value = ""
                      return alert(data['erro_desc'])
                  }
                  if(data['erro']){
                      clean_forms_area()
                      return alert(data['erro'])
                  }
                  if(data['cdg']){
                      alert('Dados atualizados com sucesso!');
                      clean_forms_area()
                  }
              }

          });
    }
    // Método deleta o registro de acordo com o numero do codigo
    drop_area(){
        const search = document.getElementById('area-type').value
        if (search == ""){
            return alert("Selecione a Area para poder excluir")
        }
        $.ajax({
              type: "GET",
              url: "drop_area/",
              dataType: 'json',
              data: {'cdg': search},
              success: function (data){
                  if (data['erro']){
                      alert("Não podemos excluir uma Area com uma Sub Area cadastrada")
                      clean_forms()
                  }
                  else {
                      console.log(data)
                      alert("Area excluida com sucesso!")
                      clean_forms_area()
                  }
              }
          });
    }

}

// Função executa o método take_front_end
function exec_manipulation_forms(){
    var obj = new ManipulationFormsArea()
    obj.take_front_end()
}

// Função executa o método update_datas
function exec_update(){
    var obj = new ManipulationFormsArea()
    obj.update_datas()
}

// Função que verifica se vai executar o cadastro ou a atualização dos dados
function verify_update(){
    if (document.getElementById('area-type').value == ""){
            return register_area()
        }
    else {
            return exec_update()
        }
}

// Função que executa o método drop_area
function exec_drop_area(){
    var obj = new ManipulationFormsArea()
    obj.drop_area()
}

                                // FIM CADASTRO DE AREA


                                // INICIO CADASTRO DA SUB AREA

// Função que registra a Sub Area no Banco
function register_sub_area(){
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    const cdg = document.getElementById('sub-area-cod').value
    const desc = document.getElementById('sub-area-desc').value
    const area = document.getElementById('area-type').value

    for(i in cdg){
        if(cdg[i] == " "){
            document.getElementById('sub-area-cod').value = ""
            return alert("Um código não pode conter espaço!")
        }
    }
    if (area === "") {
        return alert("Por favor selecione uma área para cadastrar uma nova Sub Área!")
    }

    if (cdg.length > 10){
        return alert("Só é permitido cadastrar um codigo de no maximo 10 caracteres!")
    }

    if (cdg == "" || desc == "" ){
        return alert("Por favor preencha os campos para poder cadastrar!")
    }
    $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "register_sub_area/",
              dataType: 'json',
              data: { 'codigo': cdg,
                      'desc': desc,
                      'area': area },
              success: function (data){
                  if (data['erro_desc']){
                      document.getElementById('sub-area-desc').value = ""
                      return alert(data['erro_desc'])
                  }
                  if(data['erro']){
                      clean_forms_sub_area()
                      return alert(data['erro'])
                  }
                  if(data['cdg']) {
                      alert('Dados cadastrados com sucesso!');
                      clean_forms_sub_area()
                  }
              }

          });

}

// Função que lista as Sub Areas quando clica no formulario
function list_options_sub_area(){
    var list_id = 'sub-area-type-list'
    var area = document.getElementById('area-type').value
     $.ajax({
              type: "GET",
              url: "list_options_sub_area/" + area,
              dataType: 'json',
              success: function (data) {
                  var options='';
                  let all_cdg = data['ids']
                  for (i in all_cdg) {
                      options += `<option value=${all_cdg[i]}>${all_cdg[i]}</option>`
                  }
                  $(`#${list_id}`).html(options);
              }
     });
}

function verify_area_selected(){
    if (document.getElementById('area-type').value == ""){
        return alert("Selecione uma área para acessar as sub área!!")
    }
    else{
        $('#subarea').modal('show')
    }
}

// Classe para manipular os formularios da Sub Area
class ManipulationFormsSubArea{
    constructor() {
        this.cdg_sub_area = this.catch_cdg_sub_area()
    }

    catch_cdg_sub_area(){
        return document.getElementById('sub-area-type').value
    }
    //Método que pega os campos de acordo com o codigo da Sub Area e insere nos formularios
    take_front_end(){
        var csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "manipulation_forms_sub_area/",
              dataType: 'json',
              data : {'cdg': this.cdg_sub_area},
              success: function (data){
                  if(data['erro']){
                      return alert(data['erro'])
                  }
                  else{
                      document.getElementById('sub-area-desc').value=data['desc']
                      document.getElementById('sub-area-cod').value=data['cdg']
                  }
              }
          });
    }

    // Método atualiza os campos alterados
    update_datas(){
        var csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        var cdg = document.getElementById('sub-area-type').value
        var desc = document.getElementById('sub-area-desc').value
        $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "update_sub_area/",
              dataType: 'json',
              data: { 'codigo': cdg,
                      'desc': desc,
                      'cdg_search': this.cdg_sub_area
              },
              success: function (data){
                  if (data['erro_desc']){
                      document.getElementById('sub-area-desc').value
                      return alert(data['erro_desc'])
                  }
                  if(data['erro']){
                      clean_forms_sub_area()
                      return alert(data['erro'])
                  }
                  if(data['cdg']) {
                      alert('Dados atualizados com sucesso!');
                      clean_forms_sub_area()
                  }
              }

          });
    }
    // Método deleta o registro de acordo com o numero do codigo
    drop_sub_area(){
        var search = document.getElementById('sub-area-type').value
        if (search == ""){
            return alert("Selecione a Sub Area para poder excluir")
        }
        $.ajax({
              type: "GET",
              url: "drop_sub_area/",
              dataType: 'json',
              data: {'cdg': search},
              success: function (data){
                  if (data['cdg']){
                      alert("Sub Area excluida com sucesso!")
                      clean_forms_sub_area()
                  }
                  else{
                      alert(data['erro'])
                  }

              }

          });
    }

}
// Função que executa o método take_front_end
function exec_manipulation_forms_sub_area(){
    var obj = new ManipulationFormsSubArea()
    obj.take_front_end()
}

// Função que limpar os formularios de Sub Area
function clean_forms_sub_area(){
    document.getElementById('sub-area-cod').value = ""
    document.getElementById('sub-area-cod').readOnly=false
    document.getElementById('sub-area-desc').value = ""
    document.getElementById('sub-area-type').value = ""
    document.getElementById('sub-area-type').readOnly=false
}

// Função que executa o metodo update_datas
function exec_update_sub_area(){
    var obj = new ManipulationFormsSubArea()
    obj.update_datas()
}

// Função que verifica se atualiza ou cadastra a sub area
function verify_update_sub_area(){
    if (document.getElementById('sub-area-type').value == ""){
        return register_sub_area()
    }
    else {
        return exec_update_sub_area()
    }
}

// Função executa o método drop_sub_area
function exec_drop_sub_area(){
    var obj = new ManipulationFormsSubArea()
    obj.drop_sub_area()
}

                                // FIM CADASTRAMENTO DE SUB AREA

// Função que exibe os dados da OS na tela inicial do A1 Pro
function print_datas_index(){
    const num_os = $(`#pro-os`).val()
    if (num_os != 'none'){
        $.ajax({
              type: "GET",
              url: "print_os_index/",
              dataType: 'json',
              data: {'num_os': num_os},
              success: function (data){
                  if(data['erro']){
                      return alert(data['erro'])
                  }
                  else{
                      document.getElementById('pro-os-project').value = data['project']
                      document.getElementById('pro-os-project-num').value = data['num_proj']
                      document.getElementById('pro-os-unid-fabril').value = data['unid']
                      document.getElementById('pro-os-client').value = data['client']
                  }
              }

          });
    }
    else{
          document.getElementById('pro-os-project').value = ""
          document.getElementById('pro-os-project-num').value = ""
          document.getElementById('pro-os-unid-fabril').value = ""
          document.getElementById('pro-os-client').value = ""
    }
}

// Função que limpa os dados da tela inicial do A1 Pro quando aperta backspace nos formularios
function clean_forms_index(){
    document.getElementById('pro-os-project').value = ""
    document.getElementById('pro-os-project-num').value = ""
    document.getElementById('pro-os-unid-fabril').value = ""
    document.getElementById('pro-os-client').value = ""
}


// Função que limpa todos os formularios da area ao clicar backspace
function clean_forms_search_area_backspace(){
    const search_area = document.getElementById('area-type')
    search_area.addEventListener('keydown', function(event) {
        const key = event.key; // const {key} = event; ES6+
        if (key === "Backspace") {
            document.getElementById('area-cod').value = ""
            document.getElementById('area-type').value = ""
            document.getElementById('area-desc').value = ""
        }
    });
}

// Função que limpa todos os formulario da sub area ao clicar backspace
function clean_forms_search_sub_area_backspace(){
    const search_sub_area = document.getElementById('sub-area-type')
    search_sub_area.addEventListener('keydown', function(event) {
        const key = event.key; // const {key} = event; ES6+
        if (key === "Backspace") {
            document.getElementById('sub-area-cod').value = ""
            document.getElementById('sub-area-type').value = ""
            document.getElementById('sub-area-desc').value = ""
        }
    });
}

function verify_os_scr_index(){
    if ($(`#pro-os`).val() == 'none'){
        return alert("Selecione uma OS para cadastrar uma nova Área")
    }
    else{
        $('#area').modal({backdrop: 'static', keyboard: false})
        $('#area').modal('show')
    }
}


function manipuling_modal_a1pro(header, content){
    // Funçãozada pra exibir o modal e colocar o conteudo e o header nele
    $('#header-modal_warning-a1pro').html(header)
    $('#content-modal_warning-a1pro').html(content)
    $('#modal-warning-a1pro').modal('show')
}
