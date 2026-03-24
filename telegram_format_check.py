#!/usr/bin/env python3
"""
Telegram Format Checker
Checks if a message contains Markdown tables (| character) and rejects it.
Usage: python telegram_format_check.py "Your message here"
"""
import sys
import re

def check_format(text):
    """Check if text contains table characters or poor formatting"""
    # Check for pipe character which indicates a table
    if '|' in text:
        return False, "ERROR: Message contains table characters ('|'). Telegram does not support Markdown tables. Use bullet lists instead."
    
    # Check for common table patterns (e.g., | col | col |)
    table_pattern = r'\|\s*[^|]+\s*\|\s*[^|]+\s*\|'
    if re.search(table_pattern, text):
        return False, "ERROR: Message appears to contain a Markdown table. Telegram does not support tables. Use bullet lists instead."
    
    # Check for poor formatting: multiple bullet points without blank lines between them
    # Pattern: "- item\n- item" should be "- item\n\n- item"
    # If we find a bullet point immediately followed by another bullet point (no blank line), flag it
    bullet_pattern = r'-\s+[^\n]+\n-\s+'
    if re.search(bullet_pattern, text):
        return False, "ERROR: Message has bullet points without blank lines between them. Telegram requires blank lines for readability. Add a blank line between items."
    
    return True, "OK: Format is valid for Telegram."

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python telegram_format_check.py \"Your message here\"")
        sys.exit(1)
    
    message = " ".join(sys.argv[1:])
    is_valid, message = check_format(message)
    
    print(message)
    sys.exit(0 if is_valid else 1)
