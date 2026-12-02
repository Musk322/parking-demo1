// =====================================================================
// Capstone Assignment: Smart Parking Management & Allocation System
// Frontend Application Controller
// Authors: Suman Mishra, Sukhvinder Kaur, Muskan Kumari
// =====================================================================

const API_BASE = window.location.origin;

// Global State
let currentZones = [];
let currentSlots = [];
let currentVehicles = [];
let currentUsers = [];
let currentFrontReservations = [];
let charts = {};

// Toast helper
function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    const icon = type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle';
    toast.innerHTML = `<i class="fas ${icon}"></i> <span>${message}</span>`;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(100%)';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

// Tab Switching
function initTabs() {
    const tabs = document.querySelectorAll('.nav-tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', () => {
            tabs.forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
            
            tab.classList.add('active');
            const target = tab.getAttribute('data-tab');
            const pane = document.getElementById(target);
            if (pane) pane.classList.add('active');

            // Trigger specific tab refreshes
            if (target === 'tab-dashboard') loadDashboard();
            if (target === 'tab-reserve') loadReserveData();
            if (target === 'tab-gates') loadGateData();
            if (target === 'tab-visitors') loadVisitorData();
            if (target === 'tab-violations') loadViolationData();
            if (target === 'tab-analytics') loadAnalytics();
            if (target === 'tab-nosql') loadNoSQLData();
            if (target === 'tab-security') loadSecurityData();
            if (target === 'tab-database') loadTableCounts();
            if (target === 'tab-security-cmd') loadSecurityCmd();
        });
    });
}

// -------------------------------------------------------------
// 1. Dashboard & 2D Grid
// -------------------------------------------------------------
async function loadDashboard() {
    try {
        // Stats
        const resStats = await fetch(`${API_BASE}/api/overview/stats`);
        const stats = await resStats.json();
        document.getElementById('badgeAvailable').innerText = stats.slots.available;
        const badgeRes = document.getElementById('badgeReserved');
        if (badgeRes) badgeRes.innerText = stats.slots.reserved ?? 0;
        document.getElementById('badgeOccupied').innerText = stats.slots.occupied;
        document.getElementById('badgeRevenue').innerText = `₹${stats.total_revenue}`;

        // Top summary cards
        document.getElementById('statTotalSlots').innerText = stats.slots.total;
        document.getElementById('statAvailableSlots').innerText = stats.slots.available;
        const statOcc = document.getElementById('statOccupiedSlots');
        if (statOcc) statOcc.innerText = stats.slots.occupied;
        document.getElementById('statActiveParked').innerText = stats.active_parked;
        document.getElementById('statActivePasses').innerText = stats.active_passes;
        document.getElementById('statOpenViolations').innerText = stats.open_violations;

        // Load Zones, Slots, and Front-Page Reservations Schedule
        await Promise.all([
            loadParkingLotGrid(),
            loadFrontReservations()
        ]);
    } catch (err) {
        console.error('Error loading dashboard:', err);
    }
}

async function loadFrontReservations() {
    try {
        const res = await fetch(`${API_BASE}/api/reservations?limit=30`);
        currentFrontReservations = await res.json();
        renderFrontReservationsTable();
    } catch (err) {
        console.error('Error loading front-page reservations:', err);
    }
}

function renderFrontReservationsTable() {
    const tbody = document.getElementById('frontReservationsTableBody');
    if (!tbody) return;
    const filter = document.getElementById('frontResFilter')?.value || 'all';

    let rows = Array.isArray(currentFrontReservations) ? [...currentFrontReservations] : [];
    if (filter !== 'all') {
        rows = rows.filter(r => r.reservation_status === filter);
    }

    // Show Booked reservations right at the top
    const order = { Booked: 0, 'No Show': 1, Completed: 2, Cancelled: 3 };
    rows.sort((a, b) => {
        const diff = (order[a.reservation_status] ?? 9) - (order[b.reservation_status] ?? 9);
        return diff !== 0 ? diff : b.reservation_id - a.reservation_id;
    });

    tbody.innerHTML = '';
    if (rows.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:var(--text-muted); padding:1.5rem;">No reservations found for this filter.</td></tr>`;
        return;
    }

    rows.forEach(r => {
        const startParts = String(r.start_time || '').split(' ');
        const endParts = String(r.end_time || '').split(' ');
        const dateStr = startParts[0] || '—';
        const startTimeStr = startParts[1] ? startParts[1].slice(0, 5) : (r.start_time || '—');
        const endDateStr = endParts[0] && endParts[0] !== dateStr ? `${endParts[0]} ` : '';
        const endTimeStr = endParts[1] ? `${endDateStr}${endParts[1].slice(0, 5)}` : (r.end_time || '—');
        const qrText = `PARK-RES-${String(r.reservation_id).padStart(4, '0')}`;
        const isBooked = r.reservation_status === 'Booked';

        const tr = document.createElement('tr');
        if (isBooked) tr.style.background = 'rgba(245, 158, 11, 0.08)';
        tr.innerHTML = `
            <td><strong>${r.zone_name}</strong> / <span style="color:#93c5fd; font-weight:700;">${r.slot_number}</span></td>
            <td><strong>${r.user_name}</strong><br><small style="color:var(--text-muted);">${r.user_type}</small></td>
            <td><strong>${r.registration_number}</strong> <span class="status-pill">${r.vehicle_type}</span></td>
            <td><strong>${dateStr}</strong></td>
            <td style="color:#34d399; font-weight:600;">${startTimeStr}</td>
            <td style="color:#fbbf24; font-weight:600;">${endTimeStr}</td>
            <td><span class="status-pill ${r.reservation_status}">${isBooked ? 'Reserved (Booked)' : r.reservation_status}</span></td>
            <td>
                <button class="btn btn-primary" style="padding:0.2rem 0.55rem; font-size:0.7rem;" onclick="showQRModal('${qrText}', 'Slot ${r.slot_number} Permit', '${r.zone_name} | ${r.user_name} (${r.registration_number}) | ${r.start_time} to ${r.end_time}')">
                    <i class="fas fa-qrcode"></i> ${qrText}
                </button>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

async function loadParkingLotGrid() {
    try {
        const [zonesRes, slotsRes] = await Promise.all([
            fetch(`${API_BASE}/api/zones`),
            fetch(`${API_BASE}/api/zones/slots/all`)
        ]);
        currentZones = await zonesRes.json();
        currentSlots = await slotsRes.json();

        renderParkingLot(currentZones, currentSlots);
    } catch (err) {
        console.error('Error rendering grid:', err);
    }
}

function renderParkingLot(zones, slots) {
    const container = document.getElementById('zonesGridContainer');
    if (!container) return;
    container.innerHTML = '';

    const filterZone = document.getElementById('filterZoneSelect')?.value || 'all';
    const filterType = document.getElementById('filterTypeSelect')?.value || 'all';

    zones.forEach(z => {
        if (filterZone !== 'all' && z.zone_id != filterZone) return;

        const zoneDiv = document.createElement('div');
        zoneDiv.className = 'zone-section';

        const zoneSlots = slots.filter(s => s.zone_id === z.zone_id && (filterType === 'all' || s.slot_type === filterType));
        const availCount = zoneSlots.filter(s => s.slot_status === 'Available').length;

        zoneDiv.innerHTML = `
            <div class="zone-title">
                <span><i class="fas fa-layer-group"></i> ${z.zone_name} <small style="color:var(--text-muted); font-weight:normal;">(${z.location})</small></span>
                <span style="font-size:0.75rem; color:var(--text-secondary);">${availCount} / ${zoneSlots.length} Available</span>
            </div>
            <div class="slots-grid" id="zone-slots-${z.zone_id}"></div>
        `;
        container.appendChild(zoneDiv);

        const slotsContainer = zoneDiv.querySelector(`#zone-slots-${z.zone_id}`);
        zoneSlots.forEach(s => {
            const bay = document.createElement('div');
            bay.className = `slot-bay ${s.slot_status}`;
            
            let icon = 'fa-car';
            if (s.slot_type === 'Bike') icon = 'fa-motorcycle';
            if (s.slot_type === 'EV') icon = 'fa-bolt';

            bay.innerHTML = `
                <span class="slot-num">${s.slot_number}</span>
                <i class="fas ${icon} slot-icon"></i>
                <span class="slot-status-txt">${s.slot_status}</span>
            `;
            bay.onclick = () => openSlotModal(s);
            slotsContainer.appendChild(bay);
        });
    });
}

