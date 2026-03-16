# Config Cleanup Log

## 2026-03-16 Hour 150

### Removed
- `scripts/gateway_watchdog.sh.disabled` — old watchdog (caused SIGTERM issues)
- `scripts/heartbeat_watchdog.py.disabled` — replaced by simple cron

### MCP Config
- Removed `sqlite` server — does not exist on npm
- Kept: `fetch`, `filesystem`

### Why
- Eliminate dead configs that create confusion
- Focus only on working tested tools
