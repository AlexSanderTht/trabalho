function mani_modal_caracteres(first_header, second_header){
    $('#modal-caracteres-header').html(first_header)
    $('#modal-caracteres-second-header').html(second_header+'° Caractere')
    $('#modal-caracteres').modal('show')
}

function mani_modal_config_tag(first_header, second_header){
    let all_buttons = document.getElementById('div-buttons-caracteres').children
    for(let i = 0; i < all_buttons.length; i++){
        all_buttons[i].onclick = function () {mani_modal_caracteres(second_header, all_buttons[i].value)};
    }
    $('#modal-cong-tag-header').html(first_header)
    $('#modal-cong-tag-second-header').html(second_header)
    $('#modal-conf-tag').modal('show')
}
