/**
 * Intelligence Fusion Dashboard — Frontend Logic
 * Handles map rendering, data fetching, filtering, uploads, and sidebar feed.
 */

const API = '';  // same-origin

// ── State ──────────────────────────────────────────────────────────
let allPoints = [];
let markers = [];
let map;
let activeFilter = 'ALL';

// ── Colour & icon helpers ──────────────────────────────────────────
const THREAT_COLORS = { LOW: '#51cf66', MEDIUM: '#ffbe0b', HIGH: '#ff922b', CRITICAL: '#ff6b6b' };
const TYPE_COLORS   = { OSINT: '#3d8bfd', HUMINT: '#845ef7', IMINT: '#00e5ff' };
const TYPE_ICONS    = { OSINT: '🌐', HUMINT: '👤', IMINT: '🛰️' };

function threatBadgeClass(level) {
    return `badge badge-${level.toLowerCase()}`;
}
function typeBadgeClass(type) {
    return `badge badge-${type.toLowerCase()}`;
}

function markerIcon(point) {
    const color = TYPE_COLORS[point.intel_type] || '#00e5ff';
    const borderColor = THREAT_COLORS[point.threat_level] || '#51cf66';
    const isCritical = point.threat_level === 'CRITICAL';
    return L.divIcon({
        className: '',
        html: `
            <div style="
                width:16px;height:16px;border-radius:50%;
                background:${color};
                border:3px solid ${borderColor};
                box-shadow:0 0 ${isCritical ? '12' : '6'}px ${color}44;
                ${isCritical ? 'animation: pulse-badge 1.5s infinite;' : ''}
            "></div>
        `,
        iconSize: [16, 16],
        iconAnchor: [8, 8],
        popupAnchor: [0, -12],
    });
}

// ── Popup HTML ─────────────────────────────────────────────────────
function popupHTML(p) {
    const img = p.image_url
        ? `<img src="${p.image_url}" alt="${p.title}" onerror="this.style.display='none'" />`
        : '';
    const verifiedBadge = p.verified ? '<span style="color:#51cf66;font-size:0.7rem;">✓ Verified</span>' : '<span style="color:#ffbe0b;font-size:0.7rem;">⏳ Pending</span>';
    return `
        <div class="popup-card">
            ${img}
            <div class="popup-title">${p.title}</div>
            <div style="display:flex;gap:0.4rem;margin-bottom:0.4rem;">
                <span class="${typeBadgeClass(p.intel_type)}">${p.intel_type}</span>
                <span class="${threatBadgeClass(p.threat_level)}">${p.threat_level}</span>
                ${verifiedBadge}
            </div>
            <div class="popup-meta">
                <div>${p.description}</div>
                <div style="margin-top:0.4rem;">
                    <strong>Source:</strong> ${p.source}<br/>
                    <strong>Time:</strong> ${new Date(p.timestamp).toLocaleString()}<br/>
                    <strong>Coords:</strong> ${p.latitude.toFixed(4)}, ${p.longitude.toFixed(4)}
                </div>
            </div>
        </div>
    `;
}

// ── Map Init ───────────────────────────────────────────────────────
function initMap() {
    map = L.map('map', {
        center: [28.6139, 77.2090],
        zoom: 11,
        zoomControl: false,
    });

    // Dark terrain tiles
    L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; <a href="https://carto.com/">CARTO</a>',
        maxZoom: 19,
    }).addTo(map);

    L.control.zoom({ position: 'bottomleft' }).addTo(map);
}

// ── Render Markers ─────────────────────────────────────────────────
function renderMarkers(points) {
    // Clear existing
    markers.forEach(m => map.removeLayer(m));
    markers = [];

    points.forEach(p => {
        const m = L.marker([p.latitude, p.longitude], { icon: markerIcon(p) });
        m.bindPopup(popupHTML(p), { maxWidth: 300, minWidth: 240 });

        // Hover to open popup (desktop)
        m.on('mouseover', function() { this.openPopup(); });

        m.addTo(map);
        markers.push(m);
    });
}

