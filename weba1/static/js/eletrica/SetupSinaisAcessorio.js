DataPageSetup()
function DataPageSetup(){
    // pega todos os cubiculos
    // var num_os = document.getElementById('pro-os').value
    // if (num_os == ""){
    //     return alert("Por Favor selecione uma OS!!")
    // }
    await $.ajax({
          type: "GET",
          url: "PageSetup/",
          dataType: 'json',
          success: function (data){
              console.log(data)
          },

    })
}