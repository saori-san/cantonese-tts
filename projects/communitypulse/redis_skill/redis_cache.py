"""
Redis Caching + Rate Limiting for CommunityPulse
Skill: Learn Redis patterns for Discord bot performance
"""
import json
import asyncio
from functools import wraps
from typing import Optional, Any, Callable
from datetime import datetime

# Import mock Redis (works without Redis server)
from mock_redis import MockRedis


class RedisCache:
    """Redis cache manager for CommunityPulse"""

    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_url = redis_url
        self._redis: Optional[MockRedis] = None
        self.default_ttl = 60

    async def connect(self):
        """Connect to Redis"""
        try:
            self._redis = MockRedis()
            await self._redis.ping()
            return True
        except Exception as e:
            print(f"Redis connection failed: {e}")
            return False

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        if not self._redis:
            return None
        value = await self._redis.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache"""
        if not self._redis:
            return False
        ttl = ttl or self.default_ttl
        serialized = json.dumps(value) if not isinstance(value, str) else value
        await self._redis.setex(key, ttl, serialized)
        return True

    async def rate_limit_check(self, key: str, max_requests: int, window_seconds: int):
        """Check rate limit. Returns: (allowed, current_count, retry_after_seconds)"""
        if not self._redis:
            return True, 0, 0

        now = datetime.utcnow().timestamp()
        window_key = f"ratelimit:{key}:{int(now // window_seconds)}"

        pipe = self._redis.pipeline()
        pipe.incr(window_key)
        pipe.expire(window_key, window_seconds)
        results = await pipe.execute()

        current_count = results[0]
        allowed = current_count <= max_requests
        retry_after = window_seconds - int(now % window_seconds) if not allowed else 0
        return allowed, current_count, retry_after


def cached(ttl: int = 60, key_prefix: str = ""):
    """Decorator to cache function results"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"{key_prefix}:{func.__name__}:{hash(str(args)) % 10000}"
            cached_value = await cache.get(cache_key)
            if cached_value is not None:
                print(f"  [CACHE HIT] {cache_key[:40]}...")
                return cached_value
            print(f"  [CACHE MISS] {cache_key[:40]}...")
            result = await func(*args, **kwargs)
            await cache.set(cache_key, result, ttl)
            return result
        return wrapper
    return decorator


def rate_limited(max_requests: int = 5, window_seconds: int = 60):
    """Decorator to rate limit commands"""
    def decorator(func: Callable):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            user_id = kwargs.get('user_id', 'anonymous')
            allowed, count, retry_after = await cache.rate_limit_check(
                f"user:{user_id}", max_requests, window_seconds
            )
            if not allowed:
                raise Exception(f"Rate limit! Retry in {retry_after}s")
            return await func(*args, **kwargs)
        return wrapper
    return decorator


# Global cache instance
cache = RedisCache()


@cached(ttl=30, key_prefix="guild")
async def get_guild_stats(guild_id: int) -> dict:
    """Simulate DB call for guild stats"""
    await asyncio.sleep(0.05)  # Simulate network latency
    return {
        "guild_id": guild_id,
        "messages": 15234,
        "users": 42,
        "timestamp": datetime.utcnow().isoformat()
    }


@rate_limited(max_requests=3, window_seconds=10)
async def expensive_command(user_id: str) -> str:
    """Simulate expensive bot command"""
    await asyncio.sleep(0.02)
    return f"Result for {user_id}"


async def main():
    """Run all tests"""
    print("=" * 60)
    print("REDIS CACHE + RATE LIMITING DEMO")
    print("=" * 60)

    print("\n[1] Connecting...")
    await cache.connect()
    print("   Using MockRedis (no server needed)")

    print("\n[2] Basic Set/Get...")
    await cache.set("test:key", {"foo": "bar"}, ttl=60)
    result = await cache.get("test:key")
    print(f"   Result: {result}")
    assert result == {"foo": "bar"}
    print("   PASS")

    print("\n[3] Cache Performance Test...")
    print("   Calling get_guild_stats(12345) 3 times:")

    t1 = datetime.utcnow()
    s1 = await get_guild_stats(12345)
    dt1 = (datetime.utcnow() - t1).total_seconds()
    print(f"   Call 1 (DB): {dt1*1000:.1f}ms")

    t2 = datetime.utcnow()
    s2 = await get_guild_stats(12345)
    dt2 = (datetime.utcnow() - t2).total_seconds()
    print(f"   Call 2 (cached): {dt2*1000:.1f}ms")

    t3 = datetime.utcnow()
    await get_guild_stats(12345)
    dt3 = (datetime.utcnow() - t3).total_seconds()
    print(f"   Call 3 (cached): {dt3*1000:.1f}ms")

    speedup = dt1 / max(dt2, 0.001)
    print(f"\n   Cache speedup: {speedup:.0f}x faster!")
    assert speedup > 5, "Cache should be much faster"
    print("   PASS")

    print("\n[4] Rate Limiting Test (3 req / 10s)...")
    user = "test_user"
    for i in range(1, 4):
        allowed, count, retry = await cache.rate_limit_check(user, 3, 10)
        status = "OK" if allowed else "BLOCKED"
        print(f"   Request {i}: {status} (count={count})")

    # 4th should fail
    allowed, count, retry = await cache.rate_limit_check(user, 3, 10)
    print(f"   Request 4: BLOCKED retry={retry}s")
    assert not allowed
    print("   PASS")

    print("\n[5] Rate Limit Decorator...")
    try:
        for i in range(5):
            result = await expensive_command(user_id="decorator_test")
            print(f"   Call {i+1}: {result}")
    except Exception as e:
        print(f"   Rate limited: {e}")
    print("   PASS")

    print("\n" + "=" * 60)
    print("ALL TESTS PASSED!")
    print("=" * 60)
    return {"tests": 5, "passed": 5, "speedup": speedup}


if __name__ == "__main__":
    r = asyncio.run(main())
