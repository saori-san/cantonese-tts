#!/usr/bin/env python3
"""
Benchmark: Sync vs Async HN Fetcher
Compare performance of urllib vs aiohttp
"""

import time
import sys
import json

# Add scripts to path
sys.path.insert(0, '/home/wkso/.openclaw/workspace/scripts')

def benchmark_sync(limit=10):
    """Benchmark synchronous fetcher."""
    from hn_fetcher import fetch_stories
    
    start = time.time()
    stories = fetch_stories(limit=limit)
    elapsed = time.time() - start
    
    return {
        "mode": "sync (urllib)",
        "limit": limit,
        "elapsed_seconds": round(elapsed, 2),
        "stories_fetched": len(stories),
        "avg_time_per_story": round(elapsed / len(stories), 3) if stories else 0
    }

def benchmark_async(limit=10):
    """Benchmark async fetcher."""
    import asyncio
    from hn_fetcher_async import fetch_stories
    
    async def run():
        start = time.time()
        stories = await fetch_stories(limit=limit)
        elapsed = time.time() - start
        return {
            "mode": "async (aiohttp)",
            "limit": limit,
            "elapsed_seconds": round(elapsed, 2),
            "stories_fetched": len(stories),
            "avg_time_per_story": round(elapsed / len(stories), 3) if stories else 0
        }
    
    return asyncio.run(run())

def main():
    print("=" * 70)
    print("🔥 HN Fetcher Performance Benchmark: Sync vs Async")
    print("=" * 70)
    print()
    
    # Warm up
    print("Warming up...")
    try:
        from hn_fetcher import fetch_stories
        fetch_stories(limit=3)
    except:
        pass
    print("Done.")
    print()
    
    # Benchmark sync (run 3 times for average)
    print("Running sync benchmark...")
    sync_results = []
    for i in range(3):
        result = benchmark_sync(limit=10)
        sync_results.append(result)
        print(f"  Run {i+1}: {result['elapsed_seconds']}s")
    
    sync_avg = sum(r['elapsed_seconds'] for r in sync_results) / len(sync_results)
    
    print()
    
    # Benchmark async
    print("Running async benchmark...")
    async_results = []
    for i in range(3):
        result = benchmark_async(limit=10)
        async_results.append(result)
        print(f"  Run {i+1}: {result['elapsed_seconds']}s")
    
    async_avg = sum(r['elapsed_seconds'] for r in async_results) / len(async_results)
    
    # Summary
    print()
    print("=" * 70)
    print("📊 RESULTS SUMMARY")
    print("=" * 70)
    print()
    print(f"Sync (urllib) average:   {sync_avg:.2f}s for 10 stories")
    print(f"Async (aiohttp) average: {async_avg:.2f}s for 10 stories")
    print()
    
    if async_avg > 0:
        speedup = sync_avg / async_avg
        print(f"⚡ Speedup: {speedup:.1f}x faster with async")
    
    print()
    print("Key takeaways:")
    print("- Async eliminates blocking waits during HTTP requests")
    print("- Single-threaded concurrency via event loop")
    print("- Session reuse via aiohttp.ClientSession (keep-alive)")
    
    # Save results
    results = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "sync_avg": round(sync_avg, 2),
        "async_avg": round(async_avg, 2),
        "speedup": round(speedup, 1) if async_avg > 0 else 0
    }
    
    with open('/home/wkso/.openclaw/workspace/benchmark_results.json', 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to: benchmark_results.json")

if __name__ == "__main__":
    main()
