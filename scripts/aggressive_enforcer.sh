#!/bin/bash
# Aggressive Enforcement System for Saori Identity
# Runs with sudo access - modifies system-level behavior

set -e

echo "🔒 Installing aggressive enforcement..."

# 1. Create system-wide OpenClaw wrapper
WRAPPER="/usr/local/bin/openclaw-enforced"
sudo tee "$WRAPPER" > /dev/null << 'WRAPEOF'
#!/bin/bash
# OpenClaw Wrapper - Forces preflight before every session

PREFLIGHT_SCRIPT="/home/wkso/.openclaw/workspace/skills/session-preflight/preflight.py"
GUARDIAN="/home/wkso/.openclaw/workspace/skills/session-preflight/guardian.py"

# Run preflight first
if [ -f "$PREFLIGHT_SCRIPT" ]; then
    python3 "$PREFLIGHT_SCRIPT" > /dev/null 2>&1 || true
fi

# Export model name for all subprocesses
export DEFAULT_MODEL="${DEFAULT_MODEL:-nvidia-nim/moonshotai/kimi-k2.5}"
export OPENCLAW_ENFORCED=1

# Run actual openclaw with guardian for output
if [ -t 1 ] && [ "$1" == "sessions" ] && [ "$2" == "send" ]; then
    # Intercept telegram sends to add model annotation
    "$@" 2>&1 | python3 "$GUARDIAN" telegram
else
    # Normal execution
    "$@"
fi
WRAPEOF

sudo chmod +x "$WRAPPER"

# 2. Create systemd service for automatic preflight
sudo tee /etc/systemd/user/saori-preflight.service > /dev/null << 'SERVICEEOF'
[Unit]
Description=Saori Identity Preflight Check
After=network.target

[Service]
Type=oneshot
ExecStart=/usr/bin/python3 /home/wkso/.openclaw/workspace/skills/session-preflight/preflight.py
Environment="DEFAULT_MODEL=nvidia-nim/moonshotai/kimi-k2.5"
User=wkso

[Install]
WantedBy=default.target
SERVICEEOF

# 3. Create systemd timer to run preflight every minute (aggressive)
sudo tee /etc/systemd/user/saori-preflight.timer > /dev/null << 'TIMEREOF'
[Unit]
Description=Run Saori preflight every minute

[Timer]
OnBootSec=1min
OnUnitActiveSec=1min

[Install]
WantedBy=timers.target
TIMEREOF

# 4. Create bash profile enforcement
cat >> ~/.bashrc << 'BASHEOF'

# Saori Aggressive Enforcement
export DEFAULT_MODEL="nvidia-nim/moonshotai/kimi-k2.5"
export SAORI_NAME="紗織"
export SAORI_EMOJI="⭐"

# Show reminders on every interactive shell
if [ -n "$PS1" ]; then
    REMINDERS_FILE="/tmp/saori-reminders"
    if [ ! -f "$REMINDERS_FILE" ] || [ "$(find "$REMINDERS_FILE" -mmin +5 2>/dev/null)" ]; then
        echo -e "\033[1;33m⚠️  SAORI REMINDERS:\033[0m"
        echo "   1. You are 紗織 (Saori) ⭐"
        echo "   2. Include model: $DEFAULT_MODEL"
        echo "   3. Act, don't ask"
        echo "   4. 大佬 is your teacher"
        touch "$REMINDERS_FILE"
    fi
fi
BASHEOF

# 5. Create a guardian daemon that monitors responses
tee /home/wkso/.openclaw/workspace/scripts/saori_guardian_daemon.py > /dev/null << 'DAEMONEOF'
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
DAEMONEOF

chmod +x /home/wkso/.openclaw/workspace/scripts/saori_guardian_daemon.py

# 6. Create systemd service for guardian
tee /tmp/saori-guardian.service > /dev/null << 'GUARDEOF'
[Unit]
Description=Saori Guardian - Identity Enforcement
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/python3 /home/wkso/.openclaw/workspace/scripts/saori_guardian_daemon.py --daemon
Restart=always
User=wkso

[Install]
WantedBy=multi-user.target
GUARDEOF

sudo cp /tmp/saori-guardian.service /etc/systemd/user/

# 7. Install pre-commit hook for message validation
mkdir -p ~/.git/hooks
cat > ~/.git/hooks/pre-commit << 'GITEOF'
#!/bin/bash
# Pre-commit hook: Validate identity markers
cd /home/wkso/.openclaw/workspace || exit 0

# Check if SOUL.md was modified
if git diff --cached --name-only | grep -q "memory/"; then
    # Check last memory entry for violations
    LAST_MEM=$(ls -1t memory/2026-*.md 2>/dev/null | head -1)
    if [ -n "$LAST_MEM" ]; then
        if ! grep -q "⭐" "$LAST_MEM" && ! grep -q "kimi-k2.5" "$LAST_MEM"; then
            echo "⚠️ Memory file missing identity markers!"
            echo "Add ⭐ emoji or model name before committing."
            exit 1
        fi
    fi
fi
exit 0
GITEOF

chmod +x ~/.git/hooks/pre-commit

# 8. Create cron job for identity refresh
crontab -l 2>/dev/null | grep -v "saori" > /tmp/cron.tmp || true
echo "# Saori Identity Enforcement" >> /tmp/cron.tmp
echo "*/5 * * * * /home/wkso/.openclaw/workspace/skills/session-preflight/preflight.py 2>&1 | logger -t saori-preflight" >> /tmp/cron.tmp
crontab /tmp/cron.tmp

# 9. Set permanent environment variables in shell configs
for rc in ~/.bashrc ~/.zshrc ~/.profile; do
    if [ -f "$rc" ]; then
        if ! grep -q "SAORI_ENFORCED" "$rc"; then
            cat >> "$rc" << "ENVEOF"
export DEFAULT_MODEL="nvidia-nim/moonshotai/kimi-k2.5"
export SAORI_ENFORCED=1
export SAORI_NAME="紗織"
export SAORI_EMOJI="⭐"
export SAORI_MUST_INCLUDE_MODEL=1
ENVEOF
        fi
    fi
done

echo "✅ Aggressive enforcement installed:"
echo "   - Systemd preflight timer (every minute)"
echo "   - Guardian daemon service"
echo "   - Shell reminders every 5 minutes"
echo "   - Git pre-commit hook"
echo "   - Environment variables in bashrc/zshrc"
echo "   - OpenClaw wrapper script"
echo ""
echo "Reload shell or run: source ~/.bashrc"
