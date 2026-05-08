// iot_logic.js - Interactive Logic for Digital Twin Dashboard

document.addEventListener('DOMContentLoaded', function() {
    // 1. Initialize Charts
    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        animation: { duration: 800 },
        scales: {
            x: { display: false },
            y: { display: true, beginAtZero: false } // Auto-scale
        },
        plugins: { legend: { display: false } }
    };

    // Chart: Moisture (Line)
    const ctxMoisture = document.getElementById('chart-moisture').getContext('2d');
    const chartMoisture = new Chart(ctxMoisture, {
        type: 'line',
        data: {
            labels: Array(10).fill(''),
            datasets: [{
                label: 'Moisture',
                data: Array(10).fill(60),
                borderColor: '#39ff14',
                backgroundColor: 'rgba(57, 255, 20, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: commonOptions
    });

    // Chart: Temperature (Line)
    const ctxTemp = document.getElementById('chart-temp').getContext('2d');
    const chartTemp = new Chart(ctxTemp, {
        type: 'line',
        data: {
            labels: Array(10).fill(''),
            datasets: [{
                label: 'Temp',
                data: Array(10).fill(28),
                borderColor: '#00ffff',
                backgroundColor: 'rgba(0, 255, 255, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: commonOptions
    });

    // Chart: Humidity (Bar)
    const ctxHumidity = document.getElementById('chart-humidity').getContext('2d');
    const chartHumidity = new Chart(ctxHumidity, {
        type: 'bar',
        data: {
            labels: Array(10).fill(''),
            datasets: [{
                label: 'Humidity',
                data: Array(10).fill(65),
                backgroundColor: '#ff3131',
                borderRadius: 4
            }]
        },
        options: commonOptions
    });
    
    // Chart: NPK (Radar)
    const ctxNPK = document.getElementById('chart-npk').getContext('2d');
    const chartNPK = new Chart(ctxNPK, {
        type: 'radar',
        data: {
            labels: ['Nitrogen (N)', 'Phosphorus (P)', 'Potassium (K)'],
            datasets: [{
                label: 'Nutrient Levels',
                data: [50, 50, 50],
                backgroundColor: 'rgba(57, 255, 20, 0.2)',
                borderColor: '#39ff14',
                pointBackgroundColor: '#fff'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                r: {
                    angleLines: { color: 'rgba(255,255,255,0.1)' },
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    pointLabels: { color: '#fff' }
                }
            }
        }
    });

    // 2. Data Fetching Loop
    function updateDashboard() {
        fetch('/api/iot-stream')
            .then(res => res.json())
            .then(data => {
                // Update DOM Values
                document.getElementById('val-moisture').innerHTML = `${data.moisture}<span class="unit">%</span>`;
                document.getElementById('val-temp').innerHTML = `${data.temp}<span class="unit">°C</span>`;
                document.getElementById('val-humidity').innerHTML = `${data.humidity}<span class="unit">%</span>`;

                // Update Status Pills (Simple Logic)
                updateStatus('status-moisture', data.moisture, 40, 80);
                updateStatus('status-temp', data.temp, 20, 35);
                updateStatus('status-humidity', data.humidity, 30, 80);

                // Update Charts (Shift approach)
                pushData(chartMoisture, data.moisture);
                pushData(chartTemp, data.temp);
                pushData(chartHumidity, data.humidity);
                
                // Update NPK Radar
                chartNPK.data.datasets[0].data = [data.npk.n, data.npk.p, data.npk.k];
                chartNPK.update();
            })
            .catch(err => console.error("IoT Stream Error:", err));
    }

    function pushData(chart, newValue) {
        const dataArr = chart.data.datasets[0].data;
        dataArr.shift();
        dataArr.push(newValue);
        chart.update('none'); // 'none' mode for smoother animation
    }

    function updateStatus(elementId, value, min, max) {
        const el = document.getElementById(elementId);
        if (value < min || value > max) {
            el.innerHTML = "ALERT";
            el.className = "status-pill status-danger";
        } else {
            el.innerHTML = "OPTIMAL";
            el.className = "status-pill";
        }
    }

    // Start Loop
    setInterval(updateDashboard, 2000);
    updateDashboard(); // Initial call
});
