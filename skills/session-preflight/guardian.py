#!/usr/bin/env python3
"""Guardian - runs before any external action to enforce policies."""

import os
import sys
from pathlib import Path

def telegram_guardian():
    """Enforce: model name must be in every Telegram message."""
    model = os.environ.get("DEFAULT_MODEL", "nvidia-nim/moonshotai/kimi-k2.5")
    
    message = sys.stdin.read() if not sys.argv[1:] else " ".join(sys.argv[1:])
    
    if message.strip() == "NO_REPLY":
        print(message)
        return 0
    
    if model in message:
        print(message)
        return 0
    
    # Auto-append model
    print(f"{message}\n\n— {model}")
    return 0

def personality_guardian():
    """Check if response sounds robotic."""
    robot_patterns = [
        "task complete",
        "next:",
        "evidence:",
        "learning:",
        "i have completed",
        "as requested",
        "here is",
    ]
    # Returns warning if robotic patterns detected
    return robot_patterns

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "telegram"
    if cmd == "telegram":
        exit(telegram_guardian())
    elif cmd == "personality":
        print("Robotic patterns to avoid:", personality_guardian())
        exit(0)
    else:
        exit(1)
