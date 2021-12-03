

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
 
  const linkCollapse1 = document.getElementsByClassName('nav__link')
  var i
  var x
  var y
  for(i=0;i<linkCollapse1.length;i++){

    linkCollapse1[i].addEventListener('click', function(){
      
      const collapseMenu = this.lastElementChild
 
console.log('collapseMenu')
console.log(collapseMenu)
      for(y=0;y<ulcollapse.length;y++)
      {
                  if (ulcollapse[y] !== collapseMenu)
                  {
                    ulcollapse[y].classList.remove("showCollapse");
                    
                  }
                  else{collapseMenu.classList.add('showCollapse')}
      }  
    
  /*===== efeito no icone  =====*/ 
    const rotate = collapseMenu.previousElementSibling
        for(x=0;x<linkCollapse.length;x++)
        {
        if (linkCollapse[x] !== rotate)
        {
        linkCollapse[x].classList.remove("rotate");
        }
        }
rotate.classList.add('rotate')
    })
  }
  const ulcollapse1= document.getElementsByClassName('collapse__menu_t')
  const linkCollapse2 = document.getElementsByClassName('collapse__link')
 
  const linkCollapse3 = document.getElementsByClassName('nav__link1')

  for(i=0;i<linkCollapse3.length;i++){

    linkCollapse3[i].addEventListener('click', function(){
      
      const collapseMenu1 = this.lastElementChild
 
console.log('collapseMenu2')
console.log(collapseMenu1)
      for(y=0;y<ulcollapse1.length;y++)
      {
                  if (ulcollapse1[y] !== collapseMenu1)
                  {
                    ulcollapse1[y].classList.remove("showCollapse");
                    
                  }
                  else{collapseMenu1.classList.add('showCollapse')}
      }  
    
  /*===== efeito no icone  =====*/ 
      const rotate = collapseMenu1.previousElementSibling
            for(x=0;x<linkCollapse2.length;x++)
                {
            if (linkCollapse2[x] !== rotate)
            {
            linkCollapse2[x].classList.remove("rotate");
            }
        }
rotate.classList.add('rotate')
    })
  }
