#!/usr/bin/env python3
"""
Discord Analytics Bot - CommunityPulse Enhanced
Redis caching + Rate limiting
FIXED VERSION - handles kwargs properly
"""
import json
import asyncio
import hashlib
from datetime import datetime
from typing import Optional, Any
from functools import wraps

# ============ REDIS CACHE ============
class MockRedis:
    """In-memory Redis for testing (replace with real Redis in prod)"""
    def __init__(self):
        self._data = {}
        self._expiry = {}
    
    def _cleanup_expired(self):
        """Remove expired keys - optimized to not run every call"""
        now = datetime.utcnow().timestamp()
        expired = [k for k, v in self._expiry.items() if v < now]
        for k in expired:
            self._data.pop(k, None)
            self._expiry.pop(k, None)
        return len(expired)
    
    async def ping(self):
        return True
    
    async def delete(self, key: str):
        self._data.pop(key, None)
        self._expiry.pop(key, None)
        return 1
    
    async def get(self, key: str) -> Optional[str]:
        # Only cleanup every 100 calls to reduce overhead
        if hash(key) % 100 == 0:
            self._cleanup_expired()
        return self._data.get(key)
    
    async def setex(self, key: str, seconds: int, value: str):
        self._data[key] = value
        self._expiry[key] = datetime.utcnow().timestamp() + seconds
        return True
    
    def pipeline(self):
        return MockPipeline(self)

class MockPipeline:
    def __init__(self, redis):
        self.redis = redis
        self.commands = []
    
    def incr(self, key):
        self.commands.append(("incr", key))
        return self
    
    def expire(self, key, seconds):
        self.commands.append(("expire", key, seconds))
        return self
    
    async def execute(self):
        results = []
        for cmd in self.commands:
            if cmd[0] == "incr":
                curr = int(self.redis._data.get(cmd[1], 0))
                new_val = curr + 1
                self.redis._data[cmd[1]] = str(new_val)
                results.append(new_val)
            elif cmd[0] == "expire":
                self.redis._expiry[cmd[1]] = datetime.utcnow().timestamp() + cmd[2]
                results.append(True)
        return results

class RedisCache:
    def __init__(self, ttl=60):
        self._redis = MockRedis()
        self.default_ttl = ttl
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache. Returns None if not found or expired."""
        val = await self._redis.get(key)
        if val:
            try:
                return json.loads(val)
            except json.JSONDecodeError:
                return val  # Return raw string if not JSON
        return None
    
    async def set(self, key: str, value: Any, ttl: int = None):
        """Set value in cache with expiration."""
        ttl = ttl or self.default_ttl
        return await self._redis.setex(key, ttl, json.dumps(value))
    
    async def delete(self, key: str):
        """Delete key from cache."""
        return await self._redis.delete(key)
    
    async def rate_limit_check(self, user_id: str, max_req: int, window: int):
        """Check rate limit using sliding window."""
        now = datetime.utcnow().timestamp()
        w_key = f"rl:{user_id}:{int(now // window)}"
        pipe = self._redis.pipeline()
        pipe.incr(w_key).expire(w_key, window)
        res = await pipe.execute()
        count = res[0]
        allowed = count <= max_req
        retry = window - int(now % window) if not allowed else 0
        return allowed, count, retry

cache = RedisCache(ttl=300)


# ============ FIXED DECORATORS ============

def cached(ttl: int = 60, key_func=None):
    """
    Cache function results.
    
    FIXED: Properly handles both args and kwargs.
    
    Args:
        ttl: Time to live in seconds
        key_func: Optional function to generate cache key from (args, kwargs)
                  Default: uses first positional arg only
    """
    import inspect
    
    def decorator(func):
        sig = inspect.signature(func)
        param_names = list(sig.parameters.keys())
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Build cache key
            if key_func:
                key = key_func(args, kwargs)
            else:
                # Default: use function name + first arg + hash of kwargs
                if args:
                    first_arg = str(args[0])
                elif kwargs:
                    # If no positional args, use first keyword arg
                    first_arg = str(next(iter(kwargs.values())))
                else:
                    first_arg = "noarg"
                
                # Include kwargs in key to prevent collisions
                kwargs_hash = hashlib.md5(
                    json.dumps(sorted(kwargs.items()), default=str).encode()
                ).hexdigest()[:8]
                
                key = f"cache:{func.__name__}:{first_arg}:{kwargs_hash}"
            
            # Try cache
            try:
                cached_val = await cache.get(key)
                if cached_val is not None:
                    print(f"[CACHE HIT] {key}")
                    return cached_val
            except Exception as e:
                print(f"[CACHE ERROR] Failed to read cache: {e}")
                # Continue to source on cache error
            
            # Call actual function
            try:
                result = await func(*args, **kwargs)
            except Exception:
                # Don't cache exceptions - re-raise
                raise
            
            # Store in cache
            try:
                await cache.set(key, result, ttl)
            except Exception as e:
                print(f"[CACHE ERROR] Failed to write cache: {e}")
                # Non-fatal - still return result
            
            return result
        return wrapper
    return decorator


class RateLimitError(Exception):
    """Custom exception for rate limit violations."""
    def __init__(self, user_id: str, retry_after: int):
        self.user_id = user_id
        self.retry_after = retry_after
        super().__init__(f"Rate limit exceeded for {user_id}. Retry in {retry_after}s")


def rate_limit(max_req: int = 5, window: int = 60, user_id_param: str = "user_id"):
    """
    Rate limit decorator.
    
    FIXED: Can specify which parameter contains user_id.
    
    Args:
        max_req: Maximum requests allowed
        window: Time window in seconds
        user_id_param: Name of parameter containing user_id
    """
    import inspect
    
    def decorator(func):
        sig = inspect.signature(func)
        
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Extract user_id from args or kwargs
            user_id = None
            
            # Check positional args
            for i, (name, param) in enumerate(sig.parameters.items()):
                if name == user_id_param:
                    if i < len(args):
                        user_id = args[i]
                    break
            
            # Check keyword args
            if user_id is None:
                user_id = kwargs.get(user_id_param)
            
            if user_id is None:
                raise ValueError(f"rate_limit requires {user_id_param} parameter")
            
            # Check rate limit
            try:
                allowed, count, retry = await cache.rate_limit_check(
                    str(user_id), max_req, window
                )
            except Exception as e: