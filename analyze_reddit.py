#!/usr/bin/env python3
"""
Analyze r/openclaw posts for insights on formatting, trust, failures, etc.
Uses scrape.do API to bypass bot detection.
"""
import urllib.request
import re
import json
from collections import Counter

TOKEN = "950fd98b49c54faaa770710cb78bdf801678005862f"
SUBREDDIT = "openclaw"
BASE_URL = f"http://api.scrape.do/?url=https%3A%2F%2Fwww.reddit.com%2Fr%2F{SUBREDDIT}%2Fnew&token={TOKEN}"

def fetch_reddit_posts():
    """Fetch new posts from r/openclaw"""
    try:
        req = urllib.request.Request(BASE_URL)
        req.add_header('User-Agent', 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36')
        with urllib.request.urlopen(req, timeout=30) as response:
            html = response.read().decode('utf-8')
        return html
    except Exception as e:
        return f"Error: {e}"

def extract_posts(html):
    """Extract post titles and content"""
    posts = []
    
    # Try to extract JSON-like data
    # Look for patterns like "title": "..." or "text": "..."
    title_pattern = r'"title":"([^"]+)"'
    text_pattern = r'"text":"([^"]+)"'
    
    titles = re.findall(title_pattern, html)
    texts = re.findall(text_pattern, html)
    
    # Combine titles and texts
    for i, title in enumerate(titles[:10]):  # Limit to 10 posts
        title = title.replace('\\n', ' ').replace('\\t', ' ').strip()
        if len(title) > 20 and not title.startswith('http'):
            posts.append({
                "title": title,
                "text": texts[i] if i < len(texts) else ""
            })
    
    return posts

def analyze_posts(posts):
    """Analyze posts for insights"""
    insights = {
        "total_posts": len(posts),
        "keywords_found": Counter(),
        "topics": []
    }
    
    keywords = ["format", "table", "trust", "failure", "bug", "error", "integration", "tool", "telegram", "markdown", "api", "model", "fallback"]
    
    for post in posts:
        content = (post["title"] + " " + post["text"]).lower()
        for keyword in keywords:
            if keyword in content:
                insights["keywords_found"][keyword] += 1
    
    # Group posts by topic
    for post in posts:
        title = post["title"].lower()
        if "how" in title or "what" in title or "why" in title:
            insights["topics"].append(("Question", post["title"]))
        elif "bug" in title or "error" in title or "issue" in title:
            insights["topics"].append(("Problem", post["title"]))
        elif "guide" in title or "tutorial" in title or "how to" in title:
            insights["topics"].append(("Guide", post["title"]))
        else:
            insights["topics"].append(("Discussion", post["title"]))
    
    return insights

def main():
    print(f"🔍 Analyzing r/{SUBREDDIT} for insights...")
    html = fetch_reddit_posts()
    
    if html.startswith("Error"):
        print(f"❌ {html}")
        return
    
    print("✅ Content fetched successfully")
    posts = extract_posts(html)
    insights = analyze_posts(posts)
    
    print(f"\n📊 Analysis Results:")
    print(f"   Total posts analyzed: {insights['total_posts']}")
    print(f"   Keywords found: {dict(insights['keywords_found'])}")
    print(f"\n   Topics:")
    for topic_type, title in insights["topics"]:
        print(f"   - [{topic_type}] {title}")
    
    # Save to file
    with open("/home/wkso/.openclaw/workspace/memory/reddit-insights.txt", "w") as f:
        f.write(f"=== r/{SUBREDDIT} Analysis ===\n")
        f.write(f"Time: {__import__('datetime').datetime.now().isoformat()}\n\n")
        f.write(f"Total posts: {insights['total_posts']}\n")
        f.write(f"Keywords: {dict(insights['keywords_found'])}\n\n")
        f.write("Topics:\n")
        for topic_type, title in insights["topics"]:
            f.write(f"  - [{topic_type}] {title}\n")
    
    print(f"\n💾 Saved to memory/reddit-insights.txt")

if __name__ == "__main__":
    main()
