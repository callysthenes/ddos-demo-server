"""
DDoS Demo Server - Electric Scooter Rental Website
Educational server demonstrating DDoS attack effects
"""

import os
import sys
import time
import threading
import json
from datetime import datetime
from flask import Flask, render_template, jsonify, request, Response
import random

from metrics import MetricsCollector
from data import SCOOTER_FLEET, get_scooter_by_id, get_available_scooters, get_fleet_stats


# Configuration
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", 8000))
DB_QUERY_DELAY_MS = int(os.getenv("DB_QUERY_DELAY_MS", 150))
STATS_REFRESH_MS = int(os.getenv("STATS_REFRESH_MS", 500))
TERMINAL_REFRESH_SEC = int(os.getenv("TERMINAL_REFRESH_SEC", 1))

# Initialize Flask app
app = Flask(__name__)

# Initialize metrics collector
metrics = MetricsCollector()


# ANSI Color codes
class Colors:
    RESET = "\033[0m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"
    BOLD = "\033[1m"


def get_client_ip() -> str:
    """Get client IP address"""
    if request.headers.get("X-Forwarded-For"):
        return request.headers.get("X-Forwarded-For").split(",")[0].strip()
    return request.remote_addr or "unknown"


@app.before_request
def before_request():
    """Track incoming requests"""
    ip = get_client_ip()
    endpoint = request.path
    request.start_time = time.time()
    request.metrics_ip = ip
    request.metrics_endpoint = endpoint

    metrics.record_request(ip, endpoint, 0, 0)


@app.after_request
def after_request(response):
    """Track response completion"""
    if hasattr(request, 'start_time'):
        response_time = time.time() - request.start_time
        ip = getattr(request, 'metrics_ip', 'unknown')
        endpoint = getattr(request, 'metrics_endpoint', request.path)

        # Update response time and status code
        with metrics.lock:
            # Update the last response time
            if metrics.response_times:
                metrics.response_times[-1] = response_time

            # Update status code
            metrics.status_codes[response.status_code] += 1

        metrics.record_response()

    return response


def terminal_reporter():
    """Background thread that prints metrics to terminal"""
    time.sleep(2)  # Wait for server to start

    while True:
        os.system('clear')

        m = metrics.get_metrics()

        # Print header
        if m['attack_detected']:
            print(f"{Colors.RED}{Colors.BOLD}⚠️  ATTACK DETECTED - {m['attack_type'].upper()}{Colors.RESET}")
        else:
            print(f"{Colors.GREEN}{Colors.BOLD}✓ Server Operating Normally{Colors.RESET}")

        print(f"{Colors.CYAN}{'─' * 64}{Colors.RESET}")
        print(f"{Colors.BOLD}DDoS Demo Server - Electric Scooter Rentals{Colors.RESET}")
        print(f"Uptime: {m['uptime_seconds']:.0f}s | {datetime.now().strftime('%H:%M:%S')}")
        print(f"{Colors.CYAN}{'─' * 64}{Colors.RESET}")

        # Traffic metrics
        rate_color = Colors.GREEN
        if m['requests_last_second'] > 50:
            rate_color = Colors.YELLOW
        if m['requests_last_second'] > 100:
            rate_color = Colors.RED

        print(f"\n{Colors.BOLD}📊 TRAFFIC METRICS:{Colors.RESET}")
        print(f"  Request Rate: {rate_color}{m['requests_last_second']:,} req/sec{Colors.RESET} (avg: {m['avg_rate']:.1f})")
        print(f"  Total Requests: {Colors.WHITE}{m['requests_total']:,}{Colors.RESET}")

        # Error rate
        total_requests = m['total_2xx'] + m['total_4xx'] + m['total_5xx']
        error_rate = ((m['total_4xx'] + m['total_5xx']) / total_requests * 100) if total_requests > 0 else 0
        error_color = Colors.GREEN if error_rate < 5 else Colors.YELLOW if error_rate < 10 else Colors.RED
        print(f"  Success Rate: {Colors.GREEN}{m['total_2xx']:,}{Colors.RESET}")
        print(f"  Error Rate: {error_color}{m['total_4xx'] + m['total_5xx']:,} ({error_rate:.1f}%){Colors.RESET}")

        # Response times
        latency_color = Colors.GREEN
        if m['avg_response_time'] > 0.5:
            latency_color = Colors.YELLOW
        if m['avg_response_time'] > 1.0:
            latency_color = Colors.RED
        print(f"  Response Time: {latency_color}avg: {m['avg_response_time']*1000:.0f}ms  p95: {m['p95_response_time']*1000:.0f}ms{Colors.RESET}")

        # Connections
        print(f"  Active Connections: {Colors.CYAN}{m['active_connections']}{Colors.RESET}")
        print(f"  Unique IPs: {Colors.CYAN}{m['unique_ips']}{Colors.RESET}")

        # Attack message
        if m['attack_message']:
            print(f"\n{Colors.RED}{Colors.BOLD}⚠️  {m['attack_message']}{Colors.RESET}")

        # Top endpoints
        if m['top_endpoints']:
            print(f"\n{Colors.BOLD}TOP ENDPOINTS:{Colors.RESET}")
            for ep in m['top_endpoints'][:5]:
                print(f"  • {ep['endpoint']:20s} {Colors.WHITE}{ep['requests']:>6} requests{Colors.RESET}")

        # Top IPs
        if m['top_ips']:
            print(f"\n{Colors.BOLD}TOP IPs (last 60s):{Colors.RESET}")
            for ip_data in m['top_ips'][:5]:
                blocked = " ⚠️ BLOCKED" if ip_data['blocked'] else ""
                print(f"  • {ip_data['ip']:15s} {Colors.WHITE}{ip_data['requests']:>6} requests{Colors.RESET}{blocked}")

        # Status code breakdown
        print(f"\n{Colors.BOLD}STATUS CODES:{Colors.RESET}")
        for code, count in sorted(m['status_codes'].items()):
            color = Colors.GREEN if 200 <= code < 300 else Colors.YELLOW if 400 <= code < 500 else Colors.RED
            print(f"  {color}{code}: {count:,}{Colors.RESET}")

        print(f"\n{Colors.CYAN}{'─' * 64}{Colors.RESET}")
        print(f"{Colors.CYAN}Press Ctrl+C to stop the server{Colors.RESET}\n")

        time.sleep(TERMINAL_REFRESH_SEC)


