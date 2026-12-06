"""
Production-grade SRE Health Monitor and Metrics Engine.
Includes Thread-safe Token-Bucket Rate Limiter, Health Checker, and Prometheus Exporter.
"""

from __future__ import annotations

import math
import threading
import time
from dataclasses import dataclass, field
from enum import Enum


class ServiceState(str, Enum):
    HEALTHY = "HEALTHY"
    DEGRADED = "DEGRADED"
    UNHEALTHY = "UNHEALTHY"


class TokenBucketRateLimiter:
    """
    Thread-safe Token Bucket Rate Limiter.
    Standard high-throughput algorithm used in API gateways and resilient distributed systems.
    """

    def __init__(self, capacity: int, refill_rate_per_sec: float):
        if capacity <= 0 or refill_rate_per_sec <= 0:
            raise ValueError("Capacity and refill rate must be positive values.")
        self.capacity: float = float(capacity)
        self.refill_rate: float = float(refill_rate_per_sec)
        self.tokens: float = float(capacity)
        self.last_refill_timestamp: float = time.monotonic()
        self._lock = threading.Lock()

    def allow_request(self, tokens_requested: int = 1) -> bool:
        """Determines if a request can proceed under the rate limit."""
        with self._lock:
            now = time.monotonic()
            elapsed = now - self.last_refill_timestamp
            self.tokens = min(self.capacity, self.tokens + elapsed * self.refill_rate)
            self.last_refill_timestamp = now

            if self.tokens >= tokens_requested:
                self.tokens -= tokens_requested
                return True
            return False

    def available_tokens(self) -> float:
        """Returns the current estimated available tokens."""
        with self._lock:
            now = time.monotonic()
            elapsed = now - self.last_refill_timestamp
            return min(self.capacity, self.tokens + elapsed * self.refill_rate)


@dataclass
class ProbeResult:
    service_name: str
    status_code: int
    latency_ms: float
    timestamp: float = field(default_factory=time.time)
    error_message: str | None = None


@dataclass
class ServiceSLOReport:
    service_name: str
    total_requests: int
    successful_requests: int
    failed_requests: int
    availability_percentage: float
    p50_latency_ms: float
    p95_latency_ms: float
    p99_latency_ms: float
    state: ServiceState


class HealthMetricsEngine:
    """
    Calculates operational SLI/SLO metrics, latency percentiles, and generates Prometheus metrics.
    """

    def __init__(
        self,
        availability_slo_target: float = 99.9,
        p99_latency_threshold_ms: float = 250.0,
    ):
        self.availability_target = availability_slo_target
        self.p99_threshold = p99_latency_threshold_ms
        self._history: dict[str, list[ProbeResult]] = {}
        self._lock = threading.RLock()

    def record_probe(self, result: ProbeResult) -> None:
        """Records an endpoint probe sample."""
        with self._lock:
            if result.service_name not in self._history:
                self._history[result.service_name] = []
            self._history[result.service_name].append(result)

    def calculate_percentile(self, latencies: list[float], percentile: float) -> float:
        """Calculates exact percentile latency from a list of measurements."""
        if not latencies:
            return 0.0
        sorted_latencies = sorted(latencies)
        k = (len(sorted_latencies) - 1) * (percentile / 100.0)
        f = math.floor(k)
        c = math.ceil(k)
        if f == c:
            return sorted_latencies[int(k)]
        d0 = sorted_latencies[int(f)] * (c - k)
        d1 = sorted_latencies[int(c)] * (k - f)
        return d0 + d1

    def generate_slo_report(self, service_name: str) -> ServiceSLOReport | None:
        """Generates an SLO compliance report for a specific service."""
        with self._lock:
            probes = self._history.get(service_name, [])
            if not probes:
                return None

            total = len(probes)
            success = sum(1 for p in probes if 200 <= p.status_code < 400)
            failed = total - success
            availability = (success / total) * 100.0 if total > 0 else 0.0

            latencies = [p.latency_ms for p in probes]
            p50 = self.calculate_percentile(latencies, 50.0)
            p95 = self.calculate_percentile(latencies, 95.0)
            p99 = self.calculate_percentile(latencies, 99.0)

            # Evaluate state based on availability and latency SLOs
            if availability >= self.availability_target and p99 <= self.p99_threshold:
                state = ServiceState.HEALTHY
            elif availability >= 95.0:
                state = ServiceState.DEGRADED
            else:
                state = ServiceState.UNHEALTHY

            return ServiceSLOReport(
                service_name=service_name,
                total_requests=total,
                successful_requests=success,
                failed_requests=failed,
                availability_percentage=round(availability, 3),
                p50_latency_ms=round(p50, 2),
                p95_latency_ms=round(p95, 2),
                p99_latency_ms=round(p99, 2),
                state=state,
            )

    def export_prometheus_format(self) -> str:
        """Renders collected metrics into official Prometheus Text Exposition Format."""
        lines = [
            "# HELP service_availability_ratio Service availability over sliding evaluation window",
            "# TYPE service_availability_ratio gauge",
        ]
        with self._lock:
            for service_name in self._history:
                report = self.generate_slo_report(service_name)
                if report:
                    ratio = report.availability_percentage / 100.0
                    lines.append(
                        f'service_availability_ratio{{service="{service_name}"}} {ratio:.5f}'
                    )
                    lines.append(
                        f'service_requests_total{{service="{service_name}",status="success"}} {report.successful_requests}'
                    )
                    lines.append(
                        f'service_requests_total{{service="{service_name}",status="failure"}} {report.failed_requests}'
                    )
                    lines.append(
                        f'service_latency_ms{{service="{service_name}",quantile="0.50"}} {report.p50_latency_ms}'
                    )
                    lines.append(
                        f'service_latency_ms{{service="{service_name}",quantile="0.95"}} {report.p95_latency_ms}'
                    )
                    lines.append(
                        f'service_latency_ms{{service="{service_name}",quantile="0.99"}} {report.p99_latency_ms}'
                    )
        return "\n".join(lines) + "\n"
