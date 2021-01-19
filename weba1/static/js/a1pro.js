function select() {
            $.ajax({
                type: "POST",
                url: "",
                dataType: 'json',
                data: { csrfmiddlewaretoken: '{{ csrf_token }}',
                    'con': 'DRIVER={SQL Server};SERVER=MIC-246\\SQLEXPRESS;DATABASE=db_a1pro;USER=sa;PASSWORD=Tecnomm3',
                    'query': document.getElementById('query').value },
            }).done(function( data ) {
                document.getElementById('l0').innerText = data[0][0];
            });
        }