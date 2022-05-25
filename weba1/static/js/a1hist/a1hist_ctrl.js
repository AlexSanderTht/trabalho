
function AvancaStatusa1Hist(Status){
    const csrf = document.getElementsByName("csrfmiddlewaretoken")
    console.log(csrf)
    $.ajax({
                url: "/app/a1hist/aprovacao_histograma/", // Caminho do Ajax
                type: "POST", // http method
                headers:{'X-CSRFToken':csrf[0].value},
                dataType: "json",
                data: {'OsTable': Status}, // Envia dados pela solicitação do POST
                success: function (data) {
                    alert("Atualizado!")
                },
                failure: function () {
                    alert('Algo deu errado! verifique e tente novamente.')
                }
    });

}