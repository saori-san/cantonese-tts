#!/usr/bin/env python3
"""Reddit login with playwright-stealth."""

from playwright.sync_api import sync_playwright
from playwright_stealth import stealth

USERNAME = "Ok-Treacle-3559"
PASSWORD = "saoriClaw1!"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        viewport={'width': 1920, 'height': 1080}
    )
    page = context.new_page()
    
    # Apply stealth
    stealth(page)
    
    try:
        page.goto("https://reddit.com/login")
        page.wait_for_timeout(5000)
        
        # Fill form
        page.fill("input[name='username']", USERNAME)
        page.fill("input[name='password']", PASSWORD)
        page.click("button[type='submit']")
        
        page.wait_for_timeout(5000)
        
        print(f"URL: {page.url}")
        print(f"Title: {page.title()}")
        
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/stealth_login.png")
        
    except Exception as e:
        print(f"Error: {e}")
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/stealth_error.png")
        
    browser.close()
