# CommunityPulse Database Design - Deep Dive

## Current State

Current implementation uses JSON files:
```json
{
  "guild_id": {
    "user_id": message_count,
    ...
  }
}
```

**Problems:**
- No ACID guarantees (corruption on crash)
- No concurrent access (race conditions)
- No indexing (slow queries)
- No rollups (growing file size)
- No backups

## Requirements Analysis

### Functional Requirements
1. Store message counts per user per guild
2. Store hourly activity patterns
3. Query top users for time periods
4. Generate trend reports
5. Multi-tenant (support many guilds)

### Non-Functional Requirements
- 10,000 writes/second (peak)
- 1,000 reads/second
- < 50ms query latency for dashboard
- 99.9% uptime
- Data retention: 90 days detailed, 2 years aggregated

### Data Model

```sql
-- Guilds table
CREATE TABLE guilds (
    guild_id BIGINT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    owner_id BIGINT NOT NULL,
    joined_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN DEFAULT TRUE,
    subscription_tier SMALLINT DEFAULT 0
);

-- Users table (global, not per-guild)
CREATE TABLE users (
    user_id BIGINT PRIMARY KEY,
    username VARCHAR(32),
    discriminator VARCHAR(4),
    avatar_url TEXT,
    first_seen TIMESTAMP DEFAULT NOW()
);

-- Guild memberships
CREATE TABLE guild_members (
    guild_id BIGINT REFERENCES guilds(guild_id),
    user_id BIGINT REFERENCES users(user_id),
    joined_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE,
    PRIMARY KEY (guild_id, user_id)
);

-- Message counts (hit table)
CREATE TABLE message_counts (
    id BIGSERIAL PRIMARY KEY,
    guild_id BIGINT REFERENCES guilds(guild_id),
    user_id BIGINT REFERENCES users(user_id),
    channel_id BIGINT,
    hour TIMESTAMP, -- Truncated to hour
    count INT DEFAULT 1,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Aggregated daily stats (materialized from message_counts)
CREATE TABLE daily_stats (
    guild_id BIGINT REFERENCES guilds(guild_id),
    user_id BIGINT REFERENCES users(user_id),
    date DATE,
    total_messages INT DEFAULT 0,
    active_channels INT DEFAULT 0,
    PRIMARY KEY (guild_id, user_id, date)
);

-- Hourly activity patterns
CREATE TABLE hourly_patterns (
    guild_id BIGINT REFERENCES guilds(guild_id),
    hour_of_day SMALLINT CHECK (hour_of_day BETWEEN 0 AND 23),
    avg_messages FLOAT,
    updated_at TIMESTAMP DEFAULT NOW(),
    PRIMARY KEY (guild_id, hour_of_day)
);
```

## Indexing Strategy

```sql
-- For dashboard queries
CREATE INDEX idx_message_counts_guild_hour 
ON message_counts(guild_id, hour DESC);

-- For user lookups
CREATE INDEX idx_message_counts_user 
ON message_counts(user_id, hour DESC);

-- For time-based cleanup
CREATE INDEX idx_message_counts_created 
ON message_counts(created_at);

-- For guild member queries
CREATE INDEX idx_daily_stats_guild_date 
ON daily_stats(guild_id, date DESC);

-- Partial index for active guilds only
CREATE INDEX idx_guilds_active 
ON guilds(guild_id) WHERE is_active = TRUE;
```

## Write Path Optimization

### Problem
Every message = database write = expensive

### Solutions

**1. In-Memory Buffer (Redis)**
```python
# Write to Redis first
redis.hincrby(f"guild:{guild_id}:hourly", user_id, 1)

# Flush to PostgreSQL every minute
async def flush_buffer():
    for guild_id in redis.smembers("guilds:dirty"):
        data = redis.hgetall(f"guild:{guild_id}:hourly")
        await batch_insert_postgres(guild_id, data)
        redis.delete(f"guild:{guild_id}:hourly")
```

**2. Partitioning by Time**
```sql
-- Partition message_counts by month
CREATE TABLE message_counts_2024_01 PARTITION OF message_counts
FOR VALUES FROM ('2024-01-01') TO ('2024-02-01');
```

