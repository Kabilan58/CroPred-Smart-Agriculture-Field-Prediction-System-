// Global Intelligence - Map Logic Core

let map_instance;
let geoJsonLayer;

// Crop Belt Definitions (Simulated Knowledge Base)
const cropBelts = {
    'India': { crop: 'Rice', color: '#2ea043' },
    'China': { crop: 'Rice', color: '#2ea043' },
    'United States of America': { crop: 'Maize', color: '#d29922' },
    'Brazil': { crop: 'Coffee', color: '#8b4500' },
    'Russia': { crop: 'Wheat', color: '#dbab09' },
    'Ukraine': { crop: 'Wheat', color: '#dbab09' },
    'Australia': { crop: 'Wheat', color: '#dbab09' },
    'Canada': { crop: 'Wheat', color: '#dbab09' },
    'Argentina': { crop: 'Soybean', color: '#54aeff' },
    'Egypt': { crop: 'Cotton', color: '#ffffff' },
    'Sudan': { crop: 'Cotton', color: '#ffffff' },
    'France': { crop: 'Wheat', color: '#dbab09' },
    'Germany': { crop: 'Barley', color: '#d29922' },
    'Italy': { crop: 'Grapes', color: '#a371f7' },
    'Spain': { crop: 'Olives', color: '#3fb950' },
    'Japan': { crop: 'Rice', color: '#2ea043' },
    'Vietnam': { crop: 'Rice', color: '#2ea043' },
    'Thailand': { crop: 'Rice', color: '#2ea043' },
    'Indonesia': { crop: 'Palm Oil', color: '#d29922' },
    'Mexico': { crop: 'Maize', color: '#d29922' },
    'Nigeria': { crop: 'Cassava', color: '#8b949e' },
    'South Africa': { crop: 'Maize', color: '#d29922' },
    'Turkey': { crop: 'Wheat', color: '#dbab09' },
    'United Kingdom': { crop: 'Wheat', color: '#dbab09' },
    'Poland': { crop: 'Rye', color: '#79c0ff' },
    'Kazakhstan': { crop: 'Wheat', color: '#dbab09' }
};

const defaultCrop = { crop: 'Mixed Crops', color: '#58a6ff' };

function initMap(geoJsonUrl) {
    // 1. Initialize Map
    map_instance = L.map('map', {
        center: [20, 0],
        zoom: 2,
        minZoom: 2,
        zoomControl: false,
        zoomControl: false,
        attributionControl: false,
        maxBounds: [[-90, -180], [90, 180]], // Restrict world view
        maxBoundsViscosity: 1.0, // Solid bounce
        minZoom: 2,
    });

    // 2. Add Esri Dark Gray Base (Background)
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}', {
        attribution: 'Esri, HERE, Garmin, FAO, NOAA, USGS, EPA',
        maxZoom: 16,
        noWrap: true,
        bounds: [[-90, -180], [90, 180]]
    }).addTo(map_instance);

    // 3. Add Esri Dark Gray Reference (Labels - English)
    L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}', {
        attribution: '',
        maxZoom: 16,
        noWrap: true,
        bounds: [[-90, -180], [90, 180]]
    }).addTo(map_instance);

    // 3. Load GeoJSON Data
    fetch(geoJsonUrl)
        .then(response => response.json())
        .then(data => {
            geoJsonLayer = L.geoJson(data, {
                style: styleFeature,
                onEachFeature: onEachFeature
            }).addTo(map_instance);
        })
        .catch(err => console.error("Error loading World GeoJSON:", err));
}

// --- Styling Logic ---
function getCountryData(countryName) {
    return cropBelts[countryName] || defaultCrop;
}

function styleFeature(feature) {
    const countryName = feature.properties.name; // Adjust based on GeoJSON property key
    const data = getCountryData(countryName);

    return {
        fillColor: data.color,
        weight: 1,
        opacity: 1,
        color: '#0d1117', // Border color
        dashArray: '3',
        fillOpacity: 0.2
    };
}

