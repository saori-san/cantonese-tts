#!/usr/bin/env python3
"""
GitHub Triage Service - Invoice Generator
Generates professional invoices for clients
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional


class InvoiceGenerator:
    """GitHub Triage Service Invoice Generator"""
    
    def __init__(self):
        self.output_dir = Path.home() / ".openclaw/workspace/services/invoices"
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def load_client_config(self, client_name: str) -> Optional[dict]:
        """Load client configuration."""
        config_file = Path.home() / f".openclaw/workspace/services/{client_name}_config.json"
        if not config_file.exists():
            print(f"Error: No config found for {client_name}")
            print(f"Run: python3 services/onboarding.py {client_name} <repos>")
            return None
        
        with open(config_file) as f:
            return json.load(f)
    
    def calculate_amount(self, tier: str, repo_count: int) -> dict:
        """Calculate invoice amount based on tier and repo count."""
        pricing = {
            'starter': {'base': 200, 'per_repo': 0, 'max_repos': 1},
            'team': {'base': 450, 'per_repo': 0, 'max_repos': 3},
            'enterprise': {'base': 1200, 'per_repo': 120, 'max_repos': 10}
        }
        
        tier_config = pricing.get(tier, pricing['starter'])
        
        if repo_count <= tier_config['max_repos']:
            amount = tier_config['base']
        else:
            extra_repos = repo_count - tier_config['max_repos']
            amount = tier_config['base'] + (extra_repos * tier_config['per_repo'])
        
        return {
            'tier': tier,
            'repos': repo_count,
            'base': tier_config['base'],
            'extra': extra_repos * tier_config['per_repo'] if repo_count > tier_config['max_repos'] else 0,
            'total': amount
        }
    
    def generate_invoice(self, client_name: str, month: str = None, year: int = None) -> Path:
        """Generate invoice for client."""
        config = self.load_client_config(client_name)
        if not config:
            return None
        
        # Determine billing period
        now = datetime.now()
        bill_month = month or now.strftime("%B")
        bill_year = year or now.year
        
        # Calculate amount
        repo_count = len(config.get('repos', []))
        tier = config.get('tier', 'starter')
        calc = self.calculate_amount(tier, repo_count)
        
        # Generate invoice number - FIX: Removed unnecessary :s format
        month_str = now.strftime('%m')
        invoice_num = f"INV-{bill_year}-{client_name.upper()}-{month_str}"
        
        # Due date (15 days)
        due_date = (now + timedelta(days=15)).strftime("%Y-%m-%d")
        
        # Build invoice content
        lines = []
        lines.append("=" * 60)
        lines.append("INVOICE")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"Invoice #: {invoice_num}")
        lines.append(f"Date: {now.strftime('%Y-%m-%d')}")
        lines.append(f"Due Date: {due_date}")
        lines.append("")
        lines.append("BILL TO:")
        lines.append(f"  Client: {client_name}")
        lines.append(f"  Tier: {tier.capitalize()}")
        lines.append(f"  Repositories: {repo_count}")
        lines.append("")
        lines.append("=" * 60)
        lines.append("SERVICE DESCRIPTION")
        lines.append("=" * 60)
        lines.append("")
        
        # Service descriptions
        lines.append(f"GitHub Triage Service - {bill_month} {bill_year}")
        lines.append("")
        lines.append("Included:")
        lines.append(f"  • Daily issue triage for {repo_count} repositories")
        lines.append(f"  • Daily PR status reports")
        lines.append(f"  • Weekly batch summary reports")
        lines.append(f"  • Priority scoring (P0-P3)")
        lines.append(f"  • Stale PR detection")
        lines.append("")
        
        # Pricing breakdown
        lines.append("=" * 60)
        lines.append("PRICING BREAKDOWN")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"  {'Base Package (' + tier.capitalize() + ')':<40} ${calc['base']:>6}")
        
        if calc['extra'] > 0:
            tier_max = {'starter': 1, 'team': 3, 'enterprise': 10}.get(tier, 1)
            extra_repos = repo_count - tier_max
            lines.append(f"  {'Extra Repositories (' + str(extra_repos) + ')':<40} ${calc['extra']:>6}")
        
        lines.append("-" * 60)
        lines.append(f"  {'TOTAL':<40} ${calc['total']:>6}")
        lines.append("")
        
        # Payment info
        lines.append("=" * 60)
        lines.append("PAYMENT INFORMATION")
        lines.append("=" * 60)
        lines.append("")
        lines.append("Payment Methods:")
        lines.append("  • Bank Transfer (Contact for details)")
        lines.append("  • PayPal: paypal@example.com")
        lines.append("  • Crypto: (Contact for wallet address)")
        lines.append("")
        lines.append("Please pay by the due date. Late payments subject to 5% fee.")
        lines.append("")
        lines.append("=" * 60)
        lines.append("Thank you for your business!")
        lines.append("=" * 60)
        lines.append("")
        lines.append("GitHub Triage Service")
        lines.append("Questions? Contact your account manager")
        
        # Save invoice
        invoice_file = self.output_dir / f"{client_name}_{bill_year}-{month_str}_invoice.txt"
        invoice_content = "\n".join(lines)
        invoice_file.write_text(invoice_content)
        
        return invoice_file


def main():
    if len(sys.argv) < 2:
        print("GitHub Triage Service - Invoice Generator")
        print("Usage: invoice_generator.py <client_name> [month] [year]")
        print("Example: invoice_generator.py acme-corp")
        print("         invoice_generator.py acme-corp March 2026")
        sys.exit(1)
    
    client_name = sys.argv[1]
    month = sys.argv[2] if len(sys.argv) > 2 else None
    year = int(sys.argv[3]) if len(sys.argv) > 3 else None
    
    generator = InvoiceGenerator()
    invoice_file = generator.generate_invoice(client_name, month, year)
    
    if invoice_file:
        print(f"✅ Invoice generated: {invoice_file}")
        print("\n--- Invoice Preview ---\n")
        print(invoice_file.read_text())
    else:
        print("❌ Failed to generate invoice")
        sys.exit(1)


if __name__ == "__main__":
    main()
