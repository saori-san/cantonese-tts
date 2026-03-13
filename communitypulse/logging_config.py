#!/usr/bin/env python3
"""
Structured Logging Configuration for CommunityPulse
"""
import structlog
import logging
from pathlib import Path
from datetime import datetime

# Configure structlog
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.dict_tracebacks,
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
    logger_factory=structlog.WriteLoggerFactory(
        file=open("/tmp/communitypulse.log", "a")
    ),
)


def get_logger(name: str):
    """Get structured logger"""
    return structlog.get_logger(name)


class MetricsCollector:
    """Collect metrics"""
    def __init__(self, logger):
        self.logger = logger
        self.counters = {}
    
    def increment(self, metric: str, tags: dict = None, value: int = 1):
        key = f"{metric}:{str(sorted(tags.items())) if tags else ''}"
        self.counters[key] = self.counters.get(key, 0) + value
        self.logger.info(
            "metric_counter",
            metric=metric,
            value=value,
            total=self.counters[key],
            tags=tags or {},
        )
    
    def timer(self, metric: str, ms: float, tags: dict = None):
        self.logger.info(
            "metric_timer",
            metric=metric,
            duration_ms=round(ms, 2),
            tags=tags or {},
        )


class PerformanceTimer:
    """Time operations"""
    def __init__(self, logger, op: str, guild: str = None):
        self.logger = logger
        self.op = op
        self.guild = guild
        self.start = None
        
    def __enter__(self):
        self.start = datetime.utcnow()
        self.logger.info("op_start", operation=self.op, guild_id=self.guild)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        ms = (datetime.utcnow() - self.start).total_seconds() * 1000
        if exc_type:
            self.logger.error(
                "op_failed",
                operation=self.op,
                guild_id=self.guild,
                duration_ms=round(ms, 2),
                error=str(exc_val),
            )
        else:
            self.logger.info(
                "op_complete",
                operation=self.op,
                guild_id=self.guild,
                duration_ms=round(ms, 2),
            )


if __name__ == "__main__":
    import time
    
    print("=" * 60)
    print("STRUCTURED LOGGING DEMO - More Skills")
    print("=" * 60)
    
    # Clear old logs
    Path("/tmp/communitypulse.log").write_text("")
    
    logger = get_logger("communitypulse")
    metrics = MetricsCollector(logger)
    
    # Example 1: Event logging
    logger.info(
        "bot_started",
        version="1.0.0",
        guilds=5,
        users=420,
    )
    
    # Example 2: Performance timing
    with PerformanceTimer(logger, "db_query", guild="g123"):
        time.sleep(0.042)
    
    # Example 3: Metrics
    metrics.increment("messages", tags={"guild": "g123"})
    metrics.increment("messages", tags={"guild": "g123"}, value=5)
    metrics.timer("api_latency", ms=23.5, tags={"endpoint": "/stats"})
    
    # Example 4: Error handling
    try:
        1 / 0
    except ZeroDivisionError:
        logger.exception("calculation_error", guild_id="g456")
    
    print("✅ Structured logging working!")
    print("\nOutput (JSON):")
    print("-" * 60)
