// iot_twin.js - Real-time Digital Twin Logic

let charts = {};
const MAX_DATA_POINTS = 20;

document.addEventListener("DOMContentLoaded", function () {
    initCharts();
    startPolling();
});

// --- 1. Initialize Charts ---
function initCharts() {
    charts.moisture = createChart('chart-moisture', '#58a6ff');
    charts.temp = createChart('chart-temp', '#dbab09');
    charts.humidity = createChart('chart-humidity', '#8b949e');
    charts.env = createChart('chart-env', '#3fb950'); // Composite env chart if needed
}

function createChart(canvasId, color) {
    const ctx = document.getElementById(canvasId).getContext('2d');
    return new Chart(ctx, {
        type: 'line',
        data: {
            labels: Array(MAX_DATA_POINTS).fill(''),
            datasets: [{
                data: Array(MAX_DATA_POINTS).fill(null),
                borderColor: color,
                borderWidth: 2,
                tension: 0.4,
                pointRadius: 0,
                fill: true,
                backgroundColor: color + '20' // Transparent fill
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                x: { display: false },
                y: { display: false, min: 0 } // Auto-scale Y
            },
            animation: { duration: 0 } // Disable anim for smooth streaming
        }
    });
}

// --- 2. Real-Time Polling ---
function startPolling() {
    setInterval(() => {
        fetch('/iot/status')
            .then(res => res.json())
            .then(data => updateDashboard(data))
            .catch(err => console.error("IoT Stream Error:", err));
    }, 1000); // 1Hz update rate
}

function updateDashboard(data) {
    // A. Update Values
    document.getElementById('val-moisture').innerText = data.sensors.moisture;
    document.getElementById('val-temp').innerText = data.sensors.temperature;
    document.getElementById('val-humidity').innerText = data.sensors.humidity;
    
    document.getElementById('val-n').innerText = data.sensors.npk.n;
    document.getElementById('val-p').innerText = data.sensors.npk.p;
    document.getElementById('val-k').innerText = data.sensors.npk.k;
    
    document.getElementById('val-rain').innerText = data.sensors.rainfall;
    document.getElementById('val-lux').innerText = data.sensors.lux;

    // B. Update Charts
    updateChartData(charts.moisture, data.sensors.moisture);
    updateChartData(charts.temp, data.sensors.temperature);
    updateChartData(charts.humidity, data.sensors.humidity);

    // C. Update Stress Score (Gauge)
    const stress = data.ai_stress_score;
    document.getElementById('stress-val').innerText = stress;
    
    // Calculate offset for SVG circle (circumference = 339.292)
    const maxOffset = 339.292;
    const offset = maxOffset - (stress / 100) * maxOffset;
    document.getElementById('stress-circle').style.strokeDashoffset = offset;
    
    // Stress Label Color
    const stressLabel = document.getElementById('stress-label');
    if(stress < 30) { stressLabel.innerText = "Optimal"; stressLabel.style.color = "#3fb950"; }
    else if(stress < 70) { stressLabel.innerText = "Moderate Stress"; stressLabel.style.color = "#d29922"; }
    else { stressLabel.innerText = "CRITICAL"; stressLabel.style.color = "#f85149"; }

    // D. Update Device Buttons
    for (const [device, state] of Object.entries(data.devices)) {
        const btn = document.getElementById(`btn-${device}`);
        if(state) btn.classList.add('active');
        else btn.classList.remove('active');
    }

    // E. Update Alerts Feed
    const feed = document.getElementById('alert-feed');
    feed.innerHTML = ''; // Clear and rebuild (simplest sync)
    data.alerts.forEach(alert => {
        const div = document.createElement('div');
        div.className = `alert-item alert-${alert.type}`;
        div.innerHTML = `<strong>${alert.type.toUpperCase()}:</strong> ${alert.msg}`;
        feed.appendChild(div);
    });
}

function updateChartData(chart, value) {
    const data = chart.data.datasets[0].data;
    data.shift(); // Remove first
    data.push(value); // Add new
    chart.update();
}

// --- 3. Controls ---
window.toggleDevice = function(device) {
    fetch('/iot/control', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ device: device })
    })
    .then(res => res.json())
    .then(data => {
        if(data.status === 'success') {
            console.log(`${device} toggled to ${data.new_state}`);
            // UI will update on next poll
        }
    });
};
