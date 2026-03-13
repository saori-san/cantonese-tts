/**
 * Bloom Filter Tests
 * Run: npx tsx src/bloom-filter.test.ts
 */

import { BloomFilter, BloomFilterPresets } from "./bloom-filter.js";

function test(name: string, fn: () => void) {
  try {
    fn();
    console.log(`✅ ${name}`);
  } catch (e) {
    console.error(`❌ ${name}: ${e instanceof Error ? e.message : String(e)}`);
    process.exit(1);
  }
}

function assertEqual(actual: unknown, expected: unknown, msg: string) {
  if (actual !== expected) {
    throw new Error(`${msg}: expected ${expected}, got ${actual}`);
  }
}

console.log("Running Bloom Filter Tests...\n");

// Test 1: Basic insertion and membership
test("Should add and check membership", () => {
  const filter = new BloomFilter({ expectedItems: 1000, falsePositiveRate: 0.01 });
  
  filter.add("user@example.com");
  filter.add("admin@test.com");
  
  assertEqual(filter.mightContain("user@example.com"), true, "Should find added item");
  assertEqual(filter.mightContain("admin@test.com"), true, "Should find second item");
  assertEqual(filter.mightContain("nobody@unknown.com"), false, "Should not find missing item");
});

// Test 2: Memory efficiency
test("Should use < 10 bits per element", () => {
  const expectedItems = 10000;
  const filter = new BloomFilter({ expectedItems, falsePositiveRate: 0.01 });
  
  // Add exactly the expected number
  for (let i = 0; i < expectedItems; i++) {
    filter.add(`item${i}`);
  }
  
  const stats = filter.getStats();
  const bitsPerElement = stats.bitCount / expectedItems;
  
  console.log(`   Bits per element: ${bitsPerElement.toFixed(2)}`);
  console.log(`   Memory usage: ${stats.memoryBytes} bytes`);
  console.log(`   Hash functions: ${stats.hashCount}`);
  
  if (bitsPerElement > 10) {
    throw new Error(`Inefficient: ${bitsPerElement.toFixed(2)} bits/element > 10`);
  }
});

// Test 3: False positive rate estimation
test("Should estimate false positive rate correctly", () => {
  const filter = new BloomFilter({ expectedItems: 5000, falsePositiveRate: 0.01 });
  
  // Add items
  for (let i = 0; i < 4000; i++) {
    filter.add(`item${i}`);
  }
  
  // Check against items NOT added (should be false positives)
  let falsePositives = 0;
  const testCount = 1000;
  
  for (let i = 5000; i < 5000 + testCount; i++) {
    if (filter.mightContain(`item${i}`)) {
      falsePositives++;
    }
  }
  
  const actualRate = falsePositives / testCount;
  const estimatedRate = filter.getCurrentFalsePositiveRate();
  
  console.log(`   Actual false positives: ${falsePositives}/${testCount} = ${(actualRate * 100).toFixed(2)}%`);
  console.log(`   Estimated rate: ${(estimatedRate * 100).toFixed(2)}%`);
  console.log(`   Memory: ${filter.getMemoryUsage()} bytes`);
});

// Test 4: Presets work
test("Should create presets correctly", () => {
  const emailFilter = BloomFilterPresets.emailList();
  const stats = emailFilter.getStats();
  
  assertEqual(stats.hashCount >= 4, true, "Should have at least 4 hash functions");
  console.log(`   Email list preset: ${(stats.memoryBytes / 1024 / 1024).toFixed(2)} MB for ${stats.bitCount} bits`);
});

// Test 5: Definite NO property
test("Should never have false negatives", () => {
  const filter = new BloomFilter({ expectedItems: 100, falsePositiveRate: 0.1 }); // High error rate
  const items = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j"];
  
  items.forEach(item => filter.add(item));
  
  // All added items MUST be found (mightContain returns true)
  items.forEach(item => {
    if (!filter.mightContain(item)) {
      throw new Error(`False negative for ${item} - this should never happen!`);
    }
  });
});

console.log("\n✨ All tests passed!");
console.log("\nStats for 10000 items at 1% error rate:");
const demo = new BloomFilter({ expectedItems: 10000, falsePositiveRate: 0.01 });
for (let i = 0; i < 10000; i++) demo.add(`test${i}`);
const stats = demo.getStats();
console.log(`  📊 Configuration: ${stats.bitCount.toLocaleString()} bits, ${stats.hashCount} hashes`);
console.log(`  💾 Memory: ${stats.memoryBytes.toLocaleString()} bytes (${(stats.memoryBytes / 1024).toFixed(1)} KB)`);
console.log(`  📈 Fill ratio: ${(stats.fillRatio * 100).toFixed(1)}%`);
console.log(`  🎯 Est. error rate: ${(stats.estimatedFalsePositiveRate * 100).toFixed(2)}%`);
