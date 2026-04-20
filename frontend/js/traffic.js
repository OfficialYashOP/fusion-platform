/**
 * Traffic Congestion Prediction Dashboard — Frontend Logic
 * Handles map with heatmap overlay, CCTV cameras, road segments,
 * prediction timeline, and YOLO detection modal.
 */

const API = '';  // same-origin

// ── State ──────────────────────────────────────────────────────────
let cameras = [];
let segments = [];
let predictions = [];
let map;
let cameraMarkers = [];
let segmentLines = [];
let heatLayer = null;
let predictionMarkers = [];

// Layer visibility
const layerVisible = { cameras: true, segments: true, heatmap: true, predictions: false };

// ── Colour helpers ─────────────────────────────────────────────────
const LEVEL_COLORS = {
    1: '#51cf66', 2: '#a9e34b', 3: '#ffbe0b', 4: '#ff922b', 5: '#ff6b6b'
};
const LEVEL_NAMES = {
    1: 'Free Flow', 2: 'Light', 3: 'Moderate', 4: 'Heavy', 5: 'Standstill'
};

function dotClass(level) { return `dot-${level}`; }

// ── Map Init ───────────────────────────────────────────────────────
function initMap() {
    map = L.map('map', {
        center: [28.6139, 77.2090],
        zoom: 11,
        zoomControl: false,
    });

    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://carto.com/">CARTO</a>',
        maxZoom: 19,
    }).addTo(map);

    L.control.zoom({ position: 'bottomleft' }).addTo(map);
}

// ── Camera Markers ─────────────────────────────────────────────────
function renderCameras() {
    cameraMarkers.forEach(m => map.removeLayer(m));
    cameraMarkers = [];

    if (!layerVisible.cameras) return;

    cameras.forEach(cam => {
        const isOnline = cam.status === 'ONLINE';
        const hasAnomaly = cam.anomaly_detected;
        const color = hasAnomaly ? '#ff6b6b' : (isOnline ? '#00e5ff' : '#4a5a74');

        const icon = L.divIcon({
            className: '',
            html: `
                <div style="position:relative;">
                    <div style="
                        width:20px;height:20px;border-radius:4px;
                        background:${color}22;
                        border:2px solid ${color};
                        display:flex;align-items:center;justify-content:center;
                        font-size:10px;
                        box-shadow:0 0 ${hasAnomaly ? '14' : '8'}px ${color}55;
                    ">📹</div>
                    ${hasAnomaly ? '<div style="position:absolute;top:-4px;right:-4px;width:8px;height:8px;border-radius:50%;background:#ff6b6b;animation:pulse-badge 1.5s infinite;"></div>' : ''}
                </div>
            `,
            iconSize: [20, 20],
            iconAnchor: [10, 10],
            popupAnchor: [0, -14],
        });

        const m = L.marker([cam.latitude, cam.longitude], { icon });
        m.bindPopup(cameraPopupHTML(cam), { maxWidth: 280, minWidth: 220 });
        m.on('mouseover', function() { this.openPopup(); });
        m.addTo(map);
        cameraMarkers.push(m);
    });
}

function cameraPopupHTML(cam) {
    const statusColor = cam.status === 'ONLINE' ? '#51cf66' : '#ff6b6b';
    const anomalyHTML = cam.anomaly_detected
        ? `<div style="margin-top:0.5rem;padding:0.4rem 0.6rem;background:rgba(255,107,107,0.12);border-radius:4px;border:1px solid rgba(255,107,107,0.25);font-size:0.75rem;color:#ff6b6b;">
             ⚠ ${cam.anomaly_type}
           </div>`
        : '';
    return `
        <div class="popup-card">
            <div style="height:80px;background:#0f1f3a;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:2rem;margin-bottom:0.6rem;position:relative;">
                📹
                <div style="position:absolute;top:6px;left:8px;display:flex;align-items:center;gap:4px;font-size:0.6rem;font-weight:700;color:${statusColor};">
                    <span style="width:6px;height:6px;border-radius:50%;background:${statusColor};display:inline-block;${cam.status==='ONLINE'?'animation:blink-live 1.5s infinite;':''}"></span>
                    ${cam.status}
                </div>
            </div>
            <div class="popup-title">${cam.name}</div>
            <div class="popup-meta">
                <strong>Vehicles:</strong> ${cam.vehicle_count} | <strong>Flow:</strong> ${cam.flow_rate} v/min<br/>
                <strong>Coords:</strong> ${cam.latitude.toFixed(4)}, ${cam.longitude.toFixed(4)}
            </div>
            ${anomalyHTML}
            <button onclick="openYoloModal('${cam.id}')" style="
                margin-top:0.6rem;width:100%;padding:0.4rem;border-radius:4px;
                background:rgba(0,229,255,0.1);border:1px solid rgba(0,229,255,0.25);
                color:#00e5ff;font-weight:600;font-size:0.75rem;cursor:pointer;
                font-family:'Inter',sans-serif;
            ">🤖 Run YOLO Detection</button>
        </div>
    `;
}

