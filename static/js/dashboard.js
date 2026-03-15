// Dashboard JavaScript with SSE and Chart.js

let eventSource = null;
let charts = {};

// Chart configuration
const chartDefaults = {
    responsive: true,
    maintainAspectRatio: false,
    animation: {
        duration: 300
    },
    plugins: {
        legend: {
            display: false
        }
    }
};

// Initialize charts
function initCharts() {
    // Request Rate Chart (Line)
    charts.requestRate = new Chart(document.getElementById('request-rate-chart'), {
        type: 'line',
        data: {
            labels: Array(20).fill(''),
            datasets: [{
                data: Array(20).fill(0),
                borderColor: '#00d9ff',
                backgroundColor: 'rgba(0, 217, 255, 0.1)',
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            ...chartDefaults,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    ticks: { color: '#a0a0a0' }
                },
                x: {
                    display: false
                }
            }
        }
    });

    // Response Time Chart (Bar)
    charts.responseTime = new Chart(document.getElementById('response-time-chart'), {
        type: 'bar',
        data: {
            labels: ['Avg', 'p50', 'p95', 'p99'],
            datasets: [{
                data: [0, 0, 0, 0],
                backgroundColor: ['#00d9ff', '#00ff88', '#ffaa00', '#ff4444']
            }]
        },
        options: {
            ...chartDefaults,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    ticks: { color: '#a0a0a0' }
                },
                x: {
                    ticks: { color: '#a0a0a0' }
                }
            }
        }
    });

    // Connections Chart (Doughnut)
    charts.connections = new Chart(document.getElementById('connections-chart'), {
        type: 'doughnut',
        data: {
            labels: ['Active', 'Available'],
            datasets: [{
                data: [0, 100],
                backgroundColor: ['#00d9ff', 'rgba(255,255,255,0.1)']
            }]
        },
        options: {
            ...chartDefaults,
            plugins: {
                legend: {
                    display: true,
                    position: 'bottom',
                    labels: { color: '#a0a0a0' }
                }
            }
        }
    });

    // Status Codes Chart (Pie)
    charts.statusCodes = new Chart(document.getElementById('status-codes-chart'), {
        type: 'pie',
        data: {
            labels: ['2xx', '4xx', '5xx'],
            datasets: [{
                data: [100, 0, 0],
                backgroundColor: ['#4CAF50', '#FF9800', '#f44336']
            }]
        },
        options: {
            ...chartDefaults,
            plugins: {
                legend: {
                    display: true,
                    position: 'bottom',
                    labels: { color: '#a0a0a0' }
                }
            }
        }
    });

    // Top IPs Chart (Bar)
    charts.topIps = new Chart(document.getElementById('top-ips-chart'), {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Requests',
                data: [],
                backgroundColor: '#00d9ff'
            }]
        },
        options: {
            ...chartDefaults,
            indexAxis: 'y',
            scales: {
                x: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    ticks: { color: '#a0a0a0' }
                },
                y: {
                    ticks: { color: '#a0a0a0' }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });

    // Endpoints Chart (Bar)
    charts.endpoints = new Chart(document.getElementById('endpoints-chart'), {
        type: 'bar',
        data: {
            labels: [],
            datasets: [{
                label: 'Requests',
                data: [],
                backgroundColor: '#00ff88'
            }]
        },
        options: {
            ...chartDefaults,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.1)' },
                    ticks: { color: '#a0a0a0' }
                },
                x: {
                    ticks: {
                        color: '#a0a0a0',
                        maxRotation: 45
                    }
                }
            },
            plugins: {
                legend: { display: false }
            }
        }
    });
}

