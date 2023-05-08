var FilesTemplate = new FormData()

    function DropArquivoTemplateGT(arquivo){
        let drop_container = document.getElementById('cardzone_files_template');
        let file = document.getElementById('arquivo_dwg_templates');
        let template_selected = document.getElementById('template_exists_selected').value
        let form;
        let name_file;
        let drop = '';

        // Caso não seja dropado o arquivo é recebido via id
        if (arquivo !== null) {
            form = arquivo.files[0];
        } else {
            form = file.files[0];
        }


        if(template_selected === ''){
            name_file = form.name.split('.').slice(0, -1).join('.')
            let extension = form.name.split('.').slice(-1)[0]
            ClearDropZoneTemplate()
            FilesTemplate.append('FileTemplate', form)
            if(extension === 'dwg'){
                drop = `<div class="container-fluid bg-primary radius_10 animate__animated animate__zoomInDown">
                        <br>
                        <div class="col-12 input-group rounded-pill border input-group-sm bg-white shadow px-1 d-flex align-items-center" title="">
                            <div class="input-group-prepend my-auto px-1">
                                <img class="" src="{% static 'DWG.png' %}" alt="Image DWG" style="height:20px">
                            </div>
                            <span type="text" title="" class="col border-0 input-group-text bg-white text-truncate" id="templates_nome_tipico">${name_file}</span>
                            <div class="input-group-append">
                                <button class="btn btn-outline-danger rounded-pill px-2 my-1 border-0" type="button" onclick="DeleteFileTemplate(this)">
                                    <i class="fas fa-times-circle fa-lg"></i>
                                </button>
                            </div>
                        </div>
                        <div class="row mt-1 d-flex align-items-center">
                            <div class="col-1">
                                <label>Tipico:</label>
                            </div>
                            <div class="col-4">
                                <input class="form-control form-control-sm" type="text" id="templates_new_name_tipico">
                            </div>

                            <div class="col-1">
                                <button type="button" class="btn btn-secondary" onclick="AddNameInTipicoTemplates()">OK</button>
                            </div>

                            <div class="col-2">
                                <label>Items:</label>
                            </div>

                            <div class="col-3">
                                <input class="form-control form-control-sm" type="number" id="templates_number_new_item">
                            </div>

                            <div class="col-1">
                                <button type="button" class="btn btn-secondary" onclick="CreateNovoItemTemplate()">+</button>
                            </div>
                        </div>

                        <div class="col-12 row mt-1 d-flex justify-content-center" id="templates_content_cards">

                        </div>
                    </div>`
                drop_container.innerHTML += drop;
            }
            else{
                return swal({
                            title: "Atenção!",
                            text: 'Só é aceito arquivos DWG!!',
                            icon: "warning",
                            button: "Fechar",
                })
            }
        }


    }

    async function FillFileTemplateExistsInDropzone(id_template){
        let datas_template = await GetDatasTemplateExistsGt(id_template)
        let items = datas_template['items']
        document.getElementById('template_exists_selected').value = id_template
        ClearDropZoneTemplate()
        let element_file_html = `<div class="container-fluid bg-primary radius_10 animate__animated animate__zoomInDown">
                <br>
                <div class="col-12 input-group rounded-pill border input-group-sm bg-white shadow px-1 d-flex align-items-center" title="">
                    <div class="input-group-prepend my-auto px-1">
                        <img class="" src="{% static 'DWG.png' %}" alt="Image XLSX" style="height:20px">
                    </div>
                    <span type="text" title="" class="col border-0 input-group-text bg-white text-truncate" id="templates_nome_tipico">${datas_template['nome']}</span>
                    <div class="input-group-append">
                        <button class="btn btn-outline-danger rounded-pill px-2 my-1 border-0" type="button" onclick="DeleteFileTemplate(this)">
                            <i class="fas fa-times-circle fa-lg"></i>
                        </button>
                    </div>
                </div>
                <div class="row mt-1 d-flex align-items-center">
                    <div class="col-1">
                        <label>Tipico:</label>
                    </div>
                    <div class="col-4">
                        <input class="form-control form-control-sm" type="text" id="templates_new_name_tipico">
                    </div>

                    <div class="col-1">
                        <button type="button" class="btn btn-secondary" onclick="AddNameInTipicoTemplates()">OK</button>
                    </div>

                    <div class="col-2">
                        <label>Items:</label>
                    </div>

                    <div class="col-3">
                        <input class="form-control form-control-sm" type="number" id="templates_number_new_item">
                    </div>

                    <div class="col-1">
                        <button type="button" class="btn btn-secondary" onclick="CreateNovoItemTemplate()">+</button>
                    </div>
                </div>

                <div class="col-12 row mt-1 d-flex justify-content-center" id="templates_content_cards">

                </div>
            </div>`
        document.getElementById('cardzone_files_template').innerHTML += element_file_html
        for (let i = 0; i <items.length;i++){
            document.getElementById('templates_content_cards').innerHTML += await CreateItemsHtmlInTemplateFileExists(items[i])
        }
    }



    jQuery(document).ready(function($) {
        $('#cardzone_files_template').on('dragover', function(event_2) {
          event_2.preventDefault();
          event_2.stopPropagation();
          $(this).addClass('upload-hover');
        })


        $('#cardzone_files_template').on('dragleave', function(event) {
          event.preventDefault();
          event.stopPropagation();
          $(this).removeClass('upload-hover');
        })

        $('#cardzone_files_template').on('drop', function(event) {
          event.preventDefault();
          event.stopPropagation();
          $(this).removeClass('upload-hover');
          let file_dwg = event.originalEvent.dataTransfer;
          // A função abaixo altera o conteudo do campo dropdown
          DropArquivoTemplateGT(file_dwg)
        })
    })

   //--------------------- Filtro de pesquisa ------------------//

    function FilterTipicosTempl(){
        let input = document.getElementById('SerchTemp').value
        input = input.toLowerCase();
        let filt_Templet = document.getElementsByClassName('name_filter_templ');

        for (i = 0; i < filt_Templet.length; i++) {
            if(!filt_Templet[i].title.toLowerCase().includes(input)){
            filt_Templet[i].style.display = "none";
            }else{
                filt_Templet[i].style.display= ""
            }
        }
    }
    //-----------Limpar input pesquisa ------------//
    window.onload = function (){
       document.getElementById('SerchTemp').value = '';
    }