// ── Road Segments ──────────────────────────────────────────────────
function renderSegments() {
    segmentLines.forEach(l => map.removeLayer(l));
    segmentLines = [];

    if (!layerVisible.segments) return;

    segments.forEach(seg => {
        const color = LEVEL_COLORS[seg.congestion_level] || '#51cf66';
        const weight = seg.congestion_level >= 4 ? 5 : 3;

        const line = L.polyline(
            [[seg.start_lat, seg.start_lng], [seg.end_lat, seg.end_lng]],
            { color, weight, opacity: 0.8, dashArray: seg.congestion_level >= 4 ? null : '8 4' }
        );
        line.bindPopup(`
            <div class="popup-card">
                <div class="popup-title">🛣️ ${seg.name}</div>
                <div class="popup-meta">
                    <strong>Speed:</strong> ${seg.current_speed_kmh} / ${seg.free_flow_speed_kmh} km/h<br/>
                    <strong>Level:</strong> <span style="color:${color};font-weight:700;">${LEVEL_NAMES[seg.congestion_level]}</span><br/>
                    <strong>GPS Speed:</strong> ${seg.google_maps_speed} km/h<br/>
                    <strong>CCTV Density:</strong> ${seg.cctv_vehicle_density}%<br/>
                    <strong>Fusion Confidence:</strong> ${(seg.fusion_confidence * 100).toFixed(0)}%
                </div>
            </div>
        `, { maxWidth: 260 });
        line.addTo(map);
        segmentLines.push(line);
    });
}

// ── Heatmap ────────────────────────────────────────────────────────
function renderHeatmap() {
    if (heatLayer) map.removeLayer(heatLayer);
    heatLayer = null;

    if (!layerVisible.heatmap) return;

    const points = cameras
        .filter(c => c.status === 'ONLINE')
        .map(c => [c.latitude, c.longitude, c.vehicle_count / 120]);

    // Add segment midpoints
    segments.forEach(seg => {
        const midLat = (seg.start_lat + seg.end_lat) / 2;
        const midLng = (seg.start_lng + seg.end_lng) / 2;
        const intensity = seg.congestion_level / 5;
        points.push([midLat, midLng, intensity]);
    });

    if (points.length) {
        heatLayer = L.heatLayer(points, {
            radius: 35,
            blur: 25,
            maxZoom: 14,
            gradient: {
                0.2: '#51cf66',
                0.4: '#a9e34b',
                0.6: '#ffbe0b',
                0.8: '#ff922b',
                1.0: '#ff6b6b',
            },
        }).addTo(map);
    }
}

