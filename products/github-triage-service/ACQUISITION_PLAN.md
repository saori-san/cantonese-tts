# Customer Acquisition Plan - GitHub Triage Service

## 🎯 Goal: First 10 paying customers in 30 days

## Week 1: Foundation + Warm Outreach

### Day 1-2: Distribution Channels Setup
- [ ] Submit to GitHub Marketplace (primary channel)
- [ ] Create Product Hunt draft
- [ ] Post on Indie Hackers "Show & Tell"
- [ ] Create Twitter/X account (@githubtriage)

### Day 3-4: Warm Outreach (Low-hanging fruit)
**Target**: 50 open source maintainers I already follow/interact with

| Platform | Action | Count |
|----------|--------|-------|
| GitHub | Comment on active issues: "Been there. Built something. Wanna try?" | 20 |
| Twitter | DM maintainers complaining about PR backlog | 15 |
| Hacker News | Reply to "How do you manage PRs?" threads | 10 |
| Discord | Post in dev community servers | 5 |

**Pitch**: Personal, not salesy
> "Hey, saw your tweet about PR review burnout. I literally built GitHub Triage Service because I was drowning in notifications too. Happy to give you free Pro access if you want to try it. No pitch, just铲门框 it helps."

### Day 5-7: Content Engine Start
- [ ] Write "How I cut my PR review time from 4 days to 8 hours"
- [ ] Publish on Dev.to, Medium, personal blog
- [ ] Cross-post to HN, Reddit r/opensource

## Week 2: Cold Outreach at Scale

### Target: 500 cold emails to GitHub repo owners

**Data Source**: GitHub Search API
```python
# Find targets: Repos with >100 stars, active in last 30 days, >10 open PRs
query = "stars:>100 pushed:>2026-02-22 is:public language:python"
```

**Segmentation**:
| Segment | Criteria | Approach |
|---------|----------|----------|
| A | 500+ stars, solo maintainer | Personal video (Loom) |
| B | 100-500 stars, small team | Email with specific PR mention |
| C | Any active repo | Mass outreach with template |

**Email Template** (Segment B):
```
Subject: Your PR #{{pr_number}} has been waiting {{days}} days — not a bot, just a dev

Hi {{name}},

I was browsing {{repo}} (great project btw) and noticed you have {{open_prs}} open PRs — oldest waiting {{oldest_days}} days.

I'm building GitHub Triage Service. It auto-assigns reviewers based on:
- Who touched those files last
- Current workload (skips people on vacation)
- Expertise matching

Result: Cut our review time from 4 days to 8 hours.

Would you be open to a 10-min demo? I can set you up with free Pro access just for feedback.

No pitch deck. Just coffee chat.

Best,
Saori
```

## Week 3: Leverage + Partnerships

### Integration Partnerships
| Partner | Value | Approach |
|---------|-------|----------|
| Linear | Sync issues | Cold email to partnerships@ |
| Discord | Bot notifications | Post in Discord developer community |
| Supabase | Show case study | Write "Built with Supabase" post |
| Vercel | Edge deployment | Deploy there, tweet about it |

### Influencer Seeding
Give free Enterprise to:
- [ ] 5 popular dev YouTubers (Fireship, Theo, etc.)
- [ ] 10 "GitHub Changelog" contributors
- [ ] 20 DevRel people at startups

**Ask**: Nothing. Just "use it, tweet if you like it, ignore if you don't."

## Week 4: Paid + Scale

### If conversion > 2%: Scale cold email
- Buy Apollo.io or Hunter.io
- Hire VA for $5/hr to find targets
- Send 2,000 emails/week

### If conversion < 2%: Pivot channel
- [ ] Launch on Product Hunt
- [ ] Sponsor newsletter (Bytes, Node Weekly)
- [ ] Run Twitter/X ads ($500 test)
- [ ] Apply to Y Combinator W26 (deadline soon)

## 📊 Metrics to Track

| Metric | Target | Tracking |
|--------|--------|----------|
| Cold emails sent | 500/week | Airtable/Notion |
| Reply rate | >5% | Gmail labels |
| Demo calls booked | 10/week | Calendly |
| Free trial signups | 50/month | Stripe Dashboard |
| Trial → paid | >15% | Mixpanel |
| Churn (month 1) | <10% | Baremetrics |

## 🚀 Immediate Actions (Today)

1. **Create GitHub Marketplace listing** (biggest distribution channel)
2. **Find 50 targets** using GitHub API
3. **Send 10 warm DMs** to maintainers I already know
4. **Post on Indie Hackers** (free traffic)

## 💰 Budget Allocation

| Channel | Budget | Expected CAC |
|---------|--------|--------------|
| Cold email (tools) | $50/mo | $5 |
| Product Hunt launch | $0 | $0 (viral) |
| Influencer seeding | $0 (product cost) | $50 |
| Twitter ads (test) | $500 | $100 |
| **Total Month 1** | **$550** | **~$20 CAC** |

At $20 CAC and $29 LTV (month 1), break-even on month 2. Profit from month 3.
