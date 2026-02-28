#!/usr/bin/env python3
"""Test email credentials without actually sending/reading."""
import imaplib
import smtplib
import sys
import os

def test_imap(username, password):
    """Test IMAP connection."""
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(username, password)
        mail.logout()
        return True, "IMAP: OK"
    except imaplib.IMAP4.error as e:
        return False, f"IMAP Failed: {e}"

def test_smtp(username, password):
    """Test SMTP connection."""
    try:
        server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
        server.login(username, password)
        server.quit()
        return True, "SMTP: OK"
    except smtplib.SMTPAuthenticationError as e:
        return False, f"SMTP Failed: {e}"

if __name__ == "__main__":
    username = os.getenv("GMAIL_USERNAME", "realNotABotAssistant@gmail.com")
    password = os.getenv("GMAIL_APP_PASSWORD")
    
    if not password:
        print("ERROR: GMAIL_APP_PASSWORD not set")
        sys.exit(1)
    
    print(f"Testing credentials for: {username}")
    print("-" * 40)
    
    imap_ok, imap_msg = test_imap(username, password)
    print(imap_msg)
    
    smtp_ok, smtp_msg = test_smtp(username, password)
    print(smtp_msg)
    
    print("-" * 40)
    if imap_ok and smtp_ok:
        print("✅ All credentials valid")
        sys.exit(0)
    else:
        print("❌ Credentials invalid - need to regenerate Gmail App Password")
        print("\nTo fix:")
        print("1. Go to https://myaccount.google.com/security")
        print("2. Enable 2-Step Verification (if not already on)")
        print("3. Go to Security → App passwords")
        print("4. Generate new app password for 'Mail'")
        print("5. Update GMAIL_APP_PASSWORD in ~/.openclaw/openclaw.json")
        sys.exit(1)