// ── Prediction Markers ─────────────────────────────────────────────
function renderPredictions() {
    predictionMarkers.forEach(m => map.removeLayer(m));
    predictionMarkers = [];

    if (!layerVisible.predictions) return;

    predictions.forEach(pred => {
        const worstLevel = Math.max(pred.predicted_level_15min, pred.predicted_level_30min, pred.predicted_level_45min);
        const color = LEVEL_COLORS[worstLevel];

        const icon = L.divIcon({
            className: '',
            html: `
                <div style="
                    width:26px;height:26px;border-radius:50%;
                    background:${color}33;border:2px solid ${color};
                    display:flex;align-items:center;justify-content:center;
                    font-size:11px;font-weight:800;color:${color};
                    font-family:'JetBrains Mono',monospace;
                    box-shadow:0 0 16px ${color}44;
                ">${worstLevel}</div>
            `,
            iconSize: [26, 26],
            iconAnchor: [13, 13],
        });

        const m = L.marker([pred.latitude, pred.longitude], { icon });
        m.bindPopup(`
            <div class="popup-card">
                <div class="popup-title">🧠 ${pred.zone_name}</div>
                <div style="display:flex;gap:4px;align-items:center;margin:0.5rem 0;">
                    <span class="pred-dot ${dotClass(pred.current_level)}" style="width:22px;height:22px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:0.65rem;font-weight:800;">${pred.current_level}</span>
                    <span style="color:#4a5a74;font-size:0.6rem;">→</span>
                    <span class="pred-dot ${dotClass(pred.predicted_level_15min)}" style="width:22px;height:22px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:0.65rem;font-weight:800;">${pred.predicted_level_15min}</span>
                    <span style="color:#4a5a74;font-size:0.6rem;">→</span>
                    <span class="pred-dot ${dotClass(pred.predicted_level_30min)}" style="width:22px;height:22px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:0.65rem;font-weight:800;">${pred.predicted_level_30min}</span>
                    <span style="color:#4a5a74;font-size:0.6rem;">→</span>
                    <span class="pred-dot ${dotClass(pred.predicted_level_45min)}" style="width:22px;height:22px;border-radius:50%;display:inline-flex;align-items:center;justify-content:center;font-size:0.65rem;font-weight:800;">${pred.predicted_level_45min}</span>
                </div>
                <div class="popup-meta">
                    <strong>Now → +15 → +30 → +45 min</strong><br/>
                    <strong>Standstill Probability:</strong> <span style="color:${pred.probability_standstill > 60 ? '#ff6b6b' : '#ffbe0b'};font-weight:700;">${pred.probability_standstill}%</span><br/>
                    <strong>Factors:</strong> ${pred.contributing_factors.join(', ')}
                </div>
            </div>
        `, { maxWidth: 300 });
        m.addTo(map);
        predictionMarkers.push(m);
    });
}

// ── Bottom Panel: CCTV Cards ───────────────────────────────────────
function renderCCTVCards() {
    const container = document.getElementById('sectionCctv');
    container.innerHTML = cameras.map(cam => {
        const statusColor = cam.status === 'ONLINE' ? '#51cf66' : '#ff6b6b';
        const anomalyTag = cam.anomaly_detected
            ? `<div style="color:#ff6b6b;font-size:0.65rem;margin-top:0.2rem;">⚠ ${cam.anomaly_type}</div>`
            : '';
        return `
            <div class="cctv-card" onclick="flyToCamera('${cam.id}')" id="cctv-${cam.id}">
                <div class="cctv-preview">
                    📹
                    <div class="cctv-overlay">
                        <span style="width:6px;height:6px;border-radius:50%;background:${statusColor};display:inline-block;${cam.status==='ONLINE'?'animation:blink-live 1.5s infinite;':''}"></span>
                        ${cam.status}
                    </div>
                </div>
                <div class="cctv-info">
                    <div class="cctv-name">${cam.name}</div>
                    <div class="cctv-stats">
                        🚗 ${cam.vehicle_count} vehicles &nbsp;|&nbsp; ⟳ ${cam.flow_rate} v/min
                    </div>
                    ${anomalyTag}
                </div>
            </div>
        `;
    }).join('');
}

// ── Bottom Panel: Prediction Cards ─────────────────────────────────
function renderPredictionCards() {
    const container = document.getElementById('sectionPredictions');
    container.innerHTML = predictions.map(pred => `
        <div class="card pred-card" id="pred-${pred.id}">
            <div class="pred-zone">${pred.zone_name}</div>
            <div class="pred-timeline">
                <div class="pred-dot ${dotClass(pred.current_level)}">${pred.current_level}</div>
                <div class="pred-arrow">→</div>
                <div class="pred-dot ${dotClass(pred.predicted_level_15min)}">${pred.predicted_level_15min}</div>
                <div class="pred-arrow">→</div>
                <div class="pred-dot ${dotClass(pred.predicted_level_30min)}">${pred.predicted_level_30min}</div>
                <div class="pred-arrow">→</div>
                <div class="pred-dot ${dotClass(pred.predicted_level_45min)}">${pred.predicted_level_45min}</div>
            </div>
            <div style="font-size:0.6rem;color:#4a5a74;margin-bottom:0.3rem;">Now → +15 → +30 → +45</div>
            <div class="pred-prob" style="color:${pred.probability_standstill > 60 ? '#ff6b6b' : '#ffbe0b'};">
                Standstill: <strong>${pred.probability_standstill}%</strong>
            </div>
        </div>
    `).join('');
}

