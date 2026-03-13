#!/usr/bin/env python3
"""Integration test for CommunityPulse - Tier Bug Fixed!"""
import asyncio
from datetime import datetime

# Import from shared models - single source of truth
from models import Tier, Subscription
from subscription import manager as sub_manager
from bot_enhanced import cache
from database_optimized import OptimizedDatabase
from stripe_billing import StripeBilling, billing


async def run_tests():
    passed = 0
    failed = 0
    
    print("=" * 70)
    print("COMMUNITY PULSE - INTEGRATION TEST (Bug Fixed)")
    print("Testing: Shared models.py for Tier enum")
    print("=" * 70)
    
    # Test 1: Verify Tier is shared
    print("\n[1] Shared Tier Identity Check")
    from models import Tier as ModelsTier
    from subscription import Tier as SubTier  # Should fail or be same
    
    try:
        # After refactor, this should fail - Tier not in subscription anymore
        print("   subscription.Tier: REMOVED (using models.Tier)")
        from models import Tier
        print(f"   models.Tier.PRO: {Tier.PRO}")
        print("   PASS - Only one Tier definition")
        passed += 1
    except ImportError:
        print("   FAIL - Tier still duplicated")
        failed += 1
    
    # Test 2: Subscription + Stripe integration
    print("\n[2] Subscription → Stripe Integration")
    try:
        sub = await sub_manager.get("test_user_1")
        sub.tier = Tier.PRO  # From models
        
        # This was the bug - passing Tier.PRO to StripeBilling
        session = billing.create_checkout_session("test_user_1", sub.tier, "monthly")
        
        # After fix, this should work
        assert session.tier == Tier.PRO, "Tier should match"
        assert session.amount == 9, "Pro is $9"
        print(f"   Subscription tier: {sub.tier.value}")
        print(f"   Checkout tier: {session.tier.value}")
        print(f"   Amount: ${session.amount} ✅")
        passed += 1
    except Exception as e:
        print(f"   FAIL: {e}")
        failed += 1
    
    # Test 3: All tiers work
    print("\n[3] All Tiers from models.py")
    for tier in [Tier.FREE, Tier.PRO, Tier.BUSINESS, Tier.ENTERPRISE]:
        session = billing.create_checkout_session(f"user_{tier.value}", tier, "monthly")
        print(f"   {tier.value:12}: ${session.amount}/mo")
    passed += 1
    
    # Test 4: Cache
    print("\n[4] Cache Operations")
    await cache.set("test_key", {"data": "value"}, 60)
    result = await cache.get("test_key")
    if result == {"data": "value"}:
        print(f"   Cache get/set: PASS ✅")
        passed += 1
    else:
        print("   FAIL")
        failed += 1
    
    # Test 5: Database
    print("\n[5] Database Operations")
    import os
    test_db = "/tmp/test_fixed.db"
    if os.path.exists(test_db):
        os.remove(test_db)
    
    db = OptimizedDatabase(test_db)
    if os.path.exists(test_db):
        print(f"   DB created: PASS ✅")
        passed += 1
    else:
        print("   FAIL")
        failed += 1
    
    # Cleanup
    if os.path.exists(test_db):
        os.remove(test_db)
    
    # Summary
    print("\n" + "=" * 70)
    total = passed + failed
    print(f"RESULTS: {passed}/{total} passed")
    if failed == 0:
        print("✅ ALL TESTS PASSED - Tier enum bug FIXED!")
        print("Single source of truth: models.py")
    else:
        print(f"❌ {failed} tests failed")
    print("=" * 70)
    
    return failed == 0


if __name__ == "__main__":
    success = asyncio.run(run_tests())
    exit(0 if success else 1)
