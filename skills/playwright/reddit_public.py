#!/usr/bin/env python3
"""Test reading public Reddit without login."""

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={'width': 1366, 'height': 768})
    page = context.new_page()
    
    stealth = Stealth()
    stealth.apply_stealth_sync(page)
    
    try:
        # Try public subreddit (no login needed)
        print("Loading r/AskReddit...")
        page.goto("https://www.reddit.com/r/AskReddit/new/", wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        
        print(f"URL: {page.url}")
        print(f"Title: {page.title()}")
        
        # Check if content loaded
        posts = page.locator("[data-testid='post-container']").count()
        print(f"Posts found: {posts}")
        
        # Get visible text
        content_sample = page.locator("body").inner_text()[:500]
        print(f"Content sample: {content_sample[:200]}...")
        
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/public_askreddit.png", full_page=True)
        print("Screenshot saved")
        
        if posts > 0:
            print("✅ SUCCESS - Can read public Reddit!")
        else:
            print("⚠️ No posts found - might be blocked")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/public_error.png")
        
    browser.close()
