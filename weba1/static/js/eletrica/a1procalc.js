function ElementNavMenuActivated(TypeTensao){
    var AllIdsElementsNavMenu = ['bt', 'mt']
    for (let i = 0; i < AllIdsElementsNavMenu.length; i++){
        if(AllIdsElementsNavMenu[i] == TypeTensao){
            document.getElementById('procalc-element-'+AllIdsElementsNavMenu[i]+'-nav-menu').className = 'nav-item nav-link active'
        }
        else{
            document.getElementById('procalc-element-'+AllIdsElementsNavMenu[i]+'-nav-menu').className = 'nav-item nav-link'
        }
    }
}

function CheckElementAndShowContent(TypeTensao){
    var IdsContent = ['mt', 'bt']
    for (let i = 0; i < IdsContent.length; i++){
        if (TypeTensao == IdsContent[i]){
            $('#content-'+TypeTensao).show()
        }
        else{
            $('#content-'+IdsContent[i]).hide()
        }
    }
    ElementNavMenuActivated(TypeTensao)
}

window.onload = CheckElementAndShowContent('bt')