# DDOS Demo Server - Design Specification

**Date:** 2026-03-15
**Status:** Approved
**Purpose:** Educational web server demonstrating DDoS attack effects for classroom instruction

---

## Overview

A Flask-based electric scooter rental website designed for educational DDoS demonstrations. The server provides real-time visibility into attack effects through both terminal output and a web dashboard, allowing students to observe how volumetric and Layer 7 attacks impact web infrastructure.

**Educational Goals:**
- Demonstrate volumetric attacks (traffic saturation)
- Demonstrate Layer 7 application attacks
- Show real-time impact on server metrics
- Teach mitigation strategies through observation

**Target Audience:** Cybersecurity students in classroom setting
**Deployment:** Classroom network (server on instructor machine, students attack from their laptops)

---

## Architecture

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Python Flask Server                       │
│  ┌─────────────────────────────────────────────────────┐    │
│  │           Scooter Rental Website                    │    │
│  │  • Homepage (/)                                     │    │
│  │  • Fleet status (/api/fleet)                       │    │
│  │  • Booking form (/book)                            │    │
│  │  • Real-time map (/map)                            │    │
│  └─────────────────────────────────────────────────────┘    │
│                          ↓                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │         Metrics Tracking Middleware                 │    │
│  │  • Request counting & timing                        │    │
│  │  • Connection tracking (IP, endpoint, status)       │    │
│  │  • Error rate monitoring                            │    │
│  │  • Sliding window rate calculations                 │    │
│  └─────────────────────────────────────────────────────┘    │
│                          ↓                                   │
│  ┌──────────────────┐              ┌──────────────────┐     │
│  │  Terminal Output  │              │  Web Dashboard   │     │
│  │  • Color-coded    │              │  /stats endpoint │     │
│  │    live stats     │              │  • Chart.js      │     │
│  │  • Attack alerts  │              │    graphs        │     │
│  │  • Request log    │              │  • Real-time     │     │
│  └──────────────────┘              │    updates       │     │
│                                    └──────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

### Tech Stack

- **Backend:** Python 3.10+, Flask 3.x
- **Frontend:** HTML/CSS/JS, Chart.js for graphs
- **Real-time:** Server-Sent Events (SSE) for dashboard updates
- **No external dependencies** beyond Flask and Chart.js (CDN)

---

## Components

### 1. Flask Application (`server.py`)

Main web server with multi-threaded mode enabled.

**Key Features:**
- Request tracking middleware wrapper
- Route handlers for all pages/APIs
- Background thread for terminal output
- SSE endpoint for dashboard updates
- Configuration via environment variables

**Configuration Options:**
```bash
PORT=8000                    # Server port
HOST=0.0.0.0                 # Listen on all interfaces
ENABLE_RATE_LIMIT=false      # Add rate limiting protection
DB_QUERY_DELAY_MS=150        # Simulate DB query delay
CONNECTION_TIMEOUT=30        # For slowloris demo
MAX_QUEUE_SIZE=1000          # Before 503 errors
STATS_REFRESH_MS=500         # SSE push interval
TERMINAL_REFRESH_SEC=1       # Terminal output rate
RATE_LIMIT_ALGORITHM=sliding_window  # token_bucket, sliding_window, fixed_window
```

**Thread Safety:**
- `threading.Lock()` for metrics dictionary updates
- `collections.deque` (thread-safe for appends/pops) for response times
- `set()` and `dict()` wrapped in locks for connection tracking

### 2. Metrics Collector (`metrics.py`)

Thread-safe metrics tracking and analysis.

**Data Structures:**
```python
metrics = {
    'requests_total': int,
    'requests_last_second': int,
    'active_connections': int,
    'unique_ips': set,
    'response_times': deque,  # last 1000 requests
    'status_codes': Counter,  # 200, 404, 500, etc.
    'endpoints': Counter,     # which endpoints hit
    'blocked_ips': set,       # rate-limited IPs
}
```

**Metrics Collected:**
- Request rate (total, success, errors)
- Response performance (avg, p50, p95, p99)
- Connection tracking (active, unique IPs)
- Resource indicators (queue depth, error rate)
- Per-endpoint breakdown
- Per-IP request tracking

**Attack Detection Algorithms:**
- **Spike Detection:** `current > 3x average AND current > 100 req/s`
- **High Error Rate:** `error_rate > 10% for 10+ seconds`
- **Suspicious Patterns:** Single IP > 50 req/s, repeated user-agents

### 3. Scooter Website

**Pages & Endpoints:**

