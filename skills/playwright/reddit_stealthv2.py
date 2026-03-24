#!/usr/bin/env python3
"""Reddit login with playwright-stealth v2."""

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

USERNAME = "Ok-Treacle-3559"
PASSWORD = "saoriClaw1!"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={'width': 1366, 'height': 768}
    )
    page = context.new_page()
    
    # Apply stealth - use Stealth class
    stealth = Stealth()
    stealth.apply_stealth_sync(page)
    
    try:
        print("Loading Reddit...")
        page.goto("https://reddit.com/login", wait_until="domcontentloaded")
        page.wait_for_timeout(8000)
        
        print("Taking screenshot before login...")
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/before_login.png")
        
        # Check if we can find login form
        if page.locator("input[name='username']").count() > 0:
            print("Found login form")
            page.fill("input[name='username']", USERNAME)
            page.fill("input[name='password']", PASSWORD)
            page.click("button[type='submit']")
            page.wait_for_timeout(5000)
            print(f"After submit: {page.url}")
        else:
            print("No login form found - checking what page shows")
            print(f"URL: {page.url}")
            
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/after_stealth.png")
        print("Screenshot saved")
        
    except Exception as e:
        print(f"Error: {e}")
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/error_v2.png")
        
    browser.close()
