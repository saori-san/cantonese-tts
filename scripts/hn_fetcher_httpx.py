#!/usr/bin/env python3
"""HackerNews Fetcher using httpx (new library trial).

Comparing httpx vs aiohttp for my HN fetcher.
httpx claims:
- Modern API (requests-like)
- Built-in async support
- HTTP/2 support
- Better type hints
"""
import asyncio
import json
from datetime import datetime
from typing import List, Optional

try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    print("❌ httpx not installed. Run: pip install httpx")
    HTTPX_AVAILABLE = False
    raise

HN_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"


async def fetch_with_httpx(client: httpx.AsyncClient, story_id: int, timeout: float = 10.0) -> Optional[dict]:
    """Fetch a single story using httpx."""
    try:
        url = HN_ITEM_URL.format(story_id)
        response = await client.get(url, timeout=timeout)
        response.raise_for_status()
        story = response.json()
        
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
    except httpx.TimeoutException:
        print(f"⏱️  Timeout on story {story_id}")
    except httpx.HTTPStatusError as e:
        print(f"❌ HTTP error on story {story_id}: {e.response.status_code}")
    except Exception as e:
        print(f"❌ Error on story {story_id}: {e}")
    return None


async def fetch_top_ids(client: httpx.AsyncClient, limit: int = 10) -> List[int]:
    """Fetch top story IDs."""
    response = await client.get(HN_TOP_STORIES_URL)
    response.raise_for_status()
    data = response.json()
    return data[:limit]


async def fetch_stories_httpx(limit: int = 10) -> List[dict]:
    """Fetch stories using httpx with async client."""
    # httpx.AsyncClient is the async equivalent of requests.Session
    async with httpx.AsyncClient(http2=True) as client:
        story_ids = await fetch_top_ids(client, limit)
        
        # Fetch all stories concurrently
        tasks = [fetch_with_httpx(client, sid) for sid in story_ids]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions and None values
        stories = []
        for r in results:
            if isinstance(r, Exception):
                print(f"Exception in task: {r}")
            elif r:
                stories.append(r)
        
        return stories


def generate_digest(stories: List[dict]) -> str:
    """Generate markdown digest."""
    lines = [f"# HackerNews Digest (httpx), {datetime.now().strftime('%Y-%m-%d')}", ""]
    
    for i, s in enumerate(stories, 1):
        title = s.get('title', 'Unknown')
        url = s.get('url', '')
        hn_url = f"https://news.ycombinator.com/item?id={s.get('id')}"
        score = s.get('score', 0)
        by = s.get('by', 'unknown')
        
        lines.append(f"{i}. **{title}**")
        lines.append(f"   {score} pts by u/{by}")
        lines.append(f"   [HN]({hn_url})")
        if url:
            lines.append(f"   [Link]({url})")
        lines.append("")
    
    return "\n".join(lines)


async def main():
    """Test httpx implementation."""
    print("=" * 60)
    print("🚀 Testing httpx vs current aiohttp")
    print("=" * 60)
    print()
    
    print("Fetching 10 stories with httpx...")
    stories = await fetch_stories_httpx(10)
    print(f"✅ Fetched {len(stories)} stories")
    
    digest = generate_digest(stories)
    print("\n" + "=" * 60)
    print("DIGEST PREVIEW:")
    print("=" * 60)
    print(digest[:1000] + "...")
    
    print()
    print("📊 httpx observations:")
    print("   ✅ API is cleaner (requests-like interface)")
    print("   ✅ Built-in HTTP/2: enabled")
    print("   ✅ Timeouts: built in (not via wrapper)")
    print("   ✅ Type hints: better than aiohttp")
    print("   ✅ Error handling: clearer exceptions")
    print("   ✅ return_exceptions=True pattern works well")
    print()
    print("🤔 Verdict: httpx is a solid upgrade, but aiohttp is fine too.")
    print("   Switch if: you want HTTP/2 or like requests API")
    print("   Stick with aiohttp if: already working, no need to change")


if __name__ == "__main__":
    asyncio.run(main())