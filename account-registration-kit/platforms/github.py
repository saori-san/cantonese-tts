#!/usr/bin/env python3
"""GitHub account registration automation."""

import asyncio
from typing import Optional
from core.browser import StealthBrowser


class GitHubRegistration:
    """
    Automated GitHub account signup.
    
    Requirements:
    - Residential proxy (not datacenter)
    - Valid email (Zoho recommended)
    - Human-like behavior critical
    """
    
    URL_SIGNUP = "https://github.com/signup"
    
    def __init__(self, proxy: Optional[str] = None):
        self.proxy = proxy
        self.browser = StealthBrowser(proxy=proxy)
        
    async def register(self, email: str, password: str, username: str) -> dict:
        """
        Complete registration flow.
        
        Args:
            email: Valid email for verification
            password: Strong password (12+ chars, mixed)
            username: Desired username
            
        Returns:
            dict with {success, username, email, message}
        """
        async with self.browser:
            page = self.browser.page
            
            # Navigate
            await page.goto(self.URL_SIGNUP)
            await page.wait_for_load_state('networkidle')
            
            # Step 1: Email
            print("Step 1: Entering email...")
            await self.browser.human_click('input#email')
            await self.browser.human_type('input#email', email)
            await self.browser.human_click('button[data-continue-to="password-container"]')
            
            # Step 2: Password
            print("Step 2: Entering password...")
            await page.wait_for_selector('input#password', state='visible')
            await self.browser.human_type('input#password', password)
            await self.browser.human_click('button[data-continue-to="username-container"]')
            
            # Step 3: Username
            print("Step 3: Entering username...")
            try:
                await page.wait_for_selector('input#login', state='visible', timeout=5000)
            except:
                # CAPTCHA or other check
                print("Warning: Delay detected (possible CAPTCHA)")
            
            await self.browser.human_type('input#login', username)
            await self.browser.human_click('button[data-continue-to="opt-in-container"]')
            
            # Step 4: Product updates (skip)
            print("Step 4: Opting out...")
            await page.click('input[value="n"]')
            await self.browser.human_click('button[data-continue-to="captcha-and-submit-container"]')
            
            # Step 5: Check for CAPTCHA
            print("Step 5: Checking for CAPTCHA...")
            await asyncio.sleep(3)
            
            # Handle result
            current_url = page.url
            if "github.com" in current_url and "signup" not in current_url:
                # Success! (Redirected to dashboard)
                return {
                    'success': True,
                    'username': username,
                    'email': email,
                    'message': 'Registration successful'
                }
            else:
                # Failure - likely CAPTCHA or rate limit
                return {
                    'success': False,
                    'username': username,
                    'email': email,
                    'message': 'Blocked at: ' + current_url
                }


async def main():
    """Test GitHub registration."""
    # This is a demo - requires actual credentials
    reg = GitHubRegistration(proxy="http://user:pass@proxy:8080")
    result = await reg.register(
        email="test@example.com",
        password="SecurePass123!",
        username="testuser123"
    )
    print(result)


if __name__ == "__main__":
    asyncio.run(main())
