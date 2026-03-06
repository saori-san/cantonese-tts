"""Configuration for AI Digest.
Centralizes all settings, API keys, and constants.
"""
import os
from pathlib import Path

# Load .env file manually (no external dependency)
# This ensures env vars are set even when run from cron
SCRIPT_DIR = Path(__file__).parent
WORKSPACE_DIR = SCRIPT_DIR.parent
ENV_PATH = WORKSPACE_DIR / ".env"

if ENV_PATH.exists():
    with open(ENV_PATH) as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                # Use value from .env, only keep env if not set in file
                os.environ[key] = value

# Base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
DIGESTS_DIR = DATA_DIR / "digests"

# Create directories
DATA_DIR.mkdir(exist_ok=True)
DIGESTS_DIR.mkdir(exist_ok=True)

# API Keys
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

# HN API
HN_TOP_STORIES_URL = "https://hacker-news.firebaseio.com/v0/topstories.json"
HN_ITEM_URL = "https://hacker-news.firebaseio.com/v0/item/{}.json"

# Digest Settings
DEFAULT_STORY_LIMIT = 10
DEFAULT_SUMMARY_MAX_TOKENS = 300
SUMMARY_TEMPERATURE = 0.7

# Email Settings (Zoho) - check both ZOHO_PASSWORD and ZOHO_APP_PASSWORD
ZOHO_EMAIL = os.environ.get("ZOHO_EMAIL", "saori-san@zohomail.com")
ZOHO_PASSWORD = os.environ.get("ZOHO_PASSWORD") or os.environ.get("ZOHO_APP_PASSWORD", "")
ZOHO_SMTP_SERVER = os.environ.get("ZOHO_SMTP_SERVER", "smtp.zoho.com")
ZOHO_SMTP_PORT = int(os.environ.get("ZOHO_SMTP_PORT", "465"))
RECIPIENT_EMAIL = "armchannel12345@gmail.com"

# Feature Flags
ENABLE_GEMINI = bool(GEMINI_API_KEY)
VERBOSE_LOGGING = os.environ.get("VERBOSE", "false").lower() == "true"
