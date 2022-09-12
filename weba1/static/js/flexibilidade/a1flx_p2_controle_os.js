var Person = []
var OSStatus = []
var ActiveOS = []
var TodasOS = []
var PersonTodas = [];
window.onload = async function () {
    $("#style_switcher").hide()
    Person = await GetPersons();
    OSStatus = await GetOSStatus();
    PersonTodas = await GetPersonsTodas();
    await RecarregarPagina();
};


window.onbeforeunload = function (e) { $("#style_switcher").show()};
async function RecarregarPagina()
{   
    $("#loader").show()
    $("#OsAtivas").hide()

    $("#SelectOS").empty();
    TodasOS = await GetTodasOS();
    ActiveOS = await GetActiveOS();
    // console.log(ActiveOS);
    CriarTabelaActiveOS();
    PreencherSelectOS();

    $("#loader").hide()
    $("#OsAtivas").show()
}
function PesquisarSeActiveOSExiste(OS)
{
    var Achou = false;
    for (var j = 0; j < ActiveOS.length; j++)
    {
        if (ActiveOS[j].tb_faso_os == OS.tb_so_id)
        {
            Achou = true;
            break;
        }
    }
    return Achou;
}
function PreencherSelectOS()
{
    for (var i = 0; i < TodasOS.length; i++)
    {
        if (TodasOS[i].tb_so_type == "OS" && PesquisarSeActiveOSExiste(TodasOS[i])==false)
        {
            var o = new Option(TodasOS[i].tb_so_type + TodasOS[i].tb_so_num, TodasOS[i].tb_so_id);
            $(o).html(TodasOS[i].tb_so_type + TodasOS[i].tb_so_num);
            o.title = TodasOS[i].tb_so_type + TodasOS[i].tb_so_num;
            $("#SelectOS").append(o);
        }
    }
}
function AdicionarOS()
{
    $("#loaderAdicionarOS").show();
    var OSAdicionar = $("#SelectOS option:selected").val()
    const csrf = document.getElementsByName("csrfmiddlewaretoken")

    $.ajax({
        url: "/app/flexibilidade/ControleOS/", // the endpoint
        type: "POST", // http method
        dataType: "json",
        data: { "Operacao": "CadastrarOS", "IDOS": OSAdicionar,  'csrfmiddlewaretoken': csrf[0].value }, // data sent with the post request
        // handle a successful response
        success: async function (json) {
            await RecarregarPagina();
            $("#loaderAdicionarOS").hide();
        },

        // handle a non-successful response
        error: function (xhr, errmsg, err) {

        }
    });
}
function RetornaUsuario(id)
{
    for (var i = 0; i < Person.length; i++)
    {
        if (Person[i].tb_per_id == id)
        {
            return Person[i];
        }
    }
}
function RetornaUsuarioTodas(id) {
    for (var i = 0; i < PersonTodas.length; i++) {
        if (PersonTodas[i].tb_per_id == id) {
            return PersonTodas[i];
        }
    }
}
async function AdicionarUsuario(elemento)
{
    $("#loaderAdicionarUser").show();
    var idActOS = elemento.dataset.idactive;
    var IDUser = $("#SelectUser").val();
    const csrf = document.getElementsByName("csrfmiddlewaretoken")

    $.ajax({
        url: "/app/flexibilidade/ControleOS/", // the endpoint
        type: "POST", // http method
        dataType: "json",
        data: { "Operacao": "CadastrarUsuario", "IDOSActive": idActOS, "IDUsuario": IDUser, 'csrfmiddlewaretoken': csrf[0].value }, // data sent with the post request
        // handle a successful response
        success: async function (json) {
            await RecarregarPagina();
            await CriarTabelaUsuariosEAtualizarSelect(idActOS)
            $("#loaderAdicionarUser").hide();
        },

        // handle a non-successful response
        error: function (xhr, errmsg, err) {

        }
    });
}
async function SalvarMetas(elemento)
{
    $("#ErrosMetas").html("");
    var idActOS = elemento.dataset.idactive;
    var HorasLinha = $("#metas_linhas").val();
    var IndicadorQualidade = $("#metas_qualidade").val();
    var FrequenciaMinima = $("#metas_frequencia").val();
    if (isNaN(HorasLinha) || isNaN(IndicadorQualidade) || isNaN(FrequenciaMinima) || HorasLinha == "" || IndicadorQualidade == "" || FrequenciaMinima == "") // isNaN("") retorna false
    {
        $("#ErrosMetas").html(`<div class="alert alert-danger" role="alert">Preencha os valores de metas corretamente antes de salvar!</div>`)
        return;
    }
    $("#loaderMetas").show();
    const csrf = document.getElementsByName("csrfmiddlewaretoken")

    $.ajax({
        url: "/app/flexibilidade/ControleOS/", // the endpoint
        type: "POST", // http method
        dataType: "json",
        data: { "Operacao": "SalvarMetas", "IDOSActive": idActOS, "HorasLinha": HorasLinha, "IndicadorQualidade": IndicadorQualidade, "FrequenciaMinima": FrequenciaMinima,  'csrfmiddlewaretoken': csrf[0].value }, // data sent with the post request
        // handle a successful response
        success: async function (json)
        {
            await RecarregarPagina();
            $("#loaderMetas").hide();
        },

        // handle a non-successful response
        error: function (xhr, errmsg, err)
        {

        }
    });
}
async function MostrarModalAlteraStatus(elemento)
{
    $("#ErrosMetas").html("");
    var id = elemento.dataset.idactive;
    document.getElementById("BotaoAdicionarUsuarioOS").dataset.idactive = id;
    document.getElementById("BotaoAlterarStatusOS").dataset.idactive = id;
    document.getElementById("BotaoSalvarMetas").dataset.idactive = id;
    var ActiveOSSelecionada;
    for (var i = 0; i < ActiveOS.length; i++)
    {
        if (ActiveOS[i].tb_faso_id == id)
        {
            ActiveOSSelecionada = ActiveOS[i];
            break;
        }
    }
    $("#metas_linhas").val(ActiveOSSelecionada.tb_faso_meta_horas_linha);
    $("#metas_qualidade").val(ActiveOSSelecionada.tb_faso_meta_qualidade);
    $("#metas_frequencia").val(ActiveOSSelecionada.tb_faso_meta_frequencia);
    $("#SelectStatus").empty();
    for (var i = 0; i < OSStatus.length; i++)
    {
        var o = new Option(OSStatus[i].tb_flex_so_st_id, OSStatus[i].tb_flex_so_st_id);
        $(o).html(OSStatus[i].tb_flex_so_st_stt);
        o.title = OSStatus[i].tb_flex_so_st_desc;
        $("#SelectStatus").append(o);
        if (OSStatus[i].tb_flex_so_st_id == ActiveOSSelecionada.tb_faso_id_stt_os)
        {
            $("#SelectStatus").val(OSStatus[i].tb_flex_so_st_id).change();
        }
    }
   
    
    $("#ModalAtualizarStatusActiveOS").modal('show')
    await CriarTabelaUsuariosEAtualizarSelect(id);


 
}
async function CriarTabelaUsuariosEAtualizarSelect(idActOS)
{
    $("#loaderCarregarUsuarios").show();
    var Usuarios = await GetUsuariosActiveOS(idActOS);
    //console.log(Usuarios);
    Usuarios.sort(function (a, b) {
        var User1 = RetornaUsuarioTodas(a.tb_flx_uos_user);
        var User2 = RetornaUsuarioTodas(b.tb_flx_uos_user);
        if (User1.tb_per_name < User2.tb_per_name) { return -1; }
        if (User1.tb_per_name > User2.tb_per_name) { return 1; }
        return 0;
    })
    $("#SelectUser").empty();
    for (var i = 0; i < Person.length; i++)
    {
        var achou = false;
        for (var j = 0; j < Usuarios.length; j++)
        {   
            if (Usuarios[j].tb_flx_uos_user == Person[i].tb_per_id)
            {
                achou = true;
                //Usuarios[j].tb_per_status = 1
                break;
            }
        }
        if (achou == false)
        {
            var o = new Option(Person[i].tb_per_name, Person[i].tb_per_id);
            $(o).html(Person[i].tb_per_name);
            o.title = Person[i].tb_per_name;
            $("#SelectUser").append(o); 
        }
    }

    var DivTabela = document.getElementById("TabelaUsuariosOS");
    DivTabela.innerHTML = "";
    var table = document.createElement('TABLE');
    var LarguraApagar = 100;
    table.id = "TabelaUsuariosOST";

    table.classList.add("TabelaFlex");
    table.setAttribute("style", "max-height: 130px;");
    let thead = document.createElement('thead');
    thead.classList.add("LarguraHead");
    thead.style.display = "table";
    thead.style.tableLayout = "fixed";
    let thr = document.createElement('tr');

    let thNome = document.createElement('th');
    thNome.appendChild(document.createTextNode("Nome"));
    thNome.classList.add("TabelaFiltrar");
    thr.appendChild(thNome);

    let thAdmin = document.createElement('th');
    thAdmin.appendChild(document.createTextNode("Admin"));
    thAdmin.style.width = LarguraApagar + "px"
    thr.appendChild(thAdmin);

    let thApagar = document.createElement('th');
    thApagar.appendChild(document.createTextNode("Apagar"));
    thApagar.style.width = LarguraApagar + "px"
    thr.appendChild(thApagar);

    thead.appendChild(thr);
    table.appendChild(thead);
    var tableBody = document.createElement('TBODY');
    tableBody.style.minHeight = "35px"
    tableBody.classList.add("tbodyTab");
    table.appendChild(tableBody);
    if (Usuarios.length == 0)
    {
        var tr = document.createElement('TR');

        tr.style.display = "table";
        tr.style.tableLayout = "fixed";

        tableBody.appendChild(tr);

        tr.onmouseover = function () {
            this.style.backgroundColor = "#FF9A0080";
        };

        tr.onmouseleave = function () {
            this.style.backgroundColor = 'white';
        };
        let thSemUsuarios = document.createElement('td');
        thSemUsuarios.appendChild(document.createTextNode("Nenhum Usuário Cadastrado"));
        thSemUsuarios.colSpan = 3
        tr.appendChild(thSemUsuarios)
    }
    for (var i = 0; i < Usuarios.length; i++)
    {
        var User = RetornaUsuarioTodas(Usuarios[i].tb_flx_uos_user)
        if (User)
        {
            var tr = document.createElement('TR');
            tr.style.display = "table";
            tr.style.tableLayout = "fixed";
            tableBody.appendChild(tr);

            tr.onmouseover = function () {
                this.style.backgroundColor = "#FF9A0080";
            };

            tr.onmouseleave = function () {
                this.style.backgroundColor = 'white';
            };

            var tdUser = document.createElement('TD');
            var TxtUser = User.tb_per_name;
            var DivUser = document.createElement("div");
            DivUser.innerHTML = TxtUser;
            if (User.tb_per_status == 0)
            {
                DivUser.style.textDecoration = "line-through";
            }
            DivUser.style.overflow = "hidden";
            DivUser.style.textOverflow = "Ellipsis";
            DivUser.style.maxHeight = "18px";
            DivUser.title = TxtUser;
            DivUser.style.whiteSpace = "nowrap";
            tdUser.appendChild(DivUser);
            tr.appendChild(tdUser);

            var tdAdminUser = document.createElement('TD');
            tdAdminUser.classList.add("mousechange")
            var DivAdminUser = document.createElement("div");

            var newCheckBox = document.createElement('input');
            newCheckBox.type = 'checkbox';
            newCheckBox.id = User.tb_per_id;
            newCheckBox.dataset.idactive = idActOS;
            newCheckBox.dataset.idusuario = User.tb_per_id;
            newCheckBox.dataset.iduos = Usuarios[i].tb_flx_uos_id
            if (Usuarios[i].tb_flx_uos_admin == 1)
            {
                newCheckBox.checked = true;
            }
            //newCheckBox.value = check_value[count] + '<br/>';
            DivAdminUser.appendChild(newCheckBox);

            //DivAdminUser.innerHTML = "X";
            DivAdminUser.style.overflow = "hidden";
            DivAdminUser.style.textOverflow = "Ellipsis";
            DivAdminUser.style.maxHeight = "18px";
            DivAdminUser.style.whiteSpace = "nowrap";
            DivAdminUser.title = "Definir usuário como administrador de OS na janela de controle";
            newCheckBox.onclick = function () { SetUsuarioAdmin(this); }
            tr.dataset.idactive = "IDCHECK" + idActOS;
            tr.dataset.idusuario = User.tb_per_id;
            tdAdminUser.appendChild(DivAdminUser);
            tdAdminUser.style.width = LarguraApagar + "px"
            tr.appendChild(tdAdminUser);

            var tdApagarUser = document.createElement('TD');
            tdApagarUser.classList.add("mousechange")
            var DivApagarUser = document.createElement("div");
            DivApagarUser.innerHTML = "X";
            DivApagarUser.style.overflow = "hidden";
            DivApagarUser.style.textOverflow = "Ellipsis";
            DivApagarUser.style.maxHeight = "18px";
            DivApagarUser.style.whiteSpace = "nowrap";
            DivApagarUser.title = "Excluir Usuário da Lista";
            tdApagarUser.dataset.idactive = idActOS;
            tdApagarUser.dataset.idusuario = User.tb_per_id;
            tdApagarUser.dataset.iduos = Usuarios[i].tb_flx_uos_id
            tdApagarUser.onclick = function () { MostrarModalConfirmarExcluirUsuario(this); }
            tdApagarUser.dataset.idactive = idActOS;
            tdApagarUser.dataset.idusuario = User.tb_per_id;
            tdApagarUser.appendChild(DivApagarUser);
            tdApagarUser.style.width = LarguraApagar + "px"
            tr.appendChild(tdApagarUser);    
        }  
    }
    DivTabela.appendChild(table);

    $('#TabelaUsuariosOST').excelTableFilter({ columnSelector: '.TabelaFiltrar',captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' } });
    $("#loaderCarregarUsuarios").hide();
}
function SetUsuarioAdmin(elemento) {
    var IDUSER = elemento.dataset.iduos;
    //console.log(IDUSER);
    //if (elemento.checked) {
    //    console.log("Adicionar admin");
    //}
    //else
    //{
    //    console.log("Remover admin");
    //}
    
    //console.log(elemento);


    const csrf = document.getElementsByName("csrfmiddlewaretoken")
    $.ajax({
        url: "/app/flexibilidade/ControleOS/", // the endpoint
        type: "POST", // http method
        dataType: "json",
        data: { "Operacao": "MudarAdmin", "Status": elemento.checked, "IDUsuario": IDUSER, 'csrfmiddlewaretoken': csrf[0].value }, // data sent with the post request
        // handle a successful response
        success: async function (json) {
            //await RecarregarPagina();
            //await CriarTabelaUsuariosEAtualizarSelect(idActOS)
            //$("#loaderExcluir").hide();
        },

        // handle a non-successful response
        error: function (xhr, errmsg, err) {

        }
    });
}
function MostrarModalConfirmarExcluirUsuario(elemento)
{
    idActOS = elemento.dataset.idactive
    idUser = elemento.dataset.idusuario
    document.getElementById("BotaoSimExcluirUsuario").dataset.idactive = idActOS;
    document.getElementById("BotaoSimExcluirUsuario").dataset.idusuario = idUser;
    $("#ModalAtualizarStatusActiveOS").modal("hide");
    $("#ModalConfirmarExcluirUsuario").modal("show");
}
function CancelarExclusao()
{
    $("#ModalConfirmarExcluirUsuario").modal("hide");
    $("#ModalAtualizarStatusActiveOS").modal("show");
}
function ExcluirUsuarioConfirmado(elemento)
{
    $("#ModalConfirmarExcluirUsuario").modal("hide");
    $("#ModalAtualizarStatusActiveOS").modal("show");
    idActOS = elemento.dataset.idactive
    idUser = elemento.dataset.idusuario
    $("#loaderExcluir").show();
    const csrf = document.getElementsByName("csrfmiddlewaretoken")
    $.ajax({
        url: "/app/flexibilidade/ControleOS/", // the endpoint
        type: "POST", // http method
        dataType: "json",
        data: { "Operacao": "ExcluirUsuario", "IDOSActive": idActOS, "IDUsuario": idUser, 'csrfmiddlewaretoken': csrf[0].value }, // data sent with the post request
        // handle a successful response
        success: async function (json) {
            await RecarregarPagina();
            await CriarTabelaUsuariosEAtualizarSelect(idActOS)
            $("#loaderExcluir").hide();
        },

        // handle a non-successful response
        error: function (xhr, errmsg, err) {

        }
    });
}
function AlterarStatus(elemento)
{
    $("#loaderAlteraStats").show();
    var id = elemento.dataset.idactive;
    var IDStatusNovo = $("#SelectStatus").val();
    const csrf = document.getElementsByName("csrfmiddlewaretoken")

    $.ajax({
        url: "/app/flexibilidade/ControleOS/", // the endpoint
        type: "POST", // http method
        dataType: "json",
        data: { "Operacao": "AlterarStatusOS", "IDOSActive": id, "IDStatusNovo": IDStatusNovo, 'csrfmiddlewaretoken': csrf[0].value }, // data sent with the post request
        // handle a successful response
        success: async function (json) {
            await RecarregarPagina();
            $("#loaderAlteraStats").hide();
        },

        // handle a non-successful response
        error: function (xhr, errmsg, err) {

        }
    });
}
function CriarTabelaActiveOS()
{
    var DivTabela = document.getElementById("TabelaActiveOS");
    DivTabela.innerHTML = "";
    var fieldTitles = ["OS", "Status", "Meta Horas/Linha", "Meta Qualidade", "Data Abertura", "Data Fechamento"];
    var table = document.createElement('TABLE');

    table.id = "TabelaActiveOST";

    table.classList.add("TabelaFlex");
    table.setAttribute("style", "max-height: 400px;");
    let thead = document.createElement('thead');
    thead.classList.add("LarguraHead");
    thead.style.display = "table";
    thead.style.tableLayout = "fixed";
    let thr = document.createElement('tr');

    fieldTitles.forEach((fieldTitle) => {
        let th = document.createElement('th');
        th.appendChild(document.createTextNode(fieldTitle));
        thr.appendChild(th);
    });

    thead.appendChild(thr);
    table.appendChild(thead);
    var tableBody = document.createElement('TBODY');
    tableBody.style.minHeight = "35px"
    tableBody.classList.add("tbodyTab");
    table.appendChild(tableBody);
    if (ActiveOS.length == 0)
    {
        var tr = document.createElement('TR');
       
        tr.style.display = "table";
        tr.style.tableLayout = "fixed";
       
        tableBody.appendChild(tr);

        tr.onmouseover = function () {
            this.style.backgroundColor = "#FF9A0080";
        };

        tr.onmouseleave = function () {
            this.style.backgroundColor = 'white';
        };
        let thTecnico = document.createElement('td');
        thTecnico.appendChild(document.createTextNode("Nenhuma Ordem de Serviço Controlada"));
        thTecnico.colSpan = fieldTitles.length;
        tr.appendChild(thTecnico)
    }
    for (var i = 0; i < ActiveOS.length; i++)
    {
        var tr = document.createElement('TR');
        tr.style.display = "table";
        tr.style.tableLayout = "fixed";
        tr.classList.add("mousechange")
        tr.ondblclick = async function () { await MostrarModalAlteraStatus(this); }
        tr.dataset.idactive = ActiveOS[i].tb_faso_id;
        tableBody.appendChild(tr);

        tr.onmouseover = function () {
            this.style.backgroundColor = "#FF9A0080";
        };

        tr.onmouseleave = function () {
            this.style.backgroundColor = 'white';
        };

        var OS = getOS(ActiveOS[i].tb_faso_os)
        var Status = getStatusOS(ActiveOS[i].tb_faso_id_stt_os)

        var tdOS = document.createElement('TD');
        var TxtOS = OS.tb_so_type+ OS.tb_so_num;
        var DivOS = document.createElement("div");
        DivOS.innerHTML = TxtOS;
        DivOS.style.overflow = "hidden";
        DivOS.style.textOverflow = "Ellipsis";
        DivOS.style.maxHeight = "18px";
        DivOS.title = TxtOS;
        DivOS.style.whiteSpace = "nowrap";
        tdOS.appendChild(DivOS);
        tdOS.dataset.valor = TxtOS;
        tr.appendChild(tdOS);

        var tdStatusOS = document.createElement('TD');
        var txtStatusOS = Status.tb_flex_so_st_stt;
        var DivStatusOS = document.createElement("div");
        DivStatusOS.innerHTML = txtStatusOS;
        DivStatusOS.style.overflow = "hidden";
        DivStatusOS.style.textOverflow = "Ellipsis";
        DivStatusOS.style.maxHeight = "18px";
        DivStatusOS.title = Status.tb_flex_so_st_desc;
        DivStatusOS.style.whiteSpace = "nowrap";
        tdStatusOS.appendChild(DivStatusOS);
        tdStatusOS.dataset.valor = txtStatusOS;
        tr.appendChild(tdStatusOS);

        var tdMetaHorasOS = document.createElement('TD');
        var txtMetaHorasOS = ActiveOS[i].tb_faso_meta_horas_linha;
        var DivMetaHorasOS = document.createElement("div");
        DivMetaHorasOS.innerHTML = txtMetaHorasOS;
        DivMetaHorasOS.style.overflow = "hidden";
        DivMetaHorasOS.style.textOverflow = "Ellipsis";
        DivMetaHorasOS.style.maxHeight = "18px";
        DivMetaHorasOS.title = ActiveOS[i].tb_faso_meta_horas_linha;
        DivMetaHorasOS.style.whiteSpace = "nowrap";
        tdMetaHorasOS.appendChild(DivMetaHorasOS);
        tdMetaHorasOS.dataset.valor = txtMetaHorasOS;
        tr.appendChild(tdMetaHorasOS);

        var tdMetaQualidadeOS = document.createElement('TD');
        var txtMetaQualidadeOS = ActiveOS[i].tb_faso_meta_qualidade;
        var DivMetaQualidadeOS = document.createElement("div");
        DivMetaQualidadeOS.innerHTML = txtMetaQualidadeOS;
        DivMetaQualidadeOS.style.overflow = "hidden";
        DivMetaQualidadeOS.style.textOverflow = "Ellipsis";
        DivMetaQualidadeOS.style.maxHeight = "18px";
        DivMetaQualidadeOS.title = ActiveOS[i].tb_faso_meta_qualidade;
        DivMetaQualidadeOS.style.whiteSpace = "nowrap";
        tdMetaQualidadeOS.appendChild(DivMetaQualidadeOS);
        tdMetaQualidadeOS.dataset.valor = txtMetaQualidadeOS;
        tr.appendChild(tdMetaQualidadeOS);

        var tdDtInicialOS = document.createElement('TD');
        var txtDtInicialOS = "";
        if (OS.tb_so_open_date)
        {
            var Data = new Date(OS.tb_so_open_date)
            txtDtInicialOS = Data.toLocaleDateString()
        }
        var DivDtInicialOS = document.createElement("div");
        DivDtInicialOS.innerHTML = txtDtInicialOS;
        DivDtInicialOS.style.overflow = "hidden";
        DivDtInicialOS.style.textOverflow = "Ellipsis";
        DivDtInicialOS.style.maxHeight = "18px";
        DivDtInicialOS.title = txtDtInicialOS;
        DivDtInicialOS.style.whiteSpace = "nowrap";
        tdDtInicialOS.appendChild(DivDtInicialOS);
        tdDtInicialOS.dataset.valor = txtDtInicialOS;
        tr.appendChild(tdDtInicialOS);

        var tdDtFinalOS = document.createElement('TD');
        var txtDtFinalOS = "";
        if (ActiveOS[i].tb_faso_dt_fim)
        {
            var Data = new Date(ActiveOS[i].tb_faso_dt_fim)
            txtDtFinalOS = Data.toLocaleDateString()
        }
        var DivDtFinalOS = document.createElement("div");
        DivDtFinalOS.innerHTML = txtDtFinalOS;
        DivDtFinalOS.style.overflow = "hidden";
        DivDtFinalOS.style.textOverflow = "Ellipsis";
        DivDtFinalOS.style.maxHeight = "18px";
        DivDtFinalOS.title = txtDtFinalOS;
        DivDtFinalOS.style.whiteSpace = "nowrap";
        tdDtFinalOS.appendChild(DivDtFinalOS);
        tdDtFinalOS.dataset.valor = txtDtFinalOS;
        tr.appendChild(tdDtFinalOS);

        
    }
    DivTabela.appendChild(table);

    $('#TabelaActiveOST').excelTableFilter({ captions: { a_to_z: 'A à Z', z_to_a: 'Z à A', search: 'Pesquisar', select_all: 'Selecionar Todos' } });

}
function getStatusOS(idStatus)
{
    for (var i = 0; i < OSStatus.length; i++)
    {
        if (OSStatus[i].tb_flex_so_st_id == idStatus)
        {
            return OSStatus[i]
        }
    }
}
function getOS(idOS)
{
    for (var i = 0; i < TodasOS.length; i++)
    {
        if (TodasOS[i].tb_so_id == idOS)
        {
            return TodasOS[i];
        }
    }
}
async function GetUsuariosActiveOS(actosId) {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/UsersActOS/",
        method: "GET",
        data: { "actos": actosId }
    });

    return request;

}
async function GetPersons() {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/RetornaPerson/",
        method: "GET",
        data: {}
    });

    return request;

}
async function GetPersonsTodas() {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/RetornaPersonTodas/",
        method: "GET",
        data: {}
    });

    return request;

}
async function GetTodasOS() {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/TodasOS/",
        method: "GET",
        data: {}
    });

    return request;

}
async function GetOSStatus() {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/SoStatusFlex/",
        method: "GET",
        data: {}
    });

    return request;

}
async function GetActiveOS() {

    let request;
    request = await $.ajax({
        url: "/app/flexibilidade/flxdash/ActiveOSFlex/",
        method: "GET",
        data: {}
    });

    return request;

}
$(function () {


    // This function gets cookie with a given name
    function getCookie(name) {
        var cookieValue = null;
        if (document.cookie && document.cookie != '')
        {
            var cookies = document.cookie.split(';');
            for (var i = 0; i < cookies.length; i++)
            {
                var cookie = jQuery.trim(cookies[i]);
                // Does this cookie string begin with the name we want?
                if (cookie.substring(0, name.length + 1) == (name + '='))
                {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    var csrftoken = getCookie('csrftoken');

    /*
    The functions below will create a header with csrftoken
    */

    function csrfSafeMethod(method) {
        // these HTTP methods do not require CSRF protection
        return (/^(GET|HEAD|OPTIONS|TRACE)$/.test(method));
    }
    function sameOrigin(url) {
        // test that a given url is a same-origin URL
        // url could be relative or scheme relative or absolute
        var host = document.location.host; // host + port
        var protocol = document.location.protocol;
        var sr_origin = '//' + host;
        var origin = protocol + sr_origin;
        // Allow absolute or scheme relative URLs to same origin
        return (url == origin || url.slice(0, origin.length + 1) == origin + '/') ||
            (url == sr_origin || url.slice(0, sr_origin.length + 1) == sr_origin + '/') ||
            // or any other URL that isn't scheme relative or absolute i.e relative.
            !(/^(\/\/|http:|https:).*/.test(url));
    }

    $.ajaxSetup({
        beforeSend: function (xhr, settings) {
            if (!csrfSafeMethod(settings.type) && sameOrigin(settings.url))
            {
                // Send the token to same-origin, relative URLs only.
                // Send the token only if the method warrants CSRF protection
                // Using the CSRFToken value acquired earlier
                xhr.setRequestHeader("X-CSRFToken", csrftoken);
            }
        }
    });

});
if (!String.prototype.endsWith)
    String.prototype.endsWith = function (searchStr, Position) {
        // This works much better than >= because
        // it compensates for NaN:
        if (!(Position < this.length))
            Position = this.length;
        else
            Position |= 0; // round position
        return this.substr(Position - searchStr.length,
            searchStr.length) === searchStr;
    };
