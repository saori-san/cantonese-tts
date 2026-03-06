#!/usr/bin/env python3
"""Interactive memory query tool for ChromaDB."""
import sys
from chroma_client import AgentMemory

def main():
    print("🧠 Memory Query Tool")
    print("=" * 40)
    print("Type queries to search your memory.")
    print("Commands: /list, /count, /quit\n")
    
    memory = AgentMemory()
    
    while True:
        try:
            query = input("\n🔍 Query: ").strip()
            
            if not query:
                continue
                
            if query == "/quit":
                print("👋 Goodbye!")
                break
                
            if query == "/count":
                print(f"📊 Total memories: {memory.count()}")
                continue
                
            if query == "/list":
                memories = memory.list_all(limit=10)
                print(f"\n📋 Recent memories:")
                for m in memories:
                    print(f"  {m['id'][:8]}... {m['text'][:50]}...")
                continue
            
            # Semantic search
            results = memory.query(query, n_results=5)
            
            if not results:
                print("  ❌ No matches found")
                continue
            
            print(f"\n📍 Results for: '{query}'")
            print("-" * 40)
            
            for i, r in enumerate(results, 1):
                relevance = "⭐" if r['distance'] < 1.0 else "  "
                print(f"\n{i}. {relevance} [dist: {r['distance']:.3f}]")
                print(f"   {r['text']}")
                if r['metadata']:
                    meta = r['metadata']
                    direction = meta.get('direction', 'unknown')
                    print(f"   → {direction}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
