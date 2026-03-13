#!/usr/bin/env python3
"""Send hourly report via email. Loads credentials from openclaw.json env."""
import os
import sys
import json
import ssl
import smtplib
import time
from pathlib import Path
from datetime import datetime, timezone, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

WORKSPACE = Path(__file__).parent.parent
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds

def load_openclaw_env():
    """Load env vars from openclaw.json if not already set."""
    possible_paths = [
        Path.home() / ".openclaw" / "openclaw.json",
        Path.home() / ".config" / "openclaw" / "openclaw.json",
        Path("/etc/openclaw/openclaw.json"),
    ]
    for config_path in possible_paths:
        if config_path.exists():
            try:
                with open(config_path) as f:
                    config = json.load(f)
                if "env" in config:
                    for key, value in config["env"].items():
                        if key not in os.environ:
                            os.environ[key] = str(value)
                    return True
            except Exception as e:
                print(f"Warning: Failed to load {config_path}: {e}", file=sys.stderr)
    return False

def send_single_attempt(subject, body, config):
    """Send one email attempt. Returns (success, error_msg)."""
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = config["username"]
    msg["To"] = config["recipient"]
    msg.attach(MIMEText(body, "plain"))

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(config["smtp_server"], config["smtp_port"], context=context) as server:
            server.login(config["username"], config["password"])
            server.sendmail(config["username"], config["recipient"], msg.as_string())
        return True, None
    except smtplib.SMTPAuthenticationError as e:
        return False, f"Auth failed: {e}"
    except smtplib.SMTPException as e:
        return False, f"SMTP error: {e}"
    except Exception as e:
        return False, f"{type(e).__name__}: {e}"

def get_pt_offset():
    """Calculate PT offset (-7 for PDT, -8 for PST) based on DST rules."""
    now = datetime.now()
    year = now.year
    # DST starts: second Sunday in March
    dst_start = datetime(year, 3, 8) + timedelta(days=(6 - datetime(year, 3, 8).weekday()) % 7)
    # DST ends: first Sunday in November
    dst_end = datetime(year, 11, 1) + timedelta(days=(6 - datetime(year, 11, 1).weekday()) % 7)
    return -7 if dst_start <= now < dst_end else -8

def send_with_retry(direction, task, summary):
    """Send email with automatic retry on failure."""
    load_openclaw_env()

    # Get config
    smtp_server = os.environ.get("ZOHO_SMTP_SERVER", "smtp.zoho.com")
    smtp_port = int(os.environ.get("ZOHO_SMTP_PORT", "465"))
    username = os.environ.get("ZOHO_EMAIL", "saori-san@zohomail.com")
    password = os.environ.get("ZOHO_APP_PASSWORD") or os.environ.get("ZOHO_PASSWORD", "")
    recipient = "armchannel12345@gmail.com"

    if not password:
        return False, "ZOHO_APP_PASSWORD not set (check openclaw.json env)"

    config = {
        "smtp_server": smtp_server,
        "smtp_port": smtp_port,
        "username": username,
        "password": password,
        "recipient": recipient,
    }

    # Auto-detect PT offset based on DST
    pt_offset = get_pt_offset()
    pt_tz = timezone(timedelta(hours=pt_offset))
    pt_time = datetime.now(pt_tz).strftime('%Y-%m-%d %H:%M:%S')

    subject = f"[Hourly] {direction} - {task}"
    body = f"""Hourly Task Report
====================
Direction: {direction}
Task: {task}
Time: {pt_time} PT
Summary: {summary}
---
紗織 ⭐"""

    # Try sending with retries
    last_error = None
    for attempt in range(1, MAX_RETRIES + 1):
        success, error = send_single_attempt(subject, body, config)
        if success:
            return True, f"✅ Email sent (attempt {attempt}): {subject}"
        last_error = error
        if attempt < MAX_RETRIES:
            print(f"⚠️ Attempt {attempt} failed: {error}. Retrying in {RETRY_DELAY}s...", file=sys.stderr)
            time.sleep(RETRY_DELAY)

    return False, f"❌ Failed after {MAX_RETRIES} attempts. Last error: {last_error}"

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: send_hourly_email.py <direction> <task> <summary>")
        print("Example: send_hourly_email.py '信頼' 'Fixed email config' 'SMTP now works'")
        sys.exit(1)

    direction = sys.argv[1]
    task = sys.argv[2]
    summary = sys.argv[3]

    success, msg = send_with_retry(direction, task, summary)
    print(msg)
    sys.exit(0 if success else 1)