// Update dashboard metrics
function updateDashboard(data) {
    // Update text values
    document.getElementById('request-rate').textContent = data.requests_last_second.toLocaleString();
    document.getElementById('avg-rate').textContent = data.avg_rate.toFixed(1);
    document.getElementById('response-time').textContent = (data.avg_response_time * 1000).toFixed(0);
    document.getElementById('p95-response-time').textContent = (data.p95_response_time * 1000).toFixed(0);
    document.getElementById('active-connections').textContent = data.active_connections.toLocaleString();
    document.getElementById('unique-ips').textContent = data.unique_ips.toLocaleString();
    document.getElementById('total-requests').textContent = data.requests_total.toLocaleString();
    document.getElementById('total-requests-footer').textContent = data.requests_total.toLocaleString();

    // Calculate error rate
    const totalRequests = data.total_2xx + data.total_4xx + data.total_5xx;
    const errorRate = totalRequests > 0 ? ((data.total_4xx + data.total_5xx) / totalRequests * 100).toFixed(1) : 0;
    document.getElementById('error-rate').textContent = errorRate;

    // Update uptime
    document.getElementById('uptime').textContent = formatUptime(data.uptime_seconds);
    document.getElementById('last-update').textContent = new Date().toLocaleTimeString();

    // Update request rate chart
    const rateData = charts.requestRate.data.datasets[0].data;
    rateData.shift();
    rateData.push(data.requests_last_second);
    charts.requestRate.update('none');

    // Update response time chart
    charts.responseTime.data.datasets[0].data = [
        data.avg_response_time * 1000,
        data.p50_response_time * 1000,
        data.p95_response_time * 1000,
        data.p99_response_time * 1000
    ];
    charts.responseTime.update('none');

    // Update connections chart
    charts.connections.data.datasets[0].data = [data.active_connections, Math.max(0, 1000 - data.active_connections)];
    charts.connections.update('none');

    // Update status codes chart
    charts.statusCodes.data.datasets[0].data = [data.total_2xx, data.total_4xx, data.total_5xx];
    charts.statusCodes.update('none');

    // Update top IPs chart
    const topIps = data.top_ips.slice(0, 5);
    charts.topIps.data.labels = topIps.map(ip => ip.ip.length > 15 ? ip.ip.substring(0, 15) + '...' : ip.ip);
    charts.topIps.data.datasets[0].data = topIps.map(ip => ip.requests);
    charts.topIps.data.datasets[0].backgroundColor = topIps.map(ip => ip.blocked ? '#ff4444' : '#00d9ff');
    charts.topIps.update('none');

    // Update endpoints chart
    const topEndpoints = data.top_endpoints.slice(0, 5);
    charts.endpoints.data.labels = topEndpoints.map(ep => ep.endpoint.length > 20 ? ep.endpoint.substring(0, 20) + '...' : ep.endpoint);
    charts.endpoints.data.datasets[0].data = topEndpoints.map(ep => ep.requests);
    charts.endpoints.update('none');

    // Update attack alert
    const alertBanner = document.getElementById('attack-alert');
    if (data.attack_detected) {
        alertBanner.style.display = 'flex';
        document.getElementById('attack-type').textContent = data.attack_type + ' - ' + data.attack_message;
    } else {
        alertBanner.style.display = 'none';
    }
}

// Format uptime
function formatUptime(seconds) {
    const hours = Math.floor(seconds / 3600);
    const minutes = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);

    if (hours > 0) {
        return `${hours}h ${minutes}m ${secs}s`;
    } else if (minutes > 0) {
        return `${minutes}m ${secs}s`;
    } else {
        return `${secs}s`;
    }
}

// Setup SSE connection
function setupEventSource() {
    const statusIndicator = document.querySelector('.status-indicator');
    const statusText = document.querySelector('.status-text');

    eventSource = new EventSource('/stats/stream');

    eventSource.onopen = () => {
        statusIndicator.classList.remove('disconnected');
        statusIndicator.classList.add('connected');
        statusText.textContent = 'Connected';
    };

    eventSource.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            updateDashboard(data);
        } catch (e) {
            console.error('Error parsing SSE data:', e);
        }
    };

    eventSource.onerror = (error) => {
        console.error('SSE error:', error);
        statusIndicator.classList.remove('connected');
        statusIndicator.classList.add('disconnected');
        statusText.textContent = 'Disconnected - Reconnecting...';

        // Reconnect after delay
        setTimeout(() => {
            if (eventSource.readyState === EventSource.CLOSED) {
                setupEventSource();
            }
        }, 3000);
    };
}

// Initialize dashboard on page load
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    setupEventSource();
});

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (eventSource) {
        eventSource.close();
    }
});
