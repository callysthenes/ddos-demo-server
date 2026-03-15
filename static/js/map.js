// Map functionality using Leaflet

let map = null;
let scooterMarkers = {};

// Initialize map
function initMap() {
    // Create map centered on Madrid
    map = L.map('map').setView([40.4168, -3.7038], 14);

    // Add tile layer (OpenStreetMap)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);

    // Load scooter data
    loadScooters();

    // Refresh every 5 seconds
    setInterval(loadScooters, 5000);
}

// Load scooter data
async function loadScooters() {
    try {
        const response = await fetch('/api/map-data');
        const data = await response.json();

        updateStats(data.scooters);
        updateMapMarkers(data.scooters);
        updateScooterList(data.scooters);

    } catch (error) {
        console.error('Error loading scooter data:', error);
    }
}

// Update statistics
function updateStats(scooters) {
    const total = scooters.length;
    const available = scooters.filter(s => s.status === 'available').length;
    const rented = scooters.filter(s => s.status === 'rented').length;
    const maintenance = scooters.filter(s => s.status === 'maintenance').length;

    document.getElementById('total-count').textContent = total;
    document.getElementById('available-count').textContent = available;
    document.getElementById('rented-count').textContent = rented;
    document.getElementById('maintenance-count').textContent = maintenance;
}

// Update map markers
function updateMapMarkers(scooters) {
    scooters.forEach(scooter => {
        const markerKey = scooter.id;

        // Determine marker color based on status
        let markerColor = '#4CAF50'; // green for available
        if (scooter.status === 'rented') {
            markerColor = '#FF9800'; // orange
        } else if (scooter.status === 'maintenance') {
            markerColor = '#f44336'; // red
        }

        // Create custom icon
        const customIcon = L.divIcon({
            className: 'custom-marker',
            html: `<div style="
                background-color: ${markerColor};
                width: 30px;
                height: 30px;
                border-radius: 50%;
                border: 3px solid white;
                box-shadow: 0 2px 5px rgba(0,0,0,0.3);
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                font-weight: bold;
                font-size: 12px;
            ">⚡</div>`,
            iconSize: [30, 30],
            iconAnchor: [15, 15]
        });

        // Check if marker already exists
        if (scooterMarkers[markerKey]) {
            // Update marker position
            scooterMarkers[markerKey].setLatLng([scooter.location.lat, scooter.location.lon]);
        } else {
            // Create new marker
            const marker = L.marker(
                [scooter.location.lat, scooter.location.lon],
                { icon: customIcon }
            ).addTo(map);

            // Add popup
            const popupContent = `
                <div style="min-width: 200px;">
                    <h3 style="margin: 0 0 10px 0; color: #667eea;">${scooter.model}</h3>
                    <p style="margin: 5px 0;"><strong>ID:</strong> ${scooter.id}</p>
                    <p style="margin: 5px 0;"><strong>Battery:</strong> ${scooter.battery_level}%</p>
                    <p style="margin: 5px 0;"><strong>Status:</strong> ${scooter.status}</p>
                    ${scooter.status === 'available' ? `<a href="/book?id=${scooter.id}" style="display: inline-block; margin-top: 10px; padding: 5px 15px; background: #667eea; color: white; text-decoration: none; border-radius: 4px;">Book Now</a>` : ''}
                </div>
            `;

            marker.bindPopup(popupContent);
            scooterMarkers[markerKey] = marker;
        }
    });
}

// Update scooter list
function updateScooterList(scooters) {
    const container = document.getElementById('scooter-list-content');
    container.innerHTML = '';

    // Sort by status (available first) and then by ID
    const sortedScooters = [...scooters].sort((a, b) => {
        if (a.status === 'available' && b.status !== 'available') return -1;
        if (a.status !== 'available' && b.status === 'available') return 1;
        return a.id.localeCompare(b.id);
    });

    sortedScooters.slice(0, 8).forEach(scooter => {
        const item = document.createElement('div');
        item.className = 'scooter-list-item';

        let borderColor = '#4CAF50';
        if (scooter.status === 'rented') {
            borderColor = '#FF9800';
        } else if (scooter.status === 'maintenance') {
            borderColor = '#f44336';
        }

        item.style.borderLeftColor = borderColor;

        item.innerHTML = `
            <h4>${scooter.model}</h4>
            <p><strong>ID:</strong> ${scooter.id}</p>
            <p><strong>Battery:</strong> ${scooter.battery_level}%</p>
            <p><strong>Status:</strong> ${scooter.status}</p>
            ${scooter.status === 'available' ? `<a href="/book?id=${scooter.id}" style="display: inline-block; margin-top: 0.5rem; padding: 0.25rem 0.75rem; background: #667eea; color: white; text-decoration: none; border-radius: 4px; font-size: 0.875rem;">Book</a>` : ''}
        `;

        container.appendChild(item);
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', initMap);
