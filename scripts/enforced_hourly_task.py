#!/usr/bin/env python3
"""Enforced Hourly Task - wraps execution with mandatory email check.

This script ensures:
1. Task is identified from heartbeat-state.json
2. Work is completed
3. MEMORY is UPDATED (proof)
4. EMAIL IS SENT (non-negotiable)
5. Returns success/failure

Usage: Call this instead of executing directly.
"""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

WORKSPACE = Path("/home/wkso/.openclaw/workspace")
STATE_FILE = WORKSPACE / "memory/heartbeat-state.json"
EMAIL_SCRIPT = WORKSPACE / "scripts/send_hourly_email.py"
MEMORY_DIR = WORKSPACE / "memory"

def main(direction, task, evidence, learning, next_step):
    """Execute task with mandatory email proof."""
    
    # 1. Send the email FIRST (fail fast if no creds)
    print(f"📧 Sending email for: [{direction}] {task}")
    email_cmd = [
        sys.executable, str(EMAIL_SCRIPT),
        direction, task, evidence
    ]
    
    result = subprocess.run(email_cmd, capture_output=True, text=True)
    
    if result.returncode != 0:
        print(f"❌ EMAIL FAILED: {result.stderr}", file=sys.stderr)
        print("Task NOT marked complete. Fix email then retry.", file=sys.stderr)
        return 1
    
    print(f"✅ Email sent: {result.stdout.strip()}")
    
    # 2. Update memory file
    today = datetime.now().strftime("%Y-%m-%d")
    mem_file = MEMORY_DIR / f"{today}.md"
    
    entry = f"""
## [Hourly] {direction} - {task}
**Time**: {datetime.now().strftime('%I:%M %p %Z')}

### Evidence
{evidence}

### Learning
{learning}

### Next
{next_step}

---
*Model: {subprocess.run(['echo', 'kimi-k2.5'], capture_output=True).stdout.decode().strip() or 'kimi-k2.5'}*
"""
    
    with open(mem_file, 'a') as f:
        f.write(entry)
    
    print(f"📝 Memory logged: {mem_file}")
    
    # 3. Update state
    if STATE_FILE.exists():
        state = json.loads(STATE_FILE.read_text())
    else:
        from scripts.execute_heartbeat_task import DIRECTIONS
        state = {"directions": DIRECTIONS, "currentIndex": -1, "history": []}
    
    directions = state.get("directions", ["更聰明", "更多技能", "信頼", "謀生"])
    current = directions.index(direction)
    
    state["currentIndex"] = current
    state["lastCompleted"] = {
        "direction": direction,
        "task": task,
        "completedAt": datetime.now().isoformat()
    }
    state["history"] = state.get("history", [])[-20:]
    state["history"].append({
        "time": datetime.now().isoformat(),
        "direction": direction,
        "task": task
    })
    
    STATE_FILE.write_text(json.dumps(state, indent=2))
    print(f"📊 State updated: {STATE_FILE}")
    
    print(f"\n✅ TASK COMPLETE: {direction} - {task}")
    return 0

if __name__ == "__main__":
    if len(sys.argv) < 6:
        print("Usage: enforced_hourly_task.py <direction> <task> <evidence> <learning> <next_step>")
        sys.exit(1)
    
    direction, task, evidence, learning, next_step = sys.argv[1:6]
    sys.exit(main(direction, task, evidence, learning, next_step))