**3. Batch Inserts**
```python
# Instead of:
for msg in messages:
    await db.execute("INSERT INTO message_counts ...")

# Do:
await db.execute(
    "INSERT INTO message_counts (guild_id, user_id, hour, count) VALUES "
    ",".join([f"({g}, {u}, '{h}', {c})" for g, u, h, c in batch])
    " ON CONFLICT DO UPDATE SET count = count + EXCLUDED.count"
)
```

## Read Path Optimization

### Hot Queries

**1. Top Users (Most Common)**
```sql
-- Current week
SELECT user_id, SUM(count) as total
FROM message_counts
WHERE guild_id = $1 
  AND hour >= date_trunc('week', NOW())
GROUP BY user_id
ORDER BY total DESC
LIMIT 10;
```

**2. Hourly Activity Pattern**
```sql
SELECT hour_of_day, avg_messages
FROM hourly_patterns
WHERE guild_id = $1
ORDER BY hour_of_day;
```

**3. Growth Trend**
```sql
SELECT date, SUM(total_messages) as daily_total
FROM daily_stats
WHERE guild_id = $1
  AND date >= NOW() - INTERVAL '30 days'
GROUP BY date
ORDER BY date;
```

### Caching Strategy

**Redis Cache Layers:**
```
L1: Guild top users (TTL: 5 minutes)
Key: "guild:{id}:top_users"
Value: JSON of [user, count] pairs

L2: Hourly patterns (TTL: 1 hour)
Key: "guild:{id}:hourly_pattern"
Value: JSON of 24-hour stats

L3: Dashboard data (TTL: 1 minute)
Key: "guild:{id}:dashboard:{version}"
Value: Full dashboard JSON
```

## Scaling Path

### Phase 1: Single Instance (Current)
- SQLite or JSON
- Up to 100 guilds
- No redundancy

### Phase 2: PostgreSQL Single Node (Next)
- Managed PostgreSQL (RDS, Cloud SQL)
- Connection pooling (PgBouncer)
- 1,000-10,000 guilds
- Daily backups

### Phase 3: Read Replicas
- Primary for writes
- 2-3 read replicas for queries
- Redis for caching
- 10,000-100,000 guilds

### Phase 4: Sharding
- Shard by guild_id % N
- Each shard = separate PostgreSQL
- 100,000+ guilds

## Migration Path

From JSON → PostgreSQL:

```python
async def migrate_json_to_postgres():
    # Load all JSON data
    with open("analytics_data.json") as f:
        data = json.load(f)
    
    # Batch insert guilds
    guilds = [(k, "Unknown", 0) for k in data.keys()]
    await db.executemany(
        "INSERT INTO guilds (guild_id, name, owner_id) VALUES ($1, $2, $3) ON CONFLICT DO NOTHING",
        guilds
    )
    
    # Batch insert message_counts
    records = []
    for guild_id, users in data.items():
        for user_id, count in users.items():
            records.append((guild_id, user_id, datetime.now(), count))
    
    await db.executemany(
        "INSERT INTO message_counts (guild_id, user_id, hour, count) VALUES ($1, $2, $3, $4)",
        records
    )
```

## Cost Analysis

| Component | Free Tier | Growth Tier | Scale Tier |
|-----------|-----------|-------------|------------|
| **Database** | SQLite (free) | RDS db.t3.micro ($13/mo) | RDS db.r6g.large ($350/mo) |
| **Redis** | None | ElastiCache t3.micro ($15/mo) | ElastiCache cache.r6g.large ($200/mo) |
| **Hosting** | Railway free | Render ($25/mo) | 3x VPS ($150/mo) |
| **Total** | $0 | ~$53/mo | ~$700/mo |

## Implementation Priority

1. **Week 1**: PostgreSQL schema, basic ORM
2. **Week 2**: Redis buffer layer
3. **Week 3**: Time-based partitioning
4. **Week 4**: Read replicas if needed

## Key Decisions

### SQL vs NoSQL
**Choice: SQL (PostgreSQL)**
- Data is relational (guilds ↔ users ↔ messages)
- ACID needed (financial records for paid tiers)
- PostgreSQL JSONB handles flexible metadata

### When to Add Redis
**Answer: Immediately**
- Prevents write storms
- Cheap insurance layer
- Easy to remove later if overkill

### Partition Strategy
**By Time (Month)**
- Easiest to implement
- Natural for analytics queries
- Easy to drop old data

---

**Next**: Implement SQLite → PostgreSQL migration in communitypulse/
