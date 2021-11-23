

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
  const ulcollapse = document.getElementsByClassName('collapse__menu')
  const linkCollapse = document.getElementsByClassName('collapse__link')
 
  var i
  var x
  var y
  for(i=0;i<linkCollapse.length;i++){
    linkCollapse[i].addEventListener('click', function(){
      const collapseMenu = this.nextElementSibling
      collapseMenu.classList.toggle('showCollapse')
      for(y=0;y<ulcollapse.length;y++)
      {
                  if (ulcollapse[y] !== collapseMenu)
                  {
                    ulcollapse[y].classList.remove("showCollapse");
                  }
      }  
  /*===== efeito no icone  ===== */ 
      const rotate = collapseMenu.previousElementSibling
            for(x=0;x<linkCollapse.length;x++)
{
            if (linkCollapse[x] !== rotate)
            {
            linkCollapse[x].classList.remove("rotate");
            }
}
rotate.classList.toggle('rotate')
    })
  }


document.getElementById('Geral').onclick = function(){
  document.getElementById('engenharia1').classList.remove('showCollapse')
  document.getElementById('eletrica1').classList.remove('showCollapse')
  document.getElementById('energia1').classList.remove('showCollapse')
  document.getElementById('civil1').classList.remove('showCollapse')
  document.getElementById('flexibilidade1').classList.remove('showCollapse')
  document.getElementById('documentacao1').classList.remove('showCollapse')
  document.getElementById('a1hub1').classList.remove('showCollapse')
  
 $('#Geral').addClass('active');
}

document.getElementById('Engenharia').onclick = function(){
    document.getElementById('geral1').classList.remove('showCollapse')
    document.getElementById('eletrica1').classList.remove('showCollapse')
    document.getElementById('energia1').classList.remove('showCollapse')
    document.getElementById('civil1').classList.remove('showCollapse')
    document.getElementById('flexibilidade1').classList.remove('showCollapse')
    document.getElementById('documentacao1').classList.remove('showCollapse')
    document.getElementById('a1hub1').classList.remove('showCollapse')
teste()
 $('#Engenharia').addClass('active');
}

function teste(){
    document.getElementById('icon_geral1').classList.remove('rotate')
    document.getElementById('icon_eletrica1').classList.remove('rotate')
    document.getElementById('icon_energia1').classList.remove('rotate')
    document.getElementById('icon_civil1').classList.remove('rotate')
    document.getElementById('icon_flexibilidade1').classList.remove('rotate')
    document.getElementById('icon_gerenciamento1').classList.remove('rotate')
    document.getElementById('icon_documentacao1').classList.remove('rotate')
    document.getElementById('icon_a1hub1').classList.remove('rotate')
}

document.getElementById('eletrica').onclick = function(){
    document.getElementById('geral1').classList.remove('showCollapse')
    document.getElementById('engenharia1').classList.remove('showCollapse')
    document.getElementById('energia1').classList.remove('showCollapse')
    document.getElementById('civil1').classList.remove('showCollapse')
    document.getElementById('flexibilidade1').classList.remove('showCollapse')
    document.getElementById('documentacao1').classList.remove('showCollapse')
    document.getElementById('a1hub1').classList.remove('showCollapse')
   $('#eletrica').addClass('active');
}

document.getElementById('energia').onclick = function(){
    document.getElementById('geral1').classList.remove('showCollapse')
    document.getElementById('engenharia1').classList.remove('showCollapse')
    document.getElementById('eletrica1').classList.remove('showCollapse')
    document.getElementById('civil1').classList.remove('showCollapse')
    document.getElementById('flexibilidade1').classList.remove('showCollapse')
    document.getElementById('documentacao1').classList.remove('showCollapse')
    document.getElementById('a1hub1').classList.remove('showCollapse')
   $('#energia').addClass('active');
}

document.getElementById('civil').onclick = function(){
    document.getElementById('geral1').classList.remove('showCollapse')
    document.getElementById('engenharia1').classList.remove('showCollapse')
    document.getElementById('eletrica1').classList.remove('showCollapse')
    document.getElementById('energia1').classList.remove('showCollapse')
    document.getElementById('flexibilidade1').classList.remove('showCollapse')
    document.getElementById('documentacao1').classList.remove('showCollapse')
    document.getElementById('a1hub1').classList.remove('showCollapse')
   $('#civil').addClass('active');
}


document.getElementById('flexibilidade').onclick = function(){
    document.getElementById('geral1').classList.remove('showCollapse')
    document.getElementById('engenharia1').classList.remove('showCollapse')
    document.getElementById('eletrica1').classList.remove('showCollapse')
    document.getElementById('energia1').classList.remove('showCollapse')
    document.getElementById('civil1').classList.remove('showCollapse')
    document.getElementById('documentacao1').classList.remove('showCollapse')
    document.getElementById('a1hub1').classList.remove('showCollapse')
   $('#flexibilidade').addClass('active');
}

document.getElementById('documentacao').onclick = function(){
    document.getElementById('geral1').classList.remove('showCollapse')
    document.getElementById('engenharia1').classList.remove('showCollapse')
    document.getElementById('eletrica1').classList.remove('showCollapse')
    document.getElementById('energia1').classList.remove('showCollapse')
    document.getElementById('civil1').classList.remove('showCollapse')
    document.getElementById('flexibilidade1').classList.remove('showCollapse')
    document.getElementById('a1hub1').classList.remove('showCollapse')
   $('#documentacao').addClass('active');
}

document.getElementById('a1hub').onclick = function(){
    document.getElementById('geral1').classList.remove('showCollapse')
    document.getElementById('engenharia1').classList.remove('showCollapse')
    document.getElementById('eletrica1').classList.remove('showCollapse')
    document.getElementById('energia1').classList.remove('showCollapse')
    document.getElementById('civil1').classList.remove('showCollapse')
    document.getElementById('flexibilidade1').classList.remove('showCollapse')
    document.getElementById('documentacao1').classList.remove('showCollapse')
   $('#a1hub').addClass('active');
}


for(i=0;i<linkCollapse.length;i++){


    const collapseMenu = this.nextElementSibling


    
    const rotate = collapseMenu.previousElementSibling
    rotate.classList.toggle('rotate')


}