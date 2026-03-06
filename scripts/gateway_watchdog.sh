#!/bin/bash
# Gateway Watchdog - Automatically restarts unpaired Gateway
# Run via cron every 2 minutes

LOG_FILE="/home/wkso/.openclaw/workspace/logs/gateway_watchdog.log"
GATEWAY_PID=$(pgrep -f "openclaw-gateway" | head -1)

# Check if Gateway is running
if [ -z "$GATEWAY_PID" ]; then
    echo "[$(date)] Gateway not running - systemd will restart" >> "$LOG_FILE"
    exit 0
fi

# Check if Gateway responds (paired)
STATUS=$(timeout 3 openclaw gateway status 2>&1)

if echo "$STATUS" | grep -q "pairing required\|closed\|error"; then
    echo "[$(date)] Gateway unpaired (PID $GATEWAY_PID) - killing to force restart" >> "$LOG_FILE"
    kill "$GATEWAY_PID"
    sleep 5
    # Verify restart
    NEW_PID=$(pgrep -f "openclaw-gateway" | head -1)
    if [ -n "$NEW_PID" ] && [ "$NEW_PID" != "$GATEWAY_PID" ]; then
        echo "[$(date)] Gateway restarted (new PID $NEW_PID)" >> "$LOG_FILE"
    fi
else
    echo "[$(date)] Gateway paired and healthy (PID $GATEWAY_PID)" >> "$LOG_FILE"
fi
