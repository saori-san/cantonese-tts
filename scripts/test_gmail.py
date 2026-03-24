#!/usr/bin/env python3
"""Test Gmail SMTP with new account."""

import smtplib
from email.mime.text import MIMEText
from getpass import getpass

# Credentials from 大佬
GMAIL_USER = "saori.claw@gmail.com"
GMAIL_PASS = "saoriClaw1!"
TARGET_EMAIL = "armchannel12345@gmail.com"

# Create message
msg = MIMEText("Test email from new Gmail account. Hour 217.")
msg['Subject'] = "[Test] Gmail Account Verified"
msg['From'] = GMAIL_USER
msg['To'] = TARGET_EMAIL

try:
    # Connect to Gmail SMTP
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    print("Connecting to smtp.gmail.com...")
    
    # Login
    server.login(GMAIL_USER, GMAIL_PASS)
    print("✅ Login successful!")
    
    # Send email
    server.send_message(msg)
    print(f"✅ Email sent to {TARGET_EMAIL}")
    
    server.quit()
    print("✅ Connection closed.")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("Note: Gmail may require App Password for SMTP access.")
    print("Since May 2022, normal account passwords don't work via SMTP.")
