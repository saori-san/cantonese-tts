#!/bin/bash
# Enhanced Gateway Watchdog with Heartbeat Health Check
# Run every 10 minutes via cron

SCRIPT_DIR="/home/wkso/.openclaw/workspace/scripts"
LOG_FILE="/home/wkso/.openclaw/workspace/logs/heartbeat_watchdog.log"

# Check gateway process
GATEWAY_PID=$(pgrep -f "openclaw-gateway" | head -1)

if [ -z "$GATEWAY_PID" ]; then
    echo "[$(date)] Gateway DOWN - alerting" >> "$LOG_FILE"
    echo "⚠️ Gateway process not running!" >> "$LOG_FILE"
    # Systemd will auto-restart, but send Telegram
    if [ -f "$SCRIPT_DIR/send_telegram.sh" ]; then
        "$SCRIPT_DIR/send_telegram.sh" "🚨 Gateway is DOWN! Check systemd service."
    fi
    exit 1
fi

# Check if gateway responds to status
STATUS=$(timeout 5 openclaw gateway status 2>&1)
if echo "$STATUS" | grep -q "error\|closed\|refused"; then
    echo "[$(date)] Gateway unresponsive (PID $GATEWAY_PID)" >> "$LOG_FILE"
    # Kill and let systemd restart
    kill "$GATEWAY_PID" 2>/dev/null
    sleep 3
    echo "[$(date)] Killed gateway for restart" >> "$LOG_FILE"
    exit 2
fi

# Run heartbeat health check
python3 "$SCRIPT_DIR/heartbeat_watchdog.py"
WATCHDOG_EXIT=$?

if [ $WATCHDOG_EXIT -eq 2 ]; then
    echo "[$(date)] STALE HEARTBEAT detected" >> "$LOG_FILE"
    exit 2
fi

if [ $WATCHDOG_EXIT -eq 3 ]; then
    echo "[$(date)] Gateway process check failed" >> "$LOG_FILE"
    exit 3
fi

echo "[$(date)] All systems healthy" >> "$LOG_FILE"
exit 0
