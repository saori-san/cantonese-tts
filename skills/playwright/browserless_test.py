#!/usr/bin/env python3
"""Test Browserless.io connection."""

from playwright.sync_api import sync_playwright

BROWSERLESS_TOKEN = "2UCNXkzSIRrc0nEbf8c23fc54286a6bfb080b819031481891"
BROWSERLESS_URL = f"wss://chrome.browserless.io?token={BROWSERLESS_TOKEN}"

with sync_playwright() as p:
    try:
        print("Connecting to Browserless...")
        browser = p.chromium.connect(BROWSERLESS_URL)
        print("✅ Connected!")
        
        page = browser.new_page()
        
        # Test on simple site first
        print("Loading example.com...")
        page.goto("https://example.com")
        title = page.title()
        print(f"Title: {title}")
        
        # Now test Reddit
        print("Loading Reddit...")
        page.goto("https://reddit.com/r/AskReddit/new/")
        page.wait_for_timeout(5000)
        
        reddit_title = page.title()
        print(f"Reddit title: {reddit_title}")
        
        # Check for content
        content = page.locator("body").inner_text()[:300]
        print(f"Content preview: {content[:200]}")
        
        # Screenshot
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/browserless_reddit.png")
        print("Screenshot saved")
        
        if "blocked" not in content.lower():
            print("✅ SUCCESS - Reddit loads without block!")
        else:
            print("⚠️ Might still have issues")
            
        browser.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")
