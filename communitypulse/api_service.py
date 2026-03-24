#!/usr/bin/env python3
"""
CommunityPulse Analytics API - Production Ready
FastAPI + SQLite for persistence
Hour 207 - SQLite actually implemented
"""

from fastapi import FastAPI, HTTPException, Depends, Security, Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime, timedelta, timezone
from collections import defaultdict
import sqlite3
from contextlib import contextmanager
from pathlib import Path
import os
import threading

app = FastAPI(
    title="CommunityPulse Analytics API",
    description="Discord server analytics as a service",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()

API_KEYS = {
    "free_tier_key": {"tier": "free", "rate_limit": 100, "window": 3600},
    "pro_tier_key": {"tier": "pro", "rate_limit": 10000, "window": 3600},
    "enterprise_key": {"tier": "enterprise", "rate_limit": 999999, "window": 3600},
}

DB_PATH = Path("analytics.db")
request_history = defaultdict(list)
_rate_limit_lock = threading.Lock()


@contextmanager
def get_db():
    """Get SQLite connection with proper setup."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """Initialize SQLite database with tables."""
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                guild_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (guild_id, user_id)
            )
        ''')
        conn.execute('''
            CREATE TABLE IF NOT EXISTS hourly_activity (
                guild_id TEXT NOT NULL,
                hour TEXT NOT NULL,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (guild_id, hour)
            )
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_messages_guild ON messages(guild_id)
        ''')
        conn.execute('''
            CREATE INDEX IF NOT EXISTS idx_hourly_guild ON hourly_activity(guild_id)
        ''')


class GuildStats(BaseModel):
    guild_id: str
    total_messages: int
    unique_users: int
    top_users: List[Dict[str, int]]
    hourly_distribution: Dict[str, int]
    last_updated: datetime


class UserActivity(BaseModel):
    user_id: str
    guild_id: str
    message_count: int
    rank: int


class HealthResponse(BaseModel):
    status: str
    version: str
    uptime: str


def cleanup_old_requests(key: str, window: int):
    """Remove expired requests and empty keys."""
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=window)
    request_history[key] = [ts for ts in request_history[key] if ts > cutoff]
    if not request_history[key]:
        del request_history[key]


def check_rate_limit(api_key: str, tier_config: dict) -> tuple[bool, int]:
    """Thread-safe sliding window rate limiter."""
    key = api_key
    window = tier_config["window"]
    limit = tier_config["rate_limit"]
    
    with _rate_limit_lock:
        cleanup_old_requests(key, window)
        current_count = len(request_history[key])
        
        if current_count >= limit:
            return False, 0
        
        request_history[key].append(datetime.now(timezone.utc))
        return True, limit - current_count - 1


def get_guild_messages(guild_id: str) -> Dict[str, int]:
    """Get message counts for a guild from SQLite."""
    with get_db() as conn:
        rows = conn.execute(
            'SELECT user_id, count FROM messages WHERE guild_id = ?',
            (guild_id,)
        ).fetchall()
        return {row['user_id']: row['count'] for row in rows}


def get_guild_hourly(guild_id: str) -> Dict[str, int]:
    """Get hourly activity for a guild from SQLite."""
    with get_db() as conn:
        rows = conn.execute(
            'SELECT hour, count FROM hourly_activity WHERE guild_id = ?',
            (guild_id,)
        ).fetchall()
        return {row['hour']: row['count'] for row in rows}


def increment_message(guild_id: str, user_id: str):
    """Upsert message count in SQLite."""
    with get_db() as conn:
        conn.execute('''
            INSERT INTO messages (guild_id, user_id, count)
            VALUES (?, ?, 1)
            ON CONFLICT(guild_id, user_id) DO UPDATE SET count = count + 1
        ''', (guild_id, user_id))


def increment_hourly(guild_id: str, hour: str):
    """Upsert hourly activity in SQLite."""
    with get_db() as conn:
        conn.execute('''
            INSERT INTO hourly_activity (guild_id, hour, count)
            VALUES (?, ?, 1)
            ON CONFLICT(guild_id, hour) DO UPDATE SET count = count + 1
        ''', (guild_id, hour))


def rate_limited_verify(credentials: HTTPAuthorizationCredentials = Security(security)):
    """Verify API key and enforce rate limits."""
    token = credentials.credentials
    if token not in API_KEYS:
        raise HTTPException(status_code=401, detail="Invalid API key")
    
    tier_config = API_KEYS[token]
    allowed, remaining = check_rate_limit(token, tier_config)
    
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded. Upgrade to Pro for higher limits.",
            headers={"Retry-After": str(tier_config["window"]), "X-RateLimit-Remaining": "0"}
        )
    
    return token, tier_config, remaining


@app.on_event("startup")
async def startup():
    """Initialize database on startup."""
    init_db()


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        uptime="running"
    )


@app.get("/v1/rate-limit", tags=["Auth"])
async def check_rate_limit_status(auth: tuple = Depends(rate_limited_verify)):
    """Check current rate limit status."""
    token, tier_config, remaining = auth
    return {
        "tier": tier_config["tier"],
        "limit": tier_config["rate_limit"],
        "remaining": remaining,
        "window_seconds": tier_config["window"],
        "resets_at": (datetime.now(timezone.utc) + timedelta(seconds=tier_config["window"])).isoformat()
    }


@app.get("/v1/guilds/{guild_id}/stats", response_model=GuildStats, tags=["Analytics"])
async def get_guild_stats(guild_id: str, response: Response, auth: tuple = Depends(rate_limited_verify)):
    """Get analytics stats for a Discord guild."""
    token, tier_config, remaining = auth
    
    messages = get_guild_messages(guild_id)
    if not messages:
        raise HTTPException(status_code=404, detail="Guild not found")
    
    total = sum(messages.values())
    sorted_users = sorted(messages.items(), key=lambda x: x[1], reverse=True)[:10]
    top_users = [{"user_id": uid, "messages": cnt} for uid, cnt in sorted_users]
    
    return GuildStats(
        guild_id=guild_id,
        total_messages=total,
        unique_users=len(messages),
        top_users=top_users,
        hourly_distribution=get_guild_hourly(guild_id),
        last_updated=datetime.now(timezone.utc)
    )


@app.get("/v1/guilds/{guild_id}/users/{user_id}/activity", response_model=UserActivity, tags=["Analytics"])
async def get_user_activity(
    guild_id: str,
    user_id: str,
    auth: tuple = Depends(rate_limited_verify)
):
    """Get activity stats for a specific user in a guild."""
    messages = get_guild_messages(guild_id)
    count = messages.get(user_id, 0)
    sorted_users = sorted(messages.items(), key=lambda x: x[1], reverse=True)
    rank = next((i + 1 for i, (uid, _) in enumerate(sorted_users) if uid == user_id), len(sorted_users))
    return UserActivity(user_id=user_id, guild_id=guild_id, message_count=count, rank=rank)


@app.get("/v1/guilds/{guild_id}/export", tags=["Export"])
async def export_guild_data(
    guild_id: str,
    fmt: str = "json",
    auth: tuple = Depends(rate_limited_verify)
):
    """Export raw analytics data (Pro tier only)."""
    token, tier_config, remaining = auth
    
    if tier_config["tier"] == "free":
        raise HTTPException(
            status_code=403,
            detail="Export feature requires Pro tier"
        )
    
    messages = get_guild_messages(guild_id)
    if not messages:
        raise HTTPException(status_code=404, detail="Guild not found")
    
    return {
        "guild_id": guild_id,
        "messages": messages,
        "hourly": get_guild_hourly(guild_id),
        "exported_at": datetime.now(timezone.utc).isoformat()
    }


@app.post("/v1/ingest/message", tags=["Ingestion"])
async def ingest_message(
    guild_id: str,
    user_id: str,
    auth: tuple = Depends(rate_limited_verify)
):
    """Ingest a message event (called by Discord bot)."""
    increment_message(guild_id, user_id)
    increment_hourly(guild_id, str(datetime.now(timezone.utc).hour))
    return {"status": "ok", "guild_id": guild_id, "user_id": user_id}


@app.get("/", tags=["Root"])
async def root():
    """API info."""
    return {
        "name": "CommunityPulse Analytics API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": [
            "/health",
            "/v1/rate-limit",
            "/v1/guilds/{guild_id}/stats",
            "/v1/guilds/{guild_id}/users/{user_id}/activity",
            "/v1/guilds/{guild_id}/export",
            "/v1/ingest/message"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
