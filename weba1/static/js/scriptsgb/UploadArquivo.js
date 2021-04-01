/* document.getElementById('get_file').onclick = function() {
    document.getElementById('my_file').click();
};

$('input[type=file]').change(function (e) {
    alert($(this).val());
    $('#customfileupload').html($(this).val());
}); */




const uploadForm = document.getElementById("upload-form")

const input = document.getElementById("id_image")

const alertBox = document.getElementById("alert-box")

const imageBox = document.getElementById("image-box")

const progressBox = document.getElementById("progress-box")

const cancelBox = document.getElementById("cancel-box")

const cancelBtn = document.getElementById("cancel-btn")

const csrf = document.getElementsByName("csrfmiddlewaretoken")

//console.log(csrf)

$('#id_image').attr('accept', ".mdb");
input.classList.add("subscribe"); //btn btn-warning  rounded-pill shadow-sm");
input.classList.add("btn");
input.classList.add("btn-warning");
input.classList.add("rounded-pill");
input.classList.add("shadow-sm");
input.classList.add("btn-file");


  /*  $("#upload-form").submit(function(event) {
        OS_field = document.getElementById("id_os").value
        Sistema_field = document.getElementById("id_sistema").value
        Revisao_field = document.getElementById("id_revisao").value
        qtd = 0;
       // alert("OS: " + OS_field + " Sistema: " + Sistema_field + " Rev: " + Revisao_field)
         var request = new XMLHttpRequest();
            request.open('GET', 'CheckExistenciaSistema/?os='+OS_field+'&sistema='+Sistema_field+"&revisao="+Revisao_field, true);
            request.onload = function () {
                var data = JSON.parse(this.response)
                qtd = data.length;
            };

            request.send();

           if(data.length > 0)
                    {
                            if(confirm('O sistema indicado já existe no banco de dados, deseja substituir? ' + qtd)){
                                //apagarBD
                                return false
                            }
                            else
                            {
                                return false
                            }
                    }
                    else
                    return false;

       // alert(OS_field + " - " + Sistema_field + " - " + Revisao_field)

    });*/

    // vanilla JS version
resultElement = document.getElementById('progress-bar-message');



input.addEventListener('change', ()=> {
    progressBox.classList.remove('not-visible')
    cancelBox.classList.remove('not-visible')

    const file_data = input.files[0]
    const url = URL.createObjectURL(file_data)
    // console.log(file_data)

    const fd = new FormData()
    fd.append('csrfmiddlewaretoken', csrf[0].value)
    fd.append("image", file_data)

    $.ajax({
        type: 'POST',
        url: uploadForm.action,
        enctype: 'multipart/form-data',
        data: fd,
        beforeSend: function(){
           // console.log('before')
            alertBox.innerHTML = ""
            imageBox.innerHTML = ""
        },
        xhr: function (){
            const xhr = new window.XMLHttpRequest();
            xhr.upload.addEventListener('progress', e=>{
               // console.log(e)
               if(e.lengthComputable){
                   const percent = e.loaded / e.total * 100
                   //console.log(percent)
                   progressBox.innerHTML = `<div class="progress">
                    <div class="progress-bar" role="progressbar" style="width: ${percent}%" aria-valuenow="${percent}" aria-valuemin="0" aria-valuemax="100"></div>
                    </div>
                    <p>${percent.toFixed(1)}%<p>
                    `


               }
            })
            cancelBtn.addEventListener('click', () =>{
                xhr.abort()
                setTimeout(() => {
                    uploadForm.reset()
                    progressBox.innerHTML = ""
                    progressBox.innerHTML=""
                    alertBox.innerHTML = ""
                    cancelBox.classList.add('not-visible')

                }, 2000);  
            })
            return xhr
        },

        success: function(response){
           // console.log(response)
           // imageBox.innerHTML = `<img src="${url}" width="300px">`
            alertBox.innerHTML = `<div class="alert alert-success" role="alert">
                                        Arquivo carregado com sucesso
                                    </div>`
            cancelBox.classList.add('not-visible')
          //  var name = input.files[0].name
          //  alert(name)
                //completo

        },
        error: function(error){
            console.log(error)
            alertBox.innerHTML = `<div class="alert alert-danger" role="alert">
           Algo de errado aconteceu
        </div>`
        },
        cache: false,
        contentType: false,
        processData: false
    })
})