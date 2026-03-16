#!/usr/bin/env python3
"""
Heartbeat Watchdog - Ensures Saori is responding to heartbeats
Checks if last heartbeat was acknowledged within expected time window
Notifies via Telegram if heartbeat is stale
"""

import json
import os
import sys
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path

WORKSPACE = Path("/home/wkso/.openclaw/workspace")
STATE_FILE = WORKSPACE / "memory" / "heartbeat-state.json"
LOG_FILE = WORKSPACE / "logs" / "heartbeat_watchdog.log"
STALE_THRESHOLD_MINUTES = 90  # Alert if no heartbeat ack in 90 min

def log(msg):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{ts}] {msg}\n")
    print(msg)

def send_telegram_alert(message):
    """Send alert via Telegram bot if available"""
    # Check if we have telegram-send or similar
    telegram_script = WORKSPACE / "scripts" / "send_telegram.sh"
    if telegram_script.exists():
        try:
            subprocess.run([str(telegram_script), message], 
                          capture_output=True, timeout=30)
            return True
        except Exception as e:
            log(f"Telegram alert failed: {e}")
    return False

def main():
    log("=" * 50)
    
    # Load heartbeat state
    if not STATE_FILE.exists():
        log("No state file found - first run")
        return 0
    
    try:
        with open(STATE_FILE) as f:
            state = json.load(f)
    except Exception as e:
        log(f"Failed to load state: {e}")
        return 1
    
    # Check last completed time
    last_completed = state.get("lastCompleted", {})
    completed_at = last_completed.get("completedAt")
    
    if not completed_at:
        log("No completion timestamp in state")
        return 1
    
    # Parse timestamp
    try:
        last_time = datetime.fromisoformat(completed_at.replace("Z", "+00:00"))
    except Exception as e:
        log(f"Failed to parse timestamp {completed_at}: {e}")
        return 1
    
    now = datetime.now(timezone.utc)
    elapsed = now - last_time
    elapsed_minutes = elapsed.total_seconds() / 60
    
    log(f"Last heartbeat: {completed_at} ({elapsed_minutes:.1f} minutes ago)")
    
    # Check for stale heartbeat
    if elapsed_minutes > STALE_THRESHOLD_MINUTES:
        alert_msg = f"⚠️ ALERT: Heartbeat stale for {elapsed_minutes:.0f} minutes! Last task: {last_completed.get('direction')} - {last_completed.get('task')}"
        log(alert_msg)
        
        # Try Telegram notification
        telegram_sent = send_telegram_alert(alert_msg)
        log(f"Telegram alert sent: {telegram_sent}")
        
        # Also log to stderr for cron visibility
        print(alert_msg, file=sys.stderr)
        return 2  # Exit code 2 = stale heartbeat
    
    log(f"Heartbeat healthy ({elapsed_minutes:.0f} min < {STALE_THRESHOLD_MINUTES} threshold)")
    
    # Check if gateway is running
    try:
        result = subprocess.run(["pgrep", "-f", "openclaw-gateway"], 
                             capture_output=True, text=True)
        if result.returncode != 0:
            alert_msg = "⚠️ ALERT: Gateway process not running!"
            log(alert_msg)
            send_telegram_alert(alert_msg)
            return 3  # Exit code 3 = gateway down
        else:
            log(f"Gateway running (PID: {result.stdout.strip()})")
    except Exception as e:
        log(f"Failed to check gateway: {e}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
