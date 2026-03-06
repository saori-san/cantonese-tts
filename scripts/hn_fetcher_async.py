#!/usr/bin/env python3
"""
Async HackerNews Fetcher using aiohttp
High-performance IO-bound concurrent fetching.
"""

import asyncio
import json
import time
from datetime import datetime
from typing import List, Dict, Optional

# Check for aiohttp with helpful error message
try:
    import aiohttp
except ImportError:
    print("=" * 60)
    print("❌ ERROR: aiohttp not installed")
    print("=" * 60)
    print()
    print("To fix, run one of these commands:")
    print("  1. pip install --user aiohttp")
    print("  2. pip install --break-system-packages aiohttp")
    print("  3. sudo apt install python3-aiohttp")
    print()
    print("Or see: python3 scripts/setup_aiohttp.py")
    print("=" * 60)
    raise

HN_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"


async def fetch_top_story_ids(session: aiohttp.ClientSession, limit: int = 10) -> List[int]:
    """Fetch top story IDs from HN asynchronously."""
    async with session.get(HN_TOP_STORIES_URL) as response:
        data = await response.json()
        return data[:limit]


async def fetch_story(session: aiohttp.ClientSession, story_id: int, timeout: float = 10.0) -> Optional[Dict]:
    """Fetch a single story by ID asynchronously with timeout protection."""
    try:
        url = HN_ITEM_URL.format(story_id)
        async with session.get(url, timeout=aiohttp.ClientTimeout(total=timeout)) as response:
            story = await response.json()
            if story:
                return {
                    'id': story.get('id'),
                    'title': story.get('title', ''),
                    'url': story.get('url', ''),
                    'score': story.get('score', 0),
                    'by': story.get('by', ''),
                    'time': story.get('time'),
                    'descendants': story.get('descendants', 0)
                }
    except asyncio.TimeoutError:
        print(f"Timeout fetching story {story_id}")
    except Exception as e:
        print(f"Error fetching story {story_id}: {e}")
    return None


async def fetch_stories(limit: int = 10) -> List[Dict]:
    """Fetch top stories with full details concurrently."""
    async with aiohttp.ClientSession() as session:
        # Fetch story IDs
        story_ids = await fetch_top_story_ids(session, limit)
        
        # Fetch all stories concurrently using gather
        tasks = [fetch_story(session, sid) for sid in story_ids]
        stories = await asyncio.gather(*tasks)
        
        # Filter out None values
        return [s for s in stories if s]


def generate_markdown_digest(stories: List[Dict]) -> str:
    """Generate a markdown digest of stories."""
    lines = [
        f"# HackerNews Digest - {datetime.now().strftime('%Y-%m-%d')}",
        "",
        f"Top {len(stories)} stories from HackerNews (async fetch)",
        "",
        "---",
        ""
    ]
    
    for i, story in enumerate(stories, 1):
        title = story['title']
        url = story.get('url', '')
        hn_url = f"https://news.ycombinator.com/item?id={story['id']}"
        score = story['score']
        comments = story['descendants']
        
        lines.append(f"## {i}. {title}")
        lines.append("")
        if url:
            lines.append(f"🔗 [External Link]({url})")
        lines.append(f"💬 [HN Discussion]({hn_url}) | ⬆️ {score} points | {comments} comments")
        lines.append(f"👤 by u/{story['by']}")
        lines.append("")
        lines.append("---")
        lines.append("")
    
    return "\n".join(lines)


async def benchmark_fetch(limit: int = 10) -> dict:
    """Benchmark async fetch performance."""
    start = time.time()
    stories = await fetch_stories(limit=limit)
    elapsed = time.time() - start
    
    return {
        "mode": "async",
        "limit": limit,
        "elapsed_seconds": round(elapsed, 2),
        "stories_fetched": len(stories),
        "avg_time_per_story": round(elapsed / len(stories), 3) if stories else 0
    }


async def main():
    print("=" * 60)
    print("🚀 Async HN Fetcher")
    print("=" * 60)
    print()
    
    # Benchmark
    print("Running benchmark...")
    result = await benchmark_fetch(limit=10)
    
    print(f"\n> Fetched {result['stories_fetched']} stories in {result['elapsed_seconds']}s")
    print(f"> Avg {result['avg_time_per_story']}s per story")
    
    # Fetch actual stories
    stories = await fetch_stories(limit=10)
    
    # Generate digest
    digest = generate_markdown_digest(stories)
    
    print("\n" + "=" * 60)
    print(digest[:1500])
    print("... [truncated] ...")
    print("=" * 60)
    
    return result


if __name__ == "__main__":
    result = asyncio.run(main())
    print(f"\n✅ Async benchmark complete: {result}")
