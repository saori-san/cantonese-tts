#!/usr/bin/env python3
"""Check Reddit page content."""

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    
    # Go to Reddit
    page.goto("https://www.reddit.com/login", timeout=30000)
    page.wait_for_timeout(5000)
    
    # Get page info
    print(f"URL: {page.url}")
    print(f"Title: {page.title()}")
    
    # Get HTML
    html = page.content()
    print(f"HTML length: {len(html)}")
    print(f"First 500 chars: {html[:500]}")
    
    # Screenshot
    page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/reddit_page.png", full_page=True)
    print("Screenshot saved.")
    
    browser.close()
