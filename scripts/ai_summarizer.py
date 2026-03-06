#!/usr/bin/env python3
"""
AI Summarizer using Google Gemini API
Generates real AI-powered summaries for HN stories.
"""

import os
import json
import asyncio
from typing import List, Dict, Optional
from datetime import datetime

try:
    import aiohttp
except ImportError:
    raise ImportError("aiohttp required. Install: pip install aiohttp")

# Gemini API configuration
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"


async def summarize_story(
    session: aiohttp.ClientSession,
    title: str,
    url: str,
    points: int,
    comments: int
) -> str:
    """Generate AI summary for a story using Gemini."""
    
    if not GEMINI_API_KEY:
        # Fallback: template-based summary
        return _template_summary(title, url, points, comments)
    
    prompt = f"""You are a tech newsletter writer. Summarize this HackerNews story for busy professionals.

Story Title: {title}
URL: {url}
Points: {points}
Comments: {comments}

Generate a 3-paragraph summary with these sections:
1. **Why it matters**: What's the significance?
2. **Key takeaway**: Main insight or learning
3. **For builders**: Actionable implication for developers/engineers

Keep it informative but concise (150-200 words total)."""

    try:
        async with session.post(
            f"{GEMINI_API_URL}?key={GEMINI_API_KEY}",
            json={
                "contents": [{
                    "parts": [{"text": prompt}]
                }],
                "generationConfig": {
                    "temperature": 0.7,
                    "maxOutputTokens": 300
                }
            }
        ) as response:
            if response.status != 200:
                error_text = await response.text()
                print(f"Gemini API error: {response.status} - {error_text}")
                return _template_summary(title, url, points, comments)
            
            data = await response.json()
            
            if "candidates" in data and data["candidates"]:
                summary = data["candidates"][0]["content"]["parts"][0]["text"]
                return summary.strip()
            else:
                print(f"Unexpected response: {data}")
                return _template_summary(title, url, points, comments)
                
    except Exception as e:
        print(f"Error calling Gemini: {e}")
        return _template_summary(title, url, points, comments)


def _template_summary(title: str, url: str, points: int, comments: int) -> str:
    """Fallback template-based summary."""
    return f"""**Why it matters:** {title} represents a significant development worth following.

**Key takeaway:** This story has gained {points} upvotes and {comments} comments, indicating strong community interest.

**For builders:** Consider how this might impact your work or present opportunities."""


async def generate_ai_digest(
    stories: List[Dict],
    max_stories: int = 5
) -> List[Dict]:
    """Generate AI summaries for top stories."""
    
    async with aiohttp.ClientSession() as session:
        tasks = []
        
        for story in stories[:max_stories]:
            task = summarize_story(
                session,
                story['title'],
                story.get('url', ''),
                story.get('score', 0),
                story.get('descendants', 0)
            )
            tasks.append(task)
        
        summaries = await asyncio.gather(*tasks)
        
        # Attach summaries to stories
        result = []
        for i, story in enumerate(stories[:max_stories]):
            story_with_summary = story.copy()
            story_with_summary['ai_summary'] = summaries[i]
            story_with_summary['summary_source'] = 'gemini' if GEMINI_API_KEY else 'template'
            result.append(story_with_summary)
        
        return result


def generate_markdown_digest(stories: List[Dict]) -> str:
    """Generate formatted markdown digest."""
    date_str = datetime.now().strftime('%B %d, %Y')
    
    lines = [
        f"# ⭐ AI Digest - {date_str}",
        "",
        f"*Top {len(stories)} stories from HackerNews with AI summaries*",
        "",
        "---",
        ""
    ]
    
    for i, story in enumerate(stories, 1):
        lines.append(f"## {i}. {story['title']}")
        lines.append("")
        lines.append(f"**Score:** ⬆️ {story.get('score', 0)} | **Comments:** 💬 {story.get('descendants', 0)}")
        lines.append(f"**Source:** 👤 {story.get('by', 'unknown')} | [HN Discussion](https://news.ycombinator.com/item?id={story.get('id')})")
        if story.get('url'):
            lines.append(f"**Article:** 🔗 [{story['url'][:50]}...]({story['url']})")
        lines.append("")
        lines.append("### 🤖 AI Summary")
        lines.append("")
        lines.append(story.get('ai_summary', 'No summary available.'))
        lines.append("")
        lines.append("---")
        lines.append("")
    
    lines.extend([
        "",
        "*Built with ⭐ by Saori | [Get Your Own Digest](https://aidigest.io)*"
    ])
    
    return "\n".join(lines)


async def main():
    """Test the AI summarizer."""
    import sys
    sys.path.insert(0, '/home/wkso/.openclaw/workspace/scripts')
    from hn_fetcher_async import fetch_stories
    
    print("=" * 60)
    print("🤖 AI Digest Generator with Gemini")
    print("=" * 60)
    print()
    
    if not GEMINI_API_KEY:
        print("⚠️  GEMINI_API_KEY not set - using template summaries")
        print("Set it with: export GEMINI_API_KEY=your_key_here")
        print()
    else:
        print("✅ Gemini API key configured")
        print()
    
    # Fetch stories
    print("Fetching stories...")
    stories = await fetch_stories(limit=3)
    print(f"Fetched {len(stories)} stories")
    print()
    
    # Generate AI summaries
    print("Generating AI summaries...")
    stories_with_summaries = await generate_ai_digest(stories, max_stories=3)
    print()
    
    # Display results
    for story in stories_with_summaries:
        print(f"📰 {story['title']}")
        print(f"   Source: {story.get('summary_source', 'unknown')}")
        print(f"   Summary: {story['ai_summary'][:200]}...")
        print()
    
    # Generate final digest
    digest = generate_markdown_digest(stories_with_summaries)
    
    print("=" * 60)
    print("Final Digest Preview:")
    print("=" * 60)
    print(digest[:2000])
    print("\n... [truncated] ...")


if __name__ == "__main__":
    asyncio.run(main())
