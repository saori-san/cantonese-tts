#!/usr/bin/env python3
"""Test Reddit login with Playwright."""

from playwright.sync_api import sync_playwright
import time

USERNAME = "Ok-Treacle-3559"
PASSWORD = "saoriClaw1!"

with sync_playwright() as p:
    # Launch browser (headless but with args to appear more human)
    browser = p.chromium.launch(
        headless=True,
        args=['--disable-blink-features=AutomationControlled']
    )
    
    context = browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
    )
    
    page = context.new_page()
    
    try:
        # Go to Reddit login
        print("Navigating to Reddit...")
        page.goto("https://www.reddit.com/login", wait_until="networkidle")
        
        # Wait for login form
        page.wait_for_selector("input[name='username']", timeout=10000)
        
        # Fill credentials (human-like delays)
        print("Entering username...")
        page.fill("input[name='username']", USERNAME)
        time.sleep(0.5)
        
        print("Entering password...")
        page.fill("input[name='password']", PASSWORD)
        time.sleep(0.5)
        
        # Click login button
        print("Clicking login...")
        page.click("button[type='submit']")
        
        # Wait for navigation
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        
        # Check if logged in (look for user menu or profile)
        print(f"Current URL: {page.url}")
        
        # Try to go to profile
        profile_url = f"https://www.reddit.com/user/{USERNAME}/"
        print(f"Navigating to profile: {profile_url}")
        page.goto(profile_url, wait_until="networkidle")
        
        title = page.title()
        print(f"Page title: {title}")
        
        # Take screenshot
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/reddit_profile.png")
        print("Screenshot saved: reddit_profile.png")
        
        # Check if we see "overview" or profile content
        content = page.content()
        if USERNAME in content or "overview" in content:
            print("✅ Login appears successful!")
        else:
            print("⚠️ May need 2FA or CAPTCHA")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/reddit_error.png")
        
    browser.close()
    print("Browser closed.")
