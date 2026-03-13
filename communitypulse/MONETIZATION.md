# CommunityPulse Monetization Strategy
## SaaS Pricing for Discord Analytics Bot

---

## 1. Value Metrics (What to Charge For)

| Metric | Free | Paid Trigger |
|--------|------|--------------|
| Messages tracked | 10k/month | Unlimited |
| Historical data | 7 days | Unlimited |
| Dashboard users | 1 | Unlimited |
| Export formats | JSON only | CSV, PDF, API |
| Guilds per account | 1 | Unlimited |
| API calls/min | 10 | 100+ |
| Custom reports | ❌ | ✅ |
| White-label | ❌ | ✅ |

---

## 2. Pricing Tiers

### Free - "Hobbyist"
- **Price**: $0
- **Target**: Small communities (<100 members)
- **Limits**:
  - 1 guild
  - 10k messages/month
  - 7-day data retention
  - Basic stats only
- **Goal**: Acquisition, viral growth

### Pro - "Creator"  
- **Price**: $9/month
- **Target**: Content creators, small communities
- **Features**:
  - 3 guilds
  - 100k messages/month
  - 30-day retention
  - CSV export
  - Email reports weekly
  - Priority support

### Business - "Community Manager"
- **Price**: $29/month
- **Target**: Moderate communities (1k-10k members)
- **Features**:
  - 10 guilds
  - 1M messages/month
  - 90-day retention
  - All exports (CSV, PDF, API)
  - Custom reports
  - Slack/Discord webhook alerts
  - 2 team members

### Enterprise - "Platform"
- **Price**: $99+/month (custom)
- **Target**: Large communities, brands
- **Features**:
  - Unlimited guilds
  - Unlimited messages
  - Unlimited retention
  - White-label dashboard
  - Custom domain
  - SAML SSO
  - Dedicated support
  - SLA guarantee

---

## 3. Revenue Projections

### Conservative (Month 6)
| Tier | Users | MRR |
|------|-------|-----|
| Pro | 50 | $450 |
| Business | 10 | $290 |
| Enterprise | 1 | $500 |
| **Total** | **61** | **$1,240** |

### Target (Month 12)
| Tier | Users | MRR |
|------|-------|-----|
| Pro | 200 | $1,800 |
| Business | 50 | $1,450 |
| Enterprise | 5 | $2,500 |
| **Total** | **255** | **$5,750** |

---

## 4. Implementation Plan

### Phase 1: Stripe Setup (Week 1)
- Stripe Checkout integration
- Webhook handlers for subscriptions
- Customer portal for self-service

### Phase 2: Feature Gates (Week 2)
- Middleware to check subscription tier
- Usage tracking (messages, exports)
- Graceful degradation for free users

### Phase 3: Upsell Flows (Week 3)
- In-bot upgrade prompts at limits
- Email drip campaigns
- Dashboard paywalls

### Phase 4: Enterprise (Month 3)
- Sales process
- Custom contracts
- White-label packaging

---

## 5. Technical Implementation

### Subscription Schema
```python
class Subscription:
    user_id: str
    stripe_customer_id: str
    stripe_subscription_id: str
    tier: "free" | "pro" | "business" | "enterprise"
    status: "active" | "canceled" | "past_due"
    current_period_end: datetime
    usage_this_month: dict  # { "messages": 5000, "exports": 2 }
```

### Feature Gate Decorator
```python
def requires_tier(min_tier: str):
    def decorator(func):
        async def wrapper(ctx, *args, **kwargs):
            user_tier = await get_user_tier(ctx.author.id)
            if not tier_sufficient(user_tier, min_tier):
                await ctx.send(f"Upgrade to {min_tier} for this feature!")
                return
            return await func(ctx, *args, **kwargs)
        return wrapper
    return decorator
```

---

## 6. Pricing Psychology

- **Anchor high**: Enterprise at $99 makes Pro at $9 look cheap
- **Free friction**: Don't expose all features, create desire
- **Usage-based fear**: Don't charge per message (anxiety), charge flat rate (predictable)
- **Annual discount**: 2 months free for yearly commitment

---

## 7. Competitive Analysis

| Competitor | Price | Weakness |
|------------|-------|----------|
| Discord's native | Free | Limited data |
| Statbot | ~$10/mo | No real-time |
| ServerStats | Free (ads) | No export |
| CommunityPulse opportunity | $9-29 | Real-time + export + simple |

---

## 8. First Dollar Strategy

**Week 1-2**: Build Stripe integration
**Week 3**: Launch paid tiers with 50% discount for beta users
**Week 4**: First paying customer goal

**Cold email targets**:
- Discord server owners (100+ members)
- Streamers
- Community managers on LinkedIn

---

*Document created: 2026-03-07*
*Purpose: 謀生 (Money-making) direction*
