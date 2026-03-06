#!/usr/bin/env python3
"""Auto-annotates responses with model info for Telegram.
Run through this wrapper before sending to Telegram."""

import os
import sys

def annotate(message: str) -> str:
    """Add model info to every Telegram response."""
    model = os.environ.get("DEFAULT_MODEL", "nvidia-nim/moonshotai/kimi-k2.5")
    
    # Don't annotate if already present
    if model in message:
        return message
    
    # Don't annotate NO_REPLY
    if message.strip() == "NO_REPLY":
        return message
    
    # Add model at end with clear separator
    return f"{message}\n\n— {model}"

if __name__ == "__main__":
    msg = sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()
    print(annotate(msg))
