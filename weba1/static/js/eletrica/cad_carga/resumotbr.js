 // --------------------- Função limpa e preenche campo Dropzone ao clicar no botao ---------------------//
function PreencherCampo() {
    document.getElementById("drop-area").innerHTML="";

    let arq_container = document.getElementById("drop-area");
    let drop = `
           <div >
             <div class="card_dropzone h-100 p-5 d-flex align-items-center justify-content-center" id="drop-area">
                <label  class="label-upload">
                    <input class="hidden" type="file" id="file_resumo" onchange="DropArquivo()">
                    <i class="fas fa-cloud-upload-alt"></i>
                    <div class="texto">Clique ou arraste o arquivo</div>
                </label>
             </div>
            <div class="lista-uploads"></div>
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
                                <i class="fa-solid fa-x"> x</i>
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
