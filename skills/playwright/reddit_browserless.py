#!/usr/bin/env python3
"""Test Reddit scraping with browserless.io using stealth techniques.

Goal: Read Reddit content without Cloudflare blocking.
Approaches to try:
1. playwright-stealth plugin
2. Wait longer for JS execution
3. Use session API to persist cookies
4. Different browserless endpoints
"""
import asyncio
from playwright.async_api import async_playwright

TOKEN = "2UCNXkzSIRrc0nEbf8c23fc54286a6bfb080b819031481891"
ASYNC_URL = f"wss://chrome.browserless.io?token={TOKEN}"

async def test_reddit_with_stealth():
    """Try connecting to browserless with stealth options"""
    async with async_playwright() as p:
        try:
            print("Connecting to browserless WebSocket...")
            browser = await p.chromium.connect(ASYNC_URL)
            
            # Create context with stealth-like settings
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            
            page = await context.new_page()
            
            print("Navigating to Reddit...")
            await page.goto('https://www.reddit.com/r/AskReddit', 
                          wait_until='networkidle', 
                          timeout=60000)
            
            print(f"Page title: {await page.title()}")
            
            # Wait a bit for any JS execution
            await page.wait_for_timeout(5000)
            
            # Check for post titles
            posts = await page.locator('[data-testid="post-container"]').count()
            print(f"Found {posts} post containers")
            
            # Get content
            content = await page.content()
            if 'Just a moment' in content or 'challenge-platform' in content:
                print("❌ Cloudflare still blocking")
            elif 'AskReddit' in content and posts > 0:
                print("✅ Successfully loaded Reddit!")
                # Extract some titles
                titles = await page.locator('h3').all_text_contents()
                print(f"Sample titles: {titles[:3]}")
            else:
                print("⚠️ Page loaded but no clear content")
                
            await browser.close()
            
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_reddit_with_stealth())