// ── Bottom Panel: Segment Cards ────────────────────────────────────
function renderSegmentCards() {
    const container = document.getElementById('sectionSegments');
    container.innerHTML = segments.map(seg => {
        const color = LEVEL_COLORS[seg.congestion_level];
        const speedPct = Math.round((seg.current_speed_kmh / seg.free_flow_speed_kmh) * 100);
        return `
            <div class="card pred-card" style="width:240px;text-align:left;" id="seg-${seg.id}">
                <div class="pred-zone" style="font-size:0.8rem;margin-bottom:0.4rem;">🛣️ ${seg.name}</div>
                <div style="display:flex;align-items:baseline;gap:0.3rem;margin-bottom:0.4rem;">
                    <span style="font-size:1.3rem;font-weight:800;font-family:'JetBrains Mono',monospace;color:${color};">${seg.current_speed_kmh}</span>
                    <span style="font-size:0.7rem;color:#4a5a74;">/ ${seg.free_flow_speed_kmh} km/h</span>
                </div>
                <div class="progress-bar" style="margin-bottom:0.4rem;">
                    <div class="fill" style="width:${speedPct}%;background:${color};"></div>
                </div>
                <div style="font-size:0.68rem;color:#8899b4;">
                    Level: <span style="color:${color};font-weight:700;">${LEVEL_NAMES[seg.congestion_level]}</span> &nbsp;|&nbsp;
                    Confidence: ${(seg.fusion_confidence * 100).toFixed(0)}%
                </div>
            </div>
        `;
    }).join('');
}

// ── Fly to Camera ──────────────────────────────────────────────────
window.flyToCamera = function(camId) {
    const cam = cameras.find(c => c.id === camId);
    if (cam) {
        map.flyTo([cam.latitude, cam.longitude], 14, { duration: 1 });
        const idx = cameraMarkers.findIndex((m) => {
            const ll = m.getLatLng();
            return Math.abs(ll.lat - cam.latitude) < 0.0001;
        });
        if (idx >= 0) cameraMarkers[idx].openPopup();
    }
};

// ── YOLO Modal ─────────────────────────────────────────────────────
window.openYoloModal = async function(camId) {
    const modal = document.getElementById('yoloModal');
    const content = document.getElementById('yoloContent');
    const title = document.getElementById('yoloTitle');

    content.innerHTML = '<p style="color:var(--text-secondary);">Running YOLOv8 inference...</p>';
    modal.classList.add('show');

    try {
        const res = await fetch(`${API}/api/traffic/cameras/${camId}/yolo`);
        const data = await res.json();

        title.textContent = `🤖 YOLOv8 — ${data.camera_name}`;

        const maxVehicles = Math.max(
            data.detections.cars, data.detections.trucks, data.detections.buses,
            data.detections.two_wheelers, data.detections.auto_rickshaws, 1
        );

        const bars = [
            { label: '🚗 Cars',          count: data.detections.cars,           color: '#3d8bfd' },
            { label: '🚛 Trucks',        count: data.detections.trucks,         color: '#ff922b' },
            { label: '🚌 Buses',         count: data.detections.buses,          color: '#845ef7' },
            { label: '🏍️ Two-Wheelers', count: data.detections.two_wheelers,   color: '#51cf66' },
            { label: '🛺 Auto-Rick.',    count: data.detections.auto_rickshaws, color: '#ffbe0b' },
        ];

        const anomalyHTML = data.anomaly_detected
            ? `<div style="margin-top:1rem;padding:0.6rem 0.8rem;background:rgba(255,107,107,0.12);border-radius:6px;border:1px solid rgba(255,107,107,0.25);">
                 <span style="color:#ff6b6b;font-weight:700;font-size:0.82rem;">⚠ Anomaly Detected</span>
                 <div style="color:#ff6b6b;font-size:0.78rem;margin-top:0.2rem;">${data.anomaly_type}</div>
               </div>`
            : '';

        content.innerHTML = `
            <div class="yolo-result">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem;">
                    <div>
                        <div style="font-size:0.72rem;color:var(--text-muted);">TOTAL VEHICLES</div>
                        <div style="font-size:1.8rem;font-weight:800;font-family:'JetBrains Mono',monospace;color:var(--accent-cyan);">${data.total_vehicles}</div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:0.72rem;color:var(--text-muted);">DENSITY</div>
                        <div style="font-size:1.8rem;font-weight:800;font-family:'JetBrains Mono',monospace;color:${data.density_percent > 70 ? '#ff6b6b' : '#ffbe0b'};">${data.density_percent}%</div>
                    </div>
                </div>
                ${bars.map(b => `
                    <div class="yolo-bar">
                        <div class="yolo-bar-label">${b.label}</div>
                        <div class="yolo-bar-track">
                            <div class="yolo-bar-fill" style="width:${(b.count / maxVehicles) * 100}%;background:${b.color};"></div>
                        </div>
                        <div class="yolo-bar-val" style="color:${b.color};">${b.count}</div>
                    </div>
                `).join('')}
            </div>
            <div style="margin-top:0.75rem;font-size:0.7rem;color:var(--text-muted);display:flex;justify-content:space-between;">
                <span>Model: ${data.model}</span>
                <span>Inference: ${data.inference_ms}ms</span>
            </div>
            ${anomalyHTML}
        `;
    } catch (e) {
        content.innerHTML = '<p style="color:#ff6b6b;">Failed to run detection.</p>';
    }
};

