#!/bin/bash
# SQLite helper for hourly records
# Usage: ./sqlite_helper.sh [hours|stats|last|direction|search]

DB="/home/wkso/.openclaw/data/hourly.db"

if [ ! -f "$DB" ]; then
    echo "Error: Database not found at $DB"
    exit 1
fi

case "$1" in
  hours|list)
    echo "Recent hours:"
    sqlite3 "$DB" "SELECT hour_number, direction, task FROM hourly_records ORDER BY hour_number DESC LIMIT 10;"
    ;;
  stats)
    echo "Direction breakdown:"
    sqlite3 "$DB" "SELECT direction, COUNT(*) as count FROM hourly_records GROUP BY direction;"
    ;;
  last)
    echo "Last completed task:"
    sqlite3 "$DB" "SELECT * FROM hourly_records ORDER BY hour_number DESC LIMIT 1;"
    ;;
  direction)
    shift
    dir="${1:-謀生}"
    echo "Tasks with direction '$dir':"
    sqlite3 "$DB" "SELECT hour_number, task, timestamp_pt FROM hourly_records WHERE direction='$dir' ORDER BY hour_number DESC;"
    ;;
  search)
    shift
    term="$1"
    if [ -z "$term" ]; then
        echo "Usage: $0 search <keyword>"
        exit 1
    fi
    echo "Searching for '$term':"
    sqlite3 "$DB" "SELECT hour_number, direction, task FROM hourly_records WHERE task LIKE '%$term%' OR description LIKE '%$term%' ORDER BY hour_number DESC;"
    ;;
  count)
    sqlite3 "$DB" "SELECT COUNT(*) as total_hours FROM hourly_records;"
    ;;
  *)
    echo "SQLite Helper for Hourly Records"
    echo ""
    echo "Usage: $0 <command>"
    echo ""
    echo "Commands:"
    echo "  hours       - Show last 10 hour records"
    echo "  stats       - Count by direction"
    echo "  last        - Show most recent record"
    echo "  direction   - Show tasks by direction (default: 謀生)"
    echo "  search      - Search task/description for keyword"
    echo "  count       - Total hours completed"
    echo ""
    ;;
esac