// ── Filter ─────────────────────────────────────────────────────────
function applyFilter() {
    let filtered = allPoints;
    if (activeFilter === 'CRITICAL') {
        filtered = allPoints.filter(p => p.threat_level === 'CRITICAL');
    } else if (activeFilter !== 'ALL') {
        filtered = allPoints.filter(p => p.intel_type === activeFilter);
    }
    renderMarkers(filtered);
    renderFeed(filtered);
}

// ── Sidebar Feed ───────────────────────────────────────────────────
function renderFeed(points) {
    const container = document.getElementById('feedContainer');
    // Sort by timestamp descending
    const sorted = [...points].sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
    container.innerHTML = sorted.map(p => `
        <div class="feed-item" data-id="${p.id}" id="feed-${p.id}">
            <div class="feed-title">${TYPE_ICONS[p.intel_type]} ${p.title}</div>
            <div class="feed-meta">
                <span class="${typeBadgeClass(p.intel_type)}">${p.intel_type}</span>
                <span class="${threatBadgeClass(p.threat_level)}">${p.threat_level}</span>
                <span>${timeAgo(p.timestamp)}</span>
            </div>
        </div>
    `).join('');

    // Click on feed item → fly to marker
    container.querySelectorAll('.feed-item').forEach(el => {
        el.addEventListener('click', () => {
            const id = el.dataset.id;
            const point = allPoints.find(p => p.id === id);
            if (point) {
                map.flyTo([point.latitude, point.longitude], 14, { duration: 1 });
                const idx = markers.findIndex((m, i) => {
                    const ll = m.getLatLng();
                    return Math.abs(ll.lat - point.latitude) < 0.0001 && Math.abs(ll.lng - point.longitude) < 0.0001;
                });
                if (idx >= 0) markers[idx].openPopup();
            }
        });
    });
}

function timeAgo(ts) {
    const diff = Date.now() - new Date(ts).getTime();
    const mins = Math.floor(diff / 60000);
    if (mins < 60) return `${mins}m ago`;
    const hrs = Math.floor(mins / 60);
    if (hrs < 24) return `${hrs}h ago`;
    return `${Math.floor(hrs / 24)}d ago`;
}

// ── Stats ──────────────────────────────────────────────────────────
function updateStats(stats) {
    document.getElementById('statTotal').textContent = stats.total_points;
    document.getElementById('statOsint').textContent = stats.osint_count;
    document.getElementById('statHumint').textContent = stats.humint_count;
    document.getElementById('statImint').textContent = stats.imint_count;
    document.getElementById('statCritical').textContent = stats.critical_alerts;
}

// ── API Calls ──────────────────────────────────────────────────────
async function fetchPoints() {
    try {
        const res = await fetch(`${API}/api/intelligence/points`);
        allPoints = await res.json();
        applyFilter();
    } catch (e) {
        showToast('Failed to fetch intelligence data', 'error');
    }
}

async function fetchStats() {
    try {
        const res = await fetch(`${API}/api/intelligence/stats`);
        const stats = await res.json();
        updateStats(stats);
    } catch (e) { /* silent */ }
}

