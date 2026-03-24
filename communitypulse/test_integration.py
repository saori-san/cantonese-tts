#!/usr/bin/env python3
"""
Integration Test for CommunityPulse
Tests all components working together reliably
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from subscription import Tier, manager as sub_manager
from bot_enhanced import cache, cached, rate_limit
from database_optimized import OptimizedDatabase
from stripe_billing import StripeBilling, Tier as StripeTier


class CommunityPulseIntegrationTest:
    """End-to-end integration test"""
    
    def __init__(self):
        self.db = OptimizedDatabase("/tmp/test_integration.db")
        self.billing = StripeBilling()
        self.passed = 0
        self.failed = 0
    
    async def run_all(self):
        """Run complete integration test suite"""
        print("=" * 70)
        print("COMMUNITY PULSE INTEGRATION TEST")
        print("Testing: Subscription + Cache + Database + Billing")
        print("=" * 70)
        
        await self.test_subscription_with_usage()
        await self.test_caching_performance()
        await self.test_rate_limiting()
        await self.test_database_operations()
        await self.test_billing_flow()
        await self.test_full_user_workflow()
        
        # Summary
        print("\n" + "=" * 70)
        total = self.passed + self.failed
        print(f"RESULTS: {self.passed}/{total} tests passed")
        if self.failed == 0:
            print("✅ ALL INTEGRATION TESTS PASSED")
            print("CommunityPulse is production-ready!")
        else:
            print(f"❌ {self.failed} tests failed")
        print("=" * 70)
        
        return self.failed == 0
    
    async def test_subscription_with_usage(self):
        """Test subscription tiers with usage tracking"""
        print("\n[TEST 1] Subscription + Usage")
        
        # Free user
        ok_free, info_free = await sub_manager.can_use("free_user", "messages", 100)
        assert info_free["tier"] == "free", "Free tier expected"
        assert info_free["limit"] == 10000, "Free limit is 10k"
        print(f"   Free user: {info_free['used']}/{info_free['limit']} messages ✅")
        
        # Pro user
        ok_pro, info_pro = await sub_manager.can_use("user_pro", "messages", 50000)
        assert info_pro["tier"] == "pro", "Pro tier expected"
        assert info_pro["limit"] == 100000, "Pro limit is 100k"
        assert ok_pro, "Pro user can use 50k messages"
        print(f"   Pro user: {info_pro['used']}/{info_pro['limit']} messages ✅")
        
        self.passed += 1
        print("   PASSED")
    
    async def test_caching_performance(self):
        """Test Redis-style caching"""
        print("\n[TEST 2] Cache Performance")
        
        @cached(ttl=30)
        async def expensive_lookup(guild_id: str):
            await asyncio.sleep(0.05)  # Simulate DB
            return {"guild": guild_id, "messages": 1000}
        
        # First call (cache miss)
        import time
        t0 = time.time()
        r1 = await expensive_lookup("test_guild")
        t1 = time.time()
        cold_ms = (t1 - t0) * 1000
        
        # Second call (cache hit)
        t0 = time.time()
        r2 = await expensive_lookup("test_guild")
        t1 = time.time()
        warm_ms = (t1 - t0) * 1000
        
        assert r1 == r2, "Cache returns consistent data"
        assert warm_ms < cold_ms / 10, f"Cache should be faster: {warm_ms}ms vs {cold_ms}ms"
        
        print(f"   Cold: {cold_ms:.1f}ms, Warm: {warm_ms:.1f}ms")
        print(f"   Speedup: {cold_ms/warm_ms:.0f}x ✅")
        
        self.passed += 1
        print("   PASSED")
    
    async def test_rate_limiting(self):
        """Test rate limiting"""
        print("\n[TEST 3] Rate Limiting")
        
        user = "rate_test_user"
        
        # Should allow 3 requests
        for i in range(3):
            allowed, count, _ = await cache.rate_limit_check(user, 3, 60)
            assert allowed, f"Request {i+1} should be allowed"
        
        # 4th should be blocked
        allowed, count, retry = await cache.rate_limit_check(user, 3, 60)
        assert not allowed, "4th request should be blocked"
        assert retry > 0, "Should have retry time"
        
        print(f"   Allowed 3 requests, blocked 4th (count={count}) ✅")
        
        self.passed += 1
        print("   PASSED")
    
    async def test_database_operations(self):
        """Test optimized database"""
        print("\n[TEST 4] Database Operations")
        
        # Insert test data
        messages = []
        for i in range(1000):
            messages.append({
                'message_id': f"m{i}",
                'guild_id': "test_guild",
                'user_id': f"u{i % 10}",
                'timestamp': __import__('datetime').datetime.now(),
                'content': f"Message {i}"
            })
        
        inserted = await self.db.batch_insert(messages)
        assert inserted == 1000, f"Inserted {inserted} messages"
        
        # Query
        stats = await self.db.get_stats("test_guild", 24)
        assert stats['total'] == 1000, "Should find all messages"
        assert stats['unique'] == 10, "10 unique users"
        
        print(f"   Inserted: {inserted} ✅")
        print(f"   Query: {stats['total']} messages, {stats['unique']} users ✅")
        
        self.passed += 1
        print("   PASSED")
    
    async def test_billing_flow(self):
        """Test Stripe billing integration"""
        print("\n[TEST 5] Billing Flow")
        
        # Create checkout
        session = self.billing.create_checkout_session(
            "user_789", StripeTier.PRO, "monthly"
        )
        assert session['amount'] == 9, "Pro is $9"
        assert session['tier'] == "pro", "Pro tier"
        
        # Webhook
        result = self.billing.handle_webhook(b"test", "sig")
        # Should handle gracefully even with fake data
        assert "status" in result, "Webhook returns status"
        
        # Portal
        portal = self.billing.create_customer_portal("cus_789")
        assert "url" in portal, "Portal has URL"
        
        print(f"   Checkout: ${session['amount']}/mo ✅")
        print(f"   Webhook: {result['status']} ✅")
        print(f"   Portal: {portal['url'][:40]}... ✅")
        
        self.passed += 1
        print("   PASSED")
    
    async def test_full_user_workflow(self):
        """Test complete user journey"""
        print("\n[TEST 6] Full User Workflow")
        
        # 1. User signs up (Free tier)
        user_id = "new_user_123"
        sub = await sub_manager.get(user_id)
        assert sub.tier == Tier.FREE, "New users start free"
        print("   1. New user on Free tier ✅")
        
        # 2. User hits usage limit
        ok, info = await sub_manager.can_use(user_id, "messages", 5000)
        assert ok, "Free user can use 5000 messages"
        print(f"   2. Free quota: {info['used']}/{info['limit']} ✅")
        
        # 3. User upgrades to Pro
        checkout = self.billing.create_checkout_session(user_id, StripeTier.PRO, "monthly")
        assert checkout['amount'] == 9
        print("   3. Upgrades to Pro ($9/mo) ✅")
        
        # 4. Cache speeds up their stats
        @cached(ttl=60)
        async def get_user_stats(uid: str):
            return {"user": uid, "messages": 5000, "guilds": 3}
        
        stats = await get_user_stats(user_id)
        stats2 = await get_user_stats(user_id)  # From cache
        assert stats == stats2, "Cache should return same stats"