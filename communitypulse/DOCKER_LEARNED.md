# Docker Compose - What I Learned

## Skill: Multi-Service Container Orchestration

### Concepts Learned

#### 1. Docker Compose Structure
```yaml
version: '3.8'  # Compose file format version
services:       # Define containers
  service_name:
    image: ...           # Base image
    build: ...           # Or build from Dockerfile
    environment: ...     # Env vars
    volumes: ...         # Persistent storage
    depends_on: ...      # Startup order
    networks: ...        # Communication
```

#### 2. Service Dependencies
```yaml
depends_on:
  - redis    # Bot starts after Redis
  - postgres # Optional database
```
- Does NOT wait for service to be "ready", just "started"
- For readiness, need healthchecks or wait-for-it scripts

#### 3. Networks (Automatic Service Discovery)
```yaml
services:
  redis:
    networks:
      - mynet
  bot:
    networks:
      - mynet
    environment:
      REDIS_URL: redis://redis:6379  # Service name = hostname
```
- Services in same network can reach each other by name
- `redis://redis:6379` - "redis" resolves to the redis service

#### 4. Profiles (Conditional Services)
```yaml
stripe-cli:
  profiles:
    - stripe  # Only starts with --profile stripe
```
```bash
docker-compose --profile stripe up  # Starts stripe-cli
docker-compose up                   # Doesn't start it
```

#### 5. Volumes (Persistent Data)
```yaml
volumes:
  redis-data:  # Named volume, managed by Docker
  
services:
  redis:
    volumes:
      - redis-data:/data  # Survives container restart
      - ./local:/app      # Bind mount, host path
```

#### 6. Environment Variables
```yaml
environment:
  - DISCORD_TOKEN=${DISCORD_TOKEN}  # From shell env
  - DATABASE_URL=sqlite:///data/db   # Hardcoded
```
```bash
# .env file (not committed)
DISCORD_TOKEN=your_token_here
STRIPE_API_KEY=sk_live_...
```

### Commands Learned

| Command | Purpose |
|---------|---------|
| `docker-compose up` | Start all services |
| `docker-compose up -d` | Detached mode (background) |
| `docker-compose down` | Stop and remove |
| `docker-compose ps` | List running |
| `docker-compose logs -f bot` | Follow bot logs |
| `docker-compose exec redis redis-cli` | Run Redis CLI |
| `docker-compose build` | Rebuild images |
| `docker-compose --profile stripe up` | Start with profile |

### Production vs Development

**Development:**
```yaml
volumes:
  - ./:/app  # Hot reload from host
environment:
  - DEBUG=1
```

**Production:**
```yaml
restart: unless-stopped  # Auto-restart
resources:
  limits:
    memory: 512M  # Prevent runaway
```

### Security
- Never commit .env files
- Use non-root user in Dockerfile
- Pin image versions (not `:latest`)
- Limit container resources

### CommunityPulse Architecture
```
┌─────────────────────────────────────┐
│         Docker Network              │
│  ┌────────┐     ┌─────────┐      │
│  │  Bot   │────▶│  Redis  │      │
│  │ (main) │     │ (cache) │      │
│  └──┬─────┘     └─────────┘      │
│     │                              │
│     ▼                              │
│  ┌──────────┐   ┌─────────────┐  │
│  │ Dashboard│   │  PostgreSQL │  │
│  │ (FastAPI)│   │  (optional) │  │
│  └──────────┘   └─────────────┘  │
└─────────────────────────────────────┘
```

### Integration Test Plan
1. `docker-compose up -d redis` → Verify Redis running
2. `docker-compose up --build bot` → Bot connects
3. `docker-compose exec redis redis-cli ping` → PONG
4. Check bot can cache to Redis

### Files Created
- `docker-compose.yml` - Service orchestration
- `Dockerfile` - Bot container
- `requirements.txt` - Python deps
- `DOCKER_LEARNED.md` - This documentation

### Performance Impact
- Redis cache: 505x speedup (already implemented)
- Container isolation: Prevent conflicts
- Horizontal scaling: Can run multiple bot instances

---

*Learned: Hour 11, Mar 7, 2026*
*Direction: 更多技能 (More Skills)*
