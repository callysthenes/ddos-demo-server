# DDoS Demo Server

An educational Flask-based web server designed to demonstrate DDoS attack effects in a classroom environment. The server simulates an electric scooter rental website with real-time metrics tracking and visualization.

## ⚠️ EDUCATIONAL USE ONLY

This server is designed for educational purposes to demonstrate DDoS attacks in a controlled classroom environment.

**Rules:**
1. Only attack the designated demo server
2. Never attack production systems or websites
3. DDoS attacks are illegal in most jurisdictions
4. This lesson teaches DEFENSE through understanding attacks
5. All testing must be in an isolated lab environment

## Features

- **Realistic Website**: Electric scooter rental service with booking, map, and fleet management
- **Real-time Metrics**: Terminal output with color-coded statistics
- **Web Dashboard**: Live monitoring with Chart.js graphs
- **SSE Streaming**: Server-Sent Events for real-time updates
- **Attack Detection**: Automatic detection of volumetric, Slowloris, and Layer 7 attacks
- **Thread-Safe**: Multi-threaded metrics collection

## Quick Start

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Installation

```bash
# Clone or navigate to the project directory
cd ddos-demo-server

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### Running the Server

```bash
# Basic start (defaults to port 8000)
python server.py

# Custom configuration
HOST=0.0.0.0 PORT=8000 python server.py

# With database query delay simulation
DB_QUERY_DELAY_MS=150 python server.py
```

The server will start and display:
- Terminal-based real-time metrics (refreshes every 1-2 seconds)
- Color-coded attack detection
- Per-endpoint and per-IP statistics

### Access the Application

Once the server is running, open your browser:

- **Website**: http://localhost:8000/
- **Live Map**: http://localhost:8000/map
- **Booking**: http://localhost:8000/book
- **Dashboard**: http://localhost:8000/stats

## Configuration

Environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `HOST` | 0.0.0.0 | Listen address |
| `PORT` | 8000 | Server port |
| `DB_QUERY_DELAY_MS` | 150 | Simulated database delay (milliseconds) |
| `STATS_REFRESH_MS` | 500 | Dashboard update interval (milliseconds) |
| `TERMINAL_REFRESH_SEC` | 1 | Terminal refresh rate (seconds) |

## API Endpoints

| Path | Method | Description |
|------|--------|-------------|
| `/` | GET | Homepage |
| `/api/fleet` | GET | List available scooters |
| `/api/scooter/<id>` | GET | Get scooter details |
| `/book` | GET | Booking page |
| `/api/book` | POST | Submit booking |
| `/map` | GET | Live map page |
| `/api/map-data` | GET | Scooter location data |
| `/stats` | GET | Dashboard page |
| `/stats/data` | GET | Current metrics (JSON) |
| `/stats/stream` | GET | SSE endpoint for real-time updates |
| `/health` | GET | Health check |

## Metrics Collected

The server tracks the following metrics:

- **Request Rate**: Total requests, requests per second, average rate
- **Response Times**: Average, p50, p95, p99 percentiles
- **Connections**: Active connections, unique IPs
- **Status Codes**: 2xx, 4xx, 5xx breakdown
- **Endpoints**: Request distribution by endpoint
- **IP Tracking**: Top requesters per IP address

## Attack Detection

The server automatically detects:

1. **Volumetric Attacks**: Sudden spike in request rate (>3x average AND >100 req/sec)
2. **High Error Rate**: Error rate >10% for 10+ seconds
3. **Suspicious IP**: Single IP making >50 requests per second

## Classroom Setup

### For Instructors

```bash
# 1. Find your local IP
ip addr show | grep inet

# 2. Start server on all interfaces
HOST=0.0.0.0 PORT=8000 python server.py

# 3. Provide students with:
# - Server IP address
# - Port number
# - Attack scripts (you provide)
```

### For Students

```bash
# Test connectivity
curl http://SERVER_IP:8000/api/fleet

# Run attack script (provided by instructor)
python attack.py --target SERVER_IP:8000 --type volumetric
```

## Recommended Class Structure

1. **Introduction (5 min)**: Learning objectives, legal/ethical boundaries
2. **Baseline (5 min)**: Normal server metrics, students browse site
3. **Attack Demo (15 min)**: Volumetric, Slowloris, Layer 7 attacks
4. **Mitigation (10 min)**: Rate limiting, timeouts, caching, cloud protection
5. **Q&A (5 min)**: Review lessons, incident response discussion

## Troubleshooting

### Server not accessible from other machines

```bash
# Ensure firewall allows port 8000
sudo ufw allow 8000/tcp

# Or disable firewall temporarily (classroom only!)
sudo ufw disable
```

### Dashboard not updating

- Check browser console for SSE errors
- Verify `/stats/stream` endpoint returns data
- Try refreshing the page

### Terminal output not showing colors

- Ensure your terminal supports ANSI colors
- Try a different terminal emulator

## Project Structure

```
ddos-demo-server/
├── server.py              # Main Flask application
├── metrics.py             # Metrics collection and tracking
├── data.py                # Mock scooter data
├── requirements.txt       # Dependencies
├── README.md              # This file
├── templates/
│   ├── index.html         # Homepage
│   ├── book.html          # Booking form
│   ├── map.html           # Live map
│   └── dashboard.html     # Stats dashboard
└── static/
    ├── css/
    │   └── styles.css     # Custom styles
    └── js/
        ├── dashboard.js   # Dashboard logic (SSE, Chart.js)
        └── map.js         # Map functionality (Leaflet)
```

## Technologies Used

- **Backend**: Python 3.10+, Flask 3.x
- **Frontend**: HTML/CSS/JavaScript
- **Charts**: Chart.js (CDN)
- **Maps**: Leaflet.js (CDN)
- **Real-time**: Server-Sent Events (SSE)
- **Data**: Mock data (no database)

## License

Educational use only. See LICENSE file for details.

## Contributing

This is an educational project. Feel free to submit issues and pull requests for improvements.

## Acknowledgments

Designed for cybersecurity education to help students understand DDoS attacks and defense strategies in a safe, controlled environment.
