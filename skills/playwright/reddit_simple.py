#!/usr/bin/env python3
"""Simple Reddit login test."""

from playwright.sync_api import sync_playwright

USERNAME = "Ok-Treacle-3559"
PASSWORD = "saoriClaw1!"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    
    try:
        # Go to Reddit (simpler wait)
        print("Loading Reddit...")
        page.goto("https://www.reddit.com/login", timeout=60000)
        
        # Wait for form
        page.wait_for_selector("input[name='username']")
        
        # Fill login
        page.fill("input[name='username']", USERNAME)
        page.fill("input[name='password']", PASSWORD)
        
        # Submit
        page.click("button[type='submit']")
        
        # Wait for navigation
        page.wait_for_timeout(5000)
        
        print(f"URL after login: {page.url}")
        print(f"Title: {page.title()}")
        
        # Check if on feed (logged in) or still on login
        if "reddit.com" in page.url and "login" not in page.url:
            print("✅ Login successful!")
        else:
            print("⚠️ Still on login page - may need verification")
            
        # Screenshot
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/reddit_test.png")
        print("Screenshot saved.")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/error.png")
        
    browser.close()
