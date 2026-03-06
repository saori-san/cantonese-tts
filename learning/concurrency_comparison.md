# Python Concurrency: asyncio vs concurrent.futures

## When to Use What

### asyncio (Single-threaded, cooperative multitasking)
- **Best for:** High-concurrency IO-bound tasks (10,000+ connections)
- **How it works:** Event loop + coroutines that yield on `await`
- **Example:** Web servers, chat apps, async APIs
- **Trade-off:** Requires async/await throughout codebase

### concurrent.futures.ThreadPoolExecutor (Multi-threaded)
- **Best for:** Moderate IO-bound tasks with blocking libraries
- **How it works:** Pool of OS threads, each with its own GIL
- **Example:** Scraping with Requests, file operations, database queries
- **Trade-off:** Limited by GIL for CPU work, thread overhead

### concurrent.futures.ProcessPoolExecutor (Multi-process)
- **Best for:** CPU-bound tasks (computation, data processing)
- **How it works:** Spawn separate Python processes, bypass GIL
- **Example:** Image processing, ML inference, heavy calculations
- **Trade-off:** Process startup cost, memory overhead, serialization cost

## HN Fetcher Analysis

Current implementation: `asyncio` + `aiohttp`
- 10 requests → ~0.5s (vs 10s sync)
- Could handle 100 requests: ~2s

But with `ThreadPoolExecutor` + `requests`:
```python
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=10) as executor:
    results = executor.map(fetch_story, story_ids)
```
- Similar performance for 10-100 requests
- Simpler: no async/await needed
- Memory: threads use more memory than coroutines
- Ceiling: ~20-50 threads before overhead hurts

## Decision Matrix

| Scenario | Best Choice | Why |
|----------|-------------|-----|
| 10,000 websocket connections | asyncio | Can't have 10k threads |
| Scraping 100 URLs | ThreadPool | Simple, Requests is familiar |
| Video transcoding 10 files | ProcessPool | CPU-bound, bypasses GIL |
| FastAPI web server | asyncio | Ecosystem designed for it |
| Mixing sync + async code | ThreadPool in asyncio | `run_in_executor()` |

## The Hybrid Approach

```python
async def fetch_with_sync_lib(url):
    loop = asyncio.get_event_loop()
    # Run blocking code in thread pool
    result = await loop.run_in_executor(None, blocking_func, url)
    return result
```

This lets you:
1. Use `asyncio` for main architecture
2. Drop into threads for blocking libraries
3. Avoid rewriting everything as async

## Why This Matters for AI Digest

Current pipeline: asyncio everywhere
- Pros: Fast, scalable, modern
- Cons: Can't easily use sync-only libraries

Future: Might need hybrid
- Database queries (SQLAlchemy sync mode)
- Email sending (SMTP is blocking)
- External APIs without async clients

Solution: Keep asyncio architecture, use `run_in_executor()` for blocking operations.

---

*Learned: 2026-03-01 16:35 UTC*
