---
name: time
description: Get current time in various timezones, especially Pacific Time (PT) for user communication.
---

# Time Skill

Get current time in different timezones.

## Scripts

### Get Time
```bash
python scripts/get_time.py
```

Options:
- `--timezone`: Timezone name (default: America/Los_Angeles for PT)
- `--format`: Time format string (default: %I:%M %p for 12-hour format)
- `--json`: Output as JSON

### Examples

**Get Pacific Time (PT):**
```bash
python scripts/get_time.py
# Output: 04:44 PM (America/Los_Angeles) UTC-0800
```

**Get UTC time:**
```bash
python scripts/get_time.py --timezone "UTC"
```

**Get time in JSON format:**
```bash
python scripts/get_time.py --json
```

## Common Timezones

- `America/Los_Angeles` - Pacific Time (PT) - user is near San Francisco
- `UTC` - Coordinated Universal Time
- `America/New_York` - Eastern Time (ET)
- `Europe/London` - Greenwich Mean Time (GMT)

## User Preference

The user (大佬) is near San Francisco and uses **Pacific Time (PT)**.
Always use `--timezone "America/Los_Angeles"` when communicating time.