| Path | Method | Purpose |
|------|--------|---------|
| `/` | GET | Homepage with hero, featured scooters |
| `/api/fleet` | GET | JSON API returning available scooters |
| `/api/scooter/<id>` | GET | Individual scooter details |
| `/book` | GET | Booking form page |
| `/api/book` | POST | Reservation endpoint (simulated) |
| `/map` | GET | Live map showing scooter locations |
| `/stats` | GET | Real-time monitoring dashboard |
| `/stats/stream` | GET | SSE endpoint for live updates |

**Mock Data:**
- 15-20 scooter objects with realistic data
- Attributes: id, model, battery_level, location (lat/lon), status
- Locations centered on major city (configurable)
- Simulated movement for map

**API Contracts:**

```json
# GET /api/fleet Response
{
  "scooters": [
    {
      "id": "scooter-001",
      "model": "X500 Pro",
      "battery_level": 87,
      "location": {"lat": 40.4168, "lon": -3.7038},
      "status": "available"
    }
  ],
  "total": 15,
  "available": 12
}

# GET /api/scooter/<id> Response
{
  "id": "scooter-001",
  "model": "X500 Pro",
  "battery_level": 87,
  "location": {"lat": 40.4168, "lon": -3.7038},
  "status": "available",
  "last_seen": "2026-03-15T10:30:00Z"
}

# POST /api/book Request
{
  "scooter_id": "scooter-001",
  "name": "John Doe",
  "email": "john@example.com",
  "duration_minutes": 30
}

# POST /api/book Response (success)
{
  "success": true,
  "booking_id": "booking-12345",
  "scooter_id": "scooter-001",
  "unlock_code": "4829",
  "estimated_cost": 4.50
}
```

### 4. Terminal Output

**Terminal Output Implementation:**
- Uses ANSI escape sequences for colors and screen clearing
- Compatible with most terminal emulators
- Refreshes every 1-2 seconds using `os.system('clear')`

**Real-time terminal display (refreshes every 1-2 seconds):**

```
┌────────────────────────────────────────────────────────────┐
│ ⚠️  ATTACK DETECTED - High request volume                  │
├────────────────────────────────────────────────────────────┤
│ 📊 Traffic:   ████░░░░░░ 847 req/sec  (avg: 127)           │
│ ✅ Success:   ████████░░ 723/sec                           │
│ ❌ Errors:    ██░░░░░░░░ 124/sec (14.6%)                   │
│ ⏱️  Latency:   ████░░░░░░ avg: 1.2s  p95: 3.4s            │
│ 🔗 Connect:    ██████░░░░ 234 active                       │
│ 🌍 IPs:        1 unique (suspicious!)                      │
├────────────────────────────────────────────────────────────┤
│ TOP ENDPOINTS:                                            │
│  • /api/fleet          623/sec                            │
│  • /api/scooter/42     198/sec                            │
│  • /                   26/sec                             │
├────────────────────────────────────────────────────────────┤
│ TOP IPs (last 10s):                                       │
│  • 192.168.1.105      812 requests  ⚠️ BLOCKED            │
│  • 192.168.1.42        35 requests                       │
└────────────────────────────────────────────────────────────┘
```

**Color Coding:**
- 🟢 Green: Normal operation
- 🟡 Yellow: Warning (elevated traffic)
- 🔴 Red: Attack detected
- 🔵 Blue: Info/updates

### 5. Web Dashboard (`/stats`)

**Real-time dashboard with SSE updates (every 500ms):**

- **Request Rate:** Live line chart showing current vs average
- **Response Time:** Histogram with avg, p50, p95, p99
- **Active Connections:** Gauge showing current connections
- **Error Rate:** Pie chart (2xx vs 4xx vs 5xx)
- **Top Attackers:** Bar chart of IPs by request count
- **Endpoint Breakdown:** Bar chart showing request distribution

**Technology:**
- Chart.js (CDN) for graphs
- Server-Sent Events (SSE) for real-time updates
- Responsive design for classroom projection
- Browser requirements: Modern browsers with ES6 and SSE support (Chrome 50+, Firefox 57+, Safari 11+)
- SSE reconnection: Auto-reconnect with exponential backoff (1s, 2s, 4s, max 30s)

---

## File Structure

```
ddos-demo-server/
├── server.py              # Main Flask application
├── metrics.py             # Metrics collection and tracking
├── templates/
│   ├── index.html         # Homepage
│   ├── book.html          # Booking form
│   ├── map.html           # Live map
│   └── dashboard.html     # Stats dashboard
├── static/
│   ├── css/
│   │   └── styles.css     # Custom styles
│   └── js/
│       ├── dashboard.js   # Dashboard logic (SSE, Chart.js)
│       └── map.js         # Map functionality
├── data.py                # Mock scooter data
├── requirements.txt       # Dependencies
├── README.md              # Setup instructions
└── run.sh                 # Launch script
```

---

## Attack Scenarios

