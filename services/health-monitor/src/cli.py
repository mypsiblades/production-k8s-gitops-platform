"""
Command Line Interface for SRE Health Monitor and Metric Reporting.
"""

from __future__ import annotations

import argparse
import sys
import time

from .monitor import HealthMetricsEngine, ProbeResult, TokenBucketRateLimiter


def run_synthetic_benchmark(total_requests: int = 100, failure_rate: float = 0.05) -> None:
    """Simulates a cluster traffic benchmark and prints real-time SRE metrics."""
    engine = HealthMetricsEngine(availability_slo_target=99.0, p99_latency_threshold_ms=200.0)
    limiter = TokenBucketRateLimiter(capacity=20, refill_rate_per_sec=10.0)

    print(f"[*] Starting synthetic traffic benchmark: {total_requests} requests...")
    service_name = "payment-gateway"

    for i in range(1, total_requests + 1):
        allowed = limiter.allow_request()
        if not allowed:
            # Rate limited
            engine.record_probe(ProbeResult(service_name=service_name, status_code=429, latency_ms=1.5))
            continue

        # Simulate network latency and occasional fault
        is_failure = (i % int(1 / failure_rate)) == 0 if failure_rate > 0 else False
        status = 500 if is_failure else 200
        latency = 120.0 + (i * 0.8 if is_failure else (i % 15) * 2.0)

        engine.record_probe(ProbeResult(service_name=service_name, status_code=status, latency_ms=latency))
        time.sleep(0.01)

    report = engine.generate_slo_report(service_name)
    if report:
        print("\n=== SRE SLO & Health Summary Report ===")
        print(f"Service:            {report.service_name}")
        print(f"Total Requests:     {report.total_requests}")
        print(f"Availability:       {report.availability_percentage}% (Target: {engine.availability_target}%)")
        print(f"State:              {report.state.value}")
        print(f"P50 Latency:        {report.p50_latency_ms} ms")
        print(f"P95 Latency:        {report.p95_latency_ms} ms")
        print(f"P99 Latency:        {report.p99_latency_ms} ms")
        print("=======================================")

        print("\n--- Prometheus Metrics Snapshot ---")
        print(engine.export_prometheus_format())


def main() -> None:
    parser = argparse.ArgumentParser(description="SRE Production Health Monitoring and SLO Reporter")
    parser.add_argument("--benchmark", action="store_true", help="Run synthetic benchmark suite")
    parser.add_argument("--requests", type=int, default=50, help="Number of benchmark requests")
    args = parser.parse_args()

    if args.benchmark:
        run_synthetic_benchmark(total_requests=args.requests)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
