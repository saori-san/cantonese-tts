#!/usr/bin/env python3
"""CommunityPulse Referral Program"""
import json
import hashlib
from datetime import datetime
from pathlib import Path

class ReferralProgram:
    """CommunityPulse referral system"""
    
    def __init__(self, storage_path="referrals.json"):
        self.path = Path(storage_path)
        self.data = {"users": {}, "codes": {}, "conversions": []}
        self._load()
    
    def _load(self):
        if self.path.exists():
            with open(self.path) as f:
                self.data = json.load(f)
    
    def _save(self):
        with open(self.path, "w") as f:
            json.dump(self.data, f, indent=2)
    
    def get_code(self, user_id):
        """Get or create referral code"""
        if user_id in self.data["users"]:
            return self.data["users"][user_id]["code"]
        
        code = hashlib.md5(f"{user_id}:cp".encode()).hexdigest()[:8]
        self.data["users"][user_id] = {
            "code": code,
            "referrals_made": 0,
            "credits": 0
        }
        self.data["codes"][code] = user_id
        self._save()
        return code
    
    def signup_with_code(self, new_user, code):
        """New user signs up with referral code"""
        if code not in self.data["codes"]:
            return {"success": False, "error": "Invalid code"}
        
        referrer = self.data["codes"][code]
        if referrer == new_user:
            return {"success": False, "error": "Cannot self-refer"}
        
        # Track pending referral
        self.data["conversions"].append({
            "referrer": referrer,
            "referred": new_user,
            "status": "pending",
            "created": datetime.now().isoformat()
        })
        self._save()
        
        return {
            "success": True,
            "discount": "20% off first month",
            "price": 7.20
        }
    
    def complete_conversion(self, user):
        """Mark referred user as converted after payment"""
        for c in self.data["conversions"]:
            if c["referred"] == user and c["status"] == "pending":
                c["status"] = "converted"
                c["converted_at"] = datetime.now().isoformat()
                
                # Award credit
                referrer = c["referrer"]
                self.data["users"][referrer]["referrals_made"] += 1
                self.data["users"][referrer]["credits"] += 10
                
                self._save()
                return {"credit": 10, "total_credits": self.data["users"][referrer]["credits"]}
        return None
    
    def get_stats(self, user):
        """Get user stats"""
        u = self.data["users"].get(user, {"code": None, "referrals_made": 0, "credits": 0})
        return u


def demo():
    print("=" * 60)
    print("COMMUNITYPULSE REFERRAL PROGRAM - HOUR 21")
    print("=" * 60)
    
    test_path = Path("/tmp/test_referrals.json")
    if test_path.exists():
        test_path.unlink()
    
    program = ReferralProgram(str(test_path))
    
    print("\n[1] Alice gets referral code")
    alice = "user_alice"
    code = program.get_code(alice)
    print(f"    Code: {code}")
    print(f"    URL: communitypulse.io/?ref={code}")
    
    print("\n[2] Bob signs up with referral")
    bob = "user_bob"
    result = program.signup_with_code(bob, code)
    print(f"    Bob gets: {result['discount']}")
    print(f"    First month: ${result['price']} (was $9)")
    
    print("\n[3] Bob pays for first month")
    result = program.complete_conversion(bob)
    print(f"    Alice gets: ${result['credit']} credit")
    print(f"    Alice's credits: ${result['total_credits']}")
    
    print("\n[4] Carol also refers friends")
    carol = "user_carol"
    carol_code = program.get_code(carol)
    for friend in ["friend_1", "friend_2", "friend_3"]:
        program.signup_with_code(friend, carol_code)
        program.complete_conversion(friend)
    
    print(f"\n[5] Final stats")
    print(f"    Alice: {program.get_stats(alice)['referrals_made']} referrals, ${program.get_stats(alice)['credits']} credits")
    print(f"    Carol: {program.get_stats(carol)['referrals_made']} referrals, ${program.get_stats(carol)['credits']} credits")
    
    print("\n" + "=" * 60)
    print("REFERRAL PROGRAM WORKING")
    print("=" * 60)
    print("\nRevenue Model:")
    print("  • 3 Carol referrals: +3 new paid users")
    print("  • Cost: $30 in credits")
    print("  • Expected LTV: $27/user × 3 = $81")
    print("  • Net: +$51 (after credit costs)")
    print("\n  ✅ Positive unit economics!")


if __name__ == "__main__":
    demo()
