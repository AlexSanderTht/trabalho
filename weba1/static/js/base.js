

function clicked(name){
    $(`#${name}`).click();
}

function selectedFile(e, label) {
    var theFile = e.target.files;
    console.log(theFile[0].name);
    if (label === 'file-mat') {

        if (theFile[0].name.includes('.xlsx')) {
            console.log(theFile[0].name.includes('.xlsx'));
            $(`#text-${label}`).text(label + ": " + theFile[0].name);
        } else {
            $(`#text-${label}`).text("O tipo do arquivo deve ser .xslx!");
        }
    } else {
        $(`#text-` + label).text(label + ": " + theFile[0].name);
    }
}

function bar_trigger() {
    document.getElementById('agua-modal-task').style.display='none';
    let formData = new FormData($("#form")[0]);
    $.ajax({
        type: "POST",
        url: "",
        dataType: 'json',
        data: formData,
        contentType : false,
        processData : false
    }).done(function( data ) {
        var progressUrl = `/celery-progress/${data["task_id"]}/`;
        function customResult(resultElement, result) {
        document.getElementById('auto-download').submit();
        $( resultElement ).append(
        $('<p>').text('Sum of all seconds is ' + result)
        );
        }

        function customError(progressBarElement, progressBarMessageElement, excMessage) {
            progressBarElement.style.backgroundColor = '#dc4f63';
            progressBarMessageElement.innerHTML = "Entre em contato com o SEA e informe o número da tarefa: "
                + progressUrl;
        }

        CeleryProgressBar.initProgressBar(progressUrl, {
            onResult: customResult,
            onError: customError,
        })
    });
}

function selectedFolder(e, text_id) {
var theFiles = e.target.files;
var files = '';
for (var i=0; i < theFiles.length; i++)
    {
        if (i > 3)
        {
            files += 'e mais '+(theFiles.length-4).toString()+' arquivos';
            break;
        }
        else if (i == theFiles.length-1)
        {
            files += theFiles[i].name;
        }

        else
        {
            files += theFiles[i].name+', ';
        }
    }
if (1) {
    $(`#${text_id}`).text("selecionados: " + files);
} else {
    $(`#${text_id}`).innerHTML = "Selecione os arquivos.";
}
}

/*===== LINK ACTIVE  =====*/ 
const linkColor = document.querySelectorAll('.nav__link')
function colorLink(){
linkColor.forEach(l=> l.classList.remove('active_'))
this.classList.add('active_')
}
linkColor.forEach(l=> l.addEventListener('click', colorLink))
 

/*===== COLLAPSE MENU  =====*/ 
const linkCollapse = document.getElementsByClassName('collapse__link')
var i

for(i=0;i<linkCollapse.length;i++){
linkCollapse[i].addEventListener('click', function(){
    const collapseMenu = this.nextElementSibling
    collapseMenu.classList.toggle('showCollapse')

    const rotate = collapseMenu.previousElementSibling
    rotate.classList.toggle('rotate')
})
}