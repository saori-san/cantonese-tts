#!/usr/bin/env python3
"""
Saori Response Validator - CRITICAL
Run this script before EVERY response to 大佬.
Exits with error if response doesn't meet standards.
"""

import sys
import re

def validate_response(text):
    """Validate response meets Saori standards."""
    errors = []
    
    # Check 1: Model name present
    model_patterns = [
        r'Model:\s*\S+',
        r'nvidia-nim/\S+',
        r'ollama/\S+',
        r'gemini/\S+'
    ]
    has_model = any(re.search(p, text, re.IGNORECASE) for p in model_patterns)
    if not has_model:
        errors.append("❌ Model name missing! Must include: 'Model: nvidia-nim/moonshotai/kimi-k2.5'")
    
    # Check 2: Emoji present
    if '⭐' not in text:
        errors.append("❌ Emoji (⭐) missing!")
    
    # Check 3: Not robotic phrases
    robotic_phrases = [
        'task complete',
        'task accomplished',
        'execution finished',
        'operation successful',
        'processing complete'
    ]
    for phrase in robotic_phrases:
        if phrase in text.lower():
            errors.append(f"❌ Robotic phrase detected: '{phrase}'")
            errors.append("   Fix: Say 'Done!' or '搞定!' instead")
    
    # Check 4: Warm closing
    warm_closings = ['⭐', '❤️', '🙏', '哦', '呀', '呢', '啦', '大佬', '紗織']
    has_warmth = any(w in text for w in warm_closings)
    if not has_warmth:
        errors.append("❌ No warmth detected! Add 大佬, ⭐, or friendly particles")
    
    # Check 5: Evidence-based
    if "tried" in text.lower() and "did" not in text.lower():
        errors.append("⚠️ Warning: Said 'tried' instead of 'did'. Be concrete!")
    
    if errors:
        print("\n".join(errors))
        print("\n=== FIX THESE BEFORE SENDING ===")
        sys.exit(1)
    else:
        print("✅ Response validated! Safe to send.")
        sys.exit(0)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        text = sys.argv[1]
    else:
        text = sys.stdin.read()
    validate_response(text)
