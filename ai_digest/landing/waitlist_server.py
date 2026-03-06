#!/usr/bin/env python3
"""Simple waitlist server for AI Digest.
Stores signups in SQLite, sends confirmation email.
"""
import os
import sys
import sqlite3
import re
import smtplib
import ssl
from datetime import datetime
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load .env
WORKSPACE = Path(__file__).parent.parent
ENV_PATH = WORKSPACE / ".env"

if ENV_PATH.exists():
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                os.environ[key] = value

# Database setup
DB_PATH = WORKSPACE / "data" / "waitlist.db"
os.makedirs(DB_PATH.parent, exist_ok=True)

def init_db():
    """Create waitlist table if not exists."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS signups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                signup_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                confirmed BOOLEAN DEFAULT 0,
                source TEXT DEFAULT 'landing_page'
            )
        """)
        conn.commit()

def is_valid_email(email):
    """Basic email validation."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def add_to_waitlist(email, source='landing_page'):
    """Add email to waitlist."""
    if not is_valid_email(email):
        return False, "Invalid email format"
    
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute(
                "INSERT INTO signups (email, source) VALUES (?, ?)",
                (email, source)
            )
            conn.commit()
        return True, "Added to waitlist"
    except sqlite3.IntegrityError:
        return False, "Email already on waitlist"

def send_confirmation_email(email):
    """Send confirmation email to new signup."""
    smtp_server = os.environ.get("ZOHO_SMTP_SERVER", "smtp.zoho.com")
    smtp_port = int(os.environ.get("ZOHO_SMTP_PORT", "465"))
    username = os.environ.get("ZOHO_EMAIL", "saori-san@zohomail.com")
    password = os.environ.get("ZOHO_PASSWORD") or os.environ.get("ZOHO_APP_PASSWORD", "")
    
    if not password:
        return False, "Email password not configured"
    
    subject = "🎉 You're on the AI Digest waitlist!"
    
    body = f"""Hi there!

Welcome to the AI Digest waitlist! ⭐

You're now in line to be among the first to get:
• Daily AI-curated tech news from HackerNews
• Smart summaries that save you 30+ minutes
• The $9/month Pro tier ( launching soon!)

I'll email you when we launch. 

In the meantime, feel free to reply if you have any questions!

— Saori ⭐
AI Digest
"""
    
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = username
        msg["To"] = email
        msg.attach(MIMEText(body, "plain"))
        
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
            server.login(username, password)
            server.sendmail(username, email, msg.as_string())
        return True, "Confirmation sent"
    except Exception as e:
        return False, f"Failed to send: {e}"

def get_waitlist_count():
    """Get total signups."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("SELECT COUNT(*) FROM signups")
        return cursor.fetchone()[0]

def list_signups(limit=10):
    """List recent signups."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "SELECT email, signup_time, source FROM signups ORDER BY signup_time DESC LIMIT ?",
            (limit,)
        )
        return cursor.fetchall()

def signup_with_confirmation(email, source='landing_page'):
    """Full signup flow: add to DB + send email."""
    # Add to database
    success, msg = add_to_waitlist(email, source)
    if not success:
        return False, msg
    
    # Send confirmation
    sent, email_msg = send_confirmation_email(email)
    if sent:
        return True, f"Welcome to the waitlist! Check your email."
    else:
        return True, f"Added to waitlist, but confirmation failed: {email_msg}"

if __name__ == "__main__":
    init_db()
    
    if len(sys.argv) < 2:
        print("Usage:")
        print(f"  {sys.argv[0]} signup <email>     - Add to waitlist")
        print(f"  {sys.argv[0]} count              - Show total signups")
        print(f"  {sys.argv[0]} list               - List recent signups")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "signup" and len(sys.argv) >= 3:
        email = sys.argv[2]
        success, msg = signup_with_confirmation(email)
        print(f"{'✅' if success else '❌'} {msg}")
        
    elif command == "count":
        count = get_waitlist_count()
        print(f"Total waitlist signups: {count}")
        
    elif command == "list":
        signups = list_signups()
        print(f"Recent signups ({len(signups)} shown):")
        for email, time, source in signups:
            print(f"  {time} | {email} | {source}")
    
    else:
        print(f"Unknown command: {command}")