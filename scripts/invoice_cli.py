#!/usr/bin/env python3
"""
Invoice CLI - Easy invoice generation from command line
Usage: invoice_cli.py --client "Acme Corp" --item "AI Services" --amount 150
"""

import argparse
import json
import os
import sys
from pathlib import Path

# Import from stripe_invoice.py
from stripe_invoice import InvoiceGenerator

def main():
    parser = argparse.ArgumentParser(
        description="Generate professional HTML invoices",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --client "Acme Corp" --item "AI Services" --amount 150
  %(prog)s --client "Client Name" --item "Dev" --amount 500 --qty 2 --note "Due in 30 days"
  %(prog)s --interactive  # Interactive mode
        """
    )
    
    parser.add_argument("--client", "-c", help="Client name")
    parser.add_argument("--item", "-i", help="Item description")
    parser.add_argument("--amount", "-a", type=float, help="Unit price")
    parser.add_argument("--qty", "-q", type=int, default=1, help="Quantity (default: 1)")
    parser.add_argument("--note", "-n", help="Invoice note")
    parser.add_argument("--mode", "-m", choices=["demo", "test", "live"], default="demo",
                       help="Stripe mode (default: demo)")
    parser.add_argument("--output", "-o", help="Output filename")
    parser.add_argument("--interactive", action="store_true", help="Interactive mode")
    parser.add_argument("--json", action="store_true", help="Output JSON only")
    
    args = parser.parse_args()
    
    # Interactive mode
    if args.interactive or (not args.client and not args.item):
        print("⭐ Saori Invoice Generator")
        print("-" * 40)
        args.client = input("Client name: ").strip() or "Client"
        args.item = input("Item description: ").strip() or "Services"
        
        try:
            amount_input = input("Amount ($): ").strip()
            args.amount = float(amount_input) if amount_input else 100.0
        except ValueError:
            args.amount = 100.0
            
        try:
            qty_input = input("Quantity: ").strip()
            args.qty = int(qty_input) if qty_input else 1
        except ValueError:
            args.qty = 1
            
        args.note = input("Note (optional): ").strip()
        
        print(f"\nMode: {'LIVE' if args.mode == 'live' else args.mode.upper()}")
        confirm = input("Generate invoice? [Y/n]: ").strip().lower()
        if confirm and confirm not in ('y', 'yes'):
            print("Cancelled.")
            sys.exit(0)
    
    # Validate required args
    if not args.client:
        parser.error("--client is required (or use --interactive)")
    if not args.item:
        parser.error("--item is required (or use --interactive)")
    if not args.amount:
        parser.error("--amount is required (or use --interactive)")
    
    # Generate invoice
    generator = InvoiceGenerator(mode=args.mode)
    
    line_items = [{
        "description": args.item,
        "quantity": args.qty,
        "amount": args.amount
    }]
    
    html = generator.generate_invoice(
        client_name=args.client,
        line_items=line_items,
        note=args.note or ""
    )
    
    filepath = generator.save_invoice(html, args.output)
    
    total = args.amount * args.qty
    
    result = {
        "status": "success",
        "client": args.client,
        "total": total,
        "mode": args.mode,
        "path": str(filepath),
        "filename": filepath.name
    }
    
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"\n✅ Invoice generated!")
        print(f"   Client: {args.client}")
        print(f"   Total:  ${total:.2f}")
        print(f"   Mode:   {args.mode.upper()}")
        print(f"   File:   {filepath}")
        
        # Copy command for easy viewing
        print(f"\n   To view: file://{filepath}")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
