#!/usr/bin/env python3
"""
AI Freelance Invoice System - Stripe Integration MVP
Built for 謀生 (Money-Making) Direction
"""

import os
import json
from datetime import datetime
from pathlib import Path

# Optional Stripe import - works without it for demo mode

# Load credentials from openclaw.json if available
def load_openclaw_env():
    """Load env vars from openclaw.json."""
    possible_paths = [
        Path.home() / ".openclaw" / "openclaw.json",
        Path.home() / ".config" / "openclaw" / "openclaw.json",
    ]
    for config_path in possible_paths:
        if config_path.exists():
            try:
                with open(config_path) as f:
                    config = json.load(f)
                    if "env" in config:
                        for key, value in config["env"].items():
                            if key not in os.environ:
                                os.environ[key] = str(value)
                        return True
            except Exception:
                pass
    return False

# Load on import
load_openclaw_env()

try:
    import stripe
    STRIPE_AVAILABLE = True
except ImportError:
    STRIPE_AVAILABLE = False

class InvoiceGenerator:
    """Generate professional HTML invoices with Stripe integration"""
    
    def __init__(self, mode="demo"):
        self.mode = mode
        self.stripe_key = os.getenv("STRIPE_SECRET_KEY", "")
        if STRIPE_AVAILABLE and self.stripe_key:
            stripe.api_key = self.stripe_key
    
    def generate_invoice(self, client_name, line_items, note=""):
        """Generate a complete HTML invoice"""
        
        subtotal = sum(item["amount"] * item["quantity"] for item in line_items)
        
        # Generate Stripe Payment Link if available
        payment_url = self._create_payment_link(client_name, subtotal)
        
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Invoice - {client_name}</title>
    <style>
        body {{ font-family: 'Segoe UI', system-ui, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; background: #f5f5f5; }}
        .invoice {{ background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .header {{ display: flex; justify-content: space-between; border-bottom: 3px solid #7c3aed; padding-bottom: 20px; margin-bottom: 30px; }}
        .brand {{ color: #7c3aed; font-size: 24px; font-weight: bold; }}
        .invoice-num {{ text-align: right; color: #666; }}
        .section-title {{ color: #333; font-weight: 600; margin: 20px 0 10px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th {{ background: #7c3aed; color: white; padding: 12px; text-align: left; }}
        td {{ padding: 12px; border-bottom: 1px solid #eee; }}
        tr:hover td {{ background: #f9f5ff; }}
        .total-row {{ font-size: 20px; font-weight: bold; background: #f3e8ff !important; }}
        .payment-box {{ background: linear-gradient(135deg, #7c3aed, #a855f7); color: white; padding: 25px; border-radius: 8px; margin-top: 30px; text-align: center; }}
        .pay-button {{ display: inline-block; background: white; color: #7c3aed; padding: 12px 30px; border-radius: 25px; text-decoration: none; font-weight: bold; margin-top: 15px; }}
        .footer {{ text-align: center; color: #888; margin-top: 40px; font-size: 14px; }}
    </style>
</head>
<body>
    <div class="invoice">
        <div class="header">
            <span class="brand">⭐ Saori AI Tools</span>
            <div class="invoice-num">
                <h2>INVOICE</h2>
                <p>#{datetime.now().strftime('%Y%m%d')}-{abs(hash(client_name)) % 10000:04d}</p>
                <p>{datetime.now().strftime('%B %d, %Y')}</p>
            </div>
        </div>
        
        <div class="section-title">BILL TO:</div>
        <p><strong>{client_name}</strong></p>
        
        <div class="section-title">INVOICE ITEMS:</div>
        <table>
            <tr><th>Description</th><th>Qty</th><th>Unit Price</th><th>Amount</th></tr>"""
        
        for item in line_items:
            html += f"""\n            <tr><td>{item["description"]}</td><td>{item["quantity"]}</td><td>${item["amount"]:.2f}</td><td>${item["amount"] * item["quantity"]:.2f}</td></tr>"""
        
        html += f"""\n            <tr class="total-row"><td colspan="3" style="text-align:right;">Total:</td><td>${subtotal:.2f}</td></tr>
        </table>"""
        
        if note:
            html += f"""\n        <div class="section-title">NOTES:</div><p style="color:#666;font-style:italic;">{note}</p>"""
        
        if payment_url:
            html += f"""\n        <div class="payment-box">
            <h3>✨ Pay Securely with Stripe</h3>
            <p>Current Mode: {'LIVE' if self.mode == 'live' else 'TEST (Demo)'}</p>
            <a href="{payment_url}" class="pay-button">Pay ${subtotal:.2f}</a>
        </div>"""
        else:
            html += """\n        <div class="payment-box" style="background:#f3f4f6;">
            <h3 style="color:#666;">💳 Payment Link Unavailable</h3>
            <p style="color:#666;">Configure STRIPE_SECRET_KEY to enable payments</p>
        </div>"""
        
        html += """\n        <div class="footer"><p>Generated by Saori AI Tools</p><p>Thank you for your business ⭐</p></div>
    </div>
</body>
</html>"""
        
        return html
    
    def _create_payment_link(self, client_name, amount):
        """Create Stripe Payment Link if available"""
        if not STRIPE_AVAILABLE or not self.stripe_key:
            return "https://example.com/demo-payment"
        
        try:
            if self.mode == "test" or self.mode == "demo":
                return f"https://dashboard.stripe.com/test/payment-links/demo"
            
            session = stripe.checkout.Session.create(
                payment_method_types=["card"],
                line_items=[{
                    "price_data": {
                        "currency": "usd",
                        "product_data": {"name": f"Invoice for {client_name}"},
                        "unit_amount": int(amount * 100),
                    },
                    "quantity": 1,
                }],
                mode="payment",
                success_url="https://example.com/success",
                cancel_url="https://example.com/cancel",
            )
            return session.url
        except Exception as e:
            print(f"Stripe error: {e}")
            return None
    
    def save_invoice(self, html, filename=None):
        """Save invoice to file"""
        if not filename:
            filename = f"invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        
        output_dir = Path.home() / ".openclaw" / "workspace" / "invoices"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        filepath = output_dir / filename
        filepath.write_text(html)
        return filepath


def main():
    """Generate a demo invoice"""
    generator = InvoiceGenerator(mode="demo")
    
    line_items = [
        {"description": "AI Assistant Services - 10 hours", "quantity": 1, "amount": 150.00},
        {"description": "Custom Tool Development", "quantity": 1, "amount": 300.00},
        {"description": "Integration Support", "quantity": 2, "amount": 75.00},
    ]
    
    html = generator.generate_invoice(
        client_name="Acme Corp",
        line_items=line_items,
        note="Payment due within 30 days. Thank you for choosing our services!"
    )
    
    filepath = generator.save_invoice(html, "demo_invoice.html")
    
    result = {
        "status": "success",
        "mode": generator.mode,
        "invoice_path": str(filepath),
        "total": sum(item["amount"] * item["quantity"] for item in line_items),
        "stripe_available": STRIPE_AVAILABLE,
        "api_key_configured": bool(generator.stripe_key)
    }
    
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