async function uploadFile(endpoint, formData) {
    try {
        const res = await fetch(`${API}${endpoint}`, { method: 'POST', body: formData });
        const data = await res.json();
        if (data.success) {
            showToast(data.message, 'success');
            await fetchPoints();
            await fetchStats();
        } else {
            showToast(data.detail || 'Upload failed', 'error');
        }
    } catch (e) {
        showToast('Upload failed: ' + e.message, 'error');
    }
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

// ── Upload Modal Logic ─────────────────────────────────────────────
function setupUploadModal() {
    const modal = document.getElementById('uploadModal');
    const fab = document.getElementById('fabUpload');
    const closeBtn = document.getElementById('btnCloseModal');

    fab.addEventListener('click', () => modal.classList.add('show'));
    closeBtn.addEventListener('click', () => modal.classList.remove('show'));
    modal.addEventListener('click', e => { if (e.target === modal) modal.classList.remove('show'); });

    // Tab switching
    document.querySelectorAll('.upload-tab').forEach(tab => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.upload-tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.upload-panel').forEach(p => p.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(`panel${capitalize(tab.dataset.tab)}`).classList.add('active');
        });
    });

    // Drop zones and file selection
    setupDropZone('dropJson', 'inputJson', 'selectedJson');
    setupDropZone('dropCsv', 'inputCsv', 'selectedCsv');
    setupDropZone('dropImage', 'inputImage', 'selectedImage');

    // Upload buttons
    document.getElementById('btnUploadJson').addEventListener('click', () => {
        const file = document.getElementById('inputJson').files[0];
        if (!file) return showToast('Select a JSON file first', 'error');
        const fd = new FormData();
        fd.append('file', file);
        uploadFile('/api/intelligence/upload/json', fd);
        modal.classList.remove('show');
    });

    document.getElementById('btnUploadCsv').addEventListener('click', () => {
        const file = document.getElementById('inputCsv').files[0];
        if (!file) return showToast('Select a CSV file first', 'error');
        const fd = new FormData();
        fd.append('file', file);
        uploadFile('/api/intelligence/upload/csv', fd);
        modal.classList.remove('show');
    });

    document.getElementById('btnUploadImage').addEventListener('click', () => {
        const file = document.getElementById('inputImage').files[0];
        if (!file) return showToast('Select an image first', 'error');
        const fd = new FormData();
        fd.append('file', file);
        fd.append('latitude', document.getElementById('imgLat').value);
        fd.append('longitude', document.getElementById('imgLng').value);
        fd.append('title', document.getElementById('imgTitle').value);
        uploadFile('/api/intelligence/upload/image', fd);
        modal.classList.remove('show');
    });
}

function setupDropZone(zoneId, inputId, selectedId) {
    const zone = document.getElementById(zoneId);
    const input = document.getElementById(inputId);
    const selected = document.getElementById(selectedId);

    zone.addEventListener('click', () => input.click());
    zone.addEventListener('dragover', e => { e.preventDefault(); zone.classList.add('dragover'); });
    zone.addEventListener('dragleave', () => zone.classList.remove('dragover'));
    zone.addEventListener('drop', e => {
        e.preventDefault();
        zone.classList.remove('dragover');
        if (e.dataTransfer.files.length) {
            input.files = e.dataTransfer.files;
            selected.textContent = `Selected: ${e.dataTransfer.files[0].name}`;
        }
    });
    input.addEventListener('change', () => {
        if (input.files.length) selected.textContent = `Selected: ${input.files[0].name}`;
    });
}

function capitalize(s) { return s.charAt(0).toUpperCase() + s.slice(1); }

// ── Sidebar Toggle ─────────────────────────────────────────────────
function setupSidebar() {
    const sidebar = document.getElementById('sidebar');
    const toggle = document.getElementById('sidebarToggle');
    const mapWrap = document.getElementById('mapWrap');
    const fab = document.getElementById('fabUpload');

    toggle.addEventListener('click', () => {
        sidebar.classList.toggle('collapsed');
        toggle.classList.toggle('shifted');
        mapWrap.classList.toggle('sidebar-open');
        toggle.textContent = sidebar.classList.contains('collapsed') ? '▸' : '◂';
        fab.style.right = sidebar.classList.contains('collapsed') ? '2rem' : '400px';
        setTimeout(() => map.invalidateSize(), 450);
    });
}

// ── Filter Buttons ─────────────────────────────────────────────────
function setupFilters() {
    document.querySelectorAll('.filter-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            activeFilter = btn.dataset.filter;
            applyFilter();
        });
    });
}

// ── Init ───────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initMap();
    setupSidebar();
    setupFilters();
    setupUploadModal();

    fetchPoints();
    fetchStats();

    document.getElementById('btnRefresh').addEventListener('click', () => {
        fetchPoints();
        fetchStats();
        showToast('Data refreshed', 'info');
    });
});
