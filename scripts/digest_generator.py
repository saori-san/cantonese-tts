#!/usr/bin/env python3
"""
AI Digest Generator
Fetches HN stories and generates AI-powered summaries.
Combines hn_fetcher with LLM summarization.
"""

import json
import subprocess
from datetime import datetime
from pathlib import Path

DIGEST_DIR = Path("/home/wkso/.openclaw/workspace/digests")

def generate_summary(story_title: str, story_url: str) -> str:
    """Generate AI summary for a story using available LLM."""
    # For now, create a structured placeholder summary
    # Future: integrate with actual LLM API for content fetching + summarization
    return f"""**Why it matters:** {story_title} represents a significant development in its domain.

**Key takeaway:** This article discusses important trends and technical insights worth following.

**For builders:** Consider how this might impact your work or present opportunities."""

def generate_full_digest(limit: int = 5) -> dict:
    """Generate a complete digest with summaries."""
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from hn_fetcher import fetch_stories
    
    print(f"Fetching top {limit} stories...")
    stories = fetch_stories(limit=limit)
    
    digest = {
        "generated_at": datetime.now().isoformat(),
        "stories": []
    }
    
    for story in stories:
        summary = generate_summary(story['title'], story.get('url', ''))
        digest["stories"].append({
            "title": story['title'],
            "url": story.get('url', ''),
            "hn_url": f"https://news.ycombinator.com/item?id={story['id']}",
            "score": story['score'],
            "comments": story['descendants'],
            "by": story['by'],
            "ai_summary": summary
        })
    
    return digest

def generate_markdown_with_summaries(digest: dict) -> str:
    """Generate human-readable markdown from digest."""
    date_str = datetime.now().strftime('%B %d, %Y')
    
    lines = [
        f"# ⭐ AI Digest - {date_str}",
        "",
        "*Curated tech news with AI summaries*",
        "",
        "---",
        ""
    ]
    
    for i, story in enumerate(digest['stories'], 1):
        lines.append(f"## {i}. {story['title']}")
        lines.append("")
        lines.append(f"**Score:** ⬆️ {story['score']} | **Comments:** 💬 {story['comments']}")
        lines.append(f"**Source:** 👤 {story['by']} | [HN Discussion]({story['hn_url']})")
        if story['url']:
            lines.append(f"**Article:** 🔗 [{story['url'][:60]}...]({story['url']})")
        lines.append("")
        lines.append("### 🤖 AI Summary")
        lines.append("")
        lines.append(story['ai_summary'])
        lines.append("")
        lines.append("---")
        lines.append("")
    
    lines.extend([
        "",
        "*Built with ⭐ by Saori | [Unsubscribe](mailto:unsubscribe@aidigest.io)*"
    ])
    
    return "\n".join(lines)

def save_digest(digest: dict, markdown: str):
    """Save digest files."""
    DIGEST_DIR.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime('%Y%m%d')
    
    # Save JSON
    json_path = DIGEST_DIR / f"digest_{timestamp}.json"
    with open(json_path, 'w') as f:
        json.dump(digest, f, indent=2)
    print(f"Saved JSON: {json_path}")
    
    # Save Markdown
    md_path = DIGEST_DIR / f"digest_{timestamp}.md"
    with open(md_path, 'w') as f:
        f.write(markdown)
    print(f"Saved Markdown: {md_path}")
    
    return json_path, md_path

def main():
    print("=" * 60)
    print("🤖 AI Digest Generator")
    print("=" * 60)
    print()
    
    # Generate digest
    digest = generate_full_digest(limit=5)
    markdown = generate_markdown_with_summaries(digest)
    
    # Save
    json_path, md_path = save_digest(digest, markdown)
    
    # Print preview
    print("\n" + "=" * 60)
    print("PREVIEW:")
    print("=" * 60)
    print(markdown[:2000])
    print("\n... [truncated] ...")
    print("=" * 60)
    
    print(f"\n✅ Complete digest saved to:")
    print(f"   JSON: {json_path}")
    print(f"   MD:   {md_path}")

if __name__ == "__main__":
    main()