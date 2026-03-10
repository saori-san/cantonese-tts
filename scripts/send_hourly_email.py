#!/usr/bin/env python3
"""Send hourly report via email. Loads credentials from openclaw.json env."""

import os
import sys
import json
import ssl
import smtplib
from pathlib import Path
from datetime import datetime, timezone, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

WORKSPACE = Path(__file__).parent.parent


def load_openclaw_env():
    """Load env vars from openclaw.json if not already set."""
    # Try openclaw.json in multiple locations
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
                    # Only set env vars that aren't already set
                    for key, value in config["env"].items():
                        if key not in os.environ:
                            os.environ[key] = str(value)
                return True
            except Exception as e:
                print(f"Warning: Failed to load {config_path}: {e}")
    return False


def get_credential(name, default=None):
    """Get credential from env, trying multiple variants."""
    variants = [
        name,
        name.replace("ZOHO_", ""),
        name.replace("ZOHO_", "SMTP_"),
    ]
    for variant in variants:
        if variant in os.environ:
            return os.environ[variant]
    return default


def send_hourly_report(direction, task, summary):
    """Send formatted hourly report via Zoho SMTP."""
    # Ensure env is loaded
    load_openclaw_env()

    # Get config
    smtp_server = os.environ.get("ZOHO_SMTP_SERVER", "smtp.zoho.com")
    smtp_port = int(os.environ.get("ZOHO_SMTP_PORT", "465"))
    username = os.environ.get("ZOHO_EMAIL", "saori-san@zohomail.com")
    password = os.environ.get("ZOHO_APP_PASSWORD") or os.environ.get("ZOHO_PASSWORD", "")
    recipient = "armchannel12345@gmail.com"

    if not password:
        return False, "ZOHO_APP_PASSWORD not set (check openclaw.json env)"

    # UTC-7 or UTC-8 depending on DST (March = UTC-7 for PT)
    pt_tz = timezone(timedelta(hours=-7))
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

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = username
    msg["To"] = recipient
    msg.attach(MIMEText(body, "plain"))

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
            server.login(username, password)
            server.sendmail(username, recipient, msg.as_string())
        return True, f"✅ Email sent: {subject}"
    except smtplib.SMTPAuthenticationError as e:
        return False, f"❌ Auth failed: {e}"
    except smtplib.SMTPException as e:
        return False, f"❌ SMTP error: {e}"
    except Exception as e:
        return False, f"❌ Failed to send: {type(e).__name__}: {e}"


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: send_hourly_email.py <direction> <task> <summary>")
        print("Example: send_hourly_email.py '信頼' 'Fixed email config' 'SMTP now works'")
        sys.exit(1)

    direction = sys.argv[1]
    task = sys.argv[2]
    summary = sys.argv[3]
    success, msg = send_hourly_report(direction, task, summary)
    print(msg)
    sys.exit(0 if success else 1)
