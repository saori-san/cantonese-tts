# GitHub Triage Service
## Automated Issue & PR Management

**Professional GitHub repository maintenance - fully automated.**

---

## What This Service Does

Daily automated triage of GitHub issues and pull requests with professional reports delivered to your inbox.

### Issue Triage
- Categorizes issues by priority (P0-P3)
- Detects stale issues
- Identifies security-related items
- Flags missing labels

### PR Triage
- Tracks PR status (draft, review needed, approved)
- Detects stale pull requests
- Identifies merge conflicts
- Priority scoring

### Batch Reports
- Multi-repo summaries
- Sorted by popularity (stars)
- Quick action checklists

---

## Pricing

| Tier | Repositories | Includes | Monthly Price |
|------|--------------|----------|---------------|
| **Starter** | 1 repo | Daily triage + reports | $200/month |
| **Team** | Up to 3 repos | Daily triage + reports | $450/month |
| **Enterprise** | Up to 10 repos | Daily triage + reports | $1,200/month |

**Extra repos (Enterprise):** +$120/month each

---

## How It Works

1. **Onboarding** → We set up your repositories (`onboarding.py`)
2. **Automation** → Daily runs via cron (`triage_batch.py`)
3. **Reports** → Daily email summaries with action items
4. **Billing** → Monthly invoicing (`invoice_generator.py`)

---

## Components

| File | Purpose |
|------|---------|
| `onboarding.py` | Client setup and validation |
| `triage_batch.py` | Main triage engine (v1.2) |
| `invoice_generator.py` | Monthly billing |
| `reports/` | Output directory for reports |
| `invoices/` | Generated invoices |

---

## Example Output

### Issue Report
```
# Issue Triage Report: openclaw/openclaw

## Priority Summary
- P0 (Critical): 2 issues
- P1 (Important): 5 issues
- P2 (Normal): 12 issues
- P3 (Low): 3 issues

## Stale Issues (>30 days)
- #123: "Bug in config" (45 days)
- #124: "Feature request" (38 days)
```

### PR Report
```
# PR Triage Report: openclaw/openclaw

## By Status
- Draft: 3
- Needs Review: 5
- Approved: 2

## Stale PRs (>7 days)
- #45: "Add feature" (10 days, @username)
```

---

## Getting Started

```bash
# Step 1: Onboard a client
python3 services/onboarding.py client-name 'owner/repo1' 'owner/repo2'

# Step 2: Set up cron (auto-generated)
cat services/client-name_cron.txt

# Step 3: Run triage
python3 services/triage_batch.py owner/repo1 owner/repo2
```

---

## Requirements

- Python 3.10+
- GitHub CLI (`gh`) with authentication
- API access to target repositories

---

## Why This Matters

**Time Saved:** 2-3 hours/day of manual issue checking → 0 hours

**Never Miss:**
- Critical security issues
- User-reported urgent bugs
- Stale PRs blocking releases

**Always Know:**
- What's waiting for review
- Which issues need attention
- Repository health at a glance

---

## Contact

Questions? Email: saori-san@zohomail.com

---

*Professional service. Reliable automation. Peace of mind.*
