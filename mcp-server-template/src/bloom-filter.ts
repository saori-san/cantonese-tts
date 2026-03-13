/**
 * Bloom Filter Implementation
 * 
 * Space-efficient probabilistic membership testing.
 * False positives possible, false negatives never.
 * 
 * Based on Hour 30 research: <10 bits/element for 1% false positive rate.
 */

import { createHash } from "crypto";

export interface BloomFilterOptions {
  expectedItems: number;
  falsePositiveRate: number; // e.g., 0.01 for 1%
}

export class BloomFilter {
  private bits: Uint8Array;
  private bitCount: number;
  private hashCount: number;
  private itemCount: number = 0;

  constructor(options: BloomFilterOptions) {
    const { expectedItems, falsePositiveRate } = options;
    
    // Calculate optimal bit array size: m = -n * ln(ε) / (ln 2)²
    this.bitCount = Math.ceil(
      -(expectedItems * Math.log(falsePositiveRate)) / Math.pow(Math.log(2), 2)
    );
    
    // Calculate optimal hash count: k = (m/n) * ln(2)
    this.hashCount = Math.ceil((this.bitCount / expectedItems) * Math.log(2));
    
    // Use Uint8Array for compact bit storage
    const byteCount = Math.ceil(this.bitCount / 8);
    this.bits = new Uint8Array(byteCount);
  }

  /**
   * Add an element to the filter
   */
  add(item: string): void {
    const positions = this.getHashPositions(item);
    for (const pos of positions) {
      this.setBit(pos);
    }
    this.itemCount++;
  }

  /**
   * Check if item might be in the set
   * Returns: true = "possibly in set" (check actual storage)
   *          false = "definitely not in set" (skip lookup)
   */
  mightContain(item: string): boolean {
    const positions = this.getHashPositions(item);
    for (const pos of positions) {
      if (!this.getBit(pos)) {
        return false; // Definite NO
      }
    }
    return true; // Maybe YES (possible false positive)
  }

  /**
   * Get estimated false positive rate based on current fill
   */
  getCurrentFalsePositiveRate(): number {
    // P = (1 - e^(-kn/m))^k
    const fillRatio = this.itemCount / this.bitCount;
    return Math.pow(1 - Math.exp(-this.hashCount * fillRatio), this.hashCount);
  }

  /**
   * Get memory usage in bytes
   */
  getMemoryUsage(): number {
    return this.bits.length;
  }

  /**
   * Get filter statistics
   */
  getStats(): {
    bitCount: number;
    hashCount: number;
    itemCount: number;
    memoryBytes: number;
    fillRatio: number;
    estimatedFalsePositiveRate: number;
  } {
    return {
      bitCount: this.bitCount,
      hashCount: this.hashCount,
      itemCount: this.itemCount,
      memoryBytes: this.getMemoryUsage(),
      fillRatio: this.itemCount / this.bitCount,
      estimatedFalsePositiveRate: this.getCurrentFalsePositiveRate(),
    };
  }

  /**
   * Create hash positions using double hashing technique
   * Generates k different hashes from 2 base hashes
   */
  private getHashPositions(item: string): number[] {
    const h1 = this.hash(item, 0);
    const h2 = this.hash(item, 1);
    
    const positions: number[] = [];
    for (let i = 0; i < this.hashCount; i++) {
      // Double hashing: gi(x) = (h1(x) + i * h2(x)) % m
      const pos = (h1 + i * h2) % this.bitCount;
      positions.push(Math.abs(pos));
    }
    return positions;
  }

  /**
   * Generate stable hash using SHA256
   */
  private hash(item: string, seed: number): number {
    const hash = createHash("sha256");
    hash.update(item + seed.toString());
    return parseInt(hash.digest("hex").slice(0, 8), 16);
  }

  private setBit(position: number): void {
    const bytePos = Math.floor(position / 8);
    const bitPos = position % 8;
    this.bits[bytePos] |= 1 << bitPos;
  }

  private getBit(position: number): boolean {
    const bytePos = Math.floor(position / 8);
    const bitPos = position % 8;
    return (this.bits[bytePos] & (1 << bitPos)) !== 0;
  }
}

/**
 * Factory for common use cases
 */
export const BloomFilterPresets = {
  // For ~1M items, 1% error: ~1.2MB
  emailList: () => new BloomFilter({ expectedItems: 1000000, falsePositiveRate: 0.01 }),
  
  // For ~10K items, 0.1% error: ~18KB
  usernameCache: () => new BloomFilter({ expectedItems: 10000, falsePositiveRate: 0.001 }),
  
  // For ~100K URLs, 1% error: ~120KB
  urlBlacklist: () => new BloomFilter({ expectedItems: 100000, falsePositiveRate: 0.01 }),
};
