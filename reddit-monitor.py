#!/usr/bin/env python3
"""
Reddit Monitor - Automated extraction and summarization for r/openclaw
Uses scrape.do API to bypass bot detection.
Purpose: Internal monitoring only (修身 -> 齊家 -> 治國)
"""
import json
import urllib.request
import random
import time
from datetime import datetime

TOKEN = "950fd98b49c54faaa770710cb78bdf801678005862f"
SUBREDDIT = "openclaw"
BASE_URL = f"http://api.scrape.do/?url=https%3A%2F%2Fwww.reddit.com%2Fr%2F{SUBREDDIT}%2Fnew&token={TOKEN}"

# User-Agent rotation for anti-bot detection
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15",
]

def fetch_reddit_posts(max_retries=3):
    """Fetch new posts from r/openclaw using scrape.do with anti-bot techniques and auto-retry"""
    for attempt in range(1, max_retries + 1):
        try:
            # Random delay to mimic human behavior (1-5 seconds)
            delay = random.uniform(1, 5)
            print(f"⏳ Waiting {delay:.1f}s to mimic human behavior...")
            time.sleep(delay)
            
            # Select random User-Agent
            user_agent = random.choice(USER_AGENTS)
            print(f"🎭 Using User-Agent: {user_agent[:50]}... (Attempt {attempt}/{max_retries})")
            
            # Create request with User-Agent header
            req = urllib.request.Request(BASE_URL)
            req.add_header('User-Agent', user_agent)
            
            with urllib.request.urlopen(req, timeout=30) as response:
                html = response.read().decode('utf-8')
            
            print("✅ Content fetched successfully")
            return html
            
        except Exception as e:
            if attempt < max_retries:
                print(f"⚠️ Attempt {attempt} failed: {e}. Retrying in 3s...")
                time.sleep(3)
            else:
                return f"Error: All {max_retries} attempts failed. Last error: {e}"

def extract_posts(html):
    """Extract post titles and metadata from HTML - Improved reliability"""
    posts = []
    import re
    
    # Multiple extraction strategies for robustness
    strategies = [
        # Strategy 1: Look for common Reddit post title patterns in JSON
        (r'"text":"([^"]{20,100})"', "JSON text fields"),
        # Strategy 2: Look for span elements with title class
        (r'<span[^>]*class="[^"]*title[^"]*"[^>]*>([^<]+)</span>', "Title spans"),
        # Strategy 3: Look for h3 elements (common for post titles)
        (r'<h3[^>]*>([^<]+)</h3>', "H3 elements"),
        # Strategy 4: Look for data-testid="post-content" followed by text
        (r'data-testid="post-content"[^>]*>([^<]{20,100})', "Post content"),
        # Strategy 5: Generic text extraction with context
        (r'>([^<]{20,80})<[^>]*post', "Text before 'post'"),
    ]
    
    all_matches = []
    debug_info = []
    
    for pattern, strategy_name in strategies:
        try:
            matches = re.findall(pattern, html)
            if matches:
                debug_info.append(f"✅ {strategy_name}: {len(matches)} matches")
                all_matches.extend(matches)
        except Exception as e:
            debug_info.append(f"❌ {strategy_name}: {e}")
    
    # Filter and clean matches
    unique_titles = list(dict.fromkeys(all_matches))  # Remove duplicates, preserve order
    
    # Additional filtering: remove common false positives
    filtered_titles = []
    for title in unique_titles:
        clean_title = title.replace('\\n', ' ').replace('\\t', ' ').strip()
        # Skip if too short, starts with http, or is a common false positive
        if (len(clean_title) > 20 and 
            not clean_title.startswith('http') and
            not any(word in clean_title.lower() for word in ['join', 'sign in', 'log in', 'search'])):
            filtered_titles.append(clean_title)
    
    # Take top 5 unique titles
    for i, title in enumerate(filtered_titles[:5]):
        posts.append({
            "title": title,
            "score": "N/A",
            "time": datetime.now().isoformat()
        })
    
    # If still no posts, return a detailed error message
    if not posts:
        error_msg = f"No posts found. Debug info: {' | '.join(debug_info)}"
        return [{"title": error_msg, "score": "N/A", "time": datetime.now().isoformat()}]
    
    return posts

def generate_summary(posts):
    """Generate a concise summary of posts"""
    if not posts:
        return "No posts found."
    
    summary = f"📊 **r/{SUBREDDIT} - Latest Posts**\n"
    summary += f"🕒 {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}\n\n"
    
    for i, post in enumerate(posts, 1):
        summary += f"{i}. **{post['title']}** (Score: {post['score']})\n"
    
    return summary

def main():
    print(f"🔍 Fetching new posts from r/{SUBREDDIT}...")
    html = fetch_reddit_posts()
    
    if html.startswith("Error"):
        print(f"❌ {html}")
        return
    
    print("✅ Content fetched successfully")
    posts = extract_posts(html)
    summary = generate_summary(posts)
    
    print("\n" + "="*50)
    print(summary)
    print("="*50)
    
    # Save to memory file
    with open('/home/wkso/.openclaw/workspace/memory/reddit-monitor-output.txt', 'w') as f:
        f.write(f"=== {datetime.now().isoformat()} ===\n")
        f.write(summary)
        f.write(f"\nRaw HTML length: {len(html)}\n")
    
    print(f"💾 Saved to memory/reddit-monitor-output.txt")

if __name__ == "__main__":
    main()
