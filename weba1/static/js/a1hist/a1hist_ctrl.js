
function AvancaStatusa1Hist(Status, Idhist, tipo_usuario){
    const csrf = document.getElementsByName("csrfmiddlewaretoken")
    console.log(csrf)
    $.ajax({
                url: "/app/a1hist/aprovacao_histograma/", // Caminho do Ajax
                type: "POST", // http method
                headers:{'X-CSRFToken':csrf[0].value},
                dataType: "json",
                data: {'Status': Status, 'IdHist': Idhist, 'TipoUsuario': tipo_usuario}, // Envia dados pela solicitação do POST
                success: function (data) {
                    alert("Atualizado!");
                    document.location.reload(true);
                },
                failure: function () {
                    alert('Algo deu errado! verifique e tente novamente.')
                }
    });

}

