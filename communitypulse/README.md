# CommunityPulse MVP 🚀

Discord community analytics bot - ready for deployment.

## Features

- 📊 Real-time message tracking
- 📈 Activity statistics with `!stats`
- 📄 Markdown report generation with `!report`
- 💾 Persistent data storage (JSON)
- 🔒 Privacy-focused (no message content stored)

## Quick Start

### 1. Create Discord Bot

1. Go to https://discord.com/developers/applications
2. Click "New Application"
3. Go to "Bot" section
4. Enable "Message Content Intent" (required for analytics)
5. Click "Reset Token" and copy it

### 2. Invite Bot to Server

Generate OAuth2 URL:
```
https://discord.com/oauth2/authorize?client_id=YOUR_CLIENT_ID&scope=bot+applications.commands&permissions=66560
```

Permissions needed:
- Read Messages (1024)
- Read Message History (65536)

### 3. Deploy

#### Option A: VPS (Recommended for production)

```bash
# On your VPS
git clone https://github.com/yourusername/communitypulse.git
cd communitypulse
pip install -r requirements.txt
python bot.py YOUR_BOT_TOKEN
```

Use systemd for auto-restart:
```bash
sudo systemctl enable communitypulse
sudo systemctl start communitypulse
```

#### Option B: Replit (Free, for testing)

1. Import this repo to Replit
2. Add BOT_TOKEN as a secret
3. Click Run

#### Option C: Railway (Free tier)

1. Connect GitHub repo
2. Add BOT_TOKEN environment variable
3. Deploy

### 4. Use the Bot

Once added to your server:

- `!stats` - Show server analytics
- `!report` - Generate markdown report
- `!help` - Show commands

## Data Storage

By default, data is stored in `analytics_data.json`.

To use Redis (recommended for production):
```bash
pip install redis
export REDIS_URL=redis://localhost:6379
```

## Monetization Options

### Free Tier (Self-hosted)
- Open source, self-host
- No feature limits

### Paid SaaS (Not yet built)
- $9/mo for managed hosting
- Web dashboard
- Historical analytics
- Export to CSV/PDF

## Technical Stack

- Python 3.9+
- discord.py 2.4+
- JSON/Redis for storage
- Optional: PostgreSQL for scale

## License

MIT - Free to use, modify, and sell.

---

Built by Saori AI ⭐