// --- Interaction Logic ---
function onEachFeature(feature, layer) {
    layer.on({
        mouseover: highlightFeature,
        mouseout: resetHighlight,
        click: zoomToFeature
    });
}

function highlightFeature(e) {
    var layer = e.target;

    layer.setStyle({
        weight: 2,
        color: '#fff',
        dashArray: '',
        fillOpacity: 0.9
    });

    if (!L.Browser.ie && !L.Browser.opera && !L.Browser.edge) {
        layer.bringToFront();
    }
}

function resetHighlight(e) {
    geoJsonLayer.resetStyle(e.target);
}

function zoomToFeature(e) {
    map_instance.fitBounds(e.target.getBounds());
    
    // Trigger "Intelligence Analysis"
    const countryName = e.target.feature.properties.name;
    const cropData = getCountryData(countryName);
    analyzeRegion(countryName, cropData.crop);
}

// --- SIMULATED AI CORE (Frontend generation) ---
function analyzeRegion(regionName, cropBelt) {
    // 1. Generate Realistic Random Stats
    const soilHealth = Math.floor(Math.random() * (95 - 40 + 1)) + 40; // 40-95
    const rainfall = Math.floor(Math.random() * (2000 - 200 + 1)) + 200; // 200-2000 mm
    
    // Yield depends on Soil + Rain
    let baseYield = (soilHealth / 20) + (rainfall / 500); 
    const yieldForecast = Math.min(Math.max(baseYield + (Math.random() - 0.5), 0.5), 8.5).toFixed(1); // 0.5 - 8.5 tons/ha

    const riskLevels = ['Low', 'Low', 'Medium', 'Medium', 'High'];
    const risk = riskLevels[Math.floor(Math.random() * riskLevels.length)];

    // 2. Update Sidebar UI
    const sidebar = document.getElementById('sidebar');
    const content = document.getElementById('sidebar-content');
    const regionLabel = document.getElementById('sidebar-region-name');
    
    const correctedName = correctName(regionName);
    regionLabel.innerHTML = `<i class="fa fa-map-marker"></i> ${correctedName}`;
    
    // Inject HTML
    content.innerHTML = `
        <div class="insight-section">
            <div class="section-label">Agricultural Profile</div>
            <div class="stat-grid">
                <div class="stat-card">
                    <div class="stat-value" style="color: ${getColorForCrop(cropBelt)}">${cropBelt}</div>
                    <div class="stat-label">Dominant Crop</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${risk}</div>
                    <div class="stat-label" style="color: ${getRiskColor(risk)}">Climate Risk</div>
                </div>
            </div>
        </div>

        <div class="insight-section">
            <div class="section-label">Simulated Live Metrics</div>
            <div class="stat-grid">
                <div class="stat-card">
                    <div class="stat-value">${soilHealth}<span style="font-size:0.8rem">/100</span></div>
                    <div class="stat-label">Soil Health Index</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${rainfall}<span style="font-size:0.8rem">mm</span></div>
                    <div class="stat-label">Annual Rainfall</div>
                </div>
            </div>
            <div class="yield-prediction">
                <div style="font-size:0.8rem; color:#8b949e; margin-bottom:5px;">AI Yield Forecast (2025)</div>
                <div style="font-size:1.8rem; font-weight:700; color:#fff;">${yieldForecast} <span style="font-size:1rem; font-weight:400">tons/ha</span></div>
                <div style="font-size:0.75rem; color:#3fb950;"> <i class="fa fa-arrow-up"></i> +${(Math.random()*5).toFixed(1)}% vs Last Year</div>
            </div>
            
            <!-- Satellite Health Section (Agro API) -->
            <div class="satellite-health" style="margin-top: 15px; background: rgba(56, 139, 253, 0.1); padding: 12px; border-radius: 8px; border: 1px solid rgba(56, 139, 253, 0.3);">
                <div style="font-size:0.8rem; color:#8b949e; margin-bottom: 5px;"><i class="fa fa-satellite"></i> Satellite Health (NDVI)</div>
                <div id="ndvi-container">
                    <div id="ndvi-loading" style="font-size: 0.9rem; color: #58a6ff;"><i class="fa fa-circle-o-notch fa-spin"></i> Scanning Orbit...</div>
                    <div id="ndvi-content" style="display:none;">
                        <div style="display:flex; justify-content:space-between; align-items:center;">
                            <div id="ndvi-value" style="font-size:1.4rem; font-weight:700; color:#fff;">--</div>
                            <div id="ndvi-status" style="font-size:0.85rem; color:#c9d1d9; text-align:right;">--</div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <div class="insight-section">
            <div class="section-label">Smart Advisory (Generating...)</div>
            <div id="ai-text-container">
                <div style="text-align:center; padding:20px;">
                    <i class="fa fa-circle-o-notch fa-spin fa-2x" style="color:#58a6ff"></i>
                </div>
            </div>
        </div>
    `;

    sidebar.classList.add('active');

    // 3. fetch "Simulated AI" text from Backend
    fetchSimulatedAdvice(regionName, cropBelt, soilHealth, rainfall, yieldForecast, risk);

    // 4. Fetch Satellite Data
    // We use the center of the clicked feature (approx)
    if (e.latlng) {
        fetchSatelliteHealth(e.latlng.lat, e.latlng.lng);
    }
}