def metrics_updater():
    """Background thread that updates per-second metrics"""
    while True:
        time.sleep(1)
        metrics.update_second()


# Routes
@app.route("/")
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/fleet")
def get_fleet():
    # Simulate database query delay
    time.sleep(DB_QUERY_DELAY_MS / 1000.0)

    available = get_available_scooters()
    stats = get_fleet_stats()

    return jsonify({
        "scooters": available,
        "total": stats["total"],
        "available": stats["available"]
    })


@app.route("/api/scooter/<scooter_id>")
def get_scooter(scooter_id):
    # Simulate database query delay
    time.sleep(DB_QUERY_DELAY_MS / 1000.0)

    scooter = get_scooter_by_id(scooter_id)

    if scooter:
        return jsonify(scooter)
    else:
        return jsonify({"error": "Scooter not found"}), 404


@app.route("/book")
def book_page():
    return render_template("book.html")


@app.route("/api/book", methods=["POST"])
def book_scooter():
    data = request.get_json()

    # Validate input
    if not data:
        return jsonify({"error": "No data provided"}), 400

    required_fields = ["scooter_id", "name", "email", "duration_minutes"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    scooter_id = data["scooter_id"]
    scooter = get_scooter_by_id(scooter_id)

    if not scooter:
        return jsonify({"error": "Scooter not found"}), 404

    if scooter["status"] != "available":
        return jsonify({"error": "Scooter is not available"}), 400

    # Simulate booking processing
    time.sleep(random.uniform(0.1, 0.3))

    booking_id = f"booking-{random.randint(10000, 99999)}"
    unlock_code = f"{random.randint(1000, 9999)}"
    estimated_cost = (data["duration_minutes"] / 60) * 9.0  # $9/hour

    return jsonify({
        "success": True,
        "booking_id": booking_id,
        "scooter_id": scooter_id,
        "unlock_code": unlock_code,
        "estimated_cost": round(estimated_cost, 2)
    })


@app.route("/map")
def map_page():
    return render_template("map.html")


@app.route("/api/map-data")
def map_data():
    # Simulate movement for all scooters
    for scooter in SCOOTER_FLEET:
        scooter["location"]["lat"] += random.uniform(-0.0001, 0.0001)
        scooter["location"]["lon"] += random.uniform(-0.0001, 0.0001)

    return jsonify({"scooters": SCOOTER_FLEET})


@app.route("/stats")
def stats_page():
    return render_template("dashboard.html")


@app.route("/stats/data")
def stats_data():
    """Get current metrics as JSON"""
    return jsonify(metrics.get_metrics())


@app.route("/stats/stream")
def stats_stream():
    """SSE endpoint for real-time metrics"""
    def generate():
        while True:
            data = metrics.get_metrics()
            json_str = json.dumps(data)
            yield f"data: {json_str}\n\n"
            time.sleep(STATS_REFRESH_MS / 1000.0)

    return Response(generate(), mimetype="text/event-stream", headers={
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "X-Accel-Buffering": "no"
    })


@app.route("/health")
def health():
    return jsonify({"status": "healthy", "timestamp": datetime.now().isoformat()})


if __name__ == "__main__":
    print(f"{Colors.CYAN}{'=' * 64}{Colors.RESET}")
    print(f"{Colors.BOLD}DDoS Demo Server - Electric Scooter Rentals{Colors.RESET}")
    print(f"{Colors.CYAN}{'=' * 64}{Colors.RESET}")
    print(f"\nStarting server on {HOST}:{PORT}")
    print(f"Dashboard: http://{HOST}:{PORT}/stats")
    print(f"Website: http://{HOST}:{PORT}/")
    print(f"\n{Colors.YELLOW}⚠️  EDUCATIONAL USE ONLY{Colors.RESET}")
    print(f"{Colors.CYAN}{'=' * 64}{Colors.RESET}\n")

    # Start background threads
    reporter_thread = threading.Thread(target=terminal_reporter, daemon=True)
    reporter_thread.start()

    updater_thread = threading.Thread(target=metrics_updater, daemon=True)
    updater_thread.start()

    # Run Flask app with threaded mode
    app.run(host=HOST, port=PORT, threaded=True)
