const accessLogs = JSON.parse(document.getElementById('logs-data').textContent);

const authorized = accessLogs.filter(l => l.status === "Authorized").length;
const unauthorized = accessLogs.filter(l => l.status !== "Authorized").length;

const ctx = document.getElementById("statusChart").getContext("2d");
new Chart(ctx, {
  type: 'doughnut',
  data: {
    labels: ['Authorized', 'Unauthorized'],
    datasets: [{
      data: [authorized, unauthorized],
      backgroundColor: ['#4CAF50', '#F44336']
    }]
  },
  options: {
    responsive: true,
    plugins: { legend: { position: 'bottom' } }
  }
});
