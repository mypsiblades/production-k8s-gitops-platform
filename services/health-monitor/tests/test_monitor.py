"""
Comprehensive Test Suite for SRE Health Monitor and Rate Limiter.
"""

import threading
import time

import pytest

from src.monitor import (
    HealthMetricsEngine,
    ProbeResult,
    ServiceState,
    TokenBucketRateLimiter,
)


def test_rate_limiter_allows_up_to_capacity():
    limiter = TokenBucketRateLimiter(capacity=5, refill_rate_per_sec=1.0)
    for _ in range(5):
        assert limiter.allow_request() is True
    # 6th request must be rejected
    assert limiter.allow_request() is False


def test_rate_limiter_refills_tokens():
    limiter = TokenBucketRateLimiter(capacity=2, refill_rate_per_sec=10.0)
    assert limiter.allow_request() is True
    assert limiter.allow_request() is True
    assert limiter.allow_request() is False

    # Wait 0.15s -> should refill at least 1 token (10 * 0.15 = 1.5 tokens)
    time.sleep(0.15)
    assert limiter.allow_request() is True


def test_rate_limiter_thread_safety():
    limiter = TokenBucketRateLimiter(capacity=50, refill_rate_per_sec=20.0)
    allowed_count = 0
    lock = threading.Lock()

    def worker():
        nonlocal allowed_count
        for _ in range(10):
            if limiter.allow_request():
                with lock:
                    allowed_count += 1
            time.sleep(0.005)

    threads = [threading.Thread(target=worker) for _ in range(10)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    # The total allowed must be between capacity and capacity + refilled during test
    assert allowed_count >= 50
    assert allowed_count <= 100


def test_metrics_percentile_calculation():
    engine = HealthMetricsEngine()
    # 1 to 100 ms latencies
    latencies = [float(i) for i in range(1, 101)]

    p50 = engine.calculate_percentile(latencies, 50.0)
    p95 = engine.calculate_percentile(latencies, 95.0)
    p99 = engine.calculate_percentile(latencies, 99.0)

    assert p50 == pytest.approx(50.5, rel=1e-2)
    assert p95 == pytest.approx(95.05, rel=1e-2)
    assert p99 == pytest.approx(99.01, rel=1e-2)


def test_slo_report_healthy_service():
    engine = HealthMetricsEngine(availability_slo_target=99.0, p99_latency_threshold_ms=100.0)
    # Record 100 successful low-latency requests
    for _ in range(100):
        engine.record_probe(ProbeResult(service_name="payment-api", status_code=200, latency_ms=45.0))

    report = engine.generate_slo_report("payment-api")
    assert report is not None
    assert report.total_requests == 100
    assert report.availability_percentage == 100.0
    assert report.state == ServiceState.HEALTHY
    assert report.p99_latency_ms == 45.0


def test_slo_report_degraded_service():
    engine = HealthMetricsEngine(availability_slo_target=99.0, p99_latency_threshold_ms=100.0)
    # 96 success, 4 errors -> 96% availability (degraded)
    for _ in range(96):
        engine.record_probe(ProbeResult(service_name="auth-api", status_code=200, latency_ms=30.0))
    for _ in range(4):
        engine.record_probe(ProbeResult(service_name="auth-api", status_code=500, latency_ms=150.0))

    report = engine.generate_slo_report("auth-api")
    assert report is not None
    assert report.availability_percentage == 96.0
    assert report.state == ServiceState.DEGRADED


def test_prometheus_exposition_format():
    engine = HealthMetricsEngine()
    engine.record_probe(ProbeResult(service_name="core-service", status_code=200, latency_ms=25.0))

    output = engine.export_prometheus_format()
    assert 'service_availability_ratio{service="core-service"} 1.00000' in output
    assert 'service_requests_total{service="core-service",status="success"} 1' in output
    assert 'service_latency_ms{service="core-service",quantile="0.99"} 25.0' in output