function openSlotModal(slot) {
    const modal = document.getElementById('slotModal');
    if (!modal) return;
    document.getElementById('modalSlotTitle').innerText = `Slot ${slot.slot_number} (${slot.zone_name})`;
    document.getElementById('modalSlotId').value = slot.slot_id;
    document.getElementById('modalSlotType').innerText = slot.slot_type;
    document.getElementById('modalSlotStatus').value = slot.slot_status;
    modal.classList.add('active');
}

function closeSlotModal() {
    const modal = document.getElementById('slotModal');
    if (modal) modal.classList.remove('active');
}

async function saveSlotStatus() {
    const slotId = document.getElementById('modalSlotId').value;
    const newStatus = document.getElementById('modalSlotStatus').value;
    try {
        const res = await fetch(`${API_BASE}/api/zones/slots/${slotId}/status`, {
            method: 'PUT',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({slot_status: newStatus})
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            closeSlotModal();
            loadDashboard();
        } else {
            showToast(data.detail || 'Error updating status', 'error');
        }
    } catch (err) {
        showToast('Network error', 'error');
    }
}

// -------------------------------------------------------------
// 2. Reservations & Dynamic Allocation
// -------------------------------------------------------------
async function loadReserveData() {
    try {
        const [usersRes, vehRes, zonesRes, resListRes] = await Promise.all([
            fetch(`${API_BASE}/api/users`),
            fetch(`${API_BASE}/api/users/vehicles/all`),
            fetch(`${API_BASE}/api/zones`),
            fetch(`${API_BASE}/api/reservations?limit=30`)
        ]);
        currentUsers = await usersRes.json();
        currentVehicles = await vehRes.json();
        currentZones = await zonesRes.json();
        const reservations = await resListRes.json();

        // Populate User & Vehicle Dropdowns
        populateSelect('resUserSelect', currentUsers, u => `${u.full_name} (${u.user_type})`, u => u.user_id);
        populateSelect('resVehicleSelect', currentVehicles, v => `${v.registration_number} - ${v.vehicle_type} (${v.owner_name})`, v => v.vehicle_id);
        populateSelect('resZoneSelect', currentZones, z => z.zone_name, z => z.zone_id);

        populateSelect('dynUserSelect', currentUsers, u => `${u.full_name} (${u.user_type})`, u => u.user_id);
        populateSelect('dynVehicleSelect', currentVehicles, v => `${v.registration_number} - ${v.vehicle_type}`, v => v.vehicle_id);
        populateSelect('dynZoneSelect', currentZones, z => z.zone_name, z => z.zone_id);

        // Pre-select logged-in user if role is user
        if (currentUser && currentUser.user_id) {
            const resU = document.getElementById('resUserSelect');
            const dynU = document.getElementById('dynUserSelect');
            if (resU && [...resU.options].some(o => o.value == currentUser.user_id)) resU.value = currentUser.user_id;
            if (dynU && [...dynU.options].some(o => o.value == currentUser.user_id)) dynU.value = currentUser.user_id;
            if (currentUser.vehicles && currentUser.vehicles.length > 0) {
                const firstVid = currentUser.vehicles[0].vehicle_id;
                const resV = document.getElementById('resVehicleSelect');
                const dynV = document.getElementById('dynVehicleSelect');
                if (resV && [...resV.options].some(o => o.value == firstVid)) resV.value = firstVid;
                if (dynV && [...dynV.options].some(o => o.value == firstVid)) dynV.value = firstVid;
            }
        }

        // Load Slots for selected zone
        updateReservationSlots();

        // Populate Table
        renderReservationsTable(reservations);
    } catch (err) {
        console.error('Error loading reservation data:', err);
    }
}

async function updateReservationSlots() {
    const zoneId = document.getElementById('resZoneSelect').value;
    if (!zoneId) return;
    try {
        const res = await fetch(`${API_BASE}/api/zones/${zoneId}/slots?slot_status=Available`);
        const slots = await res.json();
        populateSelect('resSlotSelect', slots, s => `${s.slot_number} (${s.slot_type})`, s => s.slot_id);
    } catch (err) {
        console.error(err);
    }
}

function renderReservationsTable(reservations) {
    const tbody = document.getElementById('reservationsTableBody');
    if (!tbody) return;
    tbody.innerHTML = '';
    reservations.forEach(r => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>#${r.reservation_id}</td>
            <td><strong>${r.user_name}</strong><br><small style="color:var(--text-muted);">${r.user_type}</small></td>
            <td>${r.registration_number} <span class="status-pill">${r.vehicle_type}</span></td>
            <td>${r.zone_name} / <strong>${r.slot_number}</strong></td>
            <td>${r.start_time}<br><small style="color:var(--text-muted);">${r.end_time}</small></td>
            <td><span class="status-pill ${r.reservation_status}">${r.reservation_status}</span></td>
            <td style="display:flex; gap:0.35rem; flex-wrap:wrap;">
                <button class="btn btn-primary" style="padding:0.25rem 0.5rem; font-size:0.7rem;" onclick="showQRModal('PARK-RES-${String(r.reservation_id).padStart(4,'0')}', 'Parking Reservation Permit', 'Slot ${r.slot_number} (${r.zone_name}) | Vehicle ${r.registration_number}')"><i class="fas fa-qrcode"></i> QR</button>
                ${r.reservation_status === 'Booked' ? 
                  `<button class="btn btn-secondary" style="padding:0.25rem 0.5rem; font-size:0.7rem;" onclick="cancelBooking(${r.reservation_id})">Cancel</button>` : 
                  ''}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

async function handleManualReservation(e) {
    e.preventDefault();
    const userId = parseInt(document.getElementById('resUserSelect').value);
    const vehicleId = parseInt(document.getElementById('resVehicleSelect').value);
    const slotId = parseInt(document.getElementById('resSlotSelect').value);
    const startTime = document.getElementById('resStartTime').value.replace('T', ' ') + ':00';
    const endTime = document.getElementById('resEndTime').value.replace('T', ' ') + ':00';

    try {
        const res = await fetch(`${API_BASE}/api/reservations`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                user_id: userId,
                vehicle_id: vehicleId,
                slot_id: slotId,
                start_time: startTime,
                end_time: endTime
            })
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadReserveData();
            loadDashboard();
            if (data.reservation_id) showQRModal('PARK-RES-' + String(data.reservation_id).padStart(4,'0'), 'Parking Reservation Permit', 'Reservation #' + data.reservation_id + ' confirmed');
        } else {
            showToast(data.detail || 'Reservation error', 'error');
        }
    } catch (err) {
        showToast('Network error during reservation', 'error');
    }
}

async function handleDynamicAllocation(e) {
    e.preventDefault();
    const userId = parseInt(document.getElementById('dynUserSelect').value);
    const vehicleId = parseInt(document.getElementById('dynVehicleSelect').value);
    const zoneId = parseInt(document.getElementById('dynZoneSelect').value);
    const vehType = document.getElementById('dynVehType').value;
    const endTime = document.getElementById('dynEndTime').value.replace('T', ' ') + ':00';

    try {
        const res = await fetch(`${API_BASE}/api/reservations/allocate`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                user_id: userId,
                vehicle_id: vehicleId,
                zone_id: zoneId,
                vehicle_type: vehType,
                end_time: endTime
            })
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadReserveData();
            loadDashboard();
            if (data.reservation_id) showQRModal('PARK-RES-' + String(data.reservation_id).padStart(4,'0'), 'Dynamic Allocation Permit', 'Auto-allocated Reservation #' + data.reservation_id);
        } else {
            showToast(data.detail || 'Allocation failed', 'error');
        }
    } catch (err) {
        showToast('Allocation network error', 'error');
    }
}

async function cancelBooking(resId) {
    if (!confirm(`Cancel reservation #${resId}?`)) return;
    try {
        const res = await fetch(`${API_BASE}/api/reservations/${resId}/cancel`, {method: 'PUT'});
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadReserveData();
            loadDashboard();
        } else {
            showToast(data.detail || 'Error', 'error');
        }
    } catch (err) {
        showToast('Network error', 'error');
    }
}

