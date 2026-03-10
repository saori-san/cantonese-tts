#!/usr/bin/env python3
"""
Trigram-based text search - from scratch (stdlib only).

A trigram is 3 consecutive characters. By indexing trigrams,
we can find similar text without external vector DBs.
"""

import re
from pathlib import Path
from typing import Dict, List, Tuple
import math


class TrigramIndex:
    """Simple trigram-based text search index."""
    
    def __init__(self):
        self.documents: Dict[str, str] = {}  # id -> text
        self.index: Dict[str, set] = {}     # trigram -> set(doc_ids)
        
    def _extract_trigrams(self, text: str) -> set:
        """Extract all trigrams from text."""
        # Normalize: lowercase, keep alphanumeric
        normalized = re.sub(r'[^a-z0-9]', '', text.lower())
        # Generate trigrams
        return {normalized[i:i+3] for i in range(len(normalized) - 2)}
    
    def add(self, doc_id: str, text: str):
        """Add a document to the index."""
        self.documents[doc_id] = text
        trigrams = self._extract_trigrams(text)
        
        for tri in trigrams:
            if tri not in self.index:
                self.index[tri] = set()
            self.index[tri].add(doc_id)
    
    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        """Search for documents similar to query.
        
        Returns: list of (doc_id, score) sorted by score (descending)
        """
        query_trigrams = self._extract_trigrams(query)
        
        if not query_trigrams:
            return []
        
        # Count matching trigrams per document
        scores: Dict[str, int] = {}
        for tri in query_trigrams:
            if tri in self.index:
                for doc_id in self.index[tri]:
                    scores[doc_id] = scores.get(doc_id, 0) + 1
        
        # Normalize by total trigrams (Jaccard-like similarity)
        results = []
        for doc_id, matches in scores.items():
            doc_trigrams = self._extract_trigrams(self.documents[doc_id])
            # Score = matching trigrams / union size
            union_size = len(query_trigrams | doc_trigrams)
            score = matches / union_size if union_size > 0 else 0
            results.append((doc_id, score))
        
        # Sort by score descending
        results.sort(key=lambda x: x[1], reverse=True)
        return results[:top_k]


def index_memory_files():
    """Index all memory files into trigram search."""
    print("🔤 Hour 43: Trigram Text Search")
    print("=" * 50)
    
    idx = TrigramIndex()
    memory_dir = Path('/home/wkso/.openclaw/workspace/memory')
    
    # Find all memory files
    files = sorted(memory_dir.glob('2026-03*.md'))
    print(f"📁 Found {len(files)} memory files")
    
    # Index each file
    total_docs = 0
    for f in files:
        content = f.read_text()
        # Split by hour sections
        hours = content.split('\n# Hour ')
        
        for i, hour_content in enumerate(hours[1:], 1):
            doc_id = f"{f.stem}_h{i}"
            # Extract first 500 chars as summary
            summary = hour_content[:500].strip()
            if summary:
                idx.add(doc_id, summary)
                total_docs += 1
    
    print(f"✅ Indexed {total_docs} documents")
    print(f"   Total trigrams: {len(idx.index)}")
    
    # Test searches
    test_queries = [
        "MCP protocol",
        "vector search HNSW",
        "GitHub issues automation",
        "email SMTP Zoho",
        "timezone bug fix",
    ]
    
    print(f"\n🔍 Testing searches:")
    for query in test_queries:
        print(f"\n  Query: '{query}'")
        results = idx.search(query, top_k=3)
        for doc_id, score in results:
            preview = idx.documents[doc_id][:60].replace('\n', ' ')
            print(f"    → {doc_id} ({score:.2f}): {preview}...")
    
    return idx


if __name__ == "__main__":
    index_memory_files()
