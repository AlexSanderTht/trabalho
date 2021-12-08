    var dict_all_datas = {}
    var dict_all_cargas = {}
    var idzao = ""
    function printAcessorio(){
        if (document.getElementById('pro-os').value == ""){
            return alert("Por favor selecione uma OS!")
        }
        var options='';
        $.ajax({
              type: "GET",
              url: "AllAcess/",
              dataType: 'json',
              success: function (data){
                  for (i in data){
                      options += `<option value=${data[i]['tb_acess_id']} onclick="selectAcessorio(${data[i]['tb_acess_id']})">${data[i]['tb_acess_nome']}</option>`
                      dict_all_datas['Nome'] = data[i]['tb_acess_nome']
                      dict_all_datas['Desc'] = data[i]['tb_acess_desc']
                      dict_all_datas['TipoCabo'] = data[i]['tb_acess_id_tc']
                      dict_all_cargas[data[i]['tb_acess_id']] = dict_all_datas
                      dict_all_datas = {}
                  }
                  $(`#${id_select}`).html(options)
              },
              failure: function(error){
                  alert("erro")
              },
        })
        $('#motoracessorios').modal('show')
        return options
    }

    function selectAcessorio(id) {
        idzao = id
        clean_forms_cargas()
        document.getElementById('motor-acess-cod').value = dict_all_cargas[id]['Nome']
        document.getElementById('motor-acess-desc').value = dict_all_cargas[id]['Desc']
        document.getElementById('motor-acess-cable-type').value = dict_all_cargas[id]['TipoCabo']
        document.getElementById('selectCargas-search').value = dict_all_cargas[id]['Nome']
    }

    function clean_forms_cargas(){
        document.getElementById('motor-acess-cod').value=""
        document.getElementById('motor-acess-desc').value=""
        document.getElementById('motor-acess-cable-type').value=""
        document.getElementById('selectCargas-search').value=""
    }

    function registerAcessorios(){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        var cdg = document.getElementById('motor-acess-cod').value
        var desc = document.getElementById('motor-acess-desc').value
        var cable_type = document.getElementById('motor-acess-cable-type').value

        if (cdg == "" || desc == ""){
            return alert("Por favor preencha os campos para poder cadastrar!")
        }

        if (cdg.length > 30){
            return alert("O campo código so aceita no maximo 30 caracteres!!")
        }

        if (desc.length > 100){
            return alert("O campo descrição so aceita no maximo 100 caracteres!!")
        }

        $.ajax({
              type: "POST",
              headers:{'X-CSRFToken':csrftoken},
              url: "AllAcess/",
              dataType: 'json',
              data: { 'tb_acess_nome': cdg,
                      'tb_acess_desc': desc,
                      'tb_acess_id_tc': cable_type },
              success: function(data){
                    printAcessorio()
                    alert("Acessório cadastrado com sucesso!")
              },
              error: function () {
                  alert('Houve um erro ao cadastrar o Acessório!!')
              }

          });

    }

    function updateAcessorios(){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        var cdg = document.getElementById('motor-acess-cod').value
        var desc = document.getElementById('motor-acess-desc').value
        var cable_type = document.getElementById('motor-acess-cable-type').value

        $.ajax({
              type: "PUT",
              headers:{'X-CSRFToken':csrftoken},
              url: "ManipulingAcess/" + idzao + "/",
              dataType: 'json',
              data: { 'tb_acess_nome': cdg,
                      'tb_acess_desc': desc,
                      'tb_acess_id_tc': cable_type },
              success: function(data){
                    printAcessorio()
                    alert("Atualizado com sucesso")
              },
              error: function () {
                  alert('Houve um erro ao atualizar o Acessorio!!')
              }

          });
    }
    function deleteAcessorio(){
        if (idzao == "" || document.getElementById('selectCargas-search').value == ""){
            return alert("Escolha um Acessorio para poder excluir!!!!")
        }
        $.ajax({
              type: "DELETE",
              url: "ManipulingAcess/" + idzao + "/",
              dataType: 'json',
              success: function(data){
                    printAcessorio()
                    alert("Excluido com sucesso")
              },
              error: function () {
                  alert('Houve um erro ao excluir o Acessório!!\nTemos um Acessório por OS vinculado a esse Sinal')
              }

          });

    }
    function update_or_create(){
        if (document.getElementById('selectCargas-search').value == ""){
            return registerAcessorios()
        }
        else{
            return updateAcessorios()
        }
    }