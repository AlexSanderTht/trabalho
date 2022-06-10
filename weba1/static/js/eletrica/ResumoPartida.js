function GetDataForm(){
    const num_os = $('#pro-os').val();
    set_cookies('OS', num_os, 1)
    const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
    $.ajax({
          url: "/app/eletrica/a1pro/ResumoPartidaDireta/", // Caminho do Ajax
          type: "GET", // http method
          headers:{'X-CSRFToken':csrftoken},
          dataType: "json",
          processData: false,
          contentType: false,
          success: function (data) {
              PreencheOptions(data)
          },
          failure: function () {
              alert('Algo deu errado ao cadastrar arquivo! verifique e tente novamente.')
          }
    });
}

// --------------------- Função para exibir o Modal Resumo Partida Direta ---------------------//
function PreencheOptions(data){
    let array_tipo = data['EquipEletric']
    let array_tensao = data['EquipTensao']
    let campo_tipo = document.getElementById("tipo_equipamento")
    let campo_tensao = document.getElementById("tensao")
    let item_tipo = ''
    let item_tensao = ''

    for(let i=0; i<array_tipo.length;i++){
        item_tipo = array_tipo[i]
        if (item_tipo !== null){
            let option_tipo = `<option>${item_tipo}</option>`
            campo_tipo.innerHTML += option_tipo
        }
    }
    for(let i=0; i<array_tensao.length;i++){
        item_tensao = array_tensao[i]
        if (item_tensao !== null) {
            let option_tipo = `<option>${item_tensao}</option>`
            campo_tensao.innerHTML += option_tipo
        }
    }
}

// --------------------- Função para exibir o Modal Resumo Partida Direta ---------------------//
function printResumoPartida(){
    const num_os = $('#pro-os').val();
    if (num_os === 'none'  || num_os === ''){
        alert("Por Favor selecione uma OS!!")
    } else {
        // let file = document.getElementById('InputFileResumo').files[0].name;
        $('#resumo_partida').modal('show');
        $(".custom-file-input").on("change", function() {
          let fileName = $(this).val().split("\\").pop();
          $(this).siblings(".custom-file-label").addClass("selected").html(fileName);
        });
    }
}

// --------------------- Função para enviar arquivo selecionado ---------------------//
function CadastraArquivoResumoPartida(){
    const num_os = $('#pro-os').val();
    let form_data = new FormData();
    let file = document.getElementById('InputFileResumo');
    let file_data = file.files[0]
    form_data.append('ArquivoPartida', file_data)

    if (file.value === "") {
        alert('Selecione o arquivo para efetuar o cadastro!')
    } else {
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        set_cookies('OS', num_os, 1)
        $.ajax({
              url: "/app/eletrica/a1pro/ResumoPartidaDireta/", // Caminho do Ajax
              type: "POST", // http method
              headers:{'X-CSRFToken':csrftoken},
              dataType: "json",
              data: form_data, // Envia dados pela solicitação do POST
              processData: false,
              contentType: false,
              success: function (data) {
                  console.log(data['Return'])
              },
              failure: function () {
                  alert('Algo deu errado ao cadastrar arquivo! verifique e tente novamente.')
              }
        });
    }
}

// --------------------- Função limpa e preenche campo Dropzone ao clicar no botao ---------------------//
function PreencherCampo() {
    document.getElementById("drop-area").innerHTML="";

    let arq_container = document.getElementById("drop-area");
    let drop = `
            <div class="text-center w-100">
                 <!------------------ Inicio Message ------------------>
                 <span class="font-italic">Arraste e solte o arquivo (*.xlsx) ou</span><br>
                 <span class="font-italic">click para fazer o upload.</span><br>
                 <!------------------ Fim Message ------------------>
                 <label class="mt-2 btn btn-success">
                     <input class="hidden" type="file" id="file_resumo" onchange="DropArquivo()" accept=".xlsx"/>
                     <i class="fa-solid fa-arrow-up-from-bracket"></i> Import
                 </label>
            </div>`
    arq_container.innerHTML += drop;
}

// --------------------- Função adiciona campo visual no dropzone ---------------------//
function DropArquivo() {
    let arq_container = document.getElementById("drop-area");
    let arq_file = document.getElementById("file_resumo");
    arq_container.innerHTML = "";
    let form = new FormData();
    let name_file = arq_file.files[0].name;
    form.append('File', arq_file.files[0])

    let drop = `
                <div class="text-center">
                    <p class="font-italic text-center mb-0">Arquivo selecionado</p>
                    <div class="my-2 input-group input-group-sm">
                        <span type="text" class="col form-control bg-white input-group-text">${name_file}</span>
                        <div class="input-group-append">
                            <button class="btn btn-outline-danger" type="button" onclick="PreencherCampo()">
                                <i class="fa-solid fa-x"></i>
                            </button>
                        </div>
                    </div>
                </div>`

    arq_container.innerHTML += drop;
}

jQuery(document).ready(function($) {

    // Ao arrastar o cursor com arquivo sobre o campo dropzone as bordas aumentam
    $('.card_dropzone').on('dragover', function(event) {
      event.preventDefault();
      event.stopPropagation();
      $(this).addClass('upload-hover');
    })

    // Ao retirar o cursor com arquivo sobre o campo dropzone as bordas diminuem
    $('.card_dropzone').on('dragleave', function(event) {
      event.preventDefault();
      event.stopPropagation();
      $(this).removeClass('upload-hover');
    })

    // Ao soltar o arquivo sobre o campo
    $('.card_dropzone').on('drop', function(event) {
      event.preventDefault();
      event.stopPropagation();
      $(this).removeClass('upload-hover');
      let form_data = new FormData();
      let file = event.originalEvent.dataTransfer.files;
      let name_file = file[0].name
      form_data.append('File', file[0])

      // Limpa campo drop-area
      document.getElementById("drop-area").innerHTML="";

      let arq_container = document.getElementById("drop-area");
      let drop = `
                <div class="text-center">
                    <p class="font-italic text-center mb-0">Arquivo selecionado</p>
                    <div class="my-2 input-group input-group-sm">
                        <span type="text" class="col form-control bg-white input-group-text">${name_file}</span>
                        <div class="input-group-append">
                            <button class="btn btn-outline-danger" type="button" onclick="PreencherCampo()">
                                <i class="fa-solid fa-x"></i>
                            </button>
                        </div>
                    </div>
                </div>`

        arq_container.innerHTML += drop;
    })
});

