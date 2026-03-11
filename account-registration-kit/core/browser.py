#!/usr/bin/env python3
"""Stealth browser wrapper for anti-detection."""

import random
import asyncio
from typing import Optional
from playwright.async_api import async_playwright, Page, Browser, BrowserContext


class StealthBrowser:
    """
    Browser with anti-detection features.
    
    Hides automation fingerprints, mimics human behavior.
    """
    
    def __init__(self, proxy: Optional[str] = None):
        self.proxy = proxy
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        
    async def __aenter__(self):
        """Async context manager entry."""
        await self.launch()
        return self
        
    async def __aexit__(self, *args):
        """Async context manager exit."""
        await self.close()
        
    async def launch(self):
        """Launch browser with stealth settings."""
        self.playwright = await async_playwright().start()
        
        # Browser args to evade detection
        args = [
            '--disable-blink-features=AutomationControlled',
            '--disable-web-security',
            '--disable-features=IsolateOrigins,site-per-process',
        ]
        
        browser_opts = {
            'headless': False,  # Headless is easily detected
            'args': args,
        }
        
        if self.proxy:
            browser_opts['proxy'] = {'server': self.proxy}
        
        self.browser = await self.playwright.chromium.launch(**browser_opts)
        
        # Context with human-like settings
        self.context = await self.browser.new_context(
            viewport={'width': 1920, 'height': 1080},
            timezone_id='America/Los_Angeles',
            locale='en-US',
            geolocation={'latitude': 37.7749, 'longitude': -122.4194},
            permissions=['geolocation'],
        )
        
        # Inject stealth scripts
        await self._apply_stealth()
        
        self.page = await self.context.new_page()
        
    async def _apply_stealth(self):
        """Inject JavaScript to hide automation."""
        await self.context.add_init_script("""
            // Hide webdriver
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined,
            });
            
            // Hide automation flags
            delete window.chrome;
            delete navigator.chrome;
            
            // Mock plugins (real browsers have plugins)
            Object.defineProperty(navigator, 'plugins', {
                get: () => [
                    {name: 'Chrome PDF Plugin'}, 
                    {name: 'Native Client'}
                ],
            });
        """)
        
    async def human_click(self, selector: str):
        """Click with random delay like human."""
        await self.page.wait_for_timeout(random.randint(500, 1500))
        await self.page.click(selector)
        await self.page.wait_for_timeout(random.randint(200, 800))
        
    async def human_type(self, selector: str, text: str):
        """Type with human-like delays."""
        await self.page.click(selector)
        await self.page.wait_for_timeout(random.randint(100, 300))
        
        for char in text:
            await self.page.type(selector, char, delay=random.randint(50, 200))
            if char == ' ':
                await self.page.wait_for_timeout(random.randint(100, 500))
                
    async def close(self):
        """Clean shutdown."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
