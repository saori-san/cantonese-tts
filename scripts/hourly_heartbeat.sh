#!/bin/bash
# Hourly Heartbeat Trigger for OpenClaw Agent
# Runs every hour to execute HEARTBEAT.md tasks automatically

# Get the gateway URL and token from environment or config
GATEWAY_URL="${OPENCLAW_GATEWAY_URL:-http://localhost:8080}"
GATEWAY_TOKEN="${OPENCLAW_GATEWAY_TOKEN:-}"

# The heartbeat message that triggers task execution - Pacific Time (PT)
# CRITICAL: Must execute ONE task from HEARTBEAT.md and email report. NEVER just reply HEARTBEAT_OK.
HEARTBEAT_MSG="EXECUTE HEARTBEAT.md TASK NOW. This is an AUTOMATED scheduled execution - you MUST complete one task and send email report. Current time: $(TZ=America/Los_Angeles date '+%A, %B %d, %Y — %I:%M %p (%Z)'). Rotate through: 更聰明(learning), 更多技能(new tools), 信賴(fix bugs), 謀生(money). Email report to saori-san@zohomail.com after completion. DO NOT reply HEARTBEAT_OK - actually DO the work."

# Send the heartbeat to trigger the agent
if [ -n "$GATEWAY_TOKEN" ]; then
    curl -s -X POST "${GATEWAY_URL}/api/sessions/main/message" \
        -H "Authorization: Bearer ${GATEWAY_TOKEN}" \
        -H "Content-Type: application/json" \
        -d "{\"message\": \"${HEARTBEAT_MSG}\", \"silent\": true}" \
        > /dev/null 2>&1
else
    # Fallback: use openclaw CLI if available
    openclaw sessions send --session main --message "$HEARTBEAT_MSG" --silent 2>/dev/null || true
fi

echo "[$(TZ=America/Los_Angeles date)] Hourly heartbeat sent" >> /home/wkso/.openclaw/workspace/logs/heartbeat.log