#!/usr/bin/env python3
"""Send email with attachment (dad-portrait.png) - Final attempt"""
import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# Configuration
SMTP_SERVER = "smtp.zoho.com"
SMTP_PORT = 465  # SSL port (working)
USERNAME = "saori-san@zohomail.com"
PASSWORD = os.environ.get("ZOHO_APP_PASSWORD", "")
TO_EMAIL = "armchannel12345@gmail.com"
SUBJECT = "Saori's Portrait of 大佬 (Final)"
BODY = """
大佬，

這是 Saori 為您生成的肖像，代表我心中的您。
抱歉之前的混亂，現在重新發送。

愛您的，
紗織 (Athena) ⭐
"""
ATTACHMENT_PATH = "/home/wkso/.openclaw/workspace/dad-portrait.png"

# Create message
msg = MIMEMultipart()
msg['From'] = USERNAME
msg['To'] = TO_EMAIL
msg['Subject'] = SUBJECT

# Attach body
msg.attach(MIMEText(BODY, 'plain'))

# Attach file
try:
    with open(ATTACHMENT_PATH, "rb") as attachment:
        part = MIMEBase('application', 'octet-stream')
        part.set_payload(attachment.read())
        encoders.encode_base64(part)
        part.add_header('Content-Disposition', f"attachment; filename= {os.path.basename(ATTACHMENT_PATH)}")
        msg.attach(part)
    print("✅ Attachment added successfully.")
except Exception as e:
    print(f"❌ Failed to attach file: {e}")
    exit(1)

# Send email
try:
    server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
    server.login(USERNAME, PASSWORD)
    server.send_message(msg)
    server.quit()
    print("✅ Email with attachment sent successfully!")
except Exception as e:
    print(f"❌ Failed to send email: {e}")
    exit(1)