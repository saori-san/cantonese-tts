#!/usr/bin/env python3
"""Read emails via IMAP (Gmail-compatible)."""
import argparse
import imaplib
import email
from email.header import decode_header
import json


def decode_str(s):
    if isinstance(s, bytes):
        return s.decode("utf-8", errors="ignore")
    return s


def get_email_content(msg):
    """Extract text content from email message."""
    body = ""
    if msg.is_multipart():
        for part in msg.walk():
            content_type = part.get_content_type()
            content_disposition = str(part.get("Content-Disposition", ""))
            if content_type == "text/plain" and "attachment" not in content_disposition:
                try:
                    body = part.get_payload(decode=True).decode("utf-8", errors="ignore")
                    break
                except:
                    pass
    else:
        try:
            body = msg.get_payload(decode=True).decode("utf-8", errors="ignore")
        except:
            pass
    return body


def read_emails(imap_server, username, password, folder="inbox", limit=10, unread_only=False):
    mail = imaplib.IMAP4_SSL(imap_server)
    mail.login(username, password)
    mail.select(folder)

    search_criteria = "UNSEEN" if unread_only else "ALL"
    _, data = mail.search(None, search_criteria)
    email_ids = data[0].split()

    # Get most recent emails
    email_ids = email_ids[-limit:] if len(email_ids) > limit else email_ids
    email_ids.reverse()  # Newest first

    emails = []
    for eid in email_ids:
        _, msg_data = mail.fetch(eid, "(RFC822)")
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                subject = decode_str(decode_header(msg["Subject"])[0][0]) if msg["Subject"] else "(No Subject)"
                from_addr = decode_str(decode_header(msg["From"])[0][0]) if msg["From"] else "(Unknown)"
                date = msg.get("Date", "")
                body = get_email_content(msg)

                emails.append({
                    "id": eid.decode(),
                    "subject": subject,
                    "from": from_addr,
                    "date": date,
                    "body": body[:2000]  # Limit body length
                })

    mail.logout()
    return emails


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Read emails via IMAP")
    parser.add_argument("--imap-server", default="imap.gmail.com")
    parser.add_argument("--username", required=True)
    parser.add_argument("--password", required=True)
    parser.add_argument("--folder", default="inbox")
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--unread-only", action="store_true")
    args = parser.parse_args()

    emails = read_emails(
        args.imap_server,
        args.username,
        args.password,
        args.folder,
        args.limit,
        args.unread_only,
    )
    print(json.dumps(emails, indent=2))
