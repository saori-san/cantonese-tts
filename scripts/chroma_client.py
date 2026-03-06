#!/usr/bin/env python3
"""ChromaDB client wrapper for agent memory."""
import chromadb
from pathlib import Path
from typing import List, Optional
import hashlib

class AgentMemory:
    """Vector database for agent memory storage and retrieval."""
    
    def __init__(self, db_path: Optional[Path] = None):
        """Initialize ChromaDB client."""
        if db_path is None:
            db_path = Path.home() / ".openclaw" / "chromadb"
        
        self.db_path = db_path
        self.db_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(path=str(self.db_path))
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="agent_memory",
            metadata={"description": "Agent task memory and learnings"}
        )
    
    def add_memory(self, text: str, metadata: Optional[dict] = None) -> str:
        """Add a new memory entry."""
        # Generate ID from text hash
        doc_id = hashlib.sha256(text.encode()).hexdigest()[:16]
        
        # Default metadata
        if metadata is None:
            metadata = {}
        
        from datetime import datetime
        metadata["timestamp"] = datetime.now().isoformat()
        
        # Add to collection
        self.collection.add(
            documents=[text],
            ids=[doc_id],
            metadatas=[metadata]
        )
        
        return doc_id
    
    def query(self, query_text: str, n_results: int = 5) -> List[dict]:
        """Query memories by semantic similarity."""
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        
        # Format results
        memories = []
        for i, doc in enumerate(results['documents'][0]):
            memories.append({
                'text': doc,
                'id': results['ids'][0][i],
                'distance': results['distances'][0][i],
                'metadata': results['metadatas'][0][i]
            })
        
        return memories
    
    def count(self) -> int:
        """Return number of memories stored."""
        return self.collection.count()
    
    def list_all(self, limit: int = 100) -> List[dict]:
        """List all memories (for debugging)."""
        results = self.collection.get(limit=limit)
        
        memories = []
        for i, doc in enumerate(results['documents']):
            memories.append({
                'id': results['ids'][i],
                'text': doc[:100] + "..." if len(doc) > 100 else doc,
                'metadata': results['metadatas'][i]
            })
        
        return memories


def main():
    """Test the memory system."""
    print("🧠 Initializing Agent Memory (ChromaDB)...")
    
    # Initialize
    memory = AgentMemory()
    print(f"✅ Connected to: {memory.db_path}")
    print(f"   Collection: agent_memory")
    
    # Test data
    test_memories = [
        ("Learned about asyncio concurrent patterns", {"topic": "python", "type": "learning"}),
        ("MCP protocol enables tool interoperability", {"topic": "mcp", "type": "discovery"}),
        ("Vocabulary size affects token efficiency", {"topic": "llm", "type": "research"}),
        ("Stripe integration completed for invoices", {"topic": "business", "type": "feature"}),
    ]
    
    # Add memories
    print(f"\n💾 Adding {len(test_memories)} test memories...")
    for text, meta in test_memories:
        doc_id = memory.add_memory(text, meta)
        print(f"   ✅ {doc_id}: {text[:50]}...")
    
    # Query test
    print(f"\n🔍 Testing semantic search:")
    queries = [
        "async programming",
        "payment processing",
        "AI model optimization",
    ]
    
    for query in queries:
        print(f"\n   Query: '{query}'")
        results = memory.query(query, n_results=2)
        for r in results:
            print(f"   → {r['text'][:60]}... (dist: {r['distance']:.3f})")
    
    # Stats
    print(f"\n📊 Memory Stats:")
    print(f"   Total memories: {memory.count()}")
    
    print(f"\n✅ ChromaDB setup complete!")
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
