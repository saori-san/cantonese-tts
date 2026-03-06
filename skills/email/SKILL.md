---
name: email
description: Send and receive emails via IMAP/SMTP. Use when the user asks to check email, send email, read messages, or manage an email account. Supports Gmail and other standard email providers.
---

# Email Skill

Send and read emails using IMAP/SMTP protocols.

## Scripts

### Send Email
```bash
python scripts/send_email.py \
  --username EMAIL \
  --password PASS \
  --to RECIPIENT \
  --subject "Subject" \
  --body "Message body"
```

Optional: `--html-body "<html>..."` for HTML emails

### Read Emails
```bash
python scripts/read_emails.py \
  --username EMAIL \
  --password PASS \
  --limit 10 \
  --unread-only
```

Returns JSON array with `id`, `subject`, `from`, `date`, `body`.

## Gmail Setup

For Gmail accounts, you need an **App Password** (not your regular password):
1. Go to Google Account → Security → 2-Step Verification (enable if needed)
2. Go to Security → App passwords
3. Generate app password for "Mail"
4. Use that 16-character password with this skill

## Default Credentials (Stored in memory/email-account.md)

- **Sending:** saori-san@zohomail.com (Zoho Mail) — ACTIVE ✅
- **Receiving:** armchannel12345@gmail.com (user's Gmail)
- Password: [stored in openclaw.json env]

## Important: Gmail is NOT for Bots

**Lesson learned:** Google bans accounts used for automation. Use Zoho Mail instead.
