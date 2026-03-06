#!/usr/bin/env python3
"""
Setup script for aiohttp in restricted environments.
Handles Debian/Ubuntu external management policy gracefully.
"""

import sys
import subprocess

def check_aiohttp():
    """Check if aiohttp is available."""
    try:
        import aiohttp
        print(f"✅ aiohttp already installed: {aiohttp.__version__}")
        return True
    except ImportError:
        return False

def try_import_from_system():
    """Try importing aiohttp from system packages."""
    try:
        result = subprocess.run(
            ["apt", "list", "--installed", "python3-aiohttp"],
            capture_output=True,
            text=True
        )
        if "python3-aiohttp" in result.stdout:
            print("📦 System package python3-aiohttp found")
            return True
    except:
        pass
    return False

def install_pip():
    """Install aiohttp via pip with proper error handling."""
    print("Attempting pip install...")
    try:
        # Try user install first (no sudo needed)
        result = subprocess.run(
            [sys.executable, "-m", "pip", "install", "--user", "aiohttp"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("✅ Installed with --user flag")
            return True
    except:
        pass
    
    # Fall back to break-system-packages (already done)
    print("⚠️  User install failed. Options:")
    print("   1. Use --break-system-packages (already done)")
    print("   2. Install system package: sudo apt install python3-aiohttp")
    print("   3. Use virtualenv (requires python3-venv)")
    return False

def main():
    print("=" * 60)
    print("🔧 aiohttp Setup Check")
    print("=" * 60)
    print()
    
    if check_aiohttp():
        print("\n✅ Ready to use async fetcher!")
        return 0
    
    print("\n❌ aiohttp not available")
    print()
    
    if try_import_from_system():
        print("Try importing system package...")
        return 1
    
    install_pip()
    return 1

if __name__ == "__main__":
    sys.exit(main())
