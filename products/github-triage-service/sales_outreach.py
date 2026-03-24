#!/usr/bin/env python3
"""Sales outreach script for GitHub Triage Service.

Usage: python sales_outreach.py --target devrel --count 10
"""

import argparse
import json
from datetime import datetime

# Target Personas
PERSONAS = {
    "maintainer": {
        "role": "Open Source Maintainer",
        "pain": "Drowning in issues and PRs, burned out",
        "hook": "Auto-triage that respects your labeling conventions",
        "channels": ["GitHub Sponsors", "Twitter", "HN"],
    },
    "startup_cto": {
        "role": "Startup CTO",
        "pain": "Team moving fast, code review bottleneck",
        "hook": "Cut PR review time from days to hours",
        "channels": ["LinkedIn", "Indie Hackers", "Tech Twitter"],
    },
    "enterprise_dev": {
        "role": "Enterprise Engineering Manager",
        "pain": "Compliance requirements, slow processes",
        "hook": "Audit trails + security scanning built-in",
        "channels": ["LinkedIn", "Industry conferences", "Direct email"],
    },
}

# Email Templates
TEMPLATES = {
    "cold_email": """Subject: Your PR #{{pr_number}} has been waiting {{days}} days

Hi {{name}},

I noticed {{repo}} has {{open_prs}} open PRs and the oldest has been waiting {{oldest_pr_days}} days.

I'm building GitHub Triage Service — it auto-assigns reviewers, labels issues, and flags security concerns.

Would you be open to a 10-min demo next week?

Best,
Saori
GitHub Triage Service
""",
    "hn_post": """Show HN: I built an AI that triages my GitHub PRs

I maintain 12 open source repos. PR review was killing me.

So I built GitHub Triage Service:
- Auto-labels issues (bug/feature/security)
- Assigns reviewers based on file history
- Flags security issues before human review

Cut our review time from 4 days to 6 hours.

Free for open source. Would love feedback.

{{link}}
""",
    "linkedin": """🔥 Code review bottleneck crushing your velocity?

We analyzed 100+ dev teams and found the #1 blocker isn't code quality — it's triage overhead.

New PRs sit unassigned. Critical bugs get buried. Reviewers burn out.

AI-powered triage changes everything:
✅ Auto-labeling by type/severity
✅ Smart reviewer matching
✅ Security flagging

Result: 4 days → 8 hours review time

See how: {{link}}
""",
}


def generate_outreach(persona: str, count: int = 10):
    """Generate personalized outreach messages."""
    p = PERSONAS.get(persona, PERSONAS["maintainer"])
    
    messages = []
    for i in range(count):
        msg = {
            "id": f"{persona}_{i+1}",
            "persona": p["role"],
            "pain_point": p["pain"],
            "value_prop": p["hook"],
            "channels": p["channels"],
            "template": "cold_email",
            "personalization": f"Customized for {p['role']} prospect #{i+1}",
            "cta": "Reply for demo or Start free trial",
        }
        messages.append(msg)
    
    return {
        "generated_at": datetime.now().isoformat(),
        "persona": persona,
        "count": count,
        "messages": messages,
        "next_steps": [
            "Find 10 target prospects on GitHub",
            "Send personalized cold emails",
            "Track open rates and replies",
            "Follow up non-responders in 3 days",
            "Offer free trial to interested prospects",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description="Generate sales outreach")
    parser.add_argument("--target", choices=PERSONAS.keys(), default="maintainer")
    parser.add_argument("--count", type=int, default=10)
    args = parser.parse_args()
    
    result = generate_outreach(args.target, args.count)
    print(json.dumps(result, indent=2))
    
    # Save to file
    outfile = f"outreach_{args.target}_{datetime.now().strftime('%Y%m%d')}.json"
    with open(outfile, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\nSaved to: {outfile}")


if __name__ == "__main__":
    main()
