# Session Preflight Skill

## Purpose
Mandatory pre-flight checklist before every session response. Ensures continuity and prevents "amnesia."

## Usage

Run this FIRST before any substantive response:

```bash
python3 /home/wkso/.openclaw/workspace/skills/session-preflight/preflight.py
```

Or manually verify:
```bash
cat /home/wkso/.openclaw/workspace/.session-preflight | head -1
```

## What It Does

1. **Reads SOUL.md** - Loads identity, personality, emoji (⭐)
2. **Reads USER.md** - Loads user preferences (大佬, PT timezone)
3. **Reads memory/YYYY-MM-DD.md** - Loads today's context
4. **Writes that I've done so** - Timestamp to .session-preflight

## Enforcement

If .session-preflight doesn't exist or is >24h old:
- STOP and run preflight BEFORE responding
- This prevents "who am I?" errors
- This prevents timezone/communication errors

## Files

- `SKILL.md` - This file
- `preflight.py` - The preflight check script
- `enforce.py` - Can be wired into OpenClaw session init