function fetchSimulatedAdvice(region, crop, soil, rain, yieldVal, risk) {
    // OFFLINE MODE: Generate analysis locally without API
    const container = document.getElementById('ai-text-container');
    
    // Simulate thinking time for effect
    setTimeout(() => {
        const data = generateSimulatedAdvice(region, crop, soil, rain, yieldVal, risk);
        
        let actionsHtml = data.action_steps.map(step => 
            `<div style="margin-bottom:8px; display:flex; align-items:start;">
                <span style="color:#3fb950; margin-right:8px;">✓</span> <span>${step}</span>
             </div>`
        ).join('');

        container.innerHTML = `
            <div class="ai-advisory-text">
                <div style="font-weight:700; margin-bottom:10px; color:#58a6ff;">${data.headline}</div>
                <div style="margin-bottom:15px; color:#c9d1d9;">${data.explanation}</div>
                
                <div style="font-size:0.8rem; color:#8b949e; text-transform:uppercase; margin-bottom:8px;">Mitigation Strategies</div>
                ${actionsHtml}

                <div style="margin-top:15px; border-top:1px solid #30363d; padding-top:10px; font-size:0.85rem; color:#f85149;">
                    <i class="fa fa-exclamation-triangle"></i> ${data.warnings}
                </div>
            </div>
        `;
    }, 600); // 600ms artificial delay for realism
}

