#!/usr/bin/env python3
"""
Shared models for CommunityPulse
Centralizes types to prevent duplication bugs
"""
from enum import Enum, auto
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional, Dict, List


class Tier(Enum):
    """Subscription tiers - single source of truth"""
    FREE = "free"
    PRO = "pro"
    BUSINESS = "business"
    ENTERPRISE = "enterprise"
    
    def __lt__(self, other):
        """Enable tier comparison: FREE < PRO < BUSINESS < ENTERPRISE"""
        order = [Tier.FREE, Tier.PRO, Tier.BUSINESS, Tier.ENTERPRISE]
        return order.index(self) < order.index(other)


@dataclass
class Subscription:
    """User subscription state"""
    user_id: str
    stripe_customer_id: Optional[str] = None
    stripe_subscription_id: Optional[str] = None
    tier: Tier = Tier.FREE
    status: str = "active"  # active, canceled, past_due
    current_period_end: datetime = field(default_factory=lambda: datetime.now() + timedelta(days=30))
    usage_this_month: Dict[str, int] = field(default_factory=lambda: {"messages": 0, "exports": 0})


@dataclass  
class MessageEvent:
    """Discord message for analytics"""
    message_id: str
    guild_id: str
    channel_id: str
    user_id: str
    content: str
    timestamp: datetime
    attachments: int = 0


@dataclass
class GuildStats:
    """Computed guild statistics"""
    guild_id: str
    total_messages: int
    unique_users: int
    top_users: List[tuple]  # [(user_id, count), ...]
    hourly_activity: List[tuple]  # [(hour, count), ...]
    period_hours: int


@dataclass
class CheckoutSession:
    """Stripe checkout session data"""
    id: str
    url: str
    tier: Tier
    amount: int
    billing_cycle: str
    success_url: str
    cancel_url: str


@dataclass
class RateLimitStatus:
    """Rate limit check result"""
    allowed: bool
    current_count: int
    retry_after_seconds: int


# Tier configuration - single source of truth
TIER_LIMITS = {
    Tier.FREE: {
        "max_guilds": 1,
        "max_messages": 10000,
        "retention_days": 7,
        "exports": ["json"],
        "price_monthly": 0,
        "price_yearly": 0,
    },
    Tier.PRO: {
        "max_guilds": 3,
        "max_messages": 100000,
        "retention_days": 30,
        "exports": ["json", "csv"],
        "price_monthly": 9,
        "price_yearly": 90,
    },
    Tier.BUSINESS: {
        "max_guilds": 10,
        "max_messages": 1000000,
        "retention_days": 90,
        "exports": ["json", "csv", "pdf"],
        "price_monthly": 29,
        "price_yearly": 290,
    },
    Tier.ENTERPRISE: {
        "max_guilds": None,  # Unlimited
        "max_messages": None,  # Unlimited
        "retention_days": None,  # Unlimited
        "exports": ["json", "csv", "pdf", "white_label"],
        "price_monthly": 99,
        "price_yearly": 990,
    }
}


# Stripe price IDs (test mode - replace with live when ready)
STRIPE_PRICES = {
    Tier.PRO: {
        "monthly": "price_1MOCKproMonthly",
        "yearly": "price_1MOCKproYearly",
    },
    Tier.BUSINESS: {
        "monthly": "price_1MOCKbizMonthly",
        "yearly": "price_1MOCKbizYearly",
    },
    Tier.ENTERPRISE: {
        "monthly": None,  # Contact sales
        "yearly": None,
    }
}


def get_tier_limits(tier: Tier) -> dict:
    """Get limits for a tier"""
    return TIER_LIMITS.get(tier, TIER_LIMITS[Tier.FREE])


def get_stripe_price(tier: Tier, cycle: str) -> Optional[str]:
    """Get Stripe price ID for tier and billing cycle"""
    prices = STRIPE_PRICES.get(tier, {})
    return prices.get(cycle)


def tier_from_string(s: str) -> Tier:
    """Convert string to Tier enum"""
    mapping = {
        "free": Tier.FREE,
        "pro": Tier.PRO,
        "business": Tier.BUSINESS,
        "enterprise": Tier.ENTERPRISE,
    }
    return mapping.get(s.lower(), Tier.FREE)


# Validate all tiers have configuration
assert all(t in TIER_LIMITS for t in Tier), "All tiers must have limits configured"
assert all(t in STRIPE_PRICES for t in [Tier.PRO, Tier.BUSINESS, Tier.ENTERPRISE]), "Paid tiers need Stripe prices"
