#!/bin/bash
# JSON Analyzer - Practical jq examples for agent data
# Built for 更多技能 (More Skills) direction

MEMORY_DIR="$HOME/.openclaw/workspace/memory"
HEARTBEAT_FILE="$MEMORY_DIR/heartbeat-state.json"

show_help() {
    cat << 'EOF'
🧰 JSON Analyzer - jq Examples for Agent Data

Usage: json_analyzer.sh [command]

Commands:
    stats       - Show task statistics by direction
    recent      - Show recent task history
    timeline    - Show hourly task timeline
    summary     - Full daily summary
    test        - Run jq test queries

Examples:
    ./json_analyzer.sh stats
    ./json_analyzer.sh recent 5
    ./json_analyzer.sh timeline
EOF
}

# Extract direction stats from heartbeat
show_stats() {
    echo "📊 Task Statistics by Direction"
    echo "=============================="
    
    if [ -f "$HEARTBEAT_FILE" ]; then
        # Count tasks per direction using jq
        jq -r '
            .history | group_by(.direction) | 
            map({direction: .[0].direction, count: length}) |
            sort_by(-.count) |
            .[] |
            "\(.direction): \(.count) tasks"
        ' "$HEARTBEAT_FILE"
        
        echo ""
        echo "Total tasks: $(jq '.history | length' "$HEARTBEAT_FILE")"
    else
        echo "❌ Heartbeat file not found: $HEARTBEAT_FILE"
    fi
}

# Show recent task history
show_recent() {
    local limit=${1:-10}
    
    echo "📋 Recent Tasks (last $limit)"
    echo "============================="
    
    if [ -f "$HEARTBEAT_FILE" ]; then
        jq -r --arg limit "$limit" '
            .history |
            reverse |
            .[0:($limit | tonumber)] |
            .[] |
            "[\(.time[:10])] [\(.direction)] \(.task)"
        ' "$HEARTBEAT_FILE"
    else
        echo "❌ Heartbeat file not found"
    fi
}

# Show timeline
show_timeline() {
    echo "⏱️ Task Timeline"
    echo "================"
    
    if [ -f "$HEARTBEAT_FILE" ]; then
        # Group by date and count
        jq -r '
            .history |
            group_by(.time[:10]) |
            map({date: .[0].time[:10], count: length}) |
            .[] |
            "\(.date): \(.count) tasks"
        ' "$HEARTBEAT_FILE"
    else
        echo "❌ Heartbeat file not found"
    fi
}

# Full summary using jq
show_summary() {
    echo "📈 Agent Activity Summary"
    echo "========================="
    
    if [ -f "$HEARTBEAT_FILE" ]; then
        jq '
            {
                total_tasks: (.history | length),
                directions_used: (.history | map(.direction) | unique | length),
                unique_tasks: (.history | map(.task) | unique | length),
                latest_direction: .lastCompleted.direction,
                latest_task: .lastCompleted.task
            }
        ' "$HEARTBEAT_FILE"
    else
        echo "❌ Heartbeat file not found"
    fi
}

# Test jq with sample queries
run_tests() {
    echo "🧪 jq Test Queries"
    echo "=================="
    
    # Test 1: Basic array length
    echo -n "Test 1 - Array length: "
    echo '{"items":[1,2,3,4,5]}' | jq '.items | length'
    
    # Test 2: Select with condition
    echo -n "Test 2 - Select/filter: "
    echo '[{"type":"A","val":1},{"type":"B","val":2}]' | jq '[.[] | select(.type=="A")] | length'
    
    # Test 3: String manipulation
    echo -n "Test 3 - String slice: "
    echo '{"timestamp":"2026-03-05T12:00:00Z"}' | jq -r '.timestamp[:10]'
    
    # Test 4: Group by
    echo -n "Test 4 - Group and count: "
    echo '[{"d":"A"},{"d":"A"},{"d":"B"}]' | jq 'group_by(.d) | map({key:.[0].d, count:length})'
    
    # Test 5: Real data query
    echo ""
    echo "Test 5 - Real heartbeat data:"
    if [ -f "$HEARTBEAT_FILE" ]; then
        jq '{
            directions: .directions,
            total_history: (.history | length)
        }' "$HEARTBEAT_FILE"
        echo "✅ jq tests passed!"
    fi
}

# Main
command="${1:-summary}"

# Expand tilde in MEMORY_DIR
MEMORY_DIR="${MEMORY_DIR/#\~/$HOME}"
HEARTBEAT_FILE="${HEARTBEAT_FILE/#\~/$HOME}"

case $command in
    stats)
        show_stats
        ;;
    recent)
        show_recent "${2:-10}"
        ;;
    timeline)
        show_timeline
        ;;
    summary)
        show_summary
        ;;
    test)
        run_tests
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "❓ Unknown command: $command"
        show_help
        exit 1
        ;;
esac