### 1. Volumetric Attack (High Requests/Second)

**Manifestation:**
- Request rate graph spikes vertically
- Response time histogram shifts right (increased latency)
- Error rate grows as server struggles
- Active connections gauge hits maximum
- Terminal shows: "ATTACK DETECTED - Volume spike"

**Indicators:**
- 2,000+ req/sec from multiple IPs
- Response times >5 seconds
- Error rate >15%
- Maximum active connections

### 2. Slowloris (Slow Connection Attack)

**Manifestation:**
- Many connections stay open for >30 seconds
- Active connections hit maximum
- New requests queue up
- Low actual request rate (connections are idle)
- Server appears "frozen"

**Indicators:**
- 900+ active connections but low request rate
- Connections from same IPs
- Queue depth grows
- Legitimate requests timeout

### 3. Application Layer (Specific Endpoint Flood)

**Manifestation:**
- One endpoint dominates traffic (95%+)
- Other endpoints still responsive
- Response time spike on targeted endpoint only
- Endpoint breakdown shows extreme skew

**Indicators:**
- `/api/fleet` receiving 1,000+ req/sec
- Other endpoints <50 req/sec
- Database query delay amplifies impact

---

## Error Handling

### Graceful Degradation

The server continues operating under stress to show attack progression:

**High Load:**
- Response times increase (shown in dashboard)
- Queue grows (visible in terminal)
- Some requests timeout (504 Gateway Timeout)
- Eventually: 503 Service Unavailable

**Resource Exhaustion:**
- Memory: Track heap usage, warn at 80%
- Connections: Limit to system max (~1000)
- File descriptors: Monitor and warn

**Malformed Input:**
- Invalid scooter IDs → 404
- Missing required fields → 400
- SQL injection attempts → Log and return 400
- Path traversal → Log and return 403

---

## Testing & Validation

### Pre-Class Checklist

- [ ] Server starts without errors
- [ ] Homepage loads in browser
- [ ] Dashboard updates in real-time
- [ ] Terminal output refreshes correctly
- [ ] Server accessible from network (not just localhost)
- [ ] Firewall allows port 8000 (or configured port)
- [ ] Students can resolve server IP

### Smoke Tests

```bash
# Load homepage → expect 200
curl http://localhost:8000/

# Fetch /api/fleet → expect valid JSON
curl http://localhost:8000/api/fleet

# Load /stats → expect dashboard renders
curl http://localhost:8000/stats
```

---

## Deployment Instructions

### For Instructor

```bash
# 1. Navigate to project
cd ddos-demo-server

# 2. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Find local IP
ip addr show | grep inet

# 5. Start server
HOST=0.0.0.0 PORT=8000 python server.py
```

### For Students

Provide students with:
```bash
SERVER_IP="192.168.1.105"  # Instructor's IP
SERVER_PORT="8000"

# Simple test
curl http://$SERVER_IP:$SERVER_PORT/api/fleet

# Attack script (you provide)
python attack.py --target $SERVER_IP:$SERVER_PORT --type volumetric
```

---

## Security & Ethical Considerations

### ⚠️ EDUCATIONAL USE ONLY

This server is designed for educational purposes to demonstrate DDoS attacks.

**Rules:**
1. Only attack the designated demo server
2. Never attack production systems or websites
3. DDoS attacks are illegal in most jurisdictions
4. This lesson teaches DEFENSE through understanding attacks
5. All testing must be in an isolated lab environment

**Built-in Safeguards:**
- Binds to classroom network only (not internet-accessible)
- No actual payment processing or databases
- No persistent user data
- Warning banners on all interfaces
- Rate limiting can be enabled for safety

**Recommended Class Structure:**

1. **Introduction (5 min)** - Learning objectives, legal/ethical boundaries
2. **Baseline (5 min)** - Normal server metrics, students browse site
3. **Attack Demo (15 min)** - Volumetric, Slowloris, Layer 7 attacks
4. **Mitigation (10 min)** - Rate limiting, timeouts, caching, cloud protection
5. **Q&A (5 min)** - Review lessons, incident response discussion

---

## Success Criteria

The system is successful when:

1. **Observability:** Students can clearly see attack effects in real-time (terminal + dashboard)
2. **Differentiation:** Different attack types show distinct patterns
3. **Stability:** Server continues operating under stress (doesn't immediately crash)
4. **Simplicity:** Code is understandable for cybersecurity students (not overly complex)
5. **Safety:** Can only be used in isolated classroom environment

---

## Next Steps

This design specification is approved. Next phase:
1. Create detailed implementation plan
2. Build Flask server with metrics tracking
3. Implement scooter website pages
4. Build terminal reporter
5. Create web dashboard with SSE
6. Test with various attack scenarios
7. Document classroom setup
