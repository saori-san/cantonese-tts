#!/usr/bin/env python3
"""Trigram text search - v2.4 Production"""
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

class TrigramIndex:
    def __init__(self):
        self.docs: Dict[str, str] = {}
        self.idx: Dict[str, set] = {}
        
    def _trigrams(self, t: str) -> set:
        n = re.sub(r'[^a-z0-9]', '', t.lower())
        return {n[i:i+3] for i in range(len(n)-2)} if len(n) > 2 else set()
    
    def add(self, id: str, text: str) -> int:
        self.docs[id] = text
        for tri in self._trigrams(text):
            if tri not in self.idx: self.idx[tri] = set()
            self.idx[tri].add(id)
        return len(self._trigrams(text))
    
    def search(self, q: str, k: int = 5) -> List[Tuple[str, float]]:
        qtris = self._trigrams(q)
        if not qtris: return []
        scores: Dict[str, int] = {}
        for t in qtris:
            for id in self.idx.get(t, []):
                scores[id] = scores.get(id, 0) + 1
        res = []
        for id, m in scores.items():
            dtris = self._trigrams(self.docs[id])
            u = len(qtris | dtris)
            res.append((id, m/u if u else 0))
        res.sort(key=lambda x: x[1], reverse=True)
        return res[:k]

def parse_memory(f: Path) -> List[Tuple[str, str]]:
    """Parse hours from memory file."""
    content = f.read_text()
    # Split on "---" followed by "# Hour" - the actual file format
    # Pattern: newline + --- + optional whitespace + newline + # Hour
    parts = re.split(r'(?:^|\n)---\s*\n(?=# Hour)', content)
    entries = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        m = re.search(r'^# Hour (\d+)', part)
        if m:
            entries.append((f"{f.stem}_h{m.group(1)}", part))
    return entries

def main():
    print("🔤 Trigram Search v2.4")
    print("=" * 50)
    
    idx = TrigramIndex()
    files = sorted(Path('/home/wkso/.openclaw/workspace/memory').glob('2026-03*.md'))
    
    total = 0
    for f in files:
        entries = parse_memory(f)
        for id, text in entries:
            idx.add(id, text)
            total += 1
        if entries:
            print(f"  {f.name}: {len(entries)} hours")
    
    print(f"✅ Indexed {total} hours")
    print(f"   {len(idx.docs)} docs, {len(idx.idx)} unique trigrams")
    
    if len(sys.argv) > 1:
        q = ' '.join(sys.argv[1:])
        print(f"\n🔍 '{q}':")
        for id, score in idx.search(q, 5):
            print(f"  → {id} ({score:.3f})")
    else:
        print("\nUsage: python trigram_search.py <query>")

if __name__ == "__main__":
    main()
