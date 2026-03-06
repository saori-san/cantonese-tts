#!/usr/bin/env python3
"""Index all historical memory files into ChromaDB."""
from pathlib import Path
import re
from datetime import datetime
from chroma_client import AgentMemory

def extract_learning_from_markdown(file_path: Path) -> list:
    """Extract learning entries from memory markdown files."""
    content = file_path.read_text()
    
    # Find all task entries (## [Hourly] ...)
    pattern = r'## \[Hourly\] ([^\n]+)\n\*\*Time\*\*: ([^\n]+)\n\n### ([^\n]+)'
    
    learnings = []
    for match in re.finditer(pattern, content):
        direction = match.group(1).strip()
        time_str = match.group(2).strip()
        summary = match.group(3).strip()
        
        learnings.append({
            'text': f"[{direction}] {summary}",
            'source': file_path.name,
            'direction': direction.split()[0] if ' ' in direction else direction,
            'date': time_str,
        })
    
    return learnings

def main():
    """Index all memory files."""
    print("🧠 Memory Indexer - Importing historical tasks")
    print("=" * 50)
    
    # Initialize memory
    memory = AgentMemory()
    
    # Find all memory files
    memory_dir = Path.home() / ".openclaw" / "workspace" / "memory"
    md_files = list(memory_dir.glob("*.md"))
    
    print(f"\n📁 Found {len(md_files)} memory files")
    
    total_indexed = 0
    for file_path in sorted(md_files):
        print(f"\n   Processing: {file_path.name}")
        learnings = extract_learning_from_markdown(file_path)
        
        for learning in learnings:
            doc_id = memory.add_memory(
                learning['text'],
                {
                    'source': learning['source'],
                    'direction': learning['direction'],
                    'date': learning['date'],
                    'indexed_at': datetime.now().isoformat()
                }
            )
            total_indexed += 1
            print(f"      ✅ {doc_id[:8]}... {learning['text'][:50]}...")
    
    print(f"\n📊 Indexing Complete:")
    print(f"   Total memories indexed: {total_indexed}")
    print(f"   Database size: {memory.count()} total entries")
    
    # Test query
    print(f"\n🔍 Testing indexed memory:")
    results = memory.query("asyncio patterns", n_results=3)
    for r in results:
        print(f"   → {r['text'][:60]}... (dist: {r['distance']:.3f})")
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(main())
