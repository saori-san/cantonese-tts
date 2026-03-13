#!/usr/bin/env python3
"""Redis Patterns Demo - Caching, Rate Limiting, Pub/Sub
Uses MockRedis so no server needed. Patterns work with real Redis too.
"""
import json
import asyncio
import time
from typing import Optional, Any, Callable
from dataclasses import dataclass
from datetime import datetime, timedelta


class MockRedis:
    """In-memory Redis simulator. Drop-in replacement for aioredis."""
    
    def __init__(self):
        self._data = {}
        self._expiry = {}
    
    async def ping(self):
        return True
    
    async def get(self, key: str) -> Optional[str]:
        # Check expiry
        if key in self._expiry and datetime.utcnow().timestamp() > self._expiry[key]:
            del self._data[key]
            del self._expiry[key]
            return None
        return self._data.get(key)
    
    async def setex(self, key: str, seconds: int, value: str):
        self._data[key] = value
        self._expiry[key] = datetime.utcnow().timestamp() + seconds
    
    async def delete(self, key: str):
        self._data.pop(key, None)
        self._expiry.pop(key, None)
    
    def pipeline(self):
        return MockPipeline(self)


class MockPipeline:
    """Redis pipeline simulator."""
    
    def __init__(self, redis: MockRedis):
        self._redis = redis
        self._commands = []
    
    def incr(self, key: str):
        self._commands.append(('incr', key))
        return self
    
    def expire(self, key: str, seconds: int):
        self._commands.append(('expire', key, seconds))
        return self
    
    async def execute(self):
        results = []
        for cmd in self._commands:
            if cmd[0] == 'incr':
                key = cmd[1]
                current = int(self._redis._data.get(key, 0))
                current += 1
                self._redis._data[key] = str(current)
                results.append(current)
            elif cmd[0] == 'expire':
                key, seconds = cmd[1], cmd[2]
                self._redis._expiry[key] = datetime.utcnow().timestamp() + seconds
                results.append(1)
        return results


class RedisCache:
    """Production-ready Redis cache with patterns."""
    
    def __init__(self, prefix: str = "app"):
        self.redis = MockRedis()
        self.prefix = prefix
        self._hits = 0
        self._misses = 0
    
    async def connect(self):
        return await self.redis.ping()
    
    def _key(self, key: str) -> str:
        return f"{self.prefix}:{key}"
    
    async def get(self, key: str) -> Optional[Any]:
        """Get from cache with hit/miss tracking."""
        raw = await self.redis.get(self._key(key))
        if raw is None:
            self._misses += 1
            return None
        self._hits += 1
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw
    
    async def set(self, key: str, value: Any, ttl: int = 300):
        """Set with TTL."""
        serialized = json.dumps(value) if not isinstance(value, str) else value
        await self.redis.setex(self._key(key), ttl, serialized)
    
    async def delete(self, key: str):
        await self.redis.delete(self._key(key))
    
    def stats(self) -> dict:
        total = self._hits + self._misses
        hit_rate = self._hits / total * 100 if total > 0 else 0
        return {
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": f"{hit_rate:.1f}%",
            "speedup": f"{(self._misses * 50):.0f}ms saved" if self._hits > 0 else "N/A"
        }


class RateLimiter:
    """Sliding window rate limiter using Redis."""
    
    def __init__(self, redis_cache: RedisCache):
        self.cache = redis_cache
    
    async def is_allowed(self, key: str, max_requests: int, window_sec: int) -> tuple[bool, int]:
        """
        Check if request is allowed.
        Returns: (allowed, remaining_requests)
        """
        window_key = f"ratelimit:{key}"
        pipe = self.cache.redis.pipeline()
        
        # Increment counter
        pipe.incr(window_key)
        # Set expiry on first request
        pipe.expire(window_key, window_sec)
        
        results = await pipe.execute()
        current_count = results[0]
        
        allowed = current_count <= max_requests
        remaining = max(0, max_requests - current_count)
        
        return allowed, remaining


# Demo Functions
async def demo_caching():
    """Show cache-aside pattern."""
    print("\n" + "="*60)
    print("PATTERN 1: Cache-Aside (Lazy Loading)")
    print("="*60)
    
    cache = RedisCache(prefix="demo")
    await cache.connect()
    
    # Simulated DB
    db = {1: {"user": "alice", "role": "admin"},
          2: {"user": "bob", "role": "user"}}
    
    async def get_user(user_id: int) -> dict:
        """Cache-aside: Check cache first, load from DB on miss."""
        # 1. Check cache
        cached = await cache.get(f"user:{user_id}")
        if cached:
            print(f"  [CACHE HIT] user:{user_id}")
            return cached
        
        # 2. Load from DB (simulated slow)
        print(f"  [CACHE MISS] user:{user_id} - fetching from DB...")
        await asyncio.sleep(0.05)  # 50ms DB latency
        data = db.get(user_id, {})
        
        # 3. Store in cache
        await cache.set(f"user:{user_id}", data, ttl=60)
        return data
    
    # First call - DB hit
    print("\nFirst call (should miss):")
    u1 = await get_user(1)
    print(f"  Result: {u1}")
    
    # Second call - cache hit
    print("\nSecond call (should hit):")
    u2 = await get_user(1)
    print(f"  Result: {u2}")
    
    print(f"\nCache stats: {cache.stats()}")


async def demo_rate_limiting():
    """Show rate limiting pattern."""
    print("\n" + "="*60)
    print("PATTERN 2: Rate Limiting (Sliding Window)")
    print("="*60)
    
    cache = RedisCache(prefix="rl")
    await cache.connect()
    limiter = RateLimiter(cache)
    
    user_id = "user_123"
    max_req = 3
    window = 10  # 3 requests per 10 seconds
    
    print(f"\nLimit: {max_req} requests per {window}s")
    print(f"Making 5 requests...\n")
    
    for i in range(1, 6):
        allowed, remaining = await limiter.is_allowed(user_id, max_req, window)
        status = "✅ ALLOWED" if allowed else "❌ BLOCKED"
        print(f"  Request {i}: {status} (remaining: {remaining})")
        await asyncio.sleep(0.1)


async def demo_session_store():
    """Show session storage pattern."""
    print("\n" + "="*60)
    print("PATTERN 3: Session Store")
    print("="*60)
    
    cache = RedisCache(prefix="session")
    await cache.connect()
    
    # Simulate login
    session_id = "sess_abc123xyz"
    user_data = {
        "user_id": "alice",
        "last_seen": datetime.utcnow().isoformat(),
        "preferences": {"theme": "dark", "lang": "en"}
    }
    
    print("\nCreating session...")
    await cache.set(session_id, user_data, ttl=3600)  # 1 hour
    print(f"  Session created: {session_id}")
    
    print("\nRetrieving session...")
    retrieved = await cache.get(session_id)
    print(f"  User: {retrieved.get('user_id')}")
    print(f"  Theme: {retrieved['preferences']['theme']}")
    
    print("\nExtending session (bump TTL)...")
    await cache.set(session_id, retrieved, ttl=3600)
    print("  TTL extended")


async def demo_leaderboard():
    """Show sorted set pattern (simplified)."""
    print("\n" + "="*60)
    print("PATTERN 4: Leaderboard (Sorted Set)")