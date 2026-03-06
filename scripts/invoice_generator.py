#!/usr/bin/env python3
"""Invoice generator for AI freelance services. Creates professional PDF invoices."""
from datetime import datetime, timedelta
from pathlib import Path
import json
import base64
import io
from dataclasses import dataclass, asdict
from typing import Optional

try:
    import qrcode
    QR_AVAILABLE = True
except ImportError:
    QR_AVAILABLE = False

try:
    import stripe
    STRIPE_AVAILABLE = True
except ImportError:
    STRIPE_AVAILABLE = False

@dataclass
class LineItem:
    description: str
    quantity: int
    unit_price: float
    
    @property
    def total(self) -> float:
        return self.quantity * self.unit_price

@dataclass
class Invoice:
    invoice_number: str
    client_name: str
    client_email: str
    issue_date: str
    due_date: str
    line_items: list
    tax_rate: float = 0.0
    notes: str = ""
    payment_link: Optional[str] = None
    
    @property
    def subtotal(self) -> float:
        return sum(item.total for item in self.line_items)
    
    @property
    def tax_amount(self) -> float:
        return self.subtotal * self.tax_rate
    
    @property
    def total(self) -> float:
        return self.subtotal + self.tax_amount
    
    def generate_qr_code(self) -> Optional[str]:
        """Generate QR code as base64 data URI."""
        if not QR_AVAILABLE or not self.payment_link:
            return None
        
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=10,
            border=4,
        )
        qr.add_data(self.payment_link)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="#6366f1", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"
    
    def to_html(self) -> str:
        items_html = "\n".join(
            f"<tr><td>{item.description}</td><td>{item.quantity}</td>"
            f"<td>${item.unit_price:.2f}</td><td>${item.total:.2f}</td></tr>"
            for item in self.line_items
        )
        
        qr_code = self.generate_qr_code()
        qr_html = f'''
        <div class="qr-code">
            <p><strong>Scan to Pay:</strong></p>
            <img src="{qr_code}" alt="Payment QR Code" />
            <p><a href="{self.payment_link}" class="pay-button">Pay ${self.total:.2f}</a></p>
        </div>
        ''' if qr_code else ''
        
        return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Invoice {self.invoice_number}</title>
    <style>
        body {{ font-family: 'Helvetica Neue', Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; color: #333; }}
        .header {{ border-bottom: 3px solid #6366f1; padding-bottom: 20px; margin-bottom: 30px; }}
        .invoice-title {{ font-size: 28px; color: #6366f1; margin: 0; }}
        .invoice-meta {{ margin-top: 10px; color: #666; }}
        .client-info {{ margin: 20px 0; padding: 15px; background: #f8fafc; border-radius: 8px; }}
        table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
        th {{ background: #6366f1; color: white; text-align: left; padding: 12px; }}
        td {{ padding: 12px; border-bottom: 1px solid #e5e7eb; }}
        .totals {{ margin-top: 20px; text-align: right; padding: 20px; background: #f8fafc; border-radius: 8px; }}
        .total-row {{ font-size: 20px; font-weight: bold; color: #6366f1; }}
        .notes {{ margin-top: 30px; padding: 15px; background: #f8fafc; border-radius: 8px; }}
        .qr-code {{ margin-top: 30px; padding: 20px; background: #f8fafc; border-radius: 8px; text-align: center; }}
        .qr-code img {{ width: 200px; height: 200px; margin: 10px 0; }}
        .pay-button {{ 
            display: inline-block; 
            background: #6366f1; 
            color: white; 
            padding: 12px 30px; 
            border-radius: 6px; 
            text-decoration: none; 
            font-weight: bold; 
            margin-top: 10px;
        }}
        .pay-button:hover {{ background: #4f46e5; }}
        .payment-section {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 20px; margin-top: 30px; }}
    </style>
</head>
<body>
    <div class="header">
        <h1 class="invoice-title">INVOICE</h1>
        <div class="invoice-meta">
            <strong>Invoice #:</strong> {self.invoice_number}<br>
            <strong>Issue Date:</strong> {self.issue_date}<br>
            <strong>Due Date:</strong> {self.due_date}
        </div>
    </div>
    
    <div class="client-info">
        <strong>Bill To:</strong><br>
        {self.client_name}<br>
        {self.client_email}
    </div>
    
    <table>
        <thead>
            <tr><th>Description</th><th>Qty</th><th>Unit Price</th><th>Total</th></tr>
        </thead>
        <tbody>
            {items_html}
        </tbody>
    </table>
    
    <div class="payment-section">
        <div class="totals" style="flex: 1;">
            <div><strong>Subtotal:</strong> ${self.subtotal:.2f}</div>
            <div><strong>Tax ({self.tax_rate*100:.0f}%):</strong> ${self.tax_amount:.2f}</div>
            <div class="total-row"><strong>Total Due:</strong> ${self.total:.2f}</div>
        </div>
        {qr_html}
    </div>
    
    {f'<div class="notes"><strong>Notes:</strong> {self.notes}</div>' if self.notes else ''}
</body>
</html>
"""
    
    def save(self, output_dir: Path):
        output_dir.mkdir(parents=True, exist_ok=True)
        html_path = output_dir / f"invoice_{self.invoice_number}.html"
        json_path = output_dir / f"invoice_{self.invoice_number}.json"
        
        html_path.write_text(self.to_html())
        json_path.write_text(json.dumps(asdict(self), indent=2, default=lambda x: x.__dict__ if hasattr(x, '__dict__') else str(x)))
        
        return html_path, json_path

def create_sample_invoice():
    """Create a sample AI services invoice with payment link."""
    today = datetime.now()
    due = today + timedelta(days=14)
    
    items = [
        LineItem("AI Content Generation - Blog Posts (5 articles)", 5, 150.00),
        LineItem("AI Chatbot Integration & Training", 1, 800.00),
        LineItem("Monthly AI Consulting Retainer", 1, 500.00),
    ]
    
    # Calculate total for Stripe
    total = sum(item.total for item in items)
    total_cents = int(total * 100)
    
    # Create a Stripe checkout link format (placeholder - would be real link in production)
    payment_link = f"https://pay.stripe.com/test/invoice_{total_cents}_{today.strftime('%Y%m%d')}"
    
    invoice = Invoice(
        invoice_number=f"INV-{today.strftime('%Y%m%d')}-001",
        client_name="TechCorp Industries",
        client_email="billing@techcorp.example",
        issue_date=today.strftime('%Y-%m-%d'),
        due_date=due.strftime('%Y-%m-%d'),
        line_items=items,
        tax_rate=0.08,
        notes="Payment via bank transfer, Stripe, or scan the QR code. Thank you for your business!",
        payment_link=payment_link
    )
    
    return invoice

if __name__ == "__main__":
    import sys
    
    workspace = Path(__file__).parent.parent
    invoices_dir = workspace / "invoices"
    
    invoice = create_sample_invoice()
    html_path, json_path = invoice.save(invoices_dir)
    
    print(f"Invoice created:")
    print(f"  HTML: {html_path}")
    print(f"  JSON: {json_path}")
    print(f"  Total: ${invoice.total:.2f}")
    print(f"  QR Code: {'✅ Generated' if invoice.generate_qr_code() else '❌ qrcode module not installed'}")
    print(f"\nTo install QR support: pip install qrcode[pil]")