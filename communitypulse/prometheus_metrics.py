#!/usr/bin/env python3
"""
Prometheus Metrics for CommunityPulse
Production monitoring with metrics
"""
import time
import random
from datetime import datetime

print("=" * 60)
print("PROMETHEUS METRICS DEMO - HOUR 23")
print("=" * 60)

print("\n[1] What is Prometheus?")
print("    Time-series metrics collection + monitoring")
print("    Standard for cloud-native applications")

print("\n[2] Metric Types")
print()
print("  COUNTER:")
print("    - Only increases (resets on restart)")
print("    - Examples: requests_total, errors_total, messages_processed")
print()
print("  HISTOGRAM:")
print("    - Distribution of values into buckets")
print("    - Examples: request_duration, response_size")
print()
print("  GAUGE:")
print("    - Goes up and down")
print("    - Examples: active_connections, queue_size, temperature")

print("\n[3] Prometheus Format")
print()
print("  # HELP communitypulse_messages_total Total messages processed")
print("  # TYPE communitypulse_messages_total counter")
print("  communitypulse_messages_total{guild_id=\"g1\"} 15234")
print("  communitypulse_messages_total{guild_id=\"g2\"} 8932")

print("\n[4] For CommunityPulse")
print()
print("  Business Metrics:")
print("    - messages_total (by guild, channel)")
print("    - users_active (unique daily active)")
print("    - subscriptions_total (by tier)")
print()
print("  Performance Metrics:")
print("    - request_duration_seconds (histogram)")
print("    - db_query_duration_seconds")
print("    - cache_hit_ratio")
print()
print("  Health Metrics:")
print("    - bot_connected (0/1)")
print("    - last_message_timestamp")
print("    - api_errors_total")

print("\n[5] Why This Matters")
print()
print("  Before: Reactive debugging")
print("    - User reports slow bot")
print("    - Dig through logs")
print("    - Guess at problem")
print()
print("  After: Proactive monitoring")
print("    - Dashboard shows p95 latency spike")
print("    - Alert fires automatically")
print("    - Fix before users complain")

print("\n[6] Simple Metrics Implementation")

class SimpleMetrics:
    """Minimal Prometheus-style metrics"""
    
    def __init__(self):
        self.counters = {}
        self.histograms = {}
    
    def inc(self, name, labels=None, amount=1):
        """Increment counter"""
        key = f"{name}:{str(labels)}"
        self.counters[key] = self.counters.get(key, 0) + amount
    
    def observe(self, name, value, labels=None):
        """Record histogram observation"""
        key = f"{name}:{str(labels)}"
        if key not in self.histograms:
            self.histograms[key] = []
        self.histograms[key].append(value)
    
    def report(self):
        """Export metrics"""
        print("\n  METRICS:")
        print("  " + "-" * 40)
        for key, value in sorted(self.counters.items()):
            print(f"    {key}: {value}")
        print()
        for key, values in sorted(self.histograms.items()):
            avg = sum(values) / len(values) * 1000
            print(f"    {key}: count={len(values)}, avg={avg:.2f}ms")

# Simulate
m = SimpleMetrics()

print("\n  Simulating 50 API requests...")
for i in range(50):
    guild = f"g{i % 3 + 1}"
    endpoint = ["/stats", "/messages", "/users"][i % 3]
    
    m.inc("requests_total", {"guild": guild, "endpoint": endpoint})
    
    # Varying latency
    latency = random.gauss(0.05, 0.02)
    latency = max(0.01, latency)
    m.observe("request_duration", latency, {"endpoint": endpoint})

m.report()

print("\n[7] Integration")
print()
print("  # In your bot code:")
print("  metrics.inc('messages_total', {'guild': guild_id})")
print("  metrics.observe('db_query_duration', elapsed, {'op': 'insert'})")
print()
print("  # Scrape endpoint at /metrics")
print("  # Prometheus polls every 15s")
print("  # Grafana shows pretty graphs")

print("\n[8] Alerting Rules")
print()
print("  # Alert if error rate > 1%")
print("  rate(errors_total[5m]) > 0.01")
print()
print("  # Alert if latency P99 > 500ms")
print("  histogram_quantile(0.99, rate(request_duration_bucket[5m])) > 0.5")

print("\n" + "=" * 60)
print("METRICS SKILL ACQUIRED")
print("=" * 60)
print("\nCreated: prometheus_metrics.py")
print("Next: Integrate with FastAPI + add /metrics endpoint")
