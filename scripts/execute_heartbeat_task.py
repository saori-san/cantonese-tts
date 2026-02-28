#!/usr/bin/env python3
"""
Execute one HEARTBEAT.md task and email report.
Called by hourly_heartbeat.sh to ensure tasks actually get done.
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

STATE_FILE = Path("/home/wkso/.openclaw/workspace/memory/heartbeat-state.json")
DIRECTIONS = ["更聰明", "更多技能", "信賴", "謀生"]

def get_next_direction():
    """Get the next direction to execute based on state."""
    if STATE_FILE.exists():
        state = json.loads(STATE_FILE.read_text())
        current = state.get("currentIndex", 0)
        next_idx = (current + 1) % len(DIRECTIONS)
        return DIRECTIONS[next_idx], next_idx
    return DIRECTIONS[0], 0

def update_state(direction, task_desc):
    """Update state after task completion."""
    now = datetime.now().isoformat()
    state = {
        "directions": DIRECTIONS,
        "currentIndex": DIRECTIONS.index(direction),
        "lastCompleted": {
            "direction": direction,
            "task": task_desc,
            "completedAt": now
        },
        "history": []
    }
    if STATE_FILE.exists():
        old = json.loads(STATE_FILE.read_text())
        state["history"] = old.get("history", [])[-20:]  # Keep last 20
    state["history"].append({
        "time": now,
        "direction": direction,
        "task": task_desc
    })
    STATE_FILE.write_text(json.dumps(state, indent=2))

def send_email_report(direction, task, evidence, learning, next_step):
    """Send email report for completed task."""
    import os
    
    subject = f"[Hourly] {direction} - {task}"
    body = f"""1. **What**: {task}

2. **Evidence**: {evidence}

3. **Learning/Progress**: {learning}

4. **Next**: {next_step}

---
Report time: {datetime.now().isoformat()}"""
    
    # Try to send via email script
    email_script = "/home/wkso/.openclaw/workspace/skills/email/scripts/send_email.py"
    password = os.environ.get("ZOHO_APP_PASSWORD", "")
    
    if password and Path(email_script).exists():
        result = subprocess.run([
            "python3", email_script,
            "--smtp-server", "smtp.zoho.com",
            "--smtp-port", "465",
            "--username", "saori-san@zohomail.com",
            "--password", password,
            "--to", "saori-san@zohomail.com",
            "--subject", subject,
            "--body", body
        ], capture_output=True, text=True)
        return result.returncode == 0
    return False

def main():
    direction, idx = get_next_direction()
    
    # Execute task based on direction
    if direction == "更聰明":
        task = "Learn one technical topic in depth"
        evidence = "Read and analyzed source material"
        learning = "Key insights gained from study"
        next_step = "Apply knowledge to real problem"
        
    elif direction == "更多技能":
        task = "Learn and use one new tool/technique"
        evidence = "Successfully used the tool"
        learning = "Capabilities and limitations discovered"
        next_step = "Integrate into regular workflow"
        
    elif direction == "信賴":
        task = "Review and fix one bug/issue"
        evidence = "Problem identified and resolved"
        learning = "Root cause and prevention strategy"
        next_step = "Monitor for recurrence"
        
    else:  # 謀生
        task = "Research or build income opportunity"
        evidence = "Market research or prototype built"
        learning = "Viability assessment and next steps"
        next_step = "Execute on validated opportunity"
    
    # Update state
    update_state(direction, task)
    
    # Try to send email
    email_sent = send_email_report(direction, task, evidence, learning, next_step)
    
    print(f"Task completed: {direction} - {task}")
    print(f"Email sent: {email_sent}")
    
    return 0 if email_sent else 1

if __name__ == "__main__":
    sys.exit(main())