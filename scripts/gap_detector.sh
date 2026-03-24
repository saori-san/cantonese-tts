#!/bin/bash
# Gap Detector - Automatic heartbeat gap detection
# Usage: ./gap_detector.sh [hours_threshold]
# Sends alert if gap exceeds threshold

STATE_FILE="/home/wkso/.openclaw/workspace/memory/heartbeat-state.json"
LOG_FILE="/home/wkso/.openclaw/workspace/logs/gap_alerts.log"
THRESHOLD=${1:-2}  # Default: alert if gap > 2 hours

# Get last completed hour from state file
get_last_hour() {
    python3 -c "
import json, sys
try:
    with open('$STATE_FILE') as f:
        data = json.load(f)
        print(data.get('currentHour', 0))
except:
    print('0')
" 2>/dev/null
}

# Calculate expected current hour based on completion timestamps
get_expected_hour() {
    python3 -c "
import json, sys
from datetime import datetime, timezone

try:
    with open('$STATE_FILE') as f:
        data = json.load(f)
        last = data.get('lastCompleted', {})
        completed_at = last.get('completedAt', '')
        
        if completed_at:
            last_time = datetime.fromisoformat(completed_at.replace('Z', '+00:00'))
            now = datetime.now(timezone.utc)
            hours_since = int((now - last_time).total_seconds() / 3600)
            expected = last.get('hourNumber', 0) + hours_since
            print(expected)
        else:
            print(str(data.get('currentHour', 0)))
except Exception as e:
    print('0')
" 2>/dev/null
}

check_gap() {
    if [ ! -f "$STATE_FILE" ]; then
        echo "ERROR: State file not found"
        return 1
    fi
    
    LAST_HOUR=$(get_last_hour)
    EXPECTED_HOUR=$(get_expected_hour)
    
    # Sanity check
    if [ -z "$LAST_HOUR" ] || [ "$LAST_HOUR" -eq 0 ]; then
        echo "WARNING: Could not determine last hour"
        return 1
    fi
    
    # Calculate gap (expected - actual)
    GAP=$((EXPECTED_HOUR - LAST_HOUR))
    TIMESTAMP=$(date -u '+%Y-%m-%dT%H:%M:%SZ')
    
    if [ "$GAP" -gt "$THRESHOLD" ]; then
        ALERT="[$TIMESTAMP] ALERT: Gap detected! Hour $LAST_HOUR (expected: $EXPECTED_HOUR), Gap: ${GAP}h"
        echo "$ALERT"
        echo "$ALERT" >> "$LOG_FILE"
        return 1
    else
        echo "[$TIMESTAMP] OK: Hour $LAST_HOUR (threshold: ${THRESHOLD}h, gap: ${GAP}h)"
        return 0
    fi
}

# Run check
check_gap
EXIT_CODE=$?

# Rotate log if too large
if [ -f "$LOG_FILE" ]; then
    SIZE=$(stat -c%s "$LOG_FILE" 2>/dev/null || echo 0)
    if [ "$SIZE" -gt 102400 ]; then
        mv "$LOG_FILE" "${LOG_FILE}.old"
        touch "$LOG_FILE"
    fi
fi

exit $EXIT_CODE
