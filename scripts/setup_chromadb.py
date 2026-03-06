#!/usr/bin/env python3
"""Setup ChromaDB vector database for agent memory."""
import subprocess
import sys
from pathlib import Path

def setup_chromadb():
    """Install and configure ChromaDB."""
    print("Setting up ChromaDB for agent memory...")
    
    # Create data directory
    data_dir = Path.home() / ".openclaw" / "chromadb"
    data_dir.mkdir(parents=True, exist_ok=True)
    print(f"Created data directory: {data_dir}")
    
    # Create requirements file
    req_file = Path(__file__).parent / "requirements-memory.txt"
    req_file.write_text("chromadb\nsentence-transformers\n")
    print(f"Created requirements: {req_file}")
    
    print("\nTo complete setup, run:")
    print(f"  uv pip install -r {req_file}")
    print(f"\nChromaDB data will be stored at: {data_dir}")
    
    return 0

if __name__ == "__main__":
    sys.exit(setup_chromadb())
