#!/usr/bin/env python3
"""Reddit login with stealth settings."""

from playwright.sync_api import sync_playwright

USERNAME = "Ok-Treacle-3559"
PASSWORD = "saoriClaw1!"

with sync_playwright() as p:
    # Launch with stealth args
    browser = p.chromium.launch(
        headless=True,
        args=[
            '--disable-blink-features=AutomationControlled',
            '--disable-web-security',
            '--disable-features=IsolateOrigins,site-per-process',
        ]
    )
    
    # Context with realistic settings
    context = browser.new_context(
        viewport={'width': 1920, 'height': 1080},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0'
    )
    
    # Block images to speed up
    # context.route("**/*.{png,jpg,jpeg,gif,webp}", lambda route: route.abort())
    
    page = context.new_page()
    
    # Hide webdriver property
    page.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
    """)
    
    try:
        print("Loading Reddit...")
        page.goto("https://www.reddit.com/login")
        
        # Wait for any login element
        print("Waiting for page...")
        page.wait_for_timeout(10000)
        
        # Try different selectors
        selectors = [
            "input[name='username']",
            "input[id='login-username']",
            "[data-testid='login-username']",
            "input[placeholder*='username']",
            "input[type='text']"
        ]
        
        found = None
        for sel in selectors:
            try:
                page.wait_for_selector(sel, timeout=5000)
                found = sel
                print(f"Found selector: {sel}")
                break
            except:
                continue
        
        if found:
            print(f"Filling login with: {found}")
            page.fill(found, USERNAME)
            
            # Find password field
            page.fill("input[type='password']", PASSWORD)
            
            # Submit
            page.click("button[type='submit']")
            
            page.wait_for_timeout(5000)
            print(f"After login: {page.url}")
        else:
            print("Could not find login form")
            
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/stealth_result.png")
        
    except Exception as e:
        print(f"Error: {e}")
        page.screenshot(path="/home/wkso/.openclaw/workspace/skills/playwright/stealth_error.png")
        
    browser.close()