// ── Stats ──────────────────────────────────────────────────────────
function updateStats(stats) {
    document.getElementById('statCameras').textContent = stats.total_cameras;
    document.getElementById('statOnline').textContent = stats.cameras_online;
    document.getElementById('statCongested').textContent = stats.segments_congested;
    document.getElementById('statAnomalies').textContent = stats.active_anomalies;
    document.getElementById('statAvgSpeed').textContent = stats.avg_city_speed_kmh;
}

// ── Toast ──────────────────────────────────────────────────────────
function showToast(msg, type = 'info') {
    const container = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const icons = { success: '✓', error: '✕', info: 'ℹ' };
    toast.innerHTML = `<span>${icons[type] || 'ℹ'}</span> ${msg}`;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

// ── API Calls ──────────────────────────────────────────────────────
async function fetchAll() {
    try {
        const [camRes, segRes, predRes, statsRes] = await Promise.all([
            fetch(`${API}/api/traffic/cameras`),
            fetch(`${API}/api/traffic/segments`),
            fetch(`${API}/api/traffic/predictions`),
            fetch(`${API}/api/traffic/stats`),
        ]);
        cameras = await camRes.json();
        segments = await segRes.json();
        predictions = await predRes.json();
        const stats = await statsRes.json();

        updateStats(stats);
        renderCameras();
        renderSegments();
        renderHeatmap();
        renderPredictions();
        renderCCTVCards();
        renderPredictionCards();
        renderSegmentCards();
    } catch (e) {
        showToast('Failed to fetch traffic data', 'error');
    }
}

// ── Layer Controls ─────────────────────────────────────────────────
function setupLayerControls() {
    document.querySelectorAll('.layer-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const layer = btn.dataset.layer;
            layerVisible[layer] = !layerVisible[layer];
            btn.classList.toggle('active');

            if (layer === 'cameras') renderCameras();
            else if (layer === 'segments') renderSegments();
            else if (layer === 'heatmap') renderHeatmap();
            else if (layer === 'predictions') renderPredictions();
        });
    });
}

// ── Panel Tabs ─────────────────────────────────────────────────────
function setupPanelTabs() {
    document.querySelectorAll('.panel-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.panel-tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.panel-section').forEach(s => s.classList.remove('active'));
            tab.classList.add('active');
            const panel = tab.dataset.panel;
            const sectionMap = { cctv: 'sectionCctv', predictions: 'sectionPredictions', segments: 'sectionSegments' };
            document.getElementById(sectionMap[panel]).classList.add('active');
        });
    });
}

// ── Panel Toggle ───────────────────────────────────────────────────
function setupPanelToggle() {
    const panel = document.getElementById('bottomPanel');
    const mapWrap = document.getElementById('mapWrap');
    const btn = document.getElementById('btnTogglePanel');

    btn.addEventListener('click', () => {
        panel.classList.toggle('collapsed');
        mapWrap.classList.toggle('panel-collapsed');
        btn.textContent = panel.classList.contains('collapsed') ? '▴' : '▾';
        setTimeout(() => map.invalidateSize(), 450);
    });
}

// ── Init ───────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initMap();
    setupLayerControls();
    setupPanelTabs();
    setupPanelToggle();

    fetchAll();

    // YOLO modal close
    document.getElementById('btnCloseYolo').addEventListener('click', () => {
        document.getElementById('yoloModal').classList.remove('show');
    });
    document.getElementById('yoloModal').addEventListener('click', e => {
        if (e.target.id === 'yoloModal') document.getElementById('yoloModal').classList.remove('show');
    });

    // Refresh
    document.getElementById('btnRefreshTraffic').addEventListener('click', async () => {
        showToast('Refreshing traffic data...', 'info');
        try {
            await fetch(`${API}/api/traffic/refresh`, { method: 'POST' });
            await fetchAll();
            showToast('Traffic data refreshed', 'success');
        } catch (e) {
            showToast('Refresh failed', 'error');
        }
    });
});