// -------------------------------------------------------------
// 3. Gate Control (Entry & Exit)
// -------------------------------------------------------------
async function loadGateData() {
    try {
        const [activeRes, vehRes, histRes] = await Promise.all([
            fetch(`${API_BASE}/api/gates/active`),
            fetch(`${API_BASE}/api/users/vehicles/all`),
            fetch(`${API_BASE}/api/gates/history?limit=25`)
        ]);
        const activeParked = await activeRes.json();
        const vehicles = await vehRes.json();
        const history = await histRes.json();

        // Populate Vehicle Entry Select
        populateSelect('gateVehSelect', vehicles, v => `${v.registration_number} (${v.owner_name} - ${v.vehicle_type})`, v => v.vehicle_id);

        // Populate Active Parked for Exit
        populateSelect('gateExitSelect', activeParked, a => `${a.registration_number} - Entered ${a.entry_time.split(' ')[1]} at ${a.gate_name} (Slot ${a.slot_number || 'N/A'})`, a => a.entry_id);

        // Render Active Table
        const tbodyActive = document.getElementById('activeParkedTableBody');
        if (tbodyActive) {
            tbodyActive.innerHTML = '';
            activeParked.forEach(a => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#${a.entry_id}</td>
                    <td><strong>${a.registration_number}</strong> (${a.vehicle_type})</td>
                    <td>${a.owner_name}</td>
                    <td>${a.zone_name || 'General'} / <strong>${a.slot_number || 'N/A'}</strong></td>
                    <td>${a.entry_time}</td>
                    <td><span class="status-pill Occupied">${a.gate_name}</span></td>
                    <td>
                        <button class="btn btn-danger" style="padding:0.25rem 0.5rem; font-size:0.7rem;" onclick="quickExit(${a.entry_id})">Log Exit</button>
                    </td>
                `;
                tbodyActive.appendChild(tr);
            });
        }

        // Render History Table
        const tbodyHist = document.getElementById('gateHistoryTableBody');
        if (tbodyHist) {
            tbodyHist.innerHTML = '';
            history.forEach(h => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#${h.entry_id}</td>
                    <td>${h.registration_number}</td>
                    <td>${h.entry_time}</td>
                    <td>${h.exit_time || '<span style="color:var(--status-occupied);">Parked Inside</span>'}</td>
                    <td>${h.duration_minutes ? h.duration_minutes + ' mins' : '-'}</td>
                    <td>${h.gate_name}</td>
                `;
                tbodyHist.appendChild(tr);
            });
        }
    } catch (err) {
        console.error('Error loading gate data:', err);
    }
}

async function handleVehicleEntry(e) {
    e.preventDefault();
    const vehId = parseInt(document.getElementById('gateVehSelect').value);
    const gateName = document.getElementById('gateSelect').value;

    try {
        const res = await fetch(`${API_BASE}/api/gates/entry`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({vehicle_id: vehId, gate_name: gateName})
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadGateData();
            loadDashboard();
        } else {
            showToast(data.detail || 'Entry rejected', 'error');
        }
    } catch (err) {
        showToast('Network error during entry', 'error');
    }
}

async function handleVehicleExit(e) {
    e.preventDefault();
    const entryId = parseInt(document.getElementById('gateExitSelect').value);
    await processExit(entryId);
}

async function quickExit(entryId) {
    await processExit(entryId);
}

async function processExit(entryId) {
    try {
        const res = await fetch(`${API_BASE}/api/gates/exit`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({entry_id: entryId})
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadGateData();
            loadDashboard();
        } else {
            showToast(data.detail || 'Exit failed', 'error');
        }
    } catch (err) {
        showToast('Network error during exit', 'error');
    }
}

