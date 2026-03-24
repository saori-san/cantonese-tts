#!/usr/bin/env python3
"""Test Browserless.io v2."""

from playwright.sync_api import sync_playwright

TOKEN = "2UCNXkzSIRrc0nEbf8c23fc54286a6bfb080b819031481891"

# Different URL formats to try
urls = [
    f"wss://chrome.browserless.io?token={TOKEN}",
    f"wss://chrome.browserless.io/playwright?token={TOKEN}",
    f"wss://browserless.io?token={TOKEN}",
]

for url in urls:
    print(f"\nTrying: {url[:50]}...")
    try:
        with sync_playwright() as p:
            browser = p.chromium.connect(url, timeout=10000)
            print("✅ Connected!")
            page = browser.new_page()
            page.goto("https://example.com", timeout=10000)
            print(f"Title: {page.title()}")
            browser.close()
            break
    except Exception as e:
        print(f"❌ Failed: {str(e)[:100]}")
