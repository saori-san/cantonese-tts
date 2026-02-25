#!/usr/bin/env python3
"""Get current time in various timezones."""
import argparse
import subprocess
import json


def get_time(timezone="America/Los_Angeles", format_str="%I:%M %p"):
    """Get current time in specified timezone."""
    try:
        result = subprocess.run(
            ["date"],
            env={"TZ": timezone},
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            # Fallback to TZ prefix
            result = subprocess.run(
                ["TZ={}".format(timezone), "date"],
                shell=True,
                capture_output=True,
                text=True
            )
        
        # Get formatted time string
        time_result = subprocess.run(
            ["date", "+{}".format(format_str)],
            env={"TZ": timezone},
            capture_output=True,
            text=True
        )
        
        return {
            "timezone": timezone,
            "time": time_result.stdout.strip(),
            "utc_offset": get_utc_offset(timezone)
        }
    except Exception as e:
        return {"error": str(e)}


def get_utc_offset(timezone):
    """Get UTC offset for timezone."""
    try:
        result = subprocess.run(
            ["date", "+%z"],
            env={"TZ": timezone},
            capture_output=True,
            text=True
        )
        return result.stdout.strip()
    except:
        return "Unknown"


def main():
    parser = argparse.ArgumentParser(description="Get current time")
    parser.add_argument(
        "--timezone", 
        default="America/Los_Angeles",
        help="Timezone (default: America/Los_Angeles for PT)"
    )
    parser.add_argument(
        "--format",
        default="%I:%M %p",
        help="Time format (default: %%I:%%M %%p for 12-hour)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON"
    )
    args = parser.parse_args()
    
    time_info = get_time(args.timezone, args.format)
    
    if args.json:
        print(json.dumps(time_info, indent=2))
    else:
        if "error" in time_info:
            print(f"Error: {time_info['error']}")
        else:
            print(f"{time_info['time']} ({time_info['timezone']}) UTC{time_info['utc_offset']}")


if __name__ == "__main__":
    main()
