#!/usr/bin/env python3
"""Robust email sender with retry logic and validation."""
import smtplib
import ssl
import time
import sys
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import re

def validate_email(email):
    """Validate email format."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def send_with_retry(smtp_server, smtp_port, username, password, to_addr, 
                    subject, body, html_body=None, max_retries=3):
    """Send email with retry logic."""
    
    # Validation
    if not validate_email(to_addr):
        return False, f"Invalid recipient email: {to_addr}"
    if not validate_email(username):
        return False, f"Invalid sender email: {username}"
    if not subject or len(subject) > 998:
        return False, "Subject required, max 998 chars"
    
    # Build message
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = username
    msg["To"] = to_addr
    msg.attach(MIMEText(body, "plain"))
    if html_body:
        msg.attach(MIMEText(html_body, "html"))
    
    # Attempt with retry
    context = ssl.create_default_context()
    last_error = None
    
    for attempt in range(1, max_retries + 1):
        try:
            with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
                server.login(username, password)
                server.sendmail(username, to_addr, msg.as_string())
            return True, f"Sent on attempt {attempt}"
        except smtplib.SMTPException as e:
            last_error = str(e)
            if attempt < max_retries:
                time.sleep(2 ** attempt)  # Exponential backoff
            continue
        except Exception as e:
            last_error = str(e)
            break
    
    return False, f"Failed after {max_retries} attempts: {last_error}"

if __name__ == "__main__":
    if len(sys.argv) < 7:
        print("Usage: robust_send_email.py <server> <port> <user> <pass> <to> <subject> <body> [html_body]")
        sys.exit(1)
    
    success, msg = send_with_retry(
        sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4],
        sys.argv[5], sys.argv[6], sys.argv[7],
        sys.argv[8] if len(sys.argv) > 8 else None
    )
    
    print(msg)
    sys.exit(0 if success else 1)
