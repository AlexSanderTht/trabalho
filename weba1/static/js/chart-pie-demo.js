// Set new default font family and font color to mimic Bootstrap's default styling
Chart.defaults.global.defaultFontFamily = '-apple-system,system-ui,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif';
Chart.defaults.global.defaultFontColor = '#292b2c';

// Pie Chart Example
var ctx = document.getElementById("myPieChart");
var myPieChart = new Chart(ctx, {
  type: 'pie',
  data: {
    labels: ["A - Automação", "RM - Mecânica", "'C - Civil/Estrutura Metálica", "E - Elétrica" , "I - Instrumentação" , "M - Tubulação","S - Suprimentos" , "G - Gerenciamento" , "P - Processo"],
    datasets: [{
      data: [12.21, 15.58, 5 , 11.25, 8.32, 3 , 7 , 10 , 8],
      backgroundColor: ['#7e77a3', '#dc3545', '#3248a8' ,'#a1a377', '#28a745' ,'#e3b8df' , '#ff9900' , '#e6e6f2' , '#779ca3'],
    }],
  },
});
