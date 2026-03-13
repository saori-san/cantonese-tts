#!/usr/bin/env python3
"""
Pricing Experiments Framework for CommunityPulse
A/B testing to optimize revenue
"""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

class PricingExperiment:
    """Simple A/B testing for pricing"""
    
    def __init__(self, storage_path="pricing_experiments.json"):
        self.path = Path(storage_path)
        self.data = {"experiments": {}, "users": {}}
        self._load()
    
    def _load(self):
        if self.path.exists():
            with open(self.path) as f:
                self.data = json.load(f)
    
    def _save(self):
        with open(self.path, "w") as f:
            json.dump(self.data, f, indent=2)
    
    def create(self, name, variants, split_days):
        """Create new experiment"""
        exp_id = f"exp_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.data["experiments"][exp_id] = {
            "name": name,
            "variants": variants,
            "split": [1.0/len(variants)] * len(variants),
            "start": datetime.now().isoformat(),
            "end": (datetime.now() + timedelta(days=split_days)).isoformat(),
            "status": "running",
            "metrics": {v: {"views": 0, "conv": 0, "revenue": 0} for v in variants}
        }
        self._save()
        return exp_id
    
    def assign(self, exp_id, user_id):
        """Assign user to variant"""
        key = f"{exp_id}:{user_id}"
        if key in self.data["users"]:
            return self.data["users"][key]
        
        exp = self.data["experiments"][exp_id]
        variants = exp["variants"]
        # Hash-based assignment
        idx = hash(user_id) % len(variants)
        variant = variants[idx]
        self.data["users"][key] = variant
        self._save()
        return variant
    
    def track(self, exp_id, variant, event, value=1):
        """Track event"""
        exp = self.data["experiments"][exp_id]
        if variant in exp["metrics"]:
            exp["metrics"][variant][event] = exp["metrics"][variant].get(event, 0) + value
            self._save()
    
    def results(self, exp_id):
        """Get results"""
        exp = self.data["experiments"][exp_id]
        variants = exp["variants"]
        metrics = exp["metrics"]
        
        # Prices
        prices = {"control": 9, "bold_19": 19, "annual": 9}
        
        results = {}
        for v in variants:
            m = metrics[v]
            views = m.get("views", 1)
            conv = m.get("conv", 0)
            rev = m.get("revenue", 0)
            
            results[v] = {
                "price": prices.get(v, 9),
                "users": views,
                "conversions": conv,
                "conversion_rate": round(conv / views * 100, 2),
                "revenue": rev,
                "arpu": round(rev / views, 2)
            }
        return results


def run_simulation():
    """Simulate pricing A/B test"""
    print("=" * 60)
    print("COMMUNITYPULSE PRICING EXPERIMENT - HOUR 17")
    print("=" * 60)
    
    # Clean test file
    test_path = Path("/tmp/test_exp.json")
    if test_path.exists():
        test_path.unlink()
    
    engine = PricingExperiment(str(test_path))
    
    # Create experiment: $9 vs $19 vs Annual focus
    exp_id = engine.create(
        name="PRO Pricing Test",
        variants=["control", "bold_19", "annual"],
        split_days=14
    )
    print(f"\n[1] Created experiment: {exp_id}")
    print(f"    Variants: Control ($9) vs Bold ($19) vs Annual ($9)")
    
    # Simulate 1000 users with price elasticity
    print(f"\n[2] Simulating 1000 users with price elasticity...")
    
    for i in range(1000):
        user_id = f"user_{i:04d}"
        variant = engine.assign(exp_id, user_id)
        
        # Price elasticity: higher price = lower conversion
        if variant == "control":
            price = 9
            conv_rate = 0.12
        elif variant == "bold_19":
            price = 19
            conv_rate = 0.06
        elif variant == "annual":
            price = 9
            conv_rate = 0.10
        
        engine.track(exp_id, variant, "views")
        
        # Convert?
        if random.random() < conv_rate:
            engine.track(exp_id, variant, "conv")
            if variant == "annual" and random.random() < 0.35:
                engine.track(exp_id, variant, "revenue", 72)
            else:
                engine.track(exp_id, variant, "revenue", price)
    
    # Results
    results = engine.results(exp_id)
    
    print(f"\n[3] RESULTS:")
    print(f"\n{'Variant':<15} {'Price':<8} {'Users':<8} {'Conv %':<10} {'Revenue':<12} {'ARPU':<10}")
    print("-" * 70)
    
    total_rev = 0
    best_arpu = 0
    winner = None
    
    for v, r in sorted(results.items()):
        print(f"{v:<15} ${r['price']:<7} {r['users']:<8} {r['conversion_rate']:>6}%  ${r['revenue']:<11,} ${r['arpu']:<9}")
        total_rev += r['revenue']
        if r['arpu'] > best_arpu:
            best_arpu = r['arpu']
            winner = v
    
    print("-" * 70)
    print(f"{'TOTAL':<15} {'':<8} {'1000':<8} {'':<10} ${total_rev:<11,.0f}")
    
    print(f"\n[4] ANALYSIS:")
    control_arpu = results['control']['arpu']
    winner_arpu = results[winner]['arpu']
    lift = ((winner_arpu / control_arpu) - 1) * 100
    
    print(f"    Winner: {winner.upper()} (ARPU ${winner_arpu})")
    print(f"    Lift vs Control: +{lift:.0f}% revenue per user")
    
    # Annual projection
    monthly_users = 1000
    projected = winner_arpu * monthly_users
    print(f"    Projected MRR: ${projected:,.0f}/month")
    
    # Comparison
    print(f"\n    vs Current ($9): ${control_arpu * monthly_users:,.0f}/month")
    mrr_lift = projected - (control_arpu * monthly_users)
    print(f"    MRR Increase: +${mrr_lift:,.0f}/month")
    
    print(f"\n[5] NEXT STEPS:")
    print(f"    • Run this test with real users")
    print(f"    • Monitor statistical significance")
    print(f"    • If {winner} wins, roll out to 100%")
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    run_simulation()
