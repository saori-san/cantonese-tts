#!/usr/bin/env python3
"""
Search r/openclaw for specific topics related to formatting, trust, failures, etc.
Uses scrape.do API to bypass bot detection.
"""
import urllib.request
import re
import json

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

def search_posts(html, keywords):
    """Search for posts containing specific keywords"""
    # Extract post titles and content
    # Look for patterns like "title: ..." or "text: ..."
    posts = []
    
    # Simple extraction: find text blocks that might contain keywords
    # This is a simplified version; a real implementation would parse JSON or use BeautifulSoup
    lines = html.split('\n')
    for i, line in enumerate(lines):
        for keyword in keywords:
            if keyword.lower() in line.lower():
                # Extract surrounding context (50 chars before and after)
                start = max(0, line.find(keyword) - 50)
                end = min(len(line), line.find(keyword) + len(keyword) + 50)
                context = line[start:end]
                posts.append({
                    "keyword": keyword,
                    "context": context.strip(),
                    "line_number": i
                })
                break
    
    return posts

def main():
    keywords = ["format", "table", "trust", "failure", "bug", "error", "integration", "tool", "telegram", "markdown"]
    
    print(f"🔍 Searching r/{SUBREDDIT} for: {', '.join(keywords)}")
    html = fetch_reddit_posts()
    
    if html.startswith("Error"):
        print(f"❌ {html}")
        return
    
    print("✅ Content fetched successfully")
    results = search_posts(html, keywords)
    
    if not results:
        print("ℹ️ No posts found matching keywords. Showing latest posts instead:")
        # Fallback: show latest posts
        posts = re.findall(r'"text":"([^"]{20,100})"', html)
        for i, post in enumerate(posts[:5]):
            print(f"{i+1}. {post.strip()}")
    else:
        print(f"📊 Found {len(results)} matches:")
        for i, result in enumerate(results, 1):
            print(f"{i}. Keyword: {result['keyword']}")
            print(f"   Context: {result['context']}")
            print()

if __name__ == "__main__":
    main()
