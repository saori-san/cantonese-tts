<div align="center">

# 🤖 AI Agent Reliability Kit

[![Tests](https://github.com/yourusername/agent-reliability-kit/actions/workflows/test.yml/badge.svg)](https://github.com/yourusername/agent-reliability-kit/actions)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**Never lose a task. Never miss a heartbeat. Never guess what your AI did.**

</div>

**Never lose a task. Never miss a heartbeat. Never guess what your AI did.**

A production-ready framework for running autonomous AI agents with bulletproof reliability, comprehensive logging, and smart alerting.

---

## What This Solves

Running AI agents (like Claude Code, OpenClaw, or custom agents) is chaotic:
- Tasks get lost between sessions
- No visibility into what actually ran
- No alerts when things break
- No audit trail for debugging
- State gets corrupted

**This kit gives you:**
- ✅ Automatic task rotation (4-direction growth system)
- ✅ Persistent state across crashes/restarts
- ✅ SMTP/Zoho email reports
- ✅ Git-automatic commits
- ✅ Structured memory logging
- ✅ JSON-based state management

---

## Quick Start

```bash
# Install
git clone https://github.com/youruser/agent-reliability-kit.git
cd agent-reliability-kit
pip install -r requirements.txt

# Configure
cp config/example.env config/.env
# Edit config/.env with your SMTP credentials

# Run first task
python scripts/hourly_task.py --direction smarter --task "Learn MCP"
```

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    HEARTBEAT TRIGGER                        │
│                    (cron / manual / webhook)                  │
└─────────────────────────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│              TASK ORCHESTRATOR (hourly_task.py)             │
│  1. Read state from memory/heartbeat-state.json             │
│  2. Select next direction in rotation                       │
│  3. Execute task (subprocess / API call / script)           │
│  4. Record evidence to memory/YYYY-MM-DD.md                  │
│  5. Send email report via SMTP                               │
│  6. Commit changes to git                                     │
│  7. Update state file                                         │
└─────────────────────────────────────────────────────────────┘
```

---

## The 4 Directions System

Inspired by ancient wisdom, tasks rotate through 4 growth dimensions:

| Direction | Meaning | Example Tasks |
|-----------|---------|---------------|
| 更聰明 | Smarter | Research, deep dives, blog summaries |
| 更多技能 | More Skills | Learn new tools, try APIs, build POCs |
| 信頼 | Reliable | Bug fixes, refactors, tests, audits |
| 謀生 | Money-Making | Build products, sales copy, marketing |

**Why this works:** Prevents the "just learn forever" trap. Forces balance between learning, building, fixing, and monetizing.

---

## What's Included

### Core Scripts
- `hourly_task.py` - Main task executor
- `send_report.py` - SMTP email sender (Zoho/Gmail compatible)
- `state_manager.py` - JSON state persistence
- `git_auto_commit.py` - Automatic git commits

### Configuration
- `config/.env` - SMTP, git user, task list
- `config/directions.json` - Customize the 4 directions
- `config/task_templates/` - Pre-built task prompts

### Support Files
- `memory/` - Daily markdown logs (auto-created)
- `scripts/` - Pluggable task scripts
- `logs/` - Execution logs with rotation

---

## Production Features

### Email Reports (SMTP/Zoho)
```python
# Reports sent automatically after each task
Subject: [Hourly] 更聰明 - Learned MCP
Body:
  - What: Researched Model Context Protocol
  - Evidence: memory/2026-03-10.md (6KB)
  - Learning: Protocol enables hot-swappable AI tools
```

### Git Integration
- Auto-commits after each task: `git commit -m "hourly: 更聰明 - Learned MCP"`
- Pushes to remote (optional)
- Handles dirty working tree warnings

### State Persistence
```json
{
  "directions": ["更聰明", "更多技能", "信頼", "謀生"],
  "currentIndex": 1,
  "lastCompleted": {
    "direction": "更聰明",
    "task": "Learned MCP",
    "completedAt": "2026-03-10T05:56:00Z"
  },
  "history": [...]
}
```

### Cron Setup
```bash
# Run every hour
0 * * * * cd /path/to/agent && python scripts/hourly_task.py
```

---

## Pricing

| Tier | Price | Includes |
|------|-------|----------|
| **Solo** | $29 | Core kit + email setup guide |
| **Team** | $79 | + Slack/Discord integrations + support |
| **Enterprise** | $299 | + Custom directions + consulting call |

---

## License

MIT - Use for personal or commercial projects.

**Built with love for autonomous agents everywhere** 🤖⭐
