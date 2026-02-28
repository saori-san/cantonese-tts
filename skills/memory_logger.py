#!/usr/bin/env python3
"""Safe memory logging - appends without exact match requirements."""
import sys
from datetime import datetime, timezone

def log_memory(file_path, section_title, content_lines):
    """Append a new section to memory file safely."""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    
    new_section = f"""
### {section_title} ({timestamp})
"""
    for line in content_lines:
        new_section += f"{line}\n"
    
    new_section += "\n---\n"
    
    try:
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(new_section)
        print(f"✅ Logged to {file_path}")
        return True
    except Exception as e:
        print(f"❌ Failed: {e}", file=sys.stderr)
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python memory_logger.py <file> '<section_title>' '<line1>' '<line2>' ...")
        sys.exit(1)
    
    file_path = sys.argv[1]
    section_title = sys.argv[2]
    content_lines = sys.argv[3:]
    
    success = log_memory(file_path, section_title, content_lines)
    sys.exit(0 if success else 1)
