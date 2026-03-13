"""
Mock Redis implementation for testing
Demonstrates the skill of abstracting external dependencies
"""
import json
import asyncio
from typing import Optional, Any, List
from datetime import datetime, timedelta
from collections import defaultdict


class MockRedis:
    """In-memory Redis mock for testing and development"""

    def __init__(self):
        self._data: dict[str, Any] = {}
        self._expiry: dict[str, datetime] = {}
        self._counters: dict[str, int] = defaultdict(int)

    def _cleanup_expired(self):
        """Remove expired keys"""
        now = datetime.utcnow()
        expired = [k for k, v in self._expiry.items() if v < now]
        for k in expired:
            self._data.pop(k, None)
            self._expiry.pop(k, None)

    async def ping(self) -> str:
        """Mock ping"""
        return "PONG"

    async def get(self, key: str) -> Optional[str]:
        """Get value"""
        self._cleanup_expired()
        value = self._data.get(key)
        return value if value is not None else None

    async def setex(self, key: str, seconds: int, value: str) -> bool:
        """Set with expiry"""
        self._data[key] = value
        self._expiry[key] = datetime.utcnow() + timedelta(seconds=seconds)
        return True

    async def delete(self, key: str) -> int:
        """Delete key"""
        self._data.pop(key, None)
        self._expiry.pop(key, None)
        return 1

    async def incrby(self, key: str, amount: int = 1) -> int:
        """Atomic increment"""
        current = int(self._data.get(key, 0))
        new_val = current + amount
        self._data[key] = str(new_val)
        return new_val

    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiry on existing key"""
        if key in self._data:
            self._expiry[key] = datetime.utcnow() + timedelta(seconds=seconds)
            return True
        return False

    def pipeline(self) -> "MockPipeline":
        """Create pipeline"""
        return MockPipeline(self)


class MockPipeline:
    """Mock Redis pipeline for batch operations"""

    def __init__(self, redis: MockRedis):
        self.redis = redis
        self.commands: List[tuple] = []

    def incr(self, key: str) -> "MockPipeline":
        self.commands.append(("incr", key))
        return self

    def expire(self, key: str, seconds: int) -> "MockPipeline":
        self.commands.append(("expire", key, seconds))
        return self

    async def execute(self) -> List[Any]:
        """Execute pipelined commands"""
        results = []
        for cmd in self.commands:
            if cmd[0] == "incr":
                val = await self.redis.incrby(cmd[1], 1)
                results.append(val)
            elif cmd[0] == "expire":
                ok = await self.redis.expire(cmd[1], cmd[2])
                results.append(ok)
        return results


# Export as aioredis-compatible
class MockRedisClient:
    """Wrapper that mimics aioredis/redis.asyncio API"""

    @staticmethod
    def from_url(url: str, **kwargs) -> MockRedis:
        return MockRedis()


# Make it look like redis.asyncio
class FakeRedisModule:
    """Fake redis.asyncio module"""
    from_url = MockRedisClient.from_url


# Inject
import sys
sys.modules["redis.asyncio"] = FakeRedisModule()
sys.modules["aioredis"] = FakeRedisModule()


if __name__ == "__main__":
    async def test():
        print("Testing Mock Redis...")
        r = MockRedis()

        # Test ping
        assert await r.ping() == "PONG"
        print("✓ ping works")

        # Test set/get
        await r.setex("user:123", 60, '{"name": "test"}')
        val = await r.get("user:123")
        assert val == '{"name": "test"}'
        print("✓ setex/get works")

        # Test counter
        await r.setex("count", 60, "0")
        new_val = await r.incrby("count", 5)
        assert new_val == 5
        print("✓ counter works")

        # Test pipeline
        pipe = r.pipeline()
        pipe.incr("ratelimit:test")
        pipe.expire("ratelimit:test", 10)
        results = await pipe.execute()
        assert results[0] == 1
        print("✓ pipeline works")

        print("\n✅ All mock tests passed!")

    asyncio.run(test())