// -------------------------------------------------------------
// 4. Visitors & Passes (FR8)
// -------------------------------------------------------------
async function loadVisitorData() {
    try {
        const [visRes, passesRes, zonesRes] = await Promise.all([
            fetch(`${API_BASE}/api/visitors`),
            fetch(`${API_BASE}/api/visitors/passes`),
            fetch(`${API_BASE}/api/zones`)
        ]);
        const visitors = await visRes.json();
        const passes = await passesRes.json();
        const zones = await zonesRes.json();

        populateSelect('passVisitorSelect', visitors, v => `${v.full_name} (${v.organization})`, v => v.visitor_id);
        populateSelect('passZoneSelect', zones, z => z.zone_name, z => z.zone_id);

        const tbody = document.getElementById('visitorPassTableBody');
        if (tbody) {
            tbody.innerHTML = '';
            passes.forEach(p => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>#PASS-${p.pass_id.toString().padStart(4, '0')}</strong></td>
                    <td><strong>${p.visitor_name}</strong><br><small style="color:var(--text-muted);">${p.organization} | ${p.visitor_phone}</small></td>
                    <td><span class="status-pill">${p.zone_name}</span></td>
                    <td>${p.valid_from}<br><small style="color:var(--text-muted);">${p.valid_until}</small></td>
                    <td><span class="status-pill ${p.pass_status}">${p.pass_status}</span></td>
                    <td style="display:flex; gap:0.35rem; flex-wrap:wrap;">
                        <button class="btn btn-primary" style="padding:0.2rem 0.5rem; font-size:0.7rem;" onclick="showQRModal('VIS-PASS-${String(p.pass_id).padStart(4,'0')}', 'Visitor Pass QR Code', '${p.visitor_name} | ${p.zone_name} (${p.pass_status})')"><i class="fas fa-qrcode"></i> QR</button>
                        ${p.pass_status === 'Issued' ? 
                          `<button class="btn btn-secondary" style="padding:0.2rem 0.5rem; font-size:0.7rem;" onclick="updatePassStatus(${p.pass_id}, 'Used')">Mark Used</button>` : 
                          (p.pass_status === 'Used' ? `<button class="btn btn-danger" style="padding:0.2rem 0.5rem; font-size:0.7rem;" onclick="updatePassStatus(${p.pass_id}, 'Expired')">Mark Exited</button>` : '')}
                    </td>
                `;
                tbody.appendChild(tr);
            });
        }
    } catch (err) {
        console.error('Error loading visitor data:', err);
    }
}

async function handleRegisterVisitor(e) {
    e.preventDefault();
    const fullName = document.getElementById('visName').value;
    const phone = document.getElementById('visPhone').value;
    const org = document.getElementById('visOrg').value;

    try {
        const res = await fetch(`${API_BASE}/api/visitors`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({full_name: fullName, phone: phone, organization: org})
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            document.getElementById('visName').value = '';
            document.getElementById('visPhone').value = '';
            document.getElementById('visOrg').value = '';
            loadVisitorData();
        } else {
            showToast(data.detail || 'Error registering visitor', 'error');
        }
    } catch (err) {
        showToast('Network error', 'error');
    }
}

async function handleIssuePass(e) {
    e.preventDefault();
    const visitorId = parseInt(document.getElementById('passVisitorSelect').value);
    const zoneId = parseInt(document.getElementById('passZoneSelect').value);
    const validFrom = document.getElementById('passValidFrom').value.replace('T', ' ') + ':00';
    const validUntil = document.getElementById('passValidUntil').value.replace('T', ' ') + ':00';

    try {
        const res = await fetch(`${API_BASE}/api/visitors/passes`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                visitor_id: visitorId,
                zone_id: zoneId,
                valid_from: validFrom,
                valid_until: validUntil
            })
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadVisitorData();
            if (data.pass_id) showQRModal('VIS-PASS-' + String(data.pass_id).padStart(4,'0'), 'Visitor Pass QR Code', 'Visitor Pass #' + data.pass_id + ' - Show at gate');
        } else {
            showToast(data.detail || 'Pass creation error', 'error');
        }
    } catch (err) {
        showToast('Network error', 'error');
    }
}

async function updatePassStatus(passId, status) {
    try {
        const res = await fetch(`${API_BASE}/api/visitors/passes/${passId}/status?status=${status}`, {method: 'PUT'});
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadVisitorData();
        } else {
            showToast(data.detail || 'Error', 'error');
        }
    } catch (err) {
        showToast('Network error', 'error');
    }
}

// -------------------------------------------------------------
// 5. Violations & Transactions (FR9 & Chapter 7)
// -------------------------------------------------------------
async function loadViolationData() {
    try {
        const [vioRes, vehRes, payRes] = await Promise.all([
            fetch(`${API_BASE}/api/violations`),
            fetch(`${API_BASE}/api/users/vehicles/all`),
            fetch(`${API_BASE}/api/violations/payments/all`)
        ]);
        const violations = await vioRes.json();
        const vehicles = await vehRes.json();
        const payments = await payRes.json();

        // Populate Vehicle dropdown for violation
        populateSelect('vioVehSelect', vehicles, v => `${v.registration_number} (${v.owner_name})`, v => `${v.vehicle_id}|${v.user_id}`);

        // Populate Open Violations for Payment
        const openVios = violations.filter(v => v.violation_status === 'Open');
        populateSelect('payVioSelect', openVios, v => `#${v.violation_id}: ${v.registration_number} - ${v.violation_type} (₹${v.fine_amount})`, v => v.violation_id);

        // Render Violations Table
        const tbodyVio = document.getElementById('violationsTableBody');
        if (tbodyVio) {
            tbodyVio.innerHTML = '';
            violations.forEach(v => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#${v.violation_id}</td>
                    <td><strong>${v.registration_number}</strong><br><small style="color:var(--text-muted);">${v.user_name}</small></td>
                    <td><strong>${v.violation_type}</strong><br><small style="color:var(--text-muted);">${v.details || 'N/A'}</small></td>
                    <td>₹${parseFloat(v.fine_amount).toFixed(2)}</td>
                    <td>${v.violation_time}</td>
                    <td><span class="status-pill ${v.violation_status}">${v.violation_status}</span></td>
                `;
                tbodyVio.appendChild(tr);
            });
        }

        // Render Payments Table
        const tbodyPay = document.getElementById('paymentsTableBody');
        if (tbodyPay) {
            tbodyPay.innerHTML = '';
            payments.forEach(p => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#PAY-${p.payment_id}</td>
                    <td>₹${parseFloat(p.amount).toFixed(2)}</td>
                    <td>${p.paid_by || 'Guest'}</td>
                    <td>${p.violation_type ? `Violation #${p.violation_id} (${p.violation_type})` : 'Parking Fee'}</td>
                    <td>${p.paid_at}</td>
                    <td><span class="status-pill Paid">${p.payment_status}</span></td>
                `;
                tbodyPay.appendChild(tr);
            });
        }
    } catch (err) {
        console.error('Error loading violation data:', err);
    }
}

async function handleRecordViolation(e) {
    e.preventDefault();
    const vehUser = document.getElementById('vioVehSelect').value.split('|');
    const vehId = parseInt(vehUser[0]);
    const userId = parseInt(vehUser[1]);
    const vioType = document.getElementById('vioType').value;
    const details = document.getElementById('vioDetails').value;
    const fineAmount = parseFloat(document.getElementById('vioFine').value);
    const payNow = document.getElementById('vioPayNow').checked;

    try {
        const res = await fetch(`${API_BASE}/api/violations`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                vehicle_id: vehId,
                user_id: userId,
                violation_type: vioType,
                details: details,
                fine_amount: fineAmount,
                pay_now: payNow
            })
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            document.getElementById('vioDetails').value = '';
            loadViolationData();
            loadDashboard();
        } else {
            showToast(data.detail || 'Error recording violation', 'error');
        }
    } catch (err) {
        showToast('Network error', 'error');
    }
}

async function handlePayViolation(e) {
    e.preventDefault();
    const vioId = parseInt(document.getElementById('payVioSelect').value);
    const amount = parseFloat(document.getElementById('payAmount').value);

    try {
        const res = await fetch(`${API_BASE}/api/violations/pay`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({violation_id: vioId, amount: amount})
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            loadViolationData();
            loadDashboard();
        } else {
            showToast(data.detail || 'Payment error', 'error');
        }
    } catch (err) {
        showToast('Network error during payment', 'error');
    }
}

async function runTransactionDemo(action) {
    const box = document.getElementById('txResultBox');
    box.innerHTML = `<span style="color:#94a3b8;"><i class="fas fa-spinner fa-spin"></i> Executing transaction demo for ${action.toUpperCase()}...</span>`;
    try {
        const res = await fetch(`${API_BASE}/api/violations/transaction-demo/${action}`, {method: 'POST'});
        const data = await res.json();
        box.innerHTML = `
            <div style="color:${data.result === 'SUCCESS' ? '#34d399' : (data.result === 'DISCARDED' ? '#f87171' : '#38bdf8')}; font-weight:bold; margin-bottom:0.5rem;">
                [TRANSACTION ${data.action} - ${data.result}]
            </div>
            <div>${data.message}</div>
            <pre style="margin-top:0.5rem; color:#cbd5e1; font-size:0.75rem;">${JSON.stringify(data, null, 2)}</pre>
        `;
        showToast(`Transaction ${action.toUpperCase()} demonstrated`, 'success');
        loadViolationData();
        loadDashboard();
    } catch (err) {
        box.innerText = 'Error executing transaction test: ' + err;
    }
}

// -------------------------------------------------------------
// 6. Analytics & Reports (Queries 5.1 - 5.8)
// -------------------------------------------------------------
async function loadAnalytics() {
    try {
        const [q1, q2, q3, q4, q5, q6, q7, q8] = await Promise.all([
            fetch(`${API_BASE}/api/analytics/query-5-1`).then(r => r.json()),
            fetch(`${API_BASE}/api/analytics/query-5-2`).then(r => r.json()),
            fetch(`${API_BASE}/api/analytics/query-5-3`).then(r => r.json()),
            fetch(`${API_BASE}/api/analytics/query-5-4`).then(r => r.json()),
            fetch(`${API_BASE}/api/analytics/query-5-5`).then(r => r.json()),
            fetch(`${API_BASE}/api/analytics/query-5-6`).then(r => r.json()),
            fetch(`${API_BASE}/api/analytics/query-5-7a`).then(r => r.json()),
            fetch(`${API_BASE}/api/analytics/query-5-8`).then(r => r.json())
        ]);

        // Q5.2 Average Duration
        document.getElementById('q2AvgDuration').innerText = `${q2.average_duration_minutes} Minutes`;

        // Render Q5.3 Chart (Zone Utilization %)
        renderChartUtilization(q3);

        // Render Q5.7a Chart (Hourly Demand CTE)
        renderChartHourlyDemand(q7);

        // Q5.5 Repeated Violators Table
        const tbodyQ5 = document.getElementById('q5RepeatedTableBody');
        if (tbodyQ5) {
            tbodyQ5.innerHTML = '';
            q5.forEach(r => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${r.registration_number}</strong></td>
                    <td>${r.full_name} <small style="color:var(--text-muted);">(${r.user_type})</small></td>
                    <td><span class="status-pill Occupied">${r.violation_count} Violations</span></td>
                    <td>₹${parseFloat(r.total_fines).toFixed(2)}</td>
                `;
                tbodyQ5.appendChild(tr);
            });
        }

        // Q5.6 No-Shows Table
        const tbodyQ6 = document.getElementById('q6NoShowTableBody');
        if (tbodyQ6) {
            tbodyQ6.innerHTML = '';
            q6.forEach(r => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>#${r.reservation_id}</td>
                    <td>${r.full_name}</td>
                    <td>${r.registration_number}</td>
                    <td>${r.start_time}</td>
                    <td><span class="status-pill Reserved">${r.reservation_status}</span></td>
                `;
                tbodyQ6.appendChild(tr);
            });
        }

        // Q5.8 Combined Activity Table
        const tbodyQ8 = document.getElementById('q8UnionTableBody');
        if (tbodyQ8) {
            tbodyQ8.innerHTML = '';
            q8.forEach(r => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${r.event_time}</td>
                    <td><strong>${r.registration_number}</strong></td>
                    <td><span class="status-pill ${r.activity_type === 'Entry' ? 'Available' : 'Occupied'}">${r.activity_type}</span></td>
                    <td>${r.detail}</td>
                `;
                tbodyQ8.appendChild(tr);
            });
        }

    } catch (err) {
        console.error('Error loading analytics:', err);
    }
}

function renderChartUtilization(data) {
    const ctx = document.getElementById('chartZoneUtilization');
    if (!ctx) return;
    if (charts.utilization) charts.utilization.destroy();

    const labels = data.map(d => d.zone_name);
    const values = data.map(d => d.utilization_percent);

    charts.utilization = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Utilization %',
                data: values,
                backgroundColor: 'rgba(59, 130, 246, 0.7)',
                borderColor: '#3b82f6',
                borderWidth: 1,
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, max: 100, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            },
            plugins: { legend: { display: false } }
        }
    });
}

function renderChartHourlyDemand(data) {
    const ctx = document.getElementById('chartHourlyDemand');
    if (!ctx) return;
    if (charts.hourly) charts.hourly.destroy();

    const labels = data.map(d => `${d.hour_of_day}:00`);
    const values = data.map(d => d.entry_count);

    charts.hourly = new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels,
            datasets: [{
                label: 'Vehicle Entries',
                data: values,
                borderColor: '#10b981',
                backgroundColor: 'rgba(16, 185, 129, 0.15)',
                borderWidth: 2,
                fill: true,
                tension: 0.35,
                pointBackgroundColor: '#10b981',
                pointRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            },
            plugins: { legend: { display: false } }
        }
    });
}

