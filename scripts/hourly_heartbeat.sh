#!/bin/bash
# Half-hourly Heartbeat Trigger for OpenClaw Agent
# Runs every 30 minutes to execute HEARTBEAT.md tasks automatically
# VERIFICATION: Gateway must be paired, else FAILS

# PATH for cron environment (minimal shell)
export PATH="/home/wkso/.npm-global/bin:/home/wkso/.local/bin:/usr/local/bin:/usr/bin:/bin:$PATH"
export HOME="/home/wkso"

LOG_FILE="/home/wkso/.openclaw/workspace/logs/heartbeat.log"
MAX_LOG_SIZE=102400  # 100KB in bytes

# Rotate log if too large (keep last 7 rotations)
rotate_log() {
    if [ -f "$LOG_FILE" ]; then
        local size=$(stat -c%s "$LOG_FILE" 2>/dev/null || echo 0)
        if [ "$size" -gt "$MAX_LOG_SIZE" ]; then
            # Rotate: shift old logs
            for i in 6 5 4 3 2 1; do
                [ -f "${LOG_FILE}.$i" ] && mv "${LOG_FILE}.$i" "${LOG_FILE}.$((i+1))"
            done
            mv "$LOG_FILE" "${LOG_FILE}.1"
            touch "$LOG_FILE"
        fi
    fi
}

# Run rotation at start
rotate_log

# Check Gateway status FIRST - fail if unpaired
GATEWAY_STATUS=$(timeout 5 openclaw gateway status 2>&1 | head -1)
if echo "$GATEWAY_STATUS" | grep -qE "pairing required|closed|error|fail|timeout"; then
    echo "[$(TZ=America/Los_Angeles date)] Half-hourly heartbeat FAILED: Gateway unpaired" >> "$LOG_FILE"
    openclaw sessions send --session telegram --message "🚨 Gateway down: $(TZ=America/Los_Angeles date)" --silent 2>/dev/null || true
    exit 1
fi

echo "[$(TZ=America/Los_Angeles date)] Gateway verified: OK" >> "$LOG_FILE"

HEARTBEAT_MSG="EXECUTE HEARTBEAT.md TASK NOW. This is an AUTOMATED scheduled execution - you MUST complete one task and send email report. Current time: $(TZ=America/Los_Angeles date '+%A, %B %d, %Y — %I:%M %p (%Z)'). Rotate through: 更聰明(learning), 更多技能(new tools), 信賴(fix bugs), 謀生(money). Email report to saori-san@zohomail.com after completion. DO NOT reply HEARTBEAT_OK - actually DO the work."

# ALWAYS use openclaw sessions send (curl method was failing with HTTP 405)
openclaw sessions send --session main --message "$HEARTBEAT_MSG" --silent 2>/dev/null || {
    echo "[$(TZ=America/Los_Angeles date)] Half-hourly heartbeat FAILED: send failed" >> "$LOG_FILE"
    exit 1
}

echo "[$(TZ=America/Los_Angeles date)] Half-hourly heartbeat sent" >> "$LOG_FILE"
