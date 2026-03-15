"""
Metrics Collector for DDoS Demo Server
Thread-safe metrics tracking and attack detection
"""

import threading
import time
from collections import deque, Counter
from typing import Dict, Set, List, Tuple
from datetime import datetime, timedelta


class MetricsCollector:
    """Thread-safe metrics collection and attack detection"""

    def __init__(self, window_size: int = 1000):
        self.lock = threading.Lock()

        # Basic counters
        self.requests_total = 0
        self.requests_last_second = 0
        self.active_connections = 0

        # Tracking data structures
        self.unique_ips: Set[str] = set()
        self.response_times: deque = deque(maxlen=window_size)
        self.status_codes: Counter = Counter()
        self.endpoints: Counter = Counter()
        self.ip_requests: Counter = Counter()  # Per-IP tracking
        self.blocked_ips: Set[str] = set()

        # Request history for rate calculation (last 60 seconds)
        self.request_history: deque = deque(maxlen=60)

        # Error tracking
        self.error_count = 0
        self.error_history: deque = deque(maxlen=10)  # Last 10 seconds

        # Attack detection state
        self.attack_detected = False
        self.attack_type = None
        self.attack_message = ""

        # Timing
        self.start_time = time.time()
        self.last_second = time.time()
        self.second_counter = 0

    def record_request(
        self,
        ip: str,
        endpoint: str,
        status_code: int,
        response_time: float
    ) -> None:
        """Record a single request with all metrics"""
        with self.lock:
            self.requests_total += 1
            self.second_counter += 1

            # Track active connections
            self.active_connections += 1

            # Track unique IPs
            self.unique_ips.add(ip)

            # Track response times
            self.response_times.append(response_time)

            # Track status codes
            self.status_codes[status_code] += 1

            # Track endpoints
            self.endpoints[endpoint] += 1

            # Track per-IP requests
            self.ip_requests[ip] += 1

            # Track errors (4xx and 5xx)
            if status_code >= 400:
                self.error_count += 1

    def record_response(self) -> None:
        """Record a response completion (decrement active connections)"""
        with self.lock:
            self.active_connections = max(0, self.active_connections - 1)

    def update_second(self) -> None:
        """Update per-second metrics (called every second)"""
        with self.lock:
            current_time = time.time()

            # Calculate requests in last second
            self.requests_last_second = self.second_counter
            self.second_counter = 0

            # Add to history
            self.request_history.append(self.requests_last_second)

            # Track error rate
            total_errors = sum(1 for code in self.status_codes.elements() if code >= 400)
            error_rate = (total_errors / self.requests_total * 100) if self.requests_total > 0 else 0
            self.error_history.append(error_rate)

            # Run attack detection
            self._detect_attacks()

    def _detect_attacks(self) -> None:
        """Run attack detection algorithms"""
        current_rate = self.requests_last_second
        avg_rate = sum(self.request_history) / len(self.request_history) if self.request_history else 0

        # Spike detection
        if current_rate > 100 and current_rate > 3 * avg_rate:
            self.attack_detected = True
            self.attack_type = "Volumetric"
            self.attack_message = f"Volume spike: {current_rate} req/sec (avg: {avg_rate:.1f})"
        # High error rate
        elif self.error_history and sum(self.error_history) / len(self.error_history) > 10:
            self.attack_detected = True
            self.attack_type = "High Error Rate"
            self.attack_message = f"Error rate: {sum(self.error_history) / len(self.error_history):.1f}%"
        # Suspicious single IP
        elif self.ip_requests:
            top_ip, count = self.ip_requests.most_common(1)[0]
            if count > 50 and current_rate > 0:
                self.attack_detected = True
                self.attack_type = "Suspicious IP"
                self.attack_message = f"IP {top_ip}: {count} requests"
        else:
            self.attack_detected = False
            self.attack_type = None
            self.attack_message = ""

    def get_metrics(self) -> Dict:
        """Get current metrics snapshot (thread-safe)"""
        with self.lock:
            # Calculate response time percentiles
            response_times_list = list(self.response_times)
            if response_times_list:
                sorted_times = sorted(response_times_list)
                p50_idx = int(len(sorted_times) * 0.50)
                p95_idx = int(len(sorted_times) * 0.95)
                p99_idx = int(len(sorted_times) * 0.99)

                avg_response = sum(sorted_times) / len(sorted_times)
                p50 = sorted_times[p50_idx] if p50_idx < len(sorted_times) else sorted_times[-1]
                p95 = sorted_times[p95_idx] if p95_idx < len(sorted_times) else sorted_times[-1]
                p99 = sorted_times[p99_idx] if p99_idx < len(sorted_times) else sorted_times[-1]
            else:
                avg_response = p50 = p95 = p99 = 0

            # Calculate rates
            avg_rate = sum(self.request_history) / len(self.request_history) if self.request_history else 0

            # Calculate error rate
            total_2xx = sum(self.status_codes[k] for k in self.status_codes if 200 <= k < 300)
            total_4xx = sum(self.status_codes[k] for k in self.status_codes if 400 <= k < 500)
            total_5xx = sum(self.status_codes[k] for k in self.status_codes if 500 <= k < 600)

            # Get top IPs (last 10 seconds approximation)
            top_ips = [
                {"ip": ip, "requests": count, "blocked": ip in self.blocked_ips}
                for ip, count in self.ip_requests.most_common(10)
            ]

            # Get top endpoints
            top_endpoints = [
                {"endpoint": endpoint, "requests": count}
                for endpoint, count in self.endpoints.most_common(10)
            ]

            return {
                "requests_total": self.requests_total,
                "requests_last_second": self.requests_last_second,
                "avg_rate": avg_rate,
                "active_connections": self.active_connections,
                "unique_ips": len(self.unique_ips),
                "avg_response_time": avg_response,
                "p50_response_time": p50,
                "p95_response_time": p95,
                "p99_response_time": p99,
                "status_codes": dict(self.status_codes),
                "total_2xx": total_2xx,
                "total_4xx": total_4xx,
                "total_5xx": total_5xx,
                "top_ips": top_ips,
                "top_endpoints": top_endpoints,
                "attack_detected": self.attack_detected,
                "attack_type": self.attack_type,
                "attack_message": self.attack_message,
                "uptime_seconds": time.time() - self.start_time
            }

    def get_rate_per_second(self) -> float:
        """Get current requests per second rate"""
        with self.lock:
            return self.requests_last_second

    def get_error_rate(self) -> float:
        """Get current error rate percentage"""
        with self.lock:
            if self.requests_total == 0:
                return 0
            total_errors = sum(self.status_codes[k] for k in self.status_codes if k >= 400)
            return (total_errors / self.requests_total) * 100
