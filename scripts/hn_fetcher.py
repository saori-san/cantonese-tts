#!/usr/bin/env python3
"""
HackerNews Fetcher + Summarizer
Fetches top stories from HN and generates AI summaries.
"""

import json
import urllib.request
from datetime import datetime
from typing import List, Dict, Optional

HN_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"

def fetch_top_story_ids(limit: int = 10) -> List[int]:
    """Fetch top story IDs from HN."""
    with urllib.request.urlopen(HN_TOP_STORIES_URL, timeout=30) as response:
        all_ids = json.loads(response.read().decode('utf-8'))
        return all_ids[:limit]

def fetch_story(story_id: int) -> Optional[Dict]:
    """Fetch a single story by ID."""
    try:
        url = HN_ITEM_URL.format(story_id)
        with urllib.request.urlopen(url, timeout=30) as response:
            return json.loads(response.read().decode('utf-8'))
    except Exception as e:
        print(f"Error fetching story {story_id}: {e}")
        return None

def fetch_stories(limit: int = 10) -> List[Dict]:
    """Fetch top stories with full details."""
    story_ids = fetch_top_story_ids(limit)
    stories = []
    for sid in story_ids:
        story = fetch_story(sid)
        if story:
            stories.append({
                'id': story.get('id'),
                'title': story.get('title', ''),
                'url': story.get('url', ''),
                'score': story.get('score', 0),
                'by': story.get('by', ''),
                'time': story.get('time'),
                'descendants': story.get('descendants', 0)
            })
    return stories

def generate_markdown_digest(stories: List[Dict]) -> str:
    """Generate a markdown digest of stories."""
    lines = [
        f"# HackerNews Digest - {datetime.now().strftime('%Y-%m-%d')}",
        "",
        f"Top {len(stories)} stories from HackerNews",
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

def save_stories_json(stories: List[Dict], filename: str = "hn_stories.json"):
    """Save stories to JSON file."""
    with open(filename, 'w') as f:
        json.dump(stories, f, indent=2)
    print(f"Saved {len(stories)} stories to {filename}")

def main():
    print("Fetching top stories from HackerNews...")
    stories = fetch_stories(limit=10)
    
    if not stories:
        print("No stories fetched!")
        return
    
    # Save raw data
    save_stories_json(stories, f"hn_stories_{datetime.now().strftime('%Y%m%d')}.json")
    
    # Generate markdown digest
    digest = generate_markdown_digest(stories)
    digest_file = f"hn_digest_{datetime.now().strftime('%Y%m%d')}.md"
    with open(digest_file, 'w') as f:
        f.write(digest)
    print(f"Generated digest: {digest_file}")
    
    # Print summary to stdout
    print("\n" + "="*60)
    print(digest)
    print("="*60)

if __name__ == "__main__":
    main()