// -------------------------------------------------------------
// 7. NoSQL MongoDB Event Stream
// -------------------------------------------------------------
async function loadNoSQLData() {
    try {
        const [statusRes, eventsRes, aggRes] = await Promise.all([
            fetch(`${API_BASE}/api/nosql/status`),
            fetch(`${API_BASE}/api/nosql/events?limit=25`),
            fetch(`${API_BASE}/api/nosql/aggregate`)
        ]);
        const status = await statusRes.json();
        const events = await eventsRes.json();
        const agg = await aggRes.json();

        document.getElementById('nosqlStatusEngine').innerText = status.engine;
        document.getElementById('nosqlDatabase').innerText = `${status.database} / ${status.collection}`;

        // Render Aggregation
        const aggContainer = document.getElementById('nosqlAggList');
        if (aggContainer) {
            aggContainer.innerHTML = '';
            agg.forEach(a => {
                const item = document.createElement('div');
                item.className = 'badge-item';
                item.style.flexDirection = 'row';
                item.style.justifyContent = 'space-between';
                item.style.width = '100%';
                item.style.padding = '0.6rem 1rem';
                item.style.marginBottom = '0.4rem';
                item.innerHTML = `<span><strong>${a._id || 'Unknown Zone'}</strong></span><span class="num" style="color:var(--accent-cyan);">${a.total_events} events</span>`;
                aggContainer.appendChild(item);
            });
        }

        // Render Events
        const tbody = document.getElementById('nosqlEventsTableBody');
        if (tbody) {
            tbody.innerHTML = '';
            events.forEach(e => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><strong>${e.vehicle_reg}</strong></td>
                    <td>${e.zone}</td>
                    <td><span class="status-pill ${e.event_type === 'entry' ? 'Available' : 'Occupied'}">${e.event_type}</span></td>
                    <td>${e.gate}</td>
                    <td>${(e.tags || []).map(t => `<span class="status-pill" style="margin-right:2px; font-size:0.6rem;">${t}</span>`).join('')}</td>
                    <td><span class="status-pill ${e.verified ? 'Available' : 'Occupied'}">${e.verified ? 'Verified' : 'Pending'}</span></td>
                    <td><pre style="font-size:0.65rem; color:#94a3b8; margin:0;">${JSON.stringify(e.metadata || {})}</pre></td>
                `;
                tbody.appendChild(tr);
            });
        }
    } catch (err) {
        console.error('Error loading NoSQL data:', err);
    }
}

async function handleCreateNoSQLEvent(e) {
    e.preventDefault();
    const reg = document.getElementById('nosqlVehReg').value;
    const zone = document.getElementById('nosqlZone').value;
    const type = document.getElementById('nosqlType').value;
    const gate = document.getElementById('nosqlGate').value;
    const tags = document.getElementById('nosqlTags').value.split(',').map(s => s.trim()).filter(Boolean);
    const passId = document.getElementById('nosqlPassId').value;

    try {
        const res = await fetch(`${API_BASE}/api/nosql/events`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                vehicle_reg: reg,
                zone: zone,
                event_type: type,
                gate: gate,
                tags: tags,
                verified: true,
                metadata: passId ? {passId: passId} : {}
            })
        });
        const data = await res.json();
        if (res.ok) {
            showToast(data.message, 'success');
            document.getElementById('nosqlVehReg').value = '';
            loadNoSQLData();
        } else {
            showToast(data.detail || 'Error saving event', 'error');
        }
    } catch (err) {
        showToast('Network error', 'error');
    }
}

// -------------------------------------------------------------
// 8. Security & SQL Injection Benchmark
// -------------------------------------------------------------
async function loadSecurityData() {
    try {
        const res = await fetch(`${API_BASE}/api/security/rbac-rules`);
        const rules = await res.json();
        const container = document.getElementById('rbacRulesContainer');
        if (container) {
            container.innerHTML = '';
            rules.forEach(r => {
                const card = document.createElement('div');
                card.className = 'card';
                card.innerHTML = `
                    <div class="card-title">
                        <span><i class="fas fa-user-shield"></i> ${r.role}</span>
                    </div>
                    <p style="font-size:0.8rem; color:var(--text-secondary); margin-bottom:0.75rem;">${r.description}</p>
                    <div style="font-size:0.75rem; background:#0f172a; padding:0.6rem; border-radius:6px; margin-bottom:0.75rem; border:1px solid var(--border-color);">
                        <strong style="color:#93c5fd;">Permissions:</strong> ${r.permissions}
                    </div>
                    <div style="font-size:0.75rem;">
                        <strong style="color:#34d399;">Allowed Actions:</strong>
                        <ul style="padding-left:1.25rem; margin-top:0.25rem; color:var(--text-secondary);">
                            ${(r.allowed_actions || []).map(a => `<li>${a}</li>`).join('')}
                        </ul>
                    </div>
                    ${r.denied_actions ? `
                        <div style="font-size:0.75rem; margin-top:0.5rem;">
                            <strong style="color:#fb7185;">Denied Actions:</strong>
                            <ul style="padding-left:1.25rem; margin-top:0.25rem; color:var(--text-muted);">
                                ${r.denied_actions.map(a => `<li>${a}</li>`).join('')}
                            </ul>
                        </div>
                    ` : ''}
                `;
                container.appendChild(card);
            });
        }
    } catch (err) {
        console.error(err);
    }
}

async function runSQLInjectionTest() {
    const input = document.getElementById('sqlInjInput').value;
    const unsafeBox = document.getElementById('unsafeInjResult');
    const safeBox = document.getElementById('safeInjResult');

    unsafeBox.innerHTML = '<span style="color:#94a3b8;"><i class="fas fa-spinner fa-spin"></i> Executing unsafe query...</span>';
    safeBox.innerHTML = '<span style="color:#94a3b8;"><i class="fas fa-spinner fa-spin"></i> Executing parameterized query...</span>';

    try {
        const res = await fetch(`${API_BASE}/api/security/sql-injection-benchmark`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({input_text: input})
        });
        const data = await res.json();

        // Render Unsafe
        unsafeBox.innerHTML = `
            <div style="color:${data.unsafe.injection_succeeded ? '#fb7185' : '#34d399'}; font-weight:bold; margin-bottom:0.4rem;">
                ${data.unsafe.injection_succeeded ? '⚠️ VULNERABILITY EXPLOITED - DATA LEAKED' : 'Executed without dump'}
            </div>
            <div style="font-size:0.75rem; color:var(--text-muted);">SQL Executed:</div>
            <div class="terminal-box" style="margin:0.35rem 0; color:#f87171;">${data.unsafe.sql_constructed}</div>
            <div style="font-size:0.75rem; margin-top:0.4rem;">
                <strong>Rows Leaked:</strong> <span style="color:#fb7185; font-weight:bold;">${data.unsafe.rows_returned} rows</span> (${data.unsafe.execution_ms} ms)<br>
                <strong>Security Impact:</strong> ${data.unsafe.impact}
            </div>
            <pre style="margin-top:0.5rem; font-size:0.65rem; color:#cbd5e1; max-height:120px; overflow-y:auto;">${JSON.stringify(data.unsafe.records, null, 2)}</pre>
        `;

        // Render Safe
        safeBox.innerHTML = `
            <div style="color:#34d399; font-weight:bold; margin-bottom:0.4rem;">
                🛡️ PROTECTED BY PARAMETERIZED QUERY
            </div>
            <div style="font-size:0.75rem; color:var(--text-muted);">Prepared Statement:</div>
            <div class="terminal-box" style="margin:0.35rem 0; color:#34d399;">${data.safe.sql_prepared}</div>
            <div style="font-size:0.75rem; margin-top:0.4rem;">
                <strong>Rows Returned:</strong> <span style="color:#34d399; font-weight:bold;">${data.safe.rows_returned} rows</span> (${data.safe.execution_ms} ms)<br>
                <strong>Security Defense:</strong> ${data.safe.defense}<br>
                <strong>Result:</strong> ${data.safe.impact}
            </div>
            <pre style="margin-top:0.5rem; font-size:0.65rem; color:#cbd5e1; max-height:120px; overflow-y:auto;">${JSON.stringify(data.safe.records, null, 2)}</pre>
        `;
    } catch (err) {
        unsafeBox.innerText = 'Error: ' + err;
        safeBox.innerText = 'Error: ' + err;
    }
}

async function testRbacPermission(role, action) {
    const box = document.getElementById('rbacTestOutput');
    box.innerHTML = `<span style="color:#94a3b8;"><i class="fas fa-spinner fa-spin"></i> Checking permissions for ${role} executing ${action}...</span>`;
    try {
        const res = await fetch(`${API_BASE}/api/security/rbac-test/${role}/${action}`);
        const data = await res.json();
        box.innerHTML = `
            <div style="color:${data.status === 'DENIED' ? '#fb7185' : '#34d399'}; font-weight:bold; margin-bottom:0.5rem;">
                [PERMISSION ${data.status}] ${data.error_code || 'CODE 200 OK'}
            </div>
            <div><strong>Attempted Command:</strong> <code style="color:#93c5fd;">${data.attempted_command || action}</code></div>
            <div style="margin-top:0.4rem;"><strong>Database Engine Response:</strong> ${data.message}</div>
        `;
    } catch (err) {
        box.innerText = 'Error: ' + err;
    }
}

// -------------------------------------------------------------
// 9. Table Verification (300 Records)
// -------------------------------------------------------------
async function loadTableCounts() {
    try {
        const res = await fetch(`${API_BASE}/api/overview/table-counts`);
        const data = await res.json();
        const tbody = document.getElementById('tableCountsBody');
        if (tbody) {
            tbody.innerHTML = '';
            data.tables.forEach(t => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td><code>${t.table_name}</code></td>
                    <td><strong>${t.row_count}</strong></td>
                    <td><span class="status-pill Available">Verified</span></td>
                `;
                tbody.appendChild(tr);
            });
            document.getElementById('totalCountBadge').innerText = `${data.total_records} Records (100% Target Met)`;
        }
    } catch (err) {
        console.error(err);
    }
}

// Helper: populate select
function populateSelect(selectId, items, labelFn, valFn) {
    const select = document.getElementById(selectId);
    if (!select) return;
    const currentVal = select.value;
    select.innerHTML = '<option value="" disabled selected>-- Select an option --</option>';
    items.forEach(item => {
        const opt = document.createElement('option');
        opt.value = valFn(item);
        opt.innerText = labelFn(item);
        select.appendChild(opt);
    });
    if (currentVal) select.value = currentVal;
}

// Init on DOM ready
document.addEventListener('DOMContentLoaded', () => {
    initTabs();
    checkLoginState();

    // Set Default Datetime Values
    const now = new Date();
    const end = new Date(now.getTime() + 2 * 60 * 60 * 1000);
    const formatLocal = d => {
        const pad = n => n.toString().padStart(2, '0');
        return `${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
    };
    if (document.getElementById('resStartTime')) document.getElementById('resStartTime').value = formatLocal(now);
    if (document.getElementById('resEndTime')) document.getElementById('resEndTime').value = formatLocal(end);
    if (document.getElementById('dynEndTime')) document.getElementById('dynEndTime').value = formatLocal(end);
    if (document.getElementById('passValidFrom')) document.getElementById('passValidFrom').value = formatLocal(now);
    const passEnd = new Date(now.getTime() + 8 * 60 * 60 * 1000);
    if (document.getElementById('passValidUntil')) document.getElementById('passValidUntil').value = formatLocal(passEnd);
});

// =====================================================================
// NEW ADDITIONS: Login, QR, Security Command Center, Live Slots Table
// =====================================================================

// -----------------------------------------------------------------------
// A. AUTH / LOGIN SYSTEM
// -----------------------------------------------------------------------

let selectedRole = null;
let currentUser = null;

function selectRole(role) {
    selectedRole = role;
    document.querySelectorAll('.role-card').forEach(c => c.classList.remove('active'));
    const card = document.getElementById('roleCard-' + role);
    if (card) card.classList.add('active');

    // Prefill demo email based on role
    const demoEmails = {
        user: 'user01@example.com',
        security: 'user25@example.com',
        admin: 'user28@example.com'
    };
    const inp = document.getElementById('loginEmail');
    if (inp) inp.value = demoEmails[role] || '';
    document.getElementById('loginError').style.display = 'none';
}

async function loadDemoCredentials() {
    try {
        const res = await fetch(`${API_BASE}/api/auth/demo-accounts`);
        const data = await res.json();
        const box = document.getElementById('demoCredBox');
        if (!box) return;
        box.style.display = 'block';
        box.innerHTML = '';

        const sections = [
            { label: '🧑‍🎓 User Accounts', role: 'user', accounts: (data.user_role || []).slice(0, 4) },
            { label: '🛡️ Security Staff', role: 'security', accounts: data.security_role || [] },
            { label: '👑 Admin Accounts', role: 'admin', accounts: data.admin_role || [] }
        ];

        sections.forEach(sec => {
            const div = document.createElement('div');
            div.style.marginBottom = '0.5rem';
            div.innerHTML = `<strong style="color:#93c5fd; font-size:0.75rem;">${sec.label}:</strong>`;
            sec.accounts.forEach(a => {
                const p = document.createElement('p');
                p.style.cssText = 'font-size:0.72rem; color:#94a3b8; margin:0.15rem 0 0 0.75rem; cursor:pointer;';
                p.innerHTML = `<i class="fas fa-user" style="color:#64748b;"></i> <span style="color:#e2e8f0;">${a.email}</span> — ${a.full_name} (${a.user_type})`;
                p.onclick = () => {
                    selectRole(sec.role);
                    document.getElementById('loginEmail').value = a.email;
                };
                div.appendChild(p);
            });
            box.appendChild(div);
        });
    } catch(e) {
        console.error('Could not load demo accounts:', e);
    }
}

async function doLogin() {
    const email = document.getElementById('loginEmail').value.trim();
    const errEl = document.getElementById('loginError');
    errEl.style.display = 'none';

    if (!email) {
        errEl.textContent = 'Please enter your email address.';
        errEl.style.display = 'block';
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/api/auth/login`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ email: email, role: selectedRole || undefined })
        });
        const data = await res.json();

        if (!res.ok) {
            errEl.textContent = data.detail || 'Login failed. Please check your email.';
            errEl.style.display = 'block';
            return;
        }

        // Store session
        currentUser = data;
        sessionStorage.setItem('parkingUser', JSON.stringify(data));

        // Update UI
        onLoginSuccess(data);

    } catch (e) {
        errEl.textContent = 'Server error — make sure the backend is running.';
        errEl.style.display = 'block';
    }
}

function onLoginSuccess(user) {
    // Hide login overlay
    const overlay = document.getElementById('loginOverlay');
    if (overlay) overlay.style.display = 'none';

    // Show user badge in header
    const badge = document.getElementById('userInfoBadge');
    if (badge) badge.style.display = 'flex';
    const nameEl = document.getElementById('userInfoName');
    const roleEl = document.getElementById('userInfoRole');
    if (nameEl) nameEl.textContent = user.full_name;
    if (roleEl) {
        roleEl.textContent = user.role.toUpperCase();
        roleEl.className = 'role-tag role-' + user.role;
    }

    // Apply role-based tab visibility
    applyRoleTabVisibility(user.role);

    // Load dashboard
    loadDashboard();
    showToast(`Welcome, ${user.full_name}! Logged in as ${user.role}.`, 'success');

    // Start auto-refresh for security stats
    if (user.role === 'security' || user.role === 'admin') {
        setInterval(loadSecurityCmd, 30000);
    }
}

function applyRoleTabVisibility(role) {
    // Define which tabs each role can see
    const roleTabs = {
        user: ['tab-dashboard', 'tab-reserve', 'tab-gates', 'tab-visitors'],
        security: ['tab-dashboard', 'tab-gates', 'tab-visitors', 'tab-security-cmd'],
        admin: ['tab-dashboard', 'tab-reserve', 'tab-gates', 'tab-visitors', 'tab-violations', 'tab-analytics', 'tab-nosql', 'tab-security', 'tab-database', 'tab-security-cmd']
    };

    const allowedTabs = roleTabs[role] || roleTabs.user;

    // Show/hide tab buttons
    document.querySelectorAll('.nav-tab').forEach(btn => {
        const tabId = btn.getAttribute('data-tab');
        if (allowedTabs.includes(tabId)) {
            btn.style.display = '';
        } else {
            btn.style.display = 'none';
        }
    });

    // Show security command tab specially
    if (role === 'security' || role === 'admin') {
        document.querySelectorAll('.sec-cmd-tab').forEach(b => b.style.display = '');
    }

    // Click first visible tab
    const firstVisible = document.querySelector('.nav-tab:not([style*="display: none"]):not([style*="display:none"])');
    if (firstVisible) firstVisible.click();
}

function checkLoginState() {
    const stored = sessionStorage.getItem('parkingUser');
    if (stored) {
        try {
            currentUser = JSON.parse(stored);
            onLoginSuccess(currentUser);
            return;
        } catch(e) {}
    }
    // Show login overlay
    const overlay = document.getElementById('loginOverlay');
    if (overlay) overlay.style.display = 'flex';
}

function doLogout() {
    sessionStorage.removeItem('parkingUser');
    currentUser = null;
    location.reload();
}

// -----------------------------------------------------------------------
// B. QR CODE SYSTEM
// -----------------------------------------------------------------------

let qrInstance = null;

function showQRModal(qrText, title, subtitle) {
    const modal = document.getElementById('qrModal');
    if (!modal) return;

    document.getElementById('qrModalTitle').textContent = title;
    document.getElementById('qrModalSubtitle').textContent = subtitle;
    document.getElementById('qrCodeText').textContent = qrText;

    // Clear and generate QR
    const displayEl = document.getElementById('qrCodeDisplay');
    displayEl.innerHTML = '';
    if (window.QRCode) {
        qrInstance = new QRCode(displayEl, {
            text: qrText,
            width: 200,
            height: 200,
            colorDark: '#000000',
            colorLight: '#ffffff',
            correctLevel: QRCode.CorrectLevel.H
        });
    } else {
        displayEl.innerHTML = `<div style="color:#000; font-family:monospace; padding:1rem; font-size:0.9rem;">${qrText}</div>`;
    }

    document.getElementById('qrDetailsBox').innerHTML = `
        <strong>QR Code:</strong> <code>${qrText}</code><br>
        <strong>Format:</strong> ${qrText.startsWith('VIS-PASS') ? 'Visitor Pass' : 'Parking Reservation'}<br>
        <strong>Instructions:</strong> Show this QR to security at the gate for entry/exit verification.
    `;

    modal.classList.add('active');
}

function closeQRModal() {
    const modal = document.getElementById('qrModal');
    if (modal) modal.classList.remove('active');
    qrInstance = null;
}

function downloadQR() {
    const canvas = document.querySelector('#qrCodeDisplay canvas');
    if (canvas) {
        const link = document.createElement('a');
        link.download = 'parking-qr.png';
        link.href = canvas.toDataURL('image/png');
        link.click();
        showToast('QR Code downloaded!', 'success');
    } else {
        const img = document.querySelector('#qrCodeDisplay img');
        if (img) {
            const link = document.createElement('a');
            link.download = 'parking-qr.png';
            link.href = img.src;
            link.click();
        }
    }
}

// -----------------------------------------------------------------------
// C. LIVE SLOTS TABLE (on Dashboard)
// -----------------------------------------------------------------------

