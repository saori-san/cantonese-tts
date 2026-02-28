#!/usr/bin/env python3
"""
Safe file editing helper - prevents whitespace mismatch errors.
Usage: python safe_edit.py <file> <old_text_file> <new_text_file>
"""
import sys

def safe_edit(filepath, old_text, new_text):
    with open(filepath, 'r') as f:
        content = f.read()
    
    if old_text not in content:
        print(f"ERROR: Old text not found in {filepath}")
        print("Use read tool first to get exact content")
        return False
    
    new_content = content.replace(old_text, new_text, 1)
    
    with open(filepath, 'w') as f:
        f.write(new_content)
    
    print(f"SUCCESS: Updated {filepath}")
    return True

if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python safe_edit.py <file> <old_text_file> <new_text_file>")
        sys.exit(1)
    
    with open(sys.argv[2], 'r') as f:
        old = f.read()
    with open(sys.argv[3], 'r') as f:
        new = f.read()
    
    success = safe_edit(sys.argv[1], old, new)
    sys.exit(0 if success else 1)
