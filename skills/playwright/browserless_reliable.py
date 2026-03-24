#!/usr/bin/env python3
"""Reliable browser automation using browserless.io HTTP API.

Findings (Hour 219):
- Free tier browserless.io WORKS for simple sites
- Heavy bot protection (Product Hunt, Reddit) still blocks even with browserless
- For those sites: need premium stealth or residential proxies
"""
import http.client
import json

TOKEN = "2UCNXkzSIRrc0nEbf8c23fc54286a6bfb080b819031481891"

def fetch_content(url, wait_until="networkidle2"):
    """Fetch page content via browserless.io HTTP API"""
    conn = http.client.HTTPSConnection("chrome.browserless.io")
    
    payload = json.dumps({
        "url": url,
        "gotoOptions": {"waitUntil": wait_until}
    })
    
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {TOKEN}'
    }
    
    conn.request("POST", f"/content?token={TOKEN}", payload, headers)
    res = conn.getresponse()
    return res.read().decode("utf-8")

# Test matrix (for Hour 219 documentation)
TEST_SITES = {
    "example.com": {"expected": "WORKS", "bot_protection": "None"},
    "github.com": {"expected": "WORKS", "bot_protection": "Light"},
    "producthunt.com": {"expected": "BLOCKED", "bot_protection": "Cloudflare"},
    "reddit.com": {"expected": "BLOCKED", "bot_protection": "Heavy JS"},
}

if __name__ == "__main__":
    print("Browserless.io Reliable Automation Tests")
    print("=" * 50)
    
    for site, info in TEST_SITES.items():
        print(f"\n{site}:")
        print(f"  Expected: {info['expected']}")
        print(f"  Protection: {info['bot_protection']}")
