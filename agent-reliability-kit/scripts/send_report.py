#!/usr/bin/env python3
"""Send hourly reports via SMTP (Zoho/Gmail compatible).

Loads credentials from environment or .env file.
"""

import os
import sys
import ssl
import smtplib
from datetime import datetime, timezone, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from pathlib import Path


def load_env_file():
    """Load .env file if present."""
    env_path = Path(__file__).parent.parent / "config" / ".env"
    if env_path.exists():
        with open(env_path) as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    if key not in os.environ:
                        os.environ[key] = value.strip('"').strip("'")


def get_pt_time():
    """Get current Pacific Time (accounting for DST)."""
    # Simplified: UTC-7 for PDT (Mar-Nov), UTC-8 for PST
    now = datetime.now(timezone.utc)
    # Rough DST detection: Mar 10 - Nov 3 (PDT = UTC-7)
    is_dst = now.month in range(3, 11)
    offset = -7 if is_dst else -8
    pt_tz = timezone(timedelta(hours=offset))
    return now.astimezone(pt_tz).strftime('%Y-%m-%d %H:%M:%S')


def send_report(direction, task, summary, recipient=None):
    """Send formatted hourly report via SMTP."""
    load_env_file()

    smtp_server = os.environ.get("SMTP_SERVER", "smtp.zoho.com")
    smtp_port = int(os.environ.get("SMTP_PORT", "465"))
    username = os.environ.get("SMTP_USER", os.environ.get("ZOHO_EMAIL"))
    password = os.environ.get("SMTP_PASS") or os.environ.get("ZOHO_APP_PASSWORD")
    recipient = recipient or os.environ.get("RECIPIENT_EMAIL")

    if not all([username, password, recipient]):
        missing = []
        if not username:
            missing.append("SMTP_USER")
        if not password:
            missing.append("SMTP_PASS")
        if not recipient:
            missing.append("RECIPIENT_EMAIL")
        return False, f"Missing config: {', '.join(missing)}"

    pt_time = get_pt_time()

    subject = f"[Hourly] {direction} - {task}"
    body = f"""Hourly Task Report
====================
Direction: {direction}
Task: {task}
Time: {pt_time} PT
Summary: {summary}

---
🤖 Agent Reliability Kit"""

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
        return True, f"✅ Sent: {subject}"
    except smtplib.SMTPAuthenticationError as e:
        return False, f"❌ Auth failed: {e}"
    except Exception as e:
        return False, f"❌ Failed: {type(e).__name__}: {e}"


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: send_report.py <direction> <task> <summary> [recipient]")
        sys.exit(1)

    direction = sys.argv[1]
    task = sys.argv[2]
    summary = sys.argv[3]
    recipient = sys.argv[4] if len(sys.argv) > 4 else None

    success, msg = send_report(direction, task, summary, recipient)
    print(msg)
    sys.exit(0 if success else 1)
