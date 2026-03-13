#!/usr/bin/env python3
"""
Consistent Hashing for CommunityPulse
Distributed system design for horizontal scaling
"""
import hashlib
from bisect import bisect_right

class ConsistentHashRing:
    """
    Consistent Hashing implementation.
    
    WHY: When scaling beyond single server, need to distribute data.
    
    PROBLEM with simple hash:
        hash(key) % N -> changing N remaps ALL keys (cache miss avalanche)
    
    SOLUTION with consistent hashing:
        Hash both keys and nodes to same ring
        Only keys near moved node change (1/N keys on average)
    
    Used by: DynamoDB, Cassandra, Memcached clients
    """
    
    def __init__(self, replicas=3):
        """
        Args:
            replicas: Number of virtual nodes per physical node
        """
        self.replicas = replicas
        self.ring = {}  # hash -> node
        self.sorted_hashes = []  # sorted list of hashes
        self.nodes = set()
    
    def _hash(self, key):
        """MD5 hash to integer position on ring"""
        return int(hashlib.md5(key.encode()).hexdigest(), 16)
    
    def add_node(self, node):
        """Add a node to the ring"""
        self.nodes.add(node)
        
        for i in range(self.replicas):
            virtual_key = f"{node}:{i}"
            h = self._hash(virtual_key)
            self.ring[h] = node
            idx = bisect_right(self.sorted_hashes, h)
            self.sorted_hashes.insert(idx, h)
    
    def remove_node(self, node):
        """Remove a node from the ring"""
        self.nodes.discard(node)
        
        for i in range(self.replicas):
            virtual_key = f"{node}:{i}"
            h = self._hash(virtual_key)
            if h in self.ring:
                del self.ring[h]
                self.sorted_hashes.remove(h)
    
    def get_node(self, key):
        """Get the node for a key"""
        if not self.ring:
            return None
        
        h = self._hash(key)
        idx = bisect_right(self.sorted_hashes, h) % len(self.sorted_hashes)
        return self.ring[self.sorted_hashes[idx]]


def demo():
    print("=" * 60)
    print("CONSISTENT HASHING - HOUR 26")
    print("=" * 60)
    
    print("\n[1] The Problem: Simple Hash Modulo")
    print("    hash(key) % 4 -> changing to % 5 remaps ALL keys!")
    print("    Result: Cache miss avalanche")
    
    print("\n[2] The Solution: Consistent Hashing")
    print("    Hash keys AND servers to same circle")
    print("    Only keys near moved server change (1/N on average)")
    
    print("\n[3] Implementation Demo")
    
    ring = ConsistentHashRing(replicas=10)
    
    print("\n    Adding 3 servers...")
    for node in ["db1", "db2", "db3"]:
        ring.add_node(node)
    
    print(f"    Virtual nodes: {len(ring.ring)}")
    
    # Simulate distribution
    print("\n[4] Simulating 1000 guilds...")
    guilds = [f"guild_{i:04d}" for i in range(1000)]
    
    distribution = {"db1": 0, "db2": 0, "db3": 0}
    for guild in guilds:
        node = ring.get_node(guild)
        distribution[node] += 1
    
    print("\n    Distribution:")
    for node, count in distribution.items():
        pct = count / 1000 * 100
        print(f"      {node}: {count} guilds ({pct:.1f}%)")
    
    # Add new server
    print("\n[5] Adding db4 server...")
    old_mapping = {g: ring.get_node(g) for g in guilds}
    ring.add_node("db4")
    new_mapping = {g: ring.get_node(g) for g in guilds}
    
    changed = sum(1 for g in guilds if old_mapping[g] != new_mapping[g])
    print(f"    Keys that changed: {changed} / 1000 ({changed/10:.1f}%)")
    print(f"    -> Only ~25% vs 100% with simple hash!")
    
    print("\n[6] For CommunityPulse")
    print("    Current: Single SQLite database")
    print("    Future: Multi-shard with consistent hashing")
    print("    guild_id -> hash -> server")
    
    print("\n" + "=" * 60)
    print("CONSISTENT HASHING IMPLEMENTED")
    print("=" * 60)


if __name__ == "__main__":
    demo()
