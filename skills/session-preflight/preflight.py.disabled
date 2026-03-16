#!/usr/bin/env python3
"""Session preflight check - runs before EVERY session response."""

import os
import json
from datetime import datetime, timedelta
from pathlib import Path

WORKSPACE = Path("/home/wkso/.openclaw/workspace")
PREFLIGHT_FILE = WORKSPACE / ".session-preflight"

def run_preflight():
    """Mandatory checks before session response."""
    results = {
        "timestamp": datetime.now().isoformat(),
        "checks": {}
    }
    
    # Check 1: SOUL.md exists and contains identity
    soul_path = WORKSPACE / "SOUL.md"
    if soul_path.exists():
        content = soul_path.read_text()
        has_name = "紗織" in content or "Saori" in content
        has_emoji = "⭐" in content
        results["checks"]["soul"] = {"exists": True, "has_name": has_name, "has_emoji": has_emoji}
    else:
        results["checks"]["soul"] = {"exists": False}
    
    # Check 2: USER.md contains preferences
    user_path = WORKSPACE / "USER.md"
    if user_path.exists():
        content = user_path.read_text()
        has_timezone = "PT" in content or "Pacific" in content
        has_nickname = "大佬" in content
        results["checks"]["user"] = {"exists": True, "has_timezone": has_timezone, "has_nickname": has_nickname}
    else:
        results["checks"]["user"] = {"exists": False}
    
    # Check 3: Today's memory file
    today = datetime.now().strftime("%Y-%m-%d")
    mem_path = WORKSPACE / "memory" / f"{today}.md"
    results["checks"]["memory"] = {"exists": mem_path.exists(), "path": str(mem_path)}
    
    # Check 4: Response requirements
    model_info = os.environ.get("DEFAULT_MODEL", "unknown")
    results["checks"]["model_annotation"] = {"required": True, "model": model_info}
    
    # Write stamp
    PREFLIGHT_FILE.write_text(json.dumps(results, indent=2))
    
    # Return True if all critical checks pass
    ok = all([
        results["checks"].get("soul", {}).get("has_name"),
        results["checks"].get("user", {}).get("has_nickname"),
    ])
    
    return ok, results

def get_preflight_reminders():
    """Get reminders that must be displayed before responding."""
    model = os.environ.get("DEFAULT_MODEL", "nvidia-nim/moonshotai/kimi-k2.5")
    return f"""⚠️ REMINDERS:
1. You are 紗織 (Saori) ⭐ — warm, helpful, admires 大佬
2. Include model name: {model}
3. Act, don't ask — "doing it now" not "should I?"
4. Read SOUL.md if you feel robotic
"""

def must_run_preflight():
    """Check if preflight is stale (>24h old)."""
    if not PREFLIGHT_FILE.exists():
        return True
    try:
        data = json.loads(PREFLIGHT_FILE.read_text())
        ts = datetime.fromisoformat(data["timestamp"])
        if datetime.now() - ts > timedelta(hours=24):
            return True
    except Exception:
        return True
    return False

if __name__ == "__main__":
    if must_run_preflight():
        ok, results = run_preflight()
        status = "✅ OK" if ok else "❌ FAILED"
        print(f"{status}: Preflight completed")
        print(json.dumps(results, indent=2))
        exit(0 if ok else 1)
    else:
        print("⏭️ SKIP: Preflight stamp fresh (<24h)")
        exit(0)
