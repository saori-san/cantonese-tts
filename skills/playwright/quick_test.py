#!/usr/bin/env python3
"""Quick Playwright test."""

from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.goto("https://example.com")
    print(f"Loaded: {page.title()}")
    browser.close()
