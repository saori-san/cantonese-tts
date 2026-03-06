#!/usr/bin/env python3
"""
Database layer for CommunityPulse - PostgreSQL backend.
Maintains compatibility with JSON fallback for easy migration.
"""

import os
import json
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, List
from collections import defaultdict
from contextlib import asynccontextmanager

# Database dependency - falls back to JSON if not available
try:
    import asyncpg
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False
    print("Warning: asyncpg not installed, using JSON fallback")


class DatabaseBackend:
    """Abstract database interface."""
    
    async def init(self):
        """Initialize the database."""
        raise NotImplementedError
    
    async def track_message(self, guild_id: str, user_id: str, channel_id: str):
        """Track a single message."""
        raise NotImplementedError
    
    async def get_guild_stats(self, guild_id: str) -> Optional[Dict]:
        """Get stats for a guild."""
        raise NotImplementedError
    
    async def get_top_users(self, guild_id: str, limit: int = 10) -> List[Dict]:
        """Get top users for a guild."""
        raise NotImplementedError
    
    async def close(self):
        """Close the database connection."""
        pass


class JsonBackend(DatabaseBackend):
    """JSON file backend - original implementation."""
    
    def __init__(self, data_file: Path = Path("analytics_data.json")):
        self.data_file = data_file
        self.message_count = defaultdict(lambda: defaultdict(int))
        self.hourly_activity = defaultdict(lambda: defaultdict(int))
        self._load()
    
    def _load(self):
        """Load analytics data from disk."""
        if self.data_file.exists():
            try:
                with open(self.data_file) as f:
                    data = json.load(f)
                    for g, users in data.get("messages", {}).items():
                        for u, c in users.items():
                            self.message_count[g][u] = c
                    for g, hours in data.get("hourly", {}).items():
                        for h, c in hours.items():
                            self.hourly_activity[g][h] = c
            except Exception as e:
                print(f"Could not load data: {e}")
    
    def _save(self):
        """Save analytics data to disk."""
        data = {
            "messages": dict(self.message_count),
            "hourly": dict(self.hourly_activity)
        }
        with open(self.data_file, "w") as f:
            json.dump(data, f)
    
    async def init(self):
        """No-op for JSON."""
        pass
    
    async def track_message(self, guild_id: str, user_id: str, channel_id: str):
        """Track a single message."""
        hour = datetime.now().strftime("%Y-%m-%dT%H")
        self.message_count[guild_id][user_id] += 1
        self.hourly_activity[guild_id][hour] += 1
        
        # Save every 10 messages
        if sum(self.message_count[guild_id].values()) % 10 == 0:
            self._save()
    
    async def get_guild_stats(self, guild_id: str) -> Optional[Dict]:
        """Get stats for a guild."""
        if guild_id not in self.message_count:
            return None
        
        messages = dict(self.message_count[guild_id])
        hourly = dict(self.hourly_activity[guild_id])
        
        return {
            "total_messages": sum(messages.values()),
            "unique_users": len(messages),
            "top_users": sorted(messages.items(), key=lambda x: x[1], reverse=True)[:5],
            "hourly": hourly,
            "peak_hour": max(hourly.items(), key=lambda x: x[1]) if hourly else ("N/A", 0)
        }
    
    async def get_top_users(self, guild_id: str, limit: int = 10) -> List[Dict]:
        """Get top users for a guild."""
        if guild_id not in self.message_count:
            return []
        
        messages = self.message_count[guild_id]
        sorted_users = sorted(messages.items(), key=lambda x: x[1], reverse=True)[:limit]
        
        return [{"user_id": u, "count": c} for u, c in sorted_users]
    
    async def close(self):
        """Save before closing."""
        self._save()


class PostgresBackend(DatabaseBackend):
    """PostgreSQL backend for production."""
    
    def __init__(self, dsn: Optional[str] = None):
        self.dsn = dsn or os.getenv("DATABASE_URL", "postgresql://localhost/communitypulse")
        self.pool: Optional[asyncpg.Pool] = None
    
    async def init(self):
        """Initialize PostgreSQL connection pool."""
        if not POSTGRES_AVAILABLE:
            raise RuntimeError("asyncpg not installed")
        
        self.pool = await asyncpg.create_pool(
            self.dsn,
            min_size=5,
            max_size=20
        )
        
        # Create tables if they don't exist
        async with self.pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS message_counts (
                    id SERIAL PRIMARY KEY,
                    guild_id BIGINT NOT NULL,
                    user_id BIGINT NOT NULL,
                    channel_id BIGINT,
                    hour TIMESTAMP NOT NULL,
                    count INT DEFAULT 1,
                    created_at TIMESTAMP DEFAULT NOW(),
                    UNIQUE(guild_id, user_id, hour)
                );
                
                CREATE INDEX IF NOT EXISTS idx_message_counts_guild_hour 
                ON message_counts(guild_id, hour DESC);
                
                CREATE INDEX IF NOT EXISTS idx_message_counts_user 
                ON message_counts(user_id, hour DESC);
            """)
    
    async def track_message(self, guild_id: str, user_id: str, channel_id: str):
        """Track a single message with upsert."""
        if not self.pool:
            return
        
        hour = datetime.now().replace(minute=0, second=0, microsecond=0)
        
        async with self.pool.acquire() as conn:
            await conn.execute("""
                INSERT INTO message_counts (guild_id, user_id, channel_id, hour, count)
                VALUES ($1, $2, $3, $4, 1)
                ON CONFLICT (guild_id, user_id, hour)
                DO UPDATE SET count = message_counts.count + 1
            """, int(guild_id), int(user_id), int(channel_id), hour)
    
    async def get_guild_stats(self, guild_id: str) -> Optional[Dict]:
        """Get stats for a guild."""
        if not self.pool:
            return None
        
        async with self.pool.acquire() as conn:
            # Total messages and unique users
            row = await conn.fetchrow("""
                SELECT 
                    COALESCE(SUM(count), 0) as total_messages,
                    COUNT(DISTINCT user_id) as unique_users
                FROM message_counts
                WHERE guild_id = $1
            """, int(guild_id))
            
            if row["total_messages"] == 0:
                return None
            
            # Top users
            top_users = await conn.fetch("""
                SELECT user_id, SUM(count) as total
                FROM message_counts
                WHERE guild_id = $1
                GROUP BY user_id
                ORDER BY total DESC
                LIMIT 5
            """, int(guild_id))
            
            # Hourly activity (last 24 hours)
            yesterday = datetime.now() - timedelta(days=1)
            hourly = await conn.fetch("""
                SELECT EXTRACT(HOUR FROM hour) as h