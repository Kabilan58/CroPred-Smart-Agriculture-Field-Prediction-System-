/**
 * IoT V2 Digital Dashboard Controller
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Initialize SocketIO (Robust Check)
    let socket = null;
    if (typeof io !== 'undefined') {
        socket = io('/iot');
    } else {
        console.warn("Socket.io not loaded. Running in offline mode.");
        updateConnectionStatus(false);
    }
    
    // 2. Charts Config (Static)
    const ctx = document.getElementById('historyChart').getContext('2d');
    const historyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Moisture',
                    borderColor: '#00cec9',
                    backgroundColor: 'rgba(0, 206, 201, 0.1)',
                    data: [],
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0
                },
                {
                    label: 'Temp',
                    borderColor: '#ff7675',
                    backgroundColor: 'rgba(255, 118, 117, 0.1)',
                    data: [],
                    fill: true,
                    tension: 0.4,
                    pointRadius: 0
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: { 
                    display: true,
                    grid: { display: false },
                    ticks: { maxTicksLimit: 8, font: { size: 10 } }
                }, 
                y: { display: false } 
            },
            plugins: {
                legend: { display: true, position: 'top', labels: { boxWidth: 10, font: { size: 10 } } }
            },
            animation: { duration: 1000 } 
        }
    });

    // 3. Socket Events (Only for live sensors, NOT chart)
    if (socket) {
        socket.on('connect', () => {
            updateConnectionStatus(true);
        });

        socket.on('disconnect', () => {
            updateConnectionStatus(false);
        });

        socket.on('iot_update', (data) => {
            updateSensors(data.sensors);
            if (typeof updateDevices === 'function') updateDevices(data.devices);
            
            // We do NOT update the chart here. It is strictly static.
            // We do NOT update the AI health card here effectively to keep it "instant" and stable.
        });
        
        socket.on('device_update', (data) => {
            // Immediate feedback for specific device
        });
    }

    // 4. UI Updaters
    function initStaticTrends() {
        // Generate a fixed "24-Hour" trend snapshot
        const now = new Date();
        const dataPoints = 24; // 1 point per hour
        
        historyChart.data.labels = [];
        historyChart.data.datasets[0].data = [];
        historyChart.data.datasets[1].data = [];

        for (let i = dataPoints; i >= 0; i--) {
            const t = new Date(now.getTime() - (i * 60 * 60 * 1000));
            let hours = t.getHours();
            const ampm = hours >= 12 ? 'PM' : 'AM';
            hours = hours % 12;
            hours = hours ? hours : 12; 
            const timeLabel = (i % 3 === 0) ? `${hours} ${ampm}` : ''; // Show label every 3rd point

            // Simulated Trend Logic: 
            // Morning (6-10): Warming up, drying
            // Day (10-16): Hot, dry
            // Evening (16-20): Cooling, stable
            // Night (20-6): Cool, stable moisture
            
            const h = t.getHours();
            let tempVal = 22;
            let moistVal = 65;

            if (h >= 6 && h < 12) {
                tempVal = 22 + (h - 6) * 1.5;
                moistVal = 75 - (h - 6) * 2;
            } else if (h >= 12 && h < 17) {
                tempVal = 31 + Math.sin(h) * 1;
                moistVal = 63 - Math.sin(h) * 2;
            } else if (h >= 17 && h < 22) {
                tempVal = 30 - (h - 17) * 1.5;
                moistVal = 60 + (h - 17) * 1;
            } else {
                tempVal = 22 - Math.random();
                moistVal = 70 + Math.random() * 2;
            }

            // Add slight noise
            tempVal += (Math.random() - 0.5);
            moistVal += (Math.random() - 0.5) * 2;

            historyChart.data.labels.push(timeLabel);
            historyChart.data.datasets[0].data.push(Math.round(moistVal));
            historyChart.data.datasets[1].data.push(Math.round(tempVal));
        }
        
        historyChart.update();
    }

    function initMockHealth() {
        // Instant populating of Health Card
        const adviceBox = document.getElementById('ai-advice-text');
        const stressVal = document.getElementById('stress-val');
        const stressFill = document.getElementById('stress-fill');
        const alertList = document.getElementById('alert-list');

        // 1. Advisor
        if (adviceBox) {
            adviceBox.innerText = "System functioning within optimal parameters. Soil moisture levels are stable across all zones. Recommendation: Maintain current irrigation schedule.";
        }

        // 2. Stress
        if (stressVal && stressFill) {
            const mockStress = 12;
            stressVal.innerText = mockStress + '/100';
            stressFill.style.width = mockStress + '%';
            
            // Color code
            if (mockStress < 30) stressFill.style.background = '#2ecc71';
            else if (mockStress < 70) stressFill.style.background = '#f1c40f';
            else stressFill.style.background = '#e74c3c';
        }

        // 3. Alerts
        if (alertList) {
            alertList.innerHTML = '';
            const alerts = [
                { msg: "Optimal growth conditions maintained", type: "success" },
                { msg: "Pump activated automatically (Scheduled)", type: "info" },
                { msg: "Ventilation reduced to conserve humidity", type: "info" }
            ];

            alerts.forEach(alert => {
                const div = document.createElement('div');
                div.className = 'alert-item';
                div.style.padding = '10px 0';
                div.style.borderBottom = '1px solid rgba(0,0,0,0.05)';
                div.style.fontSize = '0.85rem';
                div.style.display = 'flex';
                div.style.alignItems = 'center';
                div.style.gap = '8px';
                
                let iconClass = 'fa-check-circle text-success';
                if (alert.type === 'info') iconClass = 'fa-info-circle text-info';
                if (alert.type === 'warning') iconClass = 'fa-exclamation-triangle text-warning';

                div.innerHTML = `<i class="fa ${iconClass}"></i> ${alert.msg}`;
                alertList.appendChild(div);
            });
        }
    }

    function updateConnectionStatus(connected) {
        const dot = document.getElementById('live-dot');
        const text = document.getElementById('live-text');
        if (!dot || !text) return;
        
        if (connected) {
            dot.style.background = '#00ff88';
            dot.style.boxShadow = '0 0 10px #00ff88';
            text.innerText = ' LIVE STREAM';
        } else {
            dot.style.background = '#ff4d4d';
            dot.style.boxShadow = 'none';
            text.innerText = ' OFFLINE';
        }
    }

    function updateSensors(data) {
        // Update values without affecting the static chart or health card
        setVal('val-moisture', data.moisture.toFixed(1) + '%');
        setVal('val-temp', data.temperature.toFixed(1) + '°C');
        setVal('val-humidity', data.humidity.toFixed(0) + '%');
        setVal('val-light', (data.light_lux/1000).toFixed(1) + 'k Lx');
        
        document.getElementById('val-n').innerText = data.npk.n;
        document.getElementById('val-p').innerText = data.npk.p;
        document.getElementById('val-k').innerText = data.npk.k;
        
        updateCardColor('card-moisture', data.moisture, 30, 80);
        updateCardColor('card-temp', data.temperature, 10, 35);
    }
    
    function setVal(id, val) {
        const el = document.getElementById(id);
        if (el && el.innerText !== val) el.innerText = val;
    }
    
    function updateCardColor(id, val, min, max) {
        const el = document.getElementById(id);
        if (!el) return;
        el.className = 'sensor-card'; 
        // Simple logic for visual feedback
        if (val < min || val > max) el.classList.add('warning'); 
        else el.classList.add('normal');
    }

    function updateDevices(devices) {
        for (const [key, val] of Object.entries(devices)) {
            const checkbox = document.getElementById(`toggle-${key}`);
            if (checkbox) checkbox.checked = val;
        }
    }

    // 5. Initialize Immediate Views
    initStaticTrends();
    initMockHealth();

    // 6. Interaction
    window.toggleDevice = function(device) {
        if (socket) {
            socket.emit('control_device', { device: device, action: 'TOGGLE' });
        } else {
            console.warn("Cannot toggle device: Socket offline");
        }
    }
});
