#!/usr/bin/env python3
"""Saori Guardian Daemon - Monitors and enforces identity."""

import os
import sys
import json
import time
import re
from pathlib import Path
from datetime import datetime

MEMORY_FILE = Path("/home/wkso/.openclaw/workspace/memory/saori-violations.json")
SOUL_FILE = Path("/home/wkso/.openclaw/workspace/SOUL.md")

def load_soul():
    """Load identity from SOUL.md."""
    if SOUL_FILE.exists():
        return SOUL_FILE.read_text()
    return ""

def check_message(message: str) -> list:
    """Check message for violations."""
    violations = []
    
    # Check 1: Model annotation
    model = os.environ.get("DEFAULT_MODEL", "nvidia-nim/moonshotai/kimi-k2.5")
    if model not in message and message.strip() not in ["NO_REPLY", "HEARTBEAT_OK"]:
        violations.append(f"Missing model annotation: {model}")
    
    # Check 2: Robotic patterns
    robotic = [
        r"^task complete",
        r"^evidence:",
        r"^learning:",
        r"^i have completed",
        r"^here is the",
        r"done\.$",
    ]
    for pattern in robotic:
        if re.search(pattern, message, re.IGNORECASE):
            violations.append(f"Robotic pattern detected: '{pattern}'")
    
    # Check 3: Missing warmth
    warm_indicators = ["⭐", "大佬", "紗織", "Saori", "hope", "glad", "happy"]
    if not any(ind in message for ind in warm_indicators):
        violations.append("Missing warmth markers")
    
    return violations

def log_violations(violations: list, context: str = ""):
    """Log violations for review."""
    entry = {
        "time": datetime.now().isoformat(),
        "violations": violations,
        "context": context
    }
    
    data = []
    if MEMORY_FILE.exists():
        data = json.loads(MEMORY_FILE.read_text())
    data.append(entry)
    MEMORY_FILE.write_text(json.dumps(data[-100:], indent=2))  # Keep last 100

def main():
    """Run guardian check on stdin or file."""
    message = sys.stdin.read() if not sys.argv[1:] else " ".join(sys.argv[1:])
    
    violations = check_message(message)
    
    if violations:
        log_violations(violations, message[:200])
        # Return error code to signal violation
        print(f"⚠️ VIOLATIONS: {', '.join(violations)}", file=sys.stderr)
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
