#!/usr/bin/env python3
"""
Heartbeat check: If no message has been sent in X hours, send a simple "Hi" message.
This ensures the user knows the system is still running.
"""
import os
import json
import time
from datetime import datetime

HEARTBEAT_STATE_FILE = "/home/wkso/.openclaw/workspace/memory/heartbeat-state.json"
LAST_MESSAGE_FILE = "/home/wkso/.openclaw/workspace/memory/last-message-timestamp.txt"
MAX_HOURS_SILENCE = 2  # Send heartbeat if silent for more than 2 hours

def get_last_message_time():
    """Get the timestamp of the last message sent"""
    if os.path.exists(LAST_MESSAGE_FILE):
        with open(LAST_MESSAGE_FILE, "r") as f:
            return float(f.read().strip())
    return 0

def update_last_message_time():
    """Update the timestamp of the last message sent"""
    with open(LAST_MESSAGE_FILE, "w") as f:
        f.write(str(time.time()))

def should_send_heartbeat():
    """Check if we should send a heartbeat message"""
    last_time = get_last_message_time()
    if last_time == 0:
        return True  # No previous message, send heartbeat
    
    current_time = time.time()
    hours_since_last = (current_time - last_time) / 3600
    
    return hours_since_last > MAX_HOURS_SILENCE

def send_heartbeat():
    """Send a simple heartbeat message"""
    # Use the email script to send a heartbeat
    import subprocess
    
    subject = "Heartbeat: System OK"
    body = "大佬，我還在。系統正常運行。"
    
    cmd = [
        "python3", "/home/wkso/.openclaw/workspace/skills/email/scripts/send_email.py",
        "--smtp-server", "smtp.zoho.com",
        "--smtp-port", "465",
        "--username", "saori-san@zohomail.com",
        "--password", os.environ.get("ZOHO_APP_PASSWORD", ""),
        "--to", "armchannel12345@gmail.com",
        "--subject", subject,
        "--body", body,
        "--telegram-fallback"
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print("✅ Heartbeat sent successfully.")
            update_last_message_time()
        else:
            print(f"❌ Failed to send heartbeat: {result.stderr}")
    except Exception as e:
        print(f"❌ Error sending heartbeat: {e}")

def main():
    print(f"🔍 Checking heartbeat (max silence: {MAX_HOURS_SILENCE} hours)...")
    
    if should_send_heartbeat():
        print("⚠️ Silence detected. Sending heartbeat.")
        send_heartbeat()
    else:
        last_time = get_last_message_time()
        hours_since_last = (time.time() - last_time) / 3600
        print(f"✅ Recent activity detected ({hours_since_last:.1f} hours ago). No heartbeat needed.")

if __name__ == "__main__":
    main()
