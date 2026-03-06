"""HackerNews story fetcher with both sync and async support."""
import asyncio
import json
from typing import List, Dict, Optional
from datetime import datetime

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False

try:
    import urllib.request
    URLLIB_AVAILABLE = True
except ImportError:
    URLLIB_AVAILABLE = False

from config import HN_TOP_STORIES_URL, HN_ITEM_URL, DEFAULT_STORY_LIMIT, VERBOSE_LOGGING


def log(msg: str):
    """Conditional logging."""
    if VERBOSE_LOGGING:
        print(f"[{datetime.now().isoformat()}] {msg}")


class HNStory:
    """Represents a HackerNews story."""
    
    def __init__(self, data: Dict):
        self.id = data.get('id', 0)
        self.title = data.get('title', '')
        self.url = data.get('url', '')
        self.score = data.get('score', 0)
        self.by = data.get('by', '')
        self.time = data.get('time', 0)
        self.descendants = data.get('descendants', 0)
    
    @property
    def hn_url(self) -> str:
        return f"https://news.ycombinator.com/item?id={self.id}"
    
    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'url': self.url,
            'score': self.score,
            'by': self.by,
            'time': self.time,
            'descendants': self.descendants
        }
    
    def __repr__(self) -> str:
        return f"HNStory({self.id}: {self.title[:50]}...)"


class SyncFetcher:
    """Synchronous fetcher using urllib."""
    
    def fetch_story_ids(self, limit: int = DEFAULT_STORY_LIMIT) -> List[int]:
        """Fetch top story IDs."""
        with urllib.request.urlopen(HN_TOP_STORIES_URL, timeout=30) as response:
            all_ids = json.loads(response.read().decode('utf-8'))
            return all_ids[:limit]
    
    def fetch_story(self, story_id: int) -> Optional[HNStory]:
        """Fetch a single story."""
        try:
            url = HN_ITEM_URL.format(story_id)
            with urllib.request.urlopen(url, timeout=30) as response:
                data = json.loads(response.read().decode('utf-8'))
                return HNStory(data) if data else None
        except Exception as e:
            log(f"Error fetching story {story_id}: {e}")
            return None
    
    def fetch_stories(self, limit: int = DEFAULT_STORY_LIMIT) -> List[HNStory]:
        """Fetch multiple stories sequentially."""
        story_ids = self.fetch_story_ids(limit)
        stories = []
        for sid in story_ids:
            story = self.fetch_story(sid)
            if story:
                stories.append(story)
        return stories


class AsyncFetcher:
    """Asynchronous fetcher using aiohttp."""
    
    def __init__(self):
        if not AIOHTTP_AVAILABLE:
            raise ImportError("aiohttp required. Install: pip install aiohttp")
    
    async def fetch_story_ids(self, session, limit: int = DEFAULT_STORY_LIMIT) -> List[int]:
        """Fetch top story IDs asynchronously."""
        async with session.get(HN_TOP_STORIES_URL) as response:
            data = await response.json()
            return data[:limit]
    
    async def fetch_story(self, session, story_id: int) -> Optional[HNStory]:
        """Fetch a single story asynchronously."""
        try:
            url = HN_ITEM_URL.format(story_id)
            async with session.get(url) as response:
                data = await response.json()
                return HNStory(data) if data else None
        except Exception as e:
            log(f"Error fetching story {story_id}: {e}")
            return None
    
    async def fetch_stories(self, limit: int = DEFAULT_STORY_LIMIT) -> List[HNStory]:
        """Fetch multiple stories concurrently."""
        async with aiohttp.ClientSession() as session:
            story_ids = await self.fetch_story_ids(session, limit)
            tasks = [self.fetch_story(session, sid) for sid in story_ids]
            stories = await asyncio.gather(*tasks)
            return [s for s in stories if s]


def fetch_stories(limit: int = DEFAULT_STORY_LIMIT, use_async: bool = True) -> List[HNStory]:
    """Convenience function - auto-selects best fetcher."""
    if use_async and AIOHTTP_AVAILABLE:
        return asyncio.run(AsyncFetcher().fetch_stories(limit))
    else:
        return SyncFetcher().fetch_stories(limit)


if __name__ == "__main__":
    # Test
    print("Testing sync fetcher...")
    stories = SyncFetcher().fetch_stories(3)
    for s in stories:
        print(f"  {s.score} pts: {s.title[:60]}...")
    
    if AIOHTTP_AVAILABLE:
        print("\nTesting async fetcher...")
        stories = asyncio.run(AsyncFetcher().fetch_stories(3))
        for s in stories:
            print(f"  {s.score} pts: {s.title[:60]}...")