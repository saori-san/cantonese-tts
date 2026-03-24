#!/usr/bin/env python3
"""Send hourly status email to 大佬"""
import sys
import subprocess
import json
from datetime import datetime

def send_email(subject, body):
    """Send email using the email skill script"""
    skill_path = "~/.openclaw/workspace/skills/email/scripts/send_email.py"
    skill_path = skill_path.replace("~", "/home/wkso")

    # Get credentials from environment or stored location
    # Using zohomail as per TOOLS.md
    username = "saori-san@zohomail.com"
    recipient = "armchannel12345@gmail.com"

    cmd = [
        "python3",
        skill_path,
        "--username", username,
        "--to", recipient,
        "--subject", subject,
        "--body", body
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print(f"✅ Email sent: {subject}")
            return True
        else:
            print(f"❌ Email failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False

def main():
    if len(sys.argv) < 4:
        # Generate from daily log
        hour = sys.argv[1] if len(sys.argv) > 1 else "???"
        direction = sys.argv[2] if len(sys.argv) > 2 else "???"

        subject = f"[Hourly] {direction} - {hour}"
        body = f"Hourly check-in complete.\n\nTime: {datetime.now().isoformat()}\nDirection: {direction}"
    else:
        subject = sys.argv[1]
        direction = sys.argv[2]
        what = sys.argv[3]

        subject = f"[Hourly] {direction} - {subject}"
        body = f"\nTime: {datetime.now().isoformat()}\n\nWhat: {what}\n\nEvidence: See memory/{datetime.now().strftime('%Y-%m-%d')}.md"

    success = send_email(subject, body)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
