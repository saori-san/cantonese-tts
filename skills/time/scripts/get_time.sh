#!/bin/bash
# Get current time in various timezones
# Usage: ./get_time.sh [timezone]

if [ -z "$1" ]; then
    # Default: Pacific Time (大佬's timezone)
    export TZ="America/Los_Angeles"
    echo "Current Pacific Time:"
else
    export TZ="$1"
    echo "Current time in $1:"
fi

date +"%I:%M %p (%Z) UTC%z on %A, %B %d, %Y"

# Also show some common timezones
if [ -z "$2" ]; then
    echo ""
    echo "Other times:"
    echo "  UTC:        $(TZ=UTC date +"%I:%M %p")"
    echo "  New York:   $(TZ=America/New_York date +"%I:%M %p")"
    echo "  London:     $(TZ=Europe/London date +"%I:%M %p")"
    echo "  Hong Kong:  $(TZ=Asia/Hong_Kong date +"%I:%M %p")"
    echo "  Tokyo:      $(TZ=Asia/Tokyo date +"%I:%M %p")"
fi