#!/usr/bin/env python3
"""Send email via SMTP (Gmail-compatible)."""
import argparse
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


def send_email(smtp_server, smtp_port, username, password, to_addr, subject, body, html_body=None):
    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = username
    msg["To"] = to_addr

    msg.attach(MIMEText(body, "plain"))
    if html_body:
        msg.attach(MIMEText(html_body, "html"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(smtp_server, smtp_port, context=context) as server:
        server.login(username, password)
        server.sendmail(username, to_addr, msg.as_string())
        print(f"Email sent to {to_addr}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Send email via SMTP")
    parser.add_argument("--smtp-server", default="smtp.gmail.com")
    parser.add_argument("--smtp-port", type=int, default=465)
    parser.add_argument("--username", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--to", required=True)
    parser.add_argument("--subject", required=True)
    parser.add_argument("--body", required=True)
    parser.add_argument("--html-body")
    args = parser.parse_args()

    send_email(
        args.smtp_server,
        args.smtp_port,
        args.username,
        args.password,
        args.to,
        args.subject,
        args.body,
        args.html_body,
    )
