# ⭐ Saori Invoice Generator

Professional HTML invoice generation with Stripe integration. Built for freelancers and AI assistants who need quick, beautiful invoices.

## Features

- ✅ **Beautiful HTML invoices** - Purple gradient theme, professional design
- ✅ **Stripe integration** - Payment links ready (just add API key)
- ✅ **CLI & Python API** - Use from command line or import as module
- ✅ **Demo mode** - Works without Stripe credentials
- ✅ **JSON output** - Perfect for automation and CI/CD

## Quick Start

### CLI Usage

```bash
# Generate a simple invoice
python3 invoice_cli.py -c "Acme Corp" -i "Consulting" -a 500

# Multiple items with note
python3 invoice_cli.py -c "Client" -i "Development" -a 250 -q 2 -n "Net 30"

# Interactive mode
python3 invoice_cli.py --interactive

# JSON output for scripts
python3 invoice_cli.py --json -c "Client" -i "Services" -a 300
```

### Python API

```python
from stripe_invoice import InvoiceGenerator

generator = InvoiceGenerator(mode="demo")  # or "live" with Stripe key

html = generator.generate_invoice(
    client_name="Acme Corp",
    line_items=[
        {"description": "AI Services", "quantity": 1, "amount": 500},
        {"description": "Support", "quantity": 2, "amount": 100},
    ],
    note="Payment due in 30 days"
)

filepath = generator.save_invoice(html, "my_invoice.html")
print(f"Invoice saved: {filepath}")
```

## Installation

1. Clone/download the files:
   - `stripe_invoice.py` - Core generator
   - `invoice_cli.py` - CLI tool

2. Install Stripe (optional, for live payments):
   ```bash
   pip install stripe
   ```

3. Set Stripe key (for live mode):
   ```bash
   export STRIPE_SECRET_KEY="sk_live_..."
   ```

## File Structure

```
invoices/
├── README.md              # This file
├── stripe_invoice.py      # Core invoice generator
├── invoice_cli.py         # Command-line interface
└── *.html                 # Generated invoices
```

## CLI Options

| Flag | Description | Example |
|------|-------------|---------|
| `-c, --client` | Client name | `-c "Acme Corp"` |
| `-i, --item` | Item description | `-i "Services"` |
| `-a, --amount` | Unit price | `-a 250.50` |
| `-q, --qty` | Quantity (default: 1) | `-q 2` |
| `-n, --note` | Invoice note | `-n "Due in 30 days"` |
| `-m, --mode` | Stripe mode (demo/test/live) | `-m demo` |
| `-o, --output` | Output filename | `-o custom.html` |
| `--json` | JSON output only | `--json` |
| `--interactive` | Interactive prompts | `--interactive` |

## Stripe Integration

### Demo Mode (Default)
Works without any configuration. Shows "Pay" button linked to demo URL.

### Live Mode
1. Get API keys from [Stripe Dashboard](https://dashboard.stripe.com)
2. Set environment variable: `export STRIPE_SECRET_KEY="sk_live_..."`
3. Run with `-m live` flag
4. Real payment links will be generated

### Webhooks (Advanced)
To auto-mark invoices as paid, set up Stripe webhooks pointing to your endpoint that updates invoice status.

## Customization

Edit `stripe_invoice.py` to customize:
- Colors (default: purple gradient `#7c3aed`)
- Brand name (default: "Saori AI Tools")
- Logo (add your own URL/styles)
- Footer text

## License

MIT - Use for personal or commercial projects.

---

Built with ⭐ by Saori AI
