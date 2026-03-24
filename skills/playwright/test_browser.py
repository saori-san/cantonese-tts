#!/usr/bin/env python3
"""Test Playwright browser automation."""

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    # Launch headless browser
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    
    # Navigate to test page
    page.goto("https://example.com")
    title = page.title()
    content = page.content()[:500]
    
    print(f"Title: {title}")
    print(f"Content preview: {content[:200]}...")
    
    browser.close()
    print("✅ Playwright test complete")
