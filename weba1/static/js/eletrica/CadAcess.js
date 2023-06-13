    var dict_all_datas = {}
    var dict_all_cargas = {}
    var idzao = ""
    function printAcessorio(){
        if ($(`#pro-os`).val() == 'none'){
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
        document.getElementById('selectCargas-search').value = dict_all_cargas[id]['Nome']
    }

    function clean_forms_cargas(){
        document.getElementById('motor-acess-cod').value=""
        document.getElementById('motor-acess-desc').value=""
        document.getElementById('selectCargas-search').value=""
    }

    function registerAcessorios(){
        if (document.getElementById('selectCargas-search').value == "") {
            const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
            var cdg = document.getElementById('motor-acess-cod').value
            var desc = document.getElementById('motor-acess-desc').value


            if (cdg == "" || desc == ""){
                return swal({
                            title: "Erro ao cadastrar!",
                            text: "Por favor, preencha todos os campos para poder cadastrar!",
                            icon: "warning",
                        });
            }

            if (cdg.length > 30){
                return swal({
                            title: "Erro ao cadastrar!",
                            text: "O campo código aceita no maximo 30 caracteres!",
                            icon: "warning",
                        });
            }

            if (desc.length > 100){
                return swal({
                            title: "Erro ao cadastrar!",
                            text: "O campo descrição aceita no maximo 100 caracteres!",
                            icon: "warning",
                        });
            }

            $.ajax({
                  type: "POST",
                  headers:{'X-CSRFToken':csrftoken},
                  url: "AllAcess/",
                  dataType: 'json',
                  data: { 'tb_acess_nome': cdg,
                          'tb_acess_desc': desc},
                  success: function(data){
                      clean_forms_cargas()
                        printAcessorio()
                        swal({
                            text: "Cadastrado com sucesso!!",
                            icon: "success",
                        });
                  },
                  error: function () {
                      clean_forms_cargas()
                      swal({
                        title: "Houve um erro ao cadastrar o Acessório!",
                        text: "Verifique o console do seu navegador!",
                        icon: "error",
                    });
                  }

              });
            }
        else {
            swal({
                title: "Erro ao cadastrar!",
                text: "Já existe um acessório com o código selecionado!",
                icon: "error",
            });
        }
    }

    function updateAcessorios(){
        const csrftoken = document.getElementsByName('csrfmiddlewaretoken')[0].value
        var cdg = document.getElementById('motor-acess-cod').value
        var desc = document.getElementById('motor-acess-desc').value

        if (idzao == "" || document.getElementById('selectCargas-search').value == ""){
             return swal({
                            title: "Nenhum acessório selecionado!",
                            text: "Por favor, selecione um acessório para ser alterado!",
                            icon: "warning",
                        });
        }

        if (cdg.length > 30){
                return swal({
                            title: "Erro ao cadastrar!",
                            text: "O campo código aceita no maximo 30 caracteres!",
                            icon: "warning",
                        });
            }

        if (desc.length > 100){
                return swal({
                            title: "Erro ao cadastrar!",
                            text: "O campo descrição aceita no maximo 100 caracteres!",
                            icon: "warning",
                        });
            }

        $.ajax({
              type: "PUT",
              headers:{'X-CSRFToken':csrftoken},
              url: "ManipulingAcess/" + idzao + "/",
              dataType: 'json',
              data: { 'tb_acess_nome': cdg,
                      'tb_acess_desc': desc},
              success: function(data){
                  clean_forms_cargas()
                    printAcessorio()
                    swal({
                        text: "Atualizado com sucesso!!",
                        icon: "success",
                    });
              },
              error: function () {
                  clean_forms_cargas()
                  swal({
                    text: "Os campos continuaram iguais!",
                    icon: "error",
                });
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
                    clean_forms_cargas()
                    printAcessorio()
                    alert("Excluido com sucesso")
              },
              error: function () {
                  swal({
                    text: "'Houve um erro ao excluir o Sinal!!\\nTemos um Sinal por OS vinculado a esse Sinal'",
                    icon: "error",
                });
              }

          });

    }
