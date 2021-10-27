          google.charts.load('current', {'packages':['gantt'],'language':'pt-br'});
          google.charts.setOnLoadCallback(drawChart);




          function drawChart() {

            var data = new google.visualization.DataTable();
            data.addColumn('string', 'Task ID');
            data.addColumn('string', 'Task Name');
            data.addColumn('string', 'algo');
            data.addColumn('date', 'Start Date');
            data.addColumn('date', 'End Date');
            data.addColumn('number', 'Duração');
            data.addColumn('number', 'Percentual Completo');
            data.addColumn('string', 'Dependencies');

            data.addRows([
              ['2014Spring', 'Atividade 2', 'spring',
               new Date(2021, 0, 22), new Date(2021, 2, 20), null, 50, null],

              ['2014Summer', 'Atividade 3', 'verão',
               new Date(2021, 2, 21), new Date(2021, 5, 20), null, 50, '2014Spring' ],
              ['2014Autumn', 'Atividade 1', 'autumn',
              new Date(2021, 0, 21), new Date(2021, 4, 20), null, 100, null],
              ['2014Winter', 'Atividade 5', 'winter',



               new Date(2021, 8, 21), new Date(2021, 11, 21), null, 100, null],
              ['2015Spring', 'Atividade 4', 'sports',

               new Date(2021, 2, 22), new Date(2021, 5, 20), null, 50, '2014Spring']



            ]);


            var options = {
              height: 400,
              gantt: {
                criticalPathEnabled: true,
                innerGridHorizLine: {
                stroke: '#ffe0b2',
                strokeWidth: 2
            },
            innerGridTrack: {fill: '#fff3e0'},
            innerGridDarkTrack: {fill: '#ffcc80'}
              }
            };

            var chart = new google.visualization.Gantt(document.getElementById('chart_div'));

            chart.draw(data, options);
          }