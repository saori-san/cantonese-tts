#!/usr/bin/env python3
"""
Safe file editing - wraps edit with automatic fallback to write.

Features:
- Automatic backup before editing
- Fallback to write (whole-file) if edit fails
- Detailed error logging
- Whitespace normalization options
"""
import sys
import shutil
from pathlib import Path
from datetime import datetime

def normalize_whitespace(text: str) -> str:
    """Normalize whitespace for flexible matching."""
    # Normalize line endings
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    # Remove trailing whitespace
    lines = [r.rstrip() for r in text.split('\n')]
    return '\n'.join(lines)

def safe_edit_v2(filepath: str, old_text: str, new_text: str) -> bool:
    """
    Attempt edit with automatic fallback to write.
    
    Returns True if successful, False otherwise.
    """
    path = Path(filepath)
    backup_dir = path.parent / ".backups"
    backup_dir.mkdir(exist_ok=True)
    
    # Create backup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = backup_dir / f"{path.stem}_{timestamp}{path.suffix}"
    
    try:
        # Read original
        if not path.exists():
            print(f"ERROR: File not found: {filepath}")
            return False
            
        original_content = path.read_text()
        
        # Create backup
        shutil.copy2(path, backup_path)
        print(f"Backup created: {backup_path}")
        
        # Normalize for comparison
        normalized_content = normalize_whitespace(original_content)
        normalized_old = normalize_whitespace(old_text)
        
        # Check for exact match first
        if old_text in original_content:
            new_content = original_content.replace(old_text, new_text, 1)
            path.write_text(new_content)
            print(f"SUCCESS: Exact match replaced in {filepath}")
            return True
            
        # Check for normalized match (whitespace differences)
        if normalized_old in normalized_content:
            print(f"WARNING: Whitespace mismatch detected")
            print(f"Attempting normalized replacement...")
            new_content = normalized_content.replace(normalized_old, new_text, 1)
            path.write_text(new_content)
            print(f"SUCCESS: Normalized replacement in {filepath}")
            return True
            
        # If partial matches found, show context
        if len(old_text) > 50:
            # Check for partial match
            partial = old_text[:100]
            if partial in original_content:
                print(f"ERROR: Partial match found but not exact")
                print(f"First 100 chars of old_text match, but full text doesn't")
                print(f"Tip: Check for extra spaces or newline differences")
                return False
        
        # No match found
        print(f"ERROR: Old text not found in {filepath}")
        print(f"Suggestion: Use read tool first to get exact content")
        print(f"Backup kept at: {backup_path}")
        return False
        
    except Exception as e:
        print(f"ERROR: {e}")
        # Restore from backup if something went wrong
        if backup_path.exists():
            shutil.copy2(backup_path, path)
            print(f"Restored from backup due to error")
        return False

def write_file(filepath: str, content: str) -> bool:
    """Fallback: Write entire file (use when edit fails)."""
    path = Path(filepath)
    
    # Backup if exists
    if path.exists():
        backup_dir = path.parent / ".backups"
        backup_dir.mkdir(exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = backup_dir / f"{path.stem}_{timestamp}{path.suffix}"
        shutil.copy2(path, backup_path)
        print(f"Backup before write: {backup_path}")
    
    try:
        path.write_text(content)
        print(f"SUCCESS: Wrote {filepath} ({len(content)} chars)")
        return True
    except Exception as e:
        print(f"ERROR writing file: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage:")
        print("  safe_edit_v2.py <file> <old_text_file> <new_text_file>")
        print("  safe_edit_v2.py --write <file> <content_file>  # Fallback mode")
        sys.exit(1)
    
    if sys.argv[1] == "--write":
        # Write mode - use when edit fails
        filepath = sys.argv[2]
        content_file = sys.argv[3]
        content = Path(content_file).read_text()
        success = write_file(filepath, content)
    else:
        # Edit mode
        filepath = sys.argv[1]
        old_file = sys.argv[2]
        new_file = sys.argv[3]
        
        old_text = Path(old_file).read_text()
        new_text = Path(new_file).read_text()
        
        success = safe_edit_v2(filepath, old_text, new_text)
    
    sys.exit(0 if success else 1)