// --- OFFLINE AI ENGINE ---
function generateSimulatedAdvice(region, crop, soil, rain, yieldVal, risk) {
    // 1. Templates
    const lowRiskTemplates = [
        "Optimal conditions detected. Focus on maintaining current soil moisture intervals.",
        "Stable growth environment. Recommended to continue standard nutrient scheduling.",
        "Excellent agricultural window. Yield maximization strategies should be prioritized."
    ];
    
    const highRiskTemplates = [
        "Critical environmental stress detected. Immediate irrigation adjustment required.",
        "High volatility in local climate patterns. Protective measures advised for crop stability.",
        "Risk threshold exceeded. Suggest implementing drought-resistant protocols immediately."
    ];

    // 2. Logic
    let headline, explanation, warnings;
    let actions = [];

    if (risk === 'High') {
        headline = `CRITICAL ALERT: ${crop} Yield at Risk`;
        explanation = highRiskTemplates[Math.floor(Math.random() * highRiskTemplates.length)];
        warnings = "Severe yield reduction likely without intervention.";
        actions = [
            `Increase irrigation frequency for ${crop} immediately.`,
            "Apply stress-relief biostimulants.",
            "Monitor local pest outbreaks due to stress."
        ];
    } else if (risk === 'Medium') {
        headline = `Moderate Advisory for ${region}`;
        explanation = "Conditions are acceptable but showing signs of fluctuation.";
        warnings = "Watch for sudden temperature drops in the coming week.";
        actions = [
            "Optimize Nitrogen inputs for current soil capability.",
            "Schedule preventive fungicide application.",
            "Review drainage systems."
        ];
    } else {
        headline = `Optimal Growth Configured for ${crop}`;
        explanation = lowRiskTemplates[Math.floor(Math.random() * lowRiskTemplates.length)];
        warnings = "No immediate threats. Maintain surveillance.";
        actions = [
            "Maximize harvest logistics planning.",
            "Consider late-stage nutrient boost.",
            "Upload crop status to central market database."
        ];
    }

    // Dynamic injections based on params
    if (soil < 50) {
        actions.push("URGENT: Soil organic matter depletion detected. Add compost.");
    }
    if (rain < 400 && crop === 'Rice') {
        warnings += " Rainfall insufficient for water-intensive Rice cultivation.";
    }

    return {
        headline: headline,
        explanation: explanation,
        action_steps: actions,
        warnings: warnings
    };
}

function getColorForCrop(crop) {
    if (crop === 'Rice') return '#2ea043'; // Green
    if (crop === 'Wheat') return '#dbab09'; // Gold
    if (crop === 'Maize') return '#d29922'; // Yellow
    if (crop === 'Coffee') return '#8b4500'; // Brown
    if (crop === 'Cotton') return '#ffffff'; // White
    return '#58a6ff'; // Blue
}

function getRiskColor(risk) {
    if (risk === 'High') return '#f85149';
    if (risk === 'Medium') return '#d29922';
    return '#3fb950';
}

function fetchSatelliteHealth(lat, lon) {
    fetch(`/api/satellite-health?lat=${lat}&lon=${lon}`)
    .then(response => response.json())
    .then(data => {
        const loading = document.getElementById('ndvi-loading');
        const content = document.getElementById('ndvi-content');
        const valDiv = document.getElementById('ndvi-value');
        const statusDiv = document.getElementById('ndvi-status');

        if (data.status === 'success' && loading && content) {
            loading.style.display = 'none';
            content.style.display = 'block';
            
            // Fix: Correct data path (data.data.ndvi instead of data.data.data.ndvi)
            // The API returns {status: "success", data: {ndvi: ..., status: ...}}
            const ndviData = data.data; 
            
            valDiv.innerText = ndviData.ndvi;
            statusDiv.innerText = ndviData.status;
            
            // Dynamic Color
            if(ndviData.ndvi > 0.6) valDiv.style.color = '#3fb950'; // Green
            else if(ndviData.ndvi < 0.4) valDiv.style.color = '#f85149'; // Red
            else valDiv.style.color = '#d29922'; // Orange
        }
    })
    .catch(err => {
        console.error("Satellite Scan Error:", err);
        const loading = document.getElementById('ndvi-loading');
        if(loading) loading.innerHTML = '<span style="color:#f85149">Signal Lost</span>';
    });
}

function correctName(name) {
    // Correction map for potential non-English names if they appear
    const corrections = {
        'Afrika': 'Africa',
        'Amerika': 'America',
        'North America': 'North America',
        'South America': 'South America', 
        'Asien': 'Asia',
        'Europa': 'Europe',
        'Australien': 'Australia',
        'Antarktis': 'Antarctica',
        'Saudi Arabia': 'Saudi Arabia', // Ensure English
        'China': 'China',
        'India': 'India',
        'Brasil': 'Brazil',
        'Russia': 'Russia'
    };
    return corrections[name] || name;
}