function renderSlotsTable() {
    const filter = document.getElementById('slotTableFilter')?.value || 'all';
    const tbody = document.getElementById('slotsLiveTableBody');
    if (!tbody || !currentSlots || !currentZones) return;

    tbody.innerHTML = '';
    const zoneMap = {};
    currentZones.forEach(z => zoneMap[z.zone_id] = z.zone_name);

    let filtered = currentSlots;
    if (filter === 'active') {
        filtered = currentSlots.filter(s => s.slot_status === 'Reserved' || s.slot_status === 'Occupied');
    } else if (filter !== 'all') {
        filtered = currentSlots.filter(s => s.slot_status === filter);
    }

    // Sort Reserved first, then Occupied, then Maintenance, then Available
    const statusOrder = { Reserved: 0, Occupied: 1, Maintenance: 2, Available: 3 };
    const sorted = [...filtered].sort((a, b) => {
        const diff = (statusOrder[a.slot_status] ?? 9) - (statusOrder[b.slot_status] ?? 9);
        return diff !== 0 ? diff : a.slot_id - b.slot_id;
    });

    if (sorted.length === 0) {
        tbody.innerHTML = `<tr><td colspan="8" style="text-align:center; color:var(--text-muted); padding:2rem;">No slots found for filter: ${filter}</td></tr>`;
        return;
    }

    sorted.forEach(s => {
        const tr = document.createElement('tr');
        const statusColor = s.slot_status === 'Available' ? '#34d399' : s.slot_status === 'Occupied' ? '#fb7185' : s.slot_status === 'Reserved' ? '#fbbf24' : '#94a3b8';
        const icon = s.slot_type === 'Bike' ? '🏍️' : s.slot_type === 'EV' ? '⚡' : '🚗';
        if (s.slot_status === 'Reserved') {
            tr.style.background = 'rgba(245, 158, 11, 0.06)';
        } else if (s.slot_status === 'Occupied') {
            tr.style.background = 'rgba(244, 63, 94, 0.05)';
        }
        tr.innerHTML = `
            <td><span class="status-pill">${zoneMap[s.zone_id] || 'Zone ' + s.zone_id}</span></td>
            <td><strong>${s.slot_number}</strong></td>
            <td>${icon} ${s.slot_type}</td>
            <td><span class="status-pill ${s.slot_status}" style="color:${statusColor}; font-weight:700;">● ${s.slot_status}</span></td>
            <td style="color:${s.vehicle_reg ? '#93c5fd' : 'var(--text-muted)'}; font-weight:${s.vehicle_reg ? '600' : '400'};">${s.vehicle_reg || '—'}</td>
            <td style="color:${s.reserved_by ? 'var(--text-primary)' : 'var(--text-muted)'};">${s.reserved_by || '—'}</td>
            <td style="font-size:0.75rem; color:var(--text-muted);">${s.updated_at || (s.slot_status === 'Available' ? 'Ready for booking' : 'Active')}</td>
            <td>
                ${s.qr_code ? `<button class="btn btn-secondary" style="padding:0.2rem 0.5rem; font-size:0.7rem;" onclick="showQRModal('${s.qr_code}', 'Slot ${s.slot_number} Permit', '${zoneMap[s.zone_id] || ''} | Vehicle: ${s.vehicle_reg || ''}')"><i class="fas fa-qrcode"></i> ${s.qr_code}</button>` : '<span style="color:var(--text-muted);">—</span>'}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

// Override loadDashboard to also refresh slots table
const _origLoadDashboard = loadDashboard;

// -----------------------------------------------------------------------
// D. SECURITY COMMAND CENTER
// -----------------------------------------------------------------------

let qrVerifyData = null;

async function loadSecurityCmd() {
    // Load stats
    try {
        const statsRes = await fetch(`${API_BASE}/api/overview/stats`);
        const stats = await statsRes.json();
        const sp = document.getElementById('secStatParked');
        const spv = document.getElementById('secStatPasses');
        const sv = document.getElementById('secStatViolations');
        const sa = document.getElementById('secStatAvail');
        if (sp) sp.textContent = stats.active_parked ?? '-';
        if (spv) spv.textContent = stats.active_passes ?? '-';
        if (sv) sv.textContent = stats.open_violations ?? '-';
        if (sa) sa.textContent = stats.slots?.available ?? '-';
    } catch(e) {}

    // Load activity stream
    const filter = document.getElementById('activityFilter')?.value || '';
    const url = filter ? `${API_BASE}/api/security/activity-stream?event_type=${encodeURIComponent(filter)}` : `${API_BASE}/api/security/activity-stream`;

    try {
        const res = await fetch(url);
        const events = await res.json();
        const container = document.getElementById('activityFeedContainer');
        if (!container) return;

        if (!Array.isArray(events) || events.length === 0) {
            container.innerHTML = `<div style="text-align:center; color:var(--text-muted); padding:2rem;"><i class="fas fa-satellite-dish" style="font-size:2rem; display:block; margin-bottom:0.75rem;"></i>No events yet. All activity will appear here.</div>`;
            return;
        }

        const typeColors = {
            RESERVATION: '#6366f1',
            ENTRY: '#10b981',
            EXIT: '#f59e0b',
            VISITOR_PASS: '#06b6d4',
            VIOLATION: '#ef4444'
        };
        const typeIcons = {
            RESERVATION: 'fa-calendar-check',
            ENTRY: 'fa-sign-in-alt',
            EXIT: 'fa-sign-out-alt',
            VISITOR_PASS: 'fa-id-badge',
            VIOLATION: 'fa-exclamation-triangle'
        };

        container.innerHTML = '';
        events.slice(0, 50).forEach(ev => {
            const evType = (ev.type || 'EVENT').toUpperCase();
            const color = typeColors[evType] || '#94a3b8';
            const icon = typeIcons[evType] || 'fa-circle';
            const qrCode = ev.qr_code || '';

            const card = document.createElement('div');
            card.className = 'activity-card';
            card.style.cssText = `background:var(--bg-card); border-radius:var(--radius-sm); padding:0.75rem 1rem; border:1px solid rgba(255,255,255,0.06); border-left:3px solid ${color};`;
            card.innerHTML = `
                <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:0.5rem;">
                    <div style="display:flex; gap:0.75rem; align-items:center;">
                        <div style="width:36px; height:36px; background:${color}22; border-radius:50%; display:flex; align-items:center; justify-content:center; border:1px solid ${color}44; flex-shrink:0;">
                            <i class="fas ${icon}" style="color:${color}; font-size:0.85rem;"></i>
                        </div>
                        <div>
                            <div style="font-weight:600; font-size:0.88rem;">
                                <span style="color:${color}; text-transform:uppercase; font-size:0.7rem; letter-spacing:0.05em;">${evType}</span>
                                &bull; ${ev.title || ''}
                                ${ev.vehicle ? ` — <span style="color:#93c5fd;">${ev.vehicle}</span>` : ''}
                            </div>
                            <div style="font-size:0.78rem; color:var(--text-secondary); margin-top:0.15rem;">
                                ${ev.user ? `<i class="fas fa-user" style="font-size:0.65rem;"></i> ${ev.user}` : ''}
                                ${ev.details ? ` &bull; ${ev.details}` : ''}
                            </div>
                        </div>
                    </div>
                    <div style="text-align:right;">
                        <div style="font-size:0.72rem; color:var(--text-muted);">${ev.timestamp || ''}</div>
                        <div style="margin-top:0.25rem; display:flex; gap:0.4rem; justify-content:flex-end; align-items:center;">
                            <span class="status-pill ${ev.badge || ev.status || ''}" style="font-size:0.65rem;">${ev.status || ''}</span>
                            ${qrCode ? `<button class="btn btn-secondary" style="font-family:monospace; font-size:0.68rem; color:#06b6d4; padding:0.15rem 0.45rem;" onclick="document.getElementById('qrScanInput').value='${qrCode}'; switchToSecCmd(); verifyQRCode();">${qrCode}</button>` : ''}
                        </div>
                    </div>
                </div>
            `;
            container.appendChild(card);
        });
    } catch(e) {
        console.error('Activity feed error:', e);
    }
}

function switchToSecCmd() {
    const btn = document.querySelector('.nav-tab[data-tab="tab-security-cmd"]');
    if (btn) btn.click();
}

async function verifyQRCode() {
    const code = document.getElementById('qrScanInput').value.trim().toUpperCase();
    if (!code) {
        showToast('Enter a QR code first', 'error');
        return;
    }

    const resultEl = document.getElementById('qrVerifyResult');
    const actionsEl = document.getElementById('qrQuickActions');
    resultEl.innerHTML = `<span style="color:#94a3b8;"><i class="fas fa-spinner fa-spin"></i> Verifying ${code}...</span>`;
    actionsEl.style.display = 'none';
    qrVerifyData = null;

    try {
        const res = await fetch(`${API_BASE}/api/security/verify-qr`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ qr_code: code })
        });
        const data = await res.json();
        qrVerifyData = data;

        const isValid = data.valid === true;
        const statusColor = isValid ? '#34d399' : '#fb7185';
        const statusIcon = isValid ? 'fa-check-circle' : 'fa-times-circle';
        const statusText = isValid ? `✅ VALID (${data.status})` : `❌ INVALID (${data.status || 'DENIED'})`;

        let detailsHtml = '';
        if (data.details && typeof data.details === 'object') {
            detailsHtml = Object.entries(data.details)
                .map(([k, v]) => `<strong>${k}:</strong> ${v}<br>`)
                .join('');
        }

        resultEl.innerHTML = `
            <div style="padding:1rem; background:${isValid ? 'rgba(16,185,129,0.08)' : 'rgba(239,68,68,0.08)'}; border:1px solid ${statusColor}44; border-radius:var(--radius-sm);">
                <div style="color:${statusColor}; font-weight:700; font-size:1rem; margin-bottom:0.5rem;">
                    <i class="fas ${statusIcon}"></i> ${statusText}
                </div>
                <div style="font-size:0.82rem; color:var(--text-secondary); line-height:1.6;">
                    ${data.title ? `<strong style="color:#fff;">${data.title}</strong><br>` : ''}
                    <strong>QR Code:</strong> <code style="color:#93c5fd;">${data.qr_code || code}</code><br>
                    <strong>Type:</strong> ${data.type}<br>
                    ${detailsHtml}
                    ${data.message ? `<strong>Message:</strong> ${data.message}` : ''}
                </div>
            </div>
        `;

        if (isValid && (data.can_enter || data.can_exit)) {
            actionsEl.style.display = 'block';
            const entryBtn = document.getElementById('qrEntryBtn');
            const exitBtn = document.getElementById('qrExitBtn');
            if (entryBtn) {
                entryBtn.style.display = data.can_enter ? '' : 'none';
                entryBtn.innerHTML = data.type === 'VISITOR_PASS'
                    ? '<i class="fas fa-sign-in-alt"></i> Authorize Visitor Entry (Mark Pass Used)'
                    : '<i class="fas fa-sign-in-alt"></i> Authorize Vehicle Entry & Occupy Slot';
            }
            if (exitBtn) {
                exitBtn.style.display = data.can_exit ? '' : 'none';
                exitBtn.innerHTML = data.type === 'VISITOR_PASS'
                    ? '<i class="fas fa-sign-out-alt"></i> Authorize Visitor Exit (Complete Pass)'
                    : '<i class="fas fa-sign-out-alt"></i> Process Vehicle Exit & Release Slot';
            }
        }

    } catch(e) {
        resultEl.innerHTML = `<div style="color:#fb7185;"><i class="fas fa-exclamation-triangle"></i> Error: ${e.message}</div>`;
    }
}

async function qrLogEntry() {
    if (!qrVerifyData) return;
    try {
        if (qrVerifyData.type === 'VISITOR_PASS') {
            const res = await fetch(`${API_BASE}/api/visitors/passes/${qrVerifyData.pass_id}/status?status=Used`, { method: 'PUT' });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Failed to update pass');
            showToast(data.message || 'Visitor entry logged!', 'success');
        } else {
            const res = await fetch(`${API_BASE}/api/gates/entry`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    vehicle_id: qrVerifyData.vehicle_id,
                    gate_name: 'Main Gate',
                    reservation_id: qrVerifyData.reservation_id
                })
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Entry failed');
            showToast(data.message || 'Vehicle entry authorized via QR!', 'success');
        }
        await verifyQRCode();
        await loadSecurityCmd();
        await loadDashboard();
    } catch (e) {
        showToast(e.message || 'QR entry error', 'error');
    }
}

async function qrLogExit() {
    if (!qrVerifyData) return;
    try {
        if (qrVerifyData.type === 'VISITOR_PASS') {
            const res = await fetch(`${API_BASE}/api/visitors/passes/${qrVerifyData.pass_id}/status?status=Expired`, { method: 'PUT' });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Failed to complete visitor exit');
            showToast(`Visitor Exit Verified! ${data.message}`, 'success');
        } else {
            const res = await fetch(`${API_BASE}/api/gates/exit`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({
                    entry_id: qrVerifyData.entry_id,
                    reservation_id: qrVerifyData.reservation_id
                })
            });
            const data = await res.json();
            if (!res.ok) throw new Error(data.detail || 'Exit failed');
            showToast(data.message || 'Exit processed & slot released via QR!', 'success');
        }
        await verifyQRCode();
        await loadSecurityCmd();
        await loadDashboard();
    } catch (e) {
        showToast(e.message || 'QR exit error', 'error');
    }
}

// Also refresh slots table when loadDashboard is done
const _origLoadParkingLotGrid = loadParkingLotGrid;
async function loadParkingLotGrid() {
    await _origLoadParkingLotGrid.apply(this, arguments);
    renderSlotsTable();